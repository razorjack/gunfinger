//! The ladder searched on the rungs another engine names, window by window
//! (brief 118), a harness variant that `identify` does not run.
//!
//! With `--rung-schedule PATH`, every search of the ladder's matcher by
//! `scan`, `mixes` and `external-mixes` searches each 10 s window of its
//! query on the rungs the file chooses for that window
//! (`search::search_scheduled`), and every other window on every rung.
//! The file names, for each query, the files a first engine proposes, each
//! with its windows. Where the search finds no confident detection of a
//! proposed file in its windows, those windows are searched again on every
//! rung and the query is measured again from the lines of both, as one
//! search with every rung chosen there would measure it. The schedule is
//! made outside the harness, from the invariant engine's report
//! (`scripts/analysis/rung_schedule.py`), so the harness never sees the
//! truth; each detection meets the ladder's own rule.
//!
//! With `--rung-work PATH`, every scheduled search writes one JSON line of
//! what it searched: the pairs of a window and a rung, those searched
//! again, the proposals left unconfirmed and the search's seconds.
//!
//! A query is named by the label that `chain_windows::labelled` sets
//! around its search (the audio file the command searches). A query that
//! the file does not name is searched on every rung, and the command then
//! fails, naming it (`finish`), so that a mistyped path never passes for a
//! scheduled search.

use std::collections::{BTreeMap, BTreeSet};
use std::fs::File;
use std::io::Write;
use std::path::Path;
use std::sync::{Mutex, OnceLock};
use std::time::Instant;

use gunfinger_core::index::{AssetId, Index};
use gunfinger_core::profile::Profile;
use gunfinger_core::search::{
    Detection, Options, RungMask, Scheduled, WINDOW_SECONDS, search_scheduled,
};
use gunfinger_core::spectrogram::Signal;
use gunfinger_core::speed::{Playback, Rung};
use serde::{Deserialize, Serialize};

static SCHEDULE: OnceLock<Schedule> = OnceLock::new();
/// The labels of searches the schedule does not name.
static UNNAMED: Mutex<BTreeSet<String>> = Mutex::new(BTreeSet::new());
/// The first search of a ladder other than the schedule's.
static OTHER_LADDER: Mutex<Option<String>> = Mutex::new(None);
static WORK: OnceLock<Mutex<Sink>> = OnceLock::new();

/// The file `--rung-schedule` reads.
#[derive(Deserialize)]
struct ScheduleFile {
    /// The ladder the rung numbers count in, which must be the ladder the
    /// command searches.
    ladder: Vec<FileRung>,
    queries: Vec<QuerySchedule>,
}

#[derive(Deserialize, Debug, PartialEq)]
struct FileRung {
    speed: f64,
    playback: FilePlayback,
}

#[derive(Deserialize, Debug, PartialEq, Clone, Copy)]
#[serde(rename_all = "kebab-case")]
enum FilePlayback {
    Turntable,
    KeyLocked,
}

#[derive(Deserialize)]
struct QuerySchedule {
    query: String,
    /// For each window from the first, the places in the ladder of the
    /// rungs it is searched on, or `null` for every rung. Windows past the
    /// list are searched on every rung.
    windows: Vec<Option<Vec<usize>>>,
    #[serde(default)]
    proposals: Vec<Proposal>,
}

/// A file the first engine names, and the windows it names it in.
#[derive(Deserialize, Debug, Clone, PartialEq)]
struct Proposal {
    file: String,
    windows: Vec<u32>,
}

/// The parsed schedule.
#[derive(Debug)]
pub struct Schedule {
    ladder: Vec<FileRung>,
    queries: BTreeMap<String, Query>,
}

#[derive(Debug)]
struct Query {
    mask: RungMask,
    proposals: Vec<Proposal>,
}

