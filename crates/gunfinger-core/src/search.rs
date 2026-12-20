//! Finding library assets in a query.
//!
//! Evidence for a track is a set of hash hits lying on one line,
//! `reference frame = speed * query frame + offset`, that persists over time:
//!
//! 1. On every rung of the speed ladder, each query hash hits the postings
//!    that share it. Within a window of query time, hits of one asset whose
//!    offsets agree to within a couple of frames form a line (`lines`).
//! 2. Lines of one asset in successive windows that predict the same
//!    reference time are chained (`chains`). A played record keeps its line
//!    for minutes; chance coincidences and briefly shared samples do not.

mod chains;
mod lines;
mod refine;

use std::cmp::Reverse;
use std::collections::HashMap;
use std::ops::Range;

use crate::confidence::{Confidence, Evidence, Pass, WindowRule};
use crate::hash::Point;
use crate::index::{AssetId, Index};
use crate::peaks::Peak;
use crate::profile::Profile;
use crate::spectrogram::Signal;
use crate::speed::{self, Playback, Rung, SpeedRatio};

/// A library asset found playing in the query.
#[derive(Debug, Clone, PartialEq)]
pub struct Detection {
    pub asset: AssetId,
    /// Query time of the first and last aligned hit, in seconds.
    pub start_seconds: f64,
    pub end_seconds: f64,
    /// Where those hits lie in the asset (reference time), in seconds.
    pub track_start_seconds: f64,
    pub track_end_seconds: f64,
    pub speed: SpeedRatio,
    /// For a key-locked detection, `speed` is the tempo; pitch is
    /// unchanged.
    pub playback: Playback,
    pub evidence: Evidence,
}

/// The matching settings as reports record them: the matcher, lines,
/// chains and the ladder's speeds. The version changes when matching
/// changes in a way these numbers do not show.
pub fn design(matcher: Matcher) -> String {
    format!(
        "lines-chains-v2 {} {} {} {}",
        matcher.name(),
        lines::design(),
        chains::design(),
        speed::design()
    )
}

/// One window's hits of one asset along one line: the evidence chains join
/// into detections.
#[derive(Debug, Clone, PartialEq)]
pub struct WindowLine {
    pub asset: AssetId,
    /// The window of query time, counted from the start of the query.
    pub window: u32,
    /// Query time of the first and last hit, in seconds.
    pub start_seconds: f64,
    pub end_seconds: f64,
    /// Where the first hit lies in the asset, in seconds.
    pub track_seconds: f64,
    /// The rung the line was found on.
    pub speed: SpeedRatio,
    pub playback: Playback,
    pub hits: u32,
}

/// A search with its evidence: every line found and, for each detection,
/// the lines its chain took.
pub struct Trace {
    /// As `search` returns them, strongest first.
    pub detections: Vec<Detection>,
    /// Sorted by asset and window.
    pub lines: Vec<WindowLine>,
    /// `chains[i]` holds the indexes in `lines` of `detections[i]`'s lines,
    /// in window order.
    pub chains: Vec<Vec<usize>>,
}

/// Window length in seconds, for showing where windows fall.
pub const WINDOW_SECONDS: f64 = lines::WINDOW_SECONDS;

pub use chains::{Links, STRONG_LINE_HITS};
pub(crate) use lines::Line;
pub use refine::{MIN_HITS_TO_FIT, MIN_HITS_TO_REFINE};

/// The two matchers (ADR 0008). Both look for candidates on the speed
/// ladder; they differ in which posting lists that search scans, which
/// lines chains may join, and how the evidence is measured.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub enum Matcher {
    /// The default since session 6. Candidates come from the ladder with
    /// the fullest `SKIPPED_SHARE` of posting lists set aside, chains join
    /// only lines from nearby rungs and cross an empty window only on a
    /// strong line, and each candidate is measured again at its fitted
    /// speed in every list (`Pass::Fitted`, 240 hits in 3 windows). Of
    /// the measured detections of one asset that overlap, the weaker is
    /// dropped only at the same speed (`SecondOverlap::SpansAtSpeed`,
    /// ADR 0021).
    #[default]
    Fitted,
    /// The matcher before session 6: one pass over the ladder with every
    /// posting list and any chain of lines (`Pass::Ladder`, 200 hits in 3
    /// windows).
    SinglePass,
}

/// The share of the fullest posting lists `Matcher::Fitted` sets aside
/// when looking for candidates: 18.7% of the postings of a large
/// collection, which find most chance candidates and little evidence
/// (experiments 0026, 0043).
pub const SKIPPED_SHARE: f64 = 0.01;

impl Matcher {
    pub fn options(self) -> Options {
        match self {
            Matcher::Fitted => Options {
                second_pass: true,
                links: Links {
                    nearby_rungs: true,
                    strong_across_gaps: true,
                },
                ..Options::default()
            },
            Matcher::SinglePass => Options::default(),
        }
    }

    /// The index this matcher searches, made from a freshly built one.
    pub fn index(self, index: Index) -> Index {
        match self {
            Matcher::Fitted => index.skipping_fullest(SKIPPED_SHARE),
            Matcher::SinglePass => index,
        }
    }

    /// The pass whose rule its detections meet.
    pub fn pass(self) -> Pass {
        match self {
            Matcher::Fitted => Pass::Fitted,
            Matcher::SinglePass => Pass::Ladder,
        }
    }

    pub fn name(self) -> &'static str {
        match self {
            Matcher::Fitted => "fitted-skip-0.01-links",
            Matcher::SinglePass => "single-pass",
        }
    }
}

/// Changes to matching. `Options::default()` is `Matcher::SinglePass`;
/// `Matcher::options` gives each matcher's, and the harness adds opt-in
/// changes under evaluation.
#[derive(Clone, Copy, Debug, Default, PartialEq)]
pub struct Options {
    /// The second pass (`refine`): each candidate with a few hits or more
    /// is measured again at its fitted speed, its evidence on that pass's
    /// scale (`Pass::Fitted`).
    pub second_pass: bool,
    /// Which lines a chain may join.
    pub links: Links,
    /// In the second pass, measure each stretch of a few windows again at
    /// its own speed when it drifts from the fitted one.
    pub speed_per_stretch: bool,
    /// Detections' boundaries leave out weak windows at either end; the
    /// evidence still counts them.
    pub trim_weak_ends: bool,
    /// Which detections of one asset overlap after the second pass.
    pub second_overlap: SecondOverlap,
    /// Which alignment the second pass measures a candidate at.
    pub second_pass_fit: SecondPassFit,
    /// Where the windows of query time fall: the product's search uses the
    /// first grid; `search_both_grids_with_progress` adds the second.
    pub grid: Grid,
    /// With a rule, the second pass also counts each candidate's hits in
    /// the windows of the grid half a window later, and its evidence is
    /// levelled by that rule (`identify --window-rule`, ADR 0028,
    /// proposed). Counted only at the chain's speed
    /// (`SecondPassFit::ChainSpeed`) without `speed_per_stretch`, the
    /// default matcher's measurement; with another, the evidence is left
    /// without the counts.
    pub window_rule: Option<WindowRule>,
}

