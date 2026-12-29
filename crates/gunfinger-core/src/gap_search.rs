//! A second search over the gaps (brief 84, ADR 0029, proposed): after a
//! search, the stretches of the query that no segment of a confident play
//! covers (`gaps::uncovered`, ADR 0023) are searched again on other rungs
//! only, and the detections of both searches are joined as one search's.
//! Every detection keeps its own evidence and so meets the same confidence
//! rule.
//!
//! `identify --playback gaps` searches the turntable ladder over the whole
//! recording and the key-locked rungs over its stretches
//! (`search_key_lock_over_gaps_with_progress`). The harness's
//! `--gap-rungs` and `--gap-key-lock` search other rungs over the same
//! stretches through `over_gaps`.

use std::cmp::Reverse;
use std::ops::Range;

use crate::confidence::Confidence;
use crate::gaps::uncovered;
use crate::index::Index;
use crate::parallel::{SearchControl, UNINTERRUPTED};
use crate::plays;
use crate::profile::Profile;
use crate::search::{
    Detection, Options, WINDOW_SECONDS, joined, search_with, search_with_progress, suppress_with,
};
use crate::speed::{key_lock_ladder, ladder};

/// Shorter stretches are not searched again: they hold less than a window
/// of their own, and a play needs 3 windows to be confident.
pub const MIN_STRETCH_SECONDS: f64 = WINDOW_SECONDS;
/// Each stretch is searched with this much of the covered audio on either
/// side, so that a play that begins or ends under a found one keeps a
/// window of its evidence there.
pub const PADDING_SECONDS: f64 = WINDOW_SECONDS;

/// The stretches of a query of `seconds` that the search over the gaps
/// covers, in order: each stretch at least `MIN_STRETCH_SECONDS` long that
/// no segment of a confident play among `detections` covers, widened by
/// `PADDING_SECONDS` either side within the query, overlapping ones merged.
/// A confident play covers the time of all its segments, possible ones
/// included (`plays::group`).
pub fn stretches(detections: &[Detection], seconds: f64) -> Vec<(f64, f64)> {
    stretches_with(&UNINTERRUPTED, detections, seconds)
}

fn stretches_with(
    control: &SearchControl,
    detections: &[Detection],
    seconds: f64,
) -> Vec<(f64, f64)> {
    let covered: Vec<(f64, f64)> = plays::group_with(control, detections)
        .iter()
        .take_while(|_| !control.stopped())
        .filter(|play| play.confidence() == Confidence::Confident)
        .flat_map(|play| {
            play.segments()
                .iter()
                .map(|segment| (segment.start_seconds, segment.end_seconds))
        })
        .collect();
    let mut stretches: Vec<(f64, f64)> = Vec::new();
    for (start, end) in uncovered(&covered, 0.0, seconds, MIN_STRETCH_SECONDS) {
        let start = (start - PADDING_SECONDS).max(0.0);
        let end = (end + PADDING_SECONDS).min(seconds);
        match stretches.last_mut() {
            Some(last) if start <= last.1 => last.1 = last.1.max(end),
            _ => stretches.push((start, end)),
        }
    }
    stretches
}

/// How the detections of the search over the gaps join the first search's.
/// Either way the search's last suppression (with the second pass ADR
/// 0021's second suppression) runs over all of them, and only detections of
/// one asset can drop each other.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub enum GapJoin {
    /// Strongest first by hits alone (`search::joined`): session 84's join,
    /// which once dropped a confident detection for a stronger possible
    /// one cut short by the edge of its stretch (experiment 0293).
    #[default]
    Hits,
    /// Confident detections first, each group strongest first, so that a
    /// confident detection is never dropped for a detection that is not.
    /// The kept detections are returned strongest first by hits.
    ConfidentFirst,
}

impl GapJoin {
    /// `detections` of several searches of one query with `options`, as
    /// one search's, strongest first; of equal hits, in the order given.
    pub fn join(self, detections: Vec<Detection>, options: Options) -> Vec<Detection> {
        self.join_with(&UNINTERRUPTED, detections, options)
    }

