//! A detection's hits with their query times (brief 137): with
//! `--ladder-evidence PATH`, the ladder's searches that `--ladder-lines`
//! serves (`invariant-nas panel --ladder-index`, `shared`, `scan`) are run
//! through `search::trace_with`, the search `Matching::search` runs, once
//! on the first grid (the report's detections) and once on the second
//! (`Grid::Second`, the windows 5 s earlier, as the removed `identify
//! --shifted-windows` searched before it merged, ADR 0027). One JSON line per query
//! goes to PATH with every detection of both searches and, for each
//! detection of the second pass, the hits near its fitted alignment when
//! they number `FLOOR_HITS` or more, so that window rules can be replayed
//! offline without another search, on either grid's evidence
//! (`scripts/analysis/window_rules.py`).
//!
//! The hits are those the second pass counts (`refine::hits_near` with the
//! default matcher's chain speed): the query's peaks over the candidate's
//! span, analysed at its fitted speed; each pair whose hash hits a posting
//! of the candidate's file within `COLLECT_FRAMES` reference frames of the
//! alignment gives one hit, its query frame and its deviation from the
//! alignment. The hits themselves are not assigned to windows: the second
//! pass assigns a hit to the window `query frame / window frames` and
//! counts each window's densest run of deviations within 2 frames, holding
//! 3 hits or more, which a replay does for any grid. The grid of the search
//! still decides which candidates exist, their alignment and the span
//! analysed (from the chain's lines). The hits are collected 1 frame wider
//! than the second pass's reach (24 frames), so that a replay applies the
//! reach itself; values are written unrounded. The floor counts every hit
//! collected, before any window, so it does not depend on the rule
//! replayed: no rule counts more hits than lie within the reach.
//!
//! A chain whose strongest line starts before the file's first frame has
//! its reference time clamped at 0 in the trace, so its alignment cannot be
//! rebuilt; such a detection is written without hits (`clamped`).
//!
//! The alignment is the second pass's: the detection's fitted speed through
//! its chain's strongest line at that line's centre. The chain's lines are
//! the trace's, whose times are in seconds; they are turned back into
//! frames, so a replay at the first grid is checked against the detection
//! it should reproduce (hits, windows and span), not assumed to.
//! Reports and detections do not change; search times include the trace
//! and this measurement.

use std::fs::File;
use std::io::Write;
use std::path::Path;
use std::sync::{Mutex, OnceLock};

use gunfinger_core::confidence::{Confidence, Pass};
use gunfinger_core::hash::for_each_pair;
use gunfinger_core::index::Index;
use gunfinger_core::profile::Profile;
use gunfinger_core::search::{Detection, Trace, WINDOW_SECONDS, WindowLine};
use gunfinger_core::spectrogram::Signal;
use gunfinger_core::speed::{Playback, Rung, SpeedRatio};
use serde::Serialize;

/// Detections of the second pass with fewer hits collected (within
/// `COLLECT_FRAMES`) are written without their hits: below every rule replayed (the lowest is 60
/// hits).
pub const FLOOR_HITS: usize = 40;
/// The second pass looks for hits this far either side of the alignment
/// (`refine::SEARCH_FRAMES`).
pub const REACH_FRAMES: f64 = 24.0;
/// Hits are collected this far, a frame beyond the reach.
pub const COLLECT_FRAMES: f64 = REACH_FRAMES + 1.0;
/// The span analysed reaches this far beyond the chain's first and last
/// hit (`refine::MARGIN_SECONDS`).
const MARGIN_SECONDS: f64 = WINDOW_SECONDS;
/// A list with more postings is read for the candidate's file only
/// (`refine::hits_near`); the hits are the same either way.
const SHORT_LIST: usize = 64;

static SINK: OnceLock<Mutex<Sink>> = OnceLock::new();

struct Sink {
    file: File,
    failed: Option<String>,
}

/// Starts writing every ladder search's evidence to `path`, a new file.
pub fn open(path: &Path) -> Result<(), String> {
    let file = File::options()
        .write(true)
        .create_new(true)
        .open(path)
        .map_err(|error| format!("--ladder-evidence {}: {error}", path.display()))?;
    SINK.set(Mutex::new(Sink { file, failed: None }))
        .map_err(|_| String::from("--ladder-evidence is open already"))
}

/// Whether `open` was called.
pub fn is_open() -> bool {
    SINK.get().is_some()
}

/// Fails when a line could not be written, naming the file's error.
pub fn finish() -> Result<(), String> {
    match SINK.get() {
        Some(sink) => match &lock(sink).failed {
            Some(error) => Err(format!("--ladder-evidence: {error}")),
            None => Ok(()),
        },
        None => Ok(()),
    }
}

fn lock(sink: &Mutex<Sink>) -> std::sync::MutexGuard<'_, Sink> {
    sink.lock()
        .unwrap_or_else(std::sync::PoisonError::into_inner)
}

