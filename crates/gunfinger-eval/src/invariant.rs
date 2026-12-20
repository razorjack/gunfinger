//! The invariant engine (ADR 0026) in the harness: its store of the
//! library, the statistics of its index, and its runs of the sweep, of a
//! set's scan and of the cost per query, beside the ladder's.

pub mod front_end;
pub mod in_place;
pub mod ladder_count;
pub mod lost_points;
pub mod margin;
pub mod scale;
pub mod search_profile;
pub mod specificity;
pub mod survival;
pub mod variant;

use std::collections::{BTreeMap, BTreeSet};
use std::fs;
use std::path::{Component, Path, PathBuf};
use std::time::{Duration, Instant};

use gunfinger_core::decode::{Decoder, Excerpt, decode};
use gunfinger_core::engine::Engine;
use gunfinger_core::indexing::{
    IndexingOptions, Outcome as Indexed, TrackLength, index_library_for, load_records_under,
};
use gunfinger_core::invariant::{self, FrontEnd, Index, Profile};
use gunfinger_core::library::{Asset, Library};
use gunfinger_core::parallel::map_in_order;
use gunfinger_core::profile::Profile as LadderProfile;
use gunfinger_core::search::Detection;
use gunfinger_core::store::{PeakRecord, PeakStore, Stored};
use serde::Serialize;

use crate::clusters::Clusters;
use crate::invariant::variant::{Made, Panel};
use crate::manifest::{Referable, Set, load_set};
use crate::positions::Placed;
use crate::rng::Rng;
use crate::scan::{LeaveOut, left_out};
use crate::scoring::{CountedWindows, Found, counted_record, score, unmatched};
use crate::sweep::{self, Draw, Outcome, Plan, Query, SPEEDS_PERCENT, Speeds, SweepReport};
use crate::titles::SameTitles;
use ladder_count::LadderCount;

/// Version 0's front end, whose sample rate and bins every profile shares.
/// The records a command reads and writes are those of
/// `variant::profile()`'s front end: version 0's event points, which every
/// hash design reads, unless a refined profile is named (brief 101).
pub const PROFILE: Profile = Profile::VERSION_0;

/// What `invariant-store` did.
#[derive(Serialize)]
pub struct StoreBuilt {
    pub profile: String,
    pub files: usize,
    pub extracted: usize,
    pub up_to_date: usize,
    pub failed: Vec<String>,
    pub event_points: usize,
    pub wall_seconds: f64,
}

/// Brings `store` up to date with the event points of every library file,
/// under the chosen profile's front end (`variant::profile()`). `store`
/// must hold no record of the ladder's, of any file, nor event points of
/// another front end, so that a refined profile never writes over version
/// 0's records, nor the reverse.
pub fn build_store(
    library: &Library,
    store: &PeakStore,
    recheck: Recheck,
    jobs: usize,
) -> Result<StoreBuilt, String> {
    // Whatever the files' state: a record of another engine or front end at
    // a file's path would be written over.
    let profile = variant::profile();
    let foreign = store
        .survey()
        .map_err(|error| error.to_string())?
        .into_iter()
        .find_map(|stored| match stored {
            Stored::Record { header, .. }
                if !header.profile.starts_with(Profile::RECORDS)
                    || header.profile != profile.id() =>
            {
                Some(header)
            }
            _ => None,
        });
    if let Some(header) = foreign {
        return Err(format!(
            "{} holds a record of {} that is not of these event points (`{}`); the invariant engine keeps a store of its own for each front end",
            store.dir().display(),
            header.source.path,
            header.profile
        ));
    }
    store
        .claim_library(&library.root)
        .map_err(|error| error.to_string())?;
    let engine = Engine::Invariant(FrontEnd::new(profile));
    let options = IndexingOptions {
        jobs,
        // Every library file, as the harness reads the ladder's store.
        length: TrackLength {
            min: Duration::ZERO,
            max: Duration::from_secs(24 * 3600),
        },
        retry_skipped: true,
        decoder: Decoder::default(),
    };
    let started = Instant::now();
    let outcomes = index_library_for(library, store, &engine, &options, |_, _| {});
    let mut built = StoreBuilt {
        profile: engine.record_profile(),
        files: library.assets.len(),
        extracted: 0,
        up_to_date: 0,
        failed: Vec::new(),
        event_points: 0,
        wall_seconds: started.elapsed().as_secs_f64(),
    };
    for (asset, outcome) in library.assets.iter().zip(&outcomes) {
        match outcome {
            Indexed::Extracted { .. }
                if matches!(recheck, Recheck::SourceUnchanged)
                    && !asset.matches_file(&library.absolute_path(asset)) =>
            {
                let removed = fs::remove_file(store.record_path(&asset.path)).map_or_else(
                    |error| format!("; its record could not be removed: {error}"),
                    |()| String::new(),
                );
                built.failed.push(format!(
                    "{}: changed while it was decoded{removed}",
                    asset.path
                ));
            }
            Indexed::Extracted { peaks } => {
                built.extracted += 1;
                built.event_points += peaks;
            }
            Indexed::UpToDate | Indexed::Tagged => built.up_to_date += 1,
            Indexed::Rejected(reason) | Indexed::Remembered(reason) => {
                built.failed.push(format!("{}: {reason}", asset.path));
            }
            Indexed::Failed { reason } => built.failed.push(format!("{}: {reason}", asset.path)),
        }
    }
    Ok(built)
}

/// The peak store at `dir`, which must exist: opening a store creates a
/// missing directory, and a mistyped path must not leave one behind.
pub fn existing_store(dir: &Path) -> Result<PeakStore, String> {
    if !dir.is_dir() {
        return Err(format!("no peak store at {}", dir.display()));
    }
    PeakStore::open(dir).map_err(|error| error.to_string())
}

/// Fails when `store` is `protected` or lies inside it: the invariant
/// engine's store must not write into the ladder's store or the library.
/// The check runs before the store is opened, which creates it, so a store
/// that does not exist yet is resolved through its nearest existing
/// ancestor; a `..` in the part that does not exist is refused, since
/// creating it could pass through a protected directory. `protected` must
/// be an existing directory: a dangling link could name it once the store
/// is created.
pub fn refuse_inside(store: &Path, protected: &Path) -> Result<(), String> {
    let protected_dir = protected
        .canonicalize()
        .map_err(|error| format!("{}: {error}", protected.display()))?;
    if !protected_dir.is_dir() {
        return Err(format!("{} is not a directory", protected.display()));
    }
    if resolved(store)?.starts_with(protected_dir) {
        return Err(format!(
            "{} lies in {}, which the invariant engine's store must not write into",
            store.display(),
            protected.display()
        ));
    }
    Ok(())
}

/// `path` with symbolic links and `..` resolved as far as it exists, the
/// rest appended; relative paths are taken from the working directory.
/// Fails when the part that does not exist holds a `..`.
fn resolved(path: &Path) -> Result<PathBuf, String> {
    let absolute = std::path::absolute(path).map_err(|error| error.to_string())?;
    let mut existing = absolute.as_path();
    let mut rest = Vec::new();
    loop {
        if let Ok(found) = existing.canonicalize() {
            return Ok(rest.iter().rev().fold(found, |path, part| path.join(part)));
        }
        match (existing.parent(), existing.file_name()) {
            (Some(parent), Some(name)) => {
                rest.push(name.to_owned());
                existing = parent;
            }
            _ => {
                return Err(format!(
                    "{}: a `..` after a directory that does not exist",
                    path.display()
                ));
            }
        }
    }
}

