//! `invariant-nas`: the invariant engine's runs at the scale of a larger
//! collection (session 92), beside the ladder's NAS-scale runs.

use std::cell::RefCell;
use std::collections::BTreeMap;
use std::path::PathBuf;
use std::time::Instant;

use gunfinger_core::decode::{Excerpt, decode};
use gunfinger_core::index::saved;
use gunfinger_core::invariant::hash::Neighbours;
use gunfinger_core::invariant::{self, FrontEnd};
use serde::Serialize;

use crate::files::write_json;
use crate::harness::Harness;
use crate::invariant::scale::{self, Collection, SweepCensus};
use crate::invariant::{
    self as engine, Cost, IndexStats, InvariantScan, InvariantSweep, PROFILE, variant,
};
use crate::invariant::{ladder_count, specificity};
use crate::manifest::load_set;
use crate::sweep::{Plan, Speeds};

#[derive(clap::Args)]
pub struct InvariantNasArgs {
    /// The ladder's store of the collection: its files are the
    /// collection's, its directory's name names the reports, and
    /// `reports/library-<name>/` in --work holds its `library-map.json`
    /// and `duplicate-clusters.json`. Only read.
    #[arg(long, value_name = "DIR")]
    pub ladder_peaks_dir: PathBuf,
    /// The invariant engine's store of the same files, as `invariant-store
    /// --sources-from` wrote it. The corpus library's records are read from
    /// --invariant-peaks-dir.
    #[arg(long, value_name = "DIR")]
    pub collection_peaks_dir: PathBuf,
    /// Opt-in change (session 92): a line's hits must have the shift of
    /// pitch its slope implies on a turntable, or none (key lock).
    /// Reports go to `variant-<changes>/` below the usual directory.
    #[arg(long, value_enum, default_value_t = Pitch::Free)]
    pub pitch: Pitch,
    /// Opt-in change (session 92): leave the fullest PERCENT of the
    /// buckets in use out of every lookup, as the ladder sets aside its
    /// fullest lists (ADR 0014). The limit in postings is read off the
    /// index each run searches.
    #[arg(long, value_name = "PERCENT")]
    pub set_aside_fullest: Option<f64>,
    #[command(subcommand)]
    pub run: Run,
}

#[derive(Clone, Copy, PartialEq, Eq, clap::ValueEnum)]
pub enum Pitch {
    /// Version 0: any shift the line's hits share.
    Free,
    Tied,
}

#[derive(clap::Subcommand)]
pub enum Run {
    /// The index of the corpus and the whole collection: postings and bytes
    /// per second of audio, how full the buckets are, the postings a lookup
    /// reads (`index-stats.json`).
    Stats,
    /// The sweep's panel of a seed searched on the index less the held-out
    /// recordings, scored with the collection's clusters as the ladder's
    /// NAS-scale sweep, with the census of every query's hits.
    Sweep {
        #[arg(long, default_value_t = 2026)]
        seed: u64,
        /// The speeds played, as `sweep --speeds` names them; each but
        /// the sweep's own adds `-<speeds>` to the report's name.
        #[arg(long, value_enum, default_value_t = Speeds::Sweep)]
        speeds: Speeds,
    },
    /// A set's mix searched on the whole index and scored against its
    /// manifest, with the census of its hits.
    Scan { set: String },
    /// How specific the hash is over the index's postings: the values
    /// used, how full the fullest are, the entropy in bits
    /// (`hash-specificity.json`; brief 96). With --ladder-index, the same
    /// for the ladder's pair hash, from its saved index, only read.
    Specificity {
        #[arg(long, value_name = "FILE")]
        ladder_index: Option<PathBuf>,
    },
    /// Seconds per 30 s query, one query at a time: the analysis on one
    /// thread, the search on one thread and on every job.
    Cost {
        #[arg(long, default_value_t = 2026)]
        seed: u64,
        /// Indexed excerpts of the seed's panel timed, each at every sweep
        /// speed.
        #[arg(long, default_value_t = 10)]
        queries: usize,
        /// Which searches are timed: on one thread, on every job, or both.
        #[arg(long, value_enum, default_value_t = Threads::Both)]
        threads: Threads,
        /// Times the same queries again on the same index with lines
        /// fitted over this range of speeds (`--invariant-speeds`'s form,
        /// or `ladder`), after the range the run was given; may be
        /// repeated (session 111).
        #[arg(long, value_name = "RANGE")]
        also_speeds: Vec<String>,
    },
}

