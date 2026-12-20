//! Scoring the detections of a set against its manifest.
//!
//! A referenced track is identified when a confident detection of one of its
//! references, or of an asset in the same duplicate cluster, overlaps its
//! window: from `TOLERANCE` before its start to `TOLERANCE` after the next
//! track's start. A file judged to carry a reference's title
//! (`docs/same-titles.txt`, ADR 0022) is accepted too, and its credits are
//! counted apart. Every other confident detection is a wrong
//! identification, including any in a slot marked absent.
//!
//! Possible plays are scored separately and never change the identified and
//! wrong counts (ADR 0006): a referenced track that is not identified but has
//! a play of an accepted asset in its window was found as possible, and a
//! possible play that matches no track is a false alarm of that tier.

use std::collections::BTreeSet;
use std::fmt;

use gunfinger_core::confidence::{
    Confidence, Counted, Evidence, InvariantRule, Overlapping, Pass, WindowRule, invariant_rule,
};
use serde::{Deserialize, Serialize};

use crate::clusters::Clusters;
use crate::invariant::variant::UNION;
use crate::manifest::{Set, Track};
use crate::positions::Placed;
use crate::titles::SameTitles;
use crate::verifier::Verification;

/// A detection's confidence as the harness's reports write it; `none`
/// where no detection matched a play.
#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Serialize, Deserialize)]
#[serde(rename_all = "lowercase")]
pub enum Level {
    None,
    Weak,
    Possible,
    Confident,
}

impl From<Confidence> for Level {
    fn from(confidence: Confidence) -> Level {
        match confidence {
            Confidence::Weak => Level::Weak,
            Confidence::Possible => Level::Possible,
            Confidence::Confident => Level::Confident,
        }
    }
}

impl fmt::Display for Level {
    fn fmt(&self, formatter: &mut fmt::Formatter) -> fmt::Result {
        formatter.pad(match self {
            Level::None => "none",
            Level::Weak => "weak",
            Level::Possible => "possible",
            Level::Confident => "confident",
        })
    }
}

/// Manifest start times are approximate and neighbouring tracks overlap.
pub const TOLERANCE_SECONDS: f64 = 90.0;

/// A detection as the scorer sees it.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct Found {
    pub asset: String,
    pub start_seconds: f64,
    pub end_seconds: f64,
    pub speed: f64,
    pub windows: u32,
    pub hits: u32,
    pub confident: bool,
    /// Counted by the second pass (`Pass::Fitted`).
    #[serde(default, skip_serializing_if = "std::ops::Not::not")]
    pub fitted: bool,
    /// The peak verifier's measures, with `--verify`.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub verified: Option<Verification>,
    /// Under the union, the invariant engine's counted windows
    /// (`counted_record`).
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub counted: Option<CountedWindows>,
    /// Where the detection lies in the query and the file, with
    /// `--positions`.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub placed: Option<Placed>,
    /// With `--overlapping-windows`, the windows of 10 s starting every
    /// 5 s that the second pass counted, which level the evidence (ADR
    /// 0028).
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub overlapping: Option<OverlappingWindows>,
}

impl Found {
    pub fn evidence(&self) -> Evidence {
        with_overlapping(
            evidence(self.windows, self.hits, self.fitted),
            self.overlapping.as_ref(),
        )
    }
}

/// `confidence::Overlapping` as reports store it.
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct OverlappingWindows {
    /// Both grids together, a hit counted once.
    pub windows: u32,
    pub hits: u32,
    /// The grid starting 5 s later alone (absent from reports of
    /// `--overlapping-windows`, which preceded `--window-rule`).
    #[serde(default)]
    pub shifted_windows: u32,
    #[serde(default)]
    pub shifted_hits: u32,
    /// The rule that levels them (`WindowRule::name`); reports of
    /// `--overlapping-windows` have none, and their rule was V3 at 200.
    #[serde(default = "first_window_rule")]
    pub rule: String,
}

fn first_window_rule() -> String {
    WindowRule::OVERLAPPING_MATCHED.name()
}

