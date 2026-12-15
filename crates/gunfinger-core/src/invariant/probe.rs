//! Opt-in counters and timers of the search by stage (session 111). They
//! exist only in a build with the feature `search-profile`: without it
//! every function here is empty, `Timer` holds nothing, and the search
//! compiles as if they were absent.
//!
//! Counts and times are kept per thread and added to the process's total
//! when a window's search ends (`flush`), so that the threads of a
//! search meet only there. `take` returns the total and starts a new
//! one; searches that overlap in time share it.

/// The parts of a search that are timed.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Stage {
    /// The query's fingerprints grouped by window.
    Windows,
    /// `Index::near` and the bucket limit's test, per fingerprint.
    Lookups,
    /// The table of the slopes each pair of spans admits (`SpanTable`).
    SpanTable,
    /// A hit made of each posting a lookup read whose spans some slope
    /// admits.
    Materialise,
    /// A window's hits sorted by asset and window, then every field.
    Sort,
    /// Each (asset, window) group copied out of the sorted hits.
    Group,
    /// The slopes that 3 hits' spans admit (`Fit::AdmittedSlopes`).
    Admitted,
    /// The best alignment over the slopes tried, per line looked for.
    Fit,
    /// Within `Fit`, sampled: the hits whose spans agree with the slope,
    /// their offsets collected and sorted.
    FitOffsets,
    /// Within `Fit`, sampled: the clusters of offsets scanned and scored.
    FitClusters,
    /// The line made of an alignment, and its hits removed.
    LineOf,
    /// The lines sorted and chained across windows.
    Chains,
}

impl Stage {
    pub const ALL: [Stage; 12] = [
        Stage::Windows,
        Stage::Lookups,
        Stage::SpanTable,
        Stage::Materialise,
        Stage::Sort,
        Stage::Group,
        Stage::Admitted,
        Stage::Fit,
        Stage::FitOffsets,
        Stage::FitClusters,
        Stage::LineOf,
        Stage::Chains,
    ];

    pub fn name(self) -> &'static str {
        match self {
            Stage::Windows => "windows",
            Stage::Lookups => "lookups",
            Stage::SpanTable => "span_table",
            Stage::Materialise => "materialise",
            Stage::Sort => "sort",
            Stage::Group => "group",
            Stage::Admitted => "admitted",
            Stage::Fit => "fit",
            Stage::FitOffsets => "fit_offsets_sampled",
            Stage::FitClusters => "fit_clusters_sampled",
            Stage::LineOf => "line_of",
            Stage::Chains => "chains",
        }
    }
}

/// What is counted.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Counter {
    Fingerprints,
    /// Lookups made (those the bucket limit leaves out are not).
    Lookups,
    /// Postings the lookups read, and the hits made of them.
    Postings,
    Hits,
    /// Postings whose spans agree with no slope of the search's grid, of
    /// which no hit is made (`SpanTable`): `Postings` less `Hits`.
    HitsAgreeingWithNoSlope,
    /// (asset, window) groups, and those of `MIN_LINE_HITS` hits or more.
    Groups,
    GroupsOfThree,
    /// Lines looked for (a group's first, and again after each line).
    LinesSought,
    LinesFound,
    /// Alignments computed at a slope (two a slope under
    /// `PitchRule::Tied`, one for each playback).
    SlopesTried,
    /// Hits considered at a slope (before change C, every hit of the
    /// group, each tested against the slope's span; since, only those
    /// whose spans the slope admits), and those whose spans agree and
    /// whose shift the pitch rule admits.
    SpanTests,
    SpansAgreeing,
    /// Clusters of offsets found (one per distinct end), those of fewer
    /// than `MIN_LINE_HITS` hits before the shift's filter, and those
    /// scored (`of_one_shift`): the ones no smaller than a line and than
    /// the best alignment so far.
    Clusters,
    ClustersUnderThree,
    ClustersScored,
    /// Allocations the fit makes per group and slope, an upper bound: the
    /// vectors it creates with room for an item. Buffers made once per
    /// window (since change C) are not counted.
    Allocations,
    /// How many `Fit` calls the sampled stages timed, of `SlopesTried`.
    SampledSlopes,
    /// The pitch band census (session 111, step 4b): of the lines found,
    /// those whose cluster holds a band of 3 bins (`SHIFT_TOLERANCE_BINS`
    /// either side of some centre) with more hits than the band around
    /// its most frequent shift, which the line keeps; the hits more in all;
    /// the lines by how many more (1, 2, 3-4, 5 or more).
    BandLinesWider,
    BandExtraHits,
    BandGainOne,
    BandGainTwo,
    BandGainThreeToFour,
    BandGainFiveOrMore,
    /// Lines sought that found none, though a cluster scored held a band
    /// of 3 hits or more; and those that were their group's first, a
    /// window with no line where a band chosen by support would hold one.
    BandSoughtAcrossThree,
    BandWindowsAcrossThree,
    /// Lines of a detection's chain whose gain is not known because two
    /// lines found share their asset, window and hits.
    BandAmbiguousLines,
}

