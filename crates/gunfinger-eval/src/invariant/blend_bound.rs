//! How much the quieter record of a blend could gain if the louder
//! record's event points were taken out of the query (brief 120, step 1),
//! counted at the true alignments without a search, in the manner of
//! `survival`.
//!
//! Each excerpt drawn is the louder (first) record of its blends; the
//! next excerpt drawn is the quieter one, mixed under it at each level of
//! `PARTNER_DBS`, either at the first record's turntable speed (plain, as
//! `robust`'s `blend`) or at its tempo with its beats on the first
//! record's (`robust`'s `beatmatched`). The first record's own event
//! points, mapped into the query by its true place and speed, mark the
//! query points they coincide with (`second::coinciding`); the quieter
//! record's true hits are counted with the triplets of today's query, with
//! the marked points left out of the partners, and with them removed
//! altogether.

use std::collections::HashSet;
use std::fs;
use std::path::Path;

use gunfinger_core::decode::{Excerpt, decode};
use gunfinger_core::invariant::hash::{EventPoint, Triplet, reference_triplets, triplets};
use gunfinger_core::invariant::second::{Place, Removal, coinciding, triplets_without};
use gunfinger_core::invariant::{FrontEnd, Index, Profile};
use gunfinger_core::library::Library;
use gunfinger_core::parallel::map_in_order;
use gunfinger_core::store::{PeakRecord, RecordHeader};
use serde::Serialize;

use super::survival::{
    EXCERPT_SECONDS, Excerpted, HIT_BINS, HIT_STEPS, Interior, Mapping, Speeds, draw, found_apart,
    nearest, offset, source_needed, twin,
};
use crate::clusters::Clusters;
use crate::render::{Encoding, Playback, encode, limited, render_samples_as_indexed};
use crate::robust::{BASE_SPEEDS, mixed, placed_partner};

/// The quieter record's level against the louder's, in dB.
pub const PARTNER_DBS: [i32; 3] = [0, -6, -10];

/// The three sets of query triplets compared, in this order in every
/// array of counts.
const SETS: [&str; 3] = ["today", "from-partners", "altogether"];

#[derive(Serialize)]
pub struct BoundReport {
    pub seed: u64,
    pub excerpt_seconds: f64,
    /// Each excerpt is the louder record of its blends, the next one (the
    /// last's: the first) the quieter.
    pub files: Vec<Excerpted>,
    /// `today`, `from-partners`, `altogether`.
    pub sets: [&'static str; 3],
    pub profiles: Vec<BoundProfile>,
}

#[derive(Serialize)]
pub struct BoundProfile {
    pub profile: String,
    pub hashes: String,
    pub conditions: Vec<BoundCondition>,
}

#[derive(Serialize)]
pub struct BoundCondition {
    /// `plain` or `beatmatched`.
    pub kind: &'static str,
    pub partner_db: i32,
    /// The louder record's speed.
    pub speed_percent: f64,
    /// Blends whose quieter record was beatmatched; the others play it at
    /// the louder record's speed (`robust::placed_partner`).
    pub matched_files: usize,
    pub counts: BoundCounts,
    /// Each blend's quieter record's true hits, per set.
    pub quiet_hits_per_file: Vec<[u64; 3]>,
}

#[derive(Clone, Default, Serialize)]
pub struct BoundCounts {
    pub query_seconds: f64,
    /// Query points in the interior, and those the louder record's points
    /// mark.
    pub query_points: u64,
    pub query_points_marked: u64,
    /// The quieter record's reference points the interior holds; those a
    /// query point is found for; and those whose found point is marked
    /// (the cost: its own points taken out with the louder record's).
    pub quiet_points: u64,
    pub quiet_points_found: u64,
    pub quiet_points_marked: u64,
    /// Query hashes anchored in the interior, per set.
    pub query_hashes: [u64; 3],
    /// Of those, the hashes meeting the quieter record's reference at its
    /// true alignment, per set; and the louder record's, today.
    pub quiet_hits: [u64; 3],
    pub loud_hits: u64,
    /// The quieter record's reference triplets anchored in the interior,
    /// and those whose twin (`survival`) the set holds.
    pub quiet_triplets: u64,
    pub quiet_triplets_formed: [u64; 3],
}

impl BoundCounts {
    fn add(&mut self, other: &BoundCounts) {
        self.query_seconds += other.query_seconds;
        self.query_points += other.query_points;
        self.query_points_marked += other.query_points_marked;
        self.quiet_points += other.quiet_points;
        self.quiet_points_found += other.quiet_points_found;
        self.quiet_points_marked += other.quiet_points_marked;
        self.loud_hits += other.loud_hits;
        self.quiet_triplets += other.quiet_triplets;
        for set in 0..SETS.len() {
            self.query_hashes[set] += other.query_hashes[set];
            self.quiet_hits[set] += other.quiet_hits[set];
            self.quiet_triplets_formed[set] += other.quiet_triplets_formed[set];
        }
    }
}

#[derive(Debug, Clone, Copy, PartialEq)]
enum Kind {
    Plain,
    Beatmatched,
}

impl Kind {
    fn name(self) -> &'static str {
        match self {
            Kind::Plain => "plain",
            Kind::Beatmatched => "beatmatched",
        }
    }
}