impl From<Overlapping> for OverlappingWindows {
    fn from(overlapping: Overlapping) -> OverlappingWindows {
        OverlappingWindows {
            windows: overlapping.windows,
            hits: overlapping.hits,
            shifted_windows: overlapping.shifted_windows,
            shifted_hits: overlapping.shifted_hits,
            rule: overlapping.rule.name(),
        }
    }
}

impl From<&OverlappingWindows> for Overlapping {
    /// Panics on a rule this build does not know: its reports name only
    /// rules it has.
    fn from(record: &OverlappingWindows) -> Overlapping {
        Overlapping {
            rule: WindowRule::from_name(&record.rule).unwrap_or_else(|| {
                panic!("a report names the unknown window rule {}", record.rule)
            }),
            windows: record.windows,
            hits: record.hits,
            shifted_windows: record.shifted_windows,
            shifted_hits: record.shifted_hits,
        }
    }
}

/// `evidence` with the overlapping windows a report stored for it.
pub fn with_overlapping(evidence: Evidence, overlapping: Option<&OverlappingWindows>) -> Evidence {
    Evidence {
        overlapping: overlapping.map(Overlapping::from),
        ..evidence
    }
}

/// The overlapping windows of `evidence` as reports store them.
pub fn overlapping_record(evidence: &Evidence) -> Option<OverlappingWindows> {
    evidence.overlapping.map(OverlappingWindows::from)
}

/// Evidence as reports store it: the counts, and whether the second pass
/// counted them.
pub fn evidence(windows: u32, hits: u32, fitted: bool) -> Evidence {
    Evidence {
        windows,
        hits,
        pass: if fitted { Pass::Fitted } else { Pass::Ladder },
        counted: None,
        overlapping: None,
    }
}

/// Evidence as reports that may hold the invariant engine's detections
/// store it (brief 91): its own pass, with the windows the union counts
/// when the report records them, when `invariant`; otherwise `evidence`.
pub fn stored_evidence(
    windows: u32,
    hits: u32,
    fitted: bool,
    invariant: bool,
    counted: Option<CountedWindows>,
) -> Evidence {
    if invariant {
        Evidence {
            windows,
            hits,
            pass: Pass::Invariant,
            counted: counted.map(Counted::from),
            overlapping: None,
        }
    } else {
        evidence(windows, hits, fitted)
    }
}

/// The windows of an invariant detection's chain that the union counts
/// (`confidence::Counted`), as reports record them beside the detection's
/// `hits` (its total) and `windows` (the windows with hits): how many,
/// and their hits (brief 112).
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
pub struct CountedWindows {
    pub windows: u32,
    pub hits: u32,
}

impl From<CountedWindows> for Counted {
    fn from(record: CountedWindows) -> Counted {
        Counted {
            windows: record.windows,
            hits: record.hits,
        }
    }
}

/// What a report records of `evidence`'s counted windows: only under the
/// union (`InvariantRule::Union`), so that a report under any other rule
/// keeps the bytes it had before the union existed.
pub fn counted_record(evidence: &Evidence) -> Option<CountedWindows> {
    recorded_under(invariant_rule(), evidence)
}

fn recorded_under(rule: InvariantRule, evidence: &Evidence) -> Option<CountedWindows> {
    match rule {
        InvariantRule::Union(_) => evidence.counted.map(|counted| CountedWindows {
            windows: counted.windows,
            hits: counted.hits,
        }),
        InvariantRule::Hits(_) => None,
    }
}

/// Fails when `rule`, the rule a saved report's detections are levelled
/// by, is the union and a detection of `asset` that the invariant engine
/// counted (`invariant`) records no counted windows: such a detection is
/// never levelled as if the counted clause had passed or failed.
pub fn check_counted(
    rule: InvariantRule,
    invariant: bool,
    counted: Option<CountedWindows>,
    asset: &str,
) -> Result<(), String> {
    match (rule, invariant, counted) {
        (InvariantRule::Union(_), true, None) => Err(format!(
            "a detection of {asset} records no counted windows, which the union (--invariant-rule {UNION}) needs: rerun the report under it"
        )),
        _ => Ok(()),
    }
}

