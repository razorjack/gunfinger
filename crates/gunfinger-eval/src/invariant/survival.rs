//! Event points and hashes of the invariant engine without a search
//! (experiment 0299), in the manner of `survival` (experiment 0001).
//!
//! Lossless excerpts of library files are played at turntable speeds and
//! under key lock and analysed as queries. The played speed says where
//! each reference event point lies in the query, so no search is needed
//! to count the event points found again, the query hashes that meet a
//! reference posting at the true alignment, and, for the reference
//! triplets whose three points were all found, what kept the query from
//! hashing them alike.

use std::collections::{BTreeSet, HashSet};
use std::fs;
use std::path::Path;

use gunfinger_core::decode::{Excerpt, decode};
use gunfinger_core::invariant::hash::{
    EventPoint, Fields, RATIO_LEVELS, Triplet, candidates, triplets,
};
use gunfinger_core::invariant::index::RATIO_WINDOW;
use gunfinger_core::invariant::{self, FrontEnd, Index, Profile};
use gunfinger_core::library::Library;
use gunfinger_core::parallel::map_in_order;
use gunfinger_core::store::{PeakRecord, RecordHeader};
use serde::Serialize;

use crate::clusters::Clusters;
use crate::render::{Encoding, Playback, RENDER_RATE, encode, render_samples_as_indexed};
use crate::rng::Rng;
use crate::sweep::SPEEDS_PERCENT;

const EXCERPT_SECONDS: f64 = 30.0;
/// Query time at either end of an excerpt that no count takes points
/// from: a tile there reaches past the excerpt.
const MARGIN_SECONDS: f64 = 2.0;
/// A reference point is found again in a query point at most this far
/// from where the speed puts it, in query steps and bins.
const POINT_STEPS: f64 = 2.0;
const POINT_BINS: f64 = 1.0;
/// A query hash meets a reference posting whose anchor lies at most this
/// far from where the speed puts the query's, in reference steps and bins.
const HIT_STEPS: f64 = 2.0;
const HIT_BINS: f64 = 1.5;
/// Turntable speeds that shift the spectrum by half a bin more than a
/// whole number of bins, where a point lies between two bins.
const HALF_BIN_SHIFTS: [f64; 6] = [-7.5, -3.5, -0.5, 0.5, 3.5, 7.5];
/// The widest offset between a render's timeline and the source's that is
/// looked for, in reference steps.
const WIDEST_OFFSET_STEPS: f64 = 6.0;
/// The ratio's moves are counted from this many levels down to as many
/// up; the ends hold everything beyond.
const RATIO_MOVES: i64 = 5;

/// An excerpt measured: the file and where the excerpt starts.
#[derive(Clone, Serialize)]
pub struct Excerpted {
    pub asset: String,
    pub start_seconds: f64,
}

#[derive(Serialize)]
pub struct SurvivalReport {
    pub seed: u64,
    pub excerpt_seconds: f64,
    /// One excerpt of each, every file a different recording.
    pub files: Vec<Excerpted>,
    pub profiles: Vec<ProfileSurvival>,
}

#[derive(Serialize)]
pub struct ProfileSurvival {
    pub profile: String,
    pub hashes: String,
    /// The share of query hashes that meet their reference, averaged over
    /// the turntable speeds: what profiles are compared by (experiment
    /// 0299 chose the atoms' Q by it).
    pub mean_turntable_meeting_share: f64,
    pub mean_key_lock_meeting_share: f64,
    pub conditions: Vec<Condition>,
}

/// One playback over every file.
#[derive(Serialize)]
pub struct Condition {
    pub key_lock: bool,
    pub speed_percent: f64,
    /// Bins the playback shifts the spectrum by.
    pub bins_shifted: f64,
    pub counts: Counts,
    /// Each file's share of query hashes that meet their reference.
    pub meeting_share_per_file: Vec<f64>,
    /// Each file's offset between the render's timeline and the source's,
    /// in reference steps, as estimated and taken out before counting.
    pub offset_steps_per_file: Vec<f64>,
}