/// The searches `invariant-nas cost` times.
#[derive(Clone, Copy, PartialEq, Eq, clap::ValueEnum)]
pub enum Threads {
    One,
    Every,
    Both,
}

pub fn invariant_nas(
    harness: &Harness,
    jobs: usize,
    args: &InvariantNasArgs,
) -> Result<(), String> {
    let work = &harness.paths.work;
    if args
        .set_aside_fullest
        .is_some_and(|percent| !(0.0..100.0).contains(&percent))
    {
        return Err(String::from(
            "--set-aside-fullest takes a percentage from 0 up to 100",
        ));
    }
    if args.set_aside_fullest.is_some() && variant::profile().hash.neighbours != Neighbours::None {
        return Err(String::from(
            "--set-aside-fullest limits the one bucket a lookup reads; a design with neighbouring lookups reads several: leave out one or the other",
        ));
    }
    if harness.search.ladder_count && !matches!(args.run, Run::Sweep { .. } | Run::Scan { .. }) {
        return Err(String::from(
            "--ladder-count counts the pairs of invariant-nas sweep and scan only",
        ));
    }
    let collection = Collection::open(&args.ladder_peaks_dir, &args.collection_peaks_dir, work)?;
    let mut reports = harness
        .invariant_reports()
        .join(format!("library-{}", collection.name));
    if let Some(name) = changes_name(args) {
        reports.push(format!("variant-{name}"));
    }
    let library = harness.library()?;
    if harness.search.ladder_count {
        ladder_count::choose(
            collection.ladder_peaks(&library, engine::existing_store(&harness.paths.peaks_dir)?)?,
        )?;
    }
    let corpus = engine::records(&library, &harness.invariant_store()?)?;
    match &args.run {
        Run::Stats => {
            let built = scale::build(&corpus, &collection, &Default::default(), jobs)?;
            let stats = Stats {
                stats: engine::stats_of(&built.index, built.build_seconds, &built.sums),
                missing: built.missing,
            };
            write_json(&reports.join("index-stats.json"), &stats)?;
            engine::print_index_stats(&stats.stats);
            print_missing(&stats.missing);
        }
        Run::Specificity { ladder_index } => {
            let built = scale::build(&corpus, &collection, &Default::default(), jobs)?;
            drop(corpus);
            let invariant = specificity::of_invariant(&built.index);
            let invariant_assets = built.index.assets().len();
            let missing = built.missing;
            drop(built.index);
            let ladder = match ladder_index {
                Some(path) => {
                    let provenance = saved::provenance(path).map_err(|error| error.to_string())?;
                    let index =
                        saved::load(path, &provenance).map_err(|error| error.to_string())?;
                    Some(LadderSpecificity {
                        index: path.display().to_string(),
                        assets: index.assets().len(),
                        specificity: specificity::of_ladder(&index),
                    })
                }
                None => None,
            };
            let report = HashSpecificity {
                profile: variant::profile_label(),
                invariant_assets,
                invariant,
                missing,
                ladder,
            };
            write_json(&reports.join("hash-specificity.json"), &report)?;
            println!(
                "{}",
                serde_json::to_string_pretty(&report).map_err(|error| error.to_string())?
            );
        }
        Run::Sweep { seed, speeds } => {
            check_panel(harness, *seed)?;
            let clusters = collection.clusters(work)?;
            let plan = Plan::for_seed(&corpus, &clusters, *seed, &harness.paths.panels)?;
            let built = scale::build(&corpus, &collection, &plan.held_out, jobs)?;
            drop(corpus);
            let options = engine::SweepOptions {
                seed: *seed,
                speeds: *speeds,
                same_titles: &harness.same_titles()?,
                panels: &harness.paths.panels,
                jobs,
            };
            let search = search_options(args, &built.index);
            let sweep = engine::sweep_on(
                &built.index,
                &search,
                built.build_seconds,
                &plan,
                &library,
                &clusters,
                work,
                &options,
            )?;
            let renders =
                engine::sweep_renders(&library, &plan.draws, options.speeds, work, *seed, jobs)?;
            let report = NasSweep {
                search: Changes::of(&search),
                sweep,
                census: scale::sweep_census(&built.index, &search, &renders, jobs)?,
                missing: built.missing,
            };
            write_json(
                &reports.join(format!("sweep-seed-{seed}{}.json", speeds.suffix())),
                &report,
            )?;
            engine::print_sweep(&report.sweep);
            print_census("indexed queries", &report.census.indexed);
            print_census("held-out queries", &report.census.held_out);
            print_missing(&report.missing);
        }
        Run::Scan { set } => {
            let built = scale::build(&corpus, &collection, &Default::default(), jobs)?;
            drop(corpus);
            let clusters = collection.clusters(work)?;
            let scoring = engine::Scoring {
                referable: &collection.referable(&library),
                clusters: &clusters,
                same_titles: &harness.same_titles()?,
            };
            let search = search_options(args, &built.index);
            let loaded = load_set(&harness.sets(), set, scoring.referable)
                .map_err(|problems| problems.join("; "))?;
            let scan = engine::scan_on(
                &loaded,
                set,
                &built.index,
                &search,
                &scoring,
                engine::LeftOut::default(),
                jobs,
            )?;
            let audio = decode(&loaded.audio, PROFILE.sample_rate, Excerpt::default())
                .map_err(|error| error.to_string())?;
            let report = NasScan {
                search: Changes::of(&search),
                scan,
                index_build_seconds: built.build_seconds,
                census: scale::census_of(&built.index, &search, &audio.samples, jobs),
                missing: built.missing,
            };
            write_json(&reports.join(format!("scan-{set}.json")), &report)?;
            engine::print_scan(&report.scan);
            print_census("the mix", &report.census);
            print_missing(&report.missing);
        }
        Run::Cost {
            seed,
            queries,
            threads,
            also_speeds,
        } => {
            check_panel(harness, *seed)?;
            let mut ranges = vec![variant::search_options().speeds];
            for text in also_speeds {
                ranges.push(match text.as_str() {
                    "ladder" => invariant::SpeedRange::Ladder,
                    _ => variant::speeds(text)?,
                });
            }
            let clusters = collection.clusters(work)?;
            let plan = Plan::for_seed(&corpus, &clusters, *seed, &harness.paths.panels)?;
            let built = scale::build(&corpus, &collection, &plan.held_out, jobs)?;
            drop(corpus);
            let renders = engine::cost_renders(&library, &plan.draws, work, *seed, *queries, jobs)?;
            let profile = variant::profile();
            let front_end = FrontEnd::new(profile);
            let timed = |search: &invariant::Options, search_jobs: usize| {
                let speeds = search
                    .speeds
                    .design()
                    .unwrap_or_else(|| String::from("ladder"));
                // A wrapper may move the process to other processors on
                // this line (`work/s111/cost.sh`); the pause lets it do so
                // before the first query is timed.
                println!("timing: search on {search_jobs} threads, speeds {speeds}");
                std::thread::sleep(std::time::Duration::from_secs(2));
                let probed = RefCell::new(None::<invariant::probe::SearchProfile>);
                let cost = engine::cost(
                    &format!("invariant, search on {search_jobs} threads"),
                    &renders,
                    PROFILE.sample_rate,
                    |samples| {
                        let started = Instant::now();
                        let events = front_end.events(samples, 1);
                        let analysis = started.elapsed().as_secs_f64();
                        let started = Instant::now();
                        let fingerprints = invariant::fingerprints(&events, &profile);
                        invariant::search_with(
                            &built.index,
                            &fingerprints,
                            &profile,
                            search,
                            search_jobs,
                        );
                        let search_seconds = started.elapsed().as_secs_f64();
                        if let Some(query) = invariant::probe::take() {
                            probed.borrow_mut().get_or_insert_default().add(&query);
                        }
                        (Some(analysis), search_seconds)
                    },
                )?;
                Ok::<_, String>((cost, probed.into_inner().as_ref().map(StageProfile::of)))
            };
            let mut timings = Vec::new();
            for speeds in ranges {
                let search = invariant::Options {
                    speeds,
                    ..search_options(args, &built.index)
                };
                let (one_thread, profile) = match threads {
                    Threads::One | Threads::Both => {
                        let (cost, profile) = timed(&search, 1)?;
                        (Some(cost), profile)
                    }
                    Threads::Every => (None, None),
                };
                let every_job = match threads {
                    Threads::Every | Threads::Both => Some(timed(&search, jobs)?.0),
                    Threads::One => None,
                };
                timings.push(RangeCost {
                    search: Changes::of(&search),
                    one_thread,
                    every_job,
                    one_thread_profile: profile,
                });
            }
            let report = NasCost {
                timings,
                jobs,
                indexed_assets: built.index.assets().len(),
                missing: built.missing,
            };
            write_json(
                &reports.join(format!("query-cost-seed-{seed}.json")),
                &report,
            )?;
            for timing in &report.timings {
                let speeds = timing.search.speeds.as_deref().unwrap_or("ladder");
                for cost in timing.one_thread.iter().chain(&timing.every_job) {
                    println!(
                        "{}, speeds {speeds}: {} queries of {:.0} s, one at a time, the analysis on one thread: analysis {:.4} s, search {:.4} s (median {:.4} s, 95th percentile {:.4} s); total median {:.4} s, slowest {:.4} s",
                        cost.engine,
                        cost.queries,
                        cost.excerpt_seconds,
                        cost.mean_analysis_seconds.unwrap_or(0.0),
                        cost.mean_search_seconds,
                        cost.median_search_seconds,
                        cost.p95_search_seconds,
                        cost.median_total_seconds,
                        cost.slowest_total_seconds
                    );
                }
            }
            println!(
                "{} assets indexed; a 30 s query has 3 or 4 windows, so at most that many threads search it",
                report.indexed_assets
            );
            print_missing(&report.missing);
        }
    }
    Ok(())
}

