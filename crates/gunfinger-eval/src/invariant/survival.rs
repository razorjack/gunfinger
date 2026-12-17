//! Event points and hashes of the invariant engine without a search
//! (experiment 0299), in the manner of `survival` (experiment 0001).
//!
//! Lossless excerpts of library files are played at turntable speeds and
//! under key lock and analysed as queries. The played speed says where
//! each reference event point lies in the query, so no search is needed
//! to count the event points found again, the query hashes that meet a
//! reference posting at the true alignment, and, for the reference
//! triplets whose three points were all found, what kept the query from
//! hashing them alike.
//!
//! Brief 93 adds three damages as `robust` makes them, each on a turntable
//! render at `robust`'s two speeds: a high-pass at 1 kHz, the broadcast
//! processing, and an equal-level blend with the next excerpt drawn; brief
//! 101 two more, a bass boost of 12 dB and 12 dB of hard clipping; brief
//! 117 two filters, a DJ mixer's bass kill and a low-pass at 2 kHz. And
//! beside the true hits per second of query, the postings per second of
//! reference, so that a hash design that only stores more does not look
//! better than it is.
//!
//! With `Breakdown::BeforeQuota` (brief 117) it also follows every
//! reference triplet before the quota (every candidate the design forms)
//! to the first step that loses it, counts the true hits the query's
//! hashes would have against an index of every candidate, and counts the
//! true hits in each window of query time, windows without a hit
//! included; the two filters are rendered only then.
//!
//! With `lost_points` (brief 121) each reference event point is also
//! described on the reference's side and, when it is not found again,
//! given a cause (`lost_points`), on two more renders at speed 1.00: the
//! excerpt starting on the reference's grid of steps, and half a step
//! later, which separates the grid's sampling from the speed.

use std::collections::{BTreeSet, HashSet};
use std::fs;
use std::path::Path;

use gunfinger_core::decode::{Excerpt, decode};
use gunfinger_core::invariant::hash::Design;
use gunfinger_core::invariant::hash::{
    EventPoint, Fields, RATIO_LEVELS, Triplet, candidates, reference_triplets, triplets,
};
use gunfinger_core::invariant::index::RATIO_WINDOW;
use gunfinger_core::invariant::transform::{Transform, step_count};
use gunfinger_core::invariant::{FrontEnd, Index, Profile};
use gunfinger_core::library::Library;
use gunfinger_core::parallel::map_in_order;
use gunfinger_core::search::WINDOW_SECONDS;
use gunfinger_core::store::{PeakRecord, RecordHeader};
use serde::Serialize;

use super::lost_points::{Described, Energies, LostOctave, describe};
use crate::clusters::Clusters;
use crate::render::{Encoding, Playback, RENDER_RATE, encode, limited, render_samples_as_indexed};
use crate::rng::Rng;
use crate::robust::{
    BASE_SPEEDS, BASS_BOOST, BASS_KILL, BROADCAST, BroadcastPart, HIGH_PASS_1K, LOW_PASS_2K,
    clipped, mixed,
};
use crate::sweep::SPEEDS_PERCENT;

const EXCERPT_SECONDS: f64 = 30.0;
/// Query time at either end of an excerpt that no count takes points
/// from: a tile there reaches past the excerpt.
const MARGIN_SECONDS: f64 = 2.0;
/// A reference point is found again in a query point at most this far
/// from where the speed puts it, in query steps and bins.
const POINT_STEPS: f64 = 2.0;
const POINT_BINS: f64 = 1.0;
/// A query hash meets a reference posting whose anchor lies at most this
/// far from where the speed puts the query's, in reference steps and bins.
const HIT_STEPS: f64 = 2.0;
const HIT_BINS: f64 = 1.5;
/// Turntable speeds that shift the spectrum by half a bin more than a
/// whole number of bins, where a point lies between two bins.
const HALF_BIN_SHIFTS: [f64; 6] = [-7.5, -3.5, -0.5, 0.5, 3.5, 7.5];
/// The speeds of `Speeds::Wide` (brief 100), for turntable and key lock
/// alike: from 0.70 to 1.40, two points apart within 10% of the native
/// speed and four or five beyond.
const WIDE_SPEEDS: [f64; 23] = [
    0.70, 0.75, 0.80, 0.84, 0.88, 0.90, 0.92, 0.94, 0.96, 0.98, 1.00, 1.02, 1.04, 1.06, 1.08, 1.10,
    1.12, 1.16, 1.20, 1.25, 1.30, 1.35, 1.40,
];
/// The widest offset between a render's timeline and the source's that is
/// looked for, in reference steps.
const WIDEST_OFFSET_STEPS: f64 = 6.0;
/// The ratio's moves are counted from this many levels down to as many
/// up; the ends hold everything beyond.
const RATIO_MOVES: i64 = 5;
/// The search's windows of query time (`WINDOW_SECONDS`), from the
/// excerpt's start: the interior meets the first three, 8, 10 and 8 s of
/// it.
const WINDOWS: usize = 3;
const _: () = assert!(EXCERPT_SECONDS == WINDOWS as f64 * WINDOW_SECONDS);

/// An excerpt measured: the file and where the excerpt starts.
#[derive(Clone, Serialize)]
pub struct Excerpted {
    pub asset: String,
    pub start_seconds: f64,
}

#[derive(Serialize)]
pub struct SurvivalReport {
    pub seed: u64,
    pub excerpt_seconds: f64,
    /// One excerpt of each, every file a different recording.
    pub files: Vec<Excerpted>,
    pub profiles: Vec<ProfileSurvival>,
}

#[derive(Serialize)]
pub struct ProfileSurvival {
    pub profile: String,
    pub hashes: String,
    /// The share of query hashes that meet their reference, averaged over
    /// the turntable speeds: what profiles are compared by (experiment
    /// 0299 chose the atoms' Q by it).
    pub mean_turntable_meeting_share: f64,
    pub mean_key_lock_meeting_share: f64,
    pub conditions: Vec<Condition>,
}

/// One playback over every file.
#[derive(Serialize)]
pub struct Condition {
    pub key_lock: bool,
    /// The damage of the render, as `robust` names it; none when absent.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub damage: Option<&'static str>,
    pub speed_percent: f64,
    /// Where the excerpt starts against the reference's grid of steps, on
    /// the renders `lost_points` adds; none for the drawn start.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub start: Option<&'static str>,
    /// Bins the playback shifts the spectrum by.
    pub bins_shifted: f64,
    pub counts: Counts,
    /// Each file's share of query hashes that meet their reference.
    pub meeting_share_per_file: Vec<f64>,
    /// Each file's true hits in each window of query time, a window
    /// without one counted as 0 (`Breakdown::BeforeQuota` only).
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub window_hits_per_file: Vec<[u64; WINDOWS]>,
    /// Each file's offset between the render's timeline and the source's,
    /// in reference steps, as estimated and taken out before counting.
    pub offset_steps_per_file: Vec<f64>,
}

#[derive(Clone, Default, Serialize)]
pub struct Counts {
    /// Reference event points the excerpt's interior holds, less those
    /// the playback shifts out of the bins analysed.
    pub reference_points: u64,
    pub points_shifted_out: u64,
    pub points_found: u64,
    /// The found points by how far they lie from where the speed puts
    /// them, rounded: -2 to +2 query steps, and -1 to +1 bins.
    pub steps_moved: [u64; 5],
    pub bins_moved: [u64; 3],
    pub query_points: u64,
    pub query_seconds: f64,
    pub query_hashes: u64,
    pub query_hashes_meeting: u64,
    /// Query hashes that would meet their reference at the true alignment,
    /// by the same test, in an index of every candidate the reference's
    /// design forms (no quota): the most true hits any choice among those
    /// candidates can give these query hashes, and so the bound on what
    /// a re-ranking can add (`Breakdown::BeforeQuota` only).
    #[serde(skip_serializing_if = "Option::is_none")]
    pub query_hashes_meeting_before_quota: Option<u64>,
    /// The postings of the reference's index and the length of the whole
    /// reference file, summed over files.
    pub reference_postings: u64,
    pub reference_seconds: f64,
    /// Reference triplets (after the quota) anchored in the interior.
    pub reference_triplets: u64,
    /// Of those: all three points found again, each in a query point of
    /// its own; then also still an anchor followed by its partners, so
    /// that the found points make a triplet (the twin); then also made
    /// by the query's choice of partners; then also kept by the query's
    /// quota; then also hashed alike (the same bucket, the ratio within
    /// the lookup's window). Fields are compared as the profile's design
    /// hashes them, so a comparison a variant drops never differs.
    pub all_points_found: u64,
    pub in_order: u64,
    pub formed: u64,
    pub kept: u64,
    pub kept_and_alike: u64,
    /// Of the kept twins, those whose lookup finds their reference
    /// triplet's posting: `kept_and_alike` and the twins a neighbour
    /// lookup recovers across a class's edge.
    pub kept_and_met: u64,
    /// Of the twins, those that hash alike, whatever the query formed
    /// and kept.
    pub alike: u64,
    /// Of the twins, those in which each field differs, counted apart; a
    /// twin may differ in several.
    pub differs: Differs,
    /// Of the twins, by how many levels the ratio moved, from
    /// `-RATIO_MOVES` or less to `RATIO_MOVES` or more.
    pub ratio_moved: [u64; 11],
    pub octaves: Vec<OctaveCounts>,
    /// The reference's candidates before the quota, anchored in the
    /// interior, by the octave of the anchor's bin, each counted at the
    /// first step that loses it (`Breakdown::BeforeQuota` only).
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub eligible: Vec<Eligible>,
    /// The reference's event points by octave, described and, when lost,
    /// given a cause (`lost_points` only).
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub lost: Vec<LostOctave>,
}

