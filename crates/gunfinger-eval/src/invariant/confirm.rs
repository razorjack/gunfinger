//! `--invariant-confirm` (brief 94): the invariant engine's search followed
//! by the confirmation pass (`gunfinger_core::invariant::confirm`). Each
//! detection of `confirm::MIN_FIRST_HITS` first-pass hits or more keeps its
//! chain, and its hits become the confirmed evidence (event points the query
//! confirms less those chance gives); the others are left out. Every command
//! then reports, scores and ranks the confirmed evidence where it reported
//! hits, and every check is written in full to `confirmations.jsonl`
//! beside the reports: each run appends a line naming its command line,
//! then one line per confirmed detection. Without the option nothing here
//! runs.
//!
//! The reference points come from the records a command has loaded, or
//! from a store, one record per candidate as the pass asks for it, so at
//! the NAS collection's size only the candidates' records are read.
//!
//! `--invariant-accept` (brief 95) adds the acceptance registered for the
//! pass: the rule `confirm::ACCEPTED_RULE`, and a detection whose chain
//! confirms less than half its eligible points is left out of the answer,
//! as one below `confirm::MIN_FIRST_HITS` is. The log still holds it.

use std::cmp::Reverse;
use std::collections::HashMap;
use std::fs::{self, File, OpenOptions};
use std::io::{BufWriter, Write};
use std::path::Path;
use std::sync::atomic::{AtomicU64, Ordering};
use std::sync::{Arc, Mutex, OnceLock, PoisonError};

use gunfinger_core::index::AssetId;
use gunfinger_core::invariant::{self, Confirmed, Fingerprint, Index, Options, Profile, confirm};
use gunfinger_core::library::Asset;
use gunfinger_core::peaks::Peak;
use gunfinger_core::search::Detection;
use gunfinger_core::speed::Playback;
use gunfinger_core::store::{PeakRecord, PeakStore};
use serde::Serialize;

/// The log's name, beside the command's reports.
pub const LOG_NAME: &str = "confirmations.jsonl";

static CHOSEN: OnceLock<()> = OnceLock::new();
static ACCEPTED: OnceLock<()> = OnceLock::new();
static SOURCES: OnceLock<Sources> = OnceLock::new();

/// Makes this process's invariant searches confirm their detections.
pub fn choose() {
    CHOSEN.get_or_init(|| ());
}

/// Whether the invariant searches confirm their detections.
pub fn chosen() -> bool {
    CHOSEN.get().is_some()
}

/// Makes this process's confirmed searches leave out detections that fail
/// the share condition of `confirm::ACCEPTED_RULE`'s acceptance. The rule
/// itself is chosen with the invariant engine's (`variant::choose`).
pub fn accept() {
    ACCEPTED.get_or_init(|| ());
}

/// Whether the confirmed searches apply the registered acceptance.
pub fn accepted() -> bool {
    ACCEPTED.get().is_some()
}

/// Where one kind of asset's reference points come from.
enum Source {
    /// Records already loaded, by the index's path.
    Records(HashMap<String, Arc<Vec<Peak>>>),
    /// A store's records of `assets`, by the index's path: the asset's path
    /// after `prefix`.
    Store {
        store: PeakStore,
        prefix: String,
        assets: HashMap<String, Asset>,
    },
}

/// The reference points of a command's indexed assets, and the log.
pub struct Sources {
    sources: Vec<Source>,
    profile_id: String,
    /// Records read from a store by the pass.
    reads: AtomicU64,
    log: Mutex<BufWriter<File>>,
}

impl Sources {
    /// No source yet, with the log in `reports` (made if missing), where
    /// this run's lines follow a line naming its command line.
    pub fn new(reports: &Path) -> Result<Sources, String> {
        fs::create_dir_all(reports).map_err(|error| error.to_string())?;
        let path = reports.join(LOG_NAME);
        let failed = |error: std::io::Error| format!("{}: {error}", path.display());
        let mut log = BufWriter::new(
            OpenOptions::new()
                .create(true)
                .append(true)
                .open(&path)
                .map_err(failed)?,
        );
        let run = Run {
            run: std::env::args().collect(),
            design: confirm::design(),
        };
        serde_json::to_writer(&mut log, &run).map_err(|error| error.to_string())?;
        log.write_all(b"\n").map_err(failed)?;
        log.flush().map_err(failed)?;
        Ok(Sources {
            sources: Vec::new(),
            profile_id: super::PROFILE.id(),
            reads: AtomicU64::new(0),
            log: Mutex::new(log),
        })
    }