/// The changes the options name, with the bucket limit read off `index`,
/// and the range of speeds `--invariant-speeds` chose.
fn search_options(args: &InvariantNasArgs, index: &invariant::Index) -> invariant::Options {
    invariant::Options {
        speeds: variant::search_options().speeds,
        pitch: match args.pitch {
            Pitch::Free => invariant::PitchRule::Free,
            Pitch::Tied => invariant::PitchRule::Tied,
        },
        bucket_limit: args
            .set_aside_fullest
            .and_then(|percent| index.fullest_cut(percent / 100.0)),
    }
}

/// The changes' name for the reports' directory, by the options alone:
/// the limit in postings depends on the index, the share does not.
fn changes_name(args: &InvariantNasArgs) -> Option<String> {
    let mut parts = Vec::new();
    if args.pitch == Pitch::Tied {
        parts.push(String::from("pitch-tied"));
    }
    if let Some(percent) = args.set_aside_fullest {
        parts.push(format!("set-aside-fullest-{percent:.3}"));
    }
    (!parts.is_empty()).then(|| parts.join("-"))
}

/// The search's changes as reports record them.
#[derive(Serialize)]
struct Changes {
    pitch: &'static str,
    /// The most postings a bucket looked up holds; `null` for every bucket.
    bucket_limit: Option<usize>,
    /// The range of speeds lines are fitted at, when it is not the
    /// ladder's (brief 100).
    #[serde(skip_serializing_if = "Option::is_none")]
    speeds: Option<String>,
}

