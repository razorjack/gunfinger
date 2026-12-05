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

pub mod confirm;
pub mod events;
pub mod hash;
pub mod index;
mod lines;
pub mod profile;
pub mod transform;

pub use index::Index;
pub use lines::PitchRule;
pub use profile::Profile;

use std::collections::BTreeMap;
use std::sync::Arc;

use crate::confidence::Pass;
use crate::index::AssetId;
use crate::parallel::map_in_order;
use crate::peaks::Peak;
use crate::search::{self, Detection, Line, WINDOW_SECONDS};
use crate::speed;
use events::extract_events_in;
use hash::{EventPoint, Neighbours, TripletHash, triplets};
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

/// Opt-in changes to version 0's search (session 92); the default is
/// version 0.
#[derive(Clone, Copy, Debug, Default, PartialEq)]
pub struct Options {
    pub pitch: PitchRule,
    /// Buckets holding more postings than this are not looked up, as the
    /// ladder sets its fullest lists aside (ADR 0014); `None` looks every
    /// bucket up. `Index::fullest_cut` gives the limit for a share of the
    /// buckets in use. The limit is tested on a hash's own bucket, so it
    /// applies only to a design whose lookup reads that bucket alone
    /// (`Neighbours::None`); the search refuses any other.
    pub bucket_limit: Option<usize>,
}

impl Options {
    /// Panics when the bucket limit is combined with a hash design whose
    /// lookup also reads neighbouring buckets: the limit would test one
    /// bucket and read others.
    fn check(&self, profile: &Profile) {
        assert!(
            self.bucket_limit.is_none() || profile.hash.neighbours == Neighbours::None,
            "a bucket limit applies only to a hash design without neighbouring lookups"
        );
    }
}

/// Searches a query's fingerprints for the assets of `index`: every
/// near-exact hit, aligned on lines per window of query time and asset,
/// the lines chained across windows. Returns the detections strongest
/// first, their evidence `Pass::Invariant`; the caller decides which are
/// confident.
///
/// The windows are searched one per thread, on `jobs` threads, so that only
/// one window's hits per thread are held at once: at the NAS collection's
/// size a lookup reads thousands of postings. A line lies in one window,
/// so the detections do not depend on `jobs`.
pub fn search(
    index: &Index,
    fingerprints: &[Fingerprint],
    profile: &Profile,
    jobs: usize,
) -> Vec<Detection> {
    search_with(index, fingerprints, profile, &Options::default(), jobs)
}

/// `search` with the changes of `options`. The index and the fingerprints
/// must come from `profile`. Panics when `options` sets a bucket limit and
/// `profile`'s hash design also reads neighbouring buckets.
pub fn search_with(
    index: &Index,
    fingerprints: &[Fingerprint],
    profile: &Profile,
    options: &Options,
    jobs: usize,
) -> Vec<Detection> {
    options.check(profile);
    let lines = lines_of(index, fingerprints, profile, options, jobs);
    search::detections_of(&lines, Pass::Invariant)
}

/// The lines of a query's fingerprints, window by window on `jobs`
/// threads, sorted by asset and window.
fn lines_of(
    index: &Index,
    fingerprints: &[Fingerprint],
    profile: &Profile,
    options: &Options,
    jobs: usize,
) -> Vec<Line> {
    let slopes: Vec<f64> = speed::ladder().iter().map(|rung| rung.speed().0).collect();
    let windows = windows_of(fingerprints, profile);
    let mut lines: Vec<Line> = map_in_order(&windows, jobs, |(window, fingerprints)| {
        let mut hits = hits_of(index, fingerprints, *window, options.bucket_limit);
        lines::lines(&mut hits, profile, &slopes, options.pitch)
    })
    .into_iter()
    .flatten()
    .collect();
    // Each window's lines are in asset order; the chains read them by
    // asset, then window. The sort is stable, so the lines of one asset
    // and window keep their order, strongest first.
    lines.sort_by_key(|line| (line.asset, line.window));
    lines
}

