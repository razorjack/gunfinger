//! Plays: the detections of one asset that belong to one appearance of the
//! record in the mix.
//!
//! A play can break into several detections. A needle skip moves the
//! position in the track, so the hits move to a new line; a station insert
//! or a cut leaves a gap longer than a chain may bridge. Detections of the
//! same asset separated by a short gap are therefore one play, listed with
//! its segments.

use crate::confidence::{Confidence, Evidence};
use crate::index::AssetId;
use crate::parallel::{SearchControl, UNINTERRUPTED};
use crate::search::Detection;
use crate::speed::{Playback, SpeedRatio};

/// Longest gap between two segments of one play: room for a station ident,
/// a cut or a skip, short enough that a later return of the record is a new
/// play.
pub const MAX_GAP_SECONDS: f64 = 90.0;

/// One appearance of an asset in the query.
#[derive(Debug, Clone, PartialEq)]
pub struct Play {
    pub asset: AssetId,
    /// In order of start; never empty. A weaker segment at another speed
    /// can overlap a stronger one (ADR 0021), so the last to start need
    /// not end last.
    segments: Vec<Detection>,
}

impl Play {
    pub fn segments(&self) -> &[Detection] {
        &self.segments
    }

    pub fn start_seconds(&self) -> f64 {
        self.segments[0].start_seconds
    }

    pub fn end_seconds(&self) -> f64 {
        self.last_to_end().end_seconds
    }

    /// Position in the track where the play's first segment starts.
    pub fn track_start_seconds(&self) -> f64 {
        self.segments[0].track_start_seconds
    }

    /// Position in the track where the segment that ends last ends.
    pub fn track_end_seconds(&self) -> f64 {
        self.last_to_end().track_end_seconds
    }

    /// The highest confidence reached by any segment. Segments are not
    /// pooled into a stronger claim: evidence summed across gaps has no
    /// calibrated null.
    pub fn confidence(&self) -> Confidence {
        self.segments
            .iter()
            .map(|segment| segment.evidence.confidence())
            .max()
            .unwrap_or(Confidence::Weak)
    }

    /// The speed of the strongest segment.
    pub fn speed(&self) -> SpeedRatio {
        self.strongest().speed
    }

    /// How the strongest segment was played.
    pub fn playback(&self) -> Playback {
        self.strongest().playback
    }

    /// The evidence of all segments together, for display.
    pub fn total_evidence(&self) -> Evidence {
        Evidence {
            windows: self
                .segments
                .iter()
                .map(|segment| segment.evidence.windows)
                .sum(),
            hits: self
                .segments
                .iter()
                .map(|segment| segment.evidence.hits)
                .sum(),
            pass: self.strongest().evidence.pass,
            counted: None,
            overlapping: None,
        }
    }

    /// The segment that ends last; of several, the last to start.
    fn last_to_end(&self) -> &Detection {
        self.segments
            .iter()
            .fold(&self.segments[0], |last, segment| {
                if segment.end_seconds >= last.end_seconds {
                    segment
                } else {
                    last
                }
            })
    }

    fn strongest(&self) -> &Detection {
        self.segments
            .iter()
            .fold(&self.segments[0], |strongest, segment| {
                if segment.evidence.hits > strongest.evidence.hits {
                    segment
                } else {
                    strongest
                }
            })
    }
}

/// Groups the detections that are at least possible into plays, in order of
/// query time. Weak detections are left out: at chance level they would
/// stretch plays over unrelated audio.
pub fn group(detections: &[Detection]) -> Vec<Play> {
    group_with(&UNINTERRUPTED, detections)
}

pub(crate) fn group_with(control: &SearchControl, detections: &[Detection]) -> Vec<Play> {
    let mut segments: Vec<&Detection> = detections
        .iter()
        .take_while(|_| !control.stopped())
        .filter(|detection| detection.evidence.confidence() >= Confidence::Possible)
        .collect();
    if control.stopped() {
        return Vec::new();
    }
    segments.sort_by(|a, b| {
        a.asset
            .cmp(&b.asset)
            .then(a.start_seconds.total_cmp(&b.start_seconds))
    });

    let mut plays: Vec<Play> = Vec::new();
    for segment in segments {
        if control.stopped() {
            return Vec::new();
        }
        match plays.last_mut() {
            Some(play) if continues(play, segment) => play.segments.push(segment.clone()),
            _ => plays.push(Play {
                asset: segment.asset,
                segments: vec![segment.clone()],
            }),
        }
    }
    plays.sort_by(|a, b| a.start_seconds().total_cmp(&b.start_seconds()));
    plays
}

