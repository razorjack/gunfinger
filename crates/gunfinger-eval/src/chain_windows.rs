//! The invariant engine's evidence window by window, beside the reports
//! (brief 105): with `--chain-windows PATH`, every invariant search writes
//! one JSON line to PATH holding each of its detections with the hits its
//! chain holds in each window. Reports, detections and rules do not
//! change; with the option, the search times reports give include writing
//! the lines.
//!
//! With or without the option, `record` also gives each detection the
//! windows of its chain that the union counts (`confidence::Counted`, at
//! the profile's quota; brief 112), so that the union needs no file.
//!
//! A line names its query by `label`, the audio file the command searched
//! (set by the command around the search, on the thread that searches),
//! and lists the detections in the order the search returns them, which
//! is the order reports list them in. Searches on several threads write
//! whole lines in the order they take the file. One audio file searched against
//! several indexes (`shared`) gives lines with the same label, told apart
//! by their detections.

use std::cell::RefCell;
use std::fs::File;
use std::io::Write;
use std::path::Path;
use std::sync::{Mutex, OnceLock};

use gunfinger_core::confidence::Counted;
use gunfinger_core::index::{AssetId, IndexedAsset};
use gunfinger_core::invariant::ChainWindow;
use gunfinger_core::search::Detection;
use serde::Serialize;

static SINK: OnceLock<Mutex<Sink>> = OnceLock::new();

/// The file, and the first write that failed, after which nothing more is
/// written and the command fails (`finish`).
struct Sink {
    file: File,
    failed: Option<String>,
}

thread_local! {
    static LABEL: RefCell<Option<String>> = const { RefCell::new(None) };
}

/// Starts writing every invariant search's chains to `path`, a new file:
/// an existing one, which may be a report or an input, is refused. Fails
/// as well when a sink is already open.
pub fn open(path: &Path) -> Result<(), String> {
    let file = File::options()
        .write(true)
        .create_new(true)
        .open(path)
        .map_err(|error| format!("--chain-windows {}: {error}", path.display()))?;
    SINK.set(Mutex::new(Sink { file, failed: None }))
        .map_err(|_| String::from("--chain-windows is open already"))
}

/// Fails when a line could not be written, naming the file's error.
pub fn finish() -> Result<(), String> {
    match SINK.get() {
        Some(sink) => match &lock(sink).failed {
            Some(error) => Err(format!("--chain-windows: {error}")),
            None => Ok(()),
        },
        None => Ok(()),
    }
}

/// A sink whose holder panicked still holds whole lines.
fn lock(sink: &Mutex<Sink>) -> std::sync::MutexGuard<'_, Sink> {
    sink.lock()
        .unwrap_or_else(std::sync::PoisonError::into_inner)
}

/// Runs `search` with `label` naming the query in the lines it writes on
/// this thread.
pub fn labelled<T>(label: &Path, search: impl FnOnce() -> T) -> T {
    let previous = LABEL.with(|cell| cell.replace(Some(label.display().to_string())));
    let result = search();
    LABEL.with(|cell| *cell.borrow_mut() = previous);
    result
}

/// The label of the search running on this thread, when its command set
/// one.
pub fn label() -> Option<String> {
    LABEL.with(|cell| cell.borrow().clone())
}

#[derive(Serialize)]
struct Line<'a> {
    label: Option<String>,
    detections: Vec<Traced<'a>>,
}

#[derive(Serialize)]
struct Traced<'a> {
    asset: &'a str,
    hits: u32,
    windows: u32,
    start_seconds: f64,
    end_seconds: f64,
    speed: f64,
    /// Per line of the chain, in window order: the window, its hits, and
    /// query time of its first and last hit in seconds.
    lines: Vec<(u32, u32, f64, f64)>,
}

