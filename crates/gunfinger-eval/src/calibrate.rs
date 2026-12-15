//! The confidence margin: how far the evidence of correct detections lies
//! above the strongest false candidate, over the sweep and the development
//! set with its leave-outs; and where the possible tier's threshold lies
//! against the false candidates. Test-set reports are never read.
//!
//! Confidence is recomputed from the stored evidence with the current rule,
//! so reports written under an earlier rule can be re-examined. A
//! detection of a file judged to carry the truth's title (ADR 0022) is
//! right: never a false candidate, and counted apart. Calibrate reads
//! that judgment from the reports (the sweep's `same_title` flags, the
//! scans' scores), not from `docs/same-titles.txt`, so a report keeps the
//! judgments it was written with.

use std::fs;
use std::path::{Path, PathBuf};

use gunfinger_core::confidence::{Evidence, Rule};

use crate::files::read_json;
use crate::scan::ScanReport;
use crate::scoring::{Found, evidence};
use crate::sweep::SweepReport;

const NO_EVIDENCE: Evidence = Evidence::new(0, 0);

/// One detection's evidence and where it came from.
pub struct Sample {
    pub evidence: Evidence,
    pub source: String,
}

/// The evidence the thresholds are judged against, gathered from the sweep
/// and development reports in one directory.
pub struct Calibration {
    /// The strongest correct detection of each indexed sweep query and each
    /// referenced development track: the one that identifies it.
    pub identifying: Vec<Sample>,
    pub false_candidates: Vec<Sample>,
    /// Every detection on a held-out sweep excerpt: audio whose recording is
    /// not in the index at all.
    pub not_indexed: Vec<Sample>,
    /// Confident detections credited through a file judged to carry the
    /// truth's title, in the sweep and the scans.
    pub same_title_credits: usize,
}

/// `rule` is the one the reports' matcher applies.
pub fn run(reports: &Path, development_set: &str, rule: Rule) -> Result<(), String> {
    let calibration = Calibration::collect(reports, development_set)?;
    calibration.print_rule(rule)?;
    calibration.print_possible_tier(rule);
    Ok(())
}

impl Calibration {
    /// The evidence of every sweep report and every development scan report
    /// in `reports`, whatever its seed or leave-out.
    pub fn collect(reports: &Path, development_set: &str) -> Result<Calibration, String> {
        Calibration::from_files(
            &report_files(reports, "sweep-seed-")?,
            &report_files(reports, &format!("scan-{development_set}"))?,
        )
    }

    /// The evidence of these sweep and scan reports.
    pub fn from_files(sweeps: &[PathBuf], scans: &[PathBuf]) -> Result<Calibration, String> {
        let mut calibration = Calibration {
            identifying: Vec::new(),
            false_candidates: Vec::new(),
            not_indexed: Vec::new(),
            same_title_credits: 0,
        };
        for path in sweeps {
            calibration.add_sweep(&read_json(path)?);
        }
        for path in scans {
            let name = path
                .file_name()
                .map(|name| name.to_string_lossy().into_owned())
                .unwrap_or_default();
            calibration.add_scan(&name, &read_json(path)?);
        }
        Ok(calibration)
    }

    fn add_sweep(&mut self, sweep: &SweepReport) {
        for query in &sweep.queries {
            let source = format!("sweep {} at {:+.0}%", query.asset, query.speed_percent);
            let mut best: Option<Sample> = None;
            for outcome in &query.detections {
                let sample = Sample {
                    evidence: evidence(outcome.windows, outcome.hits, outcome.fitted),
                    source: format!("{source}: {}", outcome.asset),
                };
                if query.held_out {
                    self.not_indexed.push(Sample {
                        evidence: sample.evidence,
                        source: sample.source.clone(),
                    });
                }
                if outcome.same_title && sample.evidence.is_confident() {
                    self.same_title_credits += 1;
                }
                if !outcome.is_right() {
                    self.false_candidates.push(sample);
                } else if best
                    .as_ref()
                    .is_none_or(|best| sample.evidence.hits > best.evidence.hits)
                {
                    best = Some(sample);
                }
            }
            if !query.held_out {
                self.identifying.push(best.unwrap_or(Sample {
                    evidence: NO_EVIDENCE,
                    source: format!("{source}: nothing found"),
                }));
            }
        }
    }

    fn add_scan(&mut self, name: &str, scan: &ScanReport) {
        self.same_title_credits += scan.score.same_title;
        for track in &scan.score.tracks {
            let left_out = scan.left_out_tracks.contains(&track.label);
            if !track.referenced || left_out {
                continue;
            }
            self.identifying.push(Sample {
                evidence: track
                    .strongest_candidate
                    .as_ref()
                    .map_or(NO_EVIDENCE, Found::evidence),
                source: format!("{name}: {}", track.label),
            });
        }
        for found in &scan.score.false_candidates {
            self.false_candidates.push(Sample {
                evidence: found.evidence(),
                source: format!("{name}: {} at {:.0} s", found.asset, found.start_seconds),
            });
        }
    }

    pub fn weakest_identifying(&self) -> Option<&Sample> {
        self.identifying
            .iter()
            .min_by_key(|sample| sample.evidence.hits)
    }

    pub fn strongest_false(&self) -> Option<&Sample> {
        strongest(&self.false_candidates)
    }

    pub fn strongest_not_indexed(&self) -> Option<&Sample> {
        strongest(&self.not_indexed)
    }

    /// Identifying detections the confident rule rejects.
    pub fn missed(&self) -> usize {
        self.identifying
            .iter()
            .filter(|sample| !sample.evidence.is_confident())
            .count()
    }

    /// False candidates the confident rule accepts.
    pub fn accepted_false(&self) -> usize {
        self.false_candidates
            .iter()
            .filter(|sample| sample.evidence.is_confident())
            .count()
    }

