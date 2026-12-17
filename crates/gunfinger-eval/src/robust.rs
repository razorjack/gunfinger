//! Robustness: the sweep's excerpts under what clubs, DJs and broadcasts do
//! to a record (EQ, noise, low bitrates, blends, speech, skips, pitch rides,
//! wow, broadcast processing, speeds outside the ladder, key lock). Every condition runs on the same
//! excerpts, so each can be compared with the untransformed control.
//!
//! The index and the excerpts are the sweep's (same seed): held-out clusters
//! stay out of the index, and held-out excerpts measure the null.

use std::collections::BTreeSet;
use std::fs;
use std::path::{Path, PathBuf};
use std::process::{Command, Stdio};
use std::time::Instant;

use gunfinger_core::confidence::Confidence;
use gunfinger_core::indexing::load_records;
use gunfinger_core::library::Library;
use gunfinger_core::parallel::map_in_order;
use gunfinger_core::search::Detection;
use gunfinger_core::speed::Rung;
use gunfinger_core::store::PeakStore;
use serde::{Deserialize, Serialize};

use crate::clusters::Clusters;
use crate::invariant::in_place::{Records, search_either, searched_with};
use crate::invariant::ladder_count::{self, LadderCount};
use crate::invariant::variant::{Made, Panel};
use crate::matching::Matching;
use crate::padding::Padding;
use crate::platform::Platform;
use crate::render::{
    Encoding, Playback, RENDER_RATE, Stereo, encode, encode_stereo, limited, render_samples,
    render_stereo_samples, rms,
};
use crate::rng::Rng;
use crate::scoring::{CountedWindows, Level, counted_record};
use crate::stereo::{FrontEnd, QueryAudio, QueryChannels, decode_stereo, side_to_mid_db};
use crate::sweep::{Draw, EXCERPT_SECONDS, Plan};
use crate::tempo::{ENVELOPE_RATE, beat_period, best_lag, onset_envelope};
use crate::titles::SameTitles;
use crate::verifier::{Verification, Verifier};

/// Excerpts per condition and speed: the sweep's first indexed and
/// held-out draws.
const INDEXED: usize = 40;
const HELD_OUT: usize = 10;
/// Speeds for conditions that do not set their own: one below and one above
/// native speed, both between rungs.
pub(crate) const BASE_SPEEDS: [f64; 2] = [0.95, 1.03];
/// Seconds of source skipped by the needle at mid-excerpt.
pub(crate) const SKIP_SECONDS: f64 = 2.0;
/// The pitch ride: speed rises by this much over the excerpt.
pub(crate) const RAMP: f64 = 0.02;
/// A ride inside the excerpt (`Condition::Ride`) changes the speed over
/// this long, as the short ramps that lose a side of a long play do
/// (experiment 0176).
const RIDE_SECONDS: f64 = 3.0;
/// Wow: the speed swings by this much either way once per revolution. A
/// worn deck's; a well-kept Technics 1200 stays near 0.01%.
const WOW_DEPTH: f64 = 0.002;
/// A high-pass at 1 kHz, as from a DJ mixer's filter.
pub(crate) const HIGH_PASS_1K: &str = "highpass=f=1000,highpass=f=1000";
/// A high-pass at 250 Hz, as from a DJ mixer's filter.
pub(crate) const BASS_CUT_250: &str = "highpass=f=250,highpass=f=250";
/// A DJ mixer's bass kill: a shelf of -26 dB. Measured on sines through
/// FFmpeg 9.0.2: -25.8 dB at 50 Hz, -23.5 at 100, -14.8 at 200, -11.3 at
/// 250, -4.7 at 400, -0.2 at 1 kHz (brief 117).
pub(crate) const BASS_KILL: &str = "bass=g=-26:f=225";
/// A low-pass at 2 kHz, as from a DJ mixer's filter.
pub(crate) const LOW_PASS_2K: &str = "lowpass=f=2000,lowpass=f=2000";
/// A 12 dB shelf at 100 Hz, as a DJ mixer's bass knob turned up.
pub(crate) const BASS_BOOST: &str = "bass=g=12:f=100";
/// FM broadcast processing: slow gain riding, fast compression, then a hard
/// limiter (`BroadcastPart` names each stage).
pub(crate) const BROADCAST: &str = "acompressor=threshold=0.05:ratio=6:attack=20:release=250:makeup=4,acompressor=threshold=0.2:ratio=20:attack=0.5:release=40:makeup=2,alimiter=limit=0.7:attack=0.5:release=20:level=false";

/// A stage of `BROADCAST` played alone, or the chain without its fast
/// compressor (brief 128): which stage costs the answers.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub(crate) enum BroadcastPart {
    SlowCompressor,
    FastCompressor,
    Limiter,
    WithoutFast,
}

impl BroadcastPart {
    pub(crate) const ALL: [BroadcastPart; 4] = [
        BroadcastPart::SlowCompressor,
        BroadcastPart::FastCompressor,
        BroadcastPart::Limiter,
        BroadcastPart::WithoutFast,
    ];

    pub(crate) fn name(self) -> &'static str {
        match self {
            BroadcastPart::SlowCompressor => "broadcast-slow-compressor",
            BroadcastPart::FastCompressor => "broadcast-fast-compressor",
            BroadcastPart::Limiter => "broadcast-limiter",
            BroadcastPart::WithoutFast => "broadcast-without-fast",
        }
    }

    /// The stage's filter, as `BROADCAST` writes it.
    pub(crate) fn filter(self) -> &'static str {
        match self {
            BroadcastPart::SlowCompressor => {
                "acompressor=threshold=0.05:ratio=6:attack=20:release=250:makeup=4"
            }
            BroadcastPart::FastCompressor => {
                "acompressor=threshold=0.2:ratio=20:attack=0.5:release=40:makeup=2"
            }
            BroadcastPart::Limiter => "alimiter=limit=0.7:attack=0.5:release=20:level=false",
            BroadcastPart::WithoutFast => {
                "acompressor=threshold=0.05:ratio=6:attack=20:release=250:makeup=4,alimiter=limit=0.7:attack=0.5:release=20:level=false"
            }
        }
    }
}
/// A beatmatched partner plays within this share of its native speed.
const PARTNER_RANGE: f64 = 0.1;
/// Ratios between a found beat period and the true one.
const METRICAL_FACTORS: [f64; 7] = [1.0, 2.0, 0.5, 1.5, 2.0 / 3.0, 4.0 / 3.0, 0.75];
/// Combined damage: wow at 33 rpm, a beatmatched partner this far below,
/// broadcast processing and a low-bitrate stream.
const COMBINED_WOW_HZ: f64 = 0.55;
const COMBINED_PARTNER_DB: i32 = -6;
pub const COMBINED_ENCODING: Encoding = Encoding::Aac(64);
/// Speech replaces the music for this span in `Insert`, and is laid over it
/// in `VoiceOver`.
const INSERT_SPAN: (f64, f64) = (11.0, 19.0);
const VOICE_OVER_SPAN: (f64, f64) = (10.0, 20.0);
const SPEECH: &str = "You're listening to the essential mix. Lots more to come in the next hour, so stay locked, and don't touch that dial. Big shout to everyone out there tonight.";

#[derive(Debug, Clone, Copy, PartialEq)]
enum Condition {
    Control,
    BassBoost,
    BassCut,
    LowPass2k,
    LowPass800,
    HighPass1k,
    Telephone,
    Echo,
    Clipping,
    PinkNoise {
        snr_db: i32,
    },
    Codec(Encoding),
    /// A second library track mixed in for the whole excerpt, at this level
    /// relative to the first.
    Blend {
        partner_db: i32,
    },
    VoiceOver,
    Insert,
    Skip,
    Ramp,
    /// The speed rises by `change` over `RIDE_SECONDS` centred `at` seconds
    /// into the excerpt, and holds there.
    Ride {
        change: f64,
        at: f64,
    },
    /// Speed modulated once per revolution, at this many revolutions per
    /// second: 0.55 at 33 rpm, 0.75 at 45 rpm.
    Wow(f64),
    Broadcast,
    /// A second library track at the first one's tempo, its beats on the
    /// first one's, at this level relative to it.
    Beatmatched {
        partner_db: i32,
    },
    /// Wow, a beatmatched partner, broadcast processing and a low bitrate
    /// at once.
    Combined,
    Speed(f64),
    KeyLock(f64),
    /// The excerpt with both channels kept, the right one under this fault,
    /// encoded in stereo; the core's decoding mixes the two down.
    Stereo(Fault),
}