/// A play (`gunfinger_core::plays`) as the scorer sees it.
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct FoundPlay {
    pub asset: String,
    pub start_seconds: f64,
    pub end_seconds: f64,
    pub segments: Vec<Found>,
}

impl FoundPlay {
    /// Recomputed from the segments' evidence with the current thresholds,
    /// so a stored report can be re-examined under a changed rule.
    pub fn confidence(&self) -> Confidence {
        self.segments
            .iter()
            .map(|segment| segment.evidence().confidence())
            .max()
            .unwrap_or(Confidence::Weak)
    }

    pub fn hits(&self) -> u32 {
        self.segments.iter().map(|segment| segment.hits).sum()
    }
}

#[derive(Debug, Serialize, Deserialize)]
pub struct Score {
    pub referenced: usize,
    pub identified: usize,
    pub wrong: usize,
    /// Confident detections credited to a track through a file judged to
    /// carry its title: right, and counted apart.
    #[serde(default, skip_serializing_if = "crate::titles::no_credits")]
    pub same_title: usize,
    /// Referenced tracks not identified but found as possible.
    pub possible: usize,
    pub tracks: Vec<TrackScore>,
    /// Confident detections credited to no track.
    pub wrong_identifications: Vec<Found>,
    /// The strongest detections, confident or not, that match no track: the
    /// measured null of this scan.
    pub false_candidates: Vec<Found>,
    /// Possible plays that match no track.
    pub unmatched_possible: Vec<FoundPlay>,
}

/// False candidates kept in a score.
const FALSE_CANDIDATES_KEPT: usize = 10;

#[derive(Debug, Serialize, Deserialize)]
pub struct TrackScore {
    pub label: String,
    pub start_seconds: f64,
    pub referenced: bool,
    pub identified: bool,
    /// Not identified, but a confident or possible play of an accepted asset
    /// overlaps the window.
    pub possible: bool,
    /// Confident detections that identify this track.
    pub credited: Vec<Found>,
    /// Credited detections of an asset that is not itself a reference but
    /// shares a duplicate cluster with one: listed to confirm manually.
    pub credited_through_cluster: Vec<String>,
    /// Credited detections of an asset outside the references' clusters
    /// that is judged to carry their title.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub credited_through_title: Vec<String>,
    /// The strongest detection of a reference, a cluster member or a file
    /// judged to carry their title inside the window, confident or not: the
    /// evidence for a miss.
    pub strongest_candidate: Option<Found>,
}

/// A track's window of the mix and the assets that may be credited to it.
struct Slot<'a> {
    track: &'a Track,
    start_seconds: f64,
    end_seconds: f64,
    /// The references' clusters.
    accepted: BTreeSet<String>,
    /// The files judged to carry their title, outside those clusters.
    by_title: BTreeSet<String>,
}

impl Slot<'_> {
    fn covers(&self, asset: &str, start_seconds: f64, end_seconds: f64) -> bool {
        self.covers_recording(asset, start_seconds, end_seconds)
            || self.covers_title(asset, start_seconds, end_seconds)
    }

    fn covers_recording(&self, asset: &str, start_seconds: f64, end_seconds: f64) -> bool {
        self.overlaps(start_seconds, end_seconds) && self.accepted.contains(asset)
    }

    fn covers_title(&self, asset: &str, start_seconds: f64, end_seconds: f64) -> bool {
        self.overlaps(start_seconds, end_seconds) && self.by_title.contains(asset)
    }

    fn overlaps(&self, start_seconds: f64, end_seconds: f64) -> bool {
        start_seconds < self.end_seconds && self.start_seconds < end_seconds
    }
}