#[derive(Clone, Default, Serialize)]
pub struct Counts {
    /// Reference event points the excerpt's interior holds, less those
    /// the playback shifts out of the bins analysed.
    pub reference_points: u64,
    pub points_shifted_out: u64,
    pub points_found: u64,
    /// The found points by how far they lie from where the speed puts
    /// them, rounded: -2 to +2 query steps, and -1 to +1 bins.
    pub steps_moved: [u64; 5],
    pub bins_moved: [u64; 3],
    pub query_points: u64,
    pub query_seconds: f64,
    pub query_hashes: u64,
    pub query_hashes_meeting: u64,
    /// Reference triplets (after the quota) anchored in the interior.
    pub reference_triplets: u64,
    /// Of those: all three points found again, each in a query point of
    /// its own; then also still an anchor followed by its partners, so
    /// that the found points make a triplet (the twin); then also made
    /// by the query's choice of partners; then also kept by the query's
    /// quota; then also hashed alike (the same bucket, the ratio within
    /// the lookup's window).
    pub all_points_found: u64,
    pub in_order: u64,
    pub formed: u64,
    pub kept: u64,
    pub kept_and_alike: u64,
    /// Of the twins, those that hash alike, whatever the query formed
    /// and kept.
    pub alike: u64,
    /// Of the twins, those in which each field differs, counted apart; a
    /// twin may differ in several.
    pub differs: Differs,
    /// Of the twins, by how many levels the ratio moved, from
    /// `-RATIO_MOVES` or less to `RATIO_MOVES` or more.
    pub ratio_moved: [u64; 11],
    pub octaves: Vec<OctaveCounts>,
}

#[derive(Clone, Default, Serialize)]
pub struct Differs {
    pub upper_interval: u64,
    pub lower_interval: u64,
    pub band: u64,
    pub later_gap_longer: u64,
    pub magnitude_order: u64,
    pub frequency_order: u64,
    pub ratio_beyond_window: u64,
}

/// Counts by the octave of the reference bin (an anchor's, for triplets
/// and hashes).
#[derive(Clone, Default, Serialize)]
pub struct OctaveCounts {
    pub event_points: u64,
    pub event_points_found: u64,
    pub reference_triplets: u64,
    pub query_hashes: u64,
    pub query_hashes_meeting: u64,
}

impl Counts {
    fn new(profile: &Profile) -> Counts {
        Counts {
            octaves: vec![OctaveCounts::default(); octaves(profile)],
            ..Counts::default()
        }
    }

    fn add(&mut self, other: &Counts) {
        self.reference_points += other.reference_points;
        self.points_shifted_out += other.points_shifted_out;
        self.points_found += other.points_found;
        add_each(&mut self.steps_moved, &other.steps_moved);
        add_each(&mut self.bins_moved, &other.bins_moved);
        self.query_points += other.query_points;
        self.query_seconds += other.query_seconds;
        self.query_hashes += other.query_hashes;
        self.query_hashes_meeting += other.query_hashes_meeting;
        self.reference_triplets += other.reference_triplets;
        self.all_points_found += other.all_points_found;
        self.in_order += other.in_order;
        self.formed += other.formed;
        self.kept += other.kept;
        self.kept_and_alike += other.kept_and_alike;
        self.alike += other.alike;
        self.differs.upper_interval += other.differs.upper_interval;
        self.differs.lower_interval += other.differs.lower_interval;
        self.differs.band += other.differs.band;
        self.differs.later_gap_longer += other.differs.later_gap_longer;
        self.differs.magnitude_order += other.differs.magnitude_order;
        self.differs.frequency_order += other.differs.frequency_order;
        self.differs.ratio_beyond_window += other.differs.ratio_beyond_window;
        add_each(&mut self.ratio_moved, &other.ratio_moved);
        for (octave, other) in self.octaves.iter_mut().zip(&other.octaves) {
            octave.event_points += other.event_points;
            octave.event_points_found += other.event_points_found;
            octave.reference_triplets += other.reference_triplets;
            octave.query_hashes += other.query_hashes;
            octave.query_hashes_meeting += other.query_hashes_meeting;
        }
    }

    fn meeting_share(&self) -> f64 {
        share(self.query_hashes_meeting, self.query_hashes)
    }
}

fn add_each(sums: &mut [u64], other: &[u64]) {
    for (sum, other) in sums.iter_mut().zip(other) {
        *sum += other;
    }
}

fn share(part: u64, whole: u64) -> f64 {
    part as f64 / whole.max(1) as f64
}

fn octaves(profile: &Profile) -> usize {
    profile.bins.div_ceil(profile.bins_per_octave as usize)
}

/// The playbacks measured: the sweep's speeds and the half-bin speeds on
/// a turntable, in order of speed, then the sweep's speeds under key lock.
fn playbacks(profile: &Profile) -> Vec<Playback> {
    let mut turntable: Vec<f64> = SPEEDS_PERCENT
        .iter()
        .map(|percent| 1.0 + percent / 100.0)
        .chain(
            HALF_BIN_SHIFTS
                .iter()
                .map(|bins| 2.0_f64.powf(bins / f64::from(profile.bins_per_octave))),
        )
        .collect();
    turntable.sort_by(f64::total_cmp);
    turntable
        .into_iter()
        .map(Playback::Turntable)
        .chain(
            SPEEDS_PERCENT
                .iter()
                .map(|percent| Playback::KeyLocked(1.0 + percent / 100.0)),
        )
        .collect()
}