fn continues(play: &Play, segment: &Detection) -> bool {
    play.asset == segment.asset && segment.start_seconds - play.end_seconds() <= MAX_GAP_SECONDS
}

/// A play and the other assets that hold the same audio.
#[derive(Debug, Clone, PartialEq)]
pub struct SameAudio {
    pub play: Play,
    pub also: Vec<AssetId>,
}

/// Merges plays that differ only in their asset. Two copies of one file, or
/// two rips with identical peaks, share every hash, so each of their plays
/// has exactly the same segments. The first play of a group (the lowest
/// asset id for plays from `group`) is kept. Plays with merely similar
/// evidence (another rip or master of the recording) stay separate.
pub fn merge_same_audio(plays: Vec<Play>) -> Vec<SameAudio> {
    merge_with(&UNINTERRUPTED, plays)
}

pub(crate) fn merge_with(control: &SearchControl, plays: Vec<Play>) -> Vec<SameAudio> {
    let mut merged: Vec<SameAudio> = Vec::new();
    for play in plays {
        #[cfg(test)]
        control.visit("merge");
        if control.stopped() {
            return Vec::new();
        }
        match merged
            .iter_mut()
            .take_while(|_| !control.stopped())
            .find(|kept| same_segments(control, &kept.play, &play))
        {
            Some(kept) => kept.also.push(play.asset),
            None => merged.push(SameAudio {
                play,
                also: Vec::new(),
            }),
        }
    }
    merged
}

fn same_segments(control: &SearchControl, a: &Play, b: &Play) -> bool {
    a.segments.len() == b.segments.len()
        && a.segments.iter().zip(&b.segments).all(|(a, b)| {
            if control.stopped() {
                return false;
            }
            Detection {
                asset: b.asset,
                ..a.clone()
            } == *b
        })
}

#[cfg(test)]
mod tests {
    use proptest::prelude::*;

    use super::*;
    use crate::confidence::{MIN_HITS, MIN_POSSIBLE_HITS};

    fn detection(asset: u32, start_seconds: f64, end_seconds: f64, hits: u32) -> Detection {
        Detection {
            asset: AssetId(asset),
            start_seconds,
            end_seconds,
            track_start_seconds: 0.0,
            track_end_seconds: end_seconds - start_seconds,
            speed: SpeedRatio(1.0 + f64::from(hits) / 1e5),
            playback: Playback::Turntable,
            evidence: Evidence::new(4, hits),
        }
    }

    fn spans(plays: &[Play]) -> Vec<(u32, f64, f64, usize)> {
        plays
            .iter()
            .map(|play| {
                (
                    play.asset.0,
                    play.start_seconds(),
                    play.end_seconds(),
                    play.segments.len(),
                )
            })
            .collect()
    }

    #[test]
    fn more_hits_in_too_few_windows_cannot_demote_a_confident_play() {
        let confident = detection(0, 0.0, 29.0, 300);
        let mut possible = detection(0, 40.0, 59.0, 1000);
        possible.evidence.windows = 2;
        let plays = group(&[confident, possible]);
        assert_eq!(plays.len(), 1);
        assert_eq!(plays[0].confidence(), Confidence::Confident);
        assert_eq!(plays[0].speed(), SpeedRatio(1.01));
    }

    #[test]
    fn segments_of_one_asset_across_a_short_gap_are_one_play() {
        // A needle skip at 2177 s, then a station insert of 34 s.
        let detections = [
            detection(1, 2178.0, 2370.0, 901),
            detection(1, 2090.0, 2177.0, 313),
            detection(2, 4942.0, 4959.0, MIN_POSSIBLE_HITS + 24),
            detection(2, 4993.0, 5069.0, MIN_POSSIBLE_HITS + 24),
        ];

        let plays = group(&detections);

        assert_eq!(
            spans(&plays),
            [(1, 2090.0, 2370.0, 2), (2, 4942.0, 5069.0, 2)]
        );
        assert_eq!(plays[0].confidence(), Confidence::Confident);
        assert_eq!(plays[0].speed(), detections[0].speed);
        assert_eq!(plays[0].total_evidence().hits, 1214);
        assert_eq!(plays[1].confidence(), Confidence::Possible);
    }