impl Schedule {
    /// Parses a schedule, refusing a query named twice, a rung outside the
    /// ladder and a proposal without windows.
    fn parse(text: &str) -> Result<Schedule, String> {
        let file: ScheduleFile = serde_json::from_str(text).map_err(|error| error.to_string())?;
        let rungs = file.ladder.len();
        let mut queries = BTreeMap::new();
        for query in file.queries {
            let mut mask = RungMask::every(rungs);
            for (window, chosen) in query.windows.iter().enumerate() {
                let Some(chosen) = chosen else { continue };
                if let Some(&rung) = chosen.iter().find(|&&rung| rung >= rungs) {
                    return Err(format!(
                        "{}: window {window} names rung {rung} of a ladder of {rungs}",
                        query.query
                    ));
                }
                mask.choose(window as u32, chosen.iter().copied());
            }
            if let Some(proposal) = query
                .proposals
                .iter()
                .find(|proposal| proposal.windows.is_empty())
            {
                return Err(format!(
                    "{}: the proposal of {} names no window",
                    query.query, proposal.file
                ));
            }
            let parsed = Query {
                mask,
                proposals: query.proposals,
            };
            if queries.insert(query.query.clone(), parsed).is_some() {
                return Err(format!("{} is named twice", query.query));
            }
        }
        Ok(Schedule {
            ladder: file.ladder,
            queries,
        })
    }

    /// Fails unless `ladder` is the schedule's, rung for rung.
    fn check_ladder(&self, ladder: &[Rung]) -> Result<(), String> {
        let same = self.ladder.len() == ladder.len()
            && self.ladder.iter().zip(ladder).all(|(file, rung)| {
                let playback = match rung.playback() {
                    Playback::Turntable => FilePlayback::Turntable,
                    Playback::KeyLocked => FilePlayback::KeyLocked,
                };
                file.playback == playback && (file.speed - rung.speed().0).abs() < 1e-9
            });
        if same {
            Ok(())
        } else {
            Err(format!(
                "--rung-schedule counts rungs in a ladder of {} rungs that is not the {} rungs this command searches",
                self.ladder.len(),
                ladder.len()
            ))
        }
    }
}

/// Starts scheduling every search of the ladder's matcher by the file at
/// `path`.
pub fn open_schedule(path: &Path) -> Result<(), String> {
    let text = std::fs::read_to_string(path)
        .map_err(|error| format!("--rung-schedule {}: {error}", path.display()))?;
    let schedule = Schedule::parse(&text)
        .map_err(|error| format!("--rung-schedule {}: {error}", path.display()))?;
    SCHEDULE
        .set(schedule)
        .map_err(|_| String::from("--rung-schedule is open already"))
}

/// Starts writing every scheduled search's work to `path`, a new file: an
/// existing one, which may be a report or an input, is refused.
pub fn open_work(path: &Path) -> Result<(), String> {
    let file = File::options()
        .write(true)
        .create_new(true)
        .open(path)
        .map_err(|error| format!("--rung-work {}: {error}", path.display()))?;
    WORK.set(Mutex::new(Sink { file, failed: None }))
        .map_err(|_| String::from("--rung-work is open already"))
}

/// The schedule of the ladder's searches, if one is open.
pub fn active() -> Option<&'static Schedule> {
    SCHEDULE.get()
}

/// Fails when a search's query had no schedule or its ladder was not the
/// schedule's, or when a line of work could not be written.
pub fn finish() -> Result<(), String> {
    if let Some(error) = lock(&OTHER_LADDER).clone() {
        return Err(error);
    }
    let unnamed = lock(&UNNAMED);
    if let Some(first) = unnamed.first() {
        return Err(format!(
            "--rung-schedule names no schedule for {first} ({} queries in all), which were searched on every rung: this run's reports do not measure the schedule",
            unnamed.len()
        ));
    }
    match WORK.get().and_then(|sink| lock(sink).failed.clone()) {
        Some(error) => Err(format!("--rung-work: {error}")),
        None => Ok(()),
    }
}

fn lock<T>(mutex: &Mutex<T>) -> std::sync::MutexGuard<'_, T> {
    mutex
        .lock()
        .unwrap_or_else(std::sync::PoisonError::into_inner)
}

struct Sink {
    file: File,
    failed: Option<String>,
}

/// One scheduled search's work, as `--rung-work` writes it.
#[derive(Serialize)]
struct Work<'a> {
    label: Option<&'a str>,
    windows: u32,
    rungs: usize,
    /// The pairs of a window and a rung the schedule chose, and those a
    /// search of every rung would read.
    searched: u64,
    every_rung: u64,
    proposals: usize,
    /// The proposals without a confident detection of their file in their
    /// windows after the first search.
    unconfirmed: Vec<&'a str>,
    refilled: &'a [u32],
    searched_again: u64,
    search_seconds: f64,
}