    /// The points of `records`, by their paths.
    pub fn with_records<'r>(
        mut self,
        records: impl IntoIterator<Item = &'r PeakRecord>,
    ) -> Sources {
        self.sources.push(Source::Records(
            records
                .into_iter()
                .map(|record| {
                    (
                        record.header.source.path.clone(),
                        Arc::new(record.peaks.clone()),
                    )
                })
                .collect(),
        ));
        self
    }

    /// The records in `store` of `assets`, which the index names with
    /// `prefix` before their paths, read when the pass asks for them.
    pub fn with_store(mut self, store: PeakStore, prefix: &str, assets: &[Asset]) -> Sources {
        self.sources.push(Source::Store {
            store,
            prefix: prefix.to_owned(),
            assets: assets
                .iter()
                .map(|asset| (asset.path.clone(), asset.clone()))
                .collect(),
        });
        self
    }

    /// The event points of the asset the index names `path`; `None` when
    /// no source names it.
    fn points(&self, path: &str) -> Option<Result<Arc<Vec<Peak>>, String>> {
        for source in &self.sources {
            match source {
                Source::Records(records) => {
                    if let Some(points) = records.get(path) {
                        return Some(Ok(Arc::clone(points)));
                    }
                }
                Source::Store {
                    store,
                    prefix,
                    assets,
                } => {
                    let Some(asset) = path
                        .strip_prefix(prefix.as_str())
                        .and_then(|path| assets.get(path))
                    else {
                        continue;
                    };
                    self.reads.fetch_add(1, Ordering::Relaxed);
                    return Some(
                        store
                            .load_under(asset, &self.profile_id)
                            .map(|record| Arc::new(record.peaks))
                            .map_err(|error| format!("the record of {path}: {error}")),
                    );
                }
            }
        }
        None
    }

    /// Records read from a store so far.
    pub fn reads(&self) -> u64 {
        self.reads.load(Ordering::Relaxed)
    }

    fn log(&self, index: &Index, query: &str, confirmed: &[Confirmed]) -> Result<(), String> {
        let mut log = self.log.lock().unwrap_or_else(PoisonError::into_inner);
        let failed = |error: std::io::Error| format!("the confirmations log: {error}");
        for confirmed in confirmed {
            let line = Logged::of(index, query, confirmed);
            serde_json::to_writer(&mut *log, &line).map_err(|error| error.to_string())?;
            log.write_all(b"\n").map_err(failed)?;
        }
        log.flush().map_err(failed)
    }
}

/// Makes `sources` the ones this process's confirmations read. A command
/// that provides them twice keeps the first, which names every asset its
/// indexes hold.
pub fn provide(sources: impl FnOnce() -> Result<Sources, String>) -> Result<(), String> {
    if SOURCES.get().is_none() {
        let sources = sources()?;
        let _ = SOURCES.set(sources);
    }
    Ok(())
}

/// Records the pass has read from a store in this process.
pub fn reads() -> u64 {
    SOURCES.get().map_or(0, Sources::reads)
}

/// The invariant engine's detections of a query, confirmed: `search_with`
/// on `index`, then the confirmation pass, each detection's hits the
/// confirmed evidence, strongest first. `events` are the query's event
/// points in `length_steps` steps; `query` names it in the log. Fails when
/// no sources were provided, or when a candidate's record cannot be read
/// or no source names its asset.
#[allow(clippy::too_many_arguments)]
pub fn search(
    index: &Index,
    events: &[Peak],
    length_steps: usize,
    fingerprints: &[Fingerprint],
    profile: &Profile,
    options: &Options,
    query: &str,
    jobs: usize,
) -> Result<Vec<Detection>, String> {
    let sources = SOURCES
        .get()
        .ok_or("--invariant-confirm found no source of reference points")?;
    let problems: Mutex<Vec<String>> = Mutex::new(Vec::new());
    let reference = |asset: AssetId| {
        let path = &index.asset(asset).path;
        sources
            .points(path)
            .unwrap_or_else(|| Err(format!("no source holds the record of {path}")))
            .map_err(|problem| {
                problems
                    .lock()
                    .unwrap_or_else(PoisonError::into_inner)
                    .push(problem);
            })
            .ok()
    };
    let confirmed = invariant::search_confirmed(
        index,
        events,
        length_steps,
        fingerprints,
        profile,
        options,
        &reference,
        confirm::MIN_FIRST_HITS,
        jobs,
    );
    let problems = problems
        .into_inner()
        .unwrap_or_else(PoisonError::into_inner);
    if let Some(first) = problems.first() {
        return Err(format!(
            "the confirmation pass lacks {} records: {first}",
            problems.len()
        ));
    }
    sources.log(index, query, &confirmed)?;
    Ok(detections_of(&confirmed, accepted()))
}

/// The confirmed detections, strongest first by confirmed evidence; of
/// equals, in the first pass's order. Under `share`, only those whose
/// chain meets the acceptance's share condition.
fn detections_of(confirmed: &[Confirmed], share: bool) -> Vec<Detection> {
    let mut detections: Vec<Detection> = confirmed
        .iter()
        .filter(|confirmed| !share || confirmed.check.meets_share())
        .map(Confirmed::confirmed_detection)
        .collect();
    detections.sort_by_key(|detection| Reverse(detection.evidence.hits));
    detections
}

