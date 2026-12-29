//! The CLI's synchronous identification path (ADR 0031). This is an internal
//! interface. File selection, decoding, report policy and tags belong to the caller.

use std::ops::Range;

use crate::confidence::WindowRule;
use crate::gap_search::{key_lock_over_gaps_design, recover_key_lock};
use crate::hash;
use crate::index::Index;
use crate::parallel::SearchControl;
pub use crate::parallel::{Cancellation, SearchError};
use crate::plays::{self, SameAudio};
use crate::profile::Profile;
use crate::search::{self, Matcher, Options, Search};
use crate::speed::{Rung, key_lock_ladder, ladder};

/// Which motion to search for, distinct from the motion found in a segment.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Mode {
    Turntable,
    KeyLock,
    Both,
    Gaps,
}

impl Mode {
    /// All eligible rungs. Only a gap search restricts where key lock runs.
    pub fn rungs(self) -> Vec<Rung> {
        match self {
            Self::Turntable => ladder(),
            Self::KeyLock => key_lock_ladder(),
            Self::Both | Self::Gaps => ladder().into_iter().chain(key_lock_ladder()).collect(),
        }
    }
}

/// Shifted grading requires the fitted second pass.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Method {
    Fitted,
    FittedShifted,
    SinglePass,
}

impl Method {
    pub fn matcher(self) -> Matcher {
        match self {
            Self::Fitted | Self::FittedShifted => Matcher::Fitted,
            Self::SinglePass => Matcher::SinglePass,
        }
    }

    pub fn window_rule(self) -> Option<WindowRule> {
        (self == Self::FittedShifted).then_some(WindowRule::Shifted)
    }

    pub fn options(self) -> Options {
        Options {
            window_rule: self.window_rule(),
            ..self.matcher().options()
        }
    }

    /// Available before loading an index, so a client can check a saved report.
    pub fn settings(self, mode: Mode) -> Settings {
        let matcher = self.matcher();
        let rule = match self.window_rule() {
            Some(rule) => rule.text(),
            None => matcher.pass().rule().to_string(),
        };
        Settings {
            method: self,
            mode,
            profile: Profile::CURRENT.id(),
            hashes: hash::design(),
            matching: search::design(matcher),
            confidence: format!("{rule}; play=max-segment"),
            key_lock_over_gaps: (mode == Mode::Gaps).then(key_lock_over_gaps_design),
        }
    }
}

#[derive(Debug, PartialEq, Eq)]
pub struct Settings {
    pub method: Method,
    pub mode: Mode,
    pub profile: String,
    pub hashes: String,
    pub matching: String,
    pub confidence: String,
    pub key_lock_over_gaps: Option<String>,
}

pub struct Identification {
    /// Possible and confident plays, with all matching files in index order
    /// within each group. Resolve IDs against the index that made this result.
    pub plays: Vec<SameAudio>,
    /// Unrounded seconds and the corresponding half-open sample ranges of
    /// the key-lock recovery pass. Empty outside gap mode or under full coverage.
    pub stretches: Vec<(f64, f64)>,
    pub sample_ranges: Vec<Range<usize>>,
    pub settings: Settings,
}

pub struct PreparedIndex {
    index: Index,
    method: Method,
}

impl PreparedIndex {
    /// Takes a raw index for the current profile, before any posting lists
    /// have been set aside. Cache the raw index before calling this.
    pub fn new(raw: Index, method: Method) -> Self {
        Self {
            index: method.matcher().index(raw),
            method,
        }
    }

    pub fn index(&self) -> &Index {
        &self.index
    }

    pub fn method(&self) -> Method {
        self.method
    }

    /// Search canonical mono samples at the current profile's rate. All query
    /// times start at sample zero. Progress counts first-pass parts only and
    /// can arrive out of order from different workers.
    pub fn identify(
        &self,
        samples: &[f32],
        mode: Mode,
        jobs: usize,
        progress: impl Fn(usize, usize) + Sync,
    ) -> Result<Identification, SearchError> {
        self.identify_with_cancel(samples, mode, jobs, &Cancellation::default(), progress)
    }