/// A detection of the first pass with its chain confirmed (`confirm`).
#[derive(Clone, Debug, PartialEq)]
pub struct Confirmed {
    /// As the first pass found it, its evidence the first pass's.
    pub detection: Detection,
    pub check: confirm::Check,
}

impl Confirmed {
    /// The detection with the confirmed evidence in place of its hits; its
    /// windows stay the first pass's.
    pub fn confirmed_detection(&self) -> Detection {
        let mut detection = self.detection.clone();
        detection.evidence.hits = self.check.evidence();
        detection
    }
}

/// `search_with`, then the confirmation pass on each detection of
/// `min_first_hits` hits or more (`confirm::MIN_FIRST_HITS` in the
/// harness), on `jobs` threads: its chain's
/// lines checked against the event points `reference` gives for its asset
/// (`None` leaves the detection out). `events` are the query's event
/// points, the fingerprints' source, in a query of `length_steps` steps.
/// Returns the confirmed detections in the first pass's order.
#[allow(clippy::too_many_arguments)]
pub fn search_confirmed(
    index: &Index,
    events: &[Peak],
    length_steps: usize,
    fingerprints: &[Fingerprint],
    profile: &Profile,
    options: &Options,
    reference: &(dyn Fn(AssetId) -> Option<Arc<Vec<Peak>>> + Sync),
    min_first_hits: u32,
    jobs: usize,
) -> Vec<Confirmed> {
    options.check(profile);
    let lines = lines_of(index, fingerprints, profile, options, jobs);
    let candidates: Vec<(Detection, Vec<usize>)> =
        search::chained_detections_of(&lines, Pass::Invariant)
            .into_iter()
            .filter(|(detection, _)| detection.evidence.hits >= min_first_hits)
            .collect();
    let query = confirm::QueryPoints::new(events, length_steps);
    map_in_order(&candidates, jobs, |(detection, chain)| {
        let points = reference(detection.asset)?;
        let alignments: Vec<confirm::Alignment> = chain
            .iter()
            .map(|&line| {
                let line = &lines[line];
                confirm::Alignment::of_line(
                    line.window,
                    line.speed,
                    lines::invariant_steps(profile, line.offset),
                    line.playback,
                    profile,
                )
            })
            .collect();
        Some(Confirmed {
            detection: detection.clone(),
            check: confirm::check(&query, &points, &alignments, profile),
        })
    })
    .into_iter()
    .flatten()
    .collect()
}

/// The fingerprints of each window of query time that holds any, in
/// window order.
fn windows_of<'f>(
    fingerprints: &'f [Fingerprint],
    profile: &Profile,
) -> Vec<(u32, Vec<&'f Fingerprint>)> {
    let window_steps = profile.steps(WINDOW_SECONDS);
    let mut windows: BTreeMap<u32, Vec<&Fingerprint>> = BTreeMap::new();
    for fingerprint in fingerprints {
        let window = (f64::from(fingerprint.step) / window_steps) as u32;
        windows.entry(window).or_default().push(fingerprint);
    }
    windows.into_iter().collect()
}

/// The hits of the fingerprints of one window, leaving out the buckets
/// of more postings than `bucket_limit`.
fn hits_of(
    index: &Index,
    fingerprints: &[&Fingerprint],
    window: u32,
    bucket_limit: Option<usize>,
) -> Vec<Hit> {
    let mut hits = Vec::new();
    for fingerprint in fingerprints {
        if is_set_aside(index, fingerprint, bucket_limit) {
            continue;
        }
        for posting in index.near(fingerprint.hash) {
            hits.push(Hit {
                asset: posting.asset(),
                window,
                query_step: fingerprint.step,
                reference_step: posting.step(),
                query_span: fingerprint.span,
                reference_span: posting.span(),
                shift_bins: i32::from(fingerprint.bin) - posting.bin() as i32,
            });
        }
    }
    hits
}