/// A fault of one channel, as old tape and vinyl transfers can carry. It is
/// applied to the right channel; the left stays as rendered.
#[derive(Debug, Clone, Copy, PartialEq)]
pub enum Fault {
    /// No fault: the control for the others.
    Unchanged,
    /// Polarity inverted: the downmix keeps only what the channels do not
    /// share.
    Inverted,
    Silent,
    /// Pink noise this far below the channel's RMS level.
    Noise {
        snr_db: i32,
    },
    /// The channel this many milliseconds late (to the nearest sample): the
    /// downmix is comb-filtered, with notches at odd multiples of
    /// 1 / (2 x delay).
    Delay {
        milliseconds: f64,
    },
}

const CONDITIONS: [Condition; 38] = [
    Condition::Control,
    Condition::BassBoost,
    Condition::BassCut,
    Condition::LowPass2k,
    Condition::LowPass800,
    Condition::HighPass1k,
    Condition::Telephone,
    Condition::Echo,
    Condition::Clipping,
    Condition::PinkNoise { snr_db: 10 },
    Condition::PinkNoise { snr_db: 0 },
    Condition::Codec(Encoding::Mp3(64)),
    Condition::Codec(Encoding::Mp3(32)),
    Condition::Codec(Encoding::Aac(48)),
    Condition::Codec(Encoding::Opus(24)),
    Condition::Blend { partner_db: -6 },
    Condition::Blend { partner_db: 0 },
    Condition::VoiceOver,
    Condition::Insert,
    Condition::Skip,
    Condition::Ramp,
    Condition::Wow(0.55),
    Condition::Wow(0.75),
    Condition::Broadcast,
    Condition::Beatmatched { partner_db: -6 },
    Condition::Beatmatched { partner_db: 0 },
    Condition::Combined,
    Condition::Speed(0.90),
    Condition::Speed(0.88),
    Condition::Speed(0.84),
    Condition::Speed(1.10),
    Condition::Speed(1.12),
    Condition::Speed(1.16),
    Condition::KeyLock(0.98),
    Condition::KeyLock(1.02),
    Condition::KeyLock(0.95),
    Condition::KeyLock(1.05),
    Condition::KeyLock(1.08),
];

/// Rides inside the excerpt, run only when named in `--only`: in the
/// middle, both sides span two windows; late, the side before spans three.
const RIDES_INSIDE: [Condition; 4] = [
    Condition::Ride {
        change: 0.01,
        at: 15.0,
    },
    Condition::Ride {
        change: 0.02,
        at: 15.0,
    },
    Condition::Ride {
        change: 0.03,
        at: 15.0,
    },
    Condition::Ride {
        change: 0.02,
        at: 24.0,
    },
];

/// Stereo faults, run only when named in `--only` (brief 42's
/// pre-registration).
const STEREO_FAULTS: [Condition; 9] = [
    Condition::Stereo(Fault::Unchanged),
    Condition::Stereo(Fault::Inverted),
    Condition::Stereo(Fault::Silent),
    Condition::Stereo(Fault::Noise { snr_db: 10 }),
    Condition::Stereo(Fault::Noise { snr_db: 0 }),
    Condition::Stereo(Fault::Noise { snr_db: -10 }),
    Condition::Stereo(Fault::Delay { milliseconds: 0.2 }),
    Condition::Stereo(Fault::Delay { milliseconds: 1.0 }),
    Condition::Stereo(Fault::Delay { milliseconds: 5.0 }),
];

/// Speeds just past the ladder's ends, run only when named in `--only`.
const LADDER_EDGE: [Condition; 10] = [
    Condition::Speed(0.918),
    Condition::Speed(0.916),
    Condition::Speed(0.914),
    Condition::Speed(0.912),
    Condition::Speed(0.91),
    Condition::Speed(1.082),
    Condition::Speed(1.084),
    Condition::Speed(1.086),
    Condition::Speed(1.088),
    Condition::Speed(1.09),
];

impl Condition {
    fn name(self) -> String {
        match self {
            Condition::Control => "control".into(),
            Condition::BassBoost => "bass-boost-12db".into(),
            Condition::BassCut => "bass-cut-250hz".into(),
            Condition::LowPass2k => "low-pass-2khz".into(),
            Condition::LowPass800 => "low-pass-800hz".into(),
            Condition::HighPass1k => "high-pass-1khz".into(),
            Condition::Telephone => "telephone".into(),
            Condition::Echo => "echo".into(),
            Condition::Clipping => "clipping-12db".into(),
            Condition::PinkNoise { snr_db } => format!("pink-noise-snr-{snr_db}db"),
            Condition::Codec(encoding) => match encoding {
                Encoding::Mp3(kbps) => format!("mp3-{kbps}k"),
                Encoding::Aac(kbps) => format!("aac-{kbps}k"),
                Encoding::Opus(kbps) => format!("opus-{kbps}k"),
                Encoding::Lossless => "wav".into(),
            },
            Condition::Blend { partner_db } => format!("blend-{partner_db}db"),
            Condition::VoiceOver => "voice-over".into(),
            Condition::Insert => "speech-insert-8s".into(),
            Condition::Skip => "needle-skip-2s".into(),
            Condition::Ramp => "pitch-ride-2pct".into(),
            Condition::Ride { change, at } => {
                format!("ride-{:.0}pct-at-{at:.0}s", change * 100.0)
            }
            Condition::Wow(hz) => format!("wow-{hz:.2}hz"),
            Condition::Broadcast => "broadcast".into(),
            Condition::Beatmatched { partner_db } => format!("beatmatched-{partner_db}db"),
            Condition::Combined => "combined".into(),
            Condition::Speed(speed) => {
                let percent = (speed - 1.0) * 100.0;
                if (percent - percent.round()).abs() < 1e-6 {
                    format!("speed{percent:+.0}pct")
                } else {
                    format!("speed{percent:+.1}pct")
                }
            }
            Condition::KeyLock(tempo) => format!("key-lock{:+.0}pct", (tempo - 1.0) * 100.0),
            Condition::Stereo(fault) => match fault {
                Fault::Unchanged => "stereo-control".into(),
                Fault::Inverted => "stereo-inverted".into(),
                Fault::Silent => "stereo-silent".into(),
                Fault::Noise { snr_db } => format!("stereo-noise-snr-{snr_db}db"),
                Fault::Delay { milliseconds } => format!("stereo-delay-{milliseconds}ms"),
            },
        }
    }

    fn speeds(self) -> Vec<f64> {
        match self {
            Condition::Speed(speed) | Condition::KeyLock(speed) => vec![speed],
            _ => BASE_SPEEDS.to_vec(),
        }
    }

    fn playback(self, speed: f64) -> Playback {
        match self {
            Condition::KeyLock(tempo) => Playback::KeyLocked(tempo),
            _ => Playback::Turntable(speed),
        }
    }

    /// Two-pole filters are applied twice for a steep, DJ-mixer-like slope.
    fn filter(self) -> Option<&'static str> {
        match self {
            Condition::BassBoost => Some(BASS_BOOST),
            Condition::BassCut => Some(BASS_CUT_250),
            Condition::LowPass2k => Some(LOW_PASS_2K),
            Condition::LowPass800 => Some("lowpass=f=800,lowpass=f=800"),
            Condition::HighPass1k => Some(HIGH_PASS_1K),
            Condition::Telephone => {
                Some("highpass=f=300,highpass=f=300,lowpass=f=3400,lowpass=f=3400")
            }
            Condition::Echo => Some("aecho=0.8:0.6:120|250:0.4|0.25"),
            Condition::Broadcast => Some(BROADCAST),
            _ => None,
        }
    }

    fn encoding(self) -> Encoding {
        match self {
            Condition::Codec(encoding) => encoding,
            Condition::Combined => COMBINED_ENCODING,
            _ => Encoding::Mp3(128),
        }
    }

    /// The second track of a blend counts as correct too.
    fn has_partner(self) -> bool {
        matches!(
            self,
            Condition::Blend { .. } | Condition::Beatmatched { .. } | Condition::Combined
        )
    }
}

