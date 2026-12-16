//! The second pass on a set's recording (brief 120, step 4): the scan's
//! search, then one second pass (`invariant::second`) for each confident
//! detection, its detections scored with the first pass's as one list of
//! answers. Each detection keeps its own evidence; no hits are added. The
//! report gives the first pass's score beside the union's, each track's
//! credited span and seconds under both, and the seconds in which two
//! referenced tracks are credited at once.

use std::collections::{BTreeMap, BTreeSet};
use std::time::Instant;

use gunfinger_core::confidence::{Confidence, Counted};
use gunfinger_core::decode::{Excerpt, decode};
use gunfinger_core::invariant::hash::EventPoint;
use gunfinger_core::invariant::{self, ChainWindow, FrontEnd, Index, second};
use gunfinger_core::search::Detection;
use gunfinger_core::store::PeakRecord;
use serde::Serialize;

use super::scale::{self, Collection};
use super::{Detected, PROFILE, Scoring, variant};
use crate::manifest::Set;
use crate::scoring::{Found, Score, counted_record, score};

#[derive(Serialize)]
pub struct SecondRecordScan {
    pub set: String,
    pub design: String,
    pub profile: String,
    pub rule: String,
    pub duration_seconds: f64,
    /// The first pass's analysis and search, and the second passes'.
    pub first_seconds: f64,
    pub second_seconds: f64,
    pub first_fingerprints: usize,
    pub second_fingerprints: usize,
    /// The postings the two searches' lookups read.
    pub first_postings: usize,
    pub second_postings: usize,
    pub first: Summary,
    pub union: Summary,
    pub tracks: Vec<TrackSpans>,
    /// Seconds of the recording in which credited detections of two or
    /// more recordings (clusters) overlap, by the first pass and by the
    /// union.
    pub two_tracks_seconds_first: f64,
    pub two_tracks_seconds_union: f64,
    pub passes: Vec<Pass>,
}

#[derive(Serialize)]
pub struct Summary {
    pub referenced: usize,
    pub identified: usize,
    pub wrong: usize,
    pub same_title: usize,
    pub wrong_identifications: Vec<Detected>,
}

impl Summary {
    fn of(score: &Score) -> Summary {
        Summary {
            referenced: score.referenced,
            identified: score.identified,
            wrong: score.wrong,
            same_title: score.same_title,
            wrong_identifications: score
                .wrong_identifications
                .iter()
                .map(Detected::from)
                .collect(),
        }
    }
}

/// A referenced track's credited detections: from the earliest start to
/// the latest end, and the seconds they cover, under each score.
#[derive(Serialize)]
pub struct TrackSpans {
    pub label: String,
    pub first: Option<(f64, f64)>,
    pub union: Option<(f64, f64)>,
    pub first_seconds: f64,
    pub union_seconds: f64,
}

/// One second pass: the confident detection whose record was taken out,
/// and what the pass searched and found (its confident and possible
/// detections).
#[derive(Serialize)]
pub struct Pass {
    pub first: String,
    pub start_seconds: f64,
    pub end_seconds: f64,
    pub marked_points: usize,
    pub fingerprints: usize,
    pub windows: usize,
    pub postings: usize,
    /// Confident detections of the first record's own cluster: the first
    /// record again (brief D4), kept in the union's score.
    pub again: usize,
    pub detections: Vec<Detected>,
}

