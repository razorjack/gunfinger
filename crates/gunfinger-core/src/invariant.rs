//! The invariant engine (ADR 0026): fingerprints that a change of speed
//! leaves unchanged, after Six & Leman (2014) and Six (2021).
//!
//! The pipeline: `transform` (a constant-Q transform) -> `events` (event
//! points, kept in a peak store of the engine's own) -> `hash` (triplets
//! and their hashes) -> `index` -> `lines` (hits aligned on lines), then
//! the ladder engine's chains. One analysis of the query replaces the
//! ladder's analysis per rung.
//!
//! What the papers specify, what they leave open and the reason for each
//! of version 0's choices are in
//! `docs/research/2026-12-05-invariant-engine-design.md`.

pub mod events;
pub mod hash;
pub mod index;
mod lines;
pub mod profile;
pub mod transform;

pub use index::Index;
pub use profile::Profile;

use crate::confidence::Pass;
use crate::parallel::map_in_order;
use crate::peaks::Peak;
use crate::search::{self, Detection, WINDOW_SECONDS};
use crate::speed;
use events::extract_events_in;
use hash::{EventPoint, TripletHash, triplets};
use lines::Hit;
use transform::{Transform, step_count};

/// Steps analysed by one worker at a time: 16 s.
const BLOCK_STEPS: usize = 2000;

/// The matching settings as reports record them.
pub fn design() -> String {
    format!(
        "invariant-v0 {} window=+-{} {} slopes={}",
        hash::design(),
        index::RATIO_WINDOW,
        lines::design(),
        speed::design()
    )
}

/// A profile with its atoms made: what turns audio into event points.
pub struct FrontEnd {
    profile: Profile,
    transform: Transform,
}

impl FrontEnd {
    /// The tile must reach two steps or more to either side: the
    /// refinement reads the step on each side of a tile's neighbours.
    pub fn new(profile: Profile) -> FrontEnd {
        assert!(profile.tile_steps >= 2, "a tile of at least +-2 steps");
        FrontEnd {
            transform: Transform::new(&profile),
            profile,
        }
    }

    pub fn profile(&self) -> &Profile {
        &self.profile
    }

    /// The event points of `samples` (mono, at the profile's rate), ordered
    /// by step and then by bin, analysed a block at a time on `jobs`
    /// threads. The points do not depend on the blocks.
    pub fn events(&self, samples: &[f32], jobs: usize) -> Vec<Peak> {
        let steps = step_count(samples.len(), &self.profile);
        let blocks: Vec<usize> = (0..steps).step_by(BLOCK_STEPS).collect();
        let mut events: Vec<Peak> = map_in_order(&blocks, jobs, |&start| {
            extract_events_in(
                samples,
                &self.profile,
                &self.transform,
                start..start + BLOCK_STEPS,
            )
        })
        .into_iter()
        .flatten()
        .collect();
        // The refinement moves a point by a step at most, so across a
        // block's edge two points may come out of order.
        events.sort_by(|a, b| a.frame.total_cmp(&b.frame).then(a.bin.total_cmp(&b.bin)));
        events
    }
}

/// A fingerprint of a query: a triplet's hash with what its hits are
/// aligned by.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct Fingerprint {
    pub hash: TripletHash,
    /// The anchor's step and bin.
    pub step: u32,
    pub bin: u16,
    /// `t3 - t1` in steps.
    pub span: u32,
}

/// The fingerprints of event points (ordered by step, then bin), by the
/// rules the index is built with.
pub fn fingerprints(events: &[Peak], profile: &Profile) -> Vec<Fingerprint> {
    let points: Vec<EventPoint> = events.iter().map(EventPoint::from).collect();
    triplets(&points, profile)
        .iter()
        .map(|triplet| Fingerprint {
            hash: triplet.hash(profile),
            step: triplet.0[0].step,
            bin: triplet.0[0].bin,
            span: triplet.span(),
        })
        .collect()
}