/// One rendered query: an excerpt under a condition at a speed.
struct Job<'a> {
    condition: Condition,
    speed: f64,
    number: usize,
    draw: &'a Draw,
    partner: &'a Draw,
    path: PathBuf,
}

#[derive(Serialize, Deserialize)]
pub struct RobustReport {
    pub seed: u64,
    /// The rungs searched: `turntable`, `key-lock` or `both`.
    #[serde(default)]
    pub ladder: String,
    #[serde(default)]
    pub synthetic_copies: usize,
    /// Assets of a second library in the index.
    #[serde(default)]
    pub second_library_assets: usize,
    /// Assets in the index, synthetic copies and a second library included.
    #[serde(default)]
    pub indexed_assets: usize,
    /// What was searched of each query when not the core's downmix
    /// (`stereo::QueryChannels`).
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub query_channels: Option<String>,
    /// Under `--engine invariant`, how the report was made
    /// (`variant::Made`, brief 112).
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub invariant: Option<Made>,
    pub rows: Vec<Row>,
    pub queries: Vec<QueryResult>,
}

#[derive(Serialize, Deserialize)]
pub struct QueryResult {
    pub condition: String,
    pub speed: f64,
    pub number: usize,
    pub asset: String,
    pub held_out: bool,
    /// The strongest detection of the excerpt's own cluster.
    pub best_hits: u32,
    pub best_windows: u32,
    pub best_speed: f64,
    pub confident: bool,
    pub possible: bool,
    /// For blends: the second track was found confidently.
    pub partner_confident: bool,
    /// Detections of anything else at the confident and possible levels.
    pub wrong_confident: usize,
    pub wrong_possible: usize,
    pub strongest_wrong_hits: u32,
    /// Confident detections of a file judged to carry the excerpt's title
    /// (ADR 0022): not the own cluster's and not wrong, counted apart.
    #[serde(default, skip_serializing_if = "crate::titles::no_credits")]
    pub same_title: usize,
    /// Wall time of the search on one thread, other queries running
    /// alongside.
    #[serde(default)]
    pub search_seconds: f64,
    /// With `--verify`: every detection, measured by the peak verifier;
    /// with `--ladder-count`, every detection with its count.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub verified: Vec<RobustFound>,
    /// For the stereo conditions: the query's width and its wrong
    /// detections.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub stereo: Option<StereoQuery>,
    /// With `--pool-breaks`: the pooled plays (`pool_breaks.rs`).
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub pooled: Option<Vec<crate::pool_breaks::Pooled>>,
}

#[derive(Serialize, Deserialize)]
pub struct StereoQuery {
    /// `stereo::side_to_mid_db` of the query as decoded in two channels.
    pub side_to_mid_db: f64,
    /// Detections of anything but the excerpt's cluster, at the confident
    /// and possible levels.
    pub wrong: Vec<WrongFound>,
}

#[derive(Serialize, Deserialize)]
pub struct WrongFound {
    pub asset: String,
    pub level: Level,
    pub hits: u32,
    pub windows: u32,
    /// Under the union, the invariant engine's counted windows
    /// (`scoring::counted_record`).
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub counted: Option<CountedWindows>,
}

/// A detection of a robust query with the peak verifier's measures.
#[derive(Serialize, Deserialize)]
pub struct RobustFound {
    pub asset: String,
    pub role: Role,
    pub windows: u32,
    pub hits: u32,
    pub level: Level,
    pub speed: f64,
    pub verified: Option<Verification>,
    /// Under `--engine invariant --ladder-count`: the ladder's pairs at the
    /// detection's alignment (`invariant::ladder_count`).
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub ladder_count: Option<LadderCount>,
    /// Under the union, the invariant engine's counted windows
    /// (`scoring::counted_record`).
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub counted: Option<CountedWindows>,
}

#[derive(Serialize, Deserialize)]
pub struct Row {
    pub condition: String,
    pub speed: f64,
    pub indexed: usize,
    pub confident: usize,
    pub possible_or_better: usize,
    pub partner_confident: usize,
    pub wrong_confident: usize,
    pub wrong_possible: usize,
    pub strongest_wrong_hits: u32,
    #[serde(default, skip_serializing_if = "crate::titles::no_credits")]
    pub same_title: usize,
    /// Median over indexed excerpts of the best hits against the control's
    /// best hits for the same excerpt (mean of the two base speeds).
    pub median_hit_retention: f64,
    #[serde(default)]
    pub median_search_seconds: f64,
}

/// What to run: the draw's seed, the conditions (all when empty) and the
/// rungs searched.
pub struct Options<'a> {
    pub seed: u64,
    /// Where the seed's sweep panel is kept (`Plan::for_seed`).
    pub panels: &'a Path,
    pub only: &'a [String],
    pub ladder_name: &'a str,
    pub ladder: &'a [Rung],
    /// What is added to the index to measure a larger library.
    pub padding: &'a Padding,
    pub matching: &'a Matching,
    /// Under `--engine invariant`, the invariant engine's records: it
    /// searches in place of the ladder (`invariant::in_place`).
    pub invariant: Option<&'a Records>,
    /// Measure every detection with the peak verifier.
    pub verify: bool,
    /// What is searched of each query.
    pub query_channels: QueryChannels,
    /// The files credited to another recording's title (ADR 0022).
    pub same_titles: &'a SameTitles,
    pub jobs: usize,
}

pub fn run(
    library: &Library,
    store: &PeakStore,
    clusters: &Clusters,
    work: &Path,
    options: &Options,
) -> Result<RobustReport, String> {
    let Options {
        seed,
        panels,
        only,
        ladder_name,
        ladder,
        padding,
        matching,
        invariant,
        verify,
        query_channels,
        same_titles,
        jobs,
    } = *options;
    if matching.front_end != FrontEnd::Downmix && query_channels != QueryChannels::Downmix {
        return Err(String::from(
            "--query-channels picks from today's downmix front end; leave out --front-end",
        ));
    }
    let profile = matching.profile();
    let (records, _) = load_records(library, store, &profile, &BTreeSet::new());
    let verifier = verify.then(|| Verifier::new(&records, padding.other.as_ref()));
    let plan = Plan::for_seed(&records, clusters, seed, panels)?;
    let index = matching.index(padding.index(&records, &profile, &plan.held_out)?);
    same_titles.warn_outside(&index, &plan.held_out);
    drop(records);
    let in_place = invariant
        .map(|records| records.in_place(&index))
        .transpose()?;
    let draws = searched_draws(&plan);
    let dir = work.join("robust").join(format!("seed-{seed}"));
    let speech = speech_samples(&dir)?;
    let speech_file = speech_synthesis(Platform::CURRENT, &dir).1;
    let conditions = chosen(only);
    let work_items = queries_to_search(&conditions, &draws, &dir);
    let results: Vec<Result<QueryResult, String>> = map_in_order(&work_items, jobs, |job| {
        render_query_once(job, library, (&speech, &speech_file), seed)?;
        let audio = match query_channels {
            QueryChannels::Downmix => matching.decode_query(&job.path)?,
            choice => QueryAudio::Mono(choice.decode(&job.path, profile.sample_rate)?),
        };
        let started = Instant::now();
        let detections = crate::chain_windows::labelled(&job.path, || {
            search_either(in_place.as_ref(), &audio, 1, || {
                matching.search_audio(&index, &audio, ladder, 1)
            })
        })?;
        let search_seconds = started.elapsed().as_secs_f64();
        let pooled = crate::pool_breaks::take();
        let ladder_counts = in_place
            .as_ref()
            .and(ladder_count::chosen())
            .zip(audio.mono())
            .map(|(peaks, samples)| {
                ladder_count::counts(peaks, &detections, samples, |detection| {
                    &index.asset(detection.asset).path
                })
            })
            .transpose()?;
        let own = clusters.cluster_of(&job.draw.asset);
        let own_title = same_titles.credited(clusters, &own);
        let partner = if job.condition.has_partner() {
            let cluster = clusters.cluster_of(&job.partner.asset);
            let title = same_titles.credited(clusters, &cluster);
            cluster.into_iter().chain(title).collect()
        } else {
            BTreeSet::new()
        };
        let mut result = QueryResult {
            pooled,
            ..QueryResult::before_counting(job, search_seconds)
        };
        let mut wrong = Vec::new();
        for (at, detection) in detections.iter().enumerate() {
            let asset = &index.asset(detection.asset).path;
            let role = Role::of(asset, &own, &own_title, &partner);
            let found = |verified, ladder_count| RobustFound {
                asset: asset.clone(),
                role,
                windows: detection.evidence.windows,
                hits: detection.evidence.hits,
                level: detection.evidence.confidence().into(),
                speed: detection.speed.0,
                verified,
                ladder_count,
                counted: counted_record(&detection.evidence),
            };
            if let Some(verifier) = &verifier {
                result.verified.push(found(
                    audio
                        .mono()
                        .and_then(|samples| verifier.verify(&index, detection, samples, &profile)),
                    None,
                ));
            }
            if let Some(counts) = &ladder_counts {
                result.verified.push(found(None, counts[at].clone()));
            }
            wrong.extend(count(&mut result, role, asset, detection));
        }
        if matches!(job.condition, Condition::Stereo(_)) {
            let stereo = decode_stereo(&job.path, profile.sample_rate)?;
            result.stereo = Some(StereoQuery {
                side_to_mid_db: side_to_mid_db(&stereo),
                wrong,
            });
        }
        Ok(result)
    });
    let queries = results
        .into_iter()
        .collect::<Result<Vec<QueryResult>, String>>()?;
    let rows = summarise(&conditions, &queries);
    let invariant = match invariant {
        Some(_) => {
            let panel = panels.join(format!("sweep-seed-{seed}.json"));
            Some(Made::of_run(
                &if only.is_empty() {
                    String::from("robust's conditions")
                } else {
                    format!("robust's conditions: {}", only.join(", "))
                },
                Panel::file(&panel)?,
            ))
        }
        None => None,
    };
    Ok(RobustReport {
        seed,
        ladder: ladder_name.to_owned(),
        synthetic_copies: padding.copies,
        second_library_assets: padding.other_assets(),
        indexed_assets: index.assets().len(),
        query_channels: (query_channels != QueryChannels::Downmix)
            .then(|| query_channels.name().to_owned()),
        invariant,
        rows,
        queries,
    })
}