/// The speed a playback's render has: the renderer rounds a turntable's
/// sample rate to whole hertz and a key lock's tempo to four decimals.
fn rendered_speed(playback: Playback) -> f64 {
    match playback {
        Playback::Turntable(speed) => {
            (f64::from(RENDER_RATE) * speed).round() / f64::from(RENDER_RATE)
        }
        Playback::KeyLocked(tempo) => (tempo * 1e4).round() / 1e4,
    }
}

/// Where a playback puts the reference's points in the query: query step
/// `q` holds reference step `start_steps + offset_steps + speed * q`, and
/// reference bin `b` sounds at query bin `b + shift_bins`.
#[derive(Debug, Clone, Copy)]
struct Mapping {
    start_steps: f64,
    offset_steps: f64,
    speed: f64,
    shift_bins: f64,
}

impl Mapping {
    fn new(profile: &Profile, start_seconds: f64, playback: Playback) -> Mapping {
        let speed = rendered_speed(playback);
        Mapping {
            start_steps: profile.steps(start_seconds),
            offset_steps: 0.0,
            speed,
            shift_bins: match playback {
                Playback::Turntable(_) => profile.bins_shifted(speed),
                Playback::KeyLocked(_) => 0.0,
            },
        }
    }

    /// The reference step and bin of a query position.
    fn reference(&self, step: f64, bin: f64) -> (f64, f64) {
        (
            self.start_steps + self.offset_steps + self.speed * step,
            bin - self.shift_bins,
        )
    }

    /// The query step and bin of a reference position.
    fn query(&self, step: f64, bin: f64) -> (f64, f64) {
        (
            (step - self.start_steps - self.offset_steps) / self.speed,
            bin + self.shift_bins,
        )
    }
}

/// The steps of query time whose points, and whose triplets by their
/// anchors, are counted: the excerpt less its margins. A margin is longer
/// than the partner box at the slowest speed (1.11 s of query time) and a
/// tile together, so a counted anchor's box lies inside the excerpt.
struct Interior {
    from: f64,
    to: f64,
}

impl Interior {
    fn new(profile: &Profile) -> Interior {
        Interior {
            from: profile.steps(MARGIN_SECONDS),
            to: profile.steps(EXCERPT_SECONDS - MARGIN_SECONDS),
        }
    }

    fn holds(&self, step: f64) -> bool {
        (self.from..=self.to).contains(&step)
    }
}

pub struct Options<'a> {
    pub seed: u64,
    pub files: usize,
    /// The profiles measured on the same renders, for comparing variants.
    pub profiles: &'a [Profile],
    pub jobs: usize,
}

/// Measures one excerpt of each of `options.files` library files, each a
/// different recording by `clusters`, drawn with the seed among the files
/// of `durations` (library path and seconds) long enough.
pub fn run(
    library: &Library,
    durations: &[(String, f64)],
    clusters: &Clusters,
    work: &Path,
    options: &Options,
) -> Result<SurvivalReport, String> {
    let Options {
        seed,
        files,
        profiles,
        jobs,
    } = *options;
    let excerpts = draw(durations, clusters, seed, files);
    // A directory of this run's own: two runs at once never share a render.
    let dir = work
        .join("event-survival")
        .join(std::process::id().to_string());
    fs::create_dir_all(&dir).map_err(|error| error.to_string())?;
    let front_ends: Vec<FrontEnd> = profiles.iter().copied().map(FrontEnd::new).collect();
    let numbered: Vec<(usize, &Excerpted)> = excerpts.iter().enumerate().collect();
    // Per file, per profile, per playback.
    let measured: Vec<Vec<Vec<Measured>>> = map_in_order(&numbered, jobs, |(number, excerpt)| {
        let counts = measure(library, excerpt, &front_ends, &dir.join(number.to_string()));
        eprintln!("measured {}", excerpt.asset);
        counts
    })
    .into_iter()
    .collect::<Result<_, String>>()?;
    fs::remove_dir(&dir).map_err(|error| error.to_string())?;
    let profiles = front_ends
        .iter()
        .enumerate()
        .map(|(number, front_end)| {
            let profile = front_end.profile();
            let conditions: Vec<Condition> = playbacks(profile)
                .into_iter()
                .enumerate()
                .map(|(position, playback)| {
                    let per_file = measured.iter().map(|file| &file[number][position]);
                    let mut counts = Counts::new(profile);
                    for file in per_file.clone() {
                        counts.add(&file.counts);
                    }
                    let mapping = Mapping::new(profile, 0.0, playback);
                    Condition {
                        key_lock: matches!(playback, Playback::KeyLocked(_)),
                        speed_percent: (mapping.speed - 1.0) * 100.0,
                        bins_shifted: mapping.shift_bins,
                        counts,
                        meeting_share_per_file: per_file
                            .clone()
                            .map(|file| file.counts.meeting_share())
                            .collect(),
                        offset_steps_per_file: per_file.map(|file| file.offset_steps).collect(),
                    }
                })
                .collect();
            let mean = |key_lock: bool| {
                let shares: Vec<f64> = conditions
                    .iter()
                    .filter(|condition| condition.key_lock == key_lock)
                    .map(|condition| condition.counts.meeting_share())
                    .collect();
                shares.iter().sum::<f64>() / shares.len().max(1) as f64
            };
            ProfileSurvival {
                profile: profile.id(),
                hashes: invariant::hash::design(),
                mean_turntable_meeting_share: mean(false),
                mean_key_lock_meeting_share: mean(true),
                conditions,
            }
        })
        .collect();
    Ok(SurvivalReport {
        seed,
        excerpt_seconds: EXCERPT_SECONDS,
        files: excerpts,
        profiles,
    })
}