/// What became of the reference's candidates, a diagnostic on the
/// reference's side, in the order the steps are tried: the anchor not
/// found again; a partner not found, or two points found in one query
/// point; the found points not a triplet the query forms (its choice of
/// partners changed, or a partner no longer follows the anchor); formed,
/// but with a field that differs or a ratio beyond the lookup's window;
/// alike but left out by the reference's quota; and kept and alike. For
/// a dense query without neighbour lookups a kept and alike candidate is
/// met by its twin's lookup; a query that keeps a quota may drop the
/// twin, and a neighbour lookup may meet a twin whose fields differ. The
/// bound on the scored true hits is `query_hashes_meeting_before_quota`.
#[derive(Clone, Default, Serialize)]
pub struct Eligible {
    pub candidates: u64,
    pub anchor_gone: u64,
    pub partner_gone: u64,
    pub partners_changed: u64,
    pub field_changed: u64,
    pub quota_rejected: u64,
    pub kept_and_alike: u64,
}

impl Eligible {
    fn add(&mut self, other: &Eligible) {
        self.candidates += other.candidates;
        self.anchor_gone += other.anchor_gone;
        self.partner_gone += other.partner_gone;
        self.partners_changed += other.partners_changed;
        self.field_changed += other.field_changed;
        self.quota_rejected += other.quota_rejected;
        self.kept_and_alike += other.kept_and_alike;
    }
}

#[derive(Clone, Default, Serialize)]
pub struct Differs {
    pub upper_interval: u64,
    pub lower_interval: u64,
    pub band: u64,
    pub later_gap_longer: u64,
    pub magnitude_order: u64,
    /// Each magnitude comparison apart: `m3 > m2`, `m3 > m1`, `m1 > m2`.
    pub magnitude_bits: [u64; 3],
    pub frequency_order: u64,
    pub ratio_beyond_window: u64,
}

/// Counts by the octave of the reference bin (an anchor's, for triplets
/// and hashes).
#[derive(Clone, Default, Serialize)]
pub struct OctaveCounts {
    pub event_points: u64,
    pub event_points_found: u64,
    pub reference_triplets: u64,
    pub query_hashes: u64,
    pub query_hashes_meeting: u64,
}

impl Counts {
    fn new(profile: &Profile) -> Counts {
        Counts {
            octaves: vec![OctaveCounts::default(); octaves(profile)],
            ..Counts::default()
        }
    }

    fn add(&mut self, other: &Counts) {
        self.reference_points += other.reference_points;
        self.points_shifted_out += other.points_shifted_out;
        self.points_found += other.points_found;
        add_each(&mut self.steps_moved, &other.steps_moved);
        add_each(&mut self.bins_moved, &other.bins_moved);
        self.query_points += other.query_points;
        self.query_seconds += other.query_seconds;
        self.query_hashes += other.query_hashes;
        self.query_hashes_meeting += other.query_hashes_meeting;
        if let Some(other) = other.query_hashes_meeting_before_quota {
            *self.query_hashes_meeting_before_quota.get_or_insert(0) += other;
        }
        self.reference_postings += other.reference_postings;
        self.reference_seconds += other.reference_seconds;
        self.reference_triplets += other.reference_triplets;
        self.all_points_found += other.all_points_found;
        self.in_order += other.in_order;
        self.formed += other.formed;
        self.kept += other.kept;
        self.kept_and_alike += other.kept_and_alike;
        self.kept_and_met += other.kept_and_met;
        self.alike += other.alike;
        self.differs.upper_interval += other.differs.upper_interval;
        self.differs.lower_interval += other.differs.lower_interval;
        self.differs.band += other.differs.band;
        self.differs.later_gap_longer += other.differs.later_gap_longer;
        self.differs.magnitude_order += other.differs.magnitude_order;
        add_each(
            &mut self.differs.magnitude_bits,
            &other.differs.magnitude_bits,
        );
        self.differs.frequency_order += other.differs.frequency_order;
        self.differs.ratio_beyond_window += other.differs.ratio_beyond_window;
        add_each(&mut self.ratio_moved, &other.ratio_moved);
        for (octave, other) in self.octaves.iter_mut().zip(&other.octaves) {
            octave.event_points += other.event_points;
            octave.event_points_found += other.event_points_found;
            octave.reference_triplets += other.reference_triplets;
            octave.query_hashes += other.query_hashes;
            octave.query_hashes_meeting += other.query_hashes_meeting;
        }
        if self.eligible.len() < other.eligible.len() {
            self.eligible
                .resize(other.eligible.len(), Eligible::default());
        }
        for (eligible, other) in self.eligible.iter_mut().zip(&other.eligible) {
            eligible.add(other);
        }
        if self.lost.len() < other.lost.len() {
            self.lost.resize(other.lost.len(), LostOctave::default());
        }
        for (lost, other) in self.lost.iter_mut().zip(&other.lost) {
            lost.add(other);
        }
    }

    fn meeting_share(&self) -> f64 {
        share(self.query_hashes_meeting, self.query_hashes)
    }

    /// True hits per second of query: query hashes that meet their
    /// reference at the true alignment.
    pub fn hits_per_second(&self) -> f64 {
        self.query_hashes_meeting as f64 / self.query_seconds.max(f64::MIN_POSITIVE)
    }

    pub fn postings_per_second(&self) -> f64 {
        self.reference_postings as f64 / self.reference_seconds.max(f64::MIN_POSITIVE)
    }
}

fn add_each(sums: &mut [u64], other: &[u64]) {
    for (sum, other) in sums.iter_mut().zip(other) {
        *sum += other;
    }
}

fn share(part: u64, whole: u64) -> f64 {
    part as f64 / whole.max(1) as f64
}

fn octaves(profile: &Profile) -> usize {
    profile.bins.div_ceil(profile.bins_per_octave as usize)
}

/// Which speeds the playbacks have.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Speeds {
    /// The sweep's speeds and the half-bin speeds (experiment 0299).
    Sweep,
    /// `WIDE_SPEEDS`, past the ladder's 8% (brief 100).
    Wide,
}

/// The playbacks measured, turntable first and in order of speed, then
/// key lock: with `Speeds::Sweep`, the sweep's speeds and the half-bin
/// speeds on a turntable and the sweep's speeds under key lock; with
/// `Speeds::Wide`, `WIDE_SPEEDS` for both.
fn playbacks(profile: &Profile, speeds: Speeds) -> Vec<Playback> {
    if speeds == Speeds::Wide {
        return WIDE_SPEEDS
            .iter()
            .map(|&speed| Playback::Turntable(speed))
            .chain(WIDE_SPEEDS.iter().map(|&tempo| Playback::KeyLocked(tempo)))
            .collect();
    }
    let mut turntable: Vec<f64> = SPEEDS_PERCENT
        .iter()
        .map(|percent| 1.0 + percent / 100.0)
        .chain(
            HALF_BIN_SHIFTS
                .iter()
                .map(|bins| 2.0_f64.powf(bins / f64::from(profile.bins_per_octave))),
        )
        .collect();
    turntable.sort_by(f64::total_cmp);
    turntable
        .into_iter()
        .map(Playback::Turntable)
        .chain(
            SPEEDS_PERCENT
                .iter()
                .map(|percent| Playback::KeyLocked(1.0 + percent / 100.0)),
        )
        .collect()
}

/// A damage `robust` makes, applied to a turntable render.
#[derive(Debug, Clone, Copy, PartialEq)]
enum Damage {
    None,
    HighPass1k,
    Broadcast,
    /// The next excerpt drawn, at the same playback, mixed in at the same
    /// RMS level.
    Blend,
    BassBoost,
    Clipping,
    BassKill,
    LowPass2k,
    /// A stage of the broadcast processing alone, or the chain without its
    /// fast compressor (brief 128).
    BroadcastPart(BroadcastPart),
}