/// The files a ladder store holds a current record of, as a library under
/// the root that store names, and what is left out. The invariant engine's
/// store of a larger collection is built from this list, so that both
/// engines index the same files and nothing the ladder's store leaves out
/// is decoded.
pub struct LadderSources {
    pub library: Library,
    /// Each file left out, with the reason: its record cannot be read, its
    /// path does not stay below the root, or its file has another size or
    /// modification time than the record says (decoding it would describe
    /// other audio).
    pub left_out: Vec<String>,
}

pub fn ladder_sources(ladder: &PeakStore, jobs: usize) -> Result<LadderSources, String> {
    let root = ladder
        .library()
        .map_err(|error| error.to_string())?
        .ok_or_else(|| {
            format!(
                "{} names no library (no `library.txt`), so its files cannot be found",
                ladder.dir().display()
            )
        })?;
    let root = PathBuf::from(root);
    let (assets, problems) = ladder
        .current_sources(&LadderProfile::CURRENT, jobs)
        .map_err(|error| error.to_string())?;
    let mut left_out: Vec<String> = problems
        .iter()
        .map(|problem| format!("unreadable ladder record: {problem}"))
        .collect();
    let checked = map_in_order(&assets, jobs, |asset| source_problem(&root, asset));
    let mut kept = Vec::new();
    for (asset, problem) in assets.into_iter().zip(checked) {
        match problem {
            None => kept.push(asset),
            Some(problem) => left_out.push(format!("{}: {problem}", asset.path)),
        }
    }
    Ok(LadderSources {
        library: Library {
            root,
            assets: kept,
            ..Library::default()
        },
        left_out,
    })
}

/// Why the file of `asset` under `root` cannot be decoded for its ladder
/// record, if it cannot.
fn source_problem(root: &Path, asset: &Asset) -> Option<&'static str> {
    let relative = Path::new(&asset.path);
    if !relative
        .components()
        .all(|component| matches!(component, Component::Normal(_)))
    {
        return Some("the path does not stay below the library's root");
    }
    (!asset.matches_file(&root.join(relative)))
        .then_some("changed or gone since the ladder's record, not decoded")
}

/// What `build_store` checks again after each file is decoded.
#[derive(Clone, Copy)]
pub enum Recheck {
    None,
    /// The file still has the size and modification time of the asset it
    /// was listed as: a file replaced while it waited or while it was
    /// decoded would otherwise keep a record of other audio under the
    /// listed asset, current to every later run.
    SourceUnchanged,
}

/// The identifier of the records the commands read: the chosen profile's,
/// or its refined twin's under `--invariant-refined-records`
/// (`front_end::records_id`).
pub fn records_id() -> String {
    front_end::records_id(&variant::profile())
}

/// The store's records of the library, every file's: a store that lacks
/// some would lower every count measured on it.
pub fn records(library: &Library, store: &PeakStore) -> Result<Vec<PeakRecord>, String> {
    let (records, problems) = load_records_under(library, store, &records_id(), &BTreeSet::new());
    match problems.first() {
        Some(first) => Err(format!(
            "{} lacks current records of {} library files ({first}); run `invariant-store` first",
            store.dir().display(),
            problems.len()
        )),
        None => Ok(records),
    }
}

/// The index of `records` and the seconds it took to build.
fn build_index(records: &[PeakRecord]) -> Result<(Index, f64), String> {
    let started = Instant::now();
    let index = Index::build(records, &variant::profile()).map_err(|error| error.to_string())?;
    Ok((index, started.elapsed().as_secs_f64()))
}

/// The statistics of the store and its index (experiment 0300).
#[derive(Serialize)]
pub struct IndexStats {
    pub profile: String,
    pub design: String,
    pub files: usize,
    pub audio_seconds: f64,
    pub event_points: usize,
    pub event_points_per_second: f64,
    pub postings: usize,
    pub postings_per_second: f64,
    pub index_bytes: usize,
    pub bytes_per_posting: f64,
    pub build_seconds: f64,
    pub buckets: usize,
    pub buckets_in_use: usize,
    /// Postings per bucket in use: mean, median, 99th percentile, largest.
    pub mean_bucket: f64,
    pub median_bucket: usize,
    pub p99_bucket: usize,
    pub largest_bucket: usize,
    /// Share of the postings in the fullest 1% of all buckets.
    pub share_in_fullest_percent: f64,
    /// The postings a lookup reads, averaged over lookups of the index's
    /// own hashes: the bucket's postings within the ratio's window.
    pub mean_postings_per_lookup: f64,
    /// The postings a lookup reads when each record's triplets are formed,
    /// kept and looked up as a query's (`index_stats` with a variant
    /// chosen, `v0` among them; brief 93):
    /// what a variant's lookup costs, neighbours and the query's quota
    /// included.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub mean_postings_per_query_lookup: Option<f64>,
    pub octaves: Vec<Octave>,
}

/// One octave's share of the event points and of the triplets hashed (by
/// the anchor's bin).
#[derive(Serialize)]
pub struct Octave {
    pub from_hz: f64,
    pub event_points: usize,
    pub triplets: usize,
}

/// What the statistics read of the records indexed, summed record by
/// record so that a collection need not be held in memory.
pub struct RecordSums {
    pub files: usize,
    pub audio_seconds: f64,
    pub event_points: usize,
    /// Event points by octave of the profile, lowest first.
    pub octave_points: Vec<usize>,
}

impl RecordSums {
    pub fn new() -> RecordSums {
        RecordSums {
            files: 0,
            audio_seconds: 0.0,
            event_points: 0,
            octave_points: vec![0; PROFILE.bins.div_ceil(PROFILE.bins_per_octave as usize)],
        }
    }

    pub fn add(&mut self, record: &PeakRecord) {
        self.files += 1;
        self.audio_seconds += record.header.duration_seconds;
        self.event_points += record.peaks.len();
        for peak in &record.peaks {
            self.octave_points[peak.bin.round() as usize / PROFILE.bins_per_octave as usize] += 1;
        }
    }
}

pub fn index_stats(records: &[PeakRecord]) -> Result<IndexStats, String> {
    let (index, build_seconds) = build_index(records)?;
    let mut sums = RecordSums::new();
    for record in records {
        sums.add(record);
    }
    let stats = stats_of(&index, build_seconds, &sums);
    if !variant::chosen() {
        return Ok(stats);
    }
    let profile = variant::profile();
    let (mut lookups, mut read) = (0_u64, 0_u64);
    for record in records {
        for fingerprint in invariant::fingerprints(&record.peaks, &profile) {
            lookups += 1;
            read += index.near(fingerprint.hash).len() as u64;
        }
    }
    Ok(IndexStats {
        mean_postings_per_query_lookup: Some(read as f64 / lookups.max(1) as f64),
        ..stats
    })
}