    fn join_with(
        self,
        control: &SearchControl,
        detections: Vec<Detection>,
        options: Options,
    ) -> Vec<Detection> {
        if control.stopped() {
            return Vec::new();
        }
        match self {
            GapJoin::Hits => joined(detections, options),
            GapJoin::ConfidentFirst => {
                let mut order: Vec<usize> = (0..detections.len()).collect();
                order.sort_by_key(|&at| {
                    let evidence = &detections[at].evidence;
                    (Reverse(evidence.is_confident()), Reverse(evidence.hits))
                });
                let ordered: Vec<Detection> =
                    order.iter().map(|&at| detections[at].clone()).collect();
                let kept = suppress_with(control, ordered.clone(), options);
                // The kept detections are a subsequence of `ordered`: find
                // each one's place in it, so that ties of hits can keep the
                // order the detections came in, as `joined` keeps it.
                let mut places = Vec::with_capacity(kept.len());
                let mut next = 0;
                for detection in &kept {
                    while ordered[next] != *detection {
                        next += 1;
                    }
                    places.push(order[next]);
                    next += 1;
                }
                places.sort_by_key(|&at| (Reverse(detections[at].evidence.hits), at));
                places
                    .into_iter()
                    .map(|at| detections[at].clone())
                    .collect()
            }
        }
    }

    pub fn name(self) -> &'static str {
        match self {
            GapJoin::Hits => "hits",
            GapJoin::ConfidentFirst => "confident-first",
        }
    }
}

/// What a search over the gaps returns: the joined detections and the
/// stretches searched again, in seconds of the query.
pub struct OverGaps {
    pub detections: Vec<Detection>,
    pub stretches: Vec<(f64, f64)>,
    /// Actual slices passed to the recovery search, in stretch order.
    pub sample_ranges: Vec<Range<usize>>,
}

/// `first`, the detections of a search of a query of `length` samples at
/// `rate`, joined by `join` with those `search` finds in each of its
/// stretches without a confident match (`stretches`). `search` gets each
/// stretch as a range of samples and returns detections timed from the
/// range's start; they are moved to the query's time here. The stretches
/// come from `first` alone, before any of them is searched.
pub fn over_gaps(
    first: Vec<Detection>,
    length: usize,
    rate: u32,
    join: GapJoin,
    options: Options,
    search: impl FnMut(Range<usize>) -> Vec<Detection>,
) -> OverGaps {
    over_gaps_with(&UNINTERRUPTED, first, length, rate, join, options, search)
}

fn over_gaps_with(
    control: &SearchControl,
    first: Vec<Detection>,
    length: usize,
    rate: u32,
    join: GapJoin,
    options: Options,
    mut search: impl FnMut(Range<usize>) -> Vec<Detection>,
) -> OverGaps {
    let rate = f64::from(rate);
    let stretches = stretches_with(control, &first, length as f64 / rate);
    let mut detections = first;
    let mut sample_ranges = Vec::with_capacity(stretches.len());
    for &(start, end) in &stretches {
        if control.stopped() {
            break;
        }
        let from = (start * rate).round() as usize;
        let to = ((end * rate).round() as usize).min(length);
        let range = from..to;
        detections.extend(moved(search(range.clone()), from as f64 / rate));
        sample_ranges.push(range);
    }
    OverGaps {
        detections: join.join_with(control, detections, options),
        stretches,
        sample_ranges,
    }
}

/// Detections timed from a stretch's start, moved to the query's time.
fn moved(detections: Vec<Detection>, offset: f64) -> Vec<Detection> {
    detections
        .into_iter()
        .map(|detection| Detection {
            start_seconds: detection.start_seconds + offset,
            end_seconds: detection.end_seconds + offset,
            ..detection
        })
        .collect()
}

