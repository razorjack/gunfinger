//! Each detection's place in its query and in its file, written beside the
//! detections of sweep and scan reports with the global `--positions`
//! (brief 110), so that the two engines' detections of one file can be
//! compared in time. Without the option no report changes, and with it
//! only this field is added.

use std::sync::OnceLock;

use gunfinger_core::search::Detection;
use serde::{Deserialize, Serialize};

static WRITTEN: OnceLock<()> = OnceLock::new();

/// Makes every later report of this process write detections' places.
pub fn write() {
    let _ = WRITTEN.set(());
}

/// Where a detection lies: the query seconds of its first and last
/// aligned hits, the file seconds of the same two hits, and its fitted
/// speed, file time per query time. A file position at query time `t` is
/// `track_start_seconds + speed x (t - start_seconds)`.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct Placed {
    pub start_seconds: f64,
    pub end_seconds: f64,
    pub track_start_seconds: f64,
    pub track_end_seconds: f64,
    pub speed: f64,
}

/// `detection`'s place, when `--positions` was given.
pub fn of(detection: &Detection) -> Option<Placed> {
    WRITTEN.get().map(|()| placed(detection))
}

fn placed(detection: &Detection) -> Placed {
    Placed {
        start_seconds: detection.start_seconds,
        end_seconds: detection.end_seconds,
        track_start_seconds: detection.track_start_seconds,
        track_end_seconds: detection.track_end_seconds,
        speed: detection.speed.0,
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use gunfinger_core::confidence::{Evidence, Pass};
    use gunfinger_core::index::AssetId;
    use gunfinger_core::speed::{Playback, SpeedRatio};

    #[test]
    fn a_place_copies_both_ends_and_the_exact_speed() {
        let detection = Detection {
            asset: AssetId(3),
            start_seconds: 12.5,
            end_seconds: 41.25,
            track_start_seconds: 80.0,
            track_end_seconds: 110.1875,
            speed: SpeedRatio(1.0525),
            playback: Playback::Turntable,
            evidence: Evidence {
                windows: 3,
                hits: 120,
                pass: Pass::Ladder,
                counted: None,
                overlapping: None,
            },
        };

        assert_eq!(
            placed(&detection),
            Placed {
                start_seconds: 12.5,
                end_seconds: 41.25,
                track_start_seconds: 80.0,
                track_end_seconds: 110.1875,
                speed: 1.0525,
            }
        );
    }

    #[test]
    fn a_detection_without_a_place_writes_no_field() {
        let found = crate::scoring::Found {
            asset: String::from("a.mp3"),
            start_seconds: 1.0,
            end_seconds: 31.0,
            speed: 1.0,
            windows: 3,
            hits: 300,
            confident: true,
            fitted: false,
            verified: None,
            counted: None,
            placed: None,
            overlapping: None,
        };

        let written = serde_json::to_string(&found).unwrap();

        assert!(!written.contains("placed"), "{written}");
    }
}