/// The blends of one pair, in this order: kind, then the louder record's
/// speed, then level.
fn blends() -> Vec<(Kind, f64, i32)> {
    let mut blends = Vec::new();
    for kind in [Kind::Plain, Kind::Beatmatched] {
        for speed in BASE_SPEEDS {
            for partner_db in PARTNER_DBS {
                blends.push((kind, speed, partner_db));
            }
        }
    }
    blends
}

/// A file as the index holds it.
struct Reference {
    points: Vec<EventPoint>,
    triplets: Vec<Triplet>,
    index: Index,
}

/// One blend's counts, and whether its quieter record was beatmatched.
struct Measured {
    counts: BoundCounts,
    matched: bool,
}

pub struct Options<'a> {
    pub seed: u64,
    pub files: usize,
    /// The profiles measured on the same renders.
    pub profiles: &'a [Profile],
    pub jobs: usize,
}

/// Measures the blends of `options.files` excerpts, each a different
/// recording, drawn as `survival::run` draws them.
pub fn run(
    library: &Library,
    durations: &[(String, f64)],
    clusters: &Clusters,
    work: &Path,
    options: &Options,
) -> Result<BoundReport, String> {
    let Options {
        seed,
        files,
        profiles,
        jobs,
    } = *options;
    if profiles.iter().any(|profile| profile.hash.query_quota) {
        return Err(String::from(
            "the bound measures designs whose query keeps no quota, such as version 1 (`query-dense`): name them with --variants",
        ));
    }
    let excerpts = draw(
        durations,
        clusters,
        seed,
        files,
        source_needed(Speeds::Sweep),
    );
    if excerpts.len() < 2 {
        return Err(String::from(
            "a blend needs two recordings: measure 2 files or more",
        ));
    }
    let dir = work
        .join("blend-bound")
        .join(std::process::id().to_string());
    fs::create_dir_all(&dir).map_err(|error| error.to_string())?;
    let front_ends: Vec<FrontEnd> = profiles.iter().copied().map(FrontEnd::new).collect();
    let numbered: Vec<(usize, &Excerpted)> = excerpts.iter().enumerate().collect();
    // Per file, per profile, per reference.
    let references: Vec<Vec<Reference>> = map_in_order(&numbered, jobs, |(_, excerpt)| {
        reference(library, excerpt, &front_ends)
    })
    .into_iter()
    .collect::<Result<_, String>>()?;
    // Per pair, per profile, per blend.
    let measured: Vec<Vec<Vec<Measured>>> = map_in_order(&numbered, jobs, |(number, excerpt)| {
        let other = (number + 1) % excerpts.len();
        let counts = measure(
            library,
            (excerpt, &references[*number]),
            (&excerpts[other], &references[other]),
            &front_ends,
            &dir.join(number.to_string()),
        );
        eprintln!("measured the blends over {}", excerpt.asset);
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
            let conditions = blends()
                .into_iter()
                .enumerate()
                .map(|(position, (kind, speed, partner_db))| {
                    let per_file: Vec<&Measured> = measured
                        .iter()
                        .map(|pair| &pair[number][position])
                        .collect();
                    let mut counts = BoundCounts::default();
                    for file in &per_file {
                        counts.add(&file.counts);
                    }
                    BoundCondition {
                        kind: kind.name(),
                        partner_db,
                        speed_percent: (speed - 1.0) * 100.0,
                        matched_files: per_file.iter().filter(|file| file.matched).count(),
                        counts,
                        quiet_hits_per_file: per_file
                            .iter()
                            .map(|file| file.counts.quiet_hits)
                            .collect(),
                    }
                })
                .collect();
            BoundProfile {
                profile: profile.id(),
                hashes: profile.hash.id(),
                conditions,
            }
        })
        .collect();
    Ok(BoundReport {
        seed,
        excerpt_seconds: EXCERPT_SECONDS,
        files: excerpts,
        sets: SETS,
        profiles,
    })
}

