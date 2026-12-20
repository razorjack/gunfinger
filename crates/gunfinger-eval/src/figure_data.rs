//! Data for the website's figures (brief 147): what the two engines
//! compute for one real excerpt, written as small JSON files that a page
//! can draw without running an engine.
//!
//! `figure-data speed` takes one file and one excerpt of it. The file
//! alone is the library: the ladder's index of its peaks and the invariant
//! engine's index of its event points (research base R, `query-dense+quota-40`).
//! The excerpt is rendered at a series of playbacks with the harness's
//! renderer (`render_samples_as_indexed`, as `event-survival` renders), and
//! each render is analysed and searched by the engines' own code:
//!
//! - the ladder: `speed::Rung::points` and `hash::for_each_pair` on every
//!   rung of the 82, the hashes looked up with `Index::postings`; each
//!   rung searched alone by `search::trace_with` for the hits its lines
//!   hold; the full ladder searched by `search::trace_with` with the
//!   default matcher for the detection;
//! - the invariant engine: `FrontEnd::events` and `invariant::fingerprints`,
//!   every fingerprint looked up with `Index::near`, the search by
//!   `invariant::search_traced_on_grid` for its lines and detection. Which
//!   fingerprints a line holds is found by searching that window again
//!   without each fingerprint that has a hit: a fingerprint holds as many
//!   of the window's line hits as fall without it, at most one per posting
//!   it met. No part of the fit is computed here.
//!
//! The excerpt is always the same stretch of the source: a render at speed
//! `s` lasts `seconds / s`.
//!
//! What is computed here, for display only and named as such in the
//! README: which reference peaks, event points and pairs a render keeps
//! (a query point within a tolerance of where the reference point should
//! land), the offset of the render's timeline, which of a held
//! fingerprint's postings are marked as the line's (the engine does not
//! report membership), and the pooled pictures of both spectra.

use std::collections::{HashMap, HashSet};
use std::fs;
use std::path::{Path, PathBuf};

use gunfinger_core::confidence::Confidence;
use gunfinger_core::decode::{Excerpt, decode};
use gunfinger_core::hash::{MAX_DELTA_FRAMES, PairHash, Point, for_each_pair, pair_hash, targets};
use gunfinger_core::index::Index;
use gunfinger_core::invariant::hash::{EventPoint, reference_triplets};
use gunfinger_core::invariant::transform::Transform;
use gunfinger_core::invariant::{
    self, Fingerprint, FrontEnd, Index as InvariantIndex, Options as InvariantOptions,
    Profile as InvariantProfile, SpeedGrid, SpeedRange, TracedLine,
};
use gunfinger_core::library::{Asset, Timestamp};
use gunfinger_core::parallel::map_in_order;
use gunfinger_core::peaks::{Peak, extract_peaks};
use gunfinger_core::profile::Profile;
use gunfinger_core::search::{self, Detection, Matcher, WINDOW_SECONDS};
use gunfinger_core::spectrogram::{Signal, decibels, for_each_power_frame};
use gunfinger_core::speed::{Playback as RungPlayback, Rung};
use gunfinger_core::store::{PeakRecord, RecordHeader};
use serde::Serialize;
use serde_json::Value;

use crate::harness::Ladder;
use crate::invariant::variant::profile_of;
use crate::render::{Encoding, Playback, encode, limited, render_samples_as_indexed};
use crate::rng::Rng;
use crate::robust::{BASS_KILL, HIGH_PASS_1K, LOW_PASS_2K, with_noise};

/// The research base R (design note, section 43).
pub const INVARIANT_VARIANT: &str = "query-dense+quota-40";
/// The opt-in wider range of slopes searched beside R's default (session
/// 100's range).
pub const WIDE_SPEEDS: (f64, f64) = (0.80, 1.25);
/// Speeds and tempos rendered: the ladder's range in steps of 1% and a few
/// beyond it.
pub const SPEEDS: [f64; 23] = [
    0.85, 0.88, 0.90, 0.92, 0.93, 0.94, 0.95, 0.96, 0.97, 0.98, 0.99, 1.00, 1.01, 1.02, 1.03, 1.04,
    1.05, 1.06, 1.07, 1.08, 1.10, 1.12, 1.15,
];
/// The turntable speed the damaged renders are played at: `robust`'s
/// second speed.
pub const DAMAGE_SPEED: f64 = 1.03;
/// The seed of the pink noise.
const NOISE_SEED: u64 = 147;
/// A reference peak is kept when a query peak lands within this many
/// frames and bins of it (display only).
const PEAK_TOLERANCE: f64 = 1.0;
/// A reference event point is kept when a query event point lands within
/// this many steps and bins of it (display only).
const EVENT_TOLERANCE_STEPS: f64 = 2.0;
const EVENT_TOLERANCE_BINS: f64 = 1.0;
/// A pair hash meets its reference at the alignment when the anchors lie
/// within this many frames of it (display only; the ladder's lines span 2
/// frames either way).
const PAIR_TOLERANCE_FRAMES: f64 = 2.0;
/// The render's offset is looked for this far either side of the nominal
/// alignment, in frames.
const OFFSET_SEARCH_FRAMES: i64 = 64;
/// Pooling of the pictures: frames and bins of the STFT, steps and bins of
/// the constant-Q transform, pooled by their largest value.
pub const STFT_POOL: (usize, usize) = (2, 4);
pub const CQT_POOL: (usize, usize) = (4, 3);
/// The levels the pictures span, in dB, mapped to 0-255.
pub const STFT_DB: (f32, f32) = (-30.0, 50.0);
pub const CQT_DB: (f32, f32) = (-90.0, -10.0);

/// One render of the excerpt.
#[derive(Debug, Clone, Copy, PartialEq)]
pub enum Damage {
    None,
    PinkNoise(i32),
    LowPass2k,
    HighPass1k,
    BassKill,
}

impl Damage {
    fn name(self) -> String {
        match self {
            Damage::None => String::from("none"),
            Damage::PinkNoise(snr) => format!("pink-noise-snr-{snr}db"),
            Damage::LowPass2k => String::from("low-pass-2khz"),
            Damage::HighPass1k => String::from("high-pass-1khz"),
            Damage::BassKill => String::from("bass-kill-26db"),
        }
    }

    fn filter(self) -> Option<&'static str> {
        match self {
            Damage::LowPass2k => Some(LOW_PASS_2K),
            Damage::HighPass1k => Some(HIGH_PASS_1K),
            Damage::BassKill => Some(BASS_KILL),
            Damage::None | Damage::PinkNoise(_) => None,
        }
    }
}

/// The renders, in the order they are written.
pub fn conditions() -> Vec<(Playback, Damage)> {
    let mut all: Vec<(Playback, Damage)> = SPEEDS
        .iter()
        .map(|&speed| (Playback::Turntable(speed), Damage::None))
        .collect();
    all.extend(
        SPEEDS
            .iter()
            .map(|&tempo| (Playback::KeyLocked(tempo), Damage::None)),
    );
    for damage in [
        Damage::PinkNoise(6),
        Damage::PinkNoise(0),
        Damage::PinkNoise(-6),
        Damage::LowPass2k,
        Damage::HighPass1k,
        Damage::BassKill,
    ] {
        all.push((Playback::Turntable(DAMAGE_SPEED), damage));
    }
    all
}

/// The engines' views of the reference: its whole file indexed, the
/// excerpt's part of it kept for display.
pub struct Reference {
    pub peaks: Vec<Peak>,
    pub ladder_index: Index,
    pub events: Vec<Peak>,
    pub invariant_index: InvariantIndex,
    pub profile: InvariantProfile,
}

impl Reference {
    pub fn of(samples: &[f32], path: &str, jobs: usize) -> Result<Reference, String> {
        let ladder = Profile::CURRENT;
        let profile = profile_of(INVARIANT_VARIANT)?;
        let front_end = FrontEnd::new(profile);
        let peaks = extract_peaks(samples, &ladder);
        let events = front_end.events(samples, jobs);
        let seconds = samples.len() as f64 / f64::from(ladder.sample_rate);
        let ladder_index = Matcher::Fitted.index(
            Index::build(&[record(path, &ladder.id(), seconds, peaks.clone())])
                .map_err(|error| error.to_string())?,
        );
        let invariant_index = InvariantIndex::build(
            &[record(path, &profile.id(), seconds, events.clone())],
            &profile,
        )
        .map_err(|error| error.to_string())?;
        Ok(Reference {
            peaks,
            ladder_index,
            events,
            invariant_index,
            profile,
        })
    }
}

fn record(path: &str, profile: &str, seconds: f64, peaks: Vec<Peak>) -> PeakRecord {
    PeakRecord {
        header: RecordHeader {
            profile: profile.to_owned(),
            source: Asset {
                path: path.to_owned(),
                size: 0,
                modified: Timestamp {
                    seconds: 0,
                    nanos: 0,
                },
            },
            duration_seconds: seconds,
        },
        peaks,
    }
}

/// The excerpt in each engine's units: frames of the STFT, steps of the
/// constant-Q transform.
#[derive(Debug, Clone, Copy, Serialize)]
pub struct Span {
    pub start_seconds: f64,
    pub seconds: f64,
    pub first_frame: usize,
    pub frames: usize,
    pub first_step: usize,
    pub steps: usize,
}

impl Span {
    pub fn new(start_seconds: f64, seconds: f64, profile: &InvariantProfile) -> Span {
        let ladder = Profile::CURRENT;
        Span {
            start_seconds,
            seconds,
            first_frame: ladder.frames(start_seconds).round() as usize,
            frames: ladder.frames(seconds).round() as usize,
            first_step: profile.steps(start_seconds).round() as usize,
            steps: profile.steps(seconds).round() as usize,
        }
    }

    fn holds_frame(&self, frame: f64) -> bool {
        let first = self.first_frame as f64;
        (first..first + self.frames as f64).contains(&frame)
    }

    fn holds_step(&self, step: f64) -> bool {
        let first = self.first_step as f64;
        (first..first + self.steps as f64).contains(&step)
    }
}

/// A picture of a spectrum: `rows` bins by `columns` times, row-major from
/// the lowest bin, one byte a value, base64.
#[derive(Debug, Clone, Serialize, PartialEq)]
pub struct Picture {
    pub columns: usize,
    pub rows: usize,
    pub pool_times: usize,
    pub pool_bins: usize,
    pub db_low: f32,
    pub db_high: f32,
    pub base64: String,
}