/// The statistics of `index`, built in `build_seconds` from records
/// summed in `sums`.
pub fn stats_of(index: &Index, build_seconds: f64, sums: &RecordSums) -> IndexStats {
    let octave_bins = PROFILE.bins_per_octave as usize;
    let mut octaves: Vec<Octave> = sums
        .octave_points
        .iter()
        .enumerate()
        .map(|(octave, &event_points)| Octave {
            from_hz: PROFILE.frequency((octave * octave_bins) as f64),
            event_points,
            triplets: 0,
        })
        .collect();
    let mut sizes = Vec::new();
    let mut lookups = 0_u64;
    for bucket in index.buckets() {
        if bucket.is_empty() {
            continue;
        }
        sizes.push(bucket.len());
        let mut by_ratio = [0_u64; invariant::hash::RATIO_LEVELS as usize + 1];
        for posting in bucket {
            by_ratio[posting.ratio() as usize] += 1;
            octaves[posting.bin() as usize / octave_bins].triplets += 1;
        }
        let window = invariant::index::RATIO_WINDOW as usize;
        for (ratio, &count) in by_ratio.iter().enumerate() {
            let from = ratio.saturating_sub(window);
            let to = (ratio + window).min(by_ratio.len() - 1);
            lookups += count * by_ratio[from..=to].iter().sum::<u64>();
        }
    }
    sizes.sort_unstable();
    let buckets = index.buckets().count();
    let postings = index.posting_count();
    let RecordSums {
        files,
        audio_seconds,
        event_points,
        ..
    } = *sums;
    let percentile = |share: f64| {
        sizes
            .get(((sizes.len() as f64 * share) as usize).min(sizes.len().saturating_sub(1)))
            .copied()
            .unwrap_or(0)
    };
    let fullest: usize = sizes.iter().rev().take(buckets / 100).sum();
    IndexStats {
        profile: variant::profile_label(),
        design: variant::design_label(),
        files,
        audio_seconds,
        event_points,
        event_points_per_second: event_points as f64 / audio_seconds,
        postings,
        postings_per_second: postings as f64 / audio_seconds,
        index_bytes: index.size_bytes(),
        bytes_per_posting: index.size_bytes() as f64 / postings.max(1) as f64,
        build_seconds,
        buckets,
        buckets_in_use: sizes.len(),
        mean_bucket: postings as f64 / sizes.len().max(1) as f64,
        median_bucket: percentile(0.5),
        p99_bucket: percentile(0.99),
        largest_bucket: sizes.last().copied().unwrap_or(0),
        share_in_fullest_percent: 100.0 * fullest as f64 / postings.max(1) as f64,
        mean_postings_per_lookup: lookups as f64 / postings.max(1) as f64,
        mean_postings_per_query_lookup: None,
        octaves,
    }
}

pub fn print_index_stats(stats: &IndexStats) {
    println!("{}", stats.profile);
    println!(
        "{} files, {:.0} s of audio; {} event points ({:.1}/s); {} postings ({:.1}/s)",
        stats.files,
        stats.audio_seconds,
        stats.event_points,
        stats.event_points_per_second,
        stats.postings,
        stats.postings_per_second
    );
    println!(
        "index: {:.1} MB, {:.2} bytes per posting with its table, built in {:.2} s",
        stats.index_bytes as f64 / 1e6,
        stats.bytes_per_posting,
        stats.build_seconds
    );
    if let Some(read) = stats.mean_postings_per_query_lookup {
        println!(
            "a lookup of the library's own fingerprints, formed and kept as a query's, reads {read:.1} postings ({})",
            stats.design
        );
    }
    println!(
        "buckets: {} of {} in use; postings per bucket in use: mean {:.2}, median {}, 99th percentile {}, largest {}; the fullest 1% of buckets hold {:.1}% of the postings",
        stats.buckets_in_use,
        stats.buckets,
        stats.mean_bucket,
        stats.median_bucket,
        stats.p99_bucket,
        stats.largest_bucket,
        stats.share_in_fullest_percent
    );
    println!(
        "a lookup of one of the index's own hashes reads {:.1} postings on average",
        stats.mean_postings_per_lookup
    );
    println!("{:>10} {:>14} {:>10}", "octave", "event points", "triplets");
    for octave in &stats.octaves {
        println!(
            "{:>7.0} Hz {:>13.1}% {:>9.1}%",
            octave.from_hz,
            100.0 * octave.event_points as f64 / stats.event_points.max(1) as f64,
            100.0 * octave.triplets as f64 / stats.postings.max(1) as f64
        );
    }
}

/// Event points per second of `files` library files drawn with `seed`,
/// for the harness's profile with each tile half-width of `tile_steps`:
/// what the tile is calibrated by.
pub fn print_density(
    library: &Library,
    seed: u64,
    files: usize,
    tile_steps: &[usize],
    jobs: usize,
) -> Result<(), String> {
    let mut drawn: Vec<&str> = library
        .assets
        .iter()
        .map(|asset| asset.path.as_str())
        .collect();
    Rng::new(seed).shuffle(&mut drawn);
    drawn.truncate(files);
    let variants: Vec<FrontEnd> = tile_steps
        .iter()
        .map(|&tile_steps| {
            FrontEnd::new(Profile {
                tile_steps,
                ..front_end::apply(PROFILE)
            })
        })
        .collect();
    // Per file: its seconds, and its event points under each variant.
    let counted: Vec<Result<(f64, Vec<usize>), String>> = map_in_order(&drawn, jobs, |path| {
        let rate = variants[0].profile().sample_rate;
        let audio = decode(&library.root.join(path), rate, Excerpt::default())
            .map_err(|error| error.to_string())?;
        let counts = variants
            .iter()
            .map(|variant| variant.events(&audio.samples, 1).len())
            .collect();
        Ok((audio.samples.len() as f64 / f64::from(rate), counts))
    });
    let counted = counted.into_iter().collect::<Result<Vec<_>, String>>()?;
    println!(
        "event points per second over {} files (seed {seed}): pooled, and the least and most of one file",
        counted.len()
    );
    for (number, variant) in variants.iter().enumerate() {
        let seconds: f64 = counted.iter().map(|(seconds, _)| seconds).sum();
        let points: usize = counted.iter().map(|(_, counts)| counts[number]).sum();
        let per_file = counted
            .iter()
            .map(|(seconds, counts)| counts[number] as f64 / seconds);
        println!(
            "q={:>6.2} tile=+-{:<3} {:>7.1}  ({:.1} to {:.1})",
            variant.profile().q(),
            variant.profile().tile_steps,
            points as f64 / seconds,
            per_file.clone().fold(f64::INFINITY, f64::min),
            per_file.fold(0.0, f64::max)
        );
    }
    Ok(())
}

/// A query as the invariant engine answers it, with what it cost.
struct Answer {
    detections: Vec<Detection>,
    fingerprints: usize,
    analysis_seconds: f64,
    search_seconds: f64,
}

