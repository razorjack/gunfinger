//! Every line of the invariant engine's search before chaining, and a
//! second grid of windows (brief 116): with `--break-lines PATH`, every
//! invariant search of `invariant-nas panel` and `scan` (and of `mixes`,
//! `grid` and `shared` with `--engine invariant`, briefs 119, 128 and
//! 134) writes one JSON
//! line to PATH holding its lines, so that evidence on both sides of a
//! break in a play (a needle skip, a cue jump, a loop) can be pooled
//! offline (`scripts/analysis/breaks.py`). With `--second-grid`, the same
//! fingerprints are also searched on windows moved 5 s earlier, and that
//! search's detections, each with its hits per window, go into the same
//! line. Reports and detections do not change: they are the first grid's.
//! With either option, the search times reports give include the second
//! search and the writing.
//!
//! The line holds the lines of each asset that has lines of at least a
//! quarter of the quota in hits (4 x hits >= quota, the floor of
//! `confidence::Counted`) in two windows or more, and the second grid's
//! detections of at least the quota in hits (20 scaled hits); weaker ones
//! can pass no rule the analysis applies.

use std::collections::BTreeMap;
use std::fs::File;
use std::io::Write;
use std::path::Path;
use std::sync::{Mutex, OnceLock};
use std::time::Instant;

use gunfinger_core::index::{AssetId, IndexedAsset};
use gunfinger_core::invariant::{self, ChainWindow, Fingerprint, Index, Profile, TracedLine};
use gunfinger_core::search::Detection;
use serde::Serialize;

/// How far the second grid's windows are moved: half a window.
pub const SECOND_GRID_SECONDS: f64 = 5.0;

static SINK: OnceLock<Mutex<Sink>> = OnceLock::new();

/// A line as written: window, hits, speed, offset in seconds, query
/// seconds of the first and last hit.
pub type Written = (u32, u32, f64, f64, f64, f64);

struct Sink {
    file: File,
    second_grid: bool,
    failed: Option<String>,
}

/// Starts writing every search's lines to `path`, a new file; with
/// `second_grid`, each search also searches the second grid. Fails when
/// the file exists or a sink is open already.
pub fn open(path: &Path, second_grid: bool) -> Result<(), String> {
    let file = File::options()
        .write(true)
        .create_new(true)
        .open(path)
        .map_err(|error| format!("--break-lines {}: {error}", path.display()))?;
    SINK.set(Mutex::new(Sink {
        file,
        second_grid,
        failed: None,
    }))
    .map_err(|_| String::from("--break-lines is open already"))
}

/// Fails when a line could not be written, naming the file's error.
pub fn finish() -> Result<(), String> {
    match SINK.get() {
        Some(sink) => match &lock(sink).failed {
            Some(error) => Err(format!("--break-lines: {error}")),
            None => Ok(()),
        },
        None => Ok(()),
    }
}

fn lock(sink: &Mutex<Sink>) -> std::sync::MutexGuard<'_, Sink> {
    sink.lock()
        .unwrap_or_else(std::sync::PoisonError::into_inner)
}

/// The search's traced detections: `invariant::search_traced`'s, with
/// its lines (and the second grid's detections) written when a sink is
/// open, and pooled across a break with `--pool-breaks`
/// (`pool_breaks::record`); `otherwise()` when neither is.
pub fn search_traced(
    index: &Index,
    fingerprints: &[Fingerprint],
    profile: &Profile,
    options: &invariant::Options,
    jobs: usize,
    otherwise: impl FnOnce() -> Vec<(Detection, Vec<ChainWindow>)>,
) -> Vec<(Detection, Vec<ChainWindow>)> {
    let pool = crate::pool_breaks::enabled();
    let sink = SINK.get();
    if sink.is_none() && !pool {
        return otherwise();
    }
    let started = Instant::now();
    let (detections, lines) =
        invariant::search_traced_on_grid(index, fingerprints, profile, options, jobs, 0.0);
    let first_seconds = started.elapsed().as_secs_f64();
    let quota = profile.hash.quota;
    if pool {
        crate::pool_breaks::record(index.assets(), &lines, &detections, quota);
    }
    let Some(sink) = sink else {
        return detections;
    };
    let second_grid = lock(sink).second_grid;
    let second = second_grid.then(|| {
        let started = Instant::now();
        let (detections, _) = invariant::search_traced_on_grid(
            index,
            fingerprints,
            profile,
            options,
            jobs,
            SECOND_GRID_SECONDS,
        );
        (detections, started.elapsed().as_secs_f64())
    });
    let record = Record {
        label: crate::chain_windows::label(),
        quota,
        first_grid_seconds: first_seconds,
        lines: kept_lines(index.assets(), &lines, quota),
        second_grid: second.as_ref().map(|(detections, seconds)| SecondGrid {
            offset_seconds: SECOND_GRID_SECONDS,
            seconds: *seconds,
            detections: kept_detections(index.assets(), detections, quota),
        }),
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
    detections
}

#[derive(Serialize)]
struct Record<'a> {
    label: Option<String>,
    quota: usize,
    first_grid_seconds: f64,
    /// Asset path -> its lines: window, hits, speed, offset in seconds,
    /// query seconds of the first and last hit.
    lines: BTreeMap<&'a str, Vec<Written>>,
    #[serde(skip_serializing_if = "Option::is_none")]
    second_grid: Option<SecondGrid<'a>>,
}