impl Counter {
    pub const ALL: [Counter; 26] = [
        Counter::Fingerprints,
        Counter::Lookups,
        Counter::Postings,
        Counter::Hits,
        Counter::HitsAgreeingWithNoSlope,
        Counter::Groups,
        Counter::GroupsOfThree,
        Counter::LinesSought,
        Counter::LinesFound,
        Counter::SlopesTried,
        Counter::SpanTests,
        Counter::SpansAgreeing,
        Counter::Clusters,
        Counter::ClustersUnderThree,
        Counter::ClustersScored,
        Counter::Allocations,
        Counter::SampledSlopes,
        Counter::BandLinesWider,
        Counter::BandExtraHits,
        Counter::BandGainOne,
        Counter::BandGainTwo,
        Counter::BandGainThreeToFour,
        Counter::BandGainFiveOrMore,
        Counter::BandSoughtAcrossThree,
        Counter::BandWindowsAcrossThree,
        Counter::BandAmbiguousLines,
    ];

    pub fn name(self) -> &'static str {
        match self {
            Counter::Fingerprints => "fingerprints",
            Counter::Lookups => "lookups",
            Counter::Postings => "postings",
            Counter::Hits => "hits",
            Counter::HitsAgreeingWithNoSlope => "hits_agreeing_with_no_slope",
            Counter::Groups => "groups",
            Counter::GroupsOfThree => "groups_of_three",
            Counter::LinesSought => "lines_sought",
            Counter::LinesFound => "lines_found",
            Counter::SlopesTried => "slopes_tried",
            Counter::SpanTests => "span_tests",
            Counter::SpansAgreeing => "spans_agreeing",
            Counter::Clusters => "clusters",
            Counter::ClustersUnderThree => "clusters_under_three",
            Counter::ClustersScored => "clusters_scored",
            Counter::Allocations => "allocations",
            Counter::SampledSlopes => "sampled_slopes",
            Counter::BandLinesWider => "band_lines_wider",
            Counter::BandExtraHits => "band_extra_hits",
            Counter::BandGainOne => "band_gain_1",
            Counter::BandGainTwo => "band_gain_2",
            Counter::BandGainThreeToFour => "band_gain_3_to_4",
            Counter::BandGainFiveOrMore => "band_gain_5_or_more",
            Counter::BandSoughtAcrossThree => "band_sought_across_3",
            Counter::BandWindowsAcrossThree => "band_windows_across_3",
            Counter::BandAmbiguousLines => "band_ambiguous_lines",
        }
    }
}

/// One in this many slopes' alignments is timed by part
/// (`Stage::FitOffsets`, `Stage::FitClusters`): timing each would cost
/// more than many of them take. Odd, so that under `PitchRule::Tied`,
/// which computes a turntable's and a key lock's alignment in turn, both
/// are sampled.
pub const SAMPLE_EVERY: u64 = 17;