/// Searches `samples` on `jobs` threads: the analysis by blocks of
/// steps, the search by windows; hashing runs on one.
fn answer(
    front_end: &FrontEnd,
    index: &Index,
    search: &invariant::Options,
    samples: &[f32],
    jobs: usize,
) -> Answer {
    let started = Instant::now();
    let events = front_end.events(samples, jobs);
    let analysis_seconds = started.elapsed().as_secs_f64();
    let started = Instant::now();
    let fingerprints = invariant::fingerprints(&events, front_end.profile());
    let query = crate::stretches::Query {
        seconds: samples.len() as f64 / f64::from(front_end.profile().sample_rate),
        analysis_seconds: analysis_seconds + started.elapsed().as_secs_f64(),
    };
    let detections = crate::chain_windows::record(
        index.assets(),
        front_end.profile().hash.quota,
        crate::break_lines::search_traced(
            index,
            &fingerprints,
            front_end.profile(),
            search,
            jobs,
            || {
                crate::stretches::search_traced(
                    index,
                    &fingerprints,
                    front_end.profile(),
                    search,
                    jobs,
                    query,
                )
            },
        ),
    );
    Answer {
        detections,
        fingerprints: fingerprints.len(),
        analysis_seconds,
        search_seconds: started.elapsed().as_secs_f64(),
    }
}

/// The sweep (`sweep::run`) answered by the invariant engine: the same
/// panel, renders and scoring, with the margin of its evidence.
#[derive(Serialize)]
pub struct InvariantSweep {
    pub design: String,
    pub profile: String,
    pub rule: String,
    /// How the report was made (`variant::Made`, brief 112).
    pub invariant: Made,
    #[serde(flatten)]
    pub sweep: SweepReport,
    pub margin: Margin,
    pub mean_fingerprints: f64,
    /// Seconds per query, measured with every thread busy.
    pub mean_analysis_seconds: f64,
    pub mean_search_seconds: f64,
    pub index_build_seconds: f64,
    /// With `--ladder-count`: the ladder's pairs at each detection's
    /// alignment, in the order of `queries` and of their `detections`
    /// (`ladder_count`).
    #[serde(skip_serializing_if = "Option::is_none")]
    pub ladder_counts: Option<Vec<Vec<Option<LadderCount>>>>,
    /// With `--ladder-count`: seconds per query the counts took, on the
    /// query's one thread beside its search.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub mean_ladder_count_seconds: Option<f64>,
}

/// How a sweep's queries were played, as its reports record it.
fn sweep_playback(speeds: Speeds) -> String {
    let name = clap::ValueEnum::to_possible_value(&speeds)
        .map(|value| value.get_name().to_owned())
        .unwrap_or_default();
    format!("sweep --speeds {name}")
}

/// How far the right answers' evidence lies above the rest's, as
/// `calibrate` reports it for the ladder, at each count of windows.
#[derive(Serialize)]
pub struct Margin {
    /// Indexed queries with a detection of their own recording, and
    /// without any.
    pub with_right: usize,
    pub without_right: usize,
    /// By the windows a detection has hits in, fewest first.
    pub by_windows: Vec<WindowsMargin>,
}

/// The detections with hits in `windows` windows.
#[derive(Serialize)]
pub struct WindowsMargin {
    pub windows: u32,
    /// Indexed queries whose strongest right detection is one of these,
    /// and the weakest of those detections.
    pub right: usize,
    pub weakest_right: Option<Strength>,
    /// The strongest of these detections of another recording: on an
    /// indexed query, and on a held-out one.
    pub strongest_wrong: Option<Strength>,
    pub strongest_held_out: Option<Strength>,
}

#[derive(Clone, Serialize)]
pub struct Strength {
    pub hits: u32,
    pub windows: u32,
    pub query: String,
    pub speed_percent: f64,
    pub found: String,
}

pub struct SweepOptions<'a> {
    pub seed: u64,
    pub speeds: Speeds,
    pub same_titles: &'a SameTitles,
    pub panels: &'a Path,
    pub jobs: usize,
}

pub fn run_sweep(
    library: &Library,
    store: &PeakStore,
    clusters: &Clusters,
    work: &Path,
    options: &SweepOptions,
) -> Result<InvariantSweep, String> {
    let records = records(library, store)?;
    let plan = Plan::for_seed(&records, clusters, options.seed, options.panels)?;
    let indexed: Vec<PeakRecord> = records
        .into_iter()
        .filter(|record| !plan.held_out.contains(&record.header.source.path))
        .collect();
    let (index, index_build_seconds) = build_index(&indexed)?;
    drop(indexed);
    sweep_on(
        &index,
        &variant::search_options(),
        index_build_seconds,
        &plan,
        library,
        clusters,
        work,
        options,
    )
}

/// One sweep query searched: the scorer's form, the engine's answer and,
/// with `--ladder-count`, each detection's count and the seconds the
/// counts took.
type Searched = (Query, Answer, Option<(Vec<Option<LadderCount>>, f64)>);

/// The sweep of `plan` searched on `index` with the changes of `search`;
/// `index` holds no held-out file and was built in `index_build_seconds`.
#[allow(clippy::too_many_arguments)]
pub fn sweep_on(
    index: &Index,
    search: &invariant::Options,
    index_build_seconds: f64,
    plan: &Plan,
    library: &Library,
    clusters: &Clusters,
    work: &Path,
    options: &SweepOptions,
) -> Result<InvariantSweep, String> {
    let SweepOptions {
        seed,
        speeds,
        same_titles,
        jobs,
        ..
    } = *options;
    let Plan { held_out, draws } = plan;
    let front_end = FrontEnd::new(variant::profile());
    let renders = sweep_renders(library, draws, speeds, work, seed, jobs)?;

    // One excerpt per thread, each analysed and searched on one thread.
    let searched: Vec<Result<Searched, String>> =
        map_in_order(&renders, jobs, |(draw, speed_percent, path)| {
            let audio = decode(path, PROFILE.sample_rate, Excerpt::default())
                .map_err(|error| error.to_string())?;
            let own_cluster = clusters.cluster_of(&draw.asset);
            let own_title = same_titles.credited(clusters, &own_cluster);
            let answer = crate::chain_windows::labelled(path, || {
                answer(&front_end, index, search, &audio.samples, 1)
            });
            let query = Query {
                asset: draw.asset.clone(),
                held_out: draw.held_out,
                start_seconds: draw.start_seconds,
                speed_percent: *speed_percent,
                detections: answer
                    .detections
                    .iter()
                    .map(|detection| {
                        sweep::outcome_of(
                            &index.asset(detection.asset).path,
                            detection,
                            &own_cluster,
                            &own_title,
                            None,
                        )
                    })
                    .collect(),
                candidates: None,
            };
            let started = Instant::now();
            let counts = ladder_count::chosen()
                .map(|peaks| {
                    ladder_count::counts(peaks, &answer.detections, &audio.samples, |detection| {
                        &index.asset(detection.asset).path
                    })
                })
                .transpose()?;
            let count_seconds = started.elapsed().as_secs_f64();
            Ok((query, answer, counts.map(|counts| (counts, count_seconds))))
        });
    let mut queries = Vec::new();
    let mut answers = Vec::new();
    let mut counts = Vec::new();
    let mut count_seconds = Vec::new();
    for searched in searched {
        let (query, answer, counted) = searched?;
        queries.push(query);
        answers.push(answer);
        if let Some((counted, seconds)) = counted {
            counts.push(counted);
            count_seconds.push(seconds);
        }
    }
    let counting = ladder_count::chosen().is_some();
    let mean_ladder_count_seconds =
        counting.then(|| count_seconds.iter().sum::<f64>() / count_seconds.len().max(1) as f64);
    let ladder_counts = counting.then_some(counts);
    let mean = |of: &dyn Fn(&Answer) -> f64| {
        answers.iter().map(of).sum::<f64>() / answers.len().max(1) as f64
    };
    Ok(InvariantSweep {
        design: variant::design_label(),
        profile: variant::profile_label(),
        rule: gunfinger_core::confidence::invariant_rule().to_string(),
        invariant: Made::of_run(
            &sweep_playback(options.speeds),
            Panel::file(
                &options
                    .panels
                    .join(format!("sweep-seed-{}.json", options.seed)),
            )?,
        ),
        margin: margin(&queries),
        mean_fingerprints: mean(&|answer| answer.fingerprints as f64),
        mean_analysis_seconds: mean(&|answer| answer.analysis_seconds),
        mean_search_seconds: mean(&|answer| answer.search_seconds),
        index_build_seconds,
        ladder_counts,
        mean_ladder_count_seconds,
        sweep: SweepReport {
            seed,
            held_out_clusters: held_out
                .iter()
                .map(|asset| clusters.cluster_of(asset))
                .collect::<BTreeSet<_>>()
                .len(),
            indexed_assets: index.assets().len(),
            per_speed: speeds
                .percents()
                .iter()
                .map(|&speed| sweep::speed_row(speed, &queries))
                .collect(),
            queries,
            set_aside: None,
            set_aside_like: None,
        },
    })
}