/// The excerpt's file as each profile's index holds it.
fn reference(
    library: &Library,
    excerpt: &Excerpted,
    front_ends: &[FrontEnd],
) -> Result<Vec<Reference>, String> {
    let asset = library
        .assets
        .iter()
        .find(|asset| asset.path == excerpt.asset)
        .ok_or_else(|| format!("{} is not in the library", excerpt.asset))?;
    let rate = front_ends[0].profile().sample_rate;
    let whole = decode(&library.root.join(&excerpt.asset), rate, Excerpt::default())
        .map_err(|error| error.to_string())?;
    front_ends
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
                triplets: reference_triplets(&points, profile),
                index: Index::build(&[record], profile).map_err(|error| error.to_string())?,
                points,
            })
        })
        .collect()
}

/// The counts of one pair's blends under each profile.
fn measure(
    library: &Library,
    (louder, louder_references): (&Excerpted, &[Reference]),
    (quieter, quieter_references): (&Excerpted, &[Reference]),
    front_ends: &[FrontEnd],
    scratch: &Path,
) -> Result<Vec<Vec<Measured>>, String> {
    let rate = front_ends[0].profile().sample_rate;
    let louder_source = library.root.join(&louder.asset);
    let quieter_source = library.root.join(&quieter.asset);
    let rendered = scratch.with_extension(Encoding::Lossless.extension());
    let mut counts: Vec<Vec<Measured>> = front_ends.iter().map(|_| Vec::new()).collect();
    for kind in [Kind::Plain, Kind::Beatmatched] {
        for speed in BASE_SPEEDS {
            let playback = Playback::Turntable(speed);
            let first = render_samples_as_indexed(
                &louder_source,
                louder.start_seconds,
                EXCERPT_SECONDS,
                playback,
                None,
            )?;
            // The quieter record's render, the start of its file's
            // timeline it plays from, its playback, and whether it was
            // beatmatched.
            let (second, start_seconds, second_playback, matched) = match kind {
                Kind::Plain => (
                    render_samples_as_indexed(
                        &quieter_source,
                        quieter.start_seconds,
                        EXCERPT_SECONDS,
                        playback,
                        None,
                    )?,
                    quieter.start_seconds,
                    playback,
                    false,
                ),
                Kind::Beatmatched => {
                    let label = format!("{} under {}", quieter.asset, louder.asset);
                    let placed = placed_partner(
                        &first,
                        (&quieter_source, quieter.start_seconds),
                        speed,
                        &label,
                    )?;
                    (
                        placed.samples,
                        quieter.start_seconds + placed.skip_seconds * placed.speed,
                        Playback::Turntable(placed.speed),
                        placed.matched,
                    )
                }
            };
            for partner_db in PARTNER_DBS {
                let samples = limited(mixed(&first, &second, f64::from(partner_db)));
                encode(&samples, None, Encoding::Lossless, &rendered)?;
                let query = decode(&rendered, rate, Excerpt::default())
                    .map_err(|error| error.to_string())?;
                for (number, front_end) in front_ends.iter().enumerate() {
                    let profile = front_end.profile();
                    let points: Vec<EventPoint> = front_end
                        .events(&query.samples, 1)
                        .iter()
                        .map(EventPoint::from)
                        .collect();
                    let louder_mapping = Mapping::new(profile, louder.start_seconds, playback);
                    let quieter_mapping = Mapping::new(profile, start_seconds, second_playback);
                    counts[number].push(Measured {
                        counts: count(
                            profile,
                            &points,
                            (&louder_references[number], louder_mapping),
                            (&quieter_references[number], quieter_mapping),
                        ),
                        matched,
                    });
                }
            }
        }
    }
    fs::remove_file(&rendered).map_err(|error| error.to_string())?;
    Ok(counts)
}