/// Whether the bucket of `fingerprint` holds more postings than
/// `bucket_limit`, and so is not looked up.
fn is_set_aside(index: &Index, fingerprint: &Fingerprint, bucket_limit: Option<usize>) -> bool {
    bucket_limit.is_some_and(|limit| index.bucket_size(fingerprint.hash) > limit)
}

/// Groups of more hits than this are counted together in a census.
pub const CENSUS_MOST_HITS: usize = 1024;

/// How a query's hits fall on the assets of the index, window by window,
/// before any alignment: on audio the index does not hold, the chance
/// level the first filter must stand above.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Census {
    pub fingerprints: u64,
    /// The postings the query's lookups read, which are its hits.
    pub hits: u64,
    /// `groups[n]` counts the pairs of an asset and a window with `n` hits
    /// (the last entry, `CENSUS_MOST_HITS` or more); assets without a hit
    /// in a window are not counted.
    pub groups: Vec<u64>,
    /// The hits of the fullest pair, exactly.
    pub largest: u64,
}

impl Census {
    pub fn new() -> Census {
        Census {
            fingerprints: 0,
            hits: 0,
            groups: vec![0; CENSUS_MOST_HITS + 1],
            largest: 0,
        }
    }

    /// Adds another census's counts to this one's.
    pub fn add(&mut self, other: &Census) {
        self.fingerprints += other.fingerprints;
        self.hits += other.hits;
        self.largest = self.largest.max(other.largest);
        for (mine, theirs) in self.groups.iter_mut().zip(&other.groups) {
            *mine += theirs;
        }
    }
}

impl Default for Census {
    fn default() -> Census {
        Census::new()
    }
}

/// The census of a query's fingerprints, on `jobs` threads, with the
/// lookups `options.bucket_limit` leaves out counted as reading nothing.
/// The index and the fingerprints must come from `profile`; panics as
/// `search_with` does.
pub fn census(
    index: &Index,
    fingerprints: &[Fingerprint],
    profile: &Profile,
    options: &Options,
    jobs: usize,
) -> Census {
    options.check(profile);
    let windows = windows_of(fingerprints, profile);
    let mut total = Census::new();
    for counted in map_in_order(&windows, jobs, |(_, fingerprints)| {
        let mut census = Census::new();
        let mut assets: Vec<AssetId> = Vec::new();
        for fingerprint in fingerprints {
            census.fingerprints += 1;
            if is_set_aside(index, fingerprint, options.bucket_limit) {
                continue;
            }
            assets.extend(
                index
                    .near(fingerprint.hash)
                    .iter()
                    .map(|posting| posting.asset()),
            );
        }
        census.hits = assets.len() as u64;
        assets.sort_unstable();
        for group in assets.chunk_by(|a, b| a == b) {
            census.groups[group.len().min(CENSUS_MOST_HITS)] += 1;
            census.largest = census.largest.max(group.len() as u64);
        }
        census
    }) {
        total.add(&counted);
    }
    total
}