/// Where the 10 s windows of query time fall (ADR 0027, proposed). Both
/// grids count the same peaks: only the window an anchor or a hit belongs
/// to changes.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub enum Grid {
    /// Windows start at the query's start.
    #[default]
    First,
    /// Windows start half a window earlier, so that their edges fall at
    /// the first grid's window centres: the first window covers the
    /// query's first 5 s. A play of 15-25 s that the first grid gives
    /// two windows can get three on this one (experiment 0712).
    Second,
}

impl Grid {
    /// The query frames added to a query frame before it is divided by the
    /// window's length to give its window. Adding 0.0 leaves every finite
    /// frame as it is, so the first grid's windows are those of the search
    /// before the second grid existed.
    pub(crate) fn shift_frames(self, profile: &Profile) -> f64 {
        match self {
            Grid::First => 0.0,
            Grid::Second => profile.frames(WINDOW_SECONDS) / 2.0,
        }
    }
}

/// The alignment the second pass measures a candidate at. Only the default
/// is the matcher's; the others are the harness's measurements of what the
/// chain's speed costs (experiments 0251-0253). Each leaves a candidate
/// with fewer than `MIN_HITS_TO_FIT` hits at the chain's speed as it is.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub enum SecondPassFit {
    /// The chain's speed through its strongest line.
    #[default]
    ChainSpeed,
    /// The most hits of the chain's speed and 41 speeds within 0.4% of it,
    /// the offset fitted again at each: a reference, which maximises over
    /// alignments.
    BestOfGrid,
    /// The grid's alignment with the most hits on alternate windows, its
    /// hits counted on the others, for each half: the reference without
    /// choosing on the hits it counts.
    CrossFitted,
    /// Fitted again to the drift of its own hits, at most two rounds within
    /// 0.4% of the chain's speed, keeping the last.
    Iterated,
    /// `Iterated` where the chain's speed is the mean of its rungs (fewer
    /// than 3 lines, or under 16 s between their centres), the chain's
    /// speed elsewhere (session 81).
    IteratedShortChains,
}

/// After the second pass, which detection of an asset overlaps a stronger
/// one of the same asset and is dropped. The second pass's margin can move
/// the facing ends of a play's two sides, split at a change of speed, into
/// each other's span (experiment 0175); the default keeps both (ADR 0021).
#[derive(Clone, Copy, Debug, PartialEq)]
pub enum SecondOverlap {
    /// Their spans overlap, as the second pass measured them: the default
    /// before ADR 0021, which drops one side of a pitch ride.
    Spans,
    /// Their first-pass detections overlap, which the first suppression has
    /// already ruled out (with `trim_weak_ends`, as trimmed): the second
    /// suppression is skipped (experiment 0178).
    Chains,
    /// Their spans overlap and their fitted speeds differ by at most this
    /// share of the stronger one's (experiment 0179). Repeats and versions
    /// at one speed are dropped; the sides of a pitch ride are kept.
    SpansAtSpeed(f64),
}

/// Within this share of the stronger one's speed, two overlapping
/// detections of one asset are one alignment (ADR 0021): the chain link
/// rule's limit, 1.5 steps of the ladder. The confident repeats and
/// versions within a play that the old rule dropped lie at most 0.40%
/// apart, the sides of a 1% ride at least 0.90% (experiment 0179).
pub const SAME_SPEED_SHARE: f64 = chains::NEARBY_SPEEDS;

impl Default for SecondOverlap {
    /// The default matcher's rule (ADR 0021).
    fn default() -> SecondOverlap {
        SecondOverlap::SpansAtSpeed(SAME_SPEED_SHARE)
    }
}

/// Searches `samples` (mono, at the profile's rate) for the assets of
/// `index` on each rung of `ladder` (normally `speed::ladder()`) in one
/// pass (`Matcher::SinglePass`), running rungs on `jobs` threads. Returns
/// the detections strongest first; the caller decides which are confident.
pub fn search(
    index: &Index,
    samples: &[f32],
    profile: &Profile,
    ladder: &[Rung],
    jobs: usize,
) -> Vec<Detection> {
    search_with(index, samples, profile, ladder, jobs, Options::default())
}

/// Like `search_with`, calling `progress` from the workers with the parts
/// of the first pass finished and their number after each part.
pub fn search_with_progress(
    index: &Index,
    samples: &[f32],
    profile: &Profile,
    ladder: &[Rung],
    jobs: usize,
    options: Options,
    progress: impl Fn(usize, usize) + Sync,
) -> Vec<Detection> {
    let search = Search {
        index,
        profile,
        ladder,
        jobs,
        options,
    };
    search.samples(Signal::Mono(samples), progress).detections()
}

/// Like `search`, with a matcher's options or opt-in changes.
pub fn search_with(
    index: &Index,
    samples: &[f32],
    profile: &Profile,
    ladder: &[Rung],
    jobs: usize,
    options: Options,
) -> Vec<Detection> {
    search_signal_with(index, Signal::Mono(samples), profile, ladder, jobs, options)
}

/// Like `search_with`, for one channel or two (`Signal`): the harness's
/// front-end variants.
pub fn search_signal_with(
    index: &Index,
    signal: Signal,
    profile: &Profile,
    ladder: &[Rung],
    jobs: usize,
    options: Options,
) -> Vec<Detection> {
    let search = Search {
        index,
        profile,
        ladder,
        jobs,
        options,
    };
    search.samples(signal, |_, _| {}).detections()
}

/// Searches the stored peaks of a library file instead of audio, without
/// decoding it: for finding duplicates. The peaks are rescaled to each rung
/// rather than analysed again, which loses about half the hashes that
/// survive (experiment 0001); whole recordings keep plenty.
pub fn search_peaks(
    index: &Index,
    peaks: &[Peak],
    profile: &Profile,
    ladder: &[Rung],
    jobs: usize,
) -> Vec<Detection> {
    let search = Search {
        index,
        profile,
        ladder,
        jobs,
        options: Options::default(),
    };
    search
        .first_pass(Query::Peaks(peaks), |_, _| {})
        .detections()
}