/// One excerpt of each of the first `files` shuffled files that are long
/// enough and of a recording not drawn yet, away from the file's ends.
fn draw(
    durations: &[(String, f64)],
    clusters: &Clusters,
    seed: u64,
    files: usize,
) -> Vec<Excerpted> {
    let mut rng = Rng::new(seed);
    let mut shuffled: Vec<&(String, f64)> = durations.iter().collect();
    rng.shuffle(&mut shuffled);
    let mut taken: BTreeSet<String> = BTreeSet::new();
    let mut excerpts = Vec::new();
    for (asset, duration) in shuffled {
        // The fastest playback reads 1.08 times the excerpt's length.
        let needed = 1.1 * EXCERPT_SECONDS;
        if excerpts.len() == files || *duration < 4.0 * needed || taken.contains(asset) {
            continue;
        }
        taken.extend(clusters.cluster_of(asset));
        let earliest = 0.15 * duration;
        let latest = 0.85 * duration - needed;
        excerpts.push(Excerpted {
            asset: asset.clone(),
            start_seconds: earliest + rng.unit() * (latest - earliest),
        });
    }
    excerpts
}

/// The counts of one excerpt under each profile and each playback.
fn measure(
    library: &Library,
    excerpt: &Excerpted,
    front_ends: &[FrontEnd],
    scratch: &Path,
) -> Result<Vec<Vec<Measured>>, String> {
    let source = library.root.join(&excerpt.asset);
    let asset = library
        .assets
        .iter()
        .find(|asset| asset.path == excerpt.asset)
        .ok_or_else(|| format!("{} is not in the library", excerpt.asset))?;
    let rate = front_ends[0].profile().sample_rate;
    let whole = decode(&source, rate, Excerpt::default()).map_err(|error| error.to_string())?;
    let references: Vec<Reference> = front_ends
        .iter()
        .map(|front_end| {
            let profile = front_end.profile();
            let record = PeakRecord {
                header: RecordHeader {
                    profile: profile.id(),
                    source: asset.clone(),
                    duration_seconds: whole.samples.len() as f64 / f64::from(rate),
                },
                peaks: front_end.events(&whole.samples, 1),
            };
            let points: Vec<EventPoint> = record.peaks.iter().map(EventPoint::from).collect();
            Ok(Reference {
                triplets: triplets(&points, profile),
                index: Index::build(&[record], profile).map_err(|error| error.to_string())?,
                points,
            })
        })
        .collect::<Result<_, String>>()?;
    drop(whole);

    let mut counts: Vec<Vec<Measured>> = front_ends.iter().map(|_| Vec::new()).collect();
    let rendered = scratch.with_extension(Encoding::Lossless.extension());
    for playback in playbacks(front_ends[0].profile()) {
        let samples = render_samples_as_indexed(
            &source,
            excerpt.start_seconds,
            EXCERPT_SECONDS,
            playback,
            None,
        )?;
        encode(&samples, None, Encoding::Lossless, &rendered)?;
        let query =
            decode(&rendered, rate, Excerpt::default()).map_err(|error| error.to_string())?;
        for ((front_end, reference), counts) in front_ends.iter().zip(&references).zip(&mut counts)
        {
            let profile = front_end.profile();
            let points: Vec<EventPoint> = front_end
                .events(&query.samples, 1)
                .iter()
                .map(EventPoint::from)
                .collect();
            let mapping = Mapping::new(profile, excerpt.start_seconds, playback);
            counts.push(count(profile, reference, &points, mapping));
        }
    }
    fs::remove_file(&rendered).map_err(|error| error.to_string())?;
    Ok(counts)
}

/// One render's counts, and the offset taken out of its timeline first.
struct Measured {
    counts: Counts,
    offset_steps: f64,
}

/// A file as the index holds it.
struct Reference {
    points: Vec<EventPoint>,
    triplets: Vec<Triplet>,
    index: Index,
}