impl Picture {
    /// `frames[t][b]` levels in dB, pooled by their largest value over
    /// `pool` times and bins, the first `bins` bins kept.
    pub fn pooled(
        frames: &[Vec<f32>],
        bins: usize,
        pool: (usize, usize),
        db: (f32, f32),
    ) -> Picture {
        let columns = frames.len() / pool.0;
        let rows = bins / pool.1;
        let mut bytes = vec![0_u8; columns * rows];
        for column in 0..columns {
            for row in 0..rows {
                let mut loudest = f32::NEG_INFINITY;
                for frame in &frames[column * pool.0..(column + 1) * pool.0] {
                    for &level in &frame[row * pool.1..(row + 1) * pool.1] {
                        loudest = loudest.max(level);
                    }
                }
                bytes[row * columns + column] = level_byte(loudest, db);
            }
        }
        Picture {
            columns,
            rows,
            pool_times: pool.0,
            pool_bins: pool.1,
            db_low: db.0,
            db_high: db.1,
            base64: base64(&bytes),
        }
    }
}

fn level_byte(level: f32, (low, high): (f32, f32)) -> u8 {
    if !level.is_finite() {
        return 0;
    }
    ((level - low) / (high - low) * 255.0)
        .clamp(0.0, 255.0)
        .round() as u8
}

/// Standard base64 with padding.
pub fn base64(bytes: &[u8]) -> String {
    const TABLE: &[u8; 64] = b"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
    let mut text = String::with_capacity(bytes.len().div_ceil(3) * 4);
    for chunk in bytes.chunks(3) {
        let value = chunk.iter().enumerate().fold(0_u32, |value, (i, &byte)| {
            value | u32::from(byte) << (16 - 8 * i)
        });
        for i in 0..4 {
            if i <= chunk.len() {
                text.push(char::from(TABLE[(value >> (18 - 6 * i) & 63) as usize]));
            } else {
                text.push('=');
            }
        }
    }
    text
}

/// The STFT of the excerpt in dB, frame by frame, as the ladder's peak
/// picker sees it (`for_each_power_frame`, the profile's window and hop).
pub fn stft_levels(samples: &[f32], span: &Span) -> Vec<Vec<f32>> {
    let ladder = Profile::CURRENT;
    let start = span.first_frame * ladder.hop;
    let end =
        ((span.first_frame + span.frames - 1) * ladder.hop + ladder.fft_size).min(samples.len());
    let mut levels = Vec::with_capacity(span.frames);
    for_each_power_frame(Signal::Mono(&samples[start..end]), &ladder, |frame| {
        levels.push(frame.iter().map(|&power| decibels(power)).collect());
    });
    levels.truncate(span.frames);
    levels
}

/// The constant-Q energies of the excerpt in dB, step by step
/// (`Transform::for_each_step`). The event points are picked on these
/// energies after the picker's own smoothing, which is not shown.
pub fn cqt_levels(samples: &[f32], span: &Span, profile: &InvariantProfile) -> Vec<Vec<f32>> {
    let transform = Transform::new(profile);
    let mut levels = Vec::with_capacity(span.steps);
    transform.for_each_step(
        samples,
        span.first_step..span.first_step + span.steps,
        |energies| {
            levels.push(energies.iter().map(|&energy| decibels(energy)).collect());
        },
    );
    levels
}

/// The reference's part that the figure draws.
#[derive(Debug, Serialize)]
pub struct ReferenceView {
    pub span: Span,
    pub stft: Picture,
    /// `[frame, bin, dB]` of each peak in the excerpt, frames counted from
    /// the excerpt's first frame.
    pub peaks: Vec<[f64; 3]>,
    /// `[anchor, target, hash]`: positions in `peaks` and the packed hash.
    pub pairs: Vec<[u32; 3]>,
    pub cqt: Picture,
    /// `[step, bin, dB]` of each event point in the excerpt, steps counted
    /// from the excerpt's first step.
    pub events: Vec<[f64; 3]>,
    /// `[anchor, partner, partner, hash]`: positions in `events` and the
    /// packed hash, for each triplet the index holds whose three points lie
    /// in the excerpt.
    pub triplets: Vec<[u32; 4]>,
    /// Counts over the whole file, as the indexes hold it.
    pub file_peaks: usize,
    pub file_events: usize,
    pub file_triplets: usize,
}

/// The excerpt's peaks (positions in `reference.peaks`) and pairs.
fn excerpt_peaks(reference: &Reference, span: &Span) -> Vec<usize> {
    (0..reference.peaks.len())
        .filter(|&i| span.holds_frame(reference.peaks[i].frame))
        .collect()
}

fn excerpt_events(reference: &Reference, span: &Span) -> Vec<usize> {
    (0..reference.events.len())
        .filter(|&i| span.holds_step(reference.events[i].frame))
        .collect()
}

/// The pairs of the excerpt's peaks, as positions in `kept` (the
/// excerpt's peaks), with their hash: every pair whose anchor and target
/// both lie in the excerpt.
fn excerpt_pairs(points: &[Point], kept: &[usize]) -> Vec<(u32, u32, PairHash)> {
    let position: HashMap<usize, u32> = kept
        .iter()
        .enumerate()
        .map(|(at, &i)| (i, at as u32))
        .collect();
    let mut pairs = Vec::new();
    for &anchor in kept {
        for target in targets(points, anchor).take(gunfinger_core::hash::FAN_OUT) {
            if let Some(&to) = position.get(&target) {
                pairs.push((
                    position[&anchor],
                    to,
                    pair_hash(points[anchor], points[target]),
                ));
            }
        }
    }
    pairs
}

pub fn reference_view(samples: &[f32], reference: &Reference, span: Span) -> ReferenceView {
    let ladder = Profile::CURRENT;
    let points: Vec<Point> = reference.peaks.iter().map(Point::from).collect();
    let kept = excerpt_peaks(reference, &span);
    let pairs = excerpt_pairs(&points, &kept);
    let event_points: Vec<EventPoint> = reference.events.iter().map(EventPoint::from).collect();
    let kept_events = excerpt_events(reference, &span);
    let event_position: HashMap<(u32, u16), u32> = kept_events
        .iter()
        .enumerate()
        .map(|(at, &i)| ((event_points[i].step, event_points[i].bin), at as u32))
        .collect();
    let all_triplets = reference_triplets(&event_points, &reference.profile);
    let triplets = all_triplets
        .iter()
        .filter_map(|triplet| {
            let at = |point: &EventPoint| event_position.get(&(point.step, point.bin)).copied();
            Some([
                at(&triplet.0[0])?,
                at(&triplet.0[1])?,
                at(&triplet.0[2])?,
                triplet.hash(&reference.profile).0,
            ])
        })
        .collect();
    let first_frame = span.first_frame as f64;
    let first_step = span.first_step as f64;
    ReferenceView {
        span,
        stft: Picture::pooled(
            &stft_levels(samples, &span),
            ladder.fft_size / 2,
            STFT_POOL,
            STFT_DB,
        ),
        peaks: kept
            .iter()
            .map(|&i| {
                let peak = reference.peaks[i];
                [
                    peak.frame - first_frame,
                    f64::from(peak.bin),
                    f64::from(peak.magnitude),
                ]
            })
            .collect(),
        pairs: pairs.iter().map(|&(a, b, hash)| [a, b, hash.0]).collect(),
        cqt: Picture::pooled(
            &cqt_levels(samples, &span, &reference.profile),
            reference.profile.bins,
            CQT_POOL,
            CQT_DB,
        ),
        events: kept_events
            .iter()
            .map(|&i| {
                let event = reference.events[i];
                [
                    event.frame - first_step,
                    f64::from(event.bin),
                    f64::from(event.magnitude - invariant::events::LEVEL_ORIGIN_DB),
                ]
            })
            .collect(),
        triplets,
        file_peaks: reference.peaks.len(),
        file_events: reference.events.len(),
        file_triplets: all_triplets.len(),
    }
}

/// What one rung of the ladder makes of a render.
#[derive(Debug, Serialize, PartialEq)]
pub struct RungView {
    pub playback: &'static str,
    pub speed: f64,
    /// Query pairs at this rung, and those whose hash the file's index
    /// holds anywhere.
    pub pairs: usize,
    pub hash_hits: usize,
    /// Of those, the pairs whose reference anchor lies at the render's
    /// alignment (display: `PAIR_TOLERANCE_FRAMES`).
    pub aligned: usize,
    /// The hits of the lines `search::trace_with` finds on this rung alone,
    /// the strongest line of each window, and their sum.
    pub line_hits_by_window: Vec<u32>,
    pub line_hits: u32,
}

/// A detection as the figure shows it.
#[derive(Debug, Serialize, PartialEq)]
pub struct DetectionView {
    pub playback: &'static str,
    pub speed: f64,
    pub hits: u32,
    pub windows: u32,
    pub start_seconds: f64,
    pub end_seconds: f64,
    pub track_start_seconds: f64,
    pub track_end_seconds: f64,
    /// The hits of each window of the detection's chain (first pass for
    /// the ladder, the lines for the invariant engine).
    pub chain: Vec<[u32; 2]>,
}

fn playback_name(playback: RungPlayback) -> &'static str {
    match playback {
        RungPlayback::Turntable => "turntable",
        RungPlayback::KeyLocked => "key-locked",
    }
}

fn detection_view(detection: &Detection, chain: Vec<[u32; 2]>) -> DetectionView {
    DetectionView {
        playback: playback_name(detection.playback),
        speed: detection.speed.0,
        hits: detection.evidence.hits,
        windows: detection.evidence.windows,
        start_seconds: detection.start_seconds,
        end_seconds: detection.end_seconds,
        track_start_seconds: detection.track_start_seconds,
        track_end_seconds: detection.track_end_seconds,
        chain,
    }
}