impl Damage {
    /// In the order they are rendered: brief 101's two after brief 93's
    /// three, so that the earlier renders do not change.
    const MEASURED: [Damage; 5] = [
        Damage::HighPass1k,
        Damage::Broadcast,
        Damage::Blend,
        Damage::BassBoost,
        Damage::Clipping,
    ];
    /// Brief 117's filters, after `MEASURED`, under
    /// `Breakdown::BeforeQuota` only.
    const FILTERS: [Damage; 2] = [Damage::BassKill, Damage::LowPass2k];
    /// Brief 128's stages of the broadcast processing, last, with
    /// `--broadcast-parts` only.
    const BROADCAST_PARTS: [Damage; 4] = [
        Damage::BroadcastPart(BroadcastPart::SlowCompressor),
        Damage::BroadcastPart(BroadcastPart::FastCompressor),
        Damage::BroadcastPart(BroadcastPart::Limiter),
        Damage::BroadcastPart(BroadcastPart::WithoutFast),
    ];

    /// `robust`'s name of the condition.
    fn name(self) -> Option<&'static str> {
        match self {
            Damage::None => None,
            Damage::HighPass1k => Some("high-pass-1khz"),
            Damage::Broadcast => Some("broadcast"),
            Damage::Blend => Some("blend-0db"),
            Damage::BassBoost => Some("bass-boost-12db"),
            Damage::Clipping => Some("clipping-12db"),
            Damage::BassKill => Some("bass-kill-26db"),
            Damage::LowPass2k => Some("low-pass-2khz"),
            Damage::BroadcastPart(part) => Some(part.name()),
        }
    }

    fn filter(self) -> Option<&'static str> {
        match self {
            Damage::HighPass1k => Some(HIGH_PASS_1K),
            Damage::Broadcast => Some(BROADCAST),
            Damage::BassBoost => Some(BASS_BOOST),
            Damage::BassKill => Some(BASS_KILL),
            Damage::LowPass2k => Some(LOW_PASS_2K),
            Damage::BroadcastPart(part) => Some(part.filter()),
            Damage::None | Damage::Blend | Damage::Clipping => None,
        }
    }
}

/// What one render plays.
#[derive(Debug, Clone, Copy)]
struct Render {
    playback: Playback,
    damage: Damage,
    start: Start,
}

/// Where a render's excerpt starts.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
enum Start {
    /// Where the draw put it, anywhere against the grid of steps.
    Drawn,
    /// On the reference's grid: the drawn start rounded down to a step.
    OnGrid,
    /// Half a step after `OnGrid`.
    HalfStep,
}

impl Start {
    fn name(self) -> Option<&'static str> {
        match self {
            Start::Drawn => None,
            Start::OnGrid => Some("on-grid"),
            Start::HalfStep => Some("half-step"),
        }
    }

    /// The excerpt's start in seconds for a drawn start of `seconds`.
    fn seconds(self, profile: &Profile, seconds: f64) -> f64 {
        let on_grid = profile.seconds(profile.steps(seconds).floor());
        match self {
            Start::Drawn => seconds,
            Start::OnGrid => on_grid,
            Start::HalfStep => on_grid + profile.seconds(0.5),
        }
    }
}

/// The renders measured: every playback undamaged (`playbacks`), then,
/// with `damages`, each damage at `robust`'s two turntable speeds, the
/// filters too under `Breakdown::BeforeQuota` and the broadcast parts with
/// `broadcast_parts`; then with `lost_points` speed 1.00 started on the
/// grid and half a step off it.
fn renders(
    profile: &Profile,
    speeds: Speeds,
    damages: bool,
    breakdown: Breakdown,
    broadcast_parts: bool,
    lost_points: bool,
) -> Vec<Render> {
    let undamaged = playbacks(profile, speeds)
        .into_iter()
        .map(|playback| Render {
            playback,
            damage: Damage::None,
            start: Start::Drawn,
        });
    let filters: &[Damage] = match breakdown {
        Breakdown::Standard => &[],
        Breakdown::BeforeQuota => &Damage::FILTERS,
    };
    let parts: &[Damage] = if broadcast_parts {
        &Damage::BROADCAST_PARTS
    } else {
        &[]
    };
    let measured: Vec<Damage> = if damages {
        Damage::MEASURED
            .iter()
            .chain(filters)
            .chain(parts)
            .copied()
            .collect()
    } else {
        Vec::new()
    };
    let damaged = measured.into_iter().flat_map(|damage| {
        BASE_SPEEDS.into_iter().map(move |speed| Render {
            playback: Playback::Turntable(speed),
            damage,
            start: Start::Drawn,
        })
    });
    let starts: &[Start] = if lost_points {
        &[Start::OnGrid, Start::HalfStep]
    } else {
        &[]
    };
    let grid = starts.iter().map(|&start| Render {
        playback: Playback::Turntable(1.0),
        damage: Damage::None,
        start,
    });
    undamaged.chain(damaged).chain(grid).collect()
}

/// The speed a playback's render has: the renderer rounds a turntable's
/// sample rate to whole hertz and a key lock's tempo to four decimals.
fn rendered_speed(playback: Playback) -> f64 {
    match playback {
        Playback::Turntable(speed) => {
            (f64::from(RENDER_RATE) * speed).round() / f64::from(RENDER_RATE)
        }
        Playback::KeyLocked(tempo) => (tempo * 1e4).round() / 1e4,
    }
}

/// Where a playback puts the reference's points in the query: query step
/// `q` holds reference step `start_steps + offset_steps + speed * q`, and
/// reference bin `b` sounds at query bin `b + shift_bins`.
#[derive(Debug, Clone, Copy)]
struct Mapping {
    start_steps: f64,
    offset_steps: f64,
    speed: f64,
    shift_bins: f64,
}

impl Mapping {
    fn new(profile: &Profile, start_seconds: f64, playback: Playback) -> Mapping {
        let speed = rendered_speed(playback);
        Mapping {
            start_steps: profile.steps(start_seconds),
            offset_steps: 0.0,
            speed,
            shift_bins: match playback {
                Playback::Turntable(_) => profile.bins_shifted(speed),
                Playback::KeyLocked(_) => 0.0,
            },
        }
    }

    /// The reference step and bin of a query position.
    fn reference(&self, step: f64, bin: f64) -> (f64, f64) {
        (
            self.start_steps + self.offset_steps + self.speed * step,
            bin - self.shift_bins,
        )
    }

    /// The query step and bin of a reference position.
    fn query(&self, step: f64, bin: f64) -> (f64, f64) {
        (
            (step - self.start_steps - self.offset_steps) / self.speed,
            bin + self.shift_bins,
        )
    }
}

/// The steps of query time whose points, and whose triplets by their
/// anchors, are counted: the excerpt less its margins. A margin is longer
/// than the partner box at the slowest speed (1.11 s of query time at
/// 0.92, 1.46 s at `WIDE_SPEEDS`' 0.70) and a tile together, so a counted
/// anchor's box lies inside the excerpt.
struct Interior {
    from: f64,
    to: f64,
}

impl Interior {
    fn new(profile: &Profile) -> Interior {
        Interior {
            from: profile.steps(MARGIN_SECONDS),
            to: profile.steps(EXCERPT_SECONDS - MARGIN_SECONDS),
        }
    }

    fn holds(&self, step: f64) -> bool {
        (self.from..=self.to).contains(&step)
    }
}

/// What the screening counts beside the measures of experiments
/// 0299-0441.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Breakdown {
    Standard,
    /// Brief 117's: each candidate before the quota followed to the step
    /// that loses it, an index of every candidate, the true hits per
    /// window, and with the damages two filters after them.
    BeforeQuota,
}

pub struct Options<'a> {
    pub seed: u64,
    pub files: usize,
    /// The profiles measured on the same renders, for comparing variants.
    pub profiles: &'a [Profile],
    /// Whether the damages are rendered as well as the playbacks.
    pub damages: bool,
    pub speeds: Speeds,
    pub breakdown: Breakdown,
    /// Whether lost reference points are described and given a cause
    /// (brief 121).
    pub lost_points: bool,
    /// Whether the stages of the broadcast processing are rendered after
    /// the other damages (brief 128).
    pub broadcast_parts: bool,
    /// Library files whose recordings (by `clusters`) are not drawn, so
    /// that a confirmation measures other recordings than a screening.
    pub avoid: &'a [String],
    pub jobs: usize,
}