impl Changes {
    fn of(options: &invariant::Options) -> Changes {
        Changes {
            speeds: options.speeds.design(),
            pitch: match options.pitch {
                invariant::PitchRule::Free => "free",
                invariant::PitchRule::Tied => "tied",
            },
            bucket_limit: options.bucket_limit,
        }
    }
}

#[derive(Serialize)]
struct HashSpecificity {
    profile: String,
    invariant_assets: usize,
    invariant: specificity::Specificity,
    /// The collection's indexed files without an invariant record.
    missing: Vec<String>,
    #[serde(skip_serializing_if = "Option::is_none")]
    ladder: Option<LadderSpecificity>,
}

/// The ladder's saved index named, so that its assets can be checked
/// against the invariant index's.
#[derive(Serialize)]
struct LadderSpecificity {
    index: String,
    assets: usize,
    #[serde(flatten)]
    specificity: specificity::Specificity,
}

#[derive(Serialize)]
struct Stats {
    #[serde(flatten)]
    stats: IndexStats,
    missing: Vec<String>,
}

#[derive(Serialize)]
struct NasSweep {
    search: Changes,
    #[serde(flatten)]
    sweep: InvariantSweep,
    census: SweepCensus,
    missing: Vec<String>,
}

#[derive(Serialize)]
struct NasScan {
    search: Changes,
    #[serde(flatten)]
    scan: InvariantScan,
    index_build_seconds: f64,
    census: scale::CensusSummary,
    missing: Vec<String>,
}