/// The proposals with no confident detection of their file that shares
/// time with one of their windows.
fn unconfirmed<'p, 'i>(
    proposals: &'p [Proposal],
    detections: &[Detection],
    path_of: impl Fn(AssetId) -> &'i str,
) -> Vec<&'p Proposal> {
    proposals
        .iter()
        .filter(|proposal| {
            !detections.iter().any(|detection| {
                detection.evidence.is_confident()
                    && path_of(detection.asset) == proposal.file
                    && proposal.windows.iter().any(|&window| {
                        let start = f64::from(window) * WINDOW_SECONDS;
                        detection.start_seconds < start + WINDOW_SECONDS
                            && start < detection.end_seconds
                    })
            })
        })
        .collect()
}

/// The ladder's search of the labelled query on its schedule's rungs, or
/// on every rung when the schedule does not name it or counts in another
/// ladder (and `finish` fails).
pub fn search(
    schedule: &Schedule,
    index: &Index,
    signal: Signal,
    profile: &Profile,
    ladder: &[Rung],
    jobs: usize,
    options: Options,
) -> Vec<Detection> {
    let label = crate::chain_windows::label();
    let other_ladder = schedule.check_ladder(ladder).err();
    let query = label
        .as_deref()
        .and_then(|label| schedule.queries.get(label))
        .filter(|_| other_ladder.is_none());
    if let Some(error) = other_ladder {
        lock(&OTHER_LADDER).get_or_insert(error);
    }
    if query.is_none() {
        lock(&UNNAMED).insert(
            label
                .clone()
                .unwrap_or_else(|| String::from("(unlabelled)")),
        );
    }
    let every = RungMask::every(ladder.len());
    let (mask, proposals) = query.map_or((&every, &[][..]), |query| {
        (&query.mask, query.proposals.as_slice())
    });
    let path_of = |asset: AssetId| index.asset(asset).path.as_str();
    let mut left: Vec<&str> = Vec::new();
    let started = Instant::now();
    let Scheduled {
        detections,
        windows,
        searched,
        refilled,
        searched_again,
    } = search_scheduled(
        index,
        signal,
        profile,
        ladder,
        jobs,
        options,
        mask,
        |first| {
            let open = unconfirmed(proposals, first, path_of);
            left = open.iter().map(|proposal| proposal.file.as_str()).collect();
            open.iter()
                .flat_map(|proposal| proposal.windows.iter().copied())
                .collect()
        },
    );
    let search_seconds = started.elapsed().as_secs_f64();
    if let Some(sink) = WORK.get() {
        let work = Work {
            label: label.as_deref(),
            windows,
            rungs: ladder.len(),
            searched,
            every_rung: u64::from(windows) * ladder.len() as u64,
            proposals: proposals.len(),
            unconfirmed: left,
            refilled: &refilled,
            searched_again,
            search_seconds,
        };
        let mut sink = lock(sink);
        if sink.failed.is_none() {
            let written = serde_json::to_string(&work)
                .map_err(|error| error.to_string())
                .and_then(|line| writeln!(sink.file, "{line}").map_err(|error| error.to_string()));
            if let Err(error) = written {
                sink.failed = Some(error);
            }
        }
    }
    detections
}

#[cfg(test)]
mod tests {
    use gunfinger_core::confidence::{Evidence, Pass};
    use gunfinger_core::speed::{SpeedRatio, key_lock_ladder, ladder};

    use super::*;