/// What a detected file is to a query: the excerpt's own recording, a file
/// judged to carry its title (ADR 0022), the recording played beneath it,
/// or anything else.
#[derive(Clone, Copy, Debug, PartialEq, Serialize, Deserialize)]
#[serde(rename_all = "kebab-case")]
pub enum Role {
    Own,
    SameTitle,
    Partner,
    Other,
}

impl Role {
    fn of(
        asset: &str,
        own: &BTreeSet<String>,
        own_title: &BTreeSet<String>,
        partner: &BTreeSet<String>,
    ) -> Role {
        if own.contains(asset) {
            Role::Own
        } else if own_title.contains(asset) {
            Role::SameTitle
        } else if partner.contains(asset) {
            Role::Partner
        } else {
            Role::Other
        }
    }
}

/// Counts one detection of `asset` in the query's result by its role: the
/// own recording's best detection and levels, a confident same-title
/// detection apart from them (`robust` credits only the recording), the
/// partner's, or a wrong one, returned when possible or confident.
fn count(
    result: &mut QueryResult,
    role: Role,
    asset: &str,
    detection: &Detection,
) -> Option<WrongFound> {
    let level = detection.evidence.confidence();
    match role {
        Role::Own => {
            if detection.evidence.hits > result.best_hits {
                result.best_hits = detection.evidence.hits;
                result.best_windows = detection.evidence.windows;
                result.best_speed = detection.speed.0;
            }
            result.confident |= level == Confidence::Confident;
            result.possible |= level >= Confidence::Possible;
            None
        }
        Role::SameTitle => {
            result.same_title += usize::from(level == Confidence::Confident);
            None
        }
        Role::Partner => {
            result.partner_confident |= level == Confidence::Confident;
            None
        }
        Role::Other => {
            result.strongest_wrong_hits = result.strongest_wrong_hits.max(detection.evidence.hits);
            match level {
                Confidence::Confident => result.wrong_confident += 1,
                Confidence::Possible => result.wrong_possible += 1,
                Confidence::Weak => {}
            }
            (level >= Confidence::Possible).then(|| WrongFound {
                asset: asset.to_owned(),
                level: level.into(),
                hits: detection.evidence.hits,
                windows: detection.evidence.windows,
                counted: counted_record(&detection.evidence),
            })
        }
    }
}

/// The conditions `--only` names (all of `CONDITIONS` when it names none),
/// always with the control; the opt-in ones only when named.
/// The first `INDEXED` indexed draws of the panel, then the first
/// `HELD_OUT` held-out ones.
fn searched_draws(plan: &Plan) -> Vec<&Draw> {
    let indexed = plan.draws.iter().filter(|draw| !draw.held_out);
    let held_out = plan.draws.iter().filter(|draw| draw.held_out);
    indexed
        .take(INDEXED)
        .chain(held_out.take(HELD_OUT))
        .collect()
}

/// Every draw under every condition at each of its speeds, rendered under
/// `dir/<condition>/`; the partner blended into a draw is the next indexed
/// one.
fn queries_to_search<'a>(conditions: &[Condition], draws: &[&'a Draw], dir: &Path) -> Vec<Job<'a>> {
    let mut queries = Vec::new();
    for &condition in conditions {
        for speed in condition.speeds() {
            for (number, &draw) in draws.iter().enumerate() {
                let path = dir.join(condition.name()).join(format!(
                    "{number:03}-{speed:.3}.{}",
                    condition.encoding().extension()
                ));
                queries.push(Job {
                    condition,
                    speed,
                    number,
                    draw,
                    partner: draws[(number + 1) % INDEXED],
                    path,
                });
            }
        }
    }
    queries
}

impl QueryResult {
    /// The query's result with nothing counted yet.
    fn before_counting(job: &Job, search_seconds: f64) -> QueryResult {
        QueryResult {
            condition: job.condition.name(),
            speed: job.speed,
            number: job.number,
            asset: job.draw.asset.clone(),
            held_out: job.draw.held_out,
            best_hits: 0,
            best_windows: 0,
            best_speed: 0.0,
            confident: false,
            possible: false,
            partner_confident: false,
            wrong_confident: 0,
            wrong_possible: 0,
            strongest_wrong_hits: 0,
            same_title: 0,
            search_seconds,
            verified: Vec::new(),
            stereo: None,
            pooled: None,
        }
    }
}

fn chosen(only: &[String]) -> Vec<Condition> {
    CONDITIONS
        .into_iter()
        .filter(|condition| {
            *condition == Condition::Control || only.is_empty() || only.contains(&condition.name())
        })
        .chain(
            RIDES_INSIDE
                .into_iter()
                .chain(LADDER_EDGE)
                .chain(STEREO_FAULTS)
                .filter(|condition| only.contains(&condition.name())),
        )
        .collect()
}

/// Renders `job`'s query unless an earlier run made the same render
/// (`render::once`); `speech` is the speech conditions' audio and its file.
fn render_query_once(
    job: &Job,
    library: &Library,
    speech: (&[f32], &Path),
    seed: u64,
) -> Result<(), String> {
    let source = library.root.join(&job.draw.asset);
    let partner = library.root.join(&job.partner.asset);
    let mut sources = vec![source.as_path()];
    if job.condition.has_partner() {
        sources.push(&partner);
    }
    if matches!(job.condition, Condition::VoiceOver | Condition::Insert) {
        sources.push(speech.1);
    }
    let steps = format!(
        "robust {:?} at speed {:?}, query {} from {:?} s, partner from {:?} s, seed {seed}",
        job.condition, job.speed, job.number, job.draw.start_seconds, job.partner.start_seconds
    );
    let recipe = crate::render::Recipe::new(&sources, steps)?;
    crate::render::once(&job.path, &recipe, || {
        render_query(job, library, speech.0, seed)
    })
}