#[derive(Serialize)]
struct SecondGrid<'a> {
    offset_seconds: f64,
    seconds: f64,
    detections: Vec<Traced<'a>>,
}

/// As `chain_windows`' lines: per line of the chain, the window, its
/// hits, and the query seconds of its first and last hit.
#[derive(Serialize)]
struct Traced<'a> {
    asset: &'a str,
    hits: u32,
    windows: u32,
    start_seconds: f64,
    end_seconds: f64,
    speed: f64,
    lines: Vec<(u32, u32, f64, f64)>,
}

/// The lines (in asset and window order) of each asset that has lines
/// of 4 x hits >= `quota` in two windows or more; only those lines.
pub fn kept_lines<'a>(
    assets: &'a [IndexedAsset],
    lines: &[TracedLine],
    quota: usize,
) -> BTreeMap<&'a str, Vec<Written>> {
    let mut kept = BTreeMap::new();
    for same_asset in lines.chunk_by(|a, b| a.asset == b.asset) {
        let strong: Vec<&TracedLine> = same_asset
            .iter()
            .filter(|line| 4 * u128::from(line.hits) >= quota as u128)
            .collect();
        let first_window = strong.first().map(|line| line.window);
        if strong.iter().all(|line| Some(line.window) == first_window) {
            continue;
        }
        let path = assets[asset_index(same_asset[0].asset)].path.as_str();
        kept.insert(
            path,
            strong
                .iter()
                .map(|line| {
                    (
                        line.window,
                        line.hits,
                        line.speed,
                        line.offset_seconds,
                        line.first_seconds,
                        line.last_seconds,
                    )
                })
                .collect(),
        );
    }
    kept
}

fn asset_index(asset: AssetId) -> usize {
    asset.0 as usize
}

/// The detections of at least `quota` hits, with their windows.
fn kept_detections<'a>(
    assets: &'a [IndexedAsset],
    detections: &[(Detection, Vec<ChainWindow>)],
    quota: usize,
) -> Vec<Traced<'a>> {
    detections
        .iter()
        .filter(|(detection, _)| u128::from(detection.evidence.hits) >= quota as u128)
        .map(|(detection, windows)| Traced {
            asset: assets[asset_index(detection.asset)].path.as_str(),
            hits: detection.evidence.hits,
            windows: detection.evidence.windows,
            start_seconds: detection.start_seconds,
            end_seconds: detection.end_seconds,
            speed: detection.speed.0,
            lines: windows
                .iter()
                .map(|window| {
                    (
                        window.window,
                        window.hits,
                        window.start_seconds,
                        window.end_seconds,
                    )
                })
                .collect(),
        })
        .collect()
}

#[cfg(test)]
mod tests {
    use super::*;

    fn line(asset: u32, window: u32, hits: u32) -> TracedLine {
        TracedLine {
            asset: AssetId(asset),
            window,
            speed: 1.0,
            offset_seconds: 3.0,
            hits,
            first_seconds: f64::from(window) * 10.0 + 1.0,
            last_seconds: f64::from(window) * 10.0 + 9.0,
        }
    }

    fn assets(n: u32) -> Vec<IndexedAsset> {
        (0..n)
            .map(|i| IndexedAsset {
                path: format!("a{i}.mp3"),
                duration_seconds: 300.0,
            })
            .collect()
    }

    #[test]
    fn only_assets_with_strong_lines_in_two_windows_are_kept() {
        let assets = assets(3);
        // Quota 40: a line needs 10 hits.
        let lines = [
            line(0, 0, 10),
            line(0, 1, 9),
            line(0, 1, 12),
            line(1, 2, 30),
            line(1, 2, 20),
            line(2, 0, 10),
            line(2, 3, 11),
        ];

        let kept = kept_lines(&assets, &lines, 40);

        assert_eq!(
            kept.keys().copied().collect::<Vec<_>>(),
            ["a0.mp3", "a2.mp3"]
        );
        let windows: Vec<(u32, u32)> = kept["a0.mp3"].iter().map(|l| (l.0, l.1)).collect();
        assert_eq!(windows, [(0, 10), (1, 12)]);
    }
}