/// What is searched: audio, or the stored peaks of a library file.
#[derive(Clone, Copy)]
enum Query<'a> {
    Samples(Signal<'a>),
    Peaks(&'a [Peak]),
}

/// One worker's key-locked analysis, shared by adjacent rungs with the
/// same rounded hop while searching the same block.
#[derive(Default)]
struct KeyLockPeaks {
    hop: usize,
    frames: Range<usize>,
    peaks: Vec<Peak>,
}

impl Query<'_> {
    /// The query's peaks in reference coordinates under `rung` whose query
    /// frames (reference frame over speed) lie in `query_frames`, with a few
    /// more on either side. Each STFT frame's peaks are all in or all out.
    fn points_near(
        self,
        rung: Rung,
        profile: &Profile,
        query_frames: Range<f64>,
        cached: &mut KeyLockPeaks,
    ) -> Vec<Point> {
        match self {
            Query::Samples(samples) => {
                let hop = rung.hop(profile);
                let step = hop as f64 / profile.hop as f64;
                let frames = stft_frames(query_frames, step);
                if matches!(rung, Rung::KeyLocked(_)) {
                    if cached.hop != hop
                        || cached.frames.start > frames.start
                        || cached.frames.end < frames.end
                    {
                        cached.hop = hop;
                        cached.frames = frames.clone();
                        cached.peaks = crate::peaks::extract_signal_peaks_in(
                            samples,
                            &Profile { hop, ..*profile },
                            frames.clone(),
                        );
                    }
                    let scale = hop as f64 * rung.speed().0 / profile.hop as f64;
                    return cached
                        .peaks
                        .iter()
                        .filter(|peak| frames.contains(&(peak.frame.round() as usize)))
                        .map(|peak| Point {
                            frame: peak.frame * scale,
                            bin: peak.bin,
                        })
                        .collect();
                }
                rung.points_in(samples, profile, frames)
            }
            Query::Peaks(peaks) => {
                let frames = stft_frames(query_frames, 1.0);
                // A refined peak lies within half a frame of its STFT frame.
                let stft_frame = |peak: &Peak| peak.frame.round() as usize;
                let first = peaks.partition_point(|peak| stft_frame(peak) < frames.start);
                let end = peaks.partition_point(|peak| stft_frame(peak) < frames.end);
                let tempo = rung.speed().0;
                let pitch = match rung {
                    Rung::Turntable(speed) => speed.0,
                    Rung::KeyLocked(_) => 1.0,
                };
                peaks[first..end.max(first)]
                    .iter()
                    .map(|peak| Point {
                        frame: peak.frame * tempo,
                        bin: (f64::from(peak.bin) / pitch) as f32,
                    })
                    .collect()
            }
        }
    }

    /// The query's length in query frames, at least.
    fn frames(self, profile: &Profile) -> f64 {
        match self {
            Query::Samples(samples) => samples.len() as f64 / profile.hop as f64,
            Query::Peaks(peaks) => peaks.last().map_or(0.0, |peak| peak.frame),
        }
    }
}

/// The STFT frames, `step` query frames apart, whose peaks may lie in
/// `query_frames`, and two more either side.
fn stft_frames(query_frames: Range<f64>, step: f64) -> Range<usize> {
    let start = (query_frames.start / step).floor() - 2.0;
    let end = (query_frames.end / step).ceil() + 2.0;
    // Conversion saturates: an infinite end is `usize::MAX`.
    (start.max(0.0) as usize)..(end as usize)
}

/// Like `search_with_progress`, keeping the evidence (`explain`). With the
/// second pass, the detections carry its evidence and each keeps the
/// first-pass lines of its chain.
pub fn trace_with(
    index: &Index,
    samples: &[f32],
    profile: &Profile,
    ladder: &[Rung],
    jobs: usize,
    options: Options,
    progress: impl Fn(usize, usize) + Sync,
) -> Trace {
    let search = Search {
        index,
        profile,
        ladder,
        jobs,
        options,
    };
    let Searched { lines, chained } = search.samples(Signal::Mono(samples), progress);
    let (detections, chains) = chained
        .into_iter()
        .map(|chained| (chained.detection, chained.lines))
        .unzip();
    Trace {
        detections,
        lines: lines
            .iter()
            .map(|line| WindowLine {
                asset: line.asset,
                window: line.window,
                start_seconds: profile.seconds(line.first),
                end_seconds: profile.seconds(line.last),
                track_seconds: profile.seconds(line.reference_frame_at(line.first).max(0.0)),
                speed: SpeedRatio(line.speed),
                playback: line.playback,
                hits: line.hits,
            })
            .collect(),
        chains,
    }
}

/// One search of `index` on each rung of `ladder`, on `jobs` threads.
#[derive(Clone, Copy)]
struct Search<'a> {
    index: &'a Index,
    profile: &'a Profile,
    ladder: &'a [Rung],
    jobs: usize,
    options: Options,
}

/// A detection with the indexes, in the first pass's lines, of the lines
/// its chain took.
struct Chained {
    detection: Detection,
    lines: Vec<usize>,
}

/// The first pass's distinct lines of every rung, and the detections
/// strongest first.
struct Searched {
    lines: Vec<lines::Line>,
    chained: Vec<Chained>,
}

impl Searched {
    fn detections(self) -> Vec<Detection> {
        self.chained
            .into_iter()
            .map(|chained| chained.detection)
            .collect()
    }
}

impl Search<'_> {
    /// The first pass over audio and, with the second pass, each detection
    /// measured again at its fitted speed, keeping its first-pass chain.
    fn samples(&self, samples: Signal, progress: impl Fn(usize, usize) + Sync) -> Searched {
        let first = self.first_pass(Query::Samples(samples), progress);
        self.second_pass(samples, first)
    }

    /// The same search with its windows on `grid`, for its second pass.
    fn on_grid(&self, grid: Grid) -> Search<'_> {
        Search {
            options: Options {
                grid,
                ..self.options
            },
            ..*self
        }
    }

    /// With the second pass, `first` measured again at each detection's
    /// fitted speed; without it, `first`.
    fn second_pass(&self, samples: Signal, first: Searched) -> Searched {
        if !self.options.second_pass {
            return first;
        }
        let mut refined = refine::refine(self, samples, &first.lines, first.chained);
        refined.sort_by_key(|chained| Reverse(chained.detection.evidence.hits));
        let chained = suppressed(refined, self.options.second_overlap);
        Searched {
            lines: first.lines,
            chained,
        }
    }

    fn first_pass(&self, query: Query, progress: impl Fn(usize, usize) + Sync) -> Searched {
        let [searched] = self.first_passes(query, [self.options.grid], progress);
        searched
    }

    /// The first pass on each of `grids`, each grid's as if searched alone,
    /// sharing the analysis, pair hashes and posting lists
    /// (`lines::on_ladder`).
    fn first_passes<const GRIDS: usize>(
        &self,
        query: Query,
        grids: [Grid; GRIDS],
        progress: impl Fn(usize, usize) + Sync,
    ) -> [Searched; GRIDS] {
        let lines = lines::on_ladder(
            self.index,
            query,
            self.profile,
            self.ladder,
            self.jobs,
            grids.map(|grid| grid.shift_frames(self.profile)),
            progress,
        );
        lines.map(|lines| {
            let mut chained = chains::detections(
                &lines,
                self.profile,
                self.options.links,
                self.options.trim_weak_ends,
            );
            chained.sort_by_key(|chained| Reverse(chained.detection.evidence.hits));
            Searched {
                lines,
                chained: strongest_per_moment(chained, None),
            }
        })
    }
}

/// The detections of lines another engine found (the invariant engine,
/// ADR 0026): chained as a single pass over the ladder chains them, the
/// stronger of one asset's overlapping detections kept, strongest first,
/// their evidence counted as `pass`'s. The lines are sorted by asset and
/// window, their times in frames of `Profile::CURRENT`.
#[cfg(test)]
pub(crate) fn detections_of(lines: &[Line], pass: Pass) -> Vec<Detection> {
    traced_detections_of(lines, pass)
        .into_iter()
        .map(|(detection, _)| detection)
        .collect()
}