#[cfg(test)]
mod tests {
    use super::*;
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
            1,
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
            1,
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
    fn a_play_at_another_speed_confirms_most_of_its_points_and_its_decoys_few() {
        // Synthetic bursts keep few hashes under a speed change (the
        // search's tests above): a lower bound below the harness's.
        const FEW_HITS: u32 = 4;
        let front_end = FrontEnd::new(SMALL);
        let audio = track(80.0, RATE);
        let (first, second) = audio.split_at(40 * RATE as usize);
        let records = [
            record("first.mp3", first, &front_end),
            record("second.mp3", second, &front_end),
        ];
        let index = Index::build(&records, &SMALL).unwrap();
        let reference = |asset: AssetId| Some(Arc::new(records[asset.0 as usize].peaks.clone()));

        for (speed, playback) in [(1.04, Playback::Turntable), (0.97, Playback::Turntable)] {
            let query = played(first, speed, 4.0, 25.0, RATE);
            let events = front_end.events(&query, 2);
            let length = step_count(query.len(), &SMALL);
            let fingerprints = fingerprints(&events, &SMALL);

            let confirmed = search_confirmed(
                &index,
                &events,
                length,
                &fingerprints,
                &SMALL,
                &Options::default(),
                &reference,
                FEW_HITS,
                2,
            );

            let best = &confirmed[0];
            assert_eq!(best.detection.asset, AssetId(0));
            assert_eq!(best.detection.playback, playback);
            let check = &best.check;
            let share = f64::from(check.confirmed()) / f64::from(check.eligible());
            let chance: f64 = check
                .lines
                .iter()
                .map(confirm::LineCheck::chance_share)
                .sum::<f64>()
                / check.lines.len() as f64;
            assert!(check.eligible() > 300, "{speed}: {check:?}");
            assert!(share > 0.6, "{speed}: share {share}");
            assert!(chance < 0.15, "{speed}: chance {chance}");
            let evidence = best.confirmed_detection().evidence;
            assert_eq!(evidence.hits, check.evidence());
            assert_eq!(evidence.windows, best.detection.evidence.windows);
            assert!(
                evidence.hits > 5 * best.detection.evidence.hits,
                "{speed}: {evidence:?}"
            );
            // Only detections of the lower bound's hits or more are
            // confirmed.
            let first_pass = search(&index, &fingerprints, &SMALL, 2);
            let kept = first_pass
                .iter()
                .filter(|found| found.evidence.hits >= FEW_HITS)
                .count();
            assert_eq!(confirmed.len(), kept);
            assert_eq!(best.detection, first_pass[0]);
        }
    }

    #[test]
    fn the_threads_do_not_change_the_detections() {
        let front_end = FrontEnd::new(SMALL);
        let (first, second, index) = two_tracks(&front_end);
        // Both tracks and a stretch of neither, over several windows.
        let mut query = played(&first, 1.03, 3.0, 30.0, RATE);
        query.extend(first.iter().rev().take(12 * RATE as usize));
        query.extend(played(&second, 0.98, 5.0, 25.0, RATE));
        let fingerprints = fingerprints(&front_end.events(&query, 2), &SMALL);

        let on_one = search(&index, &fingerprints, &SMALL, 1);
        let on_four = search(&index, &fingerprints, &SMALL, 4);

        // Version 0's search: every hit of the query at once.
        let slopes: Vec<f64> = speed::ladder().iter().map(|rung| rung.speed().0).collect();
        let mut every_hit: Vec<Hit> = windows_of(&fingerprints, &SMALL)
            .iter()
            .flat_map(|(window, fingerprints)| hits_of(&index, fingerprints, *window, None))
            .collect();
        let at_once = search::detections_of(
            &lines::lines(&mut every_hit, &SMALL, &slopes, PitchRule::Free),
            Pass::Invariant,
        );

        assert!(on_one.iter().any(|found| found.asset == AssetId(0)));
        assert!(on_one.iter().any(|found| found.asset == AssetId(1)));
        assert_eq!(on_one, at_once);
        assert_eq!(on_four, at_once);
    }

    #[test]
    fn the_default_options_are_version_0s_search() {
        let front_end = FrontEnd::new(SMALL);
        let (first, _, index) = two_tracks(&front_end);
        let query = played(&first, 1.03, 3.0, 25.0, RATE);
        let fingerprints = fingerprints(&front_end.events(&query, 2), &SMALL);

        let with_defaults = search_with(&index, &fingerprints, &SMALL, &Options::default(), 2);

        assert_eq!(with_defaults, search(&index, &fingerprints, &SMALL, 2));
        assert_eq!(Options::default().pitch, PitchRule::Free);
        assert_eq!(Options::default().bucket_limit, None);
    }

    #[test]
    fn a_turntable_play_is_found_with_the_pitch_tied_to_its_speed() {
        let front_end = FrontEnd::new(SMALL);
        let (first, _, index) = two_tracks(&front_end);
        let query = played(&first, 0.97, 4.0, 25.0, RATE);
        let fingerprints = fingerprints(&front_end.events(&query, 2), &SMALL);
        let tied = Options {
            pitch: PitchRule::Tied,
            ..Options::default()
        };

        let free = search(&index, &fingerprints, &SMALL, 1);
        let found = search_with(&index, &fingerprints, &SMALL, &tied, 1);

        assert_eq!(found[0].asset, AssetId(0));
        assert_eq!(found[0].playback, Playback::Turntable);
        assert!((found[0].speed.0 - 0.97).abs() < 0.004);
        assert!(found[0].evidence.hits >= free[0].evidence.hits * 9 / 10);
    }

