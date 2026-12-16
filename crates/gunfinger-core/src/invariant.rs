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
pub mod probe;
pub mod profile;
pub mod transform;

pub use crate::search::ChainWindow;
pub use index::Index;
pub use lines::PitchRule;
pub use profile::Profile;

use std::collections::BTreeMap;

use crate::confidence::Pass;
use crate::index::AssetId;
use crate::parallel::map_in_order;
use crate::peaks::Peak;
use crate::search::{self, Detection, Line, WINDOW_SECONDS};
use crate::speed;
use events::{by_whole_place, extract_events_in};
use hash::{EventPoint, Neighbours, TripletHash, triplets};
use lines::{Fit, Hit, SpanTable};
use probe::{Counter, Stage};
use transform::{Transform, step_count};

/// Steps analysed by one worker at a time: 16 s.
const BLOCK_STEPS: usize = 2000;

/// The matching settings with the hash design `hash` as reports record
/// them: results made under another design are not comparable. The text
/// starts as version 0's did, so version 0's reports keep it.
pub fn design(hash: &hash::Design) -> String {
    format!(
        "invariant-v0 {} window=+-{} {} slopes={}",
        hash.id(),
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
    /// refinement reads the step on each side of a tile's neighbours, and
    /// the refinement below the grid one step further.
    pub fn new(profile: Profile) -> FrontEnd {
        assert!(profile.tile_steps >= 2, "a tile of at least +-2 steps");
        assert!(
            profile.refinement == profile::Refinement::Whole || profile.tile_steps >= 3,
            "a refined profile needs a tile of at least +-3 steps"
        );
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
        events.sort_by(by_whole_place);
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

/// The speeds a search fits lines at.
#[derive(Clone, Copy, Debug, Default, PartialEq)]
pub enum SpeedRange {
    /// The ladder's 41 speeds, 0.92 to 1.08 (`speed::ladder`), each tried
    /// at every asset and window: versions 0 and 1.
    #[default]
    Ladder,
    /// The ladder's grid extended over a range (brief 100). At each asset
    /// and window only the speeds that the time factors of enough hits
    /// admit are tried (`lines::Fit::AdmittedSlopes`), which finds the
    /// lines that trying every speed of the grid would.
    Wider(SpeedGrid),
}

/// The speeds of the ladder's grid, a step (0.4%) apart, from `slowest`
/// to `fastest`: rungs counted from the ladder's first speed, negative
/// below it, so that the speeds within 0.92 to 1.08 are the ladder's.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct SpeedGrid {
    slowest: f64,
    fastest: f64,
    first_rung: i32,
    last_rung: i32,
}

impl SpeedGrid {
    /// Speeds outside this span are refused: a turntable reaches about
    /// ±50%, and the grid stays a few hundred speeds long.
    pub const BOUNDS: (f64, f64) = (0.5, 2.0);

    /// The grid's speeds from `slowest` to `fastest`, both within
    /// `BOUNDS`, `slowest` below `fastest`, with at least one speed of
    /// the grid between them.
    pub fn new(slowest: f64, fastest: f64) -> Result<SpeedGrid, String> {
        let (lowest, highest) = SpeedGrid::BOUNDS;
        let within = |speed: f64| (lowest..=highest).contains(&speed);
        if !(within(slowest) && within(fastest) && slowest < fastest) {
            return Err(format!(
                "speeds from {slowest} to {fastest}: give two speeds from {lowest} to {highest}, the slower first"
            ));
        }
        let ladder_first = ladder_speeds()[0];
        // Nominal rungs, with a margin for the division's rounding only.
        let rung = |speed: f64| (speed - ladder_first) / speed::STEP;
        let first_rung = (rung(slowest) - 1e-9).ceil() as i32;
        let last_rung = (rung(fastest) + 1e-9).floor() as i32;
        if first_rung > last_rung {
            return Err(format!(
                "no speed of the grid ({} apart from {ladder_first}) lies from {slowest} to {fastest}",
                speed::STEP
            ));
        }
        Ok(SpeedGrid {
            slowest,
            fastest,
            first_rung,
            last_rung,
        })
    }

    /// The grid's speeds, slowest first, as `speed::ladder_with_extra_rungs`
    /// computes them.
    fn speeds(self) -> Vec<f64> {
        let ladder_rungs = ladder_speeds().len() as i32;
        let extra = (-self.first_rung)
            .max(self.last_rung - (ladder_rungs - 1))
            .max(0);
        let wide: Vec<f64> = speed::ladder_with_extra_rungs(extra as u32)
            .iter()
            .map(|rung| rung.speed().0)
            .collect();
        // `wide[0]` is rung `-extra`.
        let at = |rung: i32| (rung + extra) as usize;
        wide[at(self.first_rung)..=at(self.last_rung)].to_vec()
    }
}

/// The ladder's speeds, slowest first.
fn ladder_speeds() -> Vec<f64> {
    speed::ladder().iter().map(|rung| rung.speed().0).collect()
}

impl SpeedRange {
    /// The slopes tried, slowest first, and how a group of hits is fitted
    /// at them.
    fn slopes(self) -> (Vec<f64>, Fit) {
        match self {
            SpeedRange::Ladder => (ladder_speeds(), Fit::EverySlope),
            SpeedRange::Wider(grid) => (grid.speeds(), Fit::AdmittedSlopes),
        }
    }

    /// The range as reports record it beside `design`; `None` for the
    /// ladder's, so that version 0's and 1's design texts stay as they
    /// were.
    pub fn design(self) -> Option<String> {
        match self {
            SpeedRange::Ladder => None,
            SpeedRange::Wider(grid) => Some(format!(
                "speeds={}..{}/{} fit=admitted",
                grid.slowest,
                grid.fastest,
                speed::STEP
            )),
        }
    }
}

/// Opt-in changes to version 0's search (session 92); the default is
/// version 0.
#[derive(Clone, Copy, Debug, Default, PartialEq)]
pub struct Options {
    pub pitch: PitchRule,
    /// The speeds lines are fitted at (brief 100); the ladder's by default.
    pub speeds: SpeedRange,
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

/// Panics when `index` was built under another profile than `profile` in
/// any value that shapes its postings or hashes: the quota or the
/// refinement. Its postings are then not those
/// `profile`'s design makes, and reports would name a design the search
/// did not use. Panics too when `profile` refines its event points and
/// looks neighbouring classes up: the flags are set from whole bins and
/// the classes from refined places, so a flag may name a class below 0.
fn check_profile(index: &Index, profile: &Profile) {
    assert!(
        profile.refinement == profile::Refinement::Whole
            || profile.hash.neighbours == Neighbours::None,
        "refined event points are looked up without neighbouring classes"
    );
    assert_eq!(
        index.quota(),
        profile.hash.quota,
        "an index built under one quota is searched under another"
    );
    assert_eq!(
        index.refinement(),
        profile.refinement,
        "an index of one refinement is searched under another"
    );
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
/// must come from `profile`. Panics when the index was built under another
/// quota or refinement, when `profile` refines its event points and reads
/// neighbouring buckets (`check_profile`), and when `options` sets a bucket
/// limit and `profile`'s hash design also reads neighbouring buckets.
pub fn search_with(
    index: &Index,
    fingerprints: &[Fingerprint],
    profile: &Profile,
    options: &Options,
    jobs: usize,
) -> Vec<Detection> {
    search_traced(index, fingerprints, profile, options, jobs)
        .into_iter()
        .map(|(detection, _)| detection)
        .collect()
}

/// `search_with`, each detection with its chain's lines in window order:
/// the same detections in the same order, and the hits each holds in each
/// window (brief 105). Panics as `search_with` does.
pub fn search_traced(
    index: &Index,
    fingerprints: &[Fingerprint],
    profile: &Profile,
    options: &Options,
    jobs: usize,
) -> Vec<(Detection, Vec<ChainWindow>)> {
    search_on_grid(index, fingerprints, profile, options, jobs, 0.0).0
}

/// One line of a search before chaining (brief 116): the asset, the
/// window of query time on the search's grid, the line's slope and
/// offset, its hits and the query time of its first and last hit. The
/// reference time the line predicts at query time `t` seconds is
/// `speed * t + offset_seconds`.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct TracedLine {
    pub asset: AssetId,
    pub window: u32,
    pub speed: f64,
    pub offset_seconds: f64,
    pub hits: u32,
    pub first_seconds: f64,
    pub last_seconds: f64,
}

/// `search_traced` with the windows of query time moved `offset_seconds`
/// earlier (brief 116): window `w` holds the query's seconds from
/// `10 w - offset_seconds` to `10 (w + 1) - offset_seconds`, so that an
/// offset of 5 s fits a second grid between the first's boundaries. Also
/// returns every line the search fitted, in asset and window order,
/// before chains take them. With an offset of 0, the detections are
/// `search_traced`'s. Panics as `search_with` does, and when the offset
/// is negative or not below a window.
pub fn search_traced_on_grid(
    index: &Index,
    fingerprints: &[Fingerprint],
    profile: &Profile,
    options: &Options,
    jobs: usize,
    offset_seconds: f64,
) -> (Vec<(Detection, Vec<ChainWindow>)>, Vec<TracedLine>) {
    assert!(
        (0.0..WINDOW_SECONDS).contains(&offset_seconds),
        "a grid's offset lies within one window"
    );
    let (detections, lines) =
        search_on_grid(index, fingerprints, profile, options, jobs, offset_seconds);
    let ladder = crate::profile::Profile::CURRENT;
    let traced = lines
        .iter()
        .map(|line| TracedLine {
            asset: line.asset,
            window: line.window,
            speed: line.speed,
            offset_seconds: ladder.seconds(line.offset),
            hits: line.hits,
            first_seconds: ladder.seconds(line.first),
            last_seconds: ladder.seconds(line.last),
        })
        .collect();
    (detections, traced)
}

fn search_on_grid(
    index: &Index,
    fingerprints: &[Fingerprint],
    profile: &Profile,
    options: &Options,
    jobs: usize,
    offset_seconds: f64,
) -> (Vec<(Detection, Vec<ChainWindow>)>, Vec<Line>) {
    check_profile(index, profile);
    options.check(profile);
    let (slopes, fit) = options.speeds.slopes();
    let timer = probe::start(Stage::SpanTable);
    let spans = SpanTable::new(&slopes);
    timer.stop();
    let timer = probe::start(Stage::Windows);
    let windows = windows_of(fingerprints, profile, offset_seconds);
    timer.stop();
    let gains = probe::line_gains();
    let mut lines: Vec<Line> = map_in_order(&windows, jobs, |(window, fingerprints)| {
        let mut hits = hits_of(index, fingerprints, *window, options.bucket_limit, &spans);
        let lines = lines::lines(&mut hits, profile, &spans, fit, options.pitch);
        gains.collect_this_threads();
        probe::flush();
        lines
    })
    .into_iter()
    .flatten()
    .collect();
    let timer = probe::start(Stage::Chains);
    // Each window's lines are in asset order; the chains read them by
    // asset, then window. The sort is stable, so the lines of one asset
    // and window keep their order, strongest first.
    lines.sort_by_key(|line| (line.asset, line.window));
    let detections = search::traced_detections_of(&lines, Pass::Invariant);
    timer.stop();
    gains.count_detections(&detections);
    probe::flush();
    (detections, lines)
}

/// The fingerprints of each window of query time that holds any, in
/// window order, the windows moved `offset_seconds` earlier.
fn windows_of<'f>(
    fingerprints: &'f [Fingerprint],
    profile: &Profile,
    offset_seconds: f64,
) -> Vec<(u32, Vec<&'f Fingerprint>)> {
    let window_steps = profile.steps(WINDOW_SECONDS);
    let offset_steps = profile.steps(offset_seconds);
    let mut windows: BTreeMap<u32, Vec<&Fingerprint>> = BTreeMap::new();
    for fingerprint in fingerprints {
        let window = ((f64::from(fingerprint.step) + offset_steps) / window_steps) as u32;
        windows.entry(window).or_default().push(fingerprint);
    }
    windows.into_iter().collect()
}

/// The hits of the fingerprints of one window that can lie on a line at
/// one of the slopes searched (`spans`), leaving out the buckets of more
/// postings than `bucket_limit`.
fn hits_of(
    index: &Index,
    fingerprints: &[&Fingerprint],
    window: u32,
    bucket_limit: Option<usize>,
    spans: &SpanTable,
) -> Vec<Hit> {
    let mut hits = Vec::new();
    for fingerprint in fingerprints {
        probe::count(Counter::Fingerprints, 1);
        let timer = probe::start(Stage::Lookups);
        let near =
            (!is_set_aside(index, fingerprint, bucket_limit)).then(|| index.near(fingerprint.hash));
        timer.stop();
        let Some(near) = near else {
            continue;
        };
        probe::count(Counter::Lookups, 1);
        let read = near.len();
        probe::count(Counter::Postings, read);
        let timer = probe::start(Stage::Materialise);
        let before = hits.len();
        for posting in near {
            if !spans.admits_any(fingerprint.span, posting.span()) {
                continue;
            }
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
        let made = hits.len() - before;
        probe::count(Counter::Hits, made);
        probe::count(Counter::HitsAgreeingWithNoSlope, read - made);
        timer.stop();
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
    check_profile(index, profile);
    options.check(profile);
    let windows = windows_of(fingerprints, profile, 0.0);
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
        let spans = SpanTable::new(&ladder_speeds());
        let mut every_hit: Vec<Hit> = windows_of(&fingerprints, &SMALL, 0.0)
            .iter()
            .flat_map(|(window, fingerprints)| hits_of(&index, fingerprints, *window, None, &spans))
            .collect();
        let at_once = search::detections_of(
            &lines::lines(
                &mut every_hit,
                &SMALL,
                &spans,
                Fit::EverySlope,
                PitchRule::Free,
            ),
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
        assert_eq!(Options::default().speeds, SpeedRange::Ladder);
        assert_eq!(SpeedRange::Ladder.design(), None);
    }

    #[test]
    fn a_wider_range_holds_the_ladders_speeds_and_reaches_its_ends() {
        let ladder: Vec<f64> = speed::ladder().iter().map(|rung| rung.speed().0).collect();
        let (on_ladder, fit) = SpeedRange::Ladder.slopes();
        assert_eq!(
            (on_ladder.as_slice(), fit),
            (ladder.as_slice(), Fit::EverySlope)
        );

        let same = SpeedRange::Wider(SpeedGrid::new(0.92, 1.08).unwrap());
        assert_eq!(same.slopes(), (ladder.clone(), Fit::AdmittedSlopes));

        let wider = SpeedRange::Wider(SpeedGrid::new(0.8, 1.25).unwrap());
        let (grid, fit) = wider.slopes();
        assert_eq!(fit, Fit::AdmittedSlopes);
        assert_eq!(grid.len(), 113);
        // 1.25 lies between two of the grid's speeds: the last is 1.248.
        assert!((grid[0] - 0.8).abs() < 1e-9 && (grid[112] - 1.248).abs() < 1e-9);
        assert!(grid.is_sorted());
        // The ladder's speeds, bit for bit, in their place.
        assert_eq!(&grid[30..71], ladder.as_slice());
        assert_eq!(
            wider.design().as_deref(),
            Some("speeds=0.8..1.25/0.004 fit=admitted")
        );
    }

    #[test]
    fn a_grid_holds_only_speeds_within_its_range_and_at_least_one() {
        let speeds = |slowest, fastest| SpeedGrid::new(slowest, fastest).map(SpeedGrid::speeds);
        // No speed of the grid between 0.801 and 0.803.
        assert!(speeds(0.801, 0.803).is_err());
        // 0.92 lies below the range's start, 0.924 at its end.
        let one = speeds(0.9200000005, 0.924).unwrap();
        assert_eq!(one.len(), 1);
        assert!((one[0] - 0.924).abs() < 1e-9);
        for refused in [
            (0.8, f64::MAX),
            (0.4, 1.2),
            (1.2, 0.8),
            (1.0, 1.0),
            (f64::NAN, 1.2),
        ] {
            assert!(SpeedGrid::new(refused.0, refused.1).is_err(), "{refused:?}");
        }
        let widest = speeds(0.5, 2.0).unwrap();
        assert_eq!(widest.len(), 376);
        assert!((widest[0] - 0.5).abs() < 1e-9 && (widest[375] - 2.0).abs() < 1e-9);
    }

    #[test]
    fn a_wider_range_over_the_ladders_speeds_finds_what_the_ladder_finds() {
        let front_end = FrontEnd::new(SMALL);
        let (first, second, index) = two_tracks(&front_end);
        let mut query = played(&first, 1.03, 3.0, 30.0, RATE);
        query.extend(played(&second, 0.98, 5.0, 25.0, RATE));
        let fingerprints = fingerprints(&front_end.events(&query, 2), &SMALL);
        let same = Options {
            speeds: SpeedRange::Wider(SpeedGrid::new(0.92, 1.08).unwrap()),
            ..Options::default()
        };

        let on_ladder = search(&index, &fingerprints, &SMALL, 2);
        let admitted = search_with(&index, &fingerprints, &SMALL, &same, 2);

        assert!(on_ladder.iter().any(|found| found.asset == AssetId(0)));
        assert!(on_ladder.iter().any(|found| found.asset == AssetId(1)));
        assert_eq!(admitted, on_ladder);
    }

    #[test]
    fn an_excerpt_played_past_the_ladder_is_found_only_with_a_wider_range() {
        let front_end = FrontEnd::new(SMALL);
        let (first, _, index) = two_tracks(&front_end);
        let wider = Options {
            speeds: SpeedRange::Wider(SpeedGrid::new(0.8, 1.25).unwrap()),
            ..Options::default()
        };

        // The synthetic tracks keep fewer hashes when slowed (none at 0.95
        // on the ladder), so the test plays them faster.
        for speed in [1.1, 1.2] {
            let query = played(&first, speed, 4.0, 25.0, RATE);
            let fingerprints = fingerprints(&front_end.events(&query, 2), &SMALL);
            let at_speed = |found: &&Detection| {
                found.asset == AssetId(0) && (found.speed.0 - speed).abs() < 0.004
            };

            let on_ladder = search(&index, &fingerprints, &SMALL, 1);
            let found = search_with(&index, &fingerprints, &SMALL, &wider, 1);

            assert!(!on_ladder.iter().any(|found| at_speed(&found)), "{speed}");
            let best = found
                .first()
                .unwrap_or_else(|| panic!("nothing found at speed {speed}"));
            assert!(at_speed(&best), "{best:?} for {speed}");
            assert_eq!(best.playback, Playback::Turntable);
            let track_at_start = best.track_start_seconds - speed * best.start_seconds;
            assert!((track_at_start - 4.0).abs() < 0.2, "{track_at_start} s");
            assert!(best.evidence.hits >= 6, "{:?}", best.evidence);
        }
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
    fn the_grid_at_no_offset_gives_the_search_s_detections() {
        let front_end = FrontEnd::new(SMALL);
        let (first, _, index) = two_tracks(&front_end);
        let query = played(&first, 1.0, 3.0, 25.0, RATE);
        let fingerprints = fingerprints(&front_end.events(&query, 2), &SMALL);
        let options = Options::default();

        let traced = search_traced(&index, &fingerprints, &SMALL, &options, 2);
        let (on_grid, lines) =
            search_traced_on_grid(&index, &fingerprints, &SMALL, &options, 2, 0.0);

        assert_eq!(on_grid, traced);
        // Every chain's line is among the lines, at its window and hits.
        for (_, windows) in &traced {
            for window in windows {
                assert!(lines.iter().any(|line| line.window == window.window
                    && line.hits == window.hits
                    && line.first_seconds == window.start_seconds
                    && line.last_seconds == window.end_seconds));
            }
        }
        assert!(
            lines
                .windows(2)
                .all(|pair| (pair[0].asset, pair[0].window) <= (pair[1].asset, pair[1].window))
        );
    }

    #[test]
    fn a_grid_offset_moves_each_window_s_boundaries_earlier() {
        let steps = |seconds: f64| SMALL.steps(seconds) as u32;
        let at = |step| Fingerprint {
            hash: TripletHash(0),
            step,
            span: 20,
            bin: 0,
        };
        let fingerprints = [
            at(steps(1.0)),
            at(steps(4.9)),
            at(steps(5.1)),
            at(steps(14.9)),
            at(steps(15.1)),
        ];

        let windows = |offset| -> Vec<(u32, usize)> {
            windows_of(&fingerprints, &SMALL, offset)
                .into_iter()
                .map(|(window, held)| (window, held.len()))
                .collect()
        };

        assert_eq!(windows(0.0), vec![(0, 3), (1, 2)]);
        assert_eq!(windows(5.0), vec![(0, 2), (1, 2), (2, 1)]);
    }

    #[test]
    fn a_line_predicts_the_reference_time_of_its_play() {
        let front_end = FrontEnd::new(SMALL);
        let (first, _, index) = two_tracks(&front_end);
        // From 4 s of the track at speed 0.97: query time t plays the
        // track's 4 + 0.97 t.
        let query = played(&first, 0.97, 4.0, 25.0, RATE);
        let fingerprints = fingerprints(&front_end.events(&query, 2), &SMALL);

        let (_, lines) =
            search_traced_on_grid(&index, &fingerprints, &SMALL, &Options::default(), 2, 5.0);

        let strongest = lines
            .iter()
            .filter(|line| line.asset == AssetId(0))
            .max_by_key(|line| line.hits)
            .unwrap();
        let t = (strongest.first_seconds + strongest.last_seconds) / 2.0;
        let predicted = strongest.speed * t + strongest.offset_seconds;
        assert!((predicted - (4.0 + 0.97 * t)).abs() < 0.1, "{predicted}");
    }

    #[test]
    #[should_panic(expected = "within one window")]
    fn a_grid_offset_of_a_window_is_refused() {
        let front_end = FrontEnd::new(SMALL);
        let (_, _, index) = two_tracks(&front_end);
        search_traced_on_grid(&index, &[], &SMALL, &Options::default(), 1, WINDOW_SECONDS);
    }

    #[test]
    fn buckets_above_the_limit_are_not_looked_up() {
        let front_end = FrontEnd::new(SMALL);
        let (first, _, index) = two_tracks(&front_end);
        let query = played(&first, 1.0, 2.0, 25.0, RATE);
        let fingerprints = fingerprints(&front_end.events(&query, 2), &SMALL);
        let limit = index.fullest_cut(0.5).unwrap();
        let window = windows_of(&fingerprints, &SMALL, 0.0);

        let spans = SpanTable::new(&ladder_speeds());
        let kept = hits_of(&index, &window[0].1, window[0].0, Some(limit), &spans);
        let every = hits_of(&index, &window[0].1, window[0].0, None, &spans);

        assert!(kept.len() < every.len());
        let looked_up: usize = window[0]
            .1
            .iter()
            .filter(|fingerprint| index.bucket_size(fingerprint.hash) <= limit)
            .map(|fingerprint| {
                index
                    .near(fingerprint.hash)
                    .iter()
                    .filter(|posting| spans.admits_any(fingerprint.span, posting.span()))
                    .count()
            })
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
    fn an_index_records_its_quota_and_a_denser_one_holds_more_postings() {
        let front_end = FrontEnd::new(SMALL);
        let (_, _, index) = two_tracks(&front_end);
        let denser = Profile {
            hash: hash::Design {
                quota: 60,
                ..SMALL.hash
            },
            ..SMALL
        };
        let audio = track(80.0, RATE);
        let (first, second) = audio.split_at(40 * RATE as usize);
        let denser_index = Index::build(
            &[
                record("first.mp3", first, &front_end),
                record("second.mp3", second, &front_end),
            ],
            &denser,
        )
        .unwrap();

        assert_eq!(index.quota(), 20);
        assert_eq!(denser_index.quota(), 60);
        assert!(denser_index.posting_count() > index.posting_count());
    }

    #[test]
    #[should_panic(expected = "built under one quota is searched under another")]
    fn a_search_refuses_an_index_built_under_another_quota() {
        let front_end = FrontEnd::new(SMALL);
        let (first, _, index) = two_tracks(&front_end);
        let denser = Profile {
            hash: hash::Design {
                quota: 40,
                ..SMALL.hash
            },
            ..SMALL
        };
        let fingerprints = fingerprints(&front_end.events(&first, 2), &denser);

        search(&index, &fingerprints, &denser, 1);
    }

    #[test]
    fn a_profile_with_whole_places_hashes_its_refined_twins_points_as_its_own() {
        // Brief 123: one store of refined places can serve both readings.
        let audio = track(40.0, RATE);
        for upper in [
            profile::Upper::Alike,
            profile::Upper::PooledSteps { analyses: 3 },
        ] {
            let whole = Profile { upper, ..SMALL };
            let refined = Profile {
                refinement: profile::Refinement::Parabola,
                ..whole
            };
            let own = FrontEnd::new(whole).events(&audio, 2);
            let twin = FrontEnd::new(refined).events(&audio, 2);
            let rounded: Vec<Peak> = twin
                .iter()
                .map(|point| Peak {
                    frame: point.frame.round(),
                    bin: point.bin.round(),
                    magnitude: point.magnitude,
                })
                .collect();
            let reference = |events: &[Peak]| -> Vec<(TripletHash, u32, u16, u32)> {
                let points: Vec<EventPoint> = events.iter().map(EventPoint::from).collect();
                hash::reference_triplets(&points, &whole)
                    .iter()
                    .map(|triplet| {
                        let anchor = triplet.0[0];
                        (
                            triplet.hash(&whole),
                            anchor.step,
                            anchor.bin,
                            triplet.span(),
                        )
                    })
                    .collect()
            };

            assert!(own.len() > 100, "{upper:?}");
            assert!(
                twin.iter()
                    .filter(|point| point.frame.fract() != 0.0 && point.bin.fract() != 0.0)
                    .count()
                    > own.len() / 2,
                "{upper:?}"
            );
            assert_eq!(rounded, own, "{upper:?}");
            assert_eq!(
                fingerprints(&twin, &whole),
                fingerprints(&own, &whole),
                "{upper:?}"
            );
            assert_eq!(reference(&twin), reference(&own), "{upper:?}");
        }
    }

    #[test]
    #[should_panic(expected = "an index of one refinement is searched under another")]
    fn a_search_refuses_an_index_of_another_refinement() {
        let front_end = FrontEnd::new(SMALL);
        let (first, _, index) = two_tracks(&front_end);
        let refined = Profile {
            refinement: profile::Refinement::Parabola,
            ..SMALL
        };
        let fingerprints = fingerprints(&FrontEnd::new(refined).events(&first, 2), &refined);

        search(&index, &fingerprints, &refined, 1);
    }

    #[test]
    #[should_panic(expected = "refined event points are looked up without neighbouring classes")]
    fn a_search_refuses_refined_points_with_neighbouring_lookups() {
        let refined_with_neighbours = Profile {
            refinement: profile::Refinement::Parabola,
            hash: hash::Design {
                neighbours: Neighbours::IntervalsAndBand,
                ..SMALL.hash
            },
            ..SMALL
        };
        let index = Index::build(&[], &refined_with_neighbours).unwrap();

        search(&index, &[], &refined_with_neighbours, 1);
    }

    #[test]
    #[should_panic(expected = "built under one quota is searched under another")]
    fn a_census_refuses_an_index_built_under_another_quota() {
        let front_end = FrontEnd::new(SMALL);
        let (_, _, index) = two_tracks(&front_end);
        let denser = Profile {
            hash: hash::Design {
                quota: 40,
                ..SMALL.hash
            },
            ..SMALL
        };

        census(&index, &[], &denser, &Options::default(), 1);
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
    fn a_traced_search_gives_the_same_detections_with_their_chains_windows() {
        let front_end = FrontEnd::new(SMALL);
        let (first, second, index) = two_tracks(&front_end);
        let mut query = played(&first, 1.0, 2.0, 25.0, RATE);
        query.extend(played(&second, 1.0, 9.0, 25.0, RATE));
        let fingerprints = fingerprints(&front_end.events(&query, 2), &SMALL);

        let plain = search_with(&index, &fingerprints, &SMALL, &Options::default(), 2);
        let traced = search_traced(&index, &fingerprints, &SMALL, &Options::default(), 1);

        assert!(plain.len() >= 2, "{} detections", plain.len());
        let detections: Vec<Detection> = traced
            .iter()
            .map(|(detection, _)| detection.clone())
            .collect();
        assert_eq!(detections, plain);
        for (detection, windows) in &traced {
            assert_eq!(windows.len() as u32, detection.evidence.windows);
            let hits: u32 = windows.iter().map(|window| window.hits).sum();
            assert_eq!(hits, detection.evidence.hits);
            assert!(
                windows
                    .windows(2)
                    .all(|pair| pair[0].window < pair[1].window)
            );
            let (opening, closing) = (windows[0], windows[windows.len() - 1]);
            assert!((opening.start_seconds - detection.start_seconds).abs() < 1e-9);
            assert!((closing.end_seconds - detection.end_seconds).abs() < 1e-9);
            for window in windows {
                let from = f64::from(window.window) * WINDOW_SECONDS;
                assert!(
                    window.start_seconds >= from - 1e-9
                        && window.end_seconds < from + WINDOW_SECONDS
                );
                assert!(window.start_seconds <= window.end_seconds);
            }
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