/// One line of a detection's chain: the window it lies in and the hits it
/// holds there. A chain takes at most one line per window, so a
/// detection's `evidence.windows` is the number of its lines and its
/// `evidence.hits` their sum.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct ChainWindow {
    /// The window of query time, counted from the start of the query.
    pub window: u32,
    pub hits: u32,
    /// Query time of the line's first and last hit, in seconds.
    pub start_seconds: f64,
    pub end_seconds: f64,
}

/// `detections_of`, each detection with its chain's lines in window
/// order.
pub(crate) fn traced_detections_of(
    lines: &[Line],
    pass: Pass,
) -> Vec<(Detection, Vec<ChainWindow>)> {
    let mut chained = chains::detections(lines, &Profile::CURRENT, Links::default(), false);
    for chained in &mut chained {
        chained.detection.evidence.pass = pass;
    }
    chained.sort_by_key(|chained| Reverse(chained.detection.evidence.hits));
    strongest_per_moment_of_each_asset(chained)
        .into_iter()
        .map(|chained| {
            let windows = chained
                .lines
                .iter()
                .map(|&line| {
                    let line = &lines[line];
                    ChainWindow {
                        window: line.window,
                        hits: line.hits,
                        start_seconds: Profile::CURRENT.seconds(line.first),
                        end_seconds: Profile::CURRENT.seconds(line.last),
                    }
                })
                .collect();
            (chained.detection, windows)
        })
        .collect()
}

/// `strongest_per_moment` without a speed share, each detection compared
/// only with the kept detections of its own asset, which are the only ones
/// that can drop it: the same detections in the same order, in time
/// proportional to the detections and each asset's kept ones. At the NAS
/// collection's size the invariant engine has chance detections of tens of
/// thousands of assets in one query, where comparing each with every kept
/// detection would be quadratic (session 92).
fn strongest_per_moment_of_each_asset(detections: Vec<Chained>) -> Vec<Chained> {
    let mut kept_spans: HashMap<AssetId, Vec<(f64, f64)>> = HashMap::new();
    let mut kept = Vec::new();
    for chained in detections {
        let detection = &chained.detection;
        let spans = kept_spans.entry(detection.asset).or_default();
        let overlaps_stronger = spans
            .iter()
            .any(|&(start, end)| start < detection.end_seconds && detection.start_seconds < end);
        if !overlaps_stronger {
            spans.push((detection.start_seconds, detection.end_seconds));
            kept.push(chained);
        }
    }
    kept
}

/// The detections of several searches of one query with `options`, as one
/// search's: strongest first, with the suppression the search applies last
/// (the second suppression with the second pass, the first without) over
/// all of them. The search over the gaps (`gap_search`, brief 84) joins
/// its detections to the first search's with it; for the detections of one
/// search it changes nothing.
pub fn joined(mut detections: Vec<Detection>, options: Options) -> Vec<Detection> {
    detections.sort_by_key(|detection| Reverse(detection.evidence.hits));
    suppressed_in_order(detections, options)
}

/// `joined` without its sort: each of `detections`, in the order given, is
/// dropped when it overlaps one kept before it as the search's last
/// suppression decides (`gap_search::GapJoin::ConfidentFirst` orders
/// confident detections first).
pub fn suppressed_in_order(detections: Vec<Detection>, options: Options) -> Vec<Detection> {
    let chained = detections
        .into_iter()
        .map(|detection| Chained {
            detection,
            lines: Vec::new(),
        })
        .collect();
    let overlap = if options.second_pass {
        options.second_overlap
    } else {
        SecondOverlap::Spans
    };
    suppressed(chained, overlap)
        .into_iter()
        .map(|chained| chained.detection)
        .collect()
}

/// Searches on both grids of windows (`Grid`, ADR 0027, proposed): the
/// first grid's search and the same search with the second grid, merged
/// by `merged_grids`. Each search applies its options' rule unchanged, and
/// each grid's detections are those of searching it alone; the two share
/// the first pass's analysis, pair hashes and posting lists. `progress`
/// gets the parts of that first pass.
pub fn search_both_grids_with_progress(
    index: &Index,
    samples: &[f32],
    profile: &Profile,
    ladder: &[Rung],
    jobs: usize,
    options: Options,
    progress: impl Fn(usize, usize) + Sync,
) -> Vec<Detection> {
    let search = Search {
        index,
        profile,
        ladder,
        jobs,
        options,
    };
    let [first, second] = search.each_grid(Signal::Mono(samples), progress);
    merged_grids(first, second)
}

/// The two searches `search_both_grids_with_progress` merges, the first
/// grid's and the second's, each as if searched alone, before the merge:
/// for a caller that joins each grid's detections with others first
/// (`gap_search`).
pub fn search_each_grid_with_progress(
    index: &Index,
    samples: &[f32],
    profile: &Profile,
    ladder: &[Rung],
    jobs: usize,
    options: Options,
    progress: impl Fn(usize, usize) + Sync,
) -> [Vec<Detection>; 2] {
    let search = Search {
        index,
        profile,
        ladder,
        jobs,
        options,
    };
    search.each_grid(Signal::Mono(samples), progress)
}

impl Search<'_> {
    /// Each grid's detections, sharing the first pass.
    fn each_grid(
        &self,
        samples: Signal,
        progress: impl Fn(usize, usize) + Sync,
    ) -> [Vec<Detection>; 2] {
        let [first, second] = self.first_passes(
            Query::Samples(samples),
            [Grid::First, Grid::Second],
            progress,
        );
        let first = self.on_grid(Grid::First).second_pass(samples, first);
        let second = self.on_grid(Grid::Second).second_pass(samples, second);
        [first.detections(), second.detections()]
    }
}

/// What `search_both_grids_with_progress` adds to a search, as reports
/// record it. The version changes when the merge changes in a way these
/// numbers do not show.
pub fn both_grids_design() -> String {
    format!(
        "second-grid-v1 shift={}s add=confident same-speed={SAME_SPEED_SHARE}",
        WINDOW_SECONDS / 2.0
    )
}