    /// Like identify, checking a caller-owned flag through both passes
    /// and gap recovery. Already admitted callbacks can finish. The final
    /// check after grouping decides success. Retry with a fresh flag.
    pub fn identify_with_cancel(
        &self,
        samples: &[f32],
        mode: Mode,
        jobs: usize,
        cancel: &Cancellation,
        progress: impl Fn(usize, usize) + Sync,
    ) -> Result<Identification, SearchError> {
        self.run(samples, mode, jobs, SearchControl::new(cancel), progress)
    }

    /// Like identify_with_cancel, limiting bytes reserved for collected,
    /// grouped, aligned and fitted hits and candidate ranges. All workers
    /// and gap searches share the allowance. Growth charges both allocations.
    /// Worker scheduling can affect whether a call fits. Other allocations,
    /// including sorting, FFTs and results, are outside this limit.
    ///
    /// On refusal, join all workers and return SearchError::Buffer unless
    /// a start error or cancellation takes precedence. An unset cancellation
    /// flag and the prepared index can be reused for a larger retry.
    pub fn identify_with_budget(
        &self,
        samples: &[f32],
        mode: Mode,
        jobs: usize,
        cancel: &Cancellation,
        bytes: usize,
        progress: impl Fn(usize, usize) + Sync,
    ) -> Result<Identification, SearchError> {
        self.run(
            samples,
            mode,
            jobs,
            SearchControl::new(cancel).with_budget(bytes),
            progress,
        )
    }

    fn run(
        &self,
        samples: &[f32],
        mode: Mode,
        jobs: usize,
        control: SearchControl,
        progress: impl Fn(usize, usize) + Sync,
    ) -> Result<Identification, SearchError> {
        if control.stopped() {
            return Err(SearchError::Cancelled);
        }
        let profile = Profile::CURRENT;
        let options = self.method.options();
        let rungs = if mode == Mode::Gaps {
            ladder()
        } else {
            mode.rungs()
        };
        let search = Search {
            index: &self.index,
            profile: &profile,
            ladder: &rungs,
            jobs,
            options,
            control: &control,
        };
        let first = search.mono(samples, progress);
        let (detections, stretches, sample_ranges) = if mode == Mode::Gaps && !control.stopped() {
            let key_locked = key_lock_ladder();
            let recovery = Search {
                ladder: &key_locked,
                ..search
            };
            let over = recover_key_lock(
                &control,
                first,
                samples.len(),
                profile.sample_rate,
                options,
                |range| {
                    #[cfg(test)]
                    control.visit("recovery");
                    recovery.mono(&samples[range], |_, _| {})
                },
            );
            (over.detections, over.stretches, over.sample_ranges)
        } else {
            (first, Vec::new(), Vec::new())
        };
        let plays = plays::group_with(&control, &detections);
        let plays = plays::merge_with(&control, plays);
        control.finish(Identification {
            plays,
            stretches,
            sample_ranges,
            settings: self.method.settings(mode),
        })
    }
}

#[cfg(test)]
mod tests {
    use std::io;
    use std::sync::Barrier;
    use std::sync::atomic::{AtomicBool, AtomicUsize, Ordering::SeqCst};
    use std::thread;

    use super::*;
    use crate::search::test_audio::{record, track};

    fn fixture() -> (PreparedIndex, Vec<f32>) {
        let samples = track(24., 8000);
        let raw = Index::build(&[record("a", &samples), record("b", &samples)]).unwrap();
        (PreparedIndex::new(raw, Method::Fitted), samples)
    }

    #[test]
    fn cancellation_before_dispatch_and_during_progress_returns_no_answer() {
        let (index, samples) = fixture();
        let cancel = Cancellation::default();
        cancel.cancel();
        let result = index.identify_with_cancel(&samples, Mode::Both, 2, &cancel, |_, _| panic!());
        assert!(matches!(result, Err(SearchError::Cancelled)));

        let cancel = Cancellation::default();
        let entered = Barrier::new(2);
        let resume = Barrier::new(2);
        thread::scope(|scope| {
            let call = scope.spawn(|| {
                index.identify_with_cancel(&samples, Mode::Both, 2, &cancel, |done, _| {
                    if done == 1 {
                        entered.wait();
                        resume.wait();
                    }
                })
            });
            entered.wait();
            cancel.cancel();
            resume.wait();
            assert!(matches!(call.join().unwrap(), Err(SearchError::Cancelled)));
        });
    }