/// Makes `finish` fail: `label` is a query of two channels, which has no
/// evidence of one search.
pub fn refuse(label: &str) {
    if let Some(sink) = SINK.get() {
        let mut sink = lock(sink);
        if sink.failed.is_none() {
            sink.failed = Some(format!(
                "{label}: a query of two channels has no evidence of one search"
            ));
        }
    }
}

/// Writes the evidence of `first` (the search on the first grid, whose
/// detections the report holds) and `second` (the same search on the
/// second grid, `Grid::Second`, before any merge) under `label` when the
/// sink is open.
pub fn write(
    index: &Index,
    samples: &[f32],
    profile: &Profile,
    first: &Trace,
    second: &Trace,
    label: &str,
) {
    let Some(sink) = SINK.get() else {
        return;
    };
    let assets: Vec<&str> = index
        .assets()
        .iter()
        .map(|asset| asset.path.as_str())
        .collect();
    let evidenced = |trace: &Trace| -> Vec<Evidenced> {
        trace
            .detections
            .iter()
            .zip(&trace.chains)
            .map(|(detection, chain)| {
                let chain: Vec<&WindowLine> =
                    chain.iter().map(|&line| &trace.lines[line]).collect();
                Evidenced::of(&assets, index, samples, profile, detection, &chain)
            })
            .collect()
    };
    let record = Record {
        label,
        frames_per_second: profile.frames(1.0),
        window_frames: profile.frames(WINDOW_SECONDS),
        reach_frames: REACH_FRAMES,
        floor_hits: FLOOR_HITS,
        first: evidenced(first),
        second: evidenced(second),
    };
    let mut sink = lock(sink);
    if sink.failed.is_none() {
        let written = serde_json::to_string(&record)
            .map_err(|error| error.to_string())
            .and_then(|mut text| {
                text.push('\n');
                sink.file
                    .write_all(text.as_bytes())
                    .map_err(|error| error.to_string())
            });
        sink.failed = written.err();
    }
}

#[derive(Serialize)]
struct Record<'a> {
    label: &'a str,
    frames_per_second: f64,
    window_frames: f64,
    reach_frames: f64,
    floor_hits: usize,
    /// The first grid's detections, as the report lists them, strongest
    /// first.
    first: Vec<Evidenced<'a>>,
    /// The second grid's (windows 5 s earlier, `Grid::Second`), strongest
    /// first, before `search::merged_grids`.
    second: Vec<Evidenced<'a>>,
}

/// A detection as the search gave it and, above the floor, its hits.
#[derive(Serialize)]
struct Evidenced<'a> {
    asset: &'a str,
    hits: u32,
    windows: u32,
    confident: bool,
    start_seconds: f64,
    end_seconds: f64,
    speed: f64,
    key_locked: bool,
    /// The second pass's alignment and hits; absent below the floor, for a
    /// clamped alignment, or for a detection the second pass left as it
    /// was (fewer than 10 hits on the first pass).
    #[serde(skip_serializing_if = "Option::is_none")]
    measured: Option<Measured>,
    /// The alignment could not be rebuilt (the module's note).
    #[serde(skip_serializing_if = "std::ops::Not::not")]
    clamped: bool,
}

/// Reference frame = `reference + speed x (query frame - query)`; each hit
/// is a query frame and its deviation from that line in reference frames,
/// in the order the pairs were made.
#[derive(Serialize)]
struct Measured {
    query: f64,
    reference: f64,
    span_seconds: (f64, f64),
    hit_frames: Vec<f64>,
    hit_deviations: Vec<f64>,
}

impl<'a> Evidenced<'a> {
    fn of(
        assets: &[&'a str],
        index: &Index,
        samples: &[f32],
        profile: &Profile,
        detection: &Detection,
        chain: &[&WindowLine],
    ) -> Evidenced<'a> {
        let clamped = clamped(detection, chain);
        let measured = (detection.evidence.pass == Pass::Fitted && !clamped)
            .then(|| measured(index, samples, profile, detection, chain))
            .flatten()
            .filter(|measured| measured.hit_frames.len() >= FLOOR_HITS);
        Evidenced {
            asset: assets[detection.asset.0 as usize],
            hits: detection.evidence.hits,
            windows: detection.evidence.windows,
            confident: detection.evidence.confidence() == Confidence::Confident,
            start_seconds: detection.start_seconds,
            end_seconds: detection.end_seconds,
            speed: detection.speed.0,
            key_locked: detection.playback == Playback::KeyLocked,
            measured,
            clamped,
        }
    }
}

/// The strongest line of the chain (as `alignment` takes it) has its
/// reference time clamped at 0.
fn clamped(detection: &Detection, chain: &[&WindowLine]) -> bool {
    detection.evidence.pass == Pass::Fitted
        && strongest(detection, chain).is_some_and(|line| line.track_seconds <= 0.0)
}

fn strongest<'a>(detection: &Detection, chain: &[&'a WindowLine]) -> Option<&'a WindowLine> {
    chain
        .iter()
        .copied()
        .filter(|line| line.playback == detection.playback)
        .max_by_key(|line| line.hits)
}