/// Searches `set`'s recording on `index` as `scan_on` does, then each
/// confident detection's second pass, its record read from `corpus` or
/// the collection's store.
pub fn scan(
    set: &Set,
    set_name: &str,
    index: &Index,
    search: &invariant::Options,
    scoring: &Scoring,
    (corpus, collection): (&[PeakRecord], &Collection),
    jobs: usize,
) -> Result<SecondRecordScan, String> {
    let profile = variant::profile();
    let front_end = FrontEnd::new(profile);
    let audio = decode(&set.audio, PROFILE.sample_rate, Excerpt::default())
        .map_err(|error| error.to_string())?;
    let duration_seconds = audio.samples.len() as f64 / f64::from(PROFILE.sample_rate);
    let started = Instant::now();
    let events = front_end.events(&audio.samples, jobs);
    let fingerprints = invariant::fingerprints(&events, &profile);
    let mut windows: Vec<Vec<ChainWindow>> = Vec::new();
    let first = crate::chain_windows::labelled(&set.audio, || {
        let traced = invariant::search_traced(index, &fingerprints, &profile, search, jobs);
        windows = traced.iter().map(|(_, windows)| windows.clone()).collect();
        crate::chain_windows::record(index.assets(), profile.hash.quota, traced)
    });
    let first_seconds = started.elapsed().as_secs_f64();
    let first_postings = second::postings_read(index, &fingerprints);

    let started = Instant::now();
    let points: Vec<EventPoint> = events.iter().map(EventPoint::from).collect();
    let mut passes = Vec::new();
    let mut second_found = Vec::new();
    let (mut second_fingerprints, mut second_postings) = (0, 0);
    for (detection, windows) in first.iter().zip(&windows) {
        if !detection.evidence.is_confident() {
            continue;
        }
        let path = &index.asset(detection.asset).path;
        let stored = scale::points_of(corpus, collection, path)?;
        let pass = second::search(
            index,
            &points,
            &second::First {
                asset: detection.asset,
                points: &stored,
                windows,
            },
            &profile,
            search,
            jobs,
        );
        second_fingerprints += pass.fingerprints;
        second_postings += pass.postings;
        // Each detection with whether it is at least possible.
        let found: Vec<(Found, bool)> = pass
            .detections
            .into_iter()
            .map(|(mut detection, windows)| {
                let window_hits = windows.iter().map(|window| window.hits);
                detection.evidence.counted = Some(Counted::of(window_hits, profile.hash.quota));
                let listed = detection.evidence.confidence() != Confidence::Weak;
                (found_of(index, &detection), listed)
            })
            .collect();
        let own = scoring.clusters.cluster_of(path);
        let again = found
            .iter()
            .filter(|(found, _)| found.confident && own.contains(&found.asset))
            .count();
        passes.push(Pass {
            first: path.clone(),
            start_seconds: detection.start_seconds,
            end_seconds: detection.end_seconds,
            marked_points: pass.marked_points,
            fingerprints: pass.fingerprints,
            windows: pass.windows,
            postings: pass.postings,
            again,
            detections: found
                .iter()
                .filter(|(_, listed)| *listed)
                .map(|(found, _)| Detected::from(found))
                .collect(),
        });
        second_found.extend(found.into_iter().map(|(found, _)| found));
    }
    let second_seconds = started.elapsed().as_secs_f64();

    let first_found: Vec<Found> = first
        .iter()
        .map(|detection| found_of(index, detection))
        .collect();
    let union_found: Vec<Found> = first_found.iter().chain(&second_found).cloned().collect();
    let first_score = score(
        set,
        duration_seconds,
        &first_found,
        &[],
        scoring.clusters,
        scoring.same_titles,
    );
    let union_score = score(
        set,
        duration_seconds,
        &union_found,
        &[],
        scoring.clusters,
        scoring.same_titles,
    );
    let credited = |score: &Score| -> Vec<Vec<(f64, f64)>> {
        score
            .tracks
            .iter()
            .map(|track| {
                track
                    .credited
                    .iter()
                    .map(|found| (found.start_seconds, found.end_seconds))
                    .collect()
            })
            .collect()
    };
    // The credited detections by recording (cluster), each once, however
    // many slots credit it.
    let by_recording = |score: &Score| -> Vec<Vec<(f64, f64)>> {
        let mut recordings: BTreeMap<BTreeSet<String>, BTreeSet<(u64, u64)>> = BTreeMap::new();
        for found in score.tracks.iter().flat_map(|track| &track.credited) {
            recordings
                .entry(scoring.clusters.cluster_of(&found.asset))
                .or_default()
                .insert((found.start_seconds.to_bits(), found.end_seconds.to_bits()));
        }
        recordings
            .into_values()
            .map(|spans| {
                spans
                    .into_iter()
                    .map(|(start, end)| (f64::from_bits(start), f64::from_bits(end)))
                    .collect()
            })
            .collect()
    };
    let (first_spans, union_spans) = (credited(&first_score), credited(&union_score));
    let tracks = first_score
        .tracks
        .iter()
        .zip(first_spans.iter().zip(&union_spans))
        .filter(|(track, _)| track.referenced)
        .map(|(track, (first, union))| TrackSpans {
            label: track.label.clone(),
            first: extent(first),
            union: extent(union),
            first_seconds: covered(first),
            union_seconds: covered(union),
        })
        .collect();
    Ok(SecondRecordScan {
        set: set_name.to_owned(),
        design: variant::design_label(),
        profile: variant::profile_label(),
        rule: gunfinger_core::confidence::invariant_rule().to_string(),
        duration_seconds,
        first_seconds,
        second_seconds,
        first_fingerprints: fingerprints.len(),
        second_fingerprints,
        first_postings,
        second_postings,
        first: Summary::of(&first_score),
        union: Summary::of(&union_score),
        tracks,
        two_tracks_seconds_first: two_tracks_seconds(&by_recording(&first_score)),
        two_tracks_seconds_union: two_tracks_seconds(&by_recording(&union_score)),
        passes,
    })
}