/// The ladder's view of one render.
#[derive(Debug, Serialize)]
pub struct LadderView {
    pub query_peaks: usize,
    /// The render's offset from the nominal alignment, in frames, as the
    /// mode of the hashes' anchor differences at the best rung (display),
    /// measured only when the full ladder finds a detection; 0 otherwise.
    pub offset_frames: f64,
    pub offset_measured: bool,
    /// The rung with the most line hits, and the rung at the render's own
    /// speed nearest the turntable's 1.00.
    pub best_rung: usize,
    pub rungs: Vec<RungView>,
    /// For each pair of the reference view, whether a query pair with its
    /// hash lies at the alignment on the best rung, and on the turntable
    /// rung at 1.00, as strings of `0` and `1`.
    pub pairs_kept_best_rung: String,
    pub pairs_kept_native_rung: String,
    /// For each peak of the reference view, whether a query peak at the
    /// best rung lands on it (display).
    pub peaks_kept: String,
    /// The full ladder searched with the default matcher; `None` when it
    /// finds nothing.
    pub detection: Option<DetectionView>,
}

/// Each rung's query pairs and hash hits against the file's index.
struct RungPairs {
    points: Vec<Point>,
    /// `(hash, anchor frame, target)` of each query pair.
    pairs: Vec<(PairHash, f64)>,
}

fn rung_pairs(rung: Rung, samples: &[f32]) -> RungPairs {
    let points = rung.points(samples, &Profile::CURRENT);
    let mut pairs = Vec::new();
    for_each_pair(&points, |hash, anchor| {
        pairs.push((hash, points[anchor].frame));
    });
    RungPairs { points, pairs }
}

/// The reference anchor frames of each hash of the file.
fn reference_anchors(reference: &Reference) -> HashMap<PairHash, Vec<f64>> {
    let points: Vec<Point> = reference.peaks.iter().map(Point::from).collect();
    let mut anchors: HashMap<PairHash, Vec<f64>> = HashMap::new();
    for_each_pair(&points, |hash, anchor| {
        anchors.entry(hash).or_default().push(points[anchor].frame);
    });
    anchors
}

/// The offset, in whole frames, at which most query anchors meet a
/// reference anchor of their hash, within `OFFSET_SEARCH_FRAMES` of
/// `nominal`; ties go to the offset nearest `nominal`.
fn mode_offset(
    pairs: &[(PairHash, f64)],
    anchors: &HashMap<PairHash, Vec<f64>>,
    nominal: f64,
) -> Option<f64> {
    let mut counts: HashMap<i64, usize> = HashMap::new();
    for (hash, frame) in pairs {
        for reference in anchors.get(hash).into_iter().flatten() {
            let delta = (reference - frame - nominal).round() as i64;
            if delta.abs() <= OFFSET_SEARCH_FRAMES {
                *counts.entry(delta).or_default() += 1;
            }
        }
    }
    counts
        .into_iter()
        .max_by_key(|&(delta, count)| (count, -delta.abs()))
        .map(|(delta, _)| nominal + delta as f64)
}

fn aligned_count(
    pairs: &[(PairHash, f64)],
    anchors: &HashMap<PairHash, Vec<f64>>,
    offset: f64,
) -> usize {
    pairs
        .iter()
        .filter(|(hash, frame)| {
            anchors.get(hash).is_some_and(|references| {
                references
                    .iter()
                    .any(|reference| (reference - frame - offset).abs() <= PAIR_TOLERANCE_FRAMES)
            })
        })
        .count()
}

fn bits(flags: impl Iterator<Item = bool>) -> String {
    flags.map(|kept| if kept { '1' } else { '0' }).collect()
}

/// The windows of a trace's lines of one rung: the strongest line's hits
/// in each window.
fn strongest_by_window(trace: &search::Trace) -> Vec<u32> {
    let windows = trace
        .lines
        .iter()
        .map(|line| line.window + 1)
        .max()
        .unwrap_or(0);
    let mut hits = vec![0; windows as usize];
    for line in &trace.lines {
        let at = &mut hits[line.window as usize];
        *at = (*at).max(line.hits);
    }
    hits
}

pub fn ladder_view(
    reference: &Reference,
    view: &ReferenceView,
    samples: &[f32],
    jobs: usize,
) -> LadderView {
    let profile = Profile::CURRENT;
    let anchors = reference_anchors(reference);
    let nominal = view.span.first_frame as f64;
    let rungs = Ladder::Both.rungs(0);
    let options = Matcher::Fitted.options();
    let measured: Vec<(RungPairs, RungView)> = map_in_order(&rungs, jobs, |&rung| {
        let made = rung_pairs(rung, samples);
        let hash_hits = made
            .pairs
            .iter()
            .filter(|(hash, _)| !reference.ladder_index.postings(*hash).is_empty())
            .count();
        let trace = search::trace_with(
            &reference.ladder_index,
            samples,
            &profile,
            &[rung],
            1,
            options,
            |_, _| {},
        );
        let line_hits_by_window = strongest_by_window(&trace);
        let rung_view = RungView {
            playback: playback_name(rung.playback()),
            speed: rung.speed().0,
            pairs: made.pairs.len(),
            hash_hits,
            aligned: 0,
            line_hits: line_hits_by_window.iter().sum(),
            line_hits_by_window,
        };
        (made, rung_view)
    });
    let best_rung = (0..measured.len())
        .max_by_key(|&i| (measured[i].1.line_hits, std::cmp::Reverse(i)))
        .unwrap_or(0);
    let trace = search::trace_with(
        &reference.ladder_index,
        samples,
        &profile,
        &rungs,
        jobs,
        options,
        |_, _| {},
    );
    // Without a detection there is no alignment to measure the offset at.
    let measured_offset = if trace.detections.is_empty() {
        None
    } else {
        mode_offset(&measured[best_rung].0.pairs, &anchors, nominal)
    };
    let offset = measured_offset.unwrap_or(nominal);
    let native = rungs
        .iter()
        .position(|&rung| rung == Rung::Turntable(gunfinger_core::speed::SpeedRatio(1.0)))
        .unwrap_or(0);
    let pairs_kept = |rung: usize| {
        let at: HashMap<PairHash, Vec<f64>> =
            measured[rung]
                .0
                .pairs
                .iter()
                .fold(HashMap::new(), |mut at, &(hash, frame)| {
                    at.entry(hash).or_default().push(frame + offset);
                    at
                });
        bits(view.pairs.iter().map(|&[anchor, _, hash]| {
            let frame = view.peaks[anchor as usize][0] + nominal;
            at.get(&PairHash(hash)).is_some_and(|frames| {
                frames
                    .iter()
                    .any(|query| (query - frame).abs() <= PAIR_TOLERANCE_FRAMES)
            })
        }))
    };
    let best_points = &measured[best_rung].0.points;
    let peaks_kept = bits(view.peaks.iter().map(|&[frame, bin, _]| {
        let frame = frame + nominal;
        best_points.iter().any(|point| {
            (point.frame + offset - frame).abs() <= PEAK_TOLERANCE
                && (f64::from(point.bin) - bin).abs() <= PEAK_TOLERANCE
        })
    }));
    let pairs_kept_best_rung = pairs_kept(best_rung);
    let pairs_kept_native_rung = pairs_kept(native);
    let detection = trace.detections.first().map(|detection| {
        let chain = trace.chains[0]
            .iter()
            .map(|&line| [trace.lines[line].window, trace.lines[line].hits])
            .collect();
        detection_view(detection, chain)
    });
    let query_peaks = best_points.len();
    let rung_views = measured
        .into_iter()
        .map(|(made, mut rung_view)| {
            rung_view.aligned = aligned_count(&made.pairs, &anchors, offset);
            rung_view
        })
        .collect();
    LadderView {
        query_peaks,
        offset_frames: offset - nominal,
        offset_measured: measured_offset.is_some(),
        best_rung,
        rungs: rung_views,
        pairs_kept_best_rung,
        pairs_kept_native_rung,
        peaks_kept,
        detection,
    }
}

/// One hit of a query fingerprint on a posting of the file:
/// `[query step, reference step, query span, reference span, shift in
/// bins, mark]`, steps of the query counted from the render's start and of
/// the reference from the excerpt's first step. The mark is 0 when the
/// fingerprint is on none of the search's lines (see the module's note).
/// A fingerprint on lines holds `n` of their hits; of its hits, the `n`
/// nearest in reference time to a line of its window are marked 1 and any
/// others 2 (the choice of which posting is display only: the attribution
/// counts fingerprints, not postings).
pub type HitRow = [i64; 6];

/// The marks of `rows` (see `HitRow`).
fn marks(
    rows: &[(usize, [i64; 5], i64)],
    on_line: &HashMap<usize, u32>,
    lines: &[TracedLine],
    profile: &InvariantProfile,
    first_step: usize,
) -> Vec<i64> {
    let mut marks = vec![0_i64; rows.len()];
    let mut start = 0;
    while start < rows.len() {
        let fingerprint = rows[start].0;
        let end = start
            + rows[start..]
                .iter()
                .take_while(|row| row.0 == fingerprint)
                .count();
        let held = on_line[&fingerprint] as usize;
        if held > 0 {
            let query_seconds = profile.seconds(rows[start].1[0] as f64);
            let window = (rows[start].1[0] as f64 / profile.steps(WINDOW_SECONDS)) as u32;
            let distance = |row: &(usize, [i64; 5], i64)| {
                let reference_seconds = profile.seconds((row.1[1] + first_step as i64) as f64);
                lines
                    .iter()
                    .filter(|line| line.window == window)
                    .map(|line| {
                        (reference_seconds - line.speed * query_seconds - line.offset_seconds).abs()
                    })
                    .fold(f64::INFINITY, f64::min)
            };
            let mut order: Vec<usize> = (start..end).collect();
            order.sort_by(|&a, &b| distance(&rows[a]).total_cmp(&distance(&rows[b])));
            for (rank, &at) in order.iter().enumerate() {
                marks[at] = if rank < held { 1 } else { 2 };
            }
        }
        start = end;
    }
    marks
}