/// The second pass's alignment for `detection`, rebuilt from its chain:
/// its fitted speed through the chain's strongest line of its playback
/// (the last of equals, as `max_by_key` takes it) at that line's centre.
fn alignment(
    profile: &Profile,
    detection: &Detection,
    chain: &[&WindowLine],
) -> Option<(f64, f64)> {
    let strongest = strongest(detection, chain)?;
    let first = profile.frames(strongest.start_seconds);
    let last = profile.frames(strongest.end_seconds);
    let centre = (first + last) / 2.0;
    let reference = profile.frames(strongest.track_seconds) + strongest.speed.0 * (centre - first);
    Some((centre, reference))
}

fn measured(
    index: &Index,
    samples: &[f32],
    profile: &Profile,
    detection: &Detection,
    chain: &[&WindowLine],
) -> Option<Measured> {
    let (query, reference) = alignment(profile, detection, chain)?;
    let speed = detection.speed.0;
    let rate = f64::from(profile.sample_rate);
    let start_seconds = chain.first()?.start_seconds;
    let end_seconds = chain.last()?.end_seconds;
    let first_sample = ((start_seconds - MARGIN_SECONDS).max(0.0) * rate) as usize;
    let last_sample = (((end_seconds + MARGIN_SECONDS) * rate) as usize).min(samples.len());
    if first_sample >= last_sample {
        return None;
    }
    let rung = match detection.playback {
        Playback::Turntable => Rung::Turntable(SpeedRatio(speed)),
        Playback::KeyLocked => Rung::KeyLocked(SpeedRatio(speed)),
    };
    let points = rung.signal_points(Signal::Mono(&samples[first_sample..last_sample]), profile);
    let start_frame = profile.frames(first_sample as f64 / rate);
    let mut hit_frames = Vec::new();
    let mut hit_deviations = Vec::new();
    for_each_pair(&points, |hash, anchor| {
        let query_frame = start_frame + points[anchor].frame / speed;
        let expected = reference + speed * (query_frame - query);
        let all = index.postings(hash);
        let postings = if all.len() <= SHORT_LIST {
            all
        } else {
            index.postings_for_asset(hash, detection.asset)
        };
        for posting in postings {
            let deviation = f64::from(posting.frame()) - expected;
            if posting.asset() == detection.asset && deviation.abs() <= COLLECT_FRAMES {
                hit_frames.push(query_frame);
                hit_deviations.push(deviation);
            }
        }
    });
    Some(Measured {
        query,
        reference,
        span_seconds: (first_sample as f64 / rate, last_sample as f64 / rate),
        hit_frames,
        hit_deviations,
    })
}

#[cfg(test)]
mod tests {
    use super::*;
    use gunfinger_core::confidence::Evidence;
    use gunfinger_core::index::AssetId;

    fn line(window: u32, hits: u32, start: f64, track: f64, speed: f64) -> WindowLine {
        WindowLine {
            asset: AssetId(0),
            window,
            start_seconds: start,
            end_seconds: start + 8.0,
            track_seconds: track,
            speed: SpeedRatio(speed),
            playback: Playback::Turntable,
            hits,
        }
    }

    fn detection(speed: f64) -> Detection {
        Detection {
            asset: AssetId(0),
            start_seconds: 1.0,
            end_seconds: 29.0,
            track_start_seconds: 0.0,
            track_end_seconds: 0.0,
            speed: SpeedRatio(speed),
            playback: Playback::Turntable,
            evidence: Evidence::new(3, 300),
        }
    }

    #[test]
    fn the_alignment_runs_through_the_strongest_lines_centre_on_its_own_line() {
        let profile = Profile::CURRENT;
        let chain = [
            line(0, 40, 1.0, 51.0, 0.97),
            line(1, 90, 11.0, 61.0, 0.98),
            line(2, 90, 21.0, 71.0, 0.97),
        ];
        let lines: Vec<&WindowLine> = chain.iter().collect();

        let (query, reference) = alignment(&profile, &detection(0.975), &lines).unwrap();

        // The last of the two strongest lines, centred at 25 s.
        assert!((query - profile.frames(25.0)).abs() < 1e-9);
        let expected = profile.frames(71.0) + 0.97 * profile.frames(4.0);
        assert!((reference - expected).abs() < 1e-6);
    }

    #[test]
    fn no_alignment_without_a_line_of_the_detections_playback() {
        let profile = Profile::CURRENT;
        let mut only = line(0, 40, 1.0, 51.0, 0.97);
        only.playback = Playback::KeyLocked;

        assert!(alignment(&profile, &detection(0.97), &[&only]).is_none());
    }

    #[test]
    fn a_strongest_line_at_the_files_start_is_clamped() {
        let at_start = line(1, 90, 11.0, 0.0, 0.97);
        let weaker = line(0, 40, 1.0, 51.0, 0.97);
        let mut fitted = detection(0.97);
        fitted.evidence.pass = Pass::Fitted;

        assert!(clamped(&fitted, &[&weaker, &at_start]));
        assert!(!clamped(&fitted, &[&weaker]));
    }
}