/// The sweep's renders of `draws` under `work`, made where missing.
pub fn sweep_renders<'d>(
    library: &Library,
    draws: &'d [Draw],
    speeds: Speeds,
    work: &Path,
    seed: u64,
    jobs: usize,
) -> Result<Vec<(&'d Draw, f64, PathBuf)>, String> {
    let dir = work.join("sweep").join(format!("seed-{seed}"));
    fs::create_dir_all(&dir).map_err(|error| error.to_string())?;
    let source = |draw: &Draw| library.root.join(&draw.asset);
    sweep::render_speeds(source, draws.iter().enumerate(), speeds, &dir, jobs)
}

fn margin(queries: &[Query]) -> Margin {
    let strength = |query: &Query, outcome: &Outcome| Strength {
        hits: outcome.hits,
        windows: outcome.windows,
        query: query.asset.clone(),
        speed_percent: query.speed_percent,
        found: outcome.asset.clone(),
    };
    let mut by_windows: BTreeMap<u32, WindowsMargin> = BTreeMap::new();
    let mut with_right = 0;
    for query in queries {
        // Detections are strongest first, so the first right one is the
        // query's strongest.
        let right = query.detections.iter().find(|outcome| outcome.is_right());
        if let Some(outcome) = right.filter(|_| !query.held_out) {
            with_right += 1;
            let group = group_of(&mut by_windows, outcome.windows);
            group.right += 1;
            if group
                .weakest_right
                .as_ref()
                .is_none_or(|weakest| outcome.hits < weakest.hits)
            {
                group.weakest_right = Some(strength(query, outcome));
            }
        }
        for outcome in query
            .detections
            .iter()
            .filter(|outcome| !outcome.is_right())
        {
            let group = group_of(&mut by_windows, outcome.windows);
            let strongest = if query.held_out {
                &mut group.strongest_held_out
            } else {
                &mut group.strongest_wrong
            };
            if strongest
                .as_ref()
                .is_none_or(|strongest| outcome.hits > strongest.hits)
            {
                *strongest = Some(strength(query, outcome));
            }
        }
    }
    Margin {
        with_right,
        without_right: queries.iter().filter(|query| !query.held_out).count() - with_right,
        by_windows: by_windows.into_values().collect(),
    }
}

/// The group of the detections with hits in `windows` windows.
fn group_of(by_windows: &mut BTreeMap<u32, WindowsMargin>, windows: u32) -> &mut WindowsMargin {
    by_windows.entry(windows).or_insert(WindowsMargin {
        windows,
        right: 0,
        weakest_right: None,
        strongest_wrong: None,
        strongest_held_out: None,
    })
}

pub fn print_sweep(report: &InvariantSweep) {
    println!("{}", report.design);
    println!("{}", report.profile);
    println!("acceptance (experiment 0304): {}", report.rule);
    sweep::print_summary(&report.sweep);
    let held_out_confident = report
        .sweep
        .queries
        .iter()
        .filter(|query| query.held_out)
        .filter(|query| query.detections.iter().any(|outcome| outcome.confident))
        .count();
    println!(
        "held-out queries with a confident detection: {held_out_confident} of {}",
        report
            .sweep
            .queries
            .iter()
            .filter(|query| query.held_out)
            .count()
    );
    let margin = &report.margin;
    println!(
        "indexed queries with a detection of their recording: {}; without: {}",
        margin.with_right, margin.without_right
    );
    println!(
        "{:>7} {:>6} {:>14} {:>16} {:>18}   (hits)",
        "windows", "right", "weakest right", "strongest other", "strongest held-out"
    );
    let hits = |strength: &Option<Strength>| {
        strength
            .as_ref()
            .map_or_else(|| String::from("-"), |strength| strength.hits.to_string())
    };
    for group in &margin.by_windows {
        println!(
            "{:>7} {:>6} {:>14} {:>16} {:>18}",
            group.windows,
            group.right,
            hits(&group.weakest_right),
            hits(&group.strongest_wrong),
            hits(&group.strongest_held_out)
        );
    }
    println!(
        "per query: {:.0} fingerprints; analysis {:.3} s and search {:.4} s with every thread busy; the index was built in {:.2} s",
        report.mean_fingerprints,
        report.mean_analysis_seconds,
        report.mean_search_seconds,
        report.index_build_seconds
    );
}

/// A set scanned by the invariant engine and scored against its manifest
/// as `scan` scores the ladder's (`scoring::score`). The possible tier is
/// left out of the report, not counted as empty: the scorer reads a
/// play's confidence under the ladder's rules.
#[derive(Serialize)]
pub struct InvariantScan {
    pub set: String,
    pub design: String,
    pub profile: String,
    pub rule: String,
    /// How the report was made (`variant::Made`, brief 112).
    pub invariant: Made,
    pub duration_seconds: f64,
    /// Labels of the tracks whose whole clusters were left out of the
    /// index, and the files left out.
    pub left_out_tracks: Vec<String>,
    pub left_out_assets: Vec<String>,
    pub fingerprints: usize,
    pub analysis_seconds: f64,
    pub search_seconds: f64,
    pub referenced: usize,
    pub identified: usize,
    pub wrong: usize,
    pub same_title: usize,
    pub tracks: Vec<TrackResult>,
    /// Confident detections credited to no track.
    pub wrong_identifications: Vec<Detected>,
    /// Every detection, confident or not, that matches no track,
    /// strongest first (the ladder's scan report keeps ten).
    pub false_candidates: Vec<Detected>,
    /// Every detection, strongest first.
    pub detections: Vec<Detected>,
    /// With `--ladder-count`: the ladder's pairs at each detection's
    /// alignment, in the order of `detections` (`ladder_count`).
    #[serde(skip_serializing_if = "Option::is_none")]
    pub ladder_counts: Option<Vec<Option<LadderCount>>>,
    /// With `--pool-breaks`: the pooled plays (`pool_breaks.rs`).
    #[serde(skip_serializing_if = "Option::is_none")]
    pub pooled: Option<Vec<crate::pool_breaks::Pooled>>,
}