/// Counts one blend's query points (ordered by step, then bin) against
/// both records.
fn count(
    profile: &Profile,
    query: &[EventPoint],
    (louder, louder_mapping): (&Reference, Mapping),
    (quieter, quieter_mapping): (&Reference, Mapping),
) -> BoundCounts {
    let louder_mapping = Mapping {
        offset_steps: offset(&louder.points, query, louder_mapping),
        ..louder_mapping
    };
    let quieter_mapping = Mapping {
        offset_steps: offset(&quieter.points, query, quieter_mapping),
        ..quieter_mapping
    };
    let interior = Interior::new(profile);
    let mut counts = BoundCounts {
        query_seconds: profile.seconds(interior.to - interior.from),
        ..BoundCounts::default()
    };

    let last_step = query.last().map_or(0.0, |point| f64::from(point.step));
    let places: Vec<Place> = louder
        .points
        .iter()
        .map(|point| {
            let (step, bin) = louder_mapping.query(f64::from(point.step), f64::from(point.bin));
            Place { step, bin }
        })
        .filter(|place| (-3.0..=last_step + 3.0).contains(&place.step))
        .collect();
    let marked = coinciding(query, &places);
    for (point, marked) in query.iter().zip(&marked) {
        if interior.holds(f64::from(point.step)) {
            counts.query_points += 1;
            counts.query_points_marked += u64::from(*marked);
        }
    }
    let is_marked = |point: &EventPoint| {
        let position =
            query.partition_point(|other| (other.step, other.bin) < (point.step, point.bin));
        marked[position]
    };

    let found = |point: &EventPoint| {
        let (step, bin) = quieter_mapping.query(f64::from(point.step), f64::from(point.bin));
        nearest(query, step, bin)
    };
    for point in &quieter.points {
        let (step, bin) = quieter_mapping.query(f64::from(point.step), f64::from(point.bin));
        if !interior.holds(step) || !(0.0..=(profile.bins - 1) as f64).contains(&bin) {
            continue;
        }
        counts.quiet_points += 1;
        if let Some(found) = nearest(query, step, bin) {
            counts.quiet_points_found += 1;
            counts.quiet_points_marked += u64::from(is_marked(&found));
        }
    }

    let sets = [
        triplets(query, profile),
        triplets_without(query, &marked, Removal::FromPartners, profile),
        triplets_without(query, &marked, Removal::Altogether, profile),
    ];
    let meets = |reference: &Reference, mapping: Mapping, triplet: &Triplet| {
        let anchor = triplet.0[0];
        let (step, bin) = mapping.reference(f64::from(anchor.step), f64::from(anchor.bin));
        reference
            .index
            .near(triplet.hash(profile))
            .iter()
            .any(|posting| {
                (f64::from(posting.step()) - step).abs() <= HIT_STEPS
                    && (f64::from(posting.bin()) - bin).abs() <= HIT_BINS
            })
    };
    for (set, triplets) in sets.iter().enumerate() {
        for triplet in triplets {
            if !interior.holds(f64::from(triplet.0[0].step)) {
                continue;
            }
            counts.query_hashes[set] += 1;
            counts.quiet_hits[set] += u64::from(meets(quieter, quieter_mapping, triplet));
            if set == 0 {
                counts.loud_hits += u64::from(meets(louder, louder_mapping, triplet));
            }
        }
    }

    let key = |triplet: &Triplet| triplet.0.map(|point| (point.step, point.bin));
    let formed: Vec<HashSet<_>> = sets
        .iter()
        .map(|triplets| triplets.iter().map(key).collect())
        .collect();
    for triplet in &quieter.triplets {
        let anchor = triplet.0[0];
        let (step, _) = quieter_mapping.query(f64::from(anchor.step), f64::from(anchor.bin));
        if !interior.holds(step) {
            continue;
        }
        counts.quiet_triplets += 1;
        let Some(twin) = found_apart(triplet, found).and_then(twin) else {
            continue;
        };
        for (set, formed) in formed.iter().enumerate() {
            counts.quiet_triplets_formed[set] += u64::from(formed.contains(&key(&twin)));
        }
    }
    counts
}