/// The invariant engine's view of one render.
#[derive(Debug, Serialize)]
pub struct InvariantView {
    pub query_events: usize,
    pub fingerprints: usize,
    /// Fingerprints with at least one hit on the file.
    pub fingerprints_with_hits: usize,
    pub hits: Vec<HitRow>,
    /// The search's lines (`search_traced_on_grid`, first grid), times in
    /// seconds of query time and reference time.
    pub lines: Vec<LineView>,
    /// The sum of the lines' hits, and the hits the attribution found
    /// without each fingerprint: equal unless taking a fingerprint out
    /// moved a line.
    pub line_hits: u32,
    pub attributed_hits: u32,
    /// For each event point of the reference view, whether a query event
    /// point lands on it at the playback's own mapping (display).
    pub events_kept: String,
    /// For each triplet of the reference view, whether a fingerprint on a
    /// line has its hash and its anchor.
    pub triplets_on_line: String,
    pub detection: Option<DetectionView>,
    /// Where the playback puts the reference: reference step
    /// `first_step + speed * query step`, reference bin `query bin -
    /// shift_bins` (steps counted from the file's start).
    pub mapping: Mapping,
    /// The same fingerprints searched with the opt-in wider range of
    /// slopes `WIDE_SPEEDS` (brief 100, `--invariant-speeds`), which R's
    /// default does not use: its lines and detection.
    pub wide_lines: Vec<LineView>,
    pub wide_detection: Option<DetectionView>,
}

#[derive(Debug, Serialize, PartialEq)]
pub struct LineView {
    pub window: u32,
    pub speed: f64,
    pub offset_seconds: f64,
    pub hits: u32,
    pub first_seconds: f64,
    pub last_seconds: f64,
}

/// The fingerprints of each window of query time on the first grid, as
/// `search_traced_on_grid` groups them.
fn window_of(fingerprint: &Fingerprint, profile: &InvariantProfile) -> u32 {
    (f64::from(fingerprint.step) / profile.steps(WINDOW_SECONDS)) as u32
}

fn line_hits_in(lines: &[TracedLine], window: u32) -> u32 {
    lines
        .iter()
        .filter(|line| line.window == window)
        .map(|line| line.hits)
        .sum()
}

/// The invariant search of `fingerprints`: its detections, chains and lines.
/// The search with the opt-in wider range of slopes, `WIDE_SPEEDS`.
pub fn wide_options() -> Result<InvariantOptions, String> {
    Ok(InvariantOptions {
        speeds: SpeedRange::Wider(SpeedGrid::new(WIDE_SPEEDS.0, WIDE_SPEEDS.1)?),
        ..InvariantOptions::default()
    })
}

fn invariant_search(
    reference: &Reference,
    fingerprints: &[Fingerprint],
    jobs: usize,
) -> (
    Vec<(Detection, Vec<invariant::ChainWindow>)>,
    Vec<TracedLine>,
) {
    invariant_search_with(reference, fingerprints, &InvariantOptions::default(), jobs)
}

fn invariant_search_with(
    reference: &Reference,
    fingerprints: &[Fingerprint],
    options: &InvariantOptions,
    jobs: usize,
) -> (
    Vec<(Detection, Vec<invariant::ChainWindow>)>,
    Vec<TracedLine>,
) {
    invariant::search_traced_on_grid(
        &reference.invariant_index,
        fingerprints,
        &reference.profile,
        options,
        jobs,
        0.0,
    )
}

fn line_views(lines: &[TracedLine]) -> Vec<LineView> {
    lines
        .iter()
        .map(|line| LineView {
            window: line.window,
            speed: line.speed,
            offset_seconds: line.offset_seconds,
            hits: line.hits,
            first_seconds: line.first_seconds,
            last_seconds: line.last_seconds,
        })
        .collect()
}

fn invariant_detection(
    found: &[(Detection, Vec<invariant::ChainWindow>)],
) -> Option<DetectionView> {
    found.first().map(|(detection, chain)| {
        detection_view(
            detection,
            chain
                .iter()
                .map(|window| [window.window, window.hits])
                .collect(),
        )
    })
}

/// How many of the window's line hits each fingerprint with hits holds:
/// the window searched again without it.
fn attribution(
    reference: &Reference,
    fingerprints: &[Fingerprint],
    lines: &[TracedLine],
    with_hits: &[usize],
    jobs: usize,
) -> Vec<u32> {
    let profile = &reference.profile;
    map_in_order(with_hits, jobs, |&i| {
        let window = window_of(&fingerprints[i], profile);
        let full = line_hits_in(lines, window);
        if full == 0 {
            return 0;
        }
        let without: Vec<Fingerprint> = fingerprints
            .iter()
            .enumerate()
            .filter(|&(j, fingerprint)| j != i && window_of(fingerprint, profile) == window)
            .map(|(_, fingerprint)| *fingerprint)
            .collect();
        let (_, lines_without) = invariant_search(reference, &without, 1);
        full.saturating_sub(line_hits_in(&lines_without, window))
    })
}

/// Where a reference place sounds in the render: query step and bin.
#[derive(Debug, Clone, Copy, Serialize)]
pub struct Mapping {
    /// Reference step of query step 0.
    pub first_step: f64,
    pub speed: f64,
    pub shift_bins: f64,
}

pub fn invariant_view(
    reference: &Reference,
    view: &ReferenceView,
    samples: &[f32],
    mapping: Mapping,
    wide: &InvariantOptions,
    jobs: usize,
) -> InvariantView {
    let profile = &reference.profile;
    let front_end = FrontEnd::new(*profile);
    let events = front_end.events(samples, jobs);
    let fingerprints = invariant::fingerprints(&events, profile);
    let (detections, lines) = invariant_search(reference, &fingerprints, jobs);
    let mut with_hits = Vec::new();
    // Each hit with its fingerprint's position and the posting's bin.
    let mut rows: Vec<(usize, [i64; 5], i64)> = Vec::new();
    for (i, fingerprint) in fingerprints.iter().enumerate() {
        let near = reference.invariant_index.near(fingerprint.hash);
        if near.is_empty() {
            continue;
        }
        with_hits.push(i);
        for posting in near.iter() {
            rows.push((
                i,
                [
                    i64::from(fingerprint.step),
                    i64::from(posting.step()) - view.span.first_step as i64,
                    i64::from(fingerprint.span),
                    i64::from(posting.span()),
                    i64::from(fingerprint.bin) - i64::from(posting.bin()),
                ],
                i64::from(posting.bin()),
            ));
        }
    }
    // A fingerprint holds at most one line hit per posting it met: taking
    // one fingerprint of a line of three out removes the whole line.
    let held: Vec<u32> = attribution(reference, &fingerprints, &lines, &with_hits, jobs)
        .iter()
        .zip(&with_hits)
        .map(|(&drop, &i)| drop.min(rows.iter().filter(|row| row.0 == i).count() as u32))
        .collect();
    let on_line: HashMap<usize, u32> = with_hits
        .iter()
        .copied()
        .zip(held.iter().copied())
        .collect();
    let marks = marks(&rows, &on_line, &lines, profile, view.span.first_step);
    let hits = rows
        .iter()
        .zip(&marks)
        .map(|(&(_, [q, r, qs, rs, shift], _), &mark)| [q, r, qs, rs, shift, mark])
        .collect();
    let first_step = view.span.first_step as f64;
    let events_kept = bits(view.events.iter().map(|&[step, bin, _]| {
        let step = step + first_step;
        events.iter().any(|event| {
            let reference_step = mapping.first_step + mapping.speed * event.frame;
            let reference_bin = f64::from(event.bin) - mapping.shift_bins;
            (reference_step - step).abs() <= EVENT_TOLERANCE_STEPS
                && (reference_bin - bin).abs() <= EVENT_TOLERANCE_BINS
        })
    }));
    // A reference triplet is marked when a hit marked 1 met its posting:
    // the posting's anchor step and bin and its span.
    let marked_postings: HashSet<(i64, i64, i64)> = rows
        .iter()
        .zip(&marks)
        .filter(|&(_, &mark)| mark == 1)
        .map(|(&(_, row, bin), _)| (row[1], bin, row[3]))
        .collect();
    let triplets_on_line = bits(view.triplets.iter().map(|&[anchor, _, last, _]| {
        let [step, bin, _] = view.events[anchor as usize];
        let span = view.events[last as usize][0] - step;
        marked_postings.contains(&(step.round() as i64, bin.round() as i64, span.round() as i64))
    }));
    let (wide_detections, wide_lines) = invariant_search_with(reference, &fingerprints, wide, jobs);
    InvariantView {
        query_events: events.len(),
        fingerprints: fingerprints.len(),
        fingerprints_with_hits: with_hits.len(),
        hits,
        line_hits: lines.iter().map(|line| line.hits).sum(),
        attributed_hits: held.iter().sum(),
        lines: line_views(&lines),
        events_kept,
        triplets_on_line,
        detection: invariant_detection(&detections),
        mapping,
        wide_lines: line_views(&wide_lines),
        wide_detection: invariant_detection(&wide_detections),
    }
}

/// The figure's settings and the file it was made from.
#[derive(Debug, Serialize)]
pub struct Made {
    pub command: String,
    pub source_file: String,
    pub ladder_profile: String,
    pub ladder_hash_design: String,
    pub ladder_search_design: String,
    pub invariant_variant: &'static str,
    pub invariant_profile: String,
    pub invariant_design: String,
    pub credit: Value,
}

#[derive(Debug, Serialize)]
pub struct ConditionView<'a> {
    pub name: String,
    pub playback: &'static str,
    pub speed: f64,
    pub damage: String,
    pub ladder: LadderView,
    pub invariant: InvariantView,
    pub credit: &'a Value,
}

fn condition_name(playback: Playback, damage: Damage) -> (String, &'static str, f64) {
    let (kind, speed) = match playback {
        Playback::Turntable(speed) => ("turntable", speed),
        Playback::KeyLocked(tempo) => ("key-locked", tempo),
    };
    let mut name = format!("{kind}-{speed:.2}");
    if damage != Damage::None {
        name = format!("{name}-{}", damage.name());
    }
    (name, kind, speed)
}

/// The speed a render has: the renderer rounds a turntable's sample rate
/// to whole hertz and a key lock's tempo to four decimals.
fn rendered_speed(playback: Playback) -> f64 {
    let rate = f64::from(crate::render::RENDER_RATE);
    match playback {
        Playback::Turntable(speed) => (rate * speed).round() / rate,
        Playback::KeyLocked(tempo) => (tempo * 1e4).round() / 1e4,
    }
}