#[derive(Serialize)]
pub struct TrackResult {
    pub label: String,
    pub referenced: bool,
    pub identified: bool,
    /// The strongest detection of an accepted file in the track's window,
    /// confident or not.
    pub strongest_candidate: Option<Detected>,
    /// The strongest of its confident detections there, which identifies
    /// it.
    pub strongest_credited: Option<Detected>,
}

/// A detection of the invariant engine, its evidence counted by
/// `Pass::Invariant`.
#[derive(Clone, Serialize)]
pub struct Detected {
    pub asset: String,
    pub start_seconds: f64,
    pub end_seconds: f64,
    pub speed: f64,
    pub windows: u32,
    pub hits: u32,
    pub confident: bool,
    /// Under the union, the invariant engine's counted windows
    /// (`scoring::counted_record`).
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub counted: Option<CountedWindows>,
    /// Where the detection lies in the query and the file, with
    /// `--positions`.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub placed: Option<Placed>,
}

impl From<&Found> for Detected {
    fn from(found: &Found) -> Detected {
        Detected {
            asset: found.asset.clone(),
            start_seconds: found.start_seconds,
            end_seconds: found.end_seconds,
            speed: found.speed,
            windows: found.windows,
            hits: found.hits,
            confident: found.confident,
            counted: found.counted,
            placed: found.placed.clone(),
        }
    }
}

/// What a scan is scored by.
pub struct Scoring<'a> {
    /// The files the manifest's references may name.
    pub referable: &'a Referable,
    pub clusters: &'a Clusters,
    pub same_titles: &'a SameTitles,
}

/// `leave_out` names the tracks whose whole clusters are left out of the
/// index, as `scan --leave-out` does for the ladder.
pub fn run_scan(
    sets_dir: &Path,
    set_name: &str,
    library: &Library,
    store: &PeakStore,
    scoring: &Scoring,
    leave_out: Option<&LeaveOut>,
    jobs: usize,
) -> Result<InvariantScan, String> {
    let set =
        load_set(sets_dir, set_name, scoring.referable).map_err(|problems| problems.join("; "))?;
    let (tracks, assets) = match leave_out {
        Some(leave_out) => left_out(&set, scoring.clusters, leave_out)?,
        None => (Vec::new(), BTreeSet::new()),
    };
    let indexed: Vec<PeakRecord> = records(library, store)?
        .into_iter()
        .filter(|record| !assets.contains(&record.header.source.path))
        .collect();
    let (index, _) = build_index(&indexed)?;
    drop(indexed);
    let search = variant::search_options();
    let left_out = LeftOut { tracks, assets };
    scan_on(&set, set_name, &index, &search, scoring, left_out, jobs)
}

/// What a scan's index leaves out: the tracks, by their labels, and
/// their files.
#[derive(Default)]
pub struct LeftOut {
    pub tracks: Vec<String>,
    pub assets: BTreeSet<String>,
}

/// `set` scanned on `index`, which leaves out the files of `left_out`,
/// with the changes of `search`, and scored.
pub fn scan_on(
    set: &Set,
    set_name: &str,
    index: &Index,
    search: &invariant::Options,
    scoring: &Scoring,
    left_out: LeftOut,
    jobs: usize,
) -> Result<InvariantScan, String> {
    let Scoring {
        clusters,
        same_titles,
        ..
    } = *scoring;
    let LeftOut {
        tracks: left_out_tracks,
        assets: left_out_assets,
    } = left_out;
    let front_end = FrontEnd::new(variant::profile());
    let audio = decode(&set.audio, PROFILE.sample_rate, Excerpt::default())
        .map_err(|error| error.to_string())?;
    let answer = crate::chain_windows::labelled(&set.audio, || {
        answer(&front_end, index, search, &audio.samples, jobs)
    });
    let pooled = crate::pool_breaks::take();
    let ladder_counts = ladder_count::chosen()
        .map(|peaks| {
            ladder_count::counts(peaks, &answer.detections, &audio.samples, |detection| {
                &index.asset(detection.asset).path
            })
        })
        .transpose()?;
    // The scorer's form of a detection; it reads `confident` as given.
    let detections: Vec<Found> = answer
        .detections
        .iter()
        .map(|detection| Found {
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
            overlapping: None,
        })
        .collect();
    let duration_seconds = audio.samples.len() as f64 / f64::from(PROFILE.sample_rate);
    let score = score(
        set,
        duration_seconds,
        &detections,
        &[],
        clusters,
        same_titles,
    );
    let detected = |found: &[Found]| found.iter().map(Detected::from).collect();
    Ok(InvariantScan {
        set: set_name.to_owned(),
        design: variant::design_label(),
        profile: variant::profile_label(),
        rule: gunfinger_core::confidence::invariant_rule().to_string(),
        invariant: Made::of_run("the set's recording", Panel::set(set_name)),
        duration_seconds,
        left_out_tracks,
        left_out_assets: left_out_assets.into_iter().collect(),
        fingerprints: answer.fingerprints,
        analysis_seconds: answer.analysis_seconds,
        search_seconds: answer.search_seconds,
        referenced: score.referenced,
        identified: score.identified,
        wrong: score.wrong,
        same_title: score.same_title,
        tracks: score
            .tracks
            .iter()
            .map(|track| TrackResult {
                label: track.label.clone(),
                referenced: track.referenced,
                identified: track.identified,
                strongest_candidate: track.strongest_candidate.as_ref().map(Detected::from),
                strongest_credited: track
                    .credited
                    .iter()
                    .max_by_key(|found| found.hits)
                    .map(Detected::from),
            })
            .collect(),
        wrong_identifications: detected(&score.wrong_identifications),
        false_candidates: detected(&unmatched(
            set,
            duration_seconds,
            &detections,
            clusters,
            same_titles,
        )),
        detections: detected(&detections),
        ladder_counts,
        pooled,
    })
}

pub fn print_scan(report: &InvariantScan) {
    println!(
        "{}: {}/{} referenced tracks identified, {} wrong identifications, {} same-title credits ({}; the possible tier is not scored)",
        report.set,
        report.identified,
        report.referenced,
        report.wrong,
        report.same_title,
        report.rule
    );
    println!(
        "{:.0} s of audio, {} fingerprints; analysis {:.1} s, search {:.1} s",
        report.duration_seconds,
        report.fingerprints,
        report.analysis_seconds,
        report.search_seconds
    );
    for track in &report.tracks {
        let mark = match (track.referenced, track.identified) {
            (true, true) => "found",
            (true, false) => "MISSED",
            (false, _) => "absent",
        };
        let evidence = track
            .strongest_candidate
            .as_ref()
            .map_or_else(String::new, |found| {
                format!(
                    "  best {} hits/{} windows at {:+.2}%",
                    found.hits,
                    found.windows,
                    (found.speed - 1.0) * 100.0
                )
            });
        println!("  {mark:<7} {}{evidence}", track.label);
    }
    for found in &report.wrong_identifications {
        println!(
            "  WRONG   {} ({} hits/{} windows at {:.0} s)",
            found.asset, found.hits, found.windows, found.start_seconds
        );
    }
    if let Some(found) = report.false_candidates.first() {
        println!(
            "  strongest detection that matches no track: {} hits/{} windows ({})",
            found.hits, found.windows, found.asset
        );
    }
}