fn slots<'a>(
    set: &'a Set,
    duration_seconds: f64,
    clusters: &Clusters,
    titles: &SameTitles,
) -> Vec<Slot<'a>> {
    set.tracks
        .iter()
        .enumerate()
        .map(|(position, track)| {
            let next_start = set
                .tracks
                .get(position + 1)
                .map_or(duration_seconds, |next| next.start.as_secs_f64());
            let accepted: BTreeSet<String> = track
                .references
                .iter()
                .flat_map(|reference| clusters.cluster_of(reference))
                .collect();
            Slot {
                track,
                start_seconds: track.start.as_secs_f64() - TOLERANCE_SECONDS,
                end_seconds: next_start + TOLERANCE_SECONDS,
                by_title: titles.credited(clusters, &accepted),
                accepted,
            }
        })
        .collect()
}

pub fn score(
    set: &Set,
    duration_seconds: f64,
    found: &[Found],
    plays: &[FoundPlay],
    clusters: &Clusters,
    titles: &SameTitles,
) -> Score {
    let slots = slots(set, duration_seconds, clusters, titles);
    let tracks: Vec<TrackScore> = slots
        .iter()
        .map(|slot| score_track(slot, found, plays))
        .collect();

    let unmatched = unmatched_in(&slots, found);
    let wrong_identifications: Vec<Found> = unmatched
        .iter()
        .filter(|detection| detection.confident)
        .map(|detection| (*detection).clone())
        .collect();
    let unmatched_possible = plays
        .iter()
        .filter(|play| {
            play.confidence() == Confidence::Possible
                && !slots
                    .iter()
                    .any(|slot| slot.covers(&play.asset, play.start_seconds, play.end_seconds))
        })
        .cloned()
        .collect();

    Score {
        referenced: tracks.iter().filter(|track| track.referenced).count(),
        identified: tracks.iter().filter(|track| track.identified).count(),
        wrong: wrong_identifications.len(),
        same_title: found
            .iter()
            .filter(|detection| {
                detection.confident && credited_through_title_only(&slots, detection)
            })
            .count(),
        possible: tracks.iter().filter(|track| track.possible).count(),
        tracks,
        wrong_identifications,
        false_candidates: unmatched
            .into_iter()
            .take(FALSE_CANDIDATES_KEPT)
            .cloned()
            .collect(),
        unmatched_possible,
    }
}

/// Every detection that no track's window holds, strongest first: all of
/// `score`'s false candidates, of which its report keeps ten.
pub fn unmatched(
    set: &Set,
    duration_seconds: f64,
    found: &[Found],
    clusters: &Clusters,
    titles: &SameTitles,
) -> Vec<Found> {
    let slots = slots(set, duration_seconds, clusters, titles);
    unmatched_in(&slots, found).into_iter().cloned().collect()
}

fn unmatched_in<'f>(slots: &[Slot], found: &'f [Found]) -> Vec<&'f Found> {
    let mut unmatched: Vec<&Found> = found
        .iter()
        .filter(|detection| {
            !slots.iter().any(|slot| {
                slot.covers(
                    &detection.asset,
                    detection.start_seconds,
                    detection.end_seconds,
                )
            })
        })
        .collect();
    unmatched.sort_by_key(|detection| std::cmp::Reverse(detection.hits));
    unmatched
}

/// Whether a detection is credited to some track only through a file
/// judged to carry its title, so that each such detection counts once.
fn credited_through_title_only(slots: &[Slot], detection: &Found) -> bool {
    let Found {
        asset,
        start_seconds,
        end_seconds,
        ..
    } = detection;
    !slots
        .iter()
        .any(|slot| slot.covers_recording(asset, *start_seconds, *end_seconds))
        && slots
            .iter()
            .any(|slot| slot.covers_title(asset, *start_seconds, *end_seconds))
}