/// A search's counts and seconds, in the order of `Stage::ALL` and
/// `Counter::ALL`, and the pitch band census's detections.
#[derive(Clone, Debug, Default, PartialEq)]
pub struct SearchProfile {
    pub seconds: [f64; Stage::ALL.len()],
    pub counts: [u64; Counter::ALL.len()],
    /// Each detection whose lines' clusters hold bands of more hits: its hits,
    /// its windows and the hits its lines' bands hold beyond them (an
    /// upper bound on what a band chosen by support would add, the chains
    /// unchanged).
    pub detection_gains: Vec<DetectionGain>,
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct DetectionGain {
    pub hits: u32,
    pub windows: u32,
    pub gain: u32,
}

/// A line found and the hits beyond its own that the widest band of its
/// cluster holds.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct LineGain {
    pub asset: u32,
    pub window: u32,
    pub hits: u32,
    pub gain: u32,
}

impl SearchProfile {
    pub fn add(&mut self, other: &SearchProfile) {
        for (mine, theirs) in self.seconds.iter_mut().zip(other.seconds) {
            *mine += theirs;
        }
        for (mine, theirs) in self.counts.iter_mut().zip(other.counts) {
            *mine += theirs;
        }
        self.detection_gains
            .extend_from_slice(&other.detection_gains);
    }

    pub fn seconds(&self, stage: Stage) -> f64 {
        self.seconds[stage as usize]
    }

    pub fn count(&self, counter: Counter) -> u64 {
        self.counts[counter as usize]
    }
}

#[cfg(feature = "search-profile")]
mod enabled {
    use std::cell::{Cell, RefCell};
    use std::sync::{Mutex, PoisonError};
    use std::time::Instant;

    use super::{Counter, DetectionGain, LineGain, SAMPLE_EVERY, SearchProfile, Stage};
    use crate::search::{ChainWindow, Detection};

    static TOTAL: Mutex<Option<SearchProfile>> = Mutex::new(None);

    thread_local! {
        static MINE: RefCell<SearchProfile> = RefCell::new(SearchProfile::default());
        static SAMPLED: Cell<u64> = const { Cell::new(0) };
        static WIDEST_BAND: Cell<usize> = const { Cell::new(0) };
        static LINE_GAINS: RefCell<Vec<LineGain>> = const { RefCell::new(Vec::new()) };
    }

    pub const ENABLED: bool = true;

    pub struct Timer(Option<(Stage, Instant)>);

    pub fn start(stage: Stage) -> Timer {
        Timer(Some((stage, Instant::now())))
    }

    pub fn start_sampled(stage: Stage, sampled: bool) -> Timer {
        Timer(sampled.then(|| (stage, Instant::now())))
    }

    impl Timer {
        pub fn stop(self) {
            if let Some((stage, started)) = self.0 {
                let seconds = started.elapsed().as_secs_f64();
                MINE.with_borrow_mut(|mine| mine.seconds[stage as usize] += seconds);
            }
        }
    }

    pub fn count(counter: Counter, by: usize) {
        MINE.with_borrow_mut(|mine| mine.counts[counter as usize] += by as u64);
    }

    pub fn sample() -> bool {
        SAMPLED.with(|calls| {
            let call = calls.get();
            calls.set(call + 1);
            call % SAMPLE_EVERY == 0
        })
    }

    pub fn note_band(widest: usize) {
        WIDEST_BAND.with(|most| most.set(most.get().max(widest)));
    }

    pub fn take_band() -> usize {
        WIDEST_BAND.with(|most| most.replace(0))
    }

    pub fn note_line_gain(gain: LineGain) {
        LINE_GAINS.with_borrow_mut(|gains| gains.push(gain));
    }

    /// The line gains of one search, gathered from the threads that
    /// searched its windows.
    pub struct LineGains(Mutex<Vec<LineGain>>);

    pub fn line_gains() -> LineGains {
        LineGains(Mutex::new(Vec::new()))
    }

    impl LineGains {
        pub fn collect_this_threads(&self) {
            let mine = LINE_GAINS.with_borrow_mut(std::mem::take);
            self.0
                .lock()
                .unwrap_or_else(PoisonError::into_inner)
                .extend(mine);
        }

