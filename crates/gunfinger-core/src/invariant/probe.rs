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
}

impl Counter {
    pub const ALL: [Counter; 17] = [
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
/// `Counter::ALL`.
#[derive(Clone, Debug, Default, PartialEq)]
pub struct SearchProfile {
    pub seconds: [f64; Stage::ALL.len()],
    pub counts: [u64; Counter::ALL.len()],
}

impl SearchProfile {
    pub fn add(&mut self, other: &SearchProfile) {
        for (mine, theirs) in self.seconds.iter_mut().zip(other.seconds) {
            *mine += theirs;
        }
        for (mine, theirs) in self.counts.iter_mut().zip(other.counts) {
            *mine += theirs;
        }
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

    use super::{Counter, SAMPLE_EVERY, SearchProfile, Stage};

    static TOTAL: Mutex<Option<SearchProfile>> = Mutex::new(None);

    thread_local! {
        static MINE: RefCell<SearchProfile> = RefCell::new(SearchProfile::default());
        static SAMPLED: Cell<u64> = const { Cell::new(0) };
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
    use super::{Counter, SearchProfile, Stage};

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