fn score_track(slot: &Slot, found: &[Found], plays: &[FoundPlay]) -> TrackScore {
    let track = slot.track;
    let in_slot: Vec<&Found> = found
        .iter()
        .filter(|detection| {
            slot.covers(
                &detection.asset,
                detection.start_seconds,
                detection.end_seconds,
            )
        })
        .collect();
    let credited: Vec<Found> = in_slot
        .iter()
        .filter(|detection| detection.confident)
        .map(|detection| (*detection).clone())
        .collect();
    let through_cluster: BTreeSet<String> = credited
        .iter()
        .filter(|detection| !track.references.contains(&detection.asset))
        .filter(|detection| slot.accepted.contains(&detection.asset))
        .map(|detection| detection.asset.clone())
        .collect();
    let through_title: BTreeSet<String> = credited
        .iter()
        .filter(|detection| !slot.accepted.contains(&detection.asset))
        .map(|detection| detection.asset.clone())
        .collect();
    let mut strongest_candidate: Option<&Found> = None;
    for detection in in_slot {
        if strongest_candidate.is_none_or(|strongest| detection.hits > strongest.hits) {
            strongest_candidate = Some(detection);
        }
    }
    let identified = track.is_referenced() && !credited.is_empty();
    let possible = track.is_referenced()
        && !identified
        && plays
            .iter()
            .any(|play| slot.covers(&play.asset, play.start_seconds, play.end_seconds));

    TrackScore {
        label: track.label(),
        start_seconds: track.start.as_secs_f64(),
        referenced: track.is_referenced(),
        identified,
        possible,
        credited,
        credited_through_cluster: through_cluster.into_iter().collect(),
        credited_through_title: through_title.into_iter().collect(),
        strongest_candidate: strongest_candidate.cloned(),
    }
}

#[cfg(test)]
mod tests {
    use std::path::PathBuf;
    use std::time::Duration;

    use gunfinger_core::confidence::MIN_POSSIBLE_HITS;

    use super::*;

    #[test]
    fn stored_evidence_keeps_the_invariant_engines_pass_apart() {
        assert_eq!(
            stored_evidence(3, 40, false, true, None).pass,
            Pass::Invariant
        );
        assert_eq!(
            stored_evidence(3, 40, true, false, None),
            evidence(3, 40, true)
        );
        assert_eq!(
            stored_evidence(3, 40, false, false, None),
            evidence(3, 40, false)
        );
        let counted = CountedWindows {
            windows: 3,
            hits: 44,
        };
        assert_eq!(
            stored_evidence(3, 46, false, true, Some(counted)).counted,
            Some(Counted {
                windows: 3,
                hits: 44
            })
        );
        assert_eq!(
            stored_evidence(3, 46, false, false, Some(counted)).counted,
            None
        );
    }

    #[test]
    fn reports_record_counted_windows_under_the_union_only() {
        let evidence = Evidence {
            windows: 3,
            hits: 46,
            pass: Pass::Invariant,
            counted: Some(Counted {
                windows: 3,
                hits: 44,
            }),
            overlapping: None,
        };
        let union = InvariantRule::Union(gunfinger_core::confidence::Union::a58_or_t3_44(20));
        let hits = InvariantRule::Hits(gunfinger_core::confidence::INVARIANT_RULE);

        assert_eq!(
            recorded_under(union, &evidence),
            Some(CountedWindows {
                windows: 3,
                hits: 44
            })
        );
        assert_eq!(recorded_under(hits, &evidence), None);
    }

    #[test]
    fn a_saved_detection_without_counted_windows_is_refused_under_the_union() {
        let union = InvariantRule::Union(gunfinger_core::confidence::Union::a58_or_t3_44(40));
        let hits = InvariantRule::Hits(gunfinger_core::confidence::INVARIANT_RULE);
        let counted = Some(CountedWindows {
            windows: 3,
            hits: 90,
        });

        assert!(check_counted(union, true, None, "a.mp3").is_err());
        assert!(check_counted(union, true, counted, "a.mp3").is_ok());
        assert!(check_counted(union, false, None, "a.mp3").is_ok());
        assert!(check_counted(hits, true, None, "a.mp3").is_ok());
    }