/// `identify --playback gaps` (ADR 0029, proposed): the turntable ladder
/// over all of `samples`, then the key-locked rungs at the same tempos over
/// the stretches where that search has no confident play, joined
/// confident detections first (`GapJoin::ConfidentFirst`). `progress` gets
/// the parts of the turntable search's first pass.
pub fn search_key_lock_over_gaps_with_progress(
    index: &Index,
    samples: &[f32],
    profile: &Profile,
    jobs: usize,
    options: Options,
    progress: impl Fn(usize, usize) + Sync,
) -> OverGaps {
    let key_locked = key_lock_ladder();
    let first = search_with_progress(index, samples, profile, &ladder(), jobs, options, progress);
    recover_key_lock(
        &UNINTERRUPTED,
        first,
        samples.len(),
        profile.sample_rate,
        options,
        |range| search_with(index, &samples[range], profile, &key_locked, jobs, options),
    )
}

pub(crate) fn recover_key_lock(
    control: &SearchControl,
    first: Vec<Detection>,
    length: usize,
    rate: u32,
    options: Options,
    search: impl FnMut(Range<usize>) -> Vec<Detection>,
) -> OverGaps {
    over_gaps_with(
        control,
        first,
        length,
        rate,
        GapJoin::ConfidentFirst,
        options,
        search,
    )
}

/// `search_key_lock_over_gaps_with_progress` without progress: what `identify --under` searches the audio left
/// under a confident track with when the playback is `gaps`. The turntable
/// detections that `keep` rejects (those the caller drops anyway) are left
/// out before the stretches are taken, so they cover no time.
pub fn search_key_lock_over_gaps(
    index: &Index,
    samples: &[f32],
    profile: &Profile,
    jobs: usize,
    options: Options,
    keep: impl Fn(&Detection) -> bool,
) -> Vec<Detection> {
    let mut first = search_with(index, samples, profile, &ladder(), jobs, options);
    first.retain(|detection| keep(detection));
    let key_locked = key_lock_ladder();
    recover_key_lock(
        &UNINTERRUPTED,
        first,
        samples.len(),
        profile.sample_rate,
        options,
        |range| search_with(index, &samples[range], profile, &key_locked, jobs, options),
    )
    .detections
}

/// What `identify --playback gaps` searches, as reports record it. The
/// version changes when the search changes in a way these numbers do not
/// show.
pub fn key_lock_over_gaps_design() -> String {
    format!(
        "key-lock-over-gaps-v1 first=turntable over=key-lock min={MIN_STRETCH_SECONDS}s padding={PADDING_SECONDS}s covered=confident-plays join={}",
        GapJoin::ConfidentFirst.name()
    )
}

#[cfg(test)]
mod tests {
    use crate::confidence::{Evidence, Pass};
    use crate::index::AssetId;
    use crate::speed::{Playback, SpeedRatio};

    use super::*;

    fn detection(asset: u32, start_seconds: f64, end_seconds: f64, hits: u32) -> Detection {
        Detection {
            asset: AssetId(asset),
            start_seconds,
            end_seconds,
            track_start_seconds: 0.0,
            track_end_seconds: end_seconds - start_seconds,
            speed: SpeedRatio(1.0),
            playback: Playback::Turntable,
            evidence: Evidence {
                windows: 6,
                hits,
                pass: Pass::Fitted,
                counted: None,
                overlapping: None,
            },
        }
    }

    #[test]
    fn the_stretches_without_a_confident_play_are_padded_and_merged() {
        let detections = vec![
            detection(1, 30.0, 100.0, 900),
            detection(2, 105.0, 200.0, 900), // 5 s after the first: too short
            detection(3, 230.0, 300.0, 900), // 30 s after the second
            detection(4, 310.0, 400.0, 900), // 10 s after: just long enough
            detection(5, 420.0, 500.0, 100), // possible: covers nothing
            detection(6, 560.0, 575.0, 900), // 15 s: the padded stretches merge
        ];

        let stretches = stretches(&detections, 600.0);

        assert_eq!(
            stretches,
            [(0.0, 40.0), (190.0, 240.0), (290.0, 320.0), (390.0, 600.0)]
        );
    }