/// Measures one excerpt of each of `options.files` library files, each a
/// different recording by `clusters`, drawn with the seed among the files
/// of `durations` (library path and seconds) long enough.
pub fn run(
    library: &Library,
    durations: &[(String, f64)],
    clusters: &Clusters,
    work: &Path,
    options: &Options,
) -> Result<SurvivalReport, String> {
    let Options {
        seed,
        files,
        profiles,
        damages,
        speeds,
        breakdown,
        lost_points,
        broadcast_parts,
        avoid,
        jobs,
    } = *options;
    let avoided: BTreeSet<String> = avoid
        .iter()
        .flat_map(|asset| clusters.cluster_of(asset))
        .collect();
    let durations: Vec<(String, f64)> = durations
        .iter()
        .filter(|(asset, _)| !avoided.contains(asset))
        .cloned()
        .collect();
    let excerpts = draw(&durations, clusters, seed, files, source_needed(speeds));
    if damages && excerpts.len() < 2 {
        return Err(String::from(
            "the blend mixes another recording's excerpt in: measure 2 files or more",
        ));
    }
    // A directory of this run's own: two runs at once never share a render.
    let dir = work
        .join("event-survival")
        .join(std::process::id().to_string());
    fs::create_dir_all(&dir).map_err(|error| error.to_string())?;
    let front_ends: Vec<FrontEnd> = profiles.iter().copied().map(FrontEnd::new).collect();
    let numbered: Vec<(usize, &Excerpted)> = excerpts.iter().enumerate().collect();
    // Per file, per profile, per render.
    let measured: Vec<Vec<Vec<Measured>>> = map_in_order(&numbered, jobs, |(number, excerpt)| {
        let partner = &excerpts[(number + 1) % excerpts.len()];
        let counts = measure(
            library,
            excerpt,
            partner,
            &front_ends,
            options,
            &dir.join(number.to_string()),
        );
        eprintln!("measured {}", excerpt.asset);
        counts
    })
    .into_iter()
    .collect::<Result<_, String>>()?;
    fs::remove_dir(&dir).map_err(|error| error.to_string())?;
    let profiles = front_ends
        .iter()
        .enumerate()
        .map(|(number, front_end)| {
            let profile = front_end.profile();
            let conditions: Vec<Condition> = renders(
                profile,
                speeds,
                damages,
                breakdown,
                broadcast_parts,
                lost_points,
            )
            .into_iter()
            .enumerate()
            .map(|(position, render)| {
                let per_file = measured.iter().map(|file| &file[number][position]);
                let mut counts = Counts::new(profile);
                for file in per_file.clone() {
                    counts.add(&file.counts);
                }
                let mapping = Mapping::new(profile, 0.0, render.playback);
                Condition {
                    key_lock: matches!(render.playback, Playback::KeyLocked(_)),
                    damage: render.damage.name(),
                    speed_percent: (mapping.speed - 1.0) * 100.0,
                    start: render.start.name(),
                    bins_shifted: mapping.shift_bins,
                    counts,
                    meeting_share_per_file: per_file
                        .clone()
                        .map(|file| file.counts.meeting_share())
                        .collect(),
                    window_hits_per_file: per_file
                        .clone()
                        .filter_map(|file| file.window_hits)
                        .collect(),
                    offset_steps_per_file: per_file.map(|file| file.offset_steps).collect(),
                }
            })
            .collect();
            let mean = |key_lock: bool| {
                let shares: Vec<f64> = conditions
                    .iter()
                    .filter(|condition| {
                        condition.key_lock == key_lock && condition.damage.is_none()
                    })
                    .map(|condition| condition.counts.meeting_share())
                    .collect();
                shares.iter().sum::<f64>() / shares.len().max(1) as f64
            };
            ProfileSurvival {
                profile: profile.id(),
                hashes: profile.hash.id(),
                mean_turntable_meeting_share: mean(false),
                mean_key_lock_meeting_share: mean(true),
                conditions,
            }
        })
        .collect();
    Ok(SurvivalReport {
        seed,
        excerpt_seconds: EXCERPT_SECONDS,
        files: excerpts,
        profiles,
    })
}

/// The source an excerpt needs, in excerpt lengths: the fastest playback
/// reads 1.08 times the excerpt's length (1.40 times with
/// `Speeds::Wide`), and a little more is kept.
fn source_needed(speeds: Speeds) -> f64 {
    match speeds {
        Speeds::Sweep => 1.1,
        Speeds::Wide => 1.42,
    }
}

/// One excerpt of each of the first `files` shuffled files that are long
/// enough and of a recording not drawn yet, away from the file's ends,
/// each with `needed` excerpt lengths of source after its start.
fn draw(
    durations: &[(String, f64)],
    clusters: &Clusters,
    seed: u64,
    files: usize,
    needed: f64,
) -> Vec<Excerpted> {
    let mut rng = Rng::new(seed);
    let mut shuffled: Vec<&(String, f64)> = durations.iter().collect();
    rng.shuffle(&mut shuffled);
    let mut taken: BTreeSet<String> = BTreeSet::new();
    let mut excerpts = Vec::new();
    for (asset, duration) in shuffled {
        let needed = needed * EXCERPT_SECONDS;
        if excerpts.len() == files || *duration < 4.0 * needed || taken.contains(asset) {
            continue;
        }
        taken.extend(clusters.cluster_of(asset));
        let earliest = 0.15 * duration;
        let latest = 0.85 * duration - needed;
        excerpts.push(Excerpted {
            asset: asset.clone(),
            start_seconds: earliest + rng.unit() * (latest - earliest),
        });
    }
    excerpts
}

/// The counts of one excerpt under each profile and each render the
/// options name; `partner` is the excerpt a blend mixes in.
fn measure(
    library: &Library,
    excerpt: &Excerpted,
    partner: &Excerpted,
    front_ends: &[FrontEnd],
    options: &Options,
    scratch: &Path,
) -> Result<Vec<Vec<Measured>>, String> {
    let Options {
        damages,
        speeds,
        breakdown,
        lost_points,
        broadcast_parts,
        ..
    } = *options;
    let source = library.root.join(&excerpt.asset);
    let asset = library
        .assets
        .iter()
        .find(|asset| asset.path == excerpt.asset)
        .ok_or_else(|| format!("{} is not in the library", excerpt.asset))?;
    let rate = front_ends[0].profile().sample_rate;
    let whole = decode(&source, rate, Excerpt::default()).map_err(|error| error.to_string())?;
    let references: Vec<Reference> = front_ends
        .iter()
        .map(|front_end| {
            let profile = front_end.profile();
            let record = PeakRecord {
                header: RecordHeader {
                    profile: profile.id(),
                    source: asset.clone(),
                    duration_seconds: whole.samples.len() as f64 / f64::from(rate),
                },
                peaks: front_end.events(&whole.samples, 1),
            };
            let points: Vec<EventPoint> = record.peaks.iter().map(EventPoint::from).collect();
            let seconds = record.header.duration_seconds;
            let before_quota = match breakdown {
                Breakdown::Standard => None,
                Breakdown::BeforeQuota => Some(BeforeQuota::of(&record, &points, profile)?),
            };
            let lost = lost_points.then(|| {
                let transform = Transform::new(profile);
                // The steps the interior maps to at any speed measured,
                // and a tile beyond.
                let start = profile.steps(excerpt.start_seconds) as usize;
                let reach = profile.steps(source_needed(speeds) * EXCERPT_SECONDS) as usize;
                let steps = start.saturating_sub(2 * profile.tile_steps + 1)
                    ..(start + reach + 2 * profile.tile_steps + 1)
                        .min(step_count(whole.samples.len(), profile));
                let energies = Energies::of(&whole.samples, profile, &transform, steps);
                let described = points
                    .iter()
                    .map(|point| describe(profile, &energies, point))
                    .collect();
                LostPoints {
                    transform,
                    described,
                }
            });
            Ok(Reference {
                lost,
                triplets: reference_triplets(&points, profile),
                before_quota,
                index: Index::build(&[record], profile).map_err(|error| error.to_string())?,
                points,
                seconds,
            })
        })
        .collect::<Result<_, String>>()?;
    drop(whole);

    let mut counts: Vec<Vec<Measured>> = front_ends.iter().map(|_| Vec::new()).collect();
    let rendered = scratch.with_extension(Encoding::Lossless.extension());
    for render in renders(
        front_ends[0].profile(),
        speeds,
        damages,
        breakdown,
        broadcast_parts,
        lost_points,
    ) {
        let playback = render.playback;
        let start_seconds = render
            .start
            .seconds(front_ends[0].profile(), excerpt.start_seconds);
        let samples = render_samples_as_indexed(
            &source,
            start_seconds,
            EXCERPT_SECONDS,
            playback,
            render.damage.filter(),
        )?;
        let samples = match render.damage {
            Damage::None => samples,
            Damage::HighPass1k
            | Damage::Broadcast
            | Damage::BassBoost
            | Damage::BassKill
            | Damage::LowPass2k
            | Damage::BroadcastPart(_) => limited(samples),
            Damage::Clipping => limited(clipped(&samples)),
            Damage::Blend => {
                let other = render_samples_as_indexed(
                    &library.root.join(&partner.asset),
                    partner.start_seconds,
                    EXCERPT_SECONDS,
                    playback,
                    None,
                )?;
                limited(mixed(&samples, &other, 0.0))
            }
        };
        encode(&samples, None, Encoding::Lossless, &rendered)?;
        let query =
            decode(&rendered, rate, Excerpt::default()).map_err(|error| error.to_string())?;
        for ((front_end, reference), counts) in front_ends.iter().zip(&references).zip(&mut counts)
        {
            let profile = front_end.profile();
            let points: Vec<EventPoint> = front_end
                .events(&query.samples, 1)
                .iter()
                .map(EventPoint::from)
                .collect();
            let mapping = Mapping::new(profile, start_seconds, playback);
            let energies = reference.lost.as_ref().map(|lost| {
                let steps = 0..step_count(query.samples.len(), profile);
                Energies::of(&query.samples, profile, &lost.transform, steps)
            });
            counts.push(count(
                profile,
                reference,
                &points,
                mapping,
                energies.as_ref(),
            ));
        }
    }
    fs::remove_file(&rendered).map_err(|error| error.to_string())?;
    Ok(counts)
}

