//! `calibrate --engine invariant` (brief 91): the margin of the invariant
//! engine's evidence over its sweep and development-set reports, as
//! `calibrate` reports the ladder's, with the evidence counted by
//! `Pass::Invariant` and grouped by the windows a detection has hits in:
//! the invariant engine's rule needs both counts. Test-set reports are
//! never read.

use std::collections::BTreeMap;
use std::path::{Path, PathBuf};

use gunfinger_core::confidence::{Evidence, Pass, Rule};
use serde::Deserialize;

use crate::calibrate::{Calibration, Sample, describe, report_files};
use crate::files::read_json;
use crate::invariant::variant;
use crate::sweep::SweepReport;

/// The fields of an invariant scan report (`InvariantScan`) the margin
/// reads.
#[derive(Deserialize)]
struct ScanView {
    same_title: usize,
    tracks: Vec<TrackView>,
    #[serde(default)]
    left_out_tracks: Vec<String>,
    false_candidates: Vec<DetectedView>,
}

#[derive(Deserialize)]
struct TrackView {
    label: String,
    referenced: bool,
    strongest_candidate: Option<DetectedView>,
    #[serde(default)]
    strongest_credited: Option<DetectedView>,
}

#[derive(Deserialize)]
struct DetectedView {
    asset: String,
    start_seconds: f64,
    windows: u32,
    hits: u32,
}

fn evidence(windows: u32, hits: u32) -> Evidence {
    Evidence {
        windows,
        hits,
        pass: Pass::Invariant,
        counted: None,
        overlapping: None,
    }
}

const NO_EVIDENCE: Evidence = Evidence {
    windows: 0,
    hits: 0,
    pass: Pass::Invariant,
    counted: None,
    overlapping: None,
};

pub fn run(reports: &Path, development_set: &str, rule: Rule) -> Result<(), String> {
    let calibration = collect(
        &report_files(reports, "sweep-seed-")?,
        &report_files(reports, &format!("scan-{development_set}"))?,
    )?;
    calibration.print_rule(rule)?;
    calibration.print_possible_tier(rule);
    print_by_windows(&calibration);
    Ok(())
}

/// The evidence of these invariant sweep and scan reports.
fn collect(sweeps: &[PathBuf], scans: &[PathBuf]) -> Result<Calibration, String> {
    let mut calibration = Calibration {
        identifying: Vec::new(),
        false_candidates: Vec::new(),
        not_indexed: Vec::new(),
        same_title_credits: 0,
    };
    for path in sweeps {
        add_sweep(&mut calibration, &made_under_hits(path)?);
    }
    for path in scans {
        let name = path
            .file_name()
            .map(|name| name.to_string_lossy().into_owned())
            .unwrap_or_default();
        add_scan(&mut calibration, &name, &made_under_hits(path)?);
    }
    Ok(calibration)
}

/// The report at `path`, refused when the union levelled it: its levels,
/// and a scan's credited detections, follow another rule than the one in
/// hits this derives.
fn made_under_hits<T: serde::de::DeserializeOwned>(path: &Path) -> Result<T, String> {
    let report: serde_json::Value = read_json(path)?;
    if variant::made_under_union(&report) {
        return Err(format!(
            "{} was levelled by the union; calibrate reads reports made under a rule in hits",
            path.display()
        ));
    }
    serde_json::from_value(report).map_err(|error| format!("{}: {error}", path.display()))
}

/// As `Calibration::add_sweep`, with the invariant engine's evidence; a
/// query's identifying detection is its strongest confident right one, or
/// else its strongest right one, so that a stronger chain in fewer
/// windows does not hide a confident answer.
fn add_sweep(calibration: &mut Calibration, sweep: &SweepReport) {
    for query in &sweep.queries {
        let source = format!("sweep {} at {:+.2}%", query.asset, query.speed_percent);
        let mut best: Option<Sample> = None;
        for outcome in &query.detections {
            let sample = Sample {
                evidence: evidence(outcome.windows, outcome.hits),
                source: format!("{source}: {}", outcome.asset),
            };
            if query.held_out {
                calibration.not_indexed.push(Sample {
                    evidence: sample.evidence,
                    source: sample.source.clone(),
                });
            }
            if outcome.same_title && sample.evidence.is_confident() {
                calibration.same_title_credits += 1;
            }
            if !outcome.is_right() {
                calibration.false_candidates.push(sample);
            } else if best.as_ref().is_none_or(|best| {
                (sample.evidence.is_confident(), sample.evidence.hits)
                    > (best.evidence.is_confident(), best.evidence.hits)
            }) {
                best = Some(sample);
            }
        }
        if !query.held_out {
            calibration.identifying.push(best.unwrap_or(Sample {
                evidence: NO_EVIDENCE,
                source: format!("{source}: nothing found"),
            }));
        }
    }
}

/// As `Calibration::add_scan`: for each referenced track that was not left
/// out, its strongest confident detection, or else its strongest
/// detection; and every false candidate.
fn add_scan(calibration: &mut Calibration, name: &str, scan: &ScanView) {
    calibration.same_title_credits += scan.same_title;
    for track in &scan.tracks {
        if !track.referenced || scan.left_out_tracks.contains(&track.label) {
            continue;
        }
        calibration.identifying.push(Sample {
            evidence: track
                .strongest_credited
                .as_ref()
                .or(track.strongest_candidate.as_ref())
                .map_or(NO_EVIDENCE, |found| evidence(found.windows, found.hits)),
            source: format!("{name}: {}", track.label),
        });
    }
    for found in &scan.false_candidates {
        calibration.false_candidates.push(Sample {
            evidence: evidence(found.windows, found.hits),
            source: format!("{name}: {} at {:.0} s", found.asset, found.start_seconds),
        });
    }
}