    #[test]
    fn a_confident_play_covers_its_possible_segments_too() {
        // One asset at one alignment: a confident segment and a possible
        // one 30 s later make one play, so both cover their time.
        let mut later = detection(1, 130.0, 200.0, 100);
        later.track_start_seconds = 130.0;
        later.track_end_seconds = 200.0;
        let mut strong = detection(1, 0.0, 100.0, 900);
        strong.track_end_seconds = 100.0;

        let stretches = stretches(&[strong, later], 200.0);

        assert_eq!(stretches, [(90.0, 140.0)]);
    }

    #[test]
    fn a_query_without_a_confident_play_is_one_stretch() {
        assert_eq!(
            stretches(&[detection(1, 0.0, 30.0, 100)], 30.0),
            [(0.0, 30.0)]
        );
        assert_eq!(stretches(&[], 8.0), Vec::<(f64, f64)>::new());
    }

    /// 0293's case: the first search's confident detection and a stronger
    /// one of the same asset at nearly the same speed that is not
    /// confident (2 windows), from the search over a stretch.
    fn confident_and_stronger_possible() -> (Detection, Detection) {
        let mut confident = detection(7, 100.0, 130.0, 317);
        confident.evidence.windows = 3;
        let mut stronger = detection(7, 110.0, 128.0, 426);
        stronger.evidence.windows = 2;
        stronger.speed = SpeedRatio(1.004);
        stronger.playback = Playback::KeyLocked;
        assert!(confident.evidence.is_confident());
        assert!(!stronger.evidence.is_confident());
        (confident, stronger)
    }

    #[test]
    fn recovery_prefers_confidence_then_restores_hit_order_and_ties() {
        let (strong, mut possible) = confident_and_stronger_possible();
        let mut tie = detection(1, 100.0, 118.0, 317);
        tie.evidence.windows = 2;
        let mut high = detection(2, 100.0, 118.0, 510);
        high.evidence.windows = 2;
        possible.start_seconds = 0.0;
        possible.end_seconds = 18.0;
        let first = vec![tie.clone(), strong.clone(), high.clone()];
        let options = crate::search::Matcher::Fitted.options();
        let search = |range: Range<usize>| {
            if range.start == 0 {
                Vec::new()
            } else {
                vec![possible.clone()]
            }
        };
        let cancel = crate::identify::Cancellation::default();
        let control = SearchControl::new(&cancel);
        let recovered = recover_key_lock(&control, first.clone(), 1500, 10, options, search);
        assert_eq!(recovered.sample_ranges, [0..1100, 1200..1500]);
        assert_eq!(recovered.detections, [high.clone(), tie.clone(), strong]);

        let by_hits = over_gaps(first, 1500, 10, GapJoin::Hits, options, search);
        possible.start_seconds = 120.0;
        possible.end_seconds = 138.0;
        assert_eq!(by_hits.detections, [high, possible, tie]);
    }

    #[test]
    fn recovery_uses_the_matchers_overlap_rule_and_the_rounded_sample_clock() {
        let first = detection(1, 0.0, 40.076, 317);
        let mut other = detection(1, 1.0, 20.0, 100);
        other.speed = SpeedRatio(1.05);
        other.playback = Playback::KeyLocked;
        let recover = |matcher: crate::search::Matcher| {
            recover_key_lock(
                &UNINTERRUPTED,
                vec![first.clone()],
                601,
                10,
                matcher.options(),
                |range| {
                    assert_eq!(range, 301..601);
                    vec![other.clone()]
                },
            )
        };
        let fitted = recover(crate::search::Matcher::Fitted);
        let single = recover(crate::search::Matcher::SinglePass);
        assert_eq!(fitted.stretches, [(40.076 - 10.0, 60.1)]);
        assert_eq!(single.detections, std::slice::from_ref(&first));
        other.start_seconds += 30.1;
        other.end_seconds += 30.1;
        assert_eq!(fitted.detections, [first, other]);
    }