/// `figure-data speed`: the reference's view and one file per render in
/// `output`.
pub fn speed(
    source: &Path,
    start_seconds: f64,
    seconds: f64,
    credit: Value,
    output: &Path,
    jobs: usize,
) -> Result<(), String> {
    let ladder = Profile::CURRENT;
    fs::create_dir_all(output.join("conditions"))
        .map_err(|error| format!("cannot create {}: {error}", output.display()))?;
    let name = source
        .file_name()
        .map(|name| name.to_string_lossy().into_owned())
        .unwrap_or_default();
    let whole = decode(source, ladder.sample_rate, Excerpt::default())
        .map_err(|error| error.to_string())?;
    let file_seconds = whole.samples.len() as f64 / f64::from(ladder.sample_rate);
    if !(start_seconds >= 0.0 && seconds > 0.0 && start_seconds + seconds <= file_seconds) {
        return Err(format!(
            "the excerpt {start_seconds} s + {seconds} s does not lie within the file's {file_seconds:.3} s"
        ));
    }
    let reference = Reference::of(&whole.samples, &name, jobs)?;
    let span = Span::new(start_seconds, seconds, &reference.profile);
    let view = reference_view(&whole.samples, &reference, span);
    let made = Made {
        command: command_line(),
        source_file: name.clone(),
        ladder_profile: ladder.id(),
        ladder_hash_design: gunfinger_core::hash::design(),
        ladder_search_design: search::design(Matcher::Fitted),
        invariant_variant: INVARIANT_VARIANT,
        invariant_profile: reference.profile.id(),
        invariant_design: invariant::design(&reference.profile.hash),
        credit,
    };
    write_json(
        &output.join("reference.json"),
        &serde_json::json!({ "made": made, "reference": view }),
    )?;
    let wide = wide_options()?;
    let scratch = output.join("render.wav");
    let mut index = Vec::new();
    for (playback, damage) in conditions() {
        let (condition, kind, speed) = condition_name(playback, damage);
        eprintln!("figure-data: {condition}");
        // Output second `t` holds source second `start + speed t`: the same
        // stretch of the source at every speed.
        let samples = render_samples_as_indexed(
            source,
            start_seconds,
            seconds / rendered_speed(playback),
            playback,
            damage.filter(),
        )?;
        // Every render is limited: the 16-bit file clips an excerpt whose
        // samples pass full scale, and clipping is a damage of its own
        // (experiment 0980).
        let samples = limited(match damage {
            Damage::PinkNoise(snr) => {
                with_noise(&samples, f64::from(snr), &mut Rng::new(NOISE_SEED))
            }
            _ => samples,
        });
        encode(&samples, None, Encoding::Lossless, &scratch)?;
        let query = decode(&scratch, ladder.sample_rate, Excerpt::default())
            .map_err(|error| error.to_string())?;
        let ladder_view = ladder_view(&reference, &view, &query.samples, jobs);
        let rendered = rendered_speed(playback);
        let mapping = Mapping {
            first_step: span.first_step as f64,
            speed: rendered,
            shift_bins: match playback {
                Playback::Turntable(_) => reference.profile.bins_shifted(rendered),
                Playback::KeyLocked(_) => 0.0,
            },
        };
        let invariant_view =
            invariant_view(&reference, &view, &query.samples, mapping, &wide, jobs);
        let file = format!("{condition}.json");
        write_json(
            &output.join("conditions").join(&file),
            &ConditionView {
                name: condition.clone(),
                playback: kind,
                speed,
                damage: damage.name(),
                ladder: ladder_view,
                invariant: invariant_view,
                credit: &made.credit,
            },
        )?;
        index.push(serde_json::json!({ "name": condition, "playback": kind, "speed": speed, "damage": damage.name(), "file": format!("conditions/{file}") }));
    }
    fs::remove_file(&scratch).map_err(|error| error.to_string())?;
    write_json(&output.join("conditions.json"), &index)
}