    /// False candidates at half the possible threshold or more, strongest
    /// first.
    pub fn near_possible(&self, rule: Rule) -> Vec<&Sample> {
        let mut strong: Vec<&Sample> = self
            .false_candidates
            .iter()
            .filter(|sample| sample.evidence.hits >= rule.min_possible_hits / 2)
            .collect();
        strong.sort_by_key(|sample| std::cmp::Reverse(sample.evidence.hits));
        strong
    }

    pub(crate) fn print_rule(&self, rule: Rule) -> Result<(), String> {
        let weakest = self
            .weakest_identifying()
            .ok_or("no sweep or development reports")?;
        let strongest = self.strongest_false().ok_or("no false candidates")?;
        println!(
            "rule: hits >= {} and windows >= {}",
            rule.min_hits, rule.min_windows
        );
        println!(
            "identifying detections: {} ({} below the rule)",
            self.identifying.len(),
            self.missed()
        );
        println!(
            "false candidates: {} ({} accepted by the rule)",
            self.false_candidates.len(),
            self.accepted_false()
        );
        println!(
            "same-title credits: {} (right, counted apart; ADR 0022)",
            self.same_title_credits
        );
        println!("weakest identifying: {}", describe(weakest));
        println!("strongest false:     {}", describe(strongest));
        println!(
            "margin: {:.2}x in hits; the threshold is {:.2}x the strongest false and {:.2}x below the weakest identifying",
            f64::from(weakest.evidence.hits) / f64::from(strongest.evidence.hits),
            f64::from(rule.min_hits) / f64::from(strongest.evidence.hits),
            f64::from(weakest.evidence.hits) / f64::from(rule.min_hits)
        );
        Ok(())
    }

    /// The possible tier (ADR 0006) claims "this recording, or one sharing
    /// material with it". Its rule: the threshold is at least twice every
    /// false candidate that is not a remix or version of the played
    /// recording. The harness cannot tell a remix from an unrelated record,
    /// so it lists every false candidate at half the threshold or more for a
    /// person to check.
    pub(crate) fn print_possible_tier(&self, rule: Rule) {
        let possible = rule.min_possible_hits;
        println!();
        println!("possible tier: hits >= {possible}");
        if let Some(strongest) = self.strongest_not_indexed() {
            println!(
                "strongest on audio not in the index: {}; the threshold is {:.2}x that",
                describe(strongest),
                f64::from(possible) / f64::from(strongest.evidence.hits)
            );
        }
        let half = possible / 2;
        let near = self.near_possible(rule);
        let shown = near
            .iter()
            .filter(|sample| sample.evidence.hits >= possible)
            .count();
        println!(
            "false candidates at {half} hits or more: {} ({shown} shown as possible); each must be a remix or version of the played recording",
            near.len()
        );
        for sample in near {
            println!("  {}", describe(sample));
        }
        if let Some(strongest) = self
            .false_candidates
            .iter()
            .filter(|sample| sample.evidence.hits < half)
            .max_by_key(|sample| sample.evidence.hits)
        {
            println!(
                "strongest false candidate under {half} hits: {}",
                describe(strongest)
            );
        }
    }
}

fn strongest(samples: &[Sample]) -> Option<&Sample> {
    samples.iter().max_by_key(|sample| sample.evidence.hits)
}

pub fn describe(sample: &Sample) -> String {
    format!(
        "{} hits, {} windows ({})",
        sample.evidence.hits, sample.evidence.windows, sample.source
    )
}

pub(crate) fn report_files(dir: &Path, prefix: &str) -> Result<Vec<PathBuf>, String> {
    let entries =
        fs::read_dir(dir).map_err(|error| format!("cannot read {}: {error}", dir.display()))?;
    let mut paths: Vec<PathBuf> = entries
        .filter_map(Result::ok)
        .map(|entry| entry.path())
        .filter(|path| {
            path.file_name()
                .and_then(|name| name.to_str())
                .is_some_and(|name| name.starts_with(prefix) && name.ends_with(".json"))
        })
        .collect();
    paths.sort();
    Ok(paths)
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::sweep::{Outcome, Query};

    fn outcome(asset: &str, correct: bool, same_title: bool, hits: u32) -> Outcome {
        Outcome {
            asset: asset.to_owned(),
            correct,
            same_title,
            confident: hits >= 240,
            windows: 10,
            hits,
            speed_percent: 0.0,
            fitted: true,
            partner: false,
            verified: None,
            rarity: None,
            counted: None,
            placed: None,
        }
    }

    #[test]
    fn a_same_title_detection_is_no_false_candidate() {
        let sweep = SweepReport {
            seed: 1,
            held_out_clusters: 0,
            indexed_assets: 3,
            per_speed: Vec::new(),
            queries: vec![Query {
                asset: "own.mp3".to_owned(),
                held_out: false,
                start_seconds: 0.0,
                speed_percent: 0.0,
                detections: vec![
                    outcome("version.opus", false, true, 300),
                    outcome("own.mp3", true, false, 280),
                    outcome("other.opus", false, false, 50),
                ],
                candidates: None,
            }],
            set_aside: None,
            set_aside_like: None,
        };
        let mut calibration = Calibration {
            identifying: Vec::new(),
            false_candidates: Vec::new(),
            not_indexed: Vec::new(),
            same_title_credits: 0,
        };

        calibration.add_sweep(&sweep);

        assert_eq!(calibration.same_title_credits, 1);
        assert_eq!(calibration.false_candidates.len(), 1);
        assert_eq!(calibration.strongest_false().unwrap().evidence.hits, 50);
        assert_eq!(calibration.identifying[0].evidence.hits, 300);
    }
}