/// The detections of one query on two grids as one search's (ADR 0027,
/// proposed), so that every play `plays::group` makes of them holds one
/// grid's detections only. The first grid's plays (its detections at least
/// possible, grouped) decide:
///
/// - A second-grid detection that is not confident is dropped.
/// - A confident one within `plays::MAX_GAP_SECONDS` of a confident
///   first-grid play of its asset (that is, one that would join it) is
///   dropped: that play stays as the first grid found it.
/// - Otherwise it is added, and every first-grid play of its asset within
///   that reach (none of them confident) gives up its detections.
///
/// So the hits of the two grids are never counted in one play, a play the
/// first grid makes confident keeps its segments, span and evidence, and
/// the first grid's detections change only where the second grid makes a
/// play confident that the first did not. Added detections keep the second
/// search's own suppression (both sides of a pitch ride, ADR 0021). Weak
/// first-grid detections, which no play holds, are kept. Strongest first,
/// as a search returns them.
pub fn merged_grids(first: Vec<Detection>, second: Vec<Detection>) -> Vec<Detection> {
    let reach = |play: &crate::plays::Play, detection: &Detection| {
        play.asset == detection.asset
            && detection.start_seconds - play.end_seconds() <= crate::plays::MAX_GAP_SECONDS
            && play.start_seconds() - detection.end_seconds <= crate::plays::MAX_GAP_SECONDS
    };
    let plays = crate::plays::group(&first);
    let mut given_up = vec![false; plays.len()];
    let mut added: Vec<Detection> = Vec::new();
    for detection in second {
        if !detection.evidence.is_confident() {
            continue;
        }
        let near: Vec<usize> = (0..plays.len())
            .filter(|&play| reach(&plays[play], &detection))
            .collect();
        if near
            .iter()
            .any(|&play| plays[play].confidence() == Confidence::Confident)
        {
            continue;
        }
        for play in near {
            given_up[play] = true;
        }
        added.push(detection);
    }
    let replaced: Vec<&Detection> = plays
        .iter()
        .zip(&given_up)
        .filter(|(_, given_up)| **given_up)
        .flat_map(|(play, _)| play.segments())
        .collect();
    let mut merged: Vec<Detection> = first
        .into_iter()
        .filter(|detection| !replaced.contains(&detection))
        .chain(added)
        .collect();
    // Stable: first-grid detections stay before second-grid ones of equal
    // hits.
    merged.sort_by_key(|detection| Reverse(detection.evidence.hits));
    merged
}

/// `detections`, strongest first, less those `overlap` drops.
fn suppressed(detections: Vec<Chained>, overlap: SecondOverlap) -> Vec<Chained> {
    match overlap {
        SecondOverlap::Spans => strongest_per_moment(detections, None),
        SecondOverlap::Chains => detections,
        SecondOverlap::SpansAtSpeed(share) => strongest_per_moment(detections, Some(share)),
    }
}

/// A record plays once at any moment. Repeated sections make weaker,
/// parallel alignments of the same asset; drop every detection that
/// overlaps a stronger one of the same asset. With `speed_share`, only one
/// whose speed differs from the stronger one's by at most that share of
/// it. `detections` are sorted strongest first.
fn strongest_per_moment(detections: Vec<Chained>, speed_share: Option<f64>) -> Vec<Chained> {
    let mut kept: Vec<Chained> = Vec::new();
    for chained in detections {
        let detection = &chained.detection;
        let overlaps_stronger = kept.iter().any(|stronger| {
            let stronger = &stronger.detection;
            stronger.asset == detection.asset
                && stronger.start_seconds < detection.end_seconds
                && detection.start_seconds < stronger.end_seconds
                && speed_share
                    .is_none_or(|share| (detection.speed.0 / stronger.speed.0 - 1.0).abs() <= share)
        });
        if !overlaps_stronger {
            kept.push(chained);
        }
    }
    kept
}

/// Synthetic audio for tests of the search.
#[cfg(test)]
pub(crate) mod test_audio {
    use crate::library::{Asset, Timestamp};
    use crate::peaks::extract_peaks;
    use crate::profile::Profile;
    use crate::store::{PeakRecord, RecordHeader};

    /// Tone bursts at pseudo-random frequencies, a new pair every 50 ms.
    pub fn track(seconds: f64, rate: u32) -> Vec<f32> {
        let mut state: u64 = 2026;
        let mut next = move || {
            state = state
                .wrapping_mul(6_364_136_223_846_793_005)
                .wrapping_add(1);
            (state >> 33) as f64 / f64::from(1_u32 << 31)
        };
        let burst = (0.05 * f64::from(rate)) as usize;
        let mut samples = vec![0.0_f32; (seconds * f64::from(rate)) as usize];
        for chunk in samples.chunks_mut(burst) {
            let tones = [200.0 + 3300.0 * next(), 200.0 + 3300.0 * next()];
            for (i, sample) in chunk.iter_mut().enumerate() {
                let t = i as f64 / f64::from(rate);
                let envelope = (std::f64::consts::PI * i as f64 / burst as f64).sin();
                let value: f64 = tones
                    .iter()
                    .map(|hz| (2.0 * std::f64::consts::PI * hz * t).sin())
                    .sum();
                *sample = (0.3 * envelope * value) as f32;
            }
        }
        samples
    }

    /// `samples` played at `speed` from `from` seconds, for `seconds`.
    pub fn played(samples: &[f32], speed: f64, from: f64, seconds: f64, rate: u32) -> Vec<f32> {
        let rate = f64::from(rate);
        (0..(seconds * rate) as usize)
            .map(|i| {
                let at = from * rate + i as f64 * speed;
                let (whole, fraction) = (at.floor() as usize, (at.fract()) as f32);
                samples[whole] * (1.0 - fraction) + samples[whole + 1] * fraction
            })
            .collect()
    }