/// Writes one line for a search's `traced` detections, their assets named
/// by `assets` (the searched index's), when a sink is open; returns the
/// detections either way, each with its chain's windows counted at the
/// reference's `quota` (`Counted::of`).
pub fn record(
    assets: &[IndexedAsset],
    quota: usize,
    traced: Vec<(Detection, Vec<ChainWindow>)>,
) -> Vec<Detection> {
    if let Some(sink) = SINK.get() {
        let label = LABEL.with(|cell| cell.borrow().clone());
        let line = line_of(label, |asset| &assets[asset.0 as usize].path, &traced);
        let mut sink = lock(sink);
        if sink.failed.is_none() {
            let written = serde_json::to_string(&line)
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
    traced
        .into_iter()
        .map(|(mut detection, windows)| {
            let window_hits = windows.iter().map(|window| window.hits);
            detection.evidence.counted = Some(Counted::of(window_hits, quota));
            detection
        })
        .collect()
}

fn line_of<'a>(
    label: Option<String>,
    path: impl Fn(AssetId) -> &'a str,
    traced: &'a [(Detection, Vec<ChainWindow>)],
) -> Line<'a> {
    Line {
        label,
        detections: traced
            .iter()
            .map(|(detection, windows)| Traced {
                asset: path(detection.asset),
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
            .collect(),
    }
}

#[cfg(test)]
mod tests {
    use gunfinger_core::confidence::Evidence;
    use gunfinger_core::speed::{Playback, SpeedRatio};

    use super::*;

    fn detection(asset: u32, lines: &[(u32, u32)]) -> (Detection, Vec<ChainWindow>) {
        let windows: Vec<ChainWindow> = lines
            .iter()
            .map(|&(window, hits)| ChainWindow {
                window,
                hits,
                start_seconds: f64::from(window) * 10.0 + 1.0,
                end_seconds: f64::from(window) * 10.0 + 9.0,
                speed: 1.0,
                offset_seconds: 0.0,
                playback: Playback::Turntable,
            })
            .collect();
        let detection = Detection {
            asset: AssetId(asset),
            start_seconds: windows[0].start_seconds,
            end_seconds: windows[windows.len() - 1].end_seconds,
            track_start_seconds: 0.0,
            track_end_seconds: 0.0,
            speed: SpeedRatio(1.0),
            playback: Playback::Turntable,
            evidence: Evidence::new(lines.len() as u32, lines.iter().map(|line| line.1).sum()),
        };
        (detection, windows)
    }

    #[test]
    fn without_a_sink_the_detections_pass_with_their_windows_counted() {
        let traced = vec![detection(0, &[(0, 5), (1, 7)])];
        let mut expected: Vec<Detection> = traced
            .iter()
            .map(|(detection, _)| detection.clone())
            .collect();
        expected[0].evidence.counted = Some(Counted {
            windows: 1,
            hits: 7,
        });

        assert_eq!(record(&[], 24, traced), expected);
    }

    #[test]
    fn the_counted_windows_need_not_be_consecutive() {
        // Windows 2, 5 and 9 with hits, a gap of two windows between the
        // first two; window 7's 4 hits are short of a quarter of 20.
        let traced = vec![detection(0, &[(2, 15), (5, 15), (7, 4), (9, 14)])];

        let detections = record(&[], 20, traced);

        assert_eq!(
            detections[0].evidence.counted,
            Some(Counted {
                windows: 3,
                hits: 44
            })
        );
        assert_eq!(detections[0].evidence.windows, 4);
        assert_eq!(detections[0].evidence.hits, 48);
    }

    #[test]
    fn the_counted_windows_follow_the_quota() {
        let traced = || vec![detection(0, &[(0, 10), (1, 9), (2, 40)])];

        let quota_20 = record(&[], 20, traced());
        let quota_40 = record(&[], 40, traced());

        assert_eq!(quota_20[0].evidence.counted.map(|c| c.windows), Some(3));
        assert_eq!(
            quota_40[0].evidence.counted,
            Some(Counted {
                windows: 2,
                hits: 50
            })
        );
    }

    #[test]
    fn an_existing_file_is_never_overwritten() {
        let path = std::env::temp_dir().join(format!("gunfinger-chains-{}", std::process::id()));
        std::fs::write(&path, "a report").unwrap();

        let refused = open(&path);
        let kept = std::fs::read_to_string(&path).unwrap();
        std::fs::remove_file(&path).unwrap();

        assert!(refused.is_err());
        assert_eq!(kept, "a report");
    }

    #[test]
    fn a_label_holds_only_while_its_search_runs() {
        let inside = labelled(Path::new("q/001.wav"), || {
            LABEL.with(|cell| cell.borrow().clone())
        });

        assert_eq!(inside.as_deref(), Some("q/001.wav"));
        assert_eq!(LABEL.with(|cell| cell.borrow().clone()), None);
    }

    #[test]
    fn a_line_lists_each_detection_with_its_windows() {
        let traced = vec![detection(1, &[(2, 30), (3, 12), (5, 9)])];
        let line = line_of(Some(String::from("q.wav")), |_| "b.mp3", &traced);

        let text = serde_json::to_string(&line).unwrap();

        assert_eq!(
            text,
            r#"{"label":"q.wav","detections":[{"asset":"b.mp3","hits":51,"windows":3,"start_seconds":21.0,"end_seconds":59.0,"speed":1.0,"lines":[[2,30,21.0,29.0],[3,12,31.0,39.0],[5,9,51.0,59.0]]}]}"#
        );
    }
}