/// The generated plays of `figure-data grid`: a play of `seconds` from
/// `play_start` into `play` at `speed`, starting `lead + phase` seconds
/// into a query of `lead + window + seconds + tail` seconds whose other
/// audio is `before` and `after` (both played from their starts at the
/// same speed), joined by hard cuts.
pub struct GridPlay<'a> {
    pub play: &'a Path,
    pub play_start: f64,
    pub seconds: f64,
    pub speed: f64,
    pub before: (&'a Path, f64),
    pub after: (&'a Path, f64),
}

/// Seconds of other audio before the play at phase 0, and after it at the
/// last phase.
pub const GRID_LEAD_SECONDS: f64 = 5.0;

/// The query of one phase, at the engines' rate.
pub fn grid_query(play: &GridPlay, phase: f64, scratch: &Path) -> Result<Vec<f32>, String> {
    let playback = Playback::Turntable(play.speed);
    let lead = GRID_LEAD_SECONDS + phase;
    let tail = GRID_LEAD_SECONDS + WINDOW_SECONDS - phase;
    let mut samples =
        crate::render::render_samples(play.before.0, play.before.1, lead, playback, None)?;
    let rate = f64::from(crate::render::RENDER_RATE);
    let wanted = |seconds: f64| (seconds * rate).round() as usize;
    if samples.len() < wanted(lead) {
        return Err(format!(
            "{} is too short for a lead of {lead} s",
            play.before.0.display()
        ));
    }
    samples.truncate(wanted(lead));
    let mut middle =
        render_samples_as_indexed(play.play, play.play_start, play.seconds, playback, None)?;
    if middle.len() < wanted(play.seconds) {
        return Err(format!("{} is too short for the play", play.play.display()));
    }
    middle.truncate(wanted(play.seconds));
    samples.extend(middle);
    samples.extend(crate::render::render_samples(
        play.after.0,
        play.after.1,
        tail,
        playback,
        None,
    )?);
    encode(&limited(samples), None, Encoding::Lossless, scratch)?;
    let query = decode(scratch, Profile::CURRENT.sample_rate, Excerpt::default())
        .map_err(|error| error.to_string())?;
    Ok(query.samples)
}

/// The ladder's index of `files` (paths below `root`), as the default
/// matcher searches it.
pub fn ladder_index(root: &Path, files: &[String], jobs: usize) -> Result<Index, String> {
    let ladder = Profile::CURRENT;
    let records: Vec<Result<PeakRecord, String>> = map_in_order(files, jobs, |file| {
        let audio = decode(&root.join(file), ladder.sample_rate, Excerpt::default())
            .map_err(|error| format!("{file}: {error}"))?;
        let seconds = audio.samples.len() as f64 / f64::from(ladder.sample_rate);
        Ok(record(
            file,
            &ladder.id(),
            seconds,
            extract_peaks(&audio.samples, &ladder),
        ))
    });
    let records: Vec<PeakRecord> = records.into_iter().collect::<Result<_, _>>()?;
    Ok(Matcher::Fitted.index(Index::build(&records).map_err(|error| error.to_string())?))
}

/// `figure-data grid`: each play at each phase searched on the first grid
/// and on the second (`Grid::Second`) by the default matcher, the evidence
/// of both written by `ladder_evidence` (session 137) under the label
/// `<name> start=<s> phase=<p>`.
pub fn grid(
    index: &Index,
    plays: &[(String, GridPlay)],
    phases: &[f64],
    scratch: &Path,
    jobs: usize,
) -> Result<(), String> {
    let ladder = Profile::CURRENT;
    let rungs = Ladder::Both.rungs(0);
    let first = Matcher::Fitted.options();
    let second = search::Options {
        grid: search::Grid::Second,
        ..first
    };
    for (name, play) in plays {
        for &phase in phases {
            eprintln!("figure-data: {name} phase {phase}");
            let query = grid_query(play, phase, scratch)?;
            let on_first =
                search::trace_with(index, &query, &ladder, &rungs, jobs, first, |_, _| {});
            let on_second =
                search::trace_with(index, &query, &ladder, &rungs, jobs, second, |_, _| {});
            let label = format!("{name} start={} phase={phase}", play.play_start);
            crate::ladder_evidence::write(index, &query, &ladder, &on_first, &on_second, &label);
        }
    }
    fs::remove_file(scratch).map_err(|error| error.to_string())?;
    crate::ladder_evidence::finish()
}

/// One played track of `figure-data mix`, named by its file's tags.
#[derive(Serialize)]
pub struct MixTrack {
    pub artist: Option<String>,
    pub title: Option<String>,
}

/// One detection of the mix's search that is at least possible.
#[derive(Serialize)]
pub struct MixDetection {
    /// The position of its file in `tracks`.
    pub track: usize,
    pub level: &'static str,
    pub start_seconds: f64,
    pub end_seconds: f64,
    pub track_start_seconds: f64,
    pub track_end_seconds: f64,
    pub speed: f64,
    pub playback: &'static str,
    pub hits: u32,
    pub windows: u32,
    /// `[window, hits]` of each first-pass line of its chain.
    pub chain: Vec<[u32; 2]>,
    /// `[window, hits]` of each window the second pass counted: the hits
    /// of its densest run near the chain's alignment. Their sum is `hits`
    /// and their number `windows`; the export fails when they are not.
    pub second_pass: Vec<[u32; 2]>,
}

/// One rung's view of one window of the mix.
#[derive(Serialize)]
pub struct MixRung {
    pub speed: f64,
    /// Query pairs whose anchor lies in the window.
    pub pairs: usize,
    /// Their hits on the postings the first pass scans.
    pub hits: usize,
    /// `[track, line hits]` for each track of `tracks` with a line (3 hits
    /// or more, as the search keeps them).
    pub named: Vec<[u32; 2]>,
    /// The strongest line of any other file of the library, 0 when none
    /// has one.
    pub strongest_other: u32,
}

/// Every hit of one rung in one window.
#[derive(Serialize)]
pub struct MixHits {
    pub speed: f64,
    /// `[query seconds, file, file seconds, agrees]`: the anchor's time in
    /// the mix (to 1 ms), the file (a position in `tracks`, or
    /// `tracks.len() + n` for the n-th other file, numbered by first
    /// appearance in this file), the posting's time in that file, and 1
    /// when the hit is one of its file's largest group of agreeing hits.
    pub hits: Vec<(f64, usize, f64, u8)>,
    /// `[file, hits, agreeing hits, offset seconds]` of each file with a
    /// hit: its hits, the most of them whose offsets lie within the line
    /// span of each other, and that group's mean offset (file seconds
    /// minus speed times mix seconds). The group is a line of the search
    /// from 3 hits.
    pub files: Vec<(usize, usize, u32, f64)>,
}

#[derive(Serialize)]
pub struct MixWindow {
    pub window: u32,
    pub start_seconds: f64,
    /// The 41 turntable rungs.
    pub rungs: Vec<MixRung>,
    /// The hits of the rung with the strongest line of a track of
    /// `tracks`, and of the rung at 1.000.
    pub shown: Vec<MixHits>,
}

#[derive(Serialize)]
pub struct MixMade {
    pub command: String,
    pub ladder_profile: String,
    pub ladder_hash_design: String,
    pub ladder_search_design: String,
    pub library_files: usize,
    pub library_postings: usize,
}

/// The search's detections below "possible": candidates it does not show.
#[derive(Serialize)]
pub struct MixWeaker {
    pub detections: usize,
    pub files: usize,
    /// The one with the most hits; 0 and 0 when there is none.
    pub strongest_hits: u32,
    pub strongest_windows: u32,
}

#[derive(Serialize)]
pub struct MixView {
    pub made: MixMade,
    pub seconds: f64,
    pub window_seconds: f64,
    pub line_span_frames: f64,
    pub tracks: Vec<MixTrack>,
    pub detections: Vec<MixDetection>,
    pub weaker: MixWeaker,
    /// `[track, window, hits, speed, key lock]`: the strongest first-pass
    /// line of each track of `tracks` in each window that has one.
    pub lines: Vec<(usize, u32, u32, f64, u8)>,
    /// The strongest first-pass line of any other file in each window, 0
    /// when none has one. A file of `tracks` whose detection is only
    /// possible is not among them.
    pub other_lines: Vec<u32>,
    pub windows: Vec<MixWindow>,
}

/// `search`'s line span (`lines::LINE_SPAN_FRAMES`, in the search design
/// as `line=2fr`), its least hits for a line (`min-hits=3`) and how far
/// from a chain's alignment the second pass counts hits
/// (`refine::SEARCH_FRAMES`) and analyses audio (`refine::MARGIN_SECONDS`).
/// The export fails when its counts are not the search's.
const MIX_LINE_SPAN_FRAMES: f64 = 2.0;
const MIX_MIN_LINE_HITS: u32 = 3;
const MIX_SECOND_PASS_REACH_FRAMES: f64 = 24.0;
const MIX_SECOND_PASS_MARGIN_SECONDS: f64 = WINDOW_SECONDS;

/// The largest run of `values` (sorted) that lie within the line span of
/// its first, the earliest of equals: `refine::densest_by`, and the first
/// of `lines::densest_clusters`.
fn densest_run(values: &[f64]) -> std::ops::Range<usize> {
    let mut best = 0..0;
    let mut end = 0;
    for start in 0..values.len() {
        end = end.max(start);
        while end < values.len() && values[end] - values[start] <= MIX_LINE_SPAN_FRAMES {
            end += 1;
        }
        if end - start > best.len() {
            best = start..end;
        }
    }
    best
}

/// One hit of a window's query pair on a posting.
#[derive(Clone, Copy)]
struct WindowHit {
    /// The anchor's time in the mix.
    seconds: f64,
    asset: u32,
    /// The posting's frame in its file.
    frame: u32,
    /// The posting's frame minus the anchor's frame in reference time.
    offset: f64,
    /// Whether it is one of its file's largest group of agreeing hits.
    agrees: bool,
}

/// One file's hits in a window and its largest group of agreeing hits.
#[derive(Clone, Copy)]
struct FileLine {
    asset: u32,
    hits: usize,
    line: u32,
    offset: f64,
}

/// One rung's hits in one window, with the number of its query pairs: a
/// hit for each query pair whose anchor lies in the window and each
/// posting the first pass scans. The analysis is the first pass's
/// (`lines::in_windows`): the rung's STFT of the whole mix, of which only
/// the frames around the window are computed, and an anchor's window from
/// its query frame.
fn window_hits(index: &Index, samples: &[f32], window: u32, rung: Rung) -> (usize, Vec<WindowHit>) {
    let profile = Profile::CURRENT;
    let speed = rung.speed().0;
    let window_frames = profile.frames(WINDOW_SECONDS);
    // An anchor's targets lie up to `MAX_DELTA_FRAMES` reference frames
    // after it.
    let reach = (MAX_DELTA_FRAMES + 1.0) / speed;
    let step = rung.hop(&profile) as f64 / profile.hop as f64;
    let start = f64::from(window) * window_frames;
    let first = ((start / step).floor() - 2.0).max(0.0) as usize;
    let end = (((start + window_frames + reach) / step).ceil() + 2.0) as usize;
    let points = rung.points_in(Signal::Mono(samples), &profile, first..end);
    let mut pairs = 0;
    let mut hits = Vec::new();
    for_each_pair(&points, |hash, anchor| {
        // A point's frame counts reference time: query time times the speed.
        let frame = points[anchor].frame;
        if (frame / speed / window_frames) as u32 != window {
            return;
        }
        pairs += 1;
        for posting in index.scanned_postings(hash) {
            hits.push(WindowHit {
                seconds: profile.seconds(frame / speed),
                asset: posting.asset().0,
                frame: posting.frame(),
                offset: f64::from(posting.frame()) - frame,
                agrees: false,
            });
        }
    });
    (pairs, hits)
}

/// Each asset's hits and largest group of agreeing hits among `hits`,
/// whose members it marks.
fn lines_by_asset(hits: &mut [WindowHit]) -> Vec<FileLine> {
    let mut by_asset: HashMap<u32, Vec<usize>> = HashMap::new();
    for (at, hit) in hits.iter().enumerate() {
        by_asset.entry(hit.asset).or_default().push(at);
    }
    let mut lines: Vec<FileLine> = by_asset
        .into_iter()
        .map(|(asset, mut members)| {
            members.sort_by(|&a, &b| hits[a].offset.total_cmp(&hits[b].offset));
            let offsets: Vec<f64> = members.iter().map(|&at| hits[at].offset).collect();
            let run = densest_run(&offsets);
            for &at in &members[run.clone()] {
                hits[at].agrees = true;
            }
            FileLine {
                asset,
                hits: members.len(),
                line: run.len() as u32,
                offset: offsets[run.clone()].iter().sum::<f64>() / run.len() as f64,
            }
        })
        .collect();
    lines.sort_by_key(|line| line.asset);
    lines
}

/// `[window, hits]` of each window the second pass counts for
/// `detection`, whose chain's first-pass lines are `chain`: the count of
/// `refine::at_fitted_speed` made again from what the trace keeps. The
/// stretch of the mix from 10 s before the chain's first hit to 10 s after
/// its last is analysed at the detection's speed; a hit on the file counts
/// near the alignment through the centre of the chain's strongest line;
/// each window gives its densest run, from 3 hits.
fn second_pass_windows(
    index: &Index,
    samples: &[f32],
    detection: &Detection,
    chain: &[&search::WindowLine],
) -> Result<Vec<[u32; 2]>, String> {
    let profile = Profile::CURRENT;
    let rate = f64::from(profile.sample_rate);
    let speed = detection.speed.0;
    let strongest = chain
        .iter()
        .filter(|line| line.playback == detection.playback)
        .max_by_key(|line| line.hits)
        .ok_or_else(|| String::from("a detection's chain has no line of its playback"))?;
    if strongest.track_seconds <= 0.0 {
        return Err(String::from(
            "a chain's strongest line starts before its file: its alignment is not in the trace",
        ));
    }
    let first = profile.frames(strongest.start_seconds);
    let centre = (first + profile.frames(strongest.end_seconds)) / 2.0;
    let reference = profile.frames(strongest.track_seconds) + strongest.speed.0 * (centre - first);
    let (Some(opening), Some(closing)) = (chain.first(), chain.last()) else {
        return Err(String::from("a detection has no chain"));
    };
    let first_sample =
        ((opening.start_seconds - MIX_SECOND_PASS_MARGIN_SECONDS).max(0.0) * rate) as usize;
    let last_sample = (((closing.end_seconds + MIX_SECOND_PASS_MARGIN_SECONDS) * rate) as usize)
        .min(samples.len());
    let rung = match detection.playback {
        RungPlayback::Turntable => Rung::Turntable(detection.speed),
        RungPlayback::KeyLocked => Rung::KeyLocked(detection.speed),
    };
    let points = rung.points(
        &samples[first_sample.min(last_sample)..last_sample],
        &profile,
    );
    let start_frame = profile.frames(first_sample as f64 / rate);
    let window_frames = profile.frames(WINDOW_SECONDS);
    // `(window, deviation)` of each hit near the alignment.
    let mut hits: Vec<(u32, f64)> = Vec::new();
    for_each_pair(&points, |hash, anchor| {
        let query_frame = start_frame + points[anchor].frame / speed;
        let expected = reference + speed * (query_frame - centre);
        for posting in index.postings_for_asset(hash, detection.asset) {
            let deviation = f64::from(posting.frame()) - expected;
            if deviation.abs() <= MIX_SECOND_PASS_REACH_FRAMES {
                hits.push(((query_frame / window_frames) as u32, deviation));
            }
        }
    });
    hits.sort_unstable_by(|a, b| a.0.cmp(&b.0).then(a.1.total_cmp(&b.1)));
    let counted: Vec<[u32; 2]> = hits
        .chunk_by(|a, b| a.0 == b.0)
        .map(|window| {
            let deviations: Vec<f64> = window.iter().map(|hit| hit.1).collect();
            [window[0].0, densest_run(&deviations).len() as u32]
        })
        .filter(|&[_, hits]| hits >= MIX_MIN_LINE_HITS)
        .collect();
    let total: u32 = counted.iter().map(|&[_, hits]| hits).sum();
    if total != detection.evidence.hits || counted.len() as u32 != detection.evidence.windows {
        return Err(format!(
            "the second pass counted again gives {total} hits in {} windows where the search gave {} in {}",
            counted.len(),
            detection.evidence.hits,
            detection.evidence.windows
        ));
    }
    Ok(counted)
}

/// `figure-data mix`: one mix searched against a library's peak store by
/// the default matcher on the whole ladder. Written: the detections that
/// are at least possible with their chains, each such file's strongest
/// first-pass line in every window, the strongest line of any other file
/// in every window, and for each window of `windows` the hits of its
/// query pairs on the turntable rungs. Only the files with a detection are
/// named, by their tags; every other file of the library is a number.
pub fn mix(
    audio: &Path,
    library: &Path,
    peaks_dir: &Path,
    windows: &[u32],
    output: &Path,
    jobs: usize,
) -> Result<(), String> {
    let profile = Profile::CURRENT;
    let library = gunfinger_core::library::Library::scan(library)
        .map_err(|error| format!("cannot read the library: {error}"))?;
    let store = gunfinger_core::store::PeakStore::open(peaks_dir).map_err(|e| e.to_string())?;
    let (records, problems) = gunfinger_core::indexing::load_records(
        &library,
        &store,
        &profile,
        &std::collections::BTreeSet::new(),
    );
    if !problems.is_empty() {
        return Err(format!(
            "{} library files have no current peak record",
            problems.len()
        ));
    }
    let tags: HashMap<String, MixTrack> = records
        .iter()
        .map(|record| {
            let tags = store.tags(&record.header.source).unwrap_or_default();
            (
                record.header.source.path.clone(),
                MixTrack {
                    artist: tags.artist,
                    title: tags.title,
                },
            )
        })
        .collect();
    let index = Matcher::Fitted.index(Index::build(&records).map_err(|e| e.to_string())?);
    drop(records);
    let query =
        decode(audio, profile.sample_rate, Excerpt::default()).map_err(|e| e.to_string())?;
    let samples = query.samples;
    let seconds = samples.len() as f64 / f64::from(profile.sample_rate);
    let trace = search::trace_with(
        &index,
        &samples,
        &profile,
        &Ladder::Both.rungs(0),
        jobs,
        Matcher::Fitted.options(),
        |_, _| {},
    );

    // The files with a detection that is at least possible, in the order
    // of their first detection in the mix.
    let mut shown_detections: Vec<usize> = (0..trace.detections.len())
        .filter(|&i| trace.detections[i].evidence.confidence() >= Confidence::Possible)
        .collect();
    shown_detections.sort_by(|&a, &b| {
        trace.detections[a]
            .start_seconds
            .total_cmp(&trace.detections[b].start_seconds)
    });
    let mut track_of: HashMap<u32, usize> = HashMap::new();
    let mut tracks = Vec::new();
    let mut tags = tags;
    for &i in &shown_detections {
        let asset = trace.detections[i].asset;
        if let std::collections::hash_map::Entry::Vacant(entry) = track_of.entry(asset.0) {
            entry.insert(tracks.len());
            tracks.push(
                tags.remove(&index.asset(asset).path)
                    .ok_or_else(|| String::from("a detection's file has no record"))?,
            );
        }
    }
    let weaker: Vec<&Detection> = trace
        .detections
        .iter()
        .filter(|detection| detection.evidence.confidence() < Confidence::Possible)
        .collect();
    let strongest_weaker = weaker
        .iter()
        .max_by_key(|detection| detection.evidence.hits);
    let weaker = MixWeaker {
        detections: weaker.len(),
        files: weaker
            .iter()
            .map(|detection| detection.asset.0)
            .collect::<HashSet<u32>>()
            .len(),
        strongest_hits: strongest_weaker.map_or(0, |detection| detection.evidence.hits),
        strongest_windows: strongest_weaker.map_or(0, |detection| detection.evidence.windows),
    };
    let second_passes = map_in_order(&shown_detections, jobs, |&i| {
        let chain: Vec<&search::WindowLine> = trace.chains[i]
            .iter()
            .map(|&line| &trace.lines[line])
            .collect();
        second_pass_windows(&index, &samples, &trace.detections[i], &chain)
    })
    .into_iter()
    .collect::<Result<Vec<_>, String>>()?;
    let detections = shown_detections
        .iter()
        .zip(second_passes)
        .map(|(&i, second_pass)| {
            let detection = &trace.detections[i];
            MixDetection {
                track: track_of[&detection.asset.0],
                level: match detection.evidence.confidence() {
                    Confidence::Confident => "confident",
                    _ => "possible",
                },
                start_seconds: detection.start_seconds,
                end_seconds: detection.end_seconds,
                track_start_seconds: detection.track_start_seconds,
                track_end_seconds: detection.track_end_seconds,
                speed: detection.speed.0,
                playback: playback_name(detection.playback),
                hits: detection.evidence.hits,
                windows: detection.evidence.windows,
                chain: trace.chains[i]
                    .iter()
                    .map(|&line| [trace.lines[line].window, trace.lines[line].hits])
                    .collect(),
                second_pass,
            }
        })
        .collect();

    let window_count = (seconds / WINDOW_SECONDS).ceil() as usize;
    let mut other_lines = vec![0; window_count];
    let mut strongest: HashMap<(usize, u32), (u32, f64, u8)> = HashMap::new();
    for line in &trace.lines {
        match track_of.get(&line.asset.0) {
            Some(&track) => {
                let at = strongest.entry((track, line.window)).or_default();
                if line.hits > at.0 {
                    let key_lock = u8::from(line.playback == RungPlayback::KeyLocked);
                    *at = (line.hits, line.speed.0, key_lock);
                }
            }
            None => {
                if let Some(at) = other_lines.get_mut(line.window as usize) {
                    *at = (*at).max(line.hits);
                }
            }
        }
    }
    let mut lines: Vec<(usize, u32, u32, f64, u8)> = strongest
        .into_iter()
        .map(|((track, window), (hits, speed, key_lock))| (track, window, hits, speed, key_lock))
        .collect();
    lines.sort_by_key(|&(track, window, ..)| (track, window));

    let turntable = Ladder::Turntable.rungs(0);
    let native = turntable
        .iter()
        .position(|rung| (rung.speed().0 - 1.0).abs() < 1e-9)
        .unwrap_or(0);
    // Other files are numbered by first appearance, so that no number
    // gives a file's place in the library.
    let mut other_numbers: HashMap<u32, usize> = HashMap::new();
    let mut window_views = Vec::new();
    for &window in windows {
        eprintln!("figure-data: window {window}");
        let mut measured = map_in_order(&turntable, jobs, |&rung| {
            window_hits(&index, &samples, window, rung)
        });
        let by_asset: Vec<Vec<FileLine>> = measured
            .iter_mut()
            .map(|(_, hits)| lines_by_asset(hits))
            .collect();
        // The search's own lines of this window on the turntable rungs:
        // each is the strongest view of its alignment, so the hits counted
        // here on its rung for its file are at least its hits, and no file
        // has more hits on a turntable rung here than its strongest line
        // of the search on either ladder.
        let mut strongest_of: HashMap<u32, u32> = HashMap::new();
        for line in trace.lines.iter().filter(|line| line.window == window) {
            let at = strongest_of.entry(line.asset.0).or_default();
            *at = (*at).max(line.hits);
            if line.playback != RungPlayback::Turntable {
                continue;
            }
            let counted = turntable
                .iter()
                .position(|rung| (rung.speed().0 - line.speed.0).abs() < 1e-9)
                .and_then(|rung| {
                    by_asset[rung]
                        .iter()
                        .find(|counted| counted.asset == line.asset.0)
                })
                .map_or(0, |counted| counted.line);
            if counted < line.hits {
                return Err(format!(
                    "window {window}: a line of {} hits at {} is counted here as {counted}",
                    line.hits, line.speed.0
                ));
            }
        }
        for line in by_asset.iter().flatten() {
            let searched = strongest_of.get(&line.asset).copied().unwrap_or(0);
            if line.line >= MIX_MIN_LINE_HITS && line.line > searched {
                return Err(format!(
                    "window {window}: {} agreeing hits counted here where the search's strongest line of the file has {searched}",
                    line.line
                ));
            }
        }
        let named_line = |rung: usize| {
            by_asset[rung]
                .iter()
                .filter(|line| track_of.contains_key(&line.asset))
                .map(|line| line.line)
                .max()
                .unwrap_or(0)
        };
        let best = (0..turntable.len())
            .max_by_key(|&rung| (named_line(rung), std::cmp::Reverse(rung)))
            .unwrap_or(native);
        let rungs = turntable
            .iter()
            .zip(&measured)
            .zip(&by_asset)
            .map(|((rung, (pairs, hits)), lines)| MixRung {
                speed: rung.speed().0,
                pairs: *pairs,
                hits: hits.len(),
                named: lines
                    .iter()
                    .filter_map(|line| {
                        let track = *track_of.get(&line.asset)?;
                        (line.line >= MIX_MIN_LINE_HITS).then_some([track as u32, line.line])
                    })
                    .collect(),
                strongest_other: lines
                    .iter()
                    .filter(|line| !track_of.contains_key(&line.asset))
                    .map(|line| line.line)
                    .filter(|&line| line >= MIX_MIN_LINE_HITS)
                    .max()
                    .unwrap_or(0),
            })
            .collect();
        let mut file_of = |asset: u32| match track_of.get(&asset) {
            Some(&track) => track,
            None => {
                let next = other_numbers.len();
                tracks.len() + *other_numbers.entry(asset).or_insert(next)
            }
        };
        let mut rungs_shown = vec![best];
        if native != best {
            rungs_shown.push(native);
        }
        let shown = rungs_shown
            .into_iter()
            .map(|rung| {
                let speed = turntable[rung].speed().0;
                let per_second = profile.frames(1.0);
                MixHits {
                    speed,
                    hits: measured[rung]
                        .1
                        .iter()
                        .map(|hit| {
                            (
                                (hit.seconds * 1000.0).round() / 1000.0,
                                file_of(hit.asset),
                                f64::from(hit.frame) / per_second,
                                u8::from(hit.agrees),
                            )
                        })
                        .collect(),
                    files: by_asset[rung]
                        .iter()
                        .map(|line| {
                            (
                                file_of(line.asset),
                                line.hits,
                                line.line,
                                (line.offset / per_second * 1000.0).round() / 1000.0,
                            )
                        })
                        .collect(),
                }
            })
            .collect();
        window_views.push(MixWindow {
            window,
            start_seconds: f64::from(window) * WINDOW_SECONDS,
            rungs,
            shown,
        });
    }

    fs::create_dir_all(output)
        .map_err(|error| format!("cannot create {}: {error}", output.display()))?;
    let view = MixView {
        made: MixMade {
            command: command_line(),
            ladder_profile: profile.id(),
            ladder_hash_design: gunfinger_core::hash::design(),
            ladder_search_design: search::design(Matcher::Fitted),
            library_files: index.assets().len(),
            library_postings: index.posting_count(),
        },
        seconds,
        window_seconds: WINDOW_SECONDS,
        line_span_frames: MIX_LINE_SPAN_FRAMES,
        tracks,
        detections,
        weaker,
        lines,
        other_lines,
        windows: window_views,
    };
    write_json(&output.join("mix.json"), &view)
}

/// The command line with every path reduced to its file name, so that no
/// local directory is written.
fn command_line() -> String {
    std::env::args()
        .map(|arg| match arg.rsplit_once('/') {
            Some((_, name)) => name.to_owned(),
            None => arg,
        })
        .collect::<Vec<_>>()
        .join(" ")
}

fn write_json(path: &PathBuf, value: &impl Serialize) -> Result<(), String> {
    let text = serde_json::to_string(value).map_err(|error| error.to_string())?;
    fs::write(path, text).map_err(|error| format!("cannot write {}: {error}", path.display()))
}

#[cfg(test)]
mod tests {
    use std::f64::consts::PI;

    use super::*;

    const RATE: f64 = 8000.0;

    /// Bursts of 50 ms, one every 250 ms, alternating between 1 kHz (STFT
    /// bin 128) and 2 kHz (bin 256).
    fn two_tones(seconds: f64) -> Vec<f32> {
        (0..(seconds * RATE) as usize)
            .map(|n| {
                let t = n as f64 / RATE;
                let slot = (t / 0.25) as usize;
                let within = t - slot as f64 * 0.25;
                if within >= 0.05 {
                    return 0.0;
                }
                let hz = if slot.is_multiple_of(2) {
                    1000.0
                } else {
                    2000.0
                };
                let envelope = (PI * within / 0.05).sin();
                (0.5 * envelope * (2.0 * PI * hz * t).sin()) as f32
            })
            .collect()
    }

    /// Tone bursts at pseudo-random frequencies, a new pair every 50 ms.
    fn track(seconds: f64) -> Vec<f32> {
        let mut state: u64 = 147;
        let mut next = move || {
            state = state
                .wrapping_mul(6_364_136_223_846_793_005)
                .wrapping_add(1);
            (state >> 33) as f64 / f64::from(1_u32 << 31)
        };
        let burst = (0.05 * RATE) as usize;
        let mut samples = vec![0.0_f32; (seconds * RATE) as usize];
        for chunk in samples.chunks_mut(burst) {
            let tones = [200.0 + 3300.0 * next(), 200.0 + 3300.0 * next()];
            for (i, sample) in chunk.iter_mut().enumerate() {
                let t = i as f64 / RATE;
                let envelope = (PI * i as f64 / burst as f64).sin();
                let value: f64 = tones.iter().map(|hz| (2.0 * PI * hz * t).sin()).sum();
                *sample = (0.3 * envelope * value) as f32;
            }
        }
        samples
    }

    fn played(samples: &[f32], speed: f64, from: f64, seconds: f64) -> Vec<f32> {
        (0..(seconds * RATE) as usize)
            .map(|i| {
                let at = from * RATE + i as f64 * speed;
                let (whole, fraction) = (at.floor() as usize, at.fract() as f32);
                samples[whole] * (1.0 - fraction) + samples[whole + 1] * fraction
            })
            .collect()
    }

    fn unbase64(text: &str) -> Vec<u8> {
        const TABLE: &[u8; 64] =
            b"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
        let mut bytes = Vec::new();
        for chunk in text.as_bytes().chunks(4) {
            let mut value = 0_u32;
            let mut kept = 0;
            for (i, &symbol) in chunk.iter().enumerate() {
                if symbol != b'=' {
                    let digit = TABLE.iter().position(|&t| t == symbol).unwrap() as u32;
                    value |= digit << (18 - 6 * i);
                    kept += 1;
                }
            }
            for i in 0..kept - 1 {
                bytes.push((value >> (16 - 8 * i)) as u8);
            }
        }
        bytes
    }

    #[test]
    fn the_densest_run_holds_the_offsets_within_the_span_of_its_first() {
        let offsets = [10.0, 10.5, 11.5, 12.0, 12.6, 40.0, 90.0];

        // 10, 10.5, 11.5 and 12 lie within 2 frames; 12.6 does not join 10,
        // and the run from 10.5 is no larger, so the earlier one stays.
        assert_eq!(densest_run(&offsets), 0..4);
        assert_eq!(densest_run(&[]), 0..0);
    }

    #[test]
    fn a_files_agreeing_hits_are_marked_and_counted() {
        let hit = |asset, offset| WindowHit {
            seconds: 0.0,
            asset,
            frame: 0,
            offset,
            agrees: false,
        };
        let mut hits = [
            hit(7, 40.0),
            hit(7, 10.0),
            hit(3, 5.0),
            hit(7, 11.5),
            hit(7, 10.5),
        ];

        let lines = lines_by_asset(&mut hits);

        assert_eq!(lines.len(), 2);
        assert_eq!((lines[0].asset, lines[0].hits, lines[0].line), (3, 1, 1));
        assert_eq!((lines[1].asset, lines[1].hits, lines[1].line), (7, 4, 3));
        assert!((lines[1].offset - 32.0 / 3.0).abs() < 1e-9);
        let agreeing: Vec<bool> = hits.iter().map(|hit| hit.agrees).collect();
        assert_eq!(agreeing, [false, true, true, true, true]);
    }

    #[test]
    fn base64_matches_the_standard_vectors() {
        for (bytes, text) in [
            ("", ""),
            ("f", "Zg=="),
            ("fo", "Zm8="),
            ("foo", "Zm9v"),
            ("foobar", "Zm9vYmFy"),
        ] {
            assert_eq!(base64(bytes.as_bytes()), text);
            assert_eq!(unbase64(text), bytes.as_bytes());
        }
    }

    #[test]
    fn a_signal_of_known_tones_comes_back_with_its_peaks_pairs_and_picture() {
        let samples = two_tones(30.0);
        let reference = Reference::of(&samples, "tones.wav", 1).unwrap();
        let span = Span::new(10.0, 10.0, &reference.profile);
        let view = reference_view(&samples, &reference, span);

        // Every peak of the excerpt, and only those, at one of the tones.
        let in_span = reference
            .peaks
            .iter()
            .filter(|peak| span.holds_frame(peak.frame))
            .count();
        assert_eq!(view.peaks.len(), in_span);
        assert!(view.peaks.len() >= 30);
        assert!(view.peaks.iter().all(|&[frame, bin, _]| {
            (0.0..1250.0).contains(&(frame * 2.0))
                && ((bin - 128.0).abs() < 0.5 || (bin - 256.0).abs() < 0.5)
        }));
        // Each pair's hash is the hash of its two peaks.
        let point = |at: u32| Point {
            frame: view.peaks[at as usize][0],
            bin: view.peaks[at as usize][1] as f32,
        };
        assert!(!view.pairs.is_empty());
        assert!(
            view.pairs
                .iter()
                .all(|&[a, b, hash]| pair_hash(point(a), point(b)).0 == hash)
        );
        // The picture is loudest in the rows of the two tones.
        let picture = &view.stft;
        let bytes = unbase64(&picture.base64);
        assert_eq!(bytes.len(), picture.rows * picture.columns);
        let row_mean = |row: usize| {
            let values = &bytes[row * picture.columns..(row + 1) * picture.columns];
            values.iter().map(|&v| f64::from(v)).sum::<f64>() / values.len() as f64
        };
        let tone_rows = [128 / STFT_POOL.1, 256 / STFT_POOL.1];
        let loudest = (0..picture.rows)
            .max_by(|&a, &b| row_mean(a).total_cmp(&row_mean(b)))
            .unwrap();
        assert!(tone_rows.contains(&loudest));
        assert!(row_mean(tone_rows[0]) > row_mean(80) + 50.0);
        // Event points and triplets lie in the excerpt and point into it.
        assert!(!view.events.is_empty() && !view.triplets.is_empty());
        assert!(view.triplets.iter().all(|triplet| {
            triplet[..3]
                .iter()
                .all(|&at| (at as usize) < view.events.len())
        }));
    }

    #[test]
    fn the_counts_written_are_the_searches_own() {
        let samples = track(60.0);
        let reference = Reference::of(&samples, "track.wav", 1).unwrap();
        let span = Span::new(10.0, 20.0, &reference.profile);
        let view = reference_view(&samples, &reference, span);
        let query = played(&samples, 1.03, 10.0, 20.0);

        let ladder = ladder_view(&reference, &view, &query, 2);
        let searched = search::search_with(
            &reference.ladder_index,
            &query,
            &Profile::CURRENT,
            &Ladder::Both.rungs(0),
            2,
            Matcher::Fitted.options(),
        );
        let detection = ladder.detection.as_ref().unwrap();
        assert_eq!(detection.hits, searched[0].evidence.hits);
        assert_eq!(detection.windows, searched[0].evidence.windows);
        let best = &ladder.rungs[ladder.best_rung];
        assert_eq!(best.playback, "turntable");
        assert!((best.speed - 1.03).abs() < 0.0041);
        assert!(ladder.offset_measured);
        // Off the right rung, almost no pair of the reference is kept.
        let kept = |text: &str| text.chars().filter(|&c| c == '1').count();
        assert!(
            kept(&ladder.pairs_kept_best_rung) > 10 * kept(&ladder.pairs_kept_native_rung).max(1)
        );

        let mapping = Mapping {
            first_step: span.first_step as f64,
            speed: 1.03,
            shift_bins: reference.profile.bins_shifted(1.03),
        };
        let wide = wide_options().unwrap();
        let invariant = invariant_view(&reference, &view, &query, mapping, &wide, 2);
        let events = FrontEnd::new(reference.profile).events(&query, 1);
        let fingerprints = invariant::fingerprints(&events, &reference.profile);
        let (detections, lines) = invariant_search(&reference, &fingerprints, 1);
        assert_eq!(invariant.fingerprints, fingerprints.len());
        assert_eq!(
            invariant.line_hits,
            lines.iter().map(|line| line.hits).sum::<u32>()
        );
        assert_eq!(
            invariant.detection.as_ref().unwrap().hits,
            detections[0].0.evidence.hits
        );
        assert!(invariant.line_hits > 50);
        assert_eq!(invariant.attributed_hits, invariant.line_hits);
        let marked = invariant.hits.iter().filter(|row| row[5] == 1).count();
        assert_eq!(marked as u32, invariant.attributed_hits);
    }
}