    fn track(position: u32, start: u64, references: &[&str]) -> Track {
        Track {
            position,
            artist: "Artist".to_owned(),
            title: format!("Title {position}"),
            start: Duration::from_secs(start),
            references: references.iter().map(|path| (*path).to_owned()).collect(),
            set_aside: Vec::new(),
        }
    }

    fn set() -> Set {
        Set {
            title: "Mix".to_owned(),
            audio: PathBuf::from("mix.m4a"),
            tracks: vec![
                track(1, 0, &["a.mp3"]),
                track(2, 300, &[]),
                track(3, 600, &["c.mp3"]),
            ],
        }
    }

    fn clusters() -> Clusters {
        Clusters {
            criterion: String::new(),
            duplicates: vec![vec!["c.mp3".to_owned(), "c-rip.mp3".to_owned()]],
            pairs: Vec::new(),
            cut_links: Vec::new(),
        }
    }

    fn found(asset: &str, start: f64, end: f64, confident: bool) -> Found {
        Found {
            asset: asset.to_owned(),
            start_seconds: start,
            end_seconds: end,
            speed: 1.0,
            windows: 10,
            hits: 500,
            confident,
            fitted: false,
            verified: None,
            counted: None,
            placed: None,
            overlapping: None,
        }
    }

    fn possible_play(asset: &str, start: f64, end: f64) -> FoundPlay {
        FoundPlay {
            asset: asset.to_owned(),
            start_seconds: start,
            end_seconds: end,
            segments: vec![Found {
                hits: MIN_POSSIBLE_HITS,
                windows: 2,
                ..found(asset, start, end, false)
            }],
        }
    }

    #[test]
    fn levels_are_written_as_the_reports_spell_them() {
        let levels = [Level::None, Level::Weak, Level::Possible, Level::Confident];
        let written = serde_json::to_value(levels).ok();

        assert_eq!(
            written,
            Some(serde_json::json!(["none", "weak", "possible", "confident"]))
        );
        assert_eq!(
            written.and_then(|value| serde_json::from_value::<[Level; 4]>(value).ok()),
            Some(levels)
        );
    }

    #[test]
    fn a_detection_inside_the_window_identifies_its_track() {
        let detections = [
            found("a.mp3", 10.0, 280.0, true),
            found("c.mp3", 610.0, 900.0, true),
        ];

        let score = score(
            &set(),
            900.0,
            &detections,
            &[],
            &clusters(),
            &SameTitles::default(),
        );

        assert_eq!((score.referenced, score.identified, score.wrong), (2, 2, 0));
    }

    #[test]
    fn a_track_on_the_other_library_only_is_absent_without_it() {
        // Track 2's file is on the other library alone, and an upload of it
        // there joined its cluster.
        let upload = "second-library/uploads/b.opus";
        let detections = [found(upload, 320.0, 560.0, true)];
        let with_other = Set {
            tracks: vec![
                track(1, 0, &["a.mp3"]),
                track(2, 300, &["second-library/rips/b.mp3"]),
                track(3, 600, &["c.mp3"]),
            ],
            ..set()
        };
        let mut other_clusters = clusters();
        other_clusters.duplicates.push(vec![
            "second-library/rips/b.mp3".to_owned(),
            upload.to_owned(),
        ]);

        let corpus_only = score(
            &set(),
            900.0,
            &detections,
            &[],
            &clusters(),
            &SameTitles::default(),
        );
        let with_other = score(
            &with_other,
            900.0,
            &detections,
            &[],
            &other_clusters,
            &SameTitles::default(),
        );

        assert_eq!(
            (
                corpus_only.referenced,
                corpus_only.identified,
                corpus_only.wrong
            ),
            (2, 0, 1)
        );
        assert_eq!(
            (
                with_other.referenced,
                with_other.identified,
                with_other.wrong
            ),
            (3, 1, 0)
        );
        assert_eq!(with_other.tracks[1].credited_through_cluster, [upload]);
    }