    #[test]
    fn buckets_above_the_limit_are_not_looked_up() {
        let front_end = FrontEnd::new(SMALL);
        let (first, _, index) = two_tracks(&front_end);
        let query = played(&first, 1.0, 2.0, 25.0, RATE);
        let fingerprints = fingerprints(&front_end.events(&query, 2), &SMALL);
        let limit = index.fullest_cut(0.5).unwrap();
        let window = windows_of(&fingerprints, &SMALL);

        let kept = hits_of(&index, &window[0].1, window[0].0, Some(limit));
        let every = hits_of(&index, &window[0].1, window[0].0, None);

        assert!(kept.len() < every.len());
        let looked_up: usize = window[0]
            .1
            .iter()
            .filter(|fingerprint| index.bucket_size(fingerprint.hash) <= limit)
            .map(|fingerprint| index.near(fingerprint.hash).len())
            .sum();
        assert_eq!(kept.len(), looked_up);
    }

    #[test]
    #[should_panic(expected = "without neighbouring lookups")]
    fn a_bucket_limit_with_neighbouring_lookups_is_refused() {
        let neighbours = Profile {
            hash: hash::Design {
                neighbours: Neighbours::IntervalsAndBand,
                ..hash::Design::VERSION_0
            },
            ..SMALL
        };
        let options = Options {
            bucket_limit: Some(10),
            ..Options::default()
        };
        let front_end = FrontEnd::new(SMALL);
        let (first, _, index) = two_tracks(&front_end);
        let query = played(&first, 1.0, 2.0, 25.0, RATE);
        let fingerprints = fingerprints(&front_end.events(&query, 2), &SMALL);

        search_with(&index, &fingerprints, &neighbours, &options, 1);
    }

    #[test]
    #[should_panic(expected = "without neighbouring lookups")]
    fn a_census_refuses_a_bucket_limit_with_neighbouring_lookups() {
        let neighbours = Profile {
            hash: hash::Design {
                neighbours: Neighbours::IntervalsAndBand,
                ..hash::Design::VERSION_0
            },
            ..SMALL
        };
        let options = Options {
            bucket_limit: Some(10),
            ..Options::default()
        };
        let front_end = FrontEnd::new(SMALL);
        let (_, _, index) = two_tracks(&front_end);

        census(&index, &[], &neighbours, &options, 1);
    }

    #[test]
    fn a_census_counts_each_assets_hits_per_window() {
        let front_end = FrontEnd::new(SMALL);
        let (first, _, index) = two_tracks(&front_end);
        let query = played(&first, 1.0, 2.0, 25.0, RATE);
        let fingerprints = fingerprints(&front_end.events(&query, 2), &SMALL);

        let census = census(&index, &fingerprints, &SMALL, &Options::default(), 2);

        let read: usize = fingerprints
            .iter()
            .map(|fingerprint| index.near(fingerprint.hash).len())
            .sum();
        assert_eq!(census.fingerprints, fingerprints.len() as u64);
        assert_eq!(census.hits, read as u64);
        let counted: u64 = census
            .groups
            .iter()
            .enumerate()
            .map(|(hits, &groups)| hits as u64 * groups)
            .sum();
        assert_eq!(counted, census.hits);
        let fullest = census.groups.iter().rposition(|&count| count > 0).unwrap();
        assert_eq!(census.largest, fullest as u64);
        // 25 s span three windows, and the track's own asset has hits in
        // each; the other asset may have some by chance.
        let groups: u64 = census.groups.iter().sum();
        assert!((3..=6).contains(&groups), "{groups} groups");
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