pub fn print(report: &BoundReport) {
    println!(
        "{} blends of {:.0} s excerpts, each over the next recording drawn (seed {}); lossless renders",
        report.files.len(),
        report.excerpt_seconds,
        report.seed
    );
    for profile in &report.profiles {
        println!();
        println!("{}", profile.profile);
        println!("{}", profile.hashes);
        println!(
            "{:>11} {:>4} {:>7} {:>7} | {:>6} {:>6} {:>6} | {:>7} {:>7} {:>7} {:>7} | {:>6} {:>6} {:>6} | {:>7}",
            "kind",
            "dB",
            "speed",
            "matched",
            "found",
            "lost",
            "marked",
            "today/s",
            "part/s",
            "rm/s",
            "loud/s",
            "gain",
            "part",
            "formed",
            "hashes"
        );
        for condition in &profile.conditions {
            let counts = &condition.counts;
            let share = |part: u64, whole: u64| 100.0 * part as f64 / whole.max(1) as f64;
            let per_second = |hits: u64| hits as f64 / counts.query_seconds.max(1e-9);
            let gain = |set: usize| share(counts.quiet_hits[set], counts.quiet_hits[0]) - 100.0;
            println!(
                "{:>11} {:>4} {:>6.1}% {:>7} | {:>5.1}% {:>5.1}% {:>5.1}% | {:>7.2} {:>7.2} {:>7.2} {:>7.2} | {:>+5.1}% {:>+5.1}% {:>+5.1}% | {:>6.2}x",
                condition.kind,
                condition.partner_db,
                condition.speed_percent,
                condition.matched_files,
                share(counts.quiet_points_found, counts.quiet_points),
                share(counts.quiet_points_marked, counts.quiet_points_found),
                share(counts.query_points_marked, counts.query_points),
                per_second(counts.quiet_hits[0]),
                per_second(counts.quiet_hits[1]),
                per_second(counts.quiet_hits[2]),
                per_second(counts.loud_hits),
                gain(2),
                gain(1),
                share(
                    counts.quiet_triplets_formed[2],
                    counts.quiet_triplets_formed[0]
                ) - 100.0,
                counts.query_hashes[2] as f64 / counts.query_hashes[0].max(1) as f64,
            );
        }
    }
}