/// One render's counts, and the offset taken out of its timeline first.
struct Measured {
    counts: Counts,
    offset_steps: f64,
    /// Under `Breakdown::BeforeQuota`.
    window_hits: Option<[u64; WINDOWS]>,
}

/// A file as the index holds it.
struct Reference {
    points: Vec<EventPoint>,
    /// With `lost_points`: the atoms, and each point described.
    lost: Option<LostPoints>,
    triplets: Vec<Triplet>,
    before_quota: Option<BeforeQuota>,
    index: Index,
    /// The whole file's length.
    seconds: f64,
}

/// The reference's side of `lost_points`.
struct LostPoints {
    transform: Transform,
    /// Each of the reference's points, in order; none where the energies
    /// computed do not hold its tile.
    described: Vec<Option<Described>>,
}

/// Every triplet a reference's design forms, before the quota, and an
/// index of them all.
struct BeforeQuota {
    candidates: Vec<Triplet>,
    every_candidate: Index,
}

impl BeforeQuota {
    fn of(
        record: &PeakRecord,
        points: &[EventPoint],
        profile: &Profile,
    ) -> Result<BeforeQuota, String> {
        // A quota no second reaches keeps every candidate.
        let unlimited = Profile {
            hash: Design {
                quota: usize::MAX,
                ..profile.hash
            },
            ..*profile
        };
        Ok(BeforeQuota {
            candidates: candidates(points),
            every_candidate: Index::build(std::slice::from_ref(record), &unlimited)
                .map_err(|error| error.to_string())?,
        })
    }
}

/// Counts one query's points (ordered by step, then bin) against its
/// reference; `energies` are the query's, with `lost_points`.
fn count(
    profile: &Profile,
    reference: &Reference,
    query: &[EventPoint],
    mapping: Mapping,
    energies: Option<&Energies>,
) -> Measured {
    let mapping = Mapping {
        offset_steps: offset(&reference.points, query, mapping),
        ..mapping
    };
    let interior = Interior::new(profile);
    let octave_of = |bin: f64| {
        (bin.round().clamp(0.0, (profile.bins - 1) as f64) as usize)
            / profile.bins_per_octave as usize
    };
    let mut counts = Counts::new(profile);
    counts.query_seconds = profile.seconds(interior.to - interior.from);
    counts.reference_postings = reference.index.posting_count() as u64;
    counts.reference_seconds = reference.seconds;
    counts.query_points = query
        .iter()
        .filter(|point| interior.holds(f64::from(point.step)))
        .count() as u64;

    // The reference's event points, each looked for where the speed puts it.
    let found = |point: &EventPoint| {
        let (step, bin) = mapping.query(f64::from(point.step), f64::from(point.bin));
        nearest(query, step, bin)
    };
    if reference.lost.is_some() {
        counts.lost = vec![LostOctave::default(); octaves(profile)];
    }
    for (number, point) in reference.points.iter().enumerate() {
        let (step, bin) = mapping.query(f64::from(point.step), f64::from(point.bin));
        if !interior.holds(step) {
            continue;
        }
        if !(0.0..=(profile.bins - 1) as f64).contains(&bin) {
            counts.points_shifted_out += 1;
            continue;
        }
        let near = nearest(query, step, bin);
        if let (Some(lost), Some(energies)) = (&reference.lost, energies)
            && let Some(described) = lost.described[number]
        {
            counts.lost[octave_of(f64::from(point.bin))].count(
                profile,
                described,
                near.is_some(),
                query,
                energies,
                step,
                bin,
            );
        }
        let octave = &mut counts.octaves[octave_of(f64::from(point.bin))];
        counts.reference_points += 1;
        octave.event_points += 1;
        if let Some(found) = near {
            counts.points_found += 1;
            octave.event_points_found += 1;
            let moved = |by: f64, widest: f64| (by.round() + widest) as usize;
            counts.steps_moved[moved(f64::from(found.step) - step, POINT_STEPS)] += 1;
            counts.bins_moved[moved(f64::from(found.bin) - bin, POINT_BINS)] += 1;
        }
    }

    // The query's hashes, each looked up as a search would.
    let window_steps = profile.steps(WINDOW_SECONDS);
    let mut window_hits = [0; WINDOWS];
    let query_triplets = triplets(query, profile);
    for triplet in &query_triplets {
        let anchor = triplet.0[0];
        if !interior.holds(f64::from(anchor.step)) {
            continue;
        }
        let (step, bin) = mapping.reference(f64::from(anchor.step), f64::from(anchor.bin));
        let meets_in = |index: &Index| {
            index.near(triplet.hash(profile)).iter().any(|posting| {
                (f64::from(posting.step()) - step).abs() <= HIT_STEPS
                    && (f64::from(posting.bin()) - bin).abs() <= HIT_BINS
            })
        };
        let meets = meets_in(&reference.index);
        if let Some(before_quota) = &reference.before_quota {
            *counts.query_hashes_meeting_before_quota.get_or_insert(0) +=
                u64::from(meets_in(&before_quota.every_candidate));
        }
        let octave = &mut counts.octaves[octave_of(bin)];
        counts.query_hashes += 1;
        octave.query_hashes += 1;
        if meets {
            counts.query_hashes_meeting += 1;
            octave.query_hashes_meeting += 1;
            let window = (f64::from(anchor.step) / window_steps) as usize;
            window_hits[window.min(WINDOWS - 1)] += 1;
        }
    }

    // The reference's triplets, each with the query points found for it.
    let key = places;
    let formed: HashSet<Places> = candidates(query).iter().map(key).collect();
    let kept: HashSet<Places> = query_triplets.iter().map(key).collect();
    for triplet in &reference.triplets {
        let anchor = triplet.0[0];
        let (step, _) = mapping.query(f64::from(anchor.step), f64::from(anchor.bin));
        if !interior.holds(step) {
            continue;
        }
        counts.reference_triplets += 1;
        counts.octaves[octave_of(f64::from(anchor.bin))].reference_triplets += 1;
        let Some(points) = found_apart(triplet, found) else {
            continue;
        };
        counts.all_points_found += 1;
        let Some(twin) = twin(points) else {
            continue;
        };
        counts.in_order += 1;
        let (own, twins) = (triplet.fields(profile), twin.fields(profile));
        let moved = i64::from(twins.ratio) - i64::from(own.ratio);
        counts.ratio_moved[(moved.clamp(-RATIO_MOVES, RATIO_MOVES) + RATIO_MOVES) as usize] += 1;
        let differs = differing(&own, &twins);
        counts.differs.upper_interval += u64::from(differs.upper_interval);
        counts.differs.lower_interval += u64::from(differs.lower_interval);
        counts.differs.band += u64::from(differs.band);
        counts.differs.later_gap_longer += u64::from(differs.later_gap_longer);
        counts.differs.magnitude_order += u64::from(differs.magnitude_order);
        for (bit, count) in counts.differs.magnitude_bits.iter_mut().enumerate() {
            *count += u64::from(differs.magnitude_bits & (0b100 >> bit) != 0);
        }
        counts.differs.frequency_order += u64::from(differs.frequency_order);
        counts.differs.ratio_beyond_window += u64::from(differs.ratio_beyond_window);
        let alike = !differs.any();
        counts.alike += u64::from(alike);
        if formed.contains(&key(&twin)) {
            counts.formed += 1;
            if kept.contains(&key(&twin)) {
                counts.kept += 1;
                counts.kept_and_alike += u64::from(alike);
                let met = reference
                    .index
                    .near(twin.hash(profile))
                    .iter()
                    .any(|posting| {
                        posting.step() == anchor.step
                            && posting.bin() == u32::from(anchor.bin)
                            && posting.span() == triplet.span()
                    });
                counts.kept_and_met += u64::from(met);
            }
        }
    }
    if let Some(before_quota) = &reference.before_quota {
        counts.eligible = vec![Eligible::default(); octaves(profile)];
        count_eligible(
            profile,
            reference,
            before_quota,
            query,
            &formed,
            mapping,
            &mut counts,
        );
    }
    Measured {
        counts,
        offset_steps: mapping.offset_steps,
        window_hits: reference.before_quota.as_ref().map(|_| window_hits),
    }
}