    #[test]
    fn the_window_extends_ninety_seconds_past_the_next_start() {
        // Track 1 ends where track 2 starts (300 s); its window ends at 390 s.
        let late = [found("a.mp3", 385.0, 500.0, true)];
        let too_late = [found("a.mp3", 391.0, 500.0, true)];

        assert_eq!(
            score(
                &set(),
                900.0,
                &late,
                &[],
                &clusters(),
                &SameTitles::default()
            )
            .identified,
            1
        );
        let missed = score(
            &set(),
            900.0,
            &too_late,
            &[],
            &clusters(),
            &SameTitles::default(),
        );
        assert_eq!((missed.identified, missed.wrong), (0, 1));
    }

    #[test]
    fn a_cluster_member_is_credited_and_listed_separately() {
        let detections = [found("c-rip.mp3", 620.0, 800.0, true)];

        let score = score(
            &set(),
            900.0,
            &detections,
            &[],
            &clusters(),
            &SameTitles::default(),
        );

        assert_eq!(score.identified, 1);
        assert_eq!(score.tracks[2].credited_through_cluster, ["c-rip.mp3"]);
    }

    #[test]
    fn anything_in_an_absent_slot_is_wrong() {
        let detections = [
            found("x.mp3", 320.0, 500.0, true),
            found("y.mp3", 320.0, 500.0, false),
        ];

        let score = score(
            &set(),
            900.0,
            &detections,
            &[],
            &clusters(),
            &SameTitles::default(),
        );

        assert_eq!(score.wrong, 1);
        assert_eq!(score.wrong_identifications[0].asset, "x.mp3");
        assert_eq!(score.false_candidates.len(), 2);
    }

    #[test]
    fn a_weak_detection_is_evidence_but_not_an_identification() {
        let detections = [found("a.mp3", 10.0, 100.0, false)];

        let score = score(
            &set(),
            900.0,
            &detections,
            &[],
            &clusters(),
            &SameTitles::default(),
        );

        assert_eq!(score.identified, 0);
        assert!(score.tracks[0].strongest_candidate.is_some());
    }

    #[test]
    fn possible_plays_are_counted_apart_from_identifications() {
        let plays = [
            possible_play("a.mp3", 10.0, 100.0),
            possible_play("x.mp3", 320.0, 400.0),
        ];

        let score = score(
            &set(),
            900.0,
            &[],
            &plays,
            &clusters(),
            &SameTitles::default(),
        );

        assert_eq!((score.identified, score.wrong, score.possible), (0, 0, 1));
        assert!(score.tracks[0].possible);
        assert_eq!(score.unmatched_possible.len(), 1);
        assert_eq!(score.unmatched_possible[0].asset, "x.mp3");
    }

    #[test]
    fn a_file_judged_to_carry_the_title_is_credited_and_counted_apart() {
        // c.mp3's cluster holds c-rip.mp3; the version is judged against the
        // rip, and an unjudged version of the same track stays wrong.
        let titles = SameTitles::parse("same-title\tc-rip.mp3\tc-version.opus\n").unwrap();
        let detections = [
            found("c-version.opus", 610.0, 900.0, true),
            found("c-other-version.opus", 620.0, 890.0, true),
        ];

        let score = score(&set(), 900.0, &detections, &[], &clusters(), &titles);

        assert_eq!((score.identified, score.wrong, score.same_title), (1, 1, 1));
        let track = &score.tracks[2];
        assert!(track.identified);
        assert_eq!(track.credited_through_title, ["c-version.opus"]);
        assert!(track.credited_through_cluster.is_empty());
        assert_eq!(score.wrong_identifications[0].asset, "c-other-version.opus");
        assert!(
            score
                .false_candidates
                .iter()
                .all(|found| found.asset != "c-version.opus")
        );
    }

    #[test]
    fn without_judgments_a_version_is_wrong() {
        let detections = [found("c-version.opus", 610.0, 900.0, true)];

        let score = score(
            &set(),
            900.0,
            &detections,
            &[],
            &clusters(),
            &SameTitles::default(),
        );

        assert_eq!((score.identified, score.wrong, score.same_title), (0, 1, 0));
    }
}