    fn file(windows: &str, proposals: &str) -> String {
        format!(
            r#"{{"ladder": [{{"speed": 1.0, "playback": "turntable"}}, {{"speed": 1.0, "playback": "key-locked"}}],
                "queries": [{{"query": "a.wav", "windows": {windows}, "proposals": {proposals}}}]}}"#
        )
    }

    #[test]
    fn a_schedule_chooses_its_rungs_window_by_window() {
        let schedule = Schedule::parse(&file(
            "[null, [1], []]",
            r#"[{"file": "x.flac", "windows": [1, 2]}]"#,
        ))
        .unwrap();
        let query = &schedule.queries["a.wav"];

        assert!(query.mask.chooses_all(0));
        assert!(!query.mask.chooses(1, 0) && query.mask.chooses(1, 1));
        assert!(!query.mask.chooses(2, 0) && !query.mask.chooses(2, 1));
        assert!(query.mask.chooses_all(3));
        assert_eq!(query.proposals[0].windows, [1, 2]);
    }

    #[test]
    fn a_schedule_refuses_a_rung_outside_its_ladder_a_bare_proposal_and_a_repeat() {
        let error = Schedule::parse(&file("[[2]]", "[]")).unwrap_err();
        assert!(error.contains("rung 2 of a ladder of 2"), "{error}");
        let error =
            Schedule::parse(&file("[]", r#"[{"file": "x.flac", "windows": []}]"#)).unwrap_err();
        assert!(error.contains("names no window"), "{error}");
        let twice = r#"{"ladder": [], "queries": [{"query": "a", "windows": []}, {"query": "a", "windows": []}]}"#;
        assert!(Schedule::parse(twice).unwrap_err().contains("named twice"));
    }

    #[test]
    fn a_schedule_takes_only_its_own_ladder() {
        let both: Vec<Rung> = ladder().into_iter().chain(key_lock_ladder()).collect();
        let rungs: Vec<String> = both
            .iter()
            .map(|rung| {
                let playback = match rung.playback() {
                    Playback::Turntable => "turntable",
                    Playback::KeyLocked => "key-locked",
                };
                format!(
                    r#"{{"speed": {}, "playback": "{playback}"}}"#,
                    rung.speed().0
                )
            })
            .collect();
        let text = format!(r#"{{"ladder": [{}], "queries": []}}"#, rungs.join(", "));
        let schedule = Schedule::parse(&text).unwrap();

        assert!(schedule.check_ladder(&both).is_ok());
        assert!(schedule.check_ladder(&ladder()).is_err());
        let mut shifted = both.clone();
        shifted[3] = Rung::Turntable(SpeedRatio(1.5));
        assert!(schedule.check_ladder(&shifted).is_err());
    }

    fn detection(asset: u32, start: f64, end: f64, confident: bool) -> Detection {
        Detection {
            asset: AssetId(asset),
            start_seconds: start,
            end_seconds: end,
            track_start_seconds: 0.0,
            track_end_seconds: end - start,
            speed: SpeedRatio(1.0),
            playback: Playback::Turntable,
            evidence: Evidence {
                hits: if confident { 400 } else { 100 },
                windows: 4,
                pass: Pass::Fitted,
                counted: None,
            },
        }
    }

    #[test]
    fn a_proposal_is_confirmed_by_a_confident_detection_of_its_file_in_its_windows() {
        let proposals = vec![
            Proposal {
                file: String::from("a"),
                windows: vec![3, 4, 5],
            },
            Proposal {
                file: String::from("b"),
                windows: vec![3, 4, 5],
            },
            Proposal {
                file: String::from("a"),
                windows: vec![10, 11],
            },
            Proposal {
                file: String::from("c"),
                windows: vec![3],
            },
            Proposal {
                file: String::from("a"),
                windows: vec![3, 9],
            },
            Proposal {
                file: String::from("a"),
                windows: vec![u32::MAX],
            },
        ];
        let detections = [
            detection(0, 55.0, 85.0, true),  // a, in windows 5-8, none of 3 and 9
            detection(1, 30.0, 60.0, false), // b, not confident
            detection(2, 0.0, 30.0, true),   // c, ends where window 3 starts
        ];
        let names = ["a", "b", "c"];

        let open = unconfirmed(&proposals, &detections, |asset| names[asset.0 as usize]);

        let open: Vec<(&str, &[u32])> = open
            .iter()
            .map(|proposal| (proposal.file.as_str(), proposal.windows.as_slice()))
            .collect();
        assert_eq!(
            open,
            [
                ("b", &[3, 4, 5][..]),
                ("a", &[10, 11][..]),
                ("c", &[3][..]),
                ("a", &[3, 9][..]),
                ("a", &[u32::MAX][..])
            ]
        );
    }
}
