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

use crate::confidence::{Evidence, Pass};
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
        mask: None,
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
        mask: None,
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
        mask: None,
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
        mask: None,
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

/// One search of `index` on each rung of `ladder`, on `jobs` threads, or
/// on the rungs `mask` chooses in each window.
struct Search<'a> {
    index: &'a Index,
    profile: &'a Profile,
    ladder: &'a [Rung],
    jobs: usize,
    options: Options,
    mask: Option<&'a RungMask>,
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
        let lines = lines::on_ladder(
            self.index,
            Query::Samples(samples),
            self.profile,
            self.ladder,
            self.mask,
            self.jobs,
            progress,
        );
        self.of_lines(samples, lines)
    }

    /// `samples` from the first pass's distinct lines.
    fn of_lines(&self, samples: Signal, lines: Vec<Line>) -> Searched {
        let first = self.chained(lines);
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
        let lines = lines::on_ladder(
            self.index,
            query,
            self.profile,
            self.ladder,
            self.mask,
            self.jobs,
            progress,
        );
        self.chained(lines)
    }

    /// The first pass's detections of its lines.
    fn chained(&self, lines: Vec<Line>) -> Searched {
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
    }
}

/// Which rungs of a ladder each window of query time (`WINDOW_SECONDS`,
/// counted from the start of the query) is searched on: a harness's
/// schedule (brief 118). Windows past those it lists are searched on every
/// rung, or on none.
#[derive(Clone, Debug, PartialEq)]
pub struct RungMask {
    rungs: usize,
    windows: Vec<Vec<bool>>,
    rest: bool,
}

impl RungMask {
    /// Every window on every rung of a ladder of `rungs` rungs.
    pub fn every(rungs: usize) -> RungMask {
        RungMask {
            rungs,
            windows: Vec::new(),
            rest: true,
        }
    }

    /// No window on any rung.
    pub fn none(rungs: usize) -> RungMask {
        RungMask {
            rungs,
            windows: Vec::new(),
            rest: false,
        }
    }

    /// Searches `window` on the rungs whose places in the ladder are
    /// `chosen`, and no other.
    pub fn choose(&mut self, window: u32, chosen: impl IntoIterator<Item = usize>) {
        let row = self.row(window);
        row.fill(false);
        for rung in chosen {
            row[rung] = true;
        }
    }

    /// Searches `window` on every rung.
    pub fn choose_all(&mut self, window: u32) {
        self.row(window).fill(true);
    }

    fn row(&mut self, window: u32) -> &mut Vec<bool> {
        let window = window as usize;
        if self.windows.len() <= window {
            let rest = vec![self.rest; self.rungs];
            self.windows.resize(window + 1, rest);
        }
        &mut self.windows[window]
    }

    pub fn chooses(&self, window: u32, rung: usize) -> bool {
        self.windows
            .get(window as usize)
            .map_or(self.rest, |row| row[rung])
    }

    /// Whether `window` is searched on every rung.
    pub fn chooses_all(&self, window: u32) -> bool {
        self.windows
            .get(window as usize)
            .map_or(self.rest, |row| row.iter().all(|&chosen| chosen))
    }

    /// The pairs of a window and a rung searched among the first `windows`
    /// windows.
    pub fn searched(&self, windows: u32) -> u64 {
        (0..windows)
            .map(|window| {
                (0..self.rungs)
                    .filter(|&rung| self.chooses(window, rung))
                    .count() as u64
            })
            .sum()
    }
}

/// A scheduled search's detections and what it searched.
#[derive(Debug, Clone, PartialEq)]
pub struct Scheduled {
    pub detections: Vec<Detection>,
    /// The windows the query is searched in.
    pub windows: u32,
    /// The pairs of a window and a rung the mask chose.
    pub searched: u64,
    /// The windows searched again on every rung, at `refill`'s request.
    pub refilled: Vec<u32>,
    /// The pairs of a window and a rung that search read.
    pub searched_again: u64,
}

