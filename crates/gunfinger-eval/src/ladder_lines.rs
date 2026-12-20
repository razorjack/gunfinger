//! The ladder's lines before chaining (brief 124): with `--ladder-lines
//! PATH`, `invariant-nas panel --ladder-index` searches each render with
//! `search::trace_with`, the search `Matching::search` runs (the same
//! first pass, chains and second pass, so the same detections), keeping
//! the first pass's lines, and writes one JSON line per render to PATH
//! with those lines and the detections' query spans, so that evidence on
//! both sides of a break in a play can be pooled offline as the invariant
//! engine's is (`scripts/analysis/matched_pooling.py`). Detections do
//! not change; the search times reports give include the trace's
//! serialisation and writing. Brief 125 adds the ladder's `scan` of a
//! whole mix (one line, labelled with the set) and `shared` (one line per
//! query and index, labelled with the query's file and the index's name).
//!
//! A line is kept when it holds `LINE_HITS` hits or more and its file has
//! such lines in two windows or more; the trace's floor, below any
//! setting the analysis applies.

use std::collections::BTreeMap;
use std::fs::File;
use std::io::Write;
use std::path::Path;
use std::sync::{Mutex, OnceLock};

use gunfinger_core::confidence::Confidence;
use gunfinger_core::index::Index;
use gunfinger_core::profile::Profile;
use gunfinger_core::search::{self, Detection, Grid, Options, WindowLine};
use gunfinger_core::speed::{Playback, Rung};
use serde::Serialize;

use crate::matching::Matching;
use crate::stereo::QueryAudio;

/// The fewest hits of a line written.
pub const LINE_HITS: u32 = 5;

static SINK: OnceLock<Mutex<Sink>> = OnceLock::new();

struct Sink {
    file: File,
    failed: Option<String>,
}

/// Starts writing every ladder search's lines to `path`, a new file.
pub fn open(path: &Path) -> Result<(), String> {
    let file = File::options()
        .write(true)
        .create_new(true)
        .open(path)
        .map_err(|error| format!("--ladder-lines {}: {error}", path.display()))?;
    SINK.set(Mutex::new(Sink { file, failed: None }))
        .map_err(|_| String::from("--ladder-lines is open already"))
}

/// Fails when a line could not be written, naming the file's error.
pub fn finish() -> Result<(), String> {
    match SINK.get() {
        Some(sink) => match &lock(sink).failed {
            Some(error) => Err(format!("--ladder-lines: {error}")),
            None => Ok(()),
        },
        None => Ok(()),
    }
}

fn lock(sink: &Mutex<Sink>) -> std::sync::MutexGuard<'_, Sink> {
    sink.lock()
        .unwrap_or_else(std::sync::PoisonError::into_inner)
}

/// `matching.search_audio`'s detections of `audio`; when a sink is open,
/// `search`'s of its one channel. A query of two channels is searched
/// without its lines, and the sink fails at `finish`.
pub fn search_audio(
    matching: &Matching,
    index: &Index,
    audio: &QueryAudio,
    ladder: &[Rung],
    jobs: usize,
    label: &str,
) -> Vec<Detection> {
    let traced = SINK.get().is_some() || crate::ladder_evidence::is_open();
    match (traced, audio.mono()) {
        (true, Some(samples)) => search(
            matching,
            index,
            samples,
            &matching.profile(),
            ladder,
            jobs,
            label,
        ),
        (true, None) => {
            if let Some(sink) = SINK.get() {
                let mut sink = lock(sink);
                if sink.failed.is_none() {
                    sink.failed = Some(format!(
                        "{label}: a query of two channels has no lines of one search"
                    ));
                }
            }
            crate::ladder_evidence::refuse(label);
            matching.search_audio(index, audio, ladder, jobs)
        }
        (false, _) => matching.search_audio(index, audio, ladder, jobs),
    }
}