/// The weakest identifying detection and the strongest false candidate
/// and detection on audio not in the index, at each count of windows.
#[derive(Default)]
struct Group<'a> {
    identifying: usize,
    weakest: Option<&'a Sample>,
    false_candidates: usize,
    strongest_false: Option<&'a Sample>,
    strongest_not_indexed: Option<&'a Sample>,
}

fn by_windows(calibration: &Calibration) -> BTreeMap<u32, Group<'_>> {
    let mut groups: BTreeMap<u32, Group> = BTreeMap::new();
    for sample in &calibration.identifying {
        let group = groups.entry(sample.evidence.windows).or_default();
        group.identifying += 1;
        if group
            .weakest
            .is_none_or(|weakest| sample.evidence.hits < weakest.evidence.hits)
        {
            group.weakest = Some(sample);
        }
    }
    let stronger = |sample: &Sample, than: Option<&Sample>| {
        than.is_none_or(|than| sample.evidence.hits > than.evidence.hits)
    };
    for sample in &calibration.false_candidates {
        let group = groups.entry(sample.evidence.windows).or_default();
        group.false_candidates += 1;
        if stronger(sample, group.strongest_false) {
            group.strongest_false = Some(sample);
        }
    }
    for sample in &calibration.not_indexed {
        let group = groups.entry(sample.evidence.windows).or_default();
        if stronger(sample, group.strongest_not_indexed) {
            group.strongest_not_indexed = Some(sample);
        }
    }
    groups
}

fn print_by_windows(calibration: &Calibration) {
    println!();
    println!("by the windows a detection has hits in:");
    for (windows, group) in by_windows(calibration) {
        let shown = |sample: Option<&Sample>| sample.map_or_else(|| String::from("-"), describe);
        println!(
            "{windows:>3} windows: {} identifying, weakest {}; {} false candidates, strongest {}; on audio not in the index, strongest {}",
            group.identifying,
            shown(group.weakest),
            group.false_candidates,
            shown(group.strongest_false),
            shown(group.strongest_not_indexed)
        );
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn sample(windows: u32, hits: u32, source: &str) -> Sample {
        Sample {
            evidence: evidence(windows, hits),
            source: source.to_owned(),
        }
    }

    #[test]
    fn a_scan_counts_each_referenced_track_not_left_out_and_every_false_candidate() {
        let scan: ScanView = serde_json::from_str(
            r#"{"same_title": 1, "left_out_tracks": ["B"],
                "tracks": [
                  {"label": "A", "referenced": true, "strongest_candidate": {"asset": "a.mp3", "start_seconds": 0.0, "windows": 9, "hits": 300}},
                  {"label": "B", "referenced": true, "strongest_candidate": null},
                  {"label": "C", "referenced": false, "strongest_candidate": null},
                  {"label": "D", "referenced": true, "strongest_candidate": null}],
                "false_candidates": [{"asset": "x.mp3", "start_seconds": 60.0, "windows": 2, "hits": 14}]}"#,
        )
        .unwrap();
        let mut calibration = collect(&[], &[]).unwrap();

        add_scan(&mut calibration, "scan", &scan);

        let identifying: Vec<(u32, u32, Pass)> = calibration
            .identifying
            .iter()
            .map(|sample| {
                (
                    sample.evidence.windows,
                    sample.evidence.hits,
                    sample.evidence.pass,
                )
            })
            .collect();
        assert_eq!(
            identifying,
            [(9, 300, Pass::Invariant), (0, 0, Pass::Invariant)]
        );
        assert_eq!(calibration.false_candidates[0].evidence.hits, 14);
        assert_eq!(calibration.same_title_credits, 1);
    }

    #[test]
    fn a_sweep_querys_confident_right_answer_identifies_it_before_a_stronger_one_in_fewer_windows()
    {
        let sweep: SweepReport = serde_json::from_str(
            r#"{"seed": 2026, "held_out_clusters": 0, "indexed_assets": 2, "per_speed": [],
                "queries": [{"asset": "a.mp3", "held_out": false, "start_seconds": 0.0, "speed_percent": 0.0,
                  "detections": [
                    {"asset": "a.mp3", "correct": true, "confident": false, "windows": 2, "hits": 400, "speed_percent": 0.0},
                    {"asset": "a.mp3", "correct": true, "confident": true, "windows": 3, "hits": 300, "speed_percent": 0.0}]}]}"#,
        )
        .unwrap();
        let mut calibration = collect(&[], &[]).unwrap();

        add_sweep(&mut calibration, &sweep);

        let identifying = &calibration.identifying[0].evidence;
        assert_eq!((identifying.windows, identifying.hits), (3, 300));
    }

    #[test]
    fn the_groups_keep_the_weakest_identifying_and_the_strongest_others_by_windows() {
        let calibration = Calibration {
            identifying: vec![sample(3, 47, "a"), sample(3, 90, "b"), sample(9, 600, "c")],
            false_candidates: vec![sample(2, 16, "x"), sample(2, 9, "y"), sample(3, 11, "z")],
            not_indexed: vec![sample(2, 12, "h")],
            same_title_credits: 0,
        };

        let groups = by_windows(&calibration);

        let hits = |sample: Option<&Sample>| sample.map(|sample| sample.evidence.hits);
        let rows: Vec<_> = groups
            .iter()
            .map(|(windows, group)| {
                (
                    *windows,
                    group.identifying,
                    hits(group.weakest),
                    group.false_candidates,
                    hits(group.strongest_false),
                    hits(group.strongest_not_indexed),
                )
            })
            .collect();
        assert_eq!(
            rows,
            [
                (2, 0, None, 2, Some(16), Some(12)),
                (3, 2, Some(47), 1, Some(11), None),
                (9, 1, Some(600), 0, None, None)
            ]
        );
    }
}