fn render_query(job: &Job, library: &Library, speech: &[f32], seed: u64) -> Result<(), String> {
    let source = library.root.join(&job.draw.asset);
    let start = job.draw.start_seconds;
    let condition = job.condition;
    if let Some(dir) = job.path.parent() {
        fs::create_dir_all(dir).map_err(|error| error.to_string())?;
    }
    let partner = (
        library.root.join(&job.partner.asset),
        job.partner.start_seconds,
    );
    let label = format!("{} {:03}", condition.name(), job.number);
    if let Condition::Stereo(fault) = condition {
        let stereo = render_stereo_samples(
            &source,
            start,
            EXCERPT_SECONDS,
            condition.playback(job.speed),
        )?;
        let mut rng = Rng::new(seed ^ ((job.number as u64) << 8));
        return encode_stereo(
            &faulted(stereo, fault, &mut rng).limited(),
            condition.encoding(),
            &job.path,
        );
    }
    if condition == Condition::Combined {
        return render_combined(
            &source,
            start,
            job.speed,
            (&partner.0, partner.1),
            &label,
            &job.path,
        );
    }
    let samples = match condition {
        Condition::Ramp => {
            let needed = EXCERPT_SECONDS * (job.speed + RAMP / 2.0) + 1.0;
            let native = render_samples(&source, start, needed, Playback::Turntable(1.0), None)?;
            ramp(&native, job.speed, job.speed + RAMP)
        }
        Condition::Ride { change, at } => {
            let needed = EXCERPT_SECONDS * (job.speed + change) + 1.0;
            let native = render_samples(&source, start, needed, Playback::Turntable(1.0), None)?;
            ride(&native, job.speed, change, at)
        }
        Condition::Wow(hz) => wow(&source, start, job.speed, hz)?,
        Condition::Skip => {
            let longer = render_samples(
                &source,
                start,
                EXCERPT_SECONDS + SKIP_SECONDS,
                condition.playback(job.speed),
                None,
            )?;
            skip(&longer)
        }
        _ => render_samples(
            &source,
            start,
            EXCERPT_SECONDS,
            condition.playback(job.speed),
            condition.filter(),
        )?,
    };
    let samples = match condition {
        Condition::PinkNoise { snr_db } => {
            let mut rng = Rng::new(seed ^ ((job.number as u64) << 8));
            with_noise(&samples, f64::from(snr_db), &mut rng)
        }
        Condition::Blend { partner_db } => {
            let partner = render_samples(
                &partner.0,
                partner.1,
                EXCERPT_SECONDS,
                Playback::Turntable(job.speed),
                None,
            )?;
            mixed(&samples, &partner, f64::from(partner_db))
        }
        Condition::Beatmatched { partner_db } => {
            let partner =
                beatmatched_partner(&samples, (&partner.0, partner.1), job.speed, &label)?;
            mixed(&samples, &partner, f64::from(partner_db))
        }
        Condition::VoiceOver => laid_over(&samples, speech, VOICE_OVER_SPAN),
        Condition::Insert => replaced(&samples, speech, INSERT_SPAN),
        Condition::Clipping => clipped(&samples),
        _ => samples,
    };
    encode(&limited(samples), None, condition.encoding(), &job.path)
}

/// The combined damage, also for other commands' excerpts (`recall`):
/// `source` from `start` played at `speed` with wow at 33 rpm, a partner
/// (a file and a start) beatmatched under it at `COMBINED_PARTNER_DB`, then
/// broadcast processing over both and a low-bitrate stream, written to
/// `output`. `label` names the query in the message when the partner
/// cannot be beatmatched.
pub fn render_combined(
    source: &Path,
    start: f64,
    speed: f64,
    partner: (&Path, f64),
    label: &str,
    output: &Path,
) -> Result<(), String> {
    let samples = wow(source, start, speed, COMBINED_WOW_HZ)?;
    let partner = beatmatched_partner(&samples, partner, speed, label)?;
    let samples = mixed(&samples, &partner, f64::from(COMBINED_PARTNER_DB));
    encode(
        &limited(samples),
        Some(BROADCAST),
        COMBINED_ENCODING,
        output,
    )
}

/// The excerpt played at `speed` with wow at `hz`: output time `t` holds
/// source time `speed * (t + d * (1 - cos(2 pi hz t)) / (2 pi hz))`, the
/// integral of a speed `speed * (1 + d * sin(2 pi hz t))`.
fn wow(source: &Path, start: f64, speed: f64, hz: f64) -> Result<Vec<f32>, String> {
    let needed = EXCERPT_SECONDS * speed * (1.0 + WOW_DEPTH) + 1.0;
    let native = render_samples(source, start, needed, Playback::Turntable(1.0), None)?;
    let angular = 2.0 * std::f64::consts::PI * hz;
    Ok(resampled(&native, |t| {
        speed * (t + WOW_DEPTH * (1.0 - (angular * t).cos()) / angular)
    }))
}

/// The partner track (a file and a start) at the excerpt's tempo, its
/// beats on the excerpt's, as a DJ beatmatches the next record. Tempos
/// come from onset envelopes. When a tempo cannot be found, or matching
/// would take the partner more than `PARTNER_RANGE` from its native speed,
/// it plays at the excerpt's `speed` unmatched, as in `Blend`; stderr says
/// so, naming the query by `label`.
pub(crate) fn beatmatched_partner(
    samples: &[f32],
    partner: (&Path, f64),
    speed: f64,
    label: &str,
) -> Result<Vec<f32>, String> {
    beatmatched_partner_over(samples, partner, speed, EXCERPT_SECONDS, label)
}

/// `beatmatched_partner` for a play of `play_seconds` (brief 127's longer
/// plays).
pub(crate) fn beatmatched_partner_over(
    samples: &[f32],
    (source, start): (&Path, f64),
    speed: f64,
    play_seconds: f64,
    label: &str,
) -> Result<Vec<f32>, String> {
    let render =
        |seconds, speed| render_samples(source, start, seconds, Playback::Turntable(speed), None);
    let plain = render(play_seconds, speed)?;
    let ours = onset_envelope(samples, RENDER_RATE);
    let periods = beat_period(&ours).zip(beat_period(&onset_envelope(&plain, RENDER_RATE)));
    // A period found at a half, two thirds or three quarters of the beat
    // (or the inverse) is still the right tempo, up to that factor.
    let partner_speed = periods.and_then(|(ours, theirs)| {
        METRICAL_FACTORS
            .iter()
            .map(|factor| speed * theirs / ours * factor)
            .filter(|speed| (speed - 1.0).abs() <= PARTNER_RANGE)
            .min_by(|a, b| (a - 1.0).abs().total_cmp(&(b - 1.0).abs()))
    });
    let (Some(partner_speed), Some((period, _))) = (partner_speed, periods) else {
        let tempos = periods.map_or_else(
            || String::from("no tempo found"),
            |(ours, theirs)| format!("{:.1} and {:.1} bpm", 60.0 / ours, 60.0 / theirs),
        );
        eprintln!("{label}: partner not beatmatched ({tempos})");
        return Ok(plain);
    };
    let longer = render(play_seconds + period + 0.5, partner_speed)?;
    let lag = best_lag(
        &ours,
        &onset_envelope(&longer, RENDER_RATE),
        (period * ENVELOPE_RATE).ceil() as usize,
    );
    let skip = seconds_to_index(lag as f64 / ENVELOPE_RATE).min(longer.len());
    Ok(longer[skip..].to_vec())
}

/// Speech, made once per seed directory.
fn speech_samples(dir: &Path) -> Result<Vec<f32>, String> {
    fs::create_dir_all(dir).map_err(|error| error.to_string())?;
    let (mut command, path) = speech_synthesis(Platform::CURRENT, dir);
    if !path.exists() {
        let program = command.get_program().to_string_lossy().into_owned();
        let status = command.stdin(Stdio::null()).status().map_err(|error| {
            format!("cannot run `{program}` for the speech conditions: {error}")
        })?;
        if !status.success() {
            return Err(format!("`{program}` failed ({status})"));
        }
    }
    render_samples(&path, 0.0, 20.0, Playback::Turntable(1.0), None)
}