    #[test]
    fn cancellation_reaches_both_workers_grouping_and_publication() {
        let (index, samples) = fixture();
        let expected = index
            .identify(&samples, Mode::Turntable, 1, |_, _| {})
            .unwrap();
        assert_eq!(expected.plays[0].also.len(), 1);
        for target in ["frame", "fit", "merge", "return"] {
            let cancel = Cancellation::default();
            let hook = |point: &str| {
                if point == target {
                    cancel.cancel();
                }
                Ok(())
            };
            let mut control = SearchControl::new(&cancel);
            control.hook = Some(&hook);
            let parts = AtomicUsize::new(0);
            let result = index.run(&samples, Mode::Turntable, 1, control, |_, _| {
                parts.fetch_add(1, SeqCst);
            });
            assert!(matches!(result, Err(SearchError::Cancelled)), "{target}");
            assert_eq!(
                parts.into_inner(),
                if target == "frame" { 0 } else { ladder().len() }
            );
        }
        let retry = index
            .identify_with_cancel(
                &samples,
                Mode::Turntable,
                2,
                &Cancellation::default(),
                |_, _| {},
            )
            .unwrap();
        assert_eq!(retry.plays, expected.plays);
        assert_eq!(retry.settings, expected.settings);
    }

    #[test]
    fn silent_recovery_can_stop_after_the_last_progress_update() {
        let (index, _) = fixture();
        let samples = vec![0.; 8000 * 11];
        for fail in [false, true] {
            let cancel = Cancellation::default();
            let recovering = AtomicBool::new(false);
            let hook = |point: &str| {
                if point == "recovery" {
                    recovering.store(true, SeqCst);
                }
                if recovering.load(SeqCst) {
                    if fail && point == "start" {
                        return Err(io::Error::other("recovery"));
                    }
                    if point == "frame" {
                        cancel.cancel();
                    }
                }
                Ok(())
            };
            let mut control = SearchControl::new(&cancel);
            control.hook = Some(&hook);
            let parts = AtomicUsize::new(0);
            let result = index.run(&samples, Mode::Gaps, 1, control, |_, _| {
                parts.fetch_add(1, SeqCst);
            });
            assert_eq!(parts.into_inner(), ladder().len());
            match result {
                Err(SearchError::Start(e)) if fail => assert_eq!(e.to_string(), "recovery"),
                Err(SearchError::Cancelled) if !fail => (),
                _ => panic!("recovery must abort the whole request"),
            }
        }
        let retry = index.identify(&samples, Mode::Gaps, 1, |_, _| {}).unwrap();
        assert!(retry.plays.is_empty());
        assert_eq!(retry.sample_ranges.len(), 1);
        assert_eq!(retry.sample_ranges[0], 0..samples.len());
    }

    #[test]
    fn failed_second_start_joins_the_busy_worker_and_keeps_the_error() {
        let (index, samples) = fixture();
        for race in [false, true] {
            let cancel = Cancellation::default();
            let started = AtomicUsize::new(0);
            let retired = AtomicBool::new(false);
            let frame = Barrier::new(2);
            let release = Barrier::new(2);
            let hook = |point: &str| {
                match point {
                    "start" if started.fetch_add(1, SeqCst) == 1 => {
                        frame.wait();
                        return Err(io::Error::other("second worker"));
                    }
                    "frame" => {
                        frame.wait();
                        release.wait();
                    }
                    "failed" => {
                        if race {
                            cancel.cancel();
                        }
                        release.wait();
                    }
                    "retired" => retired.store(true, SeqCst),
                    _ => (),
                }
                Ok(())
            };
            let mut control = SearchControl::new(&cancel);
            control.hook = Some(&hook);
            let result = index.run(&samples, Mode::Both, 3, control, |_, _| {
                panic!("unfinished rung")
            });
            assert!(retired.into_inner());
            assert_eq!(started.into_inner(), 2);
            assert!(matches!(result, Err(SearchError::Start(e)) if e.to_string()=="second worker"));
            if !race {
                let retry = index
                    .identify_with_cancel(&samples, Mode::Turntable, 1, &cancel, |_, _| {})
                    .unwrap();
                assert_eq!(retry.plays[0].also.len(), 1);
            }
        }
    }