    /// The peak record of `samples` as the library file `path`.
    pub fn record(path: &str, samples: &[f32]) -> PeakRecord {
        let profile = Profile::CURRENT;
        PeakRecord {
            header: RecordHeader {
                profile: profile.id(),
                source: Asset {
                    path: path.to_owned(),
                    size: 0,
                    modified: Timestamp {
                        seconds: 0,
                        nanos: 0,
                    },
                },
                duration_seconds: samples.len() as f64 / f64::from(profile.sample_rate),
            },
            peaks: extract_peaks(samples, &profile),
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn unchained(detection: Detection) -> Chained {
        Chained {
            detection,
            lines: Vec::new(),
        }
    }
    use crate::confidence::Confidence;

    fn detection(asset: u32, start_seconds: f64, end_seconds: f64, hits: u32) -> Detection {
        Detection {
            asset: AssetId(asset),
            start_seconds,
            end_seconds,
            track_start_seconds: 0.0,
            track_end_seconds: end_seconds - start_seconds,
            speed: SpeedRatio(1.0),
            playback: Playback::Turntable,
            evidence: Evidence::new(5, hits),
        }
    }

    #[test]
    fn stored_peaks_find_another_rip_of_the_recording() {
        let profile = Profile::CURRENT;
        let original = test_audio::track(90.0, profile.sample_rate);
        // Another rip: 0.8% fast, its first 10 s missing.
        let rip = test_audio::played(&original, 1.008, 10.0, 75.0, profile.sample_rate);
        let index = Index::build(&[test_audio::record("original.wav", &original)]).unwrap();
        let ladder: Vec<Rung> = [0.996, 1.0, 1.004, 1.008, 1.012]
            .map(|speed| Rung::Turntable(SpeedRatio(speed)))
            .to_vec();

        let found = search_peaks(
            &index,
            &test_audio::record("rip.wav", &rip).peaks,
            &profile,
            &ladder,
            1,
        );

        let best = &found[0];
        assert!((best.speed.0 - 1.008).abs() < 0.001, "{:?}", best.speed);
        assert!((best.track_start_seconds - 10.0).abs() < 1.0);
        assert!(best.end_seconds - best.start_seconds > 70.0);
    }

    #[test]
    fn both_sides_of_a_change_of_speed_are_kept_by_default() {
        let profile = Profile::CURRENT;
        let rate = profile.sample_rate;
        let reference = test_audio::track(150.0, rate);
        let index = Index::build(&[test_audio::record("a.wav", &reference)]).unwrap();
        // 50 s at 1.0, a ride to 1.02 over 10 s, then 50 s at 1.02: the
        // position in the record is the speed integrated over time.
        let position = |t: f64| match t {
            t if t < 50.0 => t,
            t if t < 60.0 => t + 0.02 * (t - 50.0).powi(2) / 20.0,
            t => 60.1 + 1.02 * (t - 60.0),
        };
        let query: Vec<f32> = (0..110 * rate as usize)
            .map(|i| {
                let at = (10.0 + position(i as f64 / f64::from(rate))) * f64::from(rate);
                let (whole, fraction) = (at.floor() as usize, at.fract() as f32);
                reference[whole] * (1.0 - fraction) + reference[whole + 1] * fraction
            })
            .collect();
        let ladder: Vec<Rung> = (0..9)
            .map(|step| Rung::Turntable(SpeedRatio(0.996 + 0.004 * f64::from(step))))
            .collect();
        let confident_speeds = |second_overlap| {
            let options = Options {
                second_overlap,
                ..Matcher::Fitted.options()
            };
            let mut speeds: Vec<f64> = search_with(&index, &query, &profile, &ladder, 1, options)
                .iter()
                .filter(|found| found.evidence.confidence() == Confidence::Confident)
                .map(|found| found.speed.0)
                .collect();
            speeds.sort_by(f64::total_cmp);
            speeds
        };

        let by_default = confident_speeds(Matcher::Fitted.options().second_overlap);
        let by_spans = confident_speeds(SecondOverlap::Spans);
        let by_chains = confident_speeds(SecondOverlap::Chains);
        let within_speed = confident_speeds(SecondOverlap::SpansAtSpeed(0.03));

        assert_eq!(by_spans.len(), 1, "{by_spans:?}");
        assert_eq!(within_speed, by_spans);
        for both in [&by_default, &by_chains] {
            assert_eq!(both.len(), 2, "{both:?}");
            assert!((both[0] - 1.0).abs() < 0.001, "{both:?}");
            assert!((both[1] - 1.02).abs() < 0.001, "{both:?}");
        }
    }

    #[test]
    fn a_weaker_overlapping_detection_of_the_same_asset_is_dropped() {
        let strongest_first = vec![
            detection(1, 100.0, 400.0, 900),
            detection(1, 350.0, 500.0, 300), // a repeat of a section
            detection(2, 350.0, 500.0, 300), // another asset: kept
            detection(1, 600.0, 700.0, 200), // played again later: kept
        ];

        let kept = strongest_per_moment(strongest_first.into_iter().map(unchained).collect(), None);

        let spans: Vec<(u32, f64)> = kept
            .iter()
            .map(|chained| (chained.detection.asset.0, chained.detection.start_seconds))
            .collect();
        assert_eq!(spans, [(1, 100.0), (2, 350.0), (1, 600.0)]);
    }

    #[test]
    fn suppression_by_asset_keeps_what_suppression_over_all_keeps() {
        let strongest_first = vec![
            detection(1, 100.0, 400.0, 900),
            detection(2, 120.0, 300.0, 800),
            detection(1, 350.0, 500.0, 300),
            detection(3, 0.0, 50.0, 300),
            detection(2, 300.0, 310.0, 250), // touches the kept span's end: kept
            detection(1, 400.0, 420.0, 200), // touches the kept span's end: kept
            detection(2, 290.0, 305.0, 120),
            detection(3, 49.0, 60.0, 100),
        ];

        let over_all = strongest_per_moment(
            strongest_first.iter().cloned().map(unchained).collect(),
            None,
        );
        let by_asset = strongest_per_moment_of_each_asset(
            strongest_first.into_iter().map(unchained).collect(),
        );

        let summary = |kept: &[Chained]| -> Vec<(u32, f64)> {
            kept.iter()
                .map(|chained| (chained.detection.asset.0, chained.detection.start_seconds))
                .collect()
        };
        assert_eq!(summary(&by_asset), summary(&over_all));
        assert_eq!(
            summary(&by_asset),
            [(1, 100.0), (2, 120.0), (3, 0.0), (2, 300.0), (1, 400.0)]
        );
    }

    #[test]
    fn with_a_speed_share_an_overlapping_detection_at_another_speed_is_kept() {
        let at_speed = |start, end, hits, speed| Detection {
            speed: SpeedRatio(speed),
            ..detection(1, start, end, hits)
        };
        let strongest_first = vec![
            at_speed(100.0, 400.0, 900, 1.0),
            at_speed(390.0, 500.0, 300, 1.004), // a repeat one rung away
            at_speed(380.0, 600.0, 250, 1.012), // after a ride: kept
            at_speed(590.0, 650.0, 100, 1.013), // overlaps the kept side
        ];

        let kept = strongest_per_moment(
            strongest_first.into_iter().map(unchained).collect(),
            Some(0.006),
        );

        let starts: Vec<f64> = kept
            .iter()
            .map(|chained| chained.detection.start_seconds)
            .collect();
        assert_eq!(starts, [100.0, 380.0]);
    }

    #[test]
    fn the_default_matcher_drops_an_overlapping_detection_only_within_0_6_percent() {
        assert_eq!(
            Matcher::Fitted.options().second_overlap,
            SecondOverlap::SpansAtSpeed(0.006)
        );
        assert_eq!(SAME_SPEED_SHARE, 0.006);
        // Speeds as shares of the stronger one's, which plays at 1.05.
        let kept_beside_the_stronger = |share_apart: f64| {
            let at_speed = |hits, speed| Detection {
                speed: SpeedRatio(speed),
                ..detection(1, 100.0, 400.0, hits)
            };
            let strongest_first = vec![
                unchained(at_speed(900, 1.05)),
                unchained(at_speed(300, 1.05 * (1.0 + share_apart))),
            ];
            strongest_per_moment(strongest_first, Some(SAME_SPEED_SHARE)).len() == 2
        };

        for within in [0.0, 0.005_999, -0.005_999] {
            assert!(!kept_beside_the_stronger(within), "{within}");
        }
        for apart in [0.006_001, -0.006_001, 0.009] {
            assert!(kept_beside_the_stronger(apart), "{apart}");
        }
    }

    #[test]
    fn a_detection_exactly_the_share_apart_is_dropped() {
        // "At most" the share: binary fractions keep the arithmetic exact.
        let at_speed = |hits, speed| Detection {
            speed: SpeedRatio(speed),
            ..detection(1, 100.0, 400.0, hits)
        };
        let strongest_first = vec![
            unchained(at_speed(900, 1.0)),
            unchained(at_speed(300, 1.0 + 1.0 / 128.0)),
        ];

        let kept = strongest_per_moment(strongest_first, Some(1.0 / 128.0));

        assert_eq!(kept.len(), 1);
    }

    #[test]
    fn joined_detections_pass_the_second_suppression_together() {
        let at_speed = |start, end, hits, speed| Detection {
            speed: SpeedRatio(speed),
            ..detection(1, start, end, hits)
        };
        let first = vec![
            at_speed(0.0, 60.0, 500, 1.0),
            at_speed(100.0, 160.0, 100, 1.08),
        ];
        let second = vec![
            at_speed(150.0, 200.0, 50, 1.0),    // no overlap: kept
            at_speed(110.0, 170.0, 300, 1.084), // overlaps the weaker, 0.37% apart
            at_speed(40.0, 90.0, 400, 1.02),    // overlaps the stronger, 2% apart
        ];

        let joined = joined(
            first.into_iter().chain(second).collect(),
            Matcher::Fitted.options(),
        );

        let kept: Vec<(f64, u32)> = joined
            .iter()
            .map(|detection| (detection.start_seconds, detection.evidence.hits))
            .collect();
        assert_eq!(kept, [(0.0, 500), (40.0, 400), (110.0, 300), (150.0, 50)]);
    }

    /// `seconds` of the test track from `from` s, at speed 1, after
    /// `lead` s of silence and before `tail` s of it.
    fn brief_play(track: &[f32], lead: f64, from: f64, seconds: f64, tail: f64) -> Vec<f32> {
        let rate = Profile::CURRENT.sample_rate;
        let silence = |seconds: f64| vec![0.0; (seconds * f64::from(rate)) as usize];
        let mut query = silence(lead);
        query.extend(test_audio::played(track, 1.0, from, seconds, rate));
        query.extend(silence(tail));
        query
    }

    fn turntable(speeds: &[f64]) -> Vec<Rung> {
        speeds
            .iter()
            .map(|&speed| Rung::Turntable(SpeedRatio(speed)))
            .collect()
    }

    #[test]
    fn a_brief_play_that_only_the_shifted_windows_complete_is_found() {
        let profile = Profile::CURRENT;
        let track = test_audio::track(120.0, profile.sample_rate);
        let index = Index::build(&[test_audio::record("a.wav", &track)]).unwrap();
        let ladder = turntable(&[0.996, 1.0, 1.004]);
        // 18 s at 1-19 s: two windows of the first grid (0-10 s, 10-20 s),
        // three of the second (to 5 s, 5-15 s, 15-25 s).
        let query = brief_play(&track, 1.0, 40.0, 18.0, 6.0);
        let options = Matcher::Fitted.options();

        let first = search_with(&index, &query, &profile, &ladder, 1, options);
        let both = search_both_grids_with_progress(
            &index,
            &query,
            &profile,
            &ladder,
            1,
            options,
            |_, _| {},
        );

        let strongest = &first[0];
        assert_eq!(strongest.evidence.windows, 2, "{strongest:?}");
        assert!(!first.iter().any(|found| found.evidence.is_confident()));
        let confident: Vec<&Detection> = both
            .iter()
            .filter(|found| found.evidence.is_confident())
            .collect();
        assert_eq!(confident.len(), 1, "{both:?}");
        let found = confident[0];
        assert_eq!(found.evidence.windows, 3);
        // In the query's own time and the track's: nothing moved by the
        // shift.
        assert!((found.start_seconds - 1.0).abs() < 0.5, "{found:?}");
        assert!((found.end_seconds - 19.0).abs() < 0.5, "{found:?}");
        assert!((found.track_start_seconds - 40.0).abs() < 0.5, "{found:?}");
        // The first grid's possible detection of the play is replaced, not
        // kept beside it.
        assert!(
            first
                .iter()
                .any(|other| other.evidence.confidence() == Confidence::Possible)
        );
        assert_eq!(
            crate::plays::group(&both)[0].segments(),
            std::slice::from_ref(found)
        );
        // Its hits are the second grid's alone.
        let second = search_with(
            &index,
            &query,
            &profile,
            &ladder,
            1,
            Options {
                grid: Grid::Second,
                ..options
            },
        );
        assert_eq!(Some(found), second.first());
    }

    #[test]
    fn a_brief_play_reaches_three_overlapping_windows_in_one_search() {
        let profile = Profile::CURRENT;
        let track = test_audio::track(120.0, profile.sample_rate);
        let index = Index::build(&[test_audio::record("a.wav", &track)]).unwrap();
        let ladder = turntable(&[0.996, 1.0, 1.004]);
        // As above: two windows of the first grid, three of the shifted one.
        let query = brief_play(&track, 1.0, 40.0, 18.0, 6.0);
        let options = Matcher::Fitted.options();
        let overlapping = Options {
            window_rule: Some(WindowRule::OVERLAPPING_MATCHED),
            ..options
        };

        let first = search_with(&index, &query, &profile, &ladder, 1, options);
        let counted = search_with(&index, &query, &profile, &ladder, 1, overlapping);

        assert!(!first.iter().any(|found| found.evidence.is_confident()));
        assert!(
            first
                .iter()
                .all(|found| found.evidence.overlapping.is_none())
        );
        // The same detections, measured alike; only the count is added.
        assert_eq!(first.len(), counted.len());
        for (first, counted) in first.iter().zip(&counted) {
            assert_eq!(
                *first,
                Detection {
                    evidence: Evidence {
                        overlapping: None,
                        ..counted.evidence
                    },
                    ..counted.clone()
                }
            );
        }
        let found = &counted[0];
        assert_eq!(found.evidence.windows, 2, "{found:?}");
        let windows = found.evidence.overlapping.unwrap();
        // Two windows of the first grid and three of the shifted one.
        assert_eq!(windows.windows, 5, "{found:?}");
        assert!(windows.hits >= found.evidence.hits);
        assert!(found.evidence.is_confident(), "{found:?}");
        assert!((found.start_seconds - 1.0).abs() < 0.5, "{found:?}");
        assert!((found.end_seconds - 19.0).abs() < 0.5, "{found:?}");
    }

    #[test]
    fn the_overlapping_count_holds_every_hit_the_first_grid_counts() {
        let profile = Profile::CURRENT;
        let track = test_audio::track(120.0, profile.sample_rate);
        let index = Index::build(&[test_audio::record("a.wav", &track)]).unwrap();
        let ladder = turntable(&[0.996, 1.0, 1.004]);
        let query = brief_play(&track, 3.0, 20.0, 60.0, 4.0);
        let options = Options {
            window_rule: Some(WindowRule::OVERLAPPING_MATCHED),
            ..Matcher::Fitted.options()
        };

        let found = search_with(&index, &query, &profile, &ladder, 1, options);

        assert!(found[0].evidence.is_confident());
        for found in found
            .iter()
            .filter(|found| found.evidence.pass == Pass::Fitted)
        {
            let windows = found.evidence.overlapping.unwrap();
            assert!(windows.windows >= found.evidence.windows, "{found:?}");
            assert!(windows.hits >= found.evidence.hits, "{found:?}");
        }
        // Another measurement than the chain's speed is left without it.
        let iterated = Options {
            second_pass_fit: SecondPassFit::Iterated,
            ..options
        };
        let found = search_with(&index, &query, &profile, &ladder, 1, iterated);
        assert!(
            found
                .iter()
                .all(|found| found.evidence.overlapping.is_none())
        );
    }

    #[test]
    fn a_long_play_both_grids_find_is_the_first_grids_detection_unchanged() {
        let profile = Profile::CURRENT;
        let track = test_audio::track(120.0, profile.sample_rate);
        let index = Index::build(&[test_audio::record("a.wav", &track)]).unwrap();
        let ladder = turntable(&[0.996, 1.0, 1.004]);
        let query = brief_play(&track, 3.0, 20.0, 60.0, 4.0);
        let options = Matcher::Fitted.options();

        let first = search_with(&index, &query, &profile, &ladder, 1, options);
        let second = search_with(
            &index,
            &query,
            &profile,
            &ladder,
            1,
            Options {
                grid: Grid::Second,
                ..options
            },
        );
        let both = search_both_grids_with_progress(
            &index,
            &query,
            &profile,
            &ladder,
            1,
            options,
            |_, _| {},
        );

        let confident = |found: &[Detection]| {
            found
                .iter()
                .filter(|found| found.evidence.is_confident())
                .count()
        };
        assert_eq!((confident(&first), confident(&second)), (1, 1));
        assert_ne!(first[0], second[0], "the grids count their windows apart");
        // One detection, the first grid's: one start and end, the span not
        // shrunk, no hits of the second grid added.
        assert_eq!(both, first);
    }

    #[test]
    fn both_grids_searched_together_are_the_two_searches_merged() {
        let profile = Profile::CURRENT;
        let rate = profile.sample_rate;
        let track = test_audio::track(120.0, profile.sample_rate);
        let half = 60 * rate as usize;
        let (a, b) = (&track[..half], &track[half..]);
        let index = Index::build(&[
            test_audio::record("a.wav", a),
            test_audio::record("b.wav", b),
        ])
        .unwrap();
        let ladder = turntable(&[0.996, 1.0, 1.004]);
        // A brief play of a that only the second grid completes, then a long
        // play of b at another speed.
        let mut query = brief_play(a, 1.0, 30.0, 18.0, 6.0);
        query.extend(test_audio::played(b, 1.003, 5.0, 50.0, rate));
        let options = Matcher::Fitted.options();
        let alone = |grid| {
            search_with(
                &index,
                &query,
                &profile,
                &ladder,
                3,
                Options { grid, ..options },
            )
        };

        let both = search_both_grids_with_progress(
            &index,
            &query,
            &profile,
            &ladder,
            3,
            options,
            |_, _| {},
        );

        let confident = |asset: u32| {
            both.iter()
                .filter(|found| found.asset == AssetId(asset) && found.evidence.is_confident())
                .count()
        };
        assert_eq!((confident(0), confident(1)), (1, 1), "{both:?}");
        assert!(
            !alone(Grid::First)
                .iter()
                .any(|found| found.asset == AssetId(0) && found.evidence.is_confident())
        );
        assert_eq!(both, merged_grids(alone(Grid::First), alone(Grid::Second)));
    }

    #[test]
    fn the_first_grid_is_the_search_without_a_grid() {
        assert_eq!(Options::default().grid, Grid::First);
        assert_eq!(Matcher::Fitted.options().grid, Grid::First);
        assert_eq!(Grid::First.shift_frames(&Profile::CURRENT), 0.0);
        assert_eq!(
            Profile::CURRENT.seconds(Grid::Second.shift_frames(&Profile::CURRENT)),
            5.0
        );
    }

    #[test]
    fn a_confident_second_grid_detection_replaces_unconfident_plays_within_reach() {
        // Evidence of the single-pass rule: confident at 200 hits in 3
        // windows, possible from 60 hits.
        let found = |asset, start, end, hits, windows, speed| Detection {
            speed: SpeedRatio(speed),
            evidence: Evidence::new(windows, hits),
            ..detection(asset, start, end, hits)
        };
        let first = vec![
            found(1, 100.0, 400.0, 900, 30, 1.0),
            found(5, 800.0, 900.0, 900, 10, 1.0),
            found(2, 500.0, 515.0, 150, 2, 1.0), // a brief play, two windows
            found(3, 600.0, 620.0, 150, 2, 1.0),
            found(2, 505.0, 520.0, 120, 2, 1.02), // the same play at another speed
            found(5, 1000.0, 1010.0, 30, 1, 1.0), // weak: no play holds it
        ];
        let second = vec![
            found(1, 95.0, 405.0, 950, 30, 1.0), // a confident play's: dropped
            found(1, 450.0, 470.0, 300, 3, 1.0), // would join that play: dropped
            found(2, 498.0, 517.0, 260, 3, 1.001), // completes the brief play
            found(4, 700.0, 720.0, 250, 3, 1.0), // only the second grid's: added
            found(5, 1000.0, 1012.0, 250, 3, 1.0), // 100 s after play 5: added
            found(2, 510.0, 530.0, 240, 3, 1.02), // the ride's other side: added
            found(3, 598.0, 622.0, 190, 3, 1.0), // not confident: dropped
        ];

        let merged = merged_grids(first.clone(), second.clone());

        let summary: Vec<(u32, f64, u32)> = merged
            .iter()
            .map(|found| (found.asset.0, found.start_seconds, found.evidence.hits))
            .collect();
        assert_eq!(
            summary,
            [
                (1, 100.0, 900),
                (5, 800.0, 900),
                (2, 498.0, 260),
                (4, 700.0, 250),
                (5, 1000.0, 250),
                (2, 510.0, 240),
                (3, 600.0, 150),
                (5, 1000.0, 30),
            ]
        );
        // Every play holds one grid's detections: no hits of the two grids
        // are added in a play's total.
        for play in crate::plays::group(&merged) {
            let of =
                |grid: &[Detection]| play.segments().iter().all(|segment| grid.contains(segment));
            assert!(of(&first) || of(&second), "{play:?}");
        }
    }

    #[test]
    fn merging_an_empty_second_grid_changes_nothing() {
        let first = vec![
            detection(1, 0.0, 60.0, 500),
            detection(2, 30.0, 90.0, 500),
            detection(1, 100.0, 160.0, 100),
        ];

        assert_eq!(merged_grids(first.clone(), Vec::new()), first);
    }

    #[test]
    fn one_search_joined_alone_is_unchanged() {
        let detections = vec![
            detection(1, 0.0, 60.0, 500),
            detection(2, 30.0, 90.0, 500),
            detection(1, 100.0, 160.0, 100),
        ];

        let joined = joined(detections.clone(), Matcher::Fitted.options());

        assert_eq!(joined, detections);
    }
}