/// The command that speaks `SPEECH` into a file in `dir`, and that file:
/// macOS's `say`, or eSpeak NG (`espeak-ng`) on Linux. The voices differ,
/// so the speech conditions compare only between runs on one platform.
fn speech_synthesis(platform: Platform, dir: &Path) -> (Command, PathBuf) {
    let (program, flag, path) = match platform {
        Platform::MacOs => ("say", "-o", dir.join("speech.aiff")),
        Platform::Linux => ("espeak-ng", "-w", dir.join("speech.wav")),
    };
    let mut command = Command::new(program);
    command.arg(flag).arg(&path).arg(SPEECH);
    (command, path)
}

fn seconds_to_index(seconds: f64) -> usize {
    (seconds * f64::from(RENDER_RATE)) as usize
}

/// The stereo fault of the `robust` condition `name` (such as
/// `stereo-inverted`), for other commands' renders (`mixes`).
pub fn stereo_fault(name: &str) -> Result<Fault, String> {
    STEREO_FAULTS
        .into_iter()
        .find_map(|condition| match condition {
            Condition::Stereo(fault) if condition.name() == name => Some(fault),
            _ => None,
        })
        .ok_or_else(|| {
            let names: Vec<String> = STEREO_FAULTS.iter().map(|fault| fault.name()).collect();
            format!(
                "no stereo fault named {name}; the faults are {}",
                names.join(", ")
            )
        })
}

impl Fault {
    /// Its `robust` condition's name.
    pub fn name(self) -> String {
        Condition::Stereo(self).name()
    }
}

/// `stereo` with `fault` applied to its right channel.
pub fn faulted(stereo: Stereo, fault: Fault, rng: &mut Rng) -> Stereo {
    let Stereo { left, right } = stereo;
    let right = match fault {
        Fault::Unchanged => right,
        Fault::Inverted => right.iter().map(|&x| -x).collect(),
        Fault::Silent => vec![0.0; right.len()],
        Fault::Noise { snr_db } => with_noise(&right, f64::from(snr_db), rng),
        Fault::Delay { milliseconds } => delayed(&right, delay_samples(milliseconds)),
    };
    Stereo { left, right }
}

/// `milliseconds` at `RENDER_RATE`, to the nearest sample.
fn delay_samples(milliseconds: f64) -> usize {
    (milliseconds * f64::from(RENDER_RATE) / 1000.0).round() as usize
}

/// `samples` `by` samples late, silence before them, the length kept.
fn delayed(samples: &[f32], by: usize) -> Vec<f32> {
    std::iter::repeat_n(0.0, by.min(samples.len()))
        .chain(samples.iter().copied())
        .take(samples.len())
        .collect()
}

/// Pink noise (Paul Kellet's economy filter over white noise) at `snr_db`
/// below the music's RMS level.
pub(crate) fn with_noise(samples: &[f32], snr_db: f64, rng: &mut Rng) -> Vec<f32> {
    let (mut b0, mut b1, mut b2) = (0.0, 0.0, 0.0);
    let noise: Vec<f64> = (0..samples.len())
        .map(|_| {
            let white = 2.0 * rng.unit() - 1.0;
            b0 = 0.997_65 * b0 + white * 0.099_046;
            b1 = 0.963 * b1 + white * 0.296_516_4;
            b2 = 0.57 * b2 + white * 1.052_691_3;
            b0 + b1 + b2 + white * 0.1848
        })
        .collect();
    let noise_rms = (noise.iter().map(|x| x * x).sum::<f64>() / noise.len().max(1) as f64).sqrt();
    let gain = rms(samples) / 10_f64.powf(snr_db / 20.0) / noise_rms.max(1e-12);
    samples
        .iter()
        .zip(&noise)
        .map(|(&x, &n)| (f64::from(x) + gain * n) as f32)
        .collect()
}

/// `partner` mixed under `samples` at `partner_db` relative RMS level.
pub(crate) fn mixed(samples: &[f32], partner: &[f32], partner_db: f64) -> Vec<f32> {
    let gain = rms(samples) / rms(partner).max(1e-12) * 10_f64.powf(partner_db / 20.0);
    samples
        .iter()
        .enumerate()
        .map(|(index, &x)| {
            let other = partner.get(index).copied().unwrap_or(0.0);
            (f64::from(x) + gain * f64::from(other)) as f32
        })
        .collect()
}

/// Speech at the music's RMS level laid over `span` (seconds).
fn laid_over(samples: &[f32], speech: &[f32], span: (f64, f64)) -> Vec<f32> {
    let gain = rms(samples) / rms(speech).max(1e-12);
    let (from, to) = (seconds_to_index(span.0), seconds_to_index(span.1));
    let mut out = samples.to_vec();
    for (offset, slot) in out.iter_mut().enumerate().take(to).skip(from) {
        if let Some(&voice) = speech.get(offset - from) {
            *slot += (gain * f64::from(voice)) as f32;
        }
    }
    out
}

/// The music in `span` replaced by speech, as when a broadcast cuts away.
fn replaced(samples: &[f32], speech: &[f32], span: (f64, f64)) -> Vec<f32> {
    let gain = rms(samples) / rms(speech).max(1e-12);
    let (from, to) = (seconds_to_index(span.0), seconds_to_index(span.1));
    let mut out = samples.to_vec();
    for (offset, slot) in out.iter_mut().enumerate().take(to).skip(from) {
        *slot = speech
            .get(offset - from)
            .map_or(0.0, |&voice| (gain * f64::from(voice)) as f32);
    }
    out
}

/// The needle jumps forward `SKIP_SECONDS` of output at mid-excerpt.
pub(crate) fn skip(longer: &[f32]) -> Vec<f32> {
    let middle = seconds_to_index(EXCERPT_SECONDS / 2.0);
    let jump = seconds_to_index(SKIP_SECONDS);
    longer[..middle]
        .iter()
        .chain(&longer[(middle + jump).min(longer.len())..])
        .copied()
        .collect()
}

/// Native-speed audio played with a speed rising linearly from `from` to
/// `to` over the excerpt: output time `t` holds source time
/// `from * t + (to - from) * t^2 / (2 T)`.
pub(crate) fn ramp(native: &[f32], from: f64, to: f64) -> Vec<f32> {
    resampled(native, |t| {
        from * t + (to - from) * t * t / (2.0 * EXCERPT_SECONDS)
    })
}

/// Speed `from` until `RIDE_SECONDS / 2` before `at`, rising linearly by
/// `change` until as long after it, then held: source time is the speed
/// integrated over output time.
fn ride(native: &[f32], from: f64, change: f64, at: f64) -> Vec<f32> {
    let begins = at - RIDE_SECONDS / 2.0;
    resampled(native, |t| {
        let rising = (t - begins).clamp(0.0, RIDE_SECONDS);
        let after = (t - begins - RIDE_SECONDS).max(0.0);
        from * t + change * rising * rising / (2.0 * RIDE_SECONDS) + change * after
    })
}

/// An excerpt of native-speed audio whose output time `t` (seconds) holds
/// source time `source_time(t)`. Linear interpolation is enough here: the
/// analysis band ends at 4 kHz, far below the 44.1 kHz rate.
fn resampled(native: &[f32], source_time: impl Fn(f64) -> f64) -> Vec<f32> {
    resampled_over(native, EXCERPT_SECONDS, source_time)
}

/// `resampled` for `seconds` of output.
pub(crate) fn resampled_over(
    native: &[f32],
    seconds: f64,
    source_time: impl Fn(f64) -> f64,
) -> Vec<f32> {
    let rate = f64::from(RENDER_RATE);
    (0..seconds_to_index(seconds))
        .map(|index| {
            let source = source_time(index as f64 / rate) * rate;
            let before = source.floor() as usize;
            let fraction = (source - source.floor()) as f32;
            match (native.get(before), native.get(before + 1)) {
                (Some(&a), Some(&b)) => a + (b - a) * fraction,
                _ => 0.0,
            }
        })
        .collect()
}

/// 12 dB of hard clipping, as from an overdriven mixer.
pub(crate) fn clipped(samples: &[f32]) -> Vec<f32> {
    let peak = samples.iter().fold(0.0_f32, |peak, &x| peak.max(x.abs()));
    let scale = 1.0 / peak.max(1e-9);
    samples
        .iter()
        .map(|&x| (x * scale).clamp(-0.25, 0.25) * 2.0)
        .collect()
}