        /// Each detection's gain: the sum of its lines' gains. A line is
        /// known by its asset, window and hits, which the chain keeps; when
        /// two lines found share all three, the line's gain is not known,
        /// so it counts as none and the case is counted
        /// (`Counter::BandAmbiguousLines`).
        pub fn count_detections(&self, found: &[(Detection, Vec<ChainWindow>)]) {
            let gains = self.0.lock().unwrap_or_else(PoisonError::into_inner);
            MINE.with_borrow_mut(|mine| {
                for (detection, lines) in found {
                    let mut gain = 0;
                    for line in lines {
                        let key = (detection.asset.0, line.window, line.hits);
                        let mut matching = gains
                            .iter()
                            .filter(|gain| (gain.asset, gain.window, gain.hits) == key);
                        match (matching.next(), matching.next()) {
                            (Some(only), None) => gain += only.gain,
                            (Some(_), Some(_)) => {
                                mine.counts[Counter::BandAmbiguousLines as usize] += 1;
                            }
                            _ => {}
                        }
                    }
                    if gain > 0 {
                        mine.detection_gains.push(DetectionGain {
                            hits: detection.evidence.hits,
                            windows: detection.evidence.windows,
                            gain,
                        });
                    }
                }
            });
        }
    }

    pub fn flush() {
        let mine = MINE.with_borrow_mut(std::mem::take);
        let mut total = TOTAL.lock().unwrap_or_else(PoisonError::into_inner);
        total.get_or_insert_with(SearchProfile::default).add(&mine);
    }

    pub fn take() -> Option<SearchProfile> {
        let mut total = TOTAL.lock().unwrap_or_else(PoisonError::into_inner);
        Some(total.take().unwrap_or_default())
    }
}

#[cfg(not(feature = "search-profile"))]
mod enabled {
    use super::{Counter, LineGain, SearchProfile, Stage};
    use crate::search::{ChainWindow, Detection};

    pub const ENABLED: bool = false;

    pub struct Timer;

    #[inline(always)]
    pub fn start(_: Stage) -> Timer {
        Timer
    }

    #[inline(always)]
    pub fn start_sampled(_: Stage, _: bool) -> Timer {
        Timer
    }

    impl Timer {
        #[inline(always)]
        pub fn stop(self) {}
    }

    #[inline(always)]
    pub fn count(_: Counter, _: usize) {}

    #[inline(always)]
    pub fn sample() -> bool {
        false
    }

    #[inline(always)]
    pub fn note_band(_: usize) {}

    #[inline(always)]
    pub fn take_band() -> usize {
        0
    }

    #[inline(always)]
    pub fn note_line_gain(_: LineGain) {}

    pub struct LineGains;

    #[inline(always)]
    pub fn line_gains() -> LineGains {
        LineGains
    }

    impl LineGains {
        #[inline(always)]
        pub fn collect_this_threads(&self) {}

        #[inline(always)]
        pub fn count_detections(&self, _: &[(Detection, Vec<ChainWindow>)]) {}
    }

    #[inline(always)]
    pub fn flush() {}

    pub fn take() -> Option<SearchProfile> {
        None
    }
}

/// Whether this build has the probes.
pub use enabled::ENABLED;
pub use enabled::Timer;
/// Adds `by` to `counter`.
pub use enabled::count;
/// Adds this thread's counts and seconds to the process's total.
pub use enabled::flush;
/// Whether this call is one of the `SAMPLE_EVERY` that is timed.
pub use enabled::sample;
/// Starts timing `stage`; `Timer::stop` adds the seconds since.
pub use enabled::start;
/// Starts timing `stage` only when `sampled` (from `sample`).
pub use enabled::start_sampled;
/// The process's total since the last call (`None` without the probes).
pub use enabled::take;
/// The pitch band census: the widest band of a cluster scored, the
/// widest since the last `take_band` (per line sought), a line's gain,
/// and a search's line gains with the detections' gains from them.
pub use enabled::{LineGains, line_gains, note_band, note_line_gain, take_band};