/// The places of a triplet's three points, which name it in a set.
type Places = [(u32, u16); 3];

fn places(triplet: &Triplet) -> Places {
    triplet.0.map(|point| (point.step, point.bin))
}

/// Follows each of the reference's candidates anchored in the interior to
/// the first step that loses it (`Eligible`); `formed` holds the places of
/// every triplet the query forms.
fn count_eligible(
    profile: &Profile,
    reference: &Reference,
    before_quota: &BeforeQuota,
    query: &[EventPoint],
    formed: &HashSet<Places>,
    mapping: Mapping,
    counts: &mut Counts,
) {
    let interior = Interior::new(profile);
    let kept: HashSet<Places> = reference.triplets.iter().map(places).collect();
    let found = |point: &EventPoint| {
        let (step, bin) = mapping.query(f64::from(point.step), f64::from(point.bin));
        nearest(query, step, bin)
    };
    for triplet in &before_quota.candidates {
        let anchor = triplet.0[0];
        let (step, _) = mapping.query(f64::from(anchor.step), f64::from(anchor.bin));
        if !interior.holds(step) {
            continue;
        }
        let octave = usize::from(anchor.bin) / profile.bins_per_octave as usize;
        let eligible = &mut counts.eligible[octave];
        eligible.candidates += 1;
        if found(&anchor).is_none() {
            eligible.anchor_gone += 1;
            continue;
        }
        let Some(points) = found_apart(triplet, found) else {
            eligible.partner_gone += 1;
            continue;
        };
        let Some(twin) = twin(points).filter(|twin| formed.contains(&places(twin))) else {
            eligible.partners_changed += 1;
            continue;
        };
        if differing(&triplet.fields(profile), &twin.fields(profile)).any() {
            eligible.field_changed += 1;
        } else if kept.contains(&places(triplet)) {
            eligible.kept_and_alike += 1;
        } else {
            eligible.quota_rejected += 1;
        }
    }
}

/// The offset in reference steps between the render's timeline and the
/// source's (the renderer's filters delay the audio a little): the middle
/// of the one-step interval that holds the most distances between a query
/// point's place by `mapping` and a reference point near it in its bin.
fn offset(reference: &[EventPoint], query: &[EventPoint], mapping: Mapping) -> f64 {
    let mut distances: Vec<f64> = Vec::new();
    for point in query {
        let (step, bin) = mapping.reference(f64::from(point.step), f64::from(point.bin));
        let from =
            reference.partition_point(|other| f64::from(other.step) < step - WIDEST_OFFSET_STEPS);
        distances.extend(
            reference[from..]
                .iter()
                .take_while(|other| f64::from(other.step) <= step + WIDEST_OFFSET_STEPS)
                .filter(|other| (f64::from(other.bin) - bin).abs() <= POINT_BINS)
                .map(|other| f64::from(other.step) - step),
        );
    }
    distances.sort_by(f64::total_cmp);
    let mut best = (0, 0.0);
    let mut end = 0;
    for (start, &first) in distances.iter().enumerate() {
        while end < distances.len() && distances[end] <= first + 1.0 {
            end += 1;
        }
        if end - start > best.0 {
            let inside = &distances[start..end];
            best = (
                inside.len(),
                inside.iter().sum::<f64>() / inside.len() as f64,
            );
        }
    }
    best.1
}

/// The point of `points` (ordered by step) nearest `step` and `bin`,
/// within the tolerances of a point found again.
fn nearest(points: &[EventPoint], step: f64, bin: f64) -> Option<EventPoint> {
    let distance = |point: &EventPoint| {
        (f64::from(point.step) - step).abs() + (f64::from(point.bin) - bin).abs()
    };
    let from = points.partition_point(|point| f64::from(point.step) < step - POINT_STEPS);
    points[from..]
        .iter()
        .take_while(|point| f64::from(point.step) <= step + POINT_STEPS)
        .filter(|point| (f64::from(point.bin) - bin).abs() <= POINT_BINS)
        .min_by(|a, b| distance(a).total_cmp(&distance(b)))
        .copied()
}

/// The query points found for a reference triplet's three, in the
/// triplet's order: `None` when a point was not found, or two were found
/// in one query point.
fn found_apart(
    triplet: &Triplet,
    found: impl Fn(&EventPoint) -> Option<EventPoint>,
) -> Option<[EventPoint; 3]> {
    let [first, second, third] = triplet.0;
    let points = [found(&first)?, found(&second)?, found(&third)?];
    let place = |point: &EventPoint| (point.step, point.bin);
    let [a, b, c] = points.each_ref().map(place);
    (a != b && a != c && b != c).then_some(points)
}

/// The triplet a query makes of an anchor and two partners found, the
/// partners in the order it puts them (by step, then bin): `None` when a
/// partner no longer follows the anchor in time.
fn twin(points: [EventPoint; 3]) -> Option<Triplet> {
    let [first, mut second, mut third] = points;
    if (third.step, third.bin) < (second.step, second.bin) {
        std::mem::swap(&mut second, &mut third);
    }
    (second.step > first.step).then_some(Triplet([first, second, third]))
}

/// Which fields of two triplets' hashes differ; the ratio differs when
/// it is beyond the lookup's window.
struct Differing {
    upper_interval: bool,
    lower_interval: bool,
    band: bool,
    later_gap_longer: bool,
    magnitude_order: bool,
    /// The magnitude comparisons that differ, as the field's bits.
    magnitude_bits: u32,
    frequency_order: bool,
    ratio_beyond_window: bool,
}

impl Differing {
    fn any(&self) -> bool {
        self.upper_interval
            || self.lower_interval
            || self.band
            || self.later_gap_longer
            || self.magnitude_order
            || self.frequency_order
            || self.ratio_beyond_window
    }
}

fn differing(a: &Fields, b: &Fields) -> Differing {
    Differing {
        upper_interval: a.upper_interval != b.upper_interval,
        lower_interval: a.lower_interval != b.lower_interval,
        band: a.band != b.band,
        later_gap_longer: a.later_gap_longer != b.later_gap_longer,
        magnitude_order: a.magnitude_order != b.magnitude_order,
        magnitude_bits: a.magnitude_order ^ b.magnitude_order,
        frequency_order: a.frequency_order != b.frequency_order,
        ratio_beyond_window: a.ratio.abs_diff(b.ratio) > RATIO_WINDOW,
    }
}

pub fn print(report: &SurvivalReport) {
    println!(
        "{} excerpts of {:.0} s, one of each of {} recordings (seed {}); lossless renders",
        report.files.len(),
        report.excerpt_seconds,
        report.files.len(),
        report.seed
    );
    for profile in &report.profiles {
        println!();
        println!("{}", profile.profile);
        println!("{}", profile.hashes);
        println!(
            "{:>9} {:>7} {:>7} {:>8} {:>13} {:>6} {:>6} | {:>6} {:>6} {:>6} {:>6} {:>6} {:>6} | {:>14}",
            "speed",
            "bins",
            "points",
            "hashes",
            "(files)",
            "hits/s",
            "post/s",
            "found3",
            "order",
            "formed",
            "kept",
            "alike",
            "met",
            "offset (files)"
        );
        for condition in &profile.conditions {
            let counts = &condition.counts;
            let per_file = &condition.meeting_share_per_file;
            let offsets = &condition.offset_steps_per_file;
            let of_triplets = |part: u64| 100.0 * share(part, counts.reference_triplets);
            println!(
                "{:>8.3}% {:>7.2} {:>6.1}% {:>7.1}% {:>5.1}-{:>5.1}% {:>6.2} {:>6.2} | {:>5.1}% {:>5.1}% {:>5.1}% {:>5.1}% {:>5.1}% {:>5.1}% | {:>5.2} to {:>5.2}{}{}",
                condition.speed_percent,
                condition.bins_shifted,
                100.0 * share(counts.points_found, counts.reference_points),
                100.0 * counts.meeting_share(),
                100.0 * per_file.iter().copied().fold(f64::INFINITY, f64::min),
                100.0 * per_file.iter().copied().fold(0.0, f64::max),
                counts.hits_per_second(),
                counts.postings_per_second(),
                of_triplets(counts.all_points_found),
                of_triplets(counts.in_order),
                of_triplets(counts.formed),
                of_triplets(counts.kept),
                of_triplets(counts.kept_and_alike),
                of_triplets(counts.kept_and_met),
                offsets.iter().copied().fold(f64::INFINITY, f64::min),
                offsets.iter().copied().fold(f64::NEG_INFINITY, f64::max),
                if condition.key_lock { "  key lock" } else { "" },
                condition
                    .damage
                    .map(|damage| format!("  {damage}"))
                    .unwrap_or_default()
            );
        }
        println!(
            "query hashes meeting their reference, mean over the turntable speeds: {:.2}%; under key lock: {:.2}%",
            100.0 * profile.mean_turntable_meeting_share,
            100.0 * profile.mean_key_lock_meeting_share
        );
        for (name, pooled) in pooled_kinds(profile) {
            print_pooled(name, &pooled);
        }
    }
}