fn summarise(conditions: &[Condition], queries: &[QueryResult]) -> Vec<Row> {
    let control_hits = |number: usize| -> f64 {
        let hits: Vec<f64> = queries
            .iter()
            .filter(|query| query.condition == Condition::Control.name() && query.number == number)
            .map(|query| f64::from(query.best_hits))
            .collect();
        hits.iter().sum::<f64>() / hits.len().max(1) as f64
    };
    let mut rows = Vec::new();
    for condition in conditions {
        for speed in condition.speeds() {
            let here: Vec<&QueryResult> = queries
                .iter()
                .filter(|query| query.condition == condition.name() && query.speed == speed)
                .collect();
            let indexed: Vec<&&QueryResult> = here.iter().filter(|query| !query.held_out).collect();
            let mut retention: Vec<f64> = indexed
                .iter()
                .map(|query| f64::from(query.best_hits) / control_hits(query.number).max(1.0))
                .collect();
            retention.sort_by(f64::total_cmp);
            let mut seconds: Vec<f64> = here.iter().map(|query| query.search_seconds).collect();
            seconds.sort_by(f64::total_cmp);
            rows.push(Row {
                condition: condition.name(),
                speed,
                indexed: indexed.len(),
                confident: indexed.iter().filter(|query| query.confident).count(),
                possible_or_better: indexed.iter().filter(|query| query.possible).count(),
                partner_confident: indexed
                    .iter()
                    .filter(|query| query.partner_confident)
                    .count(),
                wrong_confident: here.iter().map(|query| query.wrong_confident).sum(),
                wrong_possible: here.iter().map(|query| query.wrong_possible).sum(),
                strongest_wrong_hits: here
                    .iter()
                    .map(|query| query.strongest_wrong_hits)
                    .max()
                    .unwrap_or(0),
                same_title: here.iter().map(|query| query.same_title).sum(),
                median_hit_retention: retention.get(retention.len() / 2).copied().unwrap_or(0.0),
                median_search_seconds: seconds.get(seconds.len() / 2).copied().unwrap_or(0.0),
            });
        }
    }
    rows
}

pub fn print_summary(report: &RobustReport) {
    println!(
        "robustness, seed {}, {}: {INDEXED} indexed and {HELD_OUT} held-out excerpts per row",
        report.seed,
        searched_with(&report.ladder)
    );
    println!(
        "{:<22} {:>6} {:>9} {:>9} {:>8} {:>6} {:>6} {:>7} {:>9} {:>7}",
        "condition",
        "speed",
        "confident",
        "possible",
        "partner",
        "wrong",
        "w.poss",
        "w.max",
        "retention",
        "search"
    );
    for row in &report.rows {
        println!(
            "{:<22} {:>+5.0}% {:>4}/{:<4} {:>4}/{:<4} {:>8} {:>6} {:>6} {:>7} {:>8.0}% {:>6.2}s",
            row.condition,
            (row.speed - 1.0) * 100.0,
            row.confident,
            row.indexed,
            row.possible_or_better,
            row.indexed,
            row.partner_confident,
            row.wrong_confident,
            row.wrong_possible,
            row.strongest_wrong_hits,
            row.median_hit_retention * 100.0,
            row.median_search_seconds
        );
    }
    println!(
        "same-title credits (ADR 0022): {}",
        report.rows.iter().map(|row| row.same_title).sum::<usize>()
    );
}

#[cfg(test)]
mod tests {
    use gunfinger_core::confidence::Evidence;
    use gunfinger_core::index::AssetId;
    use gunfinger_core::speed::{self, SpeedRatio};

    use super::*;

    #[test]
    fn the_broadcast_parts_are_the_stages_of_the_broadcast_chain() {
        let stage = |part: BroadcastPart| part.filter().to_owned();
        assert_eq!(
            [
                stage(BroadcastPart::SlowCompressor),
                stage(BroadcastPart::FastCompressor),
                stage(BroadcastPart::Limiter),
            ]
            .join(","),
            BROADCAST
        );
        assert_eq!(
            stage(BroadcastPart::WithoutFast),
            [
                stage(BroadcastPart::SlowCompressor),
                stage(BroadcastPart::Limiter),
            ]
            .join(",")
        );
    }

    fn empty_result() -> QueryResult {
        QueryResult {
            condition: String::from("control"),
            speed: 0.0,
            number: 0,
            asset: String::from("own.mp3"),
            held_out: false,
            best_hits: 0,
            best_windows: 0,
            best_speed: 0.0,
            confident: false,
            possible: false,
            partner_confident: false,
            wrong_confident: 0,
            wrong_possible: 0,
            strongest_wrong_hits: 0,
            same_title: 0,
            search_seconds: 0.0,
            verified: Vec::new(),
            stereo: None,
            pooled: None,
        }
    }

    fn confident_detection() -> Detection {
        Detection {
            asset: AssetId(0),
            start_seconds: 0.0,
            end_seconds: 30.0,
            track_start_seconds: 60.0,
            track_end_seconds: 90.0,
            speed: SpeedRatio(1.01),
            playback: speed::Playback::Turntable,
            evidence: Evidence::new(3, 600),
        }
    }

    fn files(paths: &[&str]) -> BTreeSet<String> {
        paths.iter().map(|&path| path.to_owned()).collect()
    }

    #[test]
    fn a_file_is_the_queries_own_its_titles_its_partners_or_other() {
        let own = files(&["own.mp3"]);
        let own_title = files(&["version.mp3"]);
        let partner = files(&["partner.mp3"]);
        let role = |asset| Role::of(asset, &own, &own_title, &partner);

        assert_eq!(role("own.mp3"), Role::Own);
        assert_eq!(role("version.mp3"), Role::SameTitle);
        assert_eq!(role("partner.mp3"), Role::Partner);
        assert_eq!(role("unrelated.mp3"), Role::Other);
    }

    #[test]
    fn a_confident_same_title_detection_is_counted_apart_and_not_wrong() {
        let mut result = empty_result();

        let wrong = count(
            &mut result,
            Role::SameTitle,
            "version.mp3",
            &confident_detection(),
        );

        assert!(wrong.is_none());
        assert_eq!(result.same_title, 1);
        assert!(!result.confident && !result.possible);
        assert_eq!((result.best_hits, result.wrong_confident), (0, 0));
        assert_eq!(result.strongest_wrong_hits, 0);
    }

    #[test]
    fn a_confident_detection_of_another_title_is_wrong() {
        let mut result = empty_result();

        let wrong = count(
            &mut result,
            Role::Other,
            "unrelated.mp3",
            &confident_detection(),
        )
        .unwrap();

        assert_eq!((wrong.asset.as_str(), wrong.hits), ("unrelated.mp3", 600));
        assert_eq!(wrong.level, Level::Confident);
        assert_eq!((result.wrong_confident, result.same_title), (1, 0));
        assert_eq!(result.strongest_wrong_hits, 600);
    }

    #[test]
    fn the_own_recordings_detection_sets_the_best_and_the_levels() {
        let mut result = empty_result();

        let wrong = count(&mut result, Role::Own, "own.mp3", &confident_detection());

        assert!(wrong.is_none());
        assert!(result.confident && result.possible);
        assert_eq!((result.best_hits, result.best_windows), (600, 3));
        assert_eq!(result.best_speed, 1.01);
        assert_eq!(result.same_title, 0);
    }

    #[test]
    fn a_skip_drops_the_skipped_span() {
        let rate = f64::from(RENDER_RATE);
        let longer: Vec<f32> = (0..seconds_to_index(EXCERPT_SECONDS + SKIP_SECONDS))
            .map(|index| (index as f64 / rate) as f32)
            .collect();

        let skipped = skip(&longer);

        let middle = seconds_to_index(EXCERPT_SECONDS / 2.0);
        assert_eq!(skipped.len(), seconds_to_index(EXCERPT_SECONDS));
        assert!((f64::from(skipped[middle]) - (EXCERPT_SECONDS / 2.0 + SKIP_SECONDS)).abs() < 1e-3);
    }