/// Counts one query's points (ordered by step, then bin) against its
/// reference.
fn count(
    profile: &Profile,
    reference: &Reference,
    query: &[EventPoint],
    mapping: Mapping,
) -> Measured {
    let mapping = Mapping {
        offset_steps: offset(&reference.points, query, mapping),
        ..mapping
    };
    let interior = Interior::new(profile);
    let octave_of = |bin: f64| {
        (bin.round().clamp(0.0, (profile.bins - 1) as f64) as usize)
            / profile.bins_per_octave as usize
    };
    let mut counts = Counts::new(profile);
    counts.query_seconds = profile.seconds(interior.to - interior.from);
    counts.query_points = query
        .iter()
        .filter(|point| interior.holds(f64::from(point.step)))
        .count() as u64;

    // The reference's event points, each looked for where the speed puts it.
    let found = |point: &EventPoint| {
        let (step, bin) = mapping.query(f64::from(point.step), f64::from(point.bin));
        nearest(query, step, bin)
    };
    for point in &reference.points {
        let (step, bin) = mapping.query(f64::from(point.step), f64::from(point.bin));
        if !interior.holds(step) {
            continue;
        }
        if !(0.0..=(profile.bins - 1) as f64).contains(&bin) {
            counts.points_shifted_out += 1;
            continue;
        }
        let octave = &mut counts.octaves[octave_of(f64::from(point.bin))];
        counts.reference_points += 1;
        octave.event_points += 1;
        if let Some(found) = nearest(query, step, bin) {
            counts.points_found += 1;
            octave.event_points_found += 1;
            let moved = |by: f64, widest: f64| (by.round() + widest) as usize;
            counts.steps_moved[moved(f64::from(found.step) - step, POINT_STEPS)] += 1;
            counts.bins_moved[moved(f64::from(found.bin) - bin, POINT_BINS)] += 1;
        }
    }

    // The query's hashes, each looked up as a search would.
    let query_triplets = triplets(query, profile);
    for triplet in &query_triplets {
        let anchor = triplet.0[0];
        if !interior.holds(f64::from(anchor.step)) {
            continue;
        }
        let (step, bin) = mapping.reference(f64::from(anchor.step), f64::from(anchor.bin));
        let meets = reference
            .index
            .near(triplet.hash(profile))
            .iter()
            .any(|posting| {
                (f64::from(posting.step()) - step).abs() <= HIT_STEPS
                    && (f64::from(posting.bin()) - bin).abs() <= HIT_BINS
            });
        let octave = &mut counts.octaves[octave_of(bin)];
        counts.query_hashes += 1;
        octave.query_hashes += 1;
        if meets {
            counts.query_hashes_meeting += 1;
            octave.query_hashes_meeting += 1;
        }
    }

    // The reference's triplets, each with the query points found for it.
    let key = |triplet: &Triplet| triplet.0.map(|point| (point.step, point.bin));
    let formed: HashSet<_> = candidates(query).iter().map(key).collect();
    let kept: HashSet<_> = query_triplets.iter().map(key).collect();
    for triplet in &reference.triplets {
        let anchor = triplet.0[0];
        let (step, _) = mapping.query(f64::from(anchor.step), f64::from(anchor.bin));
        if !interior.holds(step) {
            continue;
        }
        counts.reference_triplets += 1;
        counts.octaves[octave_of(f64::from(anchor.bin))].reference_triplets += 1;
        let Some(points) = found_apart(triplet, found) else {
            continue;
        };
        counts.all_points_found += 1;
        let Some(twin) = twin(points) else {
            continue;
        };
        counts.in_order += 1;
        let (own, twins) = (triplet.fields(profile), twin.fields(profile));
        let moved = i64::from(twins.ratio) - i64::from(own.ratio);
        counts.ratio_moved[(moved.clamp(-RATIO_MOVES, RATIO_MOVES) + RATIO_MOVES) as usize] += 1;
        let differs = differing(&own, &twins);
        counts.differs.upper_interval += u64::from(differs.upper_interval);
        counts.differs.lower_interval += u64::from(differs.lower_interval);
        counts.differs.band += u64::from(differs.band);
        counts.differs.later_gap_longer += u64::from(differs.later_gap_longer);
        counts.differs.magnitude_order += u64::from(differs.magnitude_order);
        counts.differs.frequency_order += u64::from(differs.frequency_order);
        counts.differs.ratio_beyond_window += u64::from(differs.ratio_beyond_window);
        let alike = !differs.any();
        counts.alike += u64::from(alike);
        if formed.contains(&key(&twin)) {
            counts.formed += 1;
            if kept.contains(&key(&twin)) {
                counts.kept += 1;
                counts.kept_and_alike += u64::from(alike);
            }
        }
    }
    Measured {
        counts,
        offset_steps: mapping.offset_steps,
    }
}