    #[test]
    fn a_play_ends_with_the_segment_that_ends_last() {
        // A possible segment at another speed inside a confident one (ADR
        // 0021), then a return 80 s after the confident one ends.
        let confident = detection(1, 100.0, 400.0, 900);
        let inside = detection(1, 200.0, 250.0, MIN_POSSIBLE_HITS);
        let returning = detection(1, 480.0, 520.0, MIN_POSSIBLE_HITS);

        let plays = group(&[confident.clone(), inside, returning]);

        assert_eq!(spans(&plays), [(1, 100.0, 520.0, 3)]);
        let one = group(&[confident, detection(1, 200.0, 250.0, MIN_POSSIBLE_HITS)]);
        assert_eq!(spans(&one), [(1, 100.0, 400.0, 2)]);
        assert_eq!(one[0].track_end_seconds(), 300.0);
    }

    #[test]
    fn a_long_gap_or_another_asset_starts_a_new_play() {
        let detections = [
            detection(1, 0.0, 300.0, MIN_HITS),
            detection(1, 391.0, 500.0, MIN_HITS),
            detection(2, 300.0, 400.0, MIN_HITS),
        ];

        let plays = group(&detections);

        assert_eq!(
            spans(&plays),
            [
                (1, 0.0, 300.0, 1),
                (2, 300.0, 400.0, 1),
                (1, 391.0, 500.0, 1)
            ]
        );
    }

    #[test]
    fn plays_with_identical_segments_are_merged() {
        let detections = [
            detection(1, 0.0, 300.0, MIN_HITS + 5),
            detection(2, 0.0, 300.0, MIN_HITS + 5),
            // Another rip of the same recording: similar, not identical.
            detection(3, 0.0, 301.0, MIN_HITS + 5),
            detection(4, 280.0, 500.0, MIN_HITS),
        ];

        let merged = merge_same_audio(group(&detections));

        let summary: Vec<(u32, Vec<u32>)> = merged
            .iter()
            .map(|same| {
                (
                    same.play.asset.0,
                    same.also.iter().map(|asset| asset.0).collect(),
                )
            })
            .collect();
        assert_eq!(summary, [(1, vec![2]), (3, vec![]), (4, vec![])]);
    }

    #[test]
    fn weak_detections_are_left_out() {
        let detections = [
            detection(1, 0.0, 300.0, MIN_HITS),
            detection(1, 320.0, 340.0, MIN_POSSIBLE_HITS - 1),
            detection(2, 100.0, 200.0, 20),
        ];

        let plays = group(&detections);

        assert_eq!(spans(&plays), [(1, 0.0, 300.0, 1)]);
    }

    proptest! {
        #[test]
        fn plays_partition_the_detections_at_their_gaps(
            raw in prop::collection::vec((0_u32..3, 0.0_f64..2000.0, 5.0_f64..200.0, 0_u32..400), 0..40)
        ) {
            let detections: Vec<Detection> = raw
                .iter()
                .map(|&(asset, start, length, hits)| detection(asset, start, start + length, hits))
                .collect();

            let plays = group(&detections);

            let kept = detections
                .iter()
                .filter(|detection| detection.evidence.confidence() >= Confidence::Possible)
                .count();
            let grouped: usize = plays.iter().map(|play| play.segments().len()).sum();
            prop_assert_eq!(grouped, kept);
            for play in &plays {
                let mut latest_end = play.start_seconds();
                for segment in play.segments() {
                    prop_assert_eq!(segment.asset, play.asset);
                    prop_assert!(segment.start_seconds - latest_end <= MAX_GAP_SECONDS);
                    prop_assert!(segment.start_seconds >= play.start_seconds());
                    prop_assert!(segment.end_seconds <= play.end_seconds());
                    latest_end = latest_end.max(segment.end_seconds);
                }
            }
            for pair in plays.windows(2) {
                prop_assert!(pair[0].start_seconds() <= pair[1].start_seconds());
            }
            for (index, earlier) in plays.iter().enumerate() {
                let next_of_same_asset = plays[index + 1..]
                    .iter()
                    .find(|later| later.asset == earlier.asset);
                if let Some(later) = next_of_same_asset {
                    prop_assert!(later.start_seconds() - earlier.end_seconds() > MAX_GAP_SECONDS);
                }
            }
        }
    }
}