/// Searches `signal` on the rungs `mask` chooses in each window, then, if
/// `refill` names windows of the result that the mask did not search on
/// every rung, searches those windows again on every rung and measures the
/// query again from the lines of both: the detections are those of one
/// search with every rung chosen in those windows (brief 118). With every
/// rung chosen in every window, the detections are `search_signal_with`'s.
#[allow(clippy::too_many_arguments)]
pub fn search_scheduled(
    index: &Index,
    signal: Signal,
    profile: &Profile,
    ladder: &[Rung],
    jobs: usize,
    options: Options,
    mask: &RungMask,
    refill: impl FnOnce(&[Detection]) -> Vec<u32>,
) -> Scheduled {
    let search = Search {
        index,
        profile,
        ladder,
        jobs,
        options,
        mask: Some(mask),
    };
    let windows = lines::windows_of(Query::Samples(signal), profile);
    let searched = mask.searched(windows);
    let first = search.samples(signal, |_, _| {});
    let detections: Vec<Detection> = first
        .chained
        .iter()
        .map(|chained| chained.detection.clone())
        .collect();
    let mut refilled: Vec<u32> = refill(&detections)
        .into_iter()
        .filter(|&window| window < windows && !mask.chooses_all(window))
        .collect();
    refilled.sort_unstable();
    refilled.dedup();
    if refilled.is_empty() {
        return Scheduled {
            detections,
            windows,
            searched,
            refilled,
            searched_again: 0,
        };
    }
    let mut again = RungMask::none(ladder.len());
    for &window in &refilled {
        again.choose_all(window);
    }
    let searched_again = again.searched(windows);
    let new_lines = lines::on_ladder(
        index,
        Query::Samples(signal),
        profile,
        ladder,
        Some(&again),
        jobs,
        |_, _| {},
    );
    let mut lines: Vec<Line> = first
        .lines
        .into_iter()
        .filter(|line| refilled.binary_search(&line.window).is_err())
        .chain(new_lines)
        .collect();
    // Each window's lines come whole from one search, in `distinct`'s
    // order, so a stable sort gives the order of one search's.
    lines.sort_by_key(|line| (line.asset, line.window));
    let again = search.of_lines(signal, lines);
    Scheduled {
        detections: again.detections(),
        windows,
        searched,
        refilled,
        searched_again,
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
/// all of them. The harness's search over the gaps (brief 84) joins its
/// detections to the first search's with it; for the detections of one
/// search it changes nothing.
pub fn joined(mut detections: Vec<Detection>, options: Options) -> Vec<Detection> {
    detections.sort_by_key(|detection| Reverse(detection.evidence.hits));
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

    /// Two records played one after the other, the first at 1.0 and the
    /// second at 1.008, and a ladder of five rungs.
    fn two_plays() -> (Index, Vec<f32>, Vec<Rung>) {
        let profile = Profile::CURRENT;
        let rate = profile.sample_rate;
        let first = test_audio::track(70.0, rate);
        let second: Vec<f32> = test_audio::track(90.0, rate).into_iter().rev().collect();
        let index = Index::build(&[
            test_audio::record("first.wav", &first),
            test_audio::record("second.wav", &second),
        ])
        .unwrap();
        let mut query = test_audio::played(&first, 1.0, 5.0, 50.0, rate);
        query.extend(test_audio::played(&second, 1.008, 5.0, 50.0, rate));
        let ladder: Vec<Rung> = [0.996, 1.0, 1.004, 1.008, 1.012]
            .map(|speed| Rung::Turntable(SpeedRatio(speed)))
            .to_vec();
        (index, query, ladder)
    }

    fn fitted() -> Options {
        Matcher::Fitted.options()
    }

    #[test]
    fn a_schedule_of_every_rung_finds_what_the_search_finds() {
        let (index, query, ladder) = two_plays();
        let profile = Profile::CURRENT;
        let whole = search_with(&index, &query, &profile, &ladder, 2, fitted());
        assert!(whole.len() >= 2, "{whole:?}");

        let mask = RungMask::every(ladder.len());
        let scheduled = search_scheduled(
            &index,
            Signal::Mono(&query),
            &profile,
            &ladder,
            2,
            fitted(),
            &mask,
            |_| (0..20).collect(),
        );

        assert_eq!(scheduled.detections, whole);
        assert_eq!(scheduled.searched, u64::from(scheduled.windows) * 5);
        assert!(scheduled.refilled.is_empty());
        assert_eq!(scheduled.searched_again, 0);
    }

    #[test]
    fn windows_left_without_rungs_lose_their_lines() {
        let (index, query, ladder) = two_plays();
        let profile = Profile::CURRENT;
        // The second play's windows (5 to 10): on the fastest rung alone,
        // one step from its speed, in three of them, and on no rung in the
        // others.
        let mut mask = RungMask::every(ladder.len());
        for window in 5..8 {
            mask.choose(window, [4]);
        }
        for window in 8..11 {
            mask.choose(window, Vec::new());
        }
        let scheduled = search_scheduled(
            &index,
            Signal::Mono(&query),
            &profile,
            &ladder,
            1,
            fitted(),
            &mask,
            |_| Vec::new(),
        );
        let whole = search_with(&index, &query, &profile, &ladder, 1, fitted());
        let second = |detections: &[Detection]| {
            detections
                .iter()
                .filter(|detection| detection.asset == AssetId(1))
                .map(|detection| detection.evidence.windows)
                .max()
                .unwrap_or(0)
        };

        assert!(second(&whole) >= 4, "{whole:?}");
        assert!(second(&scheduled.detections) < second(&whole));
        assert_eq!(scheduled.searched, u64::from(scheduled.windows) * 5 - 27);
    }

    #[test]
    fn windows_searched_again_give_the_search_of_the_larger_schedule() {
        let (index, query, ladder) = two_plays();
        let profile = Profile::CURRENT;
        let mut mask = RungMask::every(ladder.len());
        for window in 0..10 {
            mask.choose(window, [1]);
        }
        let mut larger = mask.clone();
        for window in [6, 7, 8] {
            larger.choose_all(window);
        }
        let search = |mask: &RungMask, refill: Vec<u32>| {
            search_scheduled(
                &index,
                Signal::Mono(&query),
                &profile,
                &ladder,
                2,
                fitted(),
                mask,
                move |_| refill,
            )
        };

        let refilled = search(&mask, vec![8, 6, 7, 7]);
        let once = search(&larger, Vec::new());

        assert_eq!(refilled.detections, once.detections);
        assert_eq!(refilled.refilled, [6, 7, 8]);
        assert_eq!(refilled.searched_again, 15);
        assert!(once.refilled.is_empty());
    }

    #[test]
    fn a_mask_chooses_rows_it_lists_and_its_rest_elsewhere() {
        let mut mask = RungMask::every(3);
        mask.choose(2, [1]);
        assert!(mask.chooses(0, 2) && mask.chooses(1, 0) && mask.chooses(9, 1));
        assert!(mask.chooses(2, 1) && !mask.chooses(2, 0) && !mask.chooses_all(2));
        assert_eq!(mask.searched(4), 3 + 3 + 1 + 3);
        let mut none = RungMask::none(3);
        none.choose_all(1);
        assert!(!none.chooses(0, 0) && none.chooses_all(1) && !none.chooses(5, 2));
        assert_eq!(none.searched(4), 3);
    }
}