/// Searches a query's fingerprints for the assets of `index`: every
/// near-exact hit, aligned on lines per window of query time and asset,
/// the lines chained across windows. Returns the detections strongest
/// first, their evidence `Pass::Invariant`; the caller decides which are
/// confident.
pub fn search(index: &Index, fingerprints: &[Fingerprint], profile: &Profile) -> Vec<Detection> {
    let window_steps = profile.steps(WINDOW_SECONDS);
    let mut hits: Vec<Hit> = Vec::new();
    for fingerprint in fingerprints {
        for posting in index.near(fingerprint.hash) {
            hits.push(Hit {
                asset: posting.asset(),
                window: (f64::from(fingerprint.step) / window_steps) as u32,
                query_step: fingerprint.step,
                reference_step: posting.step(),
                query_span: fingerprint.span,
                reference_span: posting.span(),
                shift_bins: i32::from(fingerprint.bin) - posting.bin() as i32,
            });
        }
    }
    let slopes: Vec<f64> = speed::ladder().iter().map(|rung| rung.speed().0).collect();
    let lines = lines::lines(&mut hits, profile, &slopes);
    search::detections_of(&lines, Pass::Invariant)
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::index::AssetId;
    use crate::library::{Asset, Timestamp};
    use crate::search::test_audio::{played, track};
    use crate::speed::Playback;
    use crate::store::{PeakRecord, PeakStore, RecordHeader, StoreError};

    /// Three octaves from 440 Hz, so that a test's frames are short: the
    /// synthetic tracks' tones lie at 200-3,500 Hz. Their bursts of pure
    /// tones keep more hashes with atoms twice version 0's length and a
    /// tile to match; the tests are of the search, not of the profile.
    const SMALL: Profile = Profile {
        lowest_hz: 440.0,
        bins: 216,
        q_of_bins_per_octave: 72,
        tile_steps: 9,
        ..Profile::VERSION_0
    };
    const RATE: u32 = 8000;

    fn asset(path: &str) -> Asset {
        Asset {
            path: path.to_owned(),
            size: 7,
            modified: Timestamp {
                seconds: 1,
                nanos: 2,
            },
        }
    }

    fn record(path: &str, samples: &[f32], front_end: &FrontEnd) -> PeakRecord {
        PeakRecord {
            header: RecordHeader {
                profile: front_end.profile().id(),
                source: asset(path),
                duration_seconds: samples.len() as f64 / f64::from(RATE),
            },
            peaks: front_end.events(samples, 2),
        }
    }

    /// Two different tracks of 40 s, indexed as assets 0 and 1.
    fn two_tracks(front_end: &FrontEnd) -> (Vec<f32>, Vec<f32>, Index) {
        let audio = track(80.0, RATE);
        let (first, second) = audio.split_at(40 * RATE as usize);
        let index = Index::build(
            &[
                record("first.mp3", first, front_end),
                record("second.mp3", second, front_end),
            ],
            &SMALL,
        )
        .unwrap();
        (first.to_vec(), second.to_vec(), index)
    }

    fn search_audio(index: &Index, samples: &[f32], front_end: &FrontEnd) -> Vec<Detection> {
        search(
            index,
            &fingerprints(&front_end.events(samples, 2), &SMALL),
            &SMALL,
        )
    }

    #[test]
    fn a_track_searched_against_itself_meets_each_fingerprint_where_it_is() {
        let front_end = FrontEnd::new(SMALL);
        let (first, _, index) = two_tracks(&front_end);

        let own = fingerprints(&front_end.events(&first, 2), &SMALL);

        assert!(own.len() > 400, "{} fingerprints", own.len());
        for fingerprint in &own {
            assert!(index.near(fingerprint.hash).iter().any(|posting| {
                posting.asset() == AssetId(0)
                    && posting.step() == fingerprint.step
                    && posting.bin() == u32::from(fingerprint.bin)
                    && posting.span() == fingerprint.span
            }));
        }
    }

    #[test]
    fn an_excerpt_at_its_own_speed_is_found_where_it_was_cut() {
        let front_end = FrontEnd::new(SMALL);
        let (_, second, index) = two_tracks(&front_end);
        // Cut off the step grid.
        let query = played(&second, 1.0, 7.0031, 25.0, RATE);

        let detections = search_audio(&index, &query, &front_end);

        let best = &detections[0];
        assert_eq!(best.asset, AssetId(1));
        assert!((best.speed.0 - 1.0).abs() < 0.002, "speed {}", best.speed.0);
        assert_eq!(best.playback, Playback::Turntable);
        assert!((best.track_start_seconds - best.start_seconds - 7.0).abs() < 0.1);
        assert_eq!(best.evidence.pass, Pass::Invariant);
        assert_eq!(best.evidence.windows, 3);
        // Synthetic tones keep far fewer hashes than music: the tests of the
        // search check a count, not the rule calibrated on the library
        // (`INVARIANT_RULE`).
        assert!(best.evidence.hits >= 12, "{:?}", best.evidence);
        assert!(detections.iter().all(|other| other.asset == AssetId(1)));
    }

    /// The profile in use, whole, from audio to a detection: the other
    /// tests of the search run on `SMALL`.
    #[test]
    fn version_0_finds_an_excerpt_at_its_own_speed_where_it_was_cut() {
        let profile = Profile::VERSION_0;
        let front_end = FrontEnd::new(profile);
        let audio = track(80.0, RATE);
        let (first, second) = audio.split_at(40 * RATE as usize);
        let index = Index::build(
            &[
                record("first.mp3", first, &front_end),
                record("second.mp3", second, &front_end),
            ],
            &profile,
        )
        .unwrap();
        let query = played(second, 1.0, 7.0031, 25.0, RATE);

        let detections = search(
            &index,
            &fingerprints(&front_end.events(&query, 2), &profile),
            &profile,
        );

        let best = &detections[0];
        assert_eq!(best.asset, AssetId(1));
        assert!((best.speed.0 - 1.0).abs() < 0.004, "speed {}", best.speed.0);
        assert!((best.track_start_seconds - best.start_seconds - 7.0).abs() < 0.1);
        assert!(best.evidence.hits >= 6, "{:?}", best.evidence);
    }

    #[test]
    fn an_excerpt_played_faster_or_slower_is_found_at_its_speed() {
        let front_end = FrontEnd::new(SMALL);
        let (first, _, index) = two_tracks(&front_end);

        for speed in [0.97, 1.06] {
            let query = played(&first, speed, 4.0, 25.0, RATE);

            let detections = search_audio(&index, &query, &front_end);

            let best = detections
                .first()
                .unwrap_or_else(|| panic!("nothing found at speed {speed}"));
            assert_eq!(best.asset, AssetId(0));
            assert!(
                (best.speed.0 - speed).abs() < 0.004,
                "speed {} for {speed}",
                best.speed.0
            );
            assert_eq!(best.playback, Playback::Turntable);
            // Query time 0 is 4 s into the track, whatever the speed.
            let track_at_start = best.track_start_seconds - speed * best.start_seconds;
            assert!((track_at_start - 4.0).abs() < 0.2, "{track_at_start} s");
            // Synthetic bursts keep few hashes under a speed change: the
            // test is of the speed and the alignment, with a floor of hits
            // far below any rule's.
            assert!(best.evidence.hits >= 6, "{:?}", best.evidence);
        }
    }

    #[test]
    fn audio_the_index_does_not_hold_gives_nothing_confident() {
        let front_end = FrontEnd::new(SMALL);
        let (first, _, index) = two_tracks(&front_end);
        let backwards: Vec<f32> = first
            .iter()
            .rev()
            .copied()
            .take(25 * RATE as usize)
            .collect();

        let detections = search_audio(&index, &backwards, &front_end);

        assert!(
            detections
                .iter()
                .all(|detection| !detection.evidence.is_confident())
        );
    }

    #[test]
    fn the_blocks_and_the_threads_do_not_change_the_event_points() {
        let front_end = FrontEnd::new(SMALL);
        let audio = track(40.0, RATE);

        let on_one = front_end.events(&audio, 1);
        let on_four = front_end.events(&audio, 4);
        let whole = extract_events_in(&audio, &SMALL, &front_end.transform, 0..usize::MAX);

        assert!(on_one.len() > 500);
        assert_eq!(on_one, on_four);
        assert_eq!(on_one, whole);
    }

    #[test]
    fn event_points_survive_the_peak_store_and_stay_out_of_the_ladders_way() {
        let front_end = FrontEnd::new(SMALL);
        let audio = track(10.0, RATE);
        let record = record("track.mp3", &audio, &front_end);
        let dir = std::env::temp_dir().join(format!("gunfinger-events-{}", std::process::id()));
        let store = PeakStore::open(&dir).unwrap();

        store.save(&record).unwrap();
        let loaded = store.load_under(&asset("track.mp3"), &SMALL.id());
        let as_ladder = store.load(&asset("track.mp3"), &crate::profile::Profile::CURRENT);
        std::fs::remove_dir_all(&dir).unwrap();

        assert!(record.peaks.len() > 100);
        assert_eq!(loaded.unwrap(), record);
        assert!(matches!(as_ladder, Err(StoreError::Stale { .. })));
    }
}