/// Each kind of playback that ran (turntable, key lock, each damage) with
/// its speeds' counts pooled; a kind with no render is left out, as the
/// damages are without `--variants`.
fn pooled_kinds(profile: &ProfileSurvival) -> Vec<(&'static str, Counts)> {
    let kinds = [(false, None), (true, None)]
        .into_iter()
        .chain(Damage::MEASURED.map(|damage| (false, damage.name())));
    kinds
        .filter_map(|(key_lock, damage)| {
            let ran: Vec<&Condition> = profile
                .conditions
                .iter()
                .filter(|condition| condition.key_lock == key_lock && condition.damage == damage)
                .collect();
            let first = ran.first()?;
            let mut pooled = Counts {
                octaves: vec![OctaveCounts::default(); first.counts.octaves.len()],
                ..Counts::default()
            };
            for condition in ran {
                pooled.add(&condition.counts);
            }
            let name = match (key_lock, damage) {
                (_, Some(damage)) => damage,
                (true, None) => "key lock",
                (false, None) => "turntable",
            };
            Some((name, pooled))
        })
        .collect()
}

/// The breakdowns of one kind of playback, its speeds pooled.
fn print_pooled(name: &str, counts: &Counts) {
    let found = counts.in_order;
    let percent = |part: u64, whole: u64| 100.0 * share(part, whole);
    println!("{name}, every speed pooled:");
    println!(
        "  reference triplets with all three points found: {:.1}%, and still an anchor before its partners: {:.1}%; of those twins {:.1}% hash alike, and a field differs in (counted apart):",
        percent(counts.all_points_found, counts.reference_triplets),
        percent(found, counts.reference_triplets),
        percent(counts.alike, found)
    );
    let differs = &counts.differs;
    println!(
        "    upper interval {:.1}%, lower interval {:.1}%, band {:.1}%, later gap longer {:.1}%, magnitude order {:.1}% (m3>m2 {:.1}%, m3>m1 {:.1}%, m1>m2 {:.1}%), frequency order {:.1}%, ratio beyond +-{RATIO_WINDOW} {:.1}%",
        percent(differs.upper_interval, found),
        percent(differs.lower_interval, found),
        percent(differs.band, found),
        percent(differs.later_gap_longer, found),
        percent(differs.magnitude_order, found),
        percent(differs.magnitude_bits[0], found),
        percent(differs.magnitude_bits[1], found),
        percent(differs.magnitude_bits[2], found),
        percent(differs.frequency_order, found),
        percent(differs.ratio_beyond_window, found)
    );
    println!(
        "  true hits per second of query {:.2}; postings per second of reference {:.2}",
        counts.hits_per_second(),
        counts.postings_per_second()
    );
    let row = |cells: &[u64]| {
        cells
            .iter()
            .map(|&cell| format!("{:.1}", percent(cell, cells.iter().sum())))
            .collect::<Vec<_>>()
            .join(" ")
    };
    println!(
        "  the ratio moved by -{RATIO_MOVES} or less to +{RATIO_MOVES} or more of {RATIO_LEVELS} levels (%): {}",
        row(&counts.ratio_moved)
    );
    println!(
        "  found points moved by -2 to +2 steps (%): {}; by -1 to +1 bins (%): {}",
        row(&counts.steps_moved),
        row(&counts.bins_moved)
    );
    println!(
        "  {:>6} {:>13} {:>7} {:>9} {:>13} {:>8} {:>15}",
        "octave", "event points", "found", "triplets", "query hashes", "meeting", "of the meeting"
    );
    for (octave, of) in counts.octaves.iter().enumerate() {
        println!(
            "  {:>6} {:>12.1}% {:>6.1}% {:>8.1}% {:>12.1}% {:>7.1}% {:>14.1}%",
            octave + 1,
            percent(of.event_points, counts.reference_points),
            percent(of.event_points_found, of.event_points),
            percent(of.reference_triplets, counts.reference_triplets),
            percent(of.query_hashes, counts.query_hashes),
            percent(of.query_hashes_meeting, of.query_hashes),
            percent(of.query_hashes_meeting, counts.query_hashes_meeting)
        );
    }
    if !counts.eligible.is_empty() {
        print_eligible(counts);
    }
}

/// The reference's candidates before the quota by the step that lost
/// them, per second of query, by the anchor's octave and in all.
fn print_eligible(counts: &Counts) {
    let mut all = Eligible::default();
    for octave in &counts.eligible {
        all.add(octave);
    }
    let per_second = |count: u64| count as f64 / counts.query_seconds.max(f64::MIN_POSITIVE);
    println!(
        "  candidates before the quota, per second of query: {:>6} {:>8} {:>8} {:>8} {:>8} {:>8} {:>8} {:>8}",
        "octave", "all", "anchor", "partner", "choice", "field", "quota", "hit"
    );
    let rows = counts
        .eligible
        .iter()
        .enumerate()
        .map(|(octave, of)| ((octave + 1).to_string(), of))
        .chain(std::iter::once((String::from("all"), &all)));
    for (name, of) in rows {
        println!(
            "  {:>55} {:>8.2} {:>8.2} {:>8.2} {:>8.2} {:>8.2} {:>8.2} {:>8.2}",
            name,
            per_second(of.candidates),
            per_second(of.anchor_gone),
            per_second(of.partner_gone),
            per_second(of.partners_changed),
            per_second(of.field_changed),
            per_second(of.quota_rejected),
            per_second(of.kept_and_alike)
        );
    }
    println!(
        "  true hits per second of query {:.2}; in an index of every candidate {:.2}",
        counts.hits_per_second(),
        per_second(counts.query_hashes_meeting_before_quota.unwrap_or(0))
    );
}

#[cfg(test)]
mod tests {
    use super::*;

    const PROFILE: Profile = Profile::VERSION_0;

    fn point(step: u32, bin: u16) -> EventPoint {
        EventPoint::whole(step, bin, -20.0)
    }

    #[test]
    fn the_damages_follow_the_playbacks_in_the_order_they_were_registered() {
        let undamaged = renders(
            &PROFILE,
            Speeds::Sweep,
            false,
            Breakdown::Standard,
            false,
            false,
        );
        let all = renders(
            &PROFILE,
            Speeds::Sweep,
            true,
            Breakdown::Standard,
            false,
            false,
        );
        let names: Vec<&str> = all
            .iter()
            .filter_map(|render| render.damage.name())
            .collect();

        assert!(undamaged.iter().all(|render| render.damage == Damage::None));
        assert_eq!(all.len(), undamaged.len() + 10);
        assert!(
            all[..undamaged.len()]
                .iter()
                .all(|render| render.damage == Damage::None)
        );
        assert_eq!(
            names,
            [
                "high-pass-1khz",
                "high-pass-1khz",
                "broadcast",
                "broadcast",
                "blend-0db",
                "blend-0db",
                "bass-boost-12db",
                "bass-boost-12db",
                "clipping-12db",
                "clipping-12db",
            ]
        );
        let damaged = &all[undamaged.len()..];
        for (render, speed) in damaged.iter().zip(BASE_SPEEDS.iter().cycle()) {
            assert!(matches!(render.playback, Playback::Turntable(s) if s == *speed));
        }
        let filters: Vec<Option<&str>> = Damage::MEASURED.iter().map(|d| d.filter()).collect();
        assert_eq!(
            filters,
            [
                Some(HIGH_PASS_1K),
                Some(BROADCAST),
                None,
                Some(BASS_BOOST),
                None
            ]
        );
        let filters: Vec<Option<&str>> = Damage::FILTERS.iter().map(|d| d.filter()).collect();
        assert_eq!(filters, [Some(BASS_KILL), Some(LOW_PASS_2K)]);
        // Brief 117's filters follow the earlier damages, under its
        // breakdown alone.
        let broken_down = renders(
            &PROFILE,
            Speeds::Sweep,
            true,
            Breakdown::BeforeQuota,
            false,
            false,
        );
        assert_eq!(broken_down.len(), all.len() + 4);
        assert!(
            broken_down[..all.len()]
                .iter()
                .zip(&all)
                .all(|(a, b)| a.damage == b.damage)
        );
        let added: Vec<&str> = broken_down[all.len()..]
            .iter()
            .filter_map(|render| render.damage.name())
            .collect();
        assert_eq!(
            added,
            [
                "bass-kill-26db",
                "bass-kill-26db",
                "low-pass-2khz",
                "low-pass-2khz"
            ]
        );
        // Brief 128's broadcast parts follow every earlier damage, with
        // their flag alone.
        let with_parts = renders(
            &PROFILE,
            Speeds::Sweep,
            true,
            Breakdown::BeforeQuota,
            true,
            false,
        );
        assert_eq!(with_parts.len(), broken_down.len() + 8);
        assert!(
            with_parts[..broken_down.len()]
                .iter()
                .zip(&broken_down)
                .all(|(a, b)| a.damage == b.damage)
        );
        let parts: Vec<&str> = with_parts[broken_down.len()..]
            .iter()
            .filter_map(|render| render.damage.name())
            .collect();
        assert_eq!(
            parts,
            [
                "broadcast-slow-compressor",
                "broadcast-slow-compressor",
                "broadcast-fast-compressor",
                "broadcast-fast-compressor",
                "broadcast-limiter",
                "broadcast-limiter",
                "broadcast-without-fast",
                "broadcast-without-fast"
            ]
        );
        let undamaged_with_parts = renders(
            &PROFILE,
            Speeds::Sweep,
            false,
            Breakdown::BeforeQuota,
            true,
            false,
        );
        assert!(
            undamaged_with_parts
                .iter()
                .all(|render| render.damage == Damage::None)
        );
    }