#[derive(Serialize)]
struct NasCost {
    /// The range the run was given, then each of `--also-speeds`.
    timings: Vec<RangeCost>,
    jobs: usize,
    indexed_assets: usize,
    missing: Vec<String>,
}

/// The cost of the queries under one range of speeds.
#[derive(Serialize)]
struct RangeCost {
    search: Changes,
    #[serde(skip_serializing_if = "Option::is_none")]
    one_thread: Option<Cost>,
    /// The search on `jobs` threads, one window of the query each.
    #[serde(skip_serializing_if = "Option::is_none")]
    every_job: Option<Cost>,
    /// The one-thread searches by stage, summed over the queries, in a
    /// build with the feature `search-profile` (`invariant::probe`).
    #[serde(skip_serializing_if = "Option::is_none")]
    one_thread_profile: Option<StageProfile>,
}

/// `invariant::probe::SearchProfile` by name. The sampled stages are
/// timed on one alignment in `probe::SAMPLE_EVERY`: their seconds here
/// are scaled to every alignment.
#[derive(Serialize)]
struct StageProfile {
    seconds: BTreeMap<&'static str, f64>,
    counts: BTreeMap<&'static str, u64>,
}

impl StageProfile {
    fn of(profile: &invariant::probe::SearchProfile) -> StageProfile {
        use invariant::probe::{Counter, Stage};
        let sampled = profile.count(Counter::SampledSlopes);
        let scale = if sampled == 0 {
            0.0
        } else {
            profile.count(Counter::SlopesTried) as f64 / sampled as f64
        };
        let seconds = Stage::ALL
            .iter()
            .map(|&stage| {
                let seconds = profile.seconds(stage);
                match stage {
                    Stage::FitOffsets | Stage::FitClusters => (stage.name(), seconds * scale),
                    _ => (stage.name(), seconds),
                }
            })
            .collect();
        let counts = Counter::ALL
            .iter()
            .map(|&counter| (counter.name(), profile.count(counter)))
            .collect();
        StageProfile { seconds, counts }
    }
}

/// The seed's panel must exist: drawn here, it would be drawn with the
/// collection's clusters, put the collection's files among the held-out
/// recordings and be saved for later runs (`Harness::check_panel`).
fn check_panel(harness: &Harness, seed: u64) -> Result<(), String> {
    let panel = harness.paths.panels.join(format!("sweep-seed-{seed}.json"));
    if panel.exists() {
        return Ok(());
    }
    Err(format!(
        "{} does not exist; draw it with `sweep --seed {seed}` without --other-peaks-dir first",
        panel.display()
    ))
}

fn print_census(what: &str, census: &scale::CensusSummary) {
    println!(
        "census of {what}: {} queries, {:.0} postings read per lookup; pairs of an asset and a window: {} with hits, mean {:.2} hits, median {}, 99th percentile {}, 99.9th {}, largest {}; {:.1}% with 3 or more",
        census.queries,
        census.hits_per_fingerprint,
        census.groups,
        census.mean_group_hits,
        census.median_group_hits,
        census.p99_group_hits,
        census.p999_group_hits,
        census.largest_group_hits,
        100.0 * census.share_with_3_or_more
    );
}

fn print_missing(missing: &[String]) {
    if let Some(first) = missing.first() {
        println!(
            "{} of the collection's indexed files have no invariant record and are left out, such as {first}",
            missing.len()
        );
    }
}