fn found_of(index: &Index, detection: &Detection) -> Found {
    Found {
        asset: index.asset(detection.asset).path.clone(),
        start_seconds: detection.start_seconds,
        end_seconds: detection.end_seconds,
        speed: detection.speed.0,
        windows: detection.evidence.windows,
        hits: detection.evidence.hits,
        confident: detection.evidence.is_confident(),
        fitted: false,
        verified: None,
        counted: counted_record(&detection.evidence),
        placed: crate::positions::of(detection),
    }
}

/// From the earliest start to the latest end of `spans`.
fn extent(spans: &[(f64, f64)]) -> Option<(f64, f64)> {
    let start = spans.iter().map(|span| span.0).reduce(f64::min)?;
    let end = spans.iter().map(|span| span.1).reduce(f64::max)?;
    Some((start, end))
}

/// The seconds `spans` cover, overlaps counted once.
fn covered(spans: &[(f64, f64)]) -> f64 {
    merged(spans).iter().map(|(start, end)| end - start).sum()
}

/// The seconds in which the spans of at least two recordings (each
/// recording's own list) overlap, each second counted once.
fn two_tracks_seconds(tracks: &[Vec<(f64, f64)>]) -> f64 {
    // Each track's covered intervals become +1 at a start and -1 at an end;
    // where the running count is 2 or more, two tracks are credited.
    let mut edges: Vec<(f64, i32)> = Vec::new();
    for spans in tracks {
        for (start, end) in merged(spans) {
            edges.push((start, 1));
            edges.push((end, -1));
        }
    }
    edges.sort_by(|a, b| a.0.total_cmp(&b.0).then(a.1.cmp(&b.1)));
    let (mut depth, mut since, mut total) = (0, 0.0, 0.0);
    for (at, change) in edges {
        if depth >= 2 {
            total += at - since;
        }
        depth += change;
        since = at;
    }
    total
}

/// `spans` merged where they overlap, in order.
fn merged(spans: &[(f64, f64)]) -> Vec<(f64, f64)> {
    let mut sorted = spans.to_vec();
    sorted.sort_by(|a, b| a.0.total_cmp(&b.0));
    let mut out: Vec<(f64, f64)> = Vec::new();
    for (start, end) in sorted {
        match out.last_mut() {
            Some(last) if start <= last.1 => last.1 = last.1.max(end),
            _ => out.push((start, end)),
        }
    }
    out
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn seconds_of_two_tracks_count_only_overlaps_of_different_tracks() {
        // Track A's own spans overlap each other; only B overlaps A.
        let tracks = vec![vec![(0.0, 60.0), (30.0, 90.0)], vec![(80.0, 120.0)]];

        assert_eq!(two_tracks_seconds(&tracks), 10.0);
        assert_eq!(covered(&tracks[0]), 90.0);
        assert_eq!(extent(&tracks[0]), Some((0.0, 90.0)));
    }
}