    #[test]
    fn zero_bytes_can_finish_without_hits_and_a_refusal_is_local() {
        let (index, samples) = fixture();
        let cancel = Cancellation::default();
        let empty = index
            .identify_with_budget(&[], Mode::Both, 1, &cancel, 0, |_, _| {})
            .unwrap();
        assert!(empty.plays.is_empty());
        let expected = index.identify(&samples, Mode::Both, 1, |_, _| {}).unwrap();
        let ample = || {
            index
                .identify_with_budget(&samples, Mode::Both, 2, &cancel, usize::MAX, |_, _| {})
                .unwrap()
        };
        let entered = Barrier::new(2);
        let resume = Barrier::new(2);
        thread::scope(|inner| {
            let call = inner.spawn(|| {
                index.identify_with_budget(
                    &samples,
                    Mode::Both,
                    1,
                    &cancel,
                    usize::MAX,
                    |done, _| {
                        if done == 1 {
                            entered.wait();
                            resume.wait();
                        }
                    },
                )
            });
            entered.wait();
            let failure =
                index.identify_with_budget(&samples, Mode::Both, 2, &cancel, 0, |_, _| {});
            resume.wait();
            assert!(matches!(
                failure,
                Err(SearchError::Buffer("collected hits"))
            ));
            assert_eq!(call.join().unwrap().unwrap().plays, expected.plays);
        });
        assert_eq!(ample().plays, expected.plays);
        let result =
            index.identify_with_budget(&samples, Mode::Both, 1, &cancel, usize::MAX, |_, _| {
                cancel.cancel();
            });
        assert!(matches!(result, Err(SearchError::Cancelled)));
    }

    #[test]
    fn a_hash_unique_to_key_lock_refuses_only_in_silent_recovery() {
        use crate::hash::{for_each_pair, pair_hash, targets};
        use crate::peaks::Peak;
        use std::collections::HashSet;

        let samples = track(12., 8000);
        let mut first = HashSet::new();
        for rung in ladder() {
            let points = rung.points(&samples, &Profile::CURRENT);
            for_each_pair(&points, |hash, _| {
                first.insert(hash);
            });
        }
        let points = key_lock_ladder()[0].points(&samples, &Profile::CURRENT);
        let pair = (0..points.len())
            .find_map(|i| {
                targets(&points, i).take(hash::FAN_OUT).find_map(|j| {
                    let key = pair_hash(points[i], points[j]);
                    (!first.contains(&key)).then_some([points[i], points[j]])
                })
            })
            .unwrap();
        let mut only = record("key lock", &samples);
        only.peaks = pair
            .map(|p| Peak {
                frame: p.frame,
                bin: p.bin,
                magnitude: 0.,
            })
            .to_vec();
        let index = PreparedIndex::new(Index::build(&[only]).unwrap(), Method::Fitted);
        let cancel = Cancellation::default();
        let parts = AtomicUsize::new(0);
        let denied =
            index.identify_with_budget(&samples, Mode::Gaps, 1, &cancel, 0, |done, total| {
                assert_eq!(done, parts.fetch_add(1, SeqCst) + 1);
                assert_eq!(total, ladder().len());
            });
        assert_eq!(parts.into_inner(), ladder().len());
        assert!(matches!(denied, Err(SearchError::Buffer("collected hits"))));
        let expected = index.identify(&samples, Mode::Gaps, 1, |_, _| {}).unwrap();
        let retry = index
            .identify_with_budget(&samples, Mode::Gaps, 1, &cancel, 4096, |_, _| {})
            .unwrap();
        assert_eq!(retry.plays, expected.plays);
        assert_eq!(retry.settings, expected.settings);
        assert_eq!(retry.stretches, expected.stretches);
        assert_eq!(retry.sample_ranges, expected.sample_ranges);
        assert_eq!(retry.sample_ranges.len(), 1);
        assert_eq!(retry.sample_ranges[0], 0..samples.len());
    }
}