    #[test]
    fn possible_segments_of_a_confident_play_can_prevent_recovery() {
        let first = vec![detection(1, 0.0, 30.0, 317), detection(1, 32.0, 50.0, 100)];
        let options = crate::search::Matcher::Fitted.options();
        let result = recover_key_lock(&UNINTERRUPTED, first.clone(), 500, 10, options, |_| {
            panic!("covered")
        });
        assert!(result.stretches.is_empty());
        assert!(result.sample_ranges.is_empty());
        assert_eq!(result.detections, first);
    }

    #[test]
    fn the_join_by_hits_drops_a_confident_detection_for_a_stronger_possible_one() {
        let (confident, stronger) = confident_and_stronger_possible();
        let options = crate::search::Matcher::default().options();

        let joined = GapJoin::Hits.join(vec![confident, stronger.clone()], options);

        assert_eq!(joined, std::slice::from_ref(&stronger));
    }

    #[test]
    fn the_join_with_confident_detections_first_keeps_the_confident_one() {
        let (confident, stronger) = confident_and_stronger_possible();
        let options = crate::search::Matcher::default().options();
        let elsewhere = detection(8, 0.0, 60.0, 500);
        let other_asset = detection(9, 105.0, 125.0, 1000);

        let joined = GapJoin::ConfidentFirst.join(
            vec![
                confident.clone(),
                elsewhere.clone(),
                stronger,
                other_asset.clone(),
            ],
            options,
        );

        // Strongest first by hits; only the same asset's detection is
        // dropped.
        assert_eq!(joined, [other_asset, elsewhere, confident]);
    }

    #[test]
    fn both_joins_keep_a_set_that_suppresses_nothing_and_order_it_by_hits() {
        let options = crate::search::Matcher::default().options();
        let mut weak = detection(1, 0.0, 20.0, 100);
        weak.evidence.windows = 2;
        let detections = vec![
            weak,
            detection(2, 0.0, 60.0, 900),
            detection(1, 30.0, 60.0, 300),
        ];

        let by_hits = GapJoin::Hits.join(detections.clone(), options);
        let confident_first = GapJoin::ConfidentFirst.join(detections.clone(), options);

        assert_eq!(by_hits, confident_first);
        assert_eq!(
            by_hits,
            [
                detections[1].clone(),
                detections[2].clone(),
                detections[0].clone()
            ]
        );
    }

    #[test]
    fn of_equal_hits_both_joins_keep_the_order_the_detections_came_in() {
        // One file at one start and equal hits, at speeds too far apart to
        // drop each other: the possible one came first.
        let options = crate::search::Matcher::default().options();
        let mut possible = detection(1, 0.0, 30.0, 300);
        possible.evidence.windows = 2;
        let mut confident = detection(1, 0.0, 30.0, 300);
        confident.evidence.windows = 3;
        confident.speed = SpeedRatio(1.02);
        let detections = vec![possible, confident];

        let by_hits = GapJoin::Hits.join(detections.clone(), options);
        let confident_first = GapJoin::ConfidentFirst.join(detections.clone(), options);

        assert_eq!(by_hits, detections);
        assert_eq!(confident_first, detections);
    }

    #[test]
    fn over_gaps_searches_each_stretch_once_and_moves_its_detections_to_query_time() {
        let rate = 1000;
        let first = vec![detection(1, 30.0, 100.0, 900)];
        let mut searched = Vec::new();

        let over = over_gaps(
            first,
            200 * rate as usize,
            rate,
            GapJoin::ConfidentFirst,
            crate::search::Matcher::default().options(),
            |range| {
                searched.push(range);
                vec![detection(2, 5.0, 25.0, 400)]
            },
        );

        assert_eq!(over.stretches, [(0.0, 40.0), (90.0, 200.0)]);
        assert_eq!(searched, [0..40_000, 90_000..200_000]);
        let moved: Vec<(u32, f64, f64)> = over
            .detections
            .iter()
            .map(|detection| {
                (
                    detection.asset.0,
                    detection.start_seconds,
                    detection.end_seconds,
                )
            })
            .collect();
        assert_eq!(moved, [(1, 30.0, 100.0), (2, 5.0, 25.0), (2, 95.0, 115.0)]);
    }
}
