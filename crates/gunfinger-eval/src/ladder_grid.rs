//! A second grid of windows for the ladder (brief 129): with
//! `--ladder-second-grid PATH`, `invariant-nas panel --ladder-index`
//! (and `invariant-nas pieces --ladder-index` and `shared` with the
//! ladder, brief 134, and `grid`, brief 142) searches each render a second time with `LEAD_SECONDS` of silence in
//! front, so that its 10 s windows fall 5 s earlier on the music, as the
//! invariant engine's second grid does (`break_lines::SECOND_GRID_SECONDS`).
//! Both searches are `Matching::search` under the ladder's own rule. One
//! JSON line per render goes to PATH: the first grid's detections and the
//! second grid's, each with its level and its query span, the second
//! grid's span moved back by the lead so that both are in the render's
//! time. Reports and detections do not change: they are the first grid's.
//! The search times reports give include the second search.
//!
//! `--ladder-grid-shifted` (brief 136) makes the second grid the one
//! `identify --shifted-windows` searched until session 156 removed it
//! (ADR 0027, `Grid::Second`): the same samples searched again with the
//! windows shifted by half a window, no silence and no lead, and merged
//! with the first grid as that option merged them
//! (`search::merged_grids`); experiments 0781 and 0831-0833 ran it. Its
//! lines record `lead_seconds` 0 and `shifted: true`, and `second` holds
//! only the detections the merge adds, so that the first grid's confident
//! files and `second`'s are those of that option (the first-grid
//! detections the merge replaces are never confident). Spans are in the render's time as searched. It takes no
//! search over the gaps (`--gap-rungs`, `--gap-key-lock`).
//!
//! `--ladder-grid-lead SECONDS` sets another lead; a lead of a whole
//! window (10 s) puts the windows back where the first grid has them, a
//! control for the silence (on rungs other than 1 the frame phase can
//! still differ, as the lead is resampled).
//!
//! `--scan-lead SECONDS` gives the ladder's `scan` of a set the same lead:
//! the mix is searched after the silence, and every detection is moved
//! back by the lead before plays are grouped and scored, so the report is
//! in the mix's time. Run it in a scratch work directory: its report has
//! the usual name.

use std::fs::File;
use std::io::Write;
use std::path::Path;
use std::sync::{Mutex, OnceLock};

use gunfinger_core::confidence::Confidence;
use gunfinger_core::index::Index;
use gunfinger_core::profile::Profile;
use gunfinger_core::search::{Detection, merged_grids};
use gunfinger_core::speed::Rung;
use serde::Serialize;

use crate::matching::Matching;
use crate::stereo::QueryAudio;

/// The second grid's lead of silence: half a window. Spans are moved
/// back by the lead as padded, a whole number of samples (`lead_samples`).
pub const LEAD_SECONDS: f64 = 5.0;

static SINK: OnceLock<Mutex<Sink>> = OnceLock::new();

struct Sink {
    file: File,
    lead_seconds: f64,
    shifted: bool,
    failed: Option<String>,
}

/// Starts searching every ladder query a second time, after
/// `lead_seconds` of silence (or, when `shifted`, with the product's
/// shifted windows and no lead), and writing both searches' detections to
/// `path`, a new file.
pub fn open(path: &Path, lead_seconds: f64, shifted: bool) -> Result<(), String> {
    if !(lead_seconds > 0.0 && lead_seconds <= 10.0) {
        return Err(format!(
            "--ladder-grid-lead {lead_seconds}: give a lead above 0 and at most 10 s"
        ));
    }
    let file = File::options()
        .write(true)
        .create_new(true)
        .open(path)
        .map_err(|error| format!("--ladder-second-grid {}: {error}", path.display()))?;
    SINK.set(Mutex::new(Sink {
        file,
        lead_seconds,
        shifted,
        failed: None,
    }))
    .map_err(|_| String::from("--ladder-second-grid is open already"))
}

/// Whether `open` started a second grid in this run.
pub fn recording() -> bool {
    SINK.get().is_some()
}

/// Fails when a line could not be written, naming the file's error.
pub fn finish() -> Result<(), String> {
    match SINK.get() {
        Some(sink) => match &lock(sink).failed {
            Some(error) => Err(format!("--ladder-second-grid: {error}")),
            None => Ok(()),
        },
        None => Ok(()),
    }
}

fn lock(sink: &Mutex<Sink>) -> std::sync::MutexGuard<'_, Sink> {
    sink.lock()
        .unwrap_or_else(std::sync::PoisonError::into_inner)
}

static SCAN_LEAD: OnceLock<f64> = OnceLock::new();

/// Gives every `scan` of this run a lead of `seconds` of silence.
pub fn lead_scans(seconds: f64) -> Result<(), String> {
    if !(seconds > 0.0 && seconds <= 10.0) {
        return Err(format!(
            "--scan-lead {seconds}: give a lead above 0 and at most 10 s"
        ));
    }
    SCAN_LEAD
        .set(seconds)
        .map_err(|_| String::from("--scan-lead is set already"))
}

/// A scan's audio after the lead `lead_scans` set, with the lead in
/// seconds as padded (`None` without one).
pub fn led_scan(audio: QueryAudio, sample_rate: u32) -> Result<(QueryAudio, Option<f64>), String> {
    let Some(&seconds) = SCAN_LEAD.get() else {
        return Ok((audio, None));
    };
    let lead = lead_samples(seconds, sample_rate);
    match audio {
        QueryAudio::Mono(samples) => Ok((
            QueryAudio::Mono(led(&samples, lead)),
            Some(lead as f64 / f64::from(sample_rate)),
        )),
        QueryAudio::PowerSum(_) => {
            Err(String::from("--scan-lead takes the downmix front end only"))
        }
    }
}