    #[test]
    fn only_the_kinds_of_playback_that_ran_are_pooled() {
        let condition = |key_lock: bool, damage: Option<&'static str>, points: u64| Condition {
            key_lock,
            damage,
            speed_percent: 0.0,
            start: None,
            bins_shifted: 0.0,
            counts: Counts {
                reference_points: points,
                octaves: vec![OctaveCounts::default(); 5],
                ..Counts::default()
            },
            meeting_share_per_file: Vec::new(),
            window_hits_per_file: Vec::new(),
            offset_steps_per_file: Vec::new(),
        };
        let survival = |conditions: Vec<Condition>| ProfileSurvival {
            profile: String::new(),
            hashes: String::new(),
            mean_turntable_meeting_share: 0.0,
            mean_key_lock_meeting_share: 0.0,
            conditions,
        };

        let plain = survival(vec![
            condition(false, None, 10),
            condition(false, None, 5),
            condition(true, None, 7),
        ]);
        let pooled = pooled_kinds(&plain);
        let names: Vec<&str> = pooled.iter().map(|(name, _)| *name).collect();
        assert_eq!(names, ["turntable", "key lock"]);
        assert_eq!(pooled[0].1.reference_points, 15);

        let damaged = survival(vec![
            condition(false, None, 10),
            condition(false, Some("broadcast"), 3),
        ]);
        let names: Vec<&str> = pooled_kinds(&damaged)
            .iter()
            .map(|(name, _)| *name)
            .collect();
        assert_eq!(names, ["turntable", "broadcast"]);
    }

    #[test]
    fn a_mapping_and_its_inverse_agree() {
        let mapping = Mapping {
            offset_steps: 0.75,
            ..Mapping::new(&PROFILE, 90.0053, Playback::Turntable(1.05))
        };
        let (step, bin) = mapping.reference(1000.0, 200.0);
        // 90.0053 s are 11250.6625 steps; 5% up is 5.07 bins.
        assert!((step - (11250.6625 + 0.75 + 1050.0)).abs() < 1e-3);
        assert!((bin - (200.0 - 5.068)).abs() < 1e-2);
        let (back_step, back_bin) = mapping.query(step, bin);
        assert!((back_step - 1000.0).abs() < 1e-9);
        assert!((back_bin - 200.0).abs() < 1e-9);
    }

    #[test]
    fn key_lock_moves_time_and_leaves_bins() {
        let mapping = Mapping::new(&PROFILE, 0.0, Playback::KeyLocked(0.92));
        assert_eq!(mapping.reference(100.0, 50.0), (92.0, 50.0));
    }

    #[test]
    fn the_half_bin_speeds_shift_by_half_bins_and_stay_within_the_ladder() {
        let shifts: Vec<f64> = playbacks(&PROFILE, Speeds::Sweep)
            .into_iter()
            .filter_map(|playback| match playback {
                Playback::Turntable(speed) => Some(PROFILE.bins_shifted(speed)),
                Playback::KeyLocked(_) => None,
            })
            .collect();
        assert_eq!(shifts.len(), SPEEDS_PERCENT.len() + HALF_BIN_SHIFTS.len());
        assert!(shifts.is_sorted());
        for half in HALF_BIN_SHIFTS {
            assert!(shifts.iter().any(|shift| (shift - half).abs() < 1e-9));
            let speed = 2.0_f64.powf(half / 72.0);
            assert!((0.92..=1.08).contains(&speed));
        }
    }

    #[test]
    fn the_wide_speeds_reach_from_070_to_140_for_turntable_and_key_lock_alike() {
        let wide = playbacks(&PROFILE, Speeds::Wide);
        let turntable: Vec<f64> = wide
            .iter()
            .filter_map(|playback| match playback {
                Playback::Turntable(speed) => Some(*speed),
                Playback::KeyLocked(_) => None,
            })
            .collect();
        let key_lock: Vec<f64> = wide
            .iter()
            .filter_map(|playback| match playback {
                Playback::KeyLocked(tempo) => Some(*tempo),
                Playback::Turntable(_) => None,
            })
            .collect();
        assert_eq!(turntable, WIDE_SPEEDS);
        assert_eq!(key_lock, WIDE_SPEEDS);
        assert!(turntable.is_sorted());
        assert_eq!((turntable[0], turntable[22]), (0.70, 1.40));
        assert!(turntable.contains(&1.0));
        // The source read by the fastest playback fits the draw's margin.
        assert!(source_needed(Speeds::Wide) > 1.40);
        assert_eq!(source_needed(Speeds::Sweep), 1.1);
    }

    #[test]
    fn the_offset_is_where_most_points_agree() {
        let reference: Vec<EventPoint> = (0..200).map(|n| point(1000 + 37 * n, 100)).collect();
        // The query starts at reference step 1000 and runs a step late.
        let query: Vec<EventPoint> = (1..150).map(|n| point(37 * n - 1, 100)).collect();
        let mapping = Mapping {
            start_steps: 1000.0,
            offset_steps: 0.0,
            speed: 1.0,
            shift_bins: 0.0,
        };
        assert!((offset(&reference, &query, mapping) - 1.0).abs() < 1e-9);
    }

    #[test]
    fn the_nearest_point_is_within_two_steps_and_a_bin() {
        let points = [point(10, 50), point(12, 51), point(13, 53), point(20, 50)];
        assert_eq!(nearest(&points, 11.6, 50.6), Some(points[1]));
        assert_eq!(nearest(&points, 15.5, 50.0), None);
        assert_eq!(nearest(&points, 13.0, 54.2), None);
    }

    #[test]
    fn three_points_are_found_when_each_has_a_query_point_of_its_own() {
        let triplet = Triplet([point(10, 50), point(30, 60), point(50, 40)]);
        let later = |point: &EventPoint| {
            Some(EventPoint {
                step: point.step + 1,
                ..*point
            })
        };
        assert_eq!(
            found_apart(&triplet, later),
            Some([point(11, 50), point(31, 60), point(51, 40)])
        );
        assert_eq!(found_apart(&triplet, |_| Some(point(10, 50))), None);
        let without_one = |point: &EventPoint| (point.step != 30).then_some(*point);
        assert_eq!(found_apart(&triplet, without_one), None);
    }

    #[test]
    fn a_twin_puts_partners_in_the_querys_order_and_needs_them_after_the_anchor() {
        assert_eq!(
            twin([point(10, 50), point(41, 60), point(40, 40)]),
            Some(Triplet([point(10, 50), point(40, 40), point(41, 60)]))
        );
        // A partner on the anchor's own step is no partner in the query.
        assert_eq!(twin([point(10, 50), point(10, 60), point(40, 40)]), None);
    }

    #[test]
    fn fields_differ_one_by_one_and_the_ratio_only_beyond_the_window() {
        let triplet = Triplet([point(100, 128), point(165, 170), point(175, 112)]);
        let own = triplet.fields(&PROFILE);
        assert!(!differing(&own, &own).any());
        let near = Fields {
            ratio: own.ratio + RATIO_WINDOW,
            ..own
        };
        assert!(!differing(&own, &near).any());
        let far = Fields {
            ratio: own.ratio + RATIO_WINDOW + 1,
            band: own.band + 1,
            ..own
        };
        let differs = differing(&own, &far);
        assert!(differs.ratio_beyond_window && differs.band && !differs.magnitude_order);
    }
}