/// The offset in reference steps between the render's timeline and the
/// source's (the renderer's filters delay the audio a little): the middle
/// of the one-step interval that holds the most distances between a query
/// point's place by `mapping` and a reference point near it in its bin.
fn offset(reference: &[EventPoint], query: &[EventPoint], mapping: Mapping) -> f64 {
    let mut distances: Vec<f64> = Vec::new();
    for point in query {
        let (step, bin) = mapping.reference(f64::from(point.step), f64::from(point.bin));
        let from =
            reference.partition_point(|other| f64::from(other.step) < step - WIDEST_OFFSET_STEPS);
        distances.extend(
            reference[from..]
                .iter()
                .take_while(|other| f64::from(other.step) <= step + WIDEST_OFFSET_STEPS)
                .filter(|other| (f64::from(other.bin) - bin).abs() <= POINT_BINS)
                .map(|other| f64::from(other.step) - step),
        );
    }
    distances.sort_by(f64::total_cmp);
    let mut best = (0, 0.0);
    let mut end = 0;
    for (start, &first) in distances.iter().enumerate() {
        while end < distances.len() && distances[end] <= first + 1.0 {
            end += 1;
        }
        if end - start > best.0 {
            let inside = &distances[start..end];
            best = (
                inside.len(),
                inside.iter().sum::<f64>() / inside.len() as f64,
            );
        }
    }
    best.1
}

/// The point of `points` (ordered by step) nearest `step` and `bin`,
/// within the tolerances of a point found again.
fn nearest(points: &[EventPoint], step: f64, bin: f64) -> Option<EventPoint> {
    let distance = |point: &EventPoint| {
        (f64::from(point.step) - step).abs() + (f64::from(point.bin) - bin).abs()
    };
    let from = points.partition_point(|point| f64::from(point.step) < step - POINT_STEPS);
    points[from..]
        .iter()
        .take_while(|point| f64::from(point.step) <= step + POINT_STEPS)
        .filter(|point| (f64::from(point.bin) - bin).abs() <= POINT_BINS)
        .min_by(|a, b| distance(a).total_cmp(&distance(b)))
        .copied()
}

/// The query points found for a reference triplet's three, in the
/// triplet's order: `None` when a point was not found, or two were found
/// in one query point.
fn found_apart(
    triplet: &Triplet,
    found: impl Fn(&EventPoint) -> Option<EventPoint>,
) -> Option<[EventPoint; 3]> {
    let [first, second, third] = triplet.0;
    let points = [found(&first)?, found(&second)?, found(&third)?];
    let place = |point: &EventPoint| (point.step, point.bin);
    let [a, b, c] = points.each_ref().map(place);
    (a != b && a != c && b != c).then_some(points)
}

/// The triplet a query makes of an anchor and two partners found, the
/// partners in the order it puts them (by step, then bin): `None` when a
/// partner no longer follows the anchor in time.
fn twin(points: [EventPoint; 3]) -> Option<Triplet> {
    let [first, mut second, mut third] = points;
    if (third.step, third.bin) < (second.step, second.bin) {
        std::mem::swap(&mut second, &mut third);
    }
    (second.step > first.step).then_some(Triplet([first, second, third]))
}

/// Which fields of two triplets' hashes differ; the ratio differs when
/// it is beyond the lookup's window.
struct Differing {
    upper_interval: bool,
    lower_interval: bool,
    band: bool,
    later_gap_longer: bool,
    magnitude_order: bool,
    frequency_order: bool,
    ratio_beyond_window: bool,
}

impl Differing {
    fn any(&self) -> bool {
        self.upper_interval
            || self.lower_interval
            || self.band
            || self.later_gap_longer
            || self.magnitude_order
            || self.frequency_order
            || self.ratio_beyond_window
    }
}

fn differing(a: &Fields, b: &Fields) -> Differing {
    Differing {
        upper_interval: a.upper_interval != b.upper_interval,
        lower_interval: a.lower_interval != b.lower_interval,
        band: a.band != b.band,
        later_gap_longer: a.later_gap_longer != b.later_gap_longer,
        magnitude_order: a.magnitude_order != b.magnitude_order,
        frequency_order: a.frequency_order != b.frequency_order,
        ratio_beyond_window: a.ratio.abs_diff(b.ratio) > RATIO_WINDOW,
    }
}