/// Seconds per query of the first `queries` indexed excerpts of the
/// sweep's panel at each sweep speed, each searched alone on one thread
/// (experiment 0303).
#[derive(Serialize)]
pub struct Cost {
    pub engine: String,
    pub queries: usize,
    pub excerpt_seconds: f64,
    pub mean_decode_seconds: f64,
    /// The invariant engine: the transform and event points, then hashing
    /// and the search. The ladder analyses the query again on every rung,
    /// so it has one time: `mean_search_seconds`, with no analysis apart.
    pub mean_analysis_seconds: Option<f64>,
    pub mean_search_seconds: f64,
    pub median_total_seconds: f64,
    pub slowest_total_seconds: f64,
    /// The search alone, per query (session 111): the median (of an even
    /// count, the mean of the two middle values), the 95th percentile
    /// (nearest rank) and each query's, in the renders' order.
    pub median_search_seconds: f64,
    pub p95_search_seconds: f64,
    pub search_seconds: Vec<f64>,
}

/// The renders of the first `queries` indexed draws, for either engine's
/// timing.
pub fn cost_renders<'d>(
    library: &Library,
    draws: &'d [Draw],
    work: &Path,
    seed: u64,
    queries: usize,
    jobs: usize,
) -> Result<Vec<(&'d Draw, f64, PathBuf)>, String> {
    let chosen = draws
        .iter()
        .enumerate()
        .filter(|(_, draw)| !draw.held_out)
        .take(queries);
    let dir = work.join("sweep").join(format!("seed-{seed}"));
    fs::create_dir_all(&dir).map_err(|error| error.to_string())?;
    let source = |draw: &Draw| library.root.join(&draw.asset);
    sweep::render_all(source, chosen, &SPEEDS_PERCENT, &dir, jobs)
}

/// Times `search` (which returns its analysis seconds, if it has them
/// apart, and its remaining seconds) on each render, one at a time.
pub fn cost(
    engine: &str,
    renders: &[(&Draw, f64, PathBuf)],
    sample_rate: u32,
    search: impl Fn(&[f32]) -> (Option<f64>, f64),
) -> Result<Cost, String> {
    let mut decode_seconds = 0.0;
    let mut analysis_seconds = None;
    let mut search_seconds = Vec::new();
    let mut totals = Vec::new();
    for (_, _, path) in renders {
        let started = Instant::now();
        let audio =
            decode(path, sample_rate, Excerpt::default()).map_err(|error| error.to_string())?;
        decode_seconds += started.elapsed().as_secs_f64();
        let (analysis, rest) = search(&audio.samples);
        if let Some(analysis) = analysis {
            *analysis_seconds.get_or_insert(0.0) += analysis;
        }
        search_seconds.push(rest);
        totals.push(analysis.unwrap_or(0.0) + rest);
    }
    totals.sort_by(f64::total_cmp);
    let mut searches = search_seconds.clone();
    searches.sort_by(f64::total_cmp);
    let count = renders.len().max(1) as f64;
    Ok(Cost {
        engine: engine.to_owned(),
        queries: renders.len(),
        excerpt_seconds: sweep::EXCERPT_SECONDS,
        mean_decode_seconds: decode_seconds / count,
        mean_analysis_seconds: analysis_seconds.map(|seconds| seconds / count),
        mean_search_seconds: search_seconds.iter().sum::<f64>() / count,
        median_total_seconds: totals.get(totals.len() / 2).copied().unwrap_or(0.0),
        slowest_total_seconds: totals.last().copied().unwrap_or(0.0),
        median_search_seconds: median(&searches),
        p95_search_seconds: nearest_rank(&searches, 0.95),
        search_seconds,
    })
}

/// The middle of `sorted`, the mean of the two middle values of an even
/// count; 0 for none.
fn median(sorted: &[f64]) -> f64 {
    match sorted.len() {
        0 => 0.0,
        count if count % 2 == 1 => sorted[count / 2],
        count => (sorted[count / 2 - 1] + sorted[count / 2]) / 2.0,
    }
}

/// The value at quantile `quantile` of `sorted` by the nearest rank: the
/// smallest value at least that share of the values do not exceed.
fn nearest_rank(sorted: &[f64], quantile: f64) -> f64 {
    let rank = (quantile * sorted.len() as f64).ceil() as usize;
    sorted
        .get(rank.clamp(1, sorted.len().max(1)) - 1)
        .copied()
        .unwrap_or(0.0)
}

/// The invariant engine's side of `cost`: its index of the sweep's
/// indexed records, and the search to time.
pub fn cost_of_invariant(
    library: &Library,
    store: &PeakStore,
    held_out: &BTreeSet<String>,
    renders: &[(&Draw, f64, PathBuf)],
) -> Result<Cost, String> {
    let front_end = FrontEnd::new(variant::profile());
    let indexed: Vec<PeakRecord> = records(library, store)?
        .into_iter()
        .filter(|record| !held_out.contains(&record.header.source.path))
        .collect();
    let (index, _) = build_index(&indexed)?;
    cost("invariant", renders, PROFILE.sample_rate, |samples| {
        let answer = answer(&front_end, &index, &variant::search_options(), samples, 1);
        (Some(answer.analysis_seconds), answer.search_seconds)
    })
}

pub fn print_cost(cost: &Cost) {
    let analysis = cost
        .mean_analysis_seconds
        .map_or_else(String::new, |seconds| format!("analysis {seconds:.4} s, "));
    println!(
        "{}: {} queries of {:.0} s, one at a time on one thread: {analysis}search {:.4} s (decode {:.3} s apart); total median {:.4} s, slowest {:.4} s",
        cost.engine,
        cost.queries,
        cost.excerpt_seconds,
        cost.mean_search_seconds,
        cost.mean_decode_seconds,
        cost.median_total_seconds,
        cost.slowest_total_seconds
    );
}

#[cfg(test)]
mod tests {
    use super::*;

    fn outcome(asset: &str, correct: bool, windows: u32, hits: u32) -> Outcome {
        Outcome {
            asset: asset.to_owned(),
            correct,
            same_title: false,
            confident: false,
            windows,
            hits,
            speed_percent: 0.0,
            fitted: false,
            partner: false,
            verified: None,
            rarity: None,
            counted: None,
            placed: None,
        }
    }

    fn query(asset: &str, held_out: bool, detections: Vec<Outcome>) -> Query {
        Query {
            asset: asset.to_owned(),
            held_out,
            start_seconds: 0.0,
            speed_percent: 0.0,
            detections,
            candidates: None,
        }
    }