    #[test]
    fn a_ramp_at_constant_speed_reads_the_source_at_that_speed() {
        let rate = f64::from(RENDER_RATE);
        let native: Vec<f32> = (0..seconds_to_index(40.0))
            .map(|index| (index as f64 / rate) as f32)
            .collect();

        let played = ramp(&native, 1.03, 1.03);

        let at_ten = seconds_to_index(10.0);
        assert!((f64::from(played[at_ten]) - 10.3).abs() < 1e-3);
    }

    #[test]
    fn a_ride_inside_holds_one_speed_before_it_and_another_after_it() {
        let rate = f64::from(RENDER_RATE);
        let native: Vec<f32> = (0..seconds_to_index(40.0))
            .map(|index| (index as f64 / rate) as f32)
            .collect();
        let source_at = |played: &[f32], seconds: f64| f64::from(played[seconds_to_index(seconds)]);

        let played = ride(&native, 1.03, 0.02, 15.0);

        // Before 13.5 s at 1.03; from 16.5 s at 1.05, 0.03 s further on
        // for the ramp's mean excess of 0.01 over 3 s.
        assert!((source_at(&played, 10.0) - 10.3).abs() < 1e-3);
        assert!((source_at(&played, 15.0) - (15.45 + 0.02 * 1.5 * 1.5 / 6.0)).abs() < 1e-3);
        assert!((source_at(&played, 20.0) - (20.6 + 0.03 + 0.02 * 3.5)).abs() < 1e-3);
        let speed_after = (source_at(&played, 29.0) - source_at(&played, 19.0)) / 10.0;
        assert!((speed_after - 1.05).abs() < 1e-4, "{speed_after}");
    }

    #[test]
    fn rides_inside_run_only_when_named() {
        let names: Vec<String> = RIDES_INSIDE.iter().map(|ride| ride.name()).collect();

        assert_eq!(
            names,
            [
                "ride-1pct-at-15s",
                "ride-2pct-at-15s",
                "ride-3pct-at-15s",
                "ride-2pct-at-24s"
            ]
        );
        assert!(
            CONDITIONS
                .iter()
                .all(|condition| !matches!(condition, Condition::Ride { .. }))
        );
    }

    #[test]
    fn stereo_faults_run_only_when_named() {
        let names: Vec<String> = STEREO_FAULTS.iter().map(|fault| fault.name()).collect();

        assert_eq!(
            names,
            [
                "stereo-control",
                "stereo-inverted",
                "stereo-silent",
                "stereo-noise-snr-10db",
                "stereo-noise-snr-0db",
                "stereo-noise-snr--10db",
                "stereo-delay-0.2ms",
                "stereo-delay-1ms",
                "stereo-delay-5ms"
            ]
        );
        assert!(
            chosen(&[])
                .iter()
                .all(|condition| !matches!(condition, Condition::Stereo(_)))
        );
        assert_eq!(
            chosen(&[String::from("stereo-inverted")]),
            [Condition::Control, Condition::Stereo(Fault::Inverted)]
        );
    }

    #[test]
    fn a_fault_changes_the_right_channel_only() {
        let left: Vec<f32> = (0..44_100)
            .map(|index| (index as f32 * 0.05).sin() * 0.5)
            .collect();
        let right: Vec<f32> = (0..44_100)
            .map(|index| (index as f32 * 0.03).cos() * 0.4)
            .collect();
        let source = Stereo {
            left: left.clone(),
            right: right.clone(),
        };
        let fault = |fault| faulted(source.clone(), fault, &mut Rng::new(1));

        let inverted = fault(Fault::Inverted);
        let silent = fault(Fault::Silent);
        let noisy = fault(Fault::Noise { snr_db: 0 });
        let late = fault(Fault::Delay { milliseconds: 1.0 });

        assert_eq!(fault(Fault::Unchanged), source);
        for stereo in [&inverted, &silent, &noisy, &late] {
            assert_eq!(stereo.left, left);
            assert_eq!(stereo.right.len(), right.len());
        }
        assert!(inverted.right.iter().zip(&right).all(|(a, b)| *a == -b));
        assert!(silent.right.iter().all(|&x| x == 0.0));
        let noise: Vec<f32> = noisy.right.iter().zip(&right).map(|(a, b)| a - b).collect();
        let snr = 20.0 * (rms(&right) / rms(&noise)).log10();
        assert!(snr.abs() < 0.01, "{snr}");
        assert!(late.right[..44].iter().all(|&x| x == 0.0));
        assert_eq!(late.right[44..], right[..right.len() - 44]);
    }

    #[test]
    fn delays_round_to_the_nearest_sample() {
        assert_eq!(delay_samples(0.2), 9);
        assert_eq!(delay_samples(1.0), 44);
        assert_eq!(delay_samples(5.0), 221);
        assert_eq!(delayed(&[1.0, 2.0, 3.0], 5), [0.0, 0.0, 0.0]);
    }

    #[test]
    fn an_inverted_channel_survives_the_stereo_render_and_cancels_in_the_downmix() {
        let dir =
            std::env::temp_dir().join(format!("gunfinger-robust-stereo-{}", std::process::id()));
        fs::create_dir_all(&dir).unwrap();
        let source = dir.join("tone.wav");
        let generated = Command::new("ffmpeg")
            .args(["-nostdin", "-v", "error", "-y", "-f", "lavfi", "-i"])
            .arg("aevalsrc=0.5*sin(440*2*PI*t)|0.5*sin(440*2*PI*t):s=44100:d=4")
            .arg(&source)
            .status()
            .is_ok_and(|status| status.success());
        if !generated {
            eprintln!("skipped: ffmpeg cannot generate audio here");
            return;
        }
        let output = dir.join("inverted.wav");

        let stereo = render_stereo_samples(&source, 1.0, 2.0, Playback::Turntable(1.0)).unwrap();
        let inverted = faulted(stereo, Fault::Inverted, &mut Rng::new(1)).limited();
        encode_stereo(&inverted, Encoding::Lossless, &output).unwrap();

        let decoded = decode_stereo(&output, 8_000).unwrap();
        let downmix = QueryChannels::Downmix.decode(&output, 8_000).unwrap();
        let side = QueryChannels::Side.decode(&output, 8_000).unwrap();
        assert!((15_900..=16_100).contains(&decoded.left.len()));
        assert!(rms(&decoded.left) > 0.3, "{}", rms(&decoded.left));
        assert!(
            side_to_mid_db(&decoded) > 60.0,
            "{}",
            side_to_mid_db(&decoded)
        );
        assert!(rms(&downmix) < 1e-3, "{}", rms(&downmix));
        assert!(rms(&side) > 0.3, "{}", rms(&side));
        fs::remove_dir_all(&dir).ok();
    }

    #[test]
    fn speech_comes_from_say_on_macos_and_espeak_ng_on_linux() {
        let dir = Path::new("/work/robust/seed-1");
        let parts = |command: &Command| -> Vec<String> {
            std::iter::once(command.get_program())
                .chain(command.get_args())
                .map(|part| part.to_string_lossy().into_owned())
                .collect()
        };

        let (say, aiff) = speech_synthesis(Platform::MacOs, dir);
        let (espeak, wav) = speech_synthesis(Platform::Linux, dir);

        assert_eq!(aiff, dir.join("speech.aiff"));
        assert_eq!(
            parts(&say),
            ["say", "-o", "/work/robust/seed-1/speech.aiff", SPEECH]
        );
        assert_eq!(wav, dir.join("speech.wav"));
        assert_eq!(
            parts(&espeak),
            ["espeak-ng", "-w", "/work/robust/seed-1/speech.wav", SPEECH]
        );
    }

    #[test]
    fn noise_is_added_at_the_requested_level() {
        let tone: Vec<f32> = (0..44_100)
            .map(|index| (index as f32 * 0.05).sin() * 0.5)
            .collect();

        let noisy = with_noise(&tone, 10.0, &mut Rng::new(1));

        let noise: Vec<f32> = noisy.iter().zip(&tone).map(|(a, b)| a - b).collect();
        let snr = 20.0 * (rms(&tone) / rms(&noise)).log10();
        assert!((snr - 10.0).abs() < 0.01);
    }
}