pub fn print(report: &SurvivalReport) {
    println!(
        "{} excerpts of {:.0} s, one of each of {} recordings (seed {}); lossless renders",
        report.files.len(),
        report.excerpt_seconds,
        report.files.len(),
        report.seed
    );
    for profile in &report.profiles {
        println!();
        println!("{}", profile.profile);
        println!("{}", profile.hashes);
        println!(
            "{:>9} {:>7} {:>7} {:>8} {:>13} {:>6} | {:>6} {:>6} {:>6} {:>6} {:>6} | {:>14}",
            "speed",
            "bins",
            "points",
            "hashes",
            "(files)",
            "hits/s",
            "found3",
            "order",
            "formed",
            "kept",
            "alike",
            "offset (files)"
        );
        for condition in &profile.conditions {
            let counts = &condition.counts;
            let per_file = &condition.meeting_share_per_file;
            let offsets = &condition.offset_steps_per_file;
            let of_triplets = |part: u64| 100.0 * share(part, counts.reference_triplets);
            println!(
                "{:>8.3}% {:>7.2} {:>6.1}% {:>7.1}% {:>5.1}-{:>5.1}% {:>6.2} | {:>5.1}% {:>5.1}% {:>5.1}% {:>5.1}% {:>5.1}% | {:>5.2} to {:>5.2}{}",
                condition.speed_percent,
                condition.bins_shifted,
                100.0 * share(counts.points_found, counts.reference_points),
                100.0 * counts.meeting_share(),
                100.0 * per_file.iter().copied().fold(f64::INFINITY, f64::min),
                100.0 * per_file.iter().copied().fold(0.0, f64::max),
                counts.query_hashes_meeting as f64 / counts.query_seconds,
                of_triplets(counts.all_points_found),
                of_triplets(counts.in_order),
                of_triplets(counts.formed),
                of_triplets(counts.kept),
                of_triplets(counts.kept_and_alike),
                offsets.iter().copied().fold(f64::INFINITY, f64::min),
                offsets.iter().copied().fold(f64::NEG_INFINITY, f64::max),
                if condition.key_lock { "  key lock" } else { "" }
            );
        }
        println!(
            "query hashes meeting their reference, mean over the turntable speeds: {:.2}%; under key lock: {:.2}%",
            100.0 * profile.mean_turntable_meeting_share,
            100.0 * profile.mean_key_lock_meeting_share
        );
        for key_lock in [false, true] {
            let mut pooled = Counts {
                octaves: vec![OctaveCounts::default(); profile.conditions[0].counts.octaves.len()],
                ..Counts::default()
            };
            for condition in &profile.conditions {
                if condition.key_lock == key_lock {
                    pooled.add(&condition.counts);
                }
            }
            print_pooled(if key_lock { "key lock" } else { "turntable" }, &pooled);
        }
    }
}