/// The detections of a led scan in the mix's time.
pub fn moved_back(detections: &mut [Detection], lead_seconds: f64) {
    for detection in detections {
        detection.start_seconds -= lead_seconds;
        detection.end_seconds -= lead_seconds;
    }
}

/// A lead of `seconds` in whole samples at `sample_rate`.
pub fn lead_samples(seconds: f64, sample_rate: u32) -> usize {
    (seconds * f64::from(sample_rate)).round() as usize
}

/// `samples` after `lead` samples of silence.
pub fn led(samples: &[f32], lead: usize) -> Vec<f32> {
    let mut out = vec![0.0; lead + samples.len()];
    out[lead..].copy_from_slice(samples);
    out
}

/// `first`, the detections of the first grid (`ladder_lines::search`'s);
/// when a sink is open, also searches `samples` after the lead of silence
/// and writes both searches' detections under `label`.
pub fn record(
    matching: &Matching,
    index: &Index,
    samples: &[f32],
    profile: &Profile,
    ladder: &[Rung],
    label: &str,
    first: Vec<Detection>,
) -> Vec<Detection> {
    let Some(sink) = SINK.get() else {
        return first;
    };
    let (lead_seconds, shifted) = {
        let sink = lock(sink);
        (sink.lead_seconds, sink.shifted)
    };
    let (second, lead_seconds) = if shifted {
        if matching.gap_rungs > 0 || matching.gap_key_lock {
            let mut sink = lock(sink);
            sink.failed.get_or_insert_with(|| {
                String::from("--ladder-grid-shifted takes no search over the gaps")
            });
            return first;
        }
        let second = matching.search_on_second_grid(index, samples, profile, ladder, 1);
        let added = merged_grids(first.clone(), second)
            .into_iter()
            .filter(|detection| !first.contains(detection))
            .collect();
        (added, 0.0)
    } else {
        let lead = lead_samples(lead_seconds, profile.sample_rate);
        let padded = led(samples, lead);
        (
            matching.search(index, &padded, profile, ladder, 1),
            lead as f64 / f64::from(profile.sample_rate),
        )
    };
    let assets: Vec<&str> = index
        .assets()
        .iter()
        .map(|asset| asset.path.as_str())
        .collect();
    let record = Record {
        label,
        lead_seconds,
        shifted,
        first: first
            .iter()
            .map(|detection| Spanned::of(&assets, detection, 0.0))
            .collect(),
        second: second
            .iter()
            .map(|detection| Spanned::of(&assets, detection, lead_seconds))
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
    first
}

#[derive(Serialize)]
struct Record<'a> {
    label: &'a str,
    lead_seconds: f64,
    #[serde(skip_serializing_if = "std::ops::Not::not")]
    shifted: bool,
    first: Vec<Spanned<'a>>,
    second: Vec<Spanned<'a>>,
}

/// A detection as written: its file, evidence and level, its query span
/// in the render's time, and its speed.
#[derive(Serialize)]
struct Spanned<'a> {
    asset: &'a str,
    hits: u32,
    windows: u32,
    confident: bool,
    possible: bool,
    start_seconds: f64,
    end_seconds: f64,
    speed: f64,
}

impl<'a> Spanned<'a> {
    fn of(assets: &[&'a str], detection: &Detection, lead_seconds: f64) -> Spanned<'a> {
        let level = detection.evidence.confidence();
        Spanned {
            asset: assets[detection.asset.0 as usize],
            hits: detection.evidence.hits,
            windows: detection.evidence.windows,
            confident: level == Confidence::Confident,
            possible: level == Confidence::Possible,
            start_seconds: detection.start_seconds - lead_seconds,
            end_seconds: detection.end_seconds - lead_seconds,
            speed: detection.speed.0,
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn the_lead_is_silence_before_the_same_samples() {
        let samples = [0.5_f32, -0.25, 1.0];

        let padded = led(&samples, lead_samples(0.5, 4));

        assert_eq!(padded, [0.0, 0.0, 0.5, -0.25, 1.0]);
    }

    #[test]
    fn a_led_scan_moves_its_detections_back_by_the_lead() {
        use gunfinger_core::confidence::{Evidence, Pass};
        use gunfinger_core::index::AssetId;
        use gunfinger_core::speed::{Playback, SpeedRatio};
        let mut detections = [Detection {
            asset: AssetId(0),
            start_seconds: 12.5,
            end_seconds: 40.0,
            track_start_seconds: 3.0,
            track_end_seconds: 30.0,
            speed: SpeedRatio(1.0),
            playback: Playback::Turntable,
            evidence: Evidence {
                windows: 3,
                hits: 300,
                pass: Pass::Fitted,
                counted: None,
                overlapping: None,
            },
        }];

        moved_back(&mut detections, 5.0);

        let d = &detections[0];
        assert_eq!((d.start_seconds, d.end_seconds), (7.5, 35.0));
        assert_eq!((d.track_start_seconds, d.track_end_seconds), (3.0, 30.0));
    }

    #[test]
    fn a_lead_outside_one_window_is_refused() {
        let dir = std::env::temp_dir();
        assert!(open(&dir.join("never-written.jsonl"), 0.0, false).is_err());
        assert!(open(&dir.join("never-written.jsonl"), 10.5, false).is_err());
    }
}