/// The line that opens a run's lines in the log.
#[derive(Serialize)]
struct Run {
    run: Vec<String>,
    design: String,
}

/// One confirmed detection as the log keeps it.
#[derive(Serialize)]
struct Logged<'a> {
    query: &'a str,
    asset: &'a str,
    start_seconds: f64,
    end_seconds: f64,
    track_start_seconds: f64,
    speed: f64,
    key_locked: bool,
    first_hits: u32,
    windows: u32,
    evidence: u32,
    confirmed: u32,
    eligible: u32,
    expected_chance: f64,
    lines: Vec<LoggedLine>,
}

#[derive(Serialize)]
struct LoggedLine {
    window: u32,
    slope: f64,
    offset_steps: f64,
    shift_bins: f64,
    eligible: u32,
    confirmed: u32,
    /// Eligible and confirmed points at each of the decoys, in the order
    /// of `confirm::DECOY_SHIFTS_SECONDS`.
    decoys: [[u32; 2]; 4],
}

impl Logged<'_> {
    fn of<'a>(index: &'a Index, query: &'a str, confirmed: &Confirmed) -> Logged<'a> {
        let detection = &confirmed.detection;
        let check = &confirmed.check;
        Logged {
            query,
            asset: &index.asset(detection.asset).path,
            start_seconds: detection.start_seconds,
            end_seconds: detection.end_seconds,
            track_start_seconds: detection.track_start_seconds,
            speed: detection.speed.0,
            key_locked: detection.playback == Playback::KeyLocked,
            first_hits: detection.evidence.hits,
            windows: detection.evidence.windows,
            evidence: check.evidence(),
            confirmed: check.confirmed(),
            eligible: check.eligible(),
            expected_chance: check.expected_chance(),
            lines: check
                .lines
                .iter()
                .map(|line| LoggedLine {
                    window: line.alignment.window,
                    slope: line.alignment.slope,
                    offset_steps: line.alignment.offset_steps,
                    shift_bins: line.alignment.shift_bins,
                    eligible: line.aligned.eligible,
                    confirmed: line.aligned.confirmed,
                    decoys: line.decoys.map(|decoy| [decoy.eligible, decoy.confirmed]),
                })
                .collect(),
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use gunfinger_core::confidence::{Evidence, Pass};
    use gunfinger_core::invariant::confirm::{Alignment, Check, Count, LineCheck};
    use gunfinger_core::speed::SpeedRatio;

    fn confirmed(asset: u32, first_hits: u32, confirmed: u32) -> Confirmed {
        let alignment = Alignment {
            window: 0,
            slope: 1.0,
            offset_steps: 0.0,
            shift_bins: 0.0,
        };
        Confirmed {
            detection: Detection {
                asset: AssetId(asset),
                start_seconds: 0.0,
                end_seconds: 9.0,
                track_start_seconds: 3.0,
                track_end_seconds: 12.0,
                speed: SpeedRatio(1.0),
                playback: Playback::Turntable,
                evidence: Evidence {
                    windows: 2,
                    hits: first_hits,
                    pass: Pass::Invariant,
                },
            },
            check: Check {
                lines: vec![LineCheck {
                    alignment,
                    aligned: Count {
                        eligible: 500,
                        confirmed,
                    },
                    decoys: [Count {
                        eligible: 500,
                        confirmed: 10,
                    }; 4],
                }],
            },
        }
    }

    #[test]
    fn detections_are_ranked_by_their_confirmed_evidence() {
        let detections = detections_of(
            &[
                confirmed(0, 40, 30),
                confirmed(1, 12, 400),
                confirmed(2, 30, 30),
            ],
            false,
        );

        let ranked: Vec<(u32, u32)> = detections
            .iter()
            .map(|detection| (detection.asset.0, detection.evidence.hits))
            .collect();
        // Chance gives 10 of 500: 400 confirmed is evidence of 390.
        assert_eq!(ranked, [(1, 390), (0, 20), (2, 20)]);
        assert!(
            detections
                .iter()
                .all(|detection| detection.evidence.windows == 2)
        );
    }

    #[test]
    fn the_acceptance_leaves_out_detections_below_half_their_points() {
        let all = [
            confirmed(0, 40, 249),
            confirmed(1, 12, 400),
            confirmed(2, 30, 250),
        ];

        let kept: Vec<(u32, u32)> = detections_of(&all, true)
            .iter()
            .map(|detection| (detection.asset.0, detection.evidence.hits))
            .collect();
        // 250 of 500 eligible points is half: kept; 249 is not.
        assert_eq!(kept, [(1, 390), (2, 240)]);
        assert_eq!(detections_of(&all, false).len(), 3);
    }
}