/// The breakdowns of one kind of playback, its speeds pooled.
fn print_pooled(name: &str, counts: &Counts) {
    let found = counts.in_order;
    let percent = |part: u64, whole: u64| 100.0 * share(part, whole);
    println!("{name}, every speed pooled:");
    println!(
        "  reference triplets with all three points found: {:.1}%, and still an anchor before its partners: {:.1}%; of those twins {:.1}% hash alike, and a field differs in (counted apart):",
        percent(counts.all_points_found, counts.reference_triplets),
        percent(found, counts.reference_triplets),
        percent(counts.alike, found)
    );
    let differs = &counts.differs;
    println!(
        "    upper interval {:.1}%, lower interval {:.1}%, band {:.1}%, later gap longer {:.1}%, magnitude order {:.1}%, frequency order {:.1}%, ratio beyond +-{RATIO_WINDOW} {:.1}%",
        percent(differs.upper_interval, found),
        percent(differs.lower_interval, found),
        percent(differs.band, found),
        percent(differs.later_gap_longer, found),
        percent(differs.magnitude_order, found),
        percent(differs.frequency_order, found),
        percent(differs.ratio_beyond_window, found)
    );
    let row = |cells: &[u64]| {
        cells
            .iter()
            .map(|&cell| format!("{:.1}", percent(cell, cells.iter().sum())))
            .collect::<Vec<_>>()
            .join(" ")
    };
    println!(
        "  the ratio moved by -{RATIO_MOVES} or less to +{RATIO_MOVES} or more of {RATIO_LEVELS} levels (%): {}",
        row(&counts.ratio_moved)
    );
    println!(
        "  found points moved by -2 to +2 steps (%): {}; by -1 to +1 bins (%): {}",
        row(&counts.steps_moved),
        row(&counts.bins_moved)
    );
    println!(
        "  {:>6} {:>13} {:>7} {:>9} {:>13} {:>8} {:>15}",
        "octave", "event points", "found", "triplets", "query hashes", "meeting", "of the meeting"
    );
    for (octave, of) in counts.octaves.iter().enumerate() {
        println!(
            "  {:>6} {:>12.1}% {:>6.1}% {:>8.1}% {:>12.1}% {:>7.1}% {:>14.1}%",
            octave + 1,
            percent(of.event_points, counts.reference_points),
            percent(of.event_points_found, of.event_points),
            percent(of.reference_triplets, counts.reference_triplets),
            percent(of.query_hashes, counts.query_hashes),
            percent(of.query_hashes_meeting, of.query_hashes),
            percent(of.query_hashes_meeting, counts.query_hashes_meeting)
        );
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    const PROFILE: Profile = Profile::VERSION_0;

    fn point(step: u32, bin: u16) -> EventPoint {
        EventPoint {
            step,
            bin,
            level: -20.0,
        }
    }

    #[test]
    fn a_mapping_and_its_inverse_agree() {
        let mapping = Mapping {
            offset_steps: 0.75,
            ..Mapping::new(&PROFILE, 90.0053, Playback::Turntable(1.05))
        };
        let (step, bin) = mapping.reference(1000.0, 200.0);
        // 90.0053 s are 11250.6625 steps; 5% up is 5.07 bins.
        assert!((step - (11250.6625 + 0.75 + 1050.0)).abs() < 1e-3);
        assert!((bin - (200.0 - 5.068)).abs() < 1e-2);
        let (back_step, back_bin) = mapping.query(step, bin);
        assert!((back_step - 1000.0).abs() < 1e-9);
        assert!((back_bin - 200.0).abs() < 1e-9);
    }

    #[test]
    fn key_lock_moves_time_and_leaves_bins() {
        let mapping = Mapping::new(&PROFILE, 0.0, Playback::KeyLocked(0.92));
        assert_eq!(mapping.reference(100.0, 50.0), (92.0, 50.0));
    }

    #[test]
    fn the_half_bin_speeds_shift_by_half_bins_and_stay_within_the_ladder() {
        let shifts: Vec<f64> = playbacks(&PROFILE)
            .into_iter()
            .filter_map(|playback| match playback {
                Playback::Turntable(speed) => Some(PROFILE.bins_shifted(speed)),
                Playback::KeyLocked(_) => None,
            })
            .collect();
        assert_eq!(shifts.len(), SPEEDS_PERCENT.len() + HALF_BIN_SHIFTS.len());
        assert!(shifts.is_sorted());
        for half in HALF_BIN_SHIFTS {
            assert!(shifts.iter().any(|shift| (shift - half).abs() < 1e-9));
            let speed = 2.0_f64.powf(half / 72.0);
            assert!((0.92..=1.08).contains(&speed));
        }
    }

    #[test]
    fn the_offset_is_where_most_points_agree() {
        let reference: Vec<EventPoint> = (0..200).map(|n| point(1000 + 37 * n, 100)).collect();
        // The query starts at reference step 1000 and runs a step late.
        let query: Vec<EventPoint> = (1..150).map(|n| point(37 * n - 1, 100)).collect();
        let mapping = Mapping {
            start_steps: 1000.0,
            offset_steps: 0.0,
            speed: 1.0,
            shift_bins: 0.0,
        };
        assert!((offset(&reference, &query, mapping) - 1.0).abs() < 1e-9);
    }

    #[test]
    fn the_nearest_point_is_within_two_steps_and_a_bin() {
        let points = [point(10, 50), point(12, 51), point(13, 53), point(20, 50)];
        assert_eq!(nearest(&points, 11.6, 50.6), Some(points[1]));
        assert_eq!(nearest(&points, 15.5, 50.0), None);
        assert_eq!(nearest(&points, 13.0, 54.2), None);
    }

    #[test]
    fn three_points_are_found_when_each_has_a_query_point_of_its_own() {
        let triplet = Triplet([point(10, 50), point(30, 60), point(50, 40)]);
        let later = |point: &EventPoint| {
            Some(EventPoint {
                step: point.step + 1,
                ..*point
            })
        };
        assert_eq!(
            found_apart(&triplet, later),
            Some([point(11, 50), point(31, 60), point(51, 40)])
        );
        assert_eq!(found_apart(&triplet, |_| Some(point(10, 50))), None);
        let without_one = |point: &EventPoint| (point.step != 30).then_some(*point);
        assert_eq!(found_apart(&triplet, without_one), None);
    }

    #[test]
    fn a_twin_puts_partners_in_the_querys_order_and_needs_them_after_the_anchor() {
        assert_eq!(
            twin([point(10, 50), point(41, 60), point(40, 40)]),
            Some(Triplet([point(10, 50), point(40, 40), point(41, 60)]))
        );
        // A partner on the anchor's own step is no partner in the query.
        assert_eq!(twin([point(10, 50), point(10, 60), point(40, 40)]), None);
    }

    #[test]
    fn fields_differ_one_by_one_and_the_ratio_only_beyond_the_window() {
        let triplet = Triplet([point(100, 128), point(165, 170), point(175, 112)]);
        let own = triplet.fields(&PROFILE);
        assert!(!differing(&own, &own).any());
        let near = Fields {
            ratio: own.ratio + RATIO_WINDOW,
            ..own
        };
        assert!(!differing(&own, &near).any());
        let far = Fields {
            ratio: own.ratio + RATIO_WINDOW + 1,
            band: own.band + 1,
            ..own
        };
        let differs = differing(&own, &far);
        assert!(differs.ratio_beyond_window && differs.band && !differs.magnitude_order);
    }
}