/// `matching.search`'s detections of `samples`; when a sink is open, from
/// `search::trace_with`, with its lines written under `label`, and with
/// `--ladder-evidence` also the evidence of both grids
/// (`ladder_evidence.rs`).
pub fn search(
    matching: &Matching,
    index: &Index,
    samples: &[f32],
    profile: &Profile,
    ladder: &[Rung],
    jobs: usize,
    label: &str,
) -> Vec<Detection> {
    if SINK.get().is_none() && !crate::ladder_evidence::is_open() {
        return matching.search(index, samples, profile, ladder, jobs);
    }
    let trace = search::trace_with(
        index,
        samples,
        profile,
        ladder,
        jobs,
        matching.options(),
        |_, _| {},
    );
    if crate::ladder_evidence::is_open() {
        let second = search::trace_with(
            index,
            samples,
            profile,
            ladder,
            jobs,
            Options {
                grid: Grid::Second,
                ..matching.options()
            },
            |_, _| {},
        );
        crate::ladder_evidence::write(index, samples, profile, &trace, &second, label);
    }
    let Some(sink) = SINK.get() else {
        return trace.detections;
    };
    let assets: Vec<&str> = index
        .assets()
        .iter()
        .map(|asset| asset.path.as_str())
        .collect();
    let record = Record {
        label,
        lines: kept_lines(&assets, &trace.lines),
        detections: trace
            .detections
            .iter()
            .map(|detection| Spanned::of(&assets, detection))
            .collect(),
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
    trace.detections
}

/// A line as written: window, hits, speed (the rung's tempo), offset in
/// seconds (reference seconds = speed x query seconds + offset), query
/// seconds of the first and last hit, and whether the rung is key-locked.
pub type Written = (u32, u32, f64, f64, f64, f64, bool);

#[derive(Serialize)]
struct Record<'a> {
    label: &'a str,
    /// Asset path -> its lines.
    lines: BTreeMap<&'a str, Vec<Written>>,
    /// As the report lists them, strongest first.
    detections: Vec<Spanned<'a>>,
}

/// A detection's file, evidence and query span.
#[derive(Serialize)]
struct Spanned<'a> {
    asset: &'a str,
    hits: u32,
    windows: u32,
    confident: bool,
    start_seconds: f64,
    end_seconds: f64,
}

impl<'a> Spanned<'a> {
    fn of(assets: &[&'a str], detection: &Detection) -> Spanned<'a> {
        Spanned {
            asset: assets[detection.asset.0 as usize],
            hits: detection.evidence.hits,
            windows: detection.evidence.windows,
            confident: detection.evidence.confidence() == Confidence::Confident,
            start_seconds: detection.start_seconds,
            end_seconds: detection.end_seconds,
        }
    }
}

/// The lines (sorted by asset and window, as the trace gives them) of
/// `LINE_HITS` hits or more, of each asset with such lines in two windows
/// or more. The offset is taken back from the line's reference time at
/// its first hit, which the trace gives clamped at 0.
fn kept_lines<'a>(assets: &[&'a str], lines: &[WindowLine]) -> BTreeMap<&'a str, Vec<Written>> {
    let mut kept = BTreeMap::new();
    for same_asset in lines.chunk_by(|a, b| a.asset == b.asset) {
        let strong: Vec<&WindowLine> = same_asset
            .iter()
            .filter(|line| line.hits >= LINE_HITS)
            .collect();
        let first_window = strong.first().map(|line| line.window);
        if strong.iter().all(|line| Some(line.window) == first_window) {
            continue;
        }
        kept.insert(
            assets[same_asset[0].asset.0 as usize],
            strong
                .iter()
                .map(|line| {
                    let speed = line.speed.0;
                    (
                        line.window,
                        line.hits,
                        speed,
                        line.track_seconds - speed * line.start_seconds,
                        line.start_seconds,
                        line.end_seconds,
                        line.playback == Playback::KeyLocked,
                    )
                })
                .collect(),
        );
    }
    kept
}

#[cfg(test)]
mod tests {
    use super::*;
    use gunfinger_core::index::AssetId;
    use gunfinger_core::speed::SpeedRatio;

    fn line(asset: u32, window: u32, hits: u32) -> WindowLine {
        let start = f64::from(window) * 10.0 + 1.0;
        WindowLine {
            asset: AssetId(asset),
            window,
            start_seconds: start,
            end_seconds: start + 8.0,
            track_seconds: 100.0 + 0.97 * start,
            speed: SpeedRatio(0.97),
            playback: Playback::Turntable,
            hits,
        }
    }

    #[test]
    fn only_assets_with_strong_lines_in_two_windows_are_kept_with_their_mapping() {
        let assets = ["a0.mp3", "a1.mp3", "a2.mp3"];
        let lines = [
            line(0, 0, 5),
            line(0, 1, 4),
            line(0, 1, 12),
            line(1, 2, 30),
            line(1, 2, 20),
            line(2, 0, 9),
            line(2, 3, 4),
        ];

        let kept = kept_lines(&assets, &lines);

        assert_eq!(kept.keys().copied().collect::<Vec<_>>(), ["a0.mp3"]);
        let rows = &kept["a0.mp3"];
        assert_eq!(
            rows.iter().map(|l| (l.0, l.1)).collect::<Vec<_>>(),
            [(0, 5), (1, 12)]
        );
        // reference = 0.97 t + 100 at every hit of the line.
        assert!((rows[1].3 - 100.0).abs() < 1e-9);
        assert_eq!(rows[1].4, 11.0);
        assert!(!rows[1].6);
    }
}