    #[test]
    fn the_ladder_stores_files_are_listed_under_its_library_and_changed_files_apart() {
        let dir =
            std::env::temp_dir().join(format!("gunfinger-ladder-sources-{}", std::process::id()));
        let root = dir.join("library");
        std::fs::create_dir_all(root.join("a")).unwrap();
        for name in ["a/kept.mp3", "a/changed.mp3", "unrecorded.mp3"] {
            std::fs::write(root.join(name), b"audio").unwrap();
        }
        let ladder = PeakStore::open(&dir.join("peaks")).unwrap();
        ladder.claim_library(&root).unwrap();
        let scanned = Library::scan(&root).unwrap();
        for asset in scanned
            .assets
            .iter()
            .filter(|asset| asset.path != "unrecorded.mp3")
        {
            ladder
                .save(&PeakRecord {
                    header: gunfinger_core::store::RecordHeader {
                        profile: LadderProfile::CURRENT.id(),
                        source: asset.clone(),
                        duration_seconds: 1.0,
                    },
                    peaks: Vec::new(),
                })
                .unwrap();
        }
        std::fs::write(root.join("a/changed.mp3"), b"other audio").unwrap();
        let named_root = root.canonicalize().unwrap();

        let sources = ladder_sources(&ladder, 2);
        std::fs::remove_dir_all(&dir).unwrap();

        let sources = sources.unwrap();
        assert_eq!(sources.library.root, named_root);
        let listed: Vec<&str> = sources
            .library
            .assets
            .iter()
            .map(|asset| asset.path.as_str())
            .collect();
        assert_eq!(listed, ["a/kept.mp3"]);
        assert_eq!(
            sources.left_out,
            ["a/changed.mp3: changed or gone since the ladder's record, not decoded"]
        );
    }

    #[test]
    fn a_path_that_leaves_the_root_is_not_decoded() {
        let asset = |path: &str| Asset {
            path: path.to_owned(),
            size: 1,
            modified: gunfinger_core::library::Timestamp {
                seconds: 0,
                nanos: 0,
            },
        };
        let root = Path::new("/nowhere/library");

        for path in ["../outside.mp3", "/etc/passwd", "a/../../b.mp3"] {
            assert_eq!(
                source_problem(root, &asset(path)),
                Some("the path does not stay below the library's root"),
                "{path}"
            );
        }
        assert_eq!(
            source_problem(root, &asset("a/b.mp3")),
            Some("changed or gone since the ladder's record, not decoded")
        );
    }

    #[test]
    fn the_invariant_store_may_not_lie_in_a_protected_directory() {
        let protected =
            std::env::temp_dir().join(format!("gunfinger-peaks-{}", std::process::id()));
        std::fs::create_dir_all(&protected).unwrap();

        let itself = refuse_inside(&protected, &protected);
        let inside = refuse_inside(&protected.join("events"), &protected);
        let beside = refuse_inside(&protected.with_extension("events"), &protected);
        let missing = refuse_inside(&protected.join("events"), &protected.join("absent"));
        std::fs::write(protected.join("file"), b"").unwrap();
        let file = refuse_inside(&protected.with_extension("events"), &protected.join("file"));
        std::fs::remove_dir_all(&protected).unwrap();

        assert!(itself.is_err());
        assert!(inside.is_err());
        assert!(beside.is_ok());
        assert!(missing.is_err());
        assert!(file.is_err());
    }

    #[test]
    fn a_dotted_path_through_a_missing_directory_is_refused_and_nothing_is_created() {
        let base = std::env::temp_dir().join(format!("gunfinger-dotted-{}", std::process::id()));
        let protected = base.join("protected");
        let sibling = base.join("sibling");
        std::fs::create_dir_all(&protected).unwrap();
        std::fs::create_dir_all(&sibling).unwrap();

        let into = refuse_inside(&sibling.join("missing/../../protected/events"), &protected);
        let out_of = refuse_inside(&protected.join("missing/../../sibling/events"), &protected);
        let created = protected.join("events").exists() || protected.join("missing").exists();
        std::fs::remove_dir_all(&base).unwrap();

        assert!(into.is_err());
        assert!(out_of.is_err());
        assert!(!created);
    }

    #[cfg(unix)]
    #[test]
    fn a_dangling_link_as_the_protected_directory_is_refused() {
        let base = std::env::temp_dir().join(format!("gunfinger-dangling-{}", std::process::id()));
        std::fs::create_dir_all(&base).unwrap();
        let link = base.join("collection");
        std::os::unix::fs::symlink(base.join("absent"), &link).unwrap();

        let refused = refuse_inside(&link.join("events"), &link);
        let created = base.join("absent").exists();
        std::fs::remove_dir_all(&base).unwrap();

        assert!(refused.is_err());
        assert!(!created);
    }

    #[test]
    fn a_missing_store_inside_a_protected_directory_is_refused_by_any_name() {
        let protected =
            std::env::temp_dir().join(format!("gunfinger-protected-{}", std::process::id()));
        let sibling =
            std::env::temp_dir().join(format!("gunfinger-sibling-{}", std::process::id()));
        std::fs::create_dir_all(&protected).unwrap();
        std::fs::create_dir_all(&sibling).unwrap();
        // Through an existing sibling and `..`: not a prefix by its letters.
        let through_dots = sibling.join("..").join(protected.file_name().unwrap());

        let inside = refuse_inside(&through_dots.join("events"), &protected);
        let beside = refuse_inside(&sibling.join("events"), &protected);
        std::fs::remove_dir_all(&protected).unwrap();
        std::fs::remove_dir_all(&sibling).unwrap();

        assert!(inside.is_err());
        assert!(beside.is_ok());
    }

    #[test]
    fn a_missing_ladder_store_is_refused_and_not_created() {
        let dir = std::env::temp_dir().join(format!("gunfinger-no-ladder-{}", std::process::id()));

        assert!(existing_store(&dir).is_err());
        assert!(!dir.exists());
    }

    #[test]
    fn a_ladder_store_that_names_no_library_gives_no_files() {
        let dir =
            std::env::temp_dir().join(format!("gunfinger-ladder-unnamed-{}", std::process::id()));
        let ladder = PeakStore::open(&dir).unwrap();

        let sources = ladder_sources(&ladder, 2);
        std::fs::remove_dir_all(&dir).unwrap();

        assert!(sources.is_err_and(|error| error.contains("names no library")));
    }

    #[test]
    fn the_margin_groups_each_querys_strongest_right_and_every_other_detection_by_windows() {
        let queries = [
            query(
                "a",
                false,
                vec![
                    outcome("a", true, 3, 80),
                    outcome("x", false, 3, 9),
                    // A weaker right detection of the same query counts nowhere.
                    outcome("a", true, 1, 5),
                    outcome("y", false, 1, 4),
                ],
            ),
            query("b", false, vec![outcome("b", true, 3, 30)]),
            query("c", false, vec![outcome("z", false, 1, 7)]),
            query("h", true, vec![outcome("x", false, 1, 6)]),
        ];

        let margin = margin(&queries);

        assert_eq!((margin.with_right, margin.without_right), (2, 1));
        let hits = |strength: &Option<Strength>| strength.as_ref().map(|strength| strength.hits);
        let rows: Vec<_> = margin
            .by_windows
            .iter()
            .map(|group| {
                (
                    group.windows,
                    group.right,
                    hits(&group.weakest_right),
                    hits(&group.strongest_wrong),
                    hits(&group.strongest_held_out),
                )
            })
            .collect();
        assert_eq!(
            rows,
            [
                (1, 0, None, Some(7), Some(6)),
                (3, 2, Some(30), Some(9), None)
            ]
        );
    }
}
