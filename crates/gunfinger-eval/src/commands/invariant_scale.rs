//! `invariant-nas`: the invariant engine's runs at the scale of a larger
//! collection (session 92), beside the ladder's NAS-scale runs.

use std::path::PathBuf;
use std::time::Instant;

use gunfinger_core::decode::{Excerpt, decode};
use gunfinger_core::invariant::{self, FrontEnd};
use serde::Serialize;

use crate::files::write_json;
use crate::harness::Harness;
use crate::invariant::scale::{self, Collection, SweepCensus};
use crate::invariant::{self as engine, Cost, IndexStats, InvariantScan, InvariantSweep, PROFILE};
use crate::sweep::Plan;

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
    #[command(subcommand)]
    pub run: Run,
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
    },
    /// A set's mix searched on the whole index and scored against its
    /// manifest, with the census of its hits.
    Scan { set: String },
    /// Seconds per 30 s query, one query at a time: the analysis on one
    /// thread, the search on one thread and on every job.
    Cost {
        #[arg(long, default_value_t = 2026)]
        seed: u64,
        /// Indexed excerpts of the seed's panel timed, each at every sweep
        /// speed.
        #[arg(long, default_value_t = 10)]
        queries: usize,
    },
}

pub fn invariant_nas(
    harness: &Harness,
    jobs: usize,
    args: &InvariantNasArgs,
) -> Result<(), String> {
    let work = &harness.paths.work;
    let collection = Collection::open(&args.ladder_peaks_dir, &args.collection_peaks_dir, work)?;
    let reports = work
        .join("reports")
        .join("engine-invariant")
        .join(format!("library-{}", collection.name));
    let library = harness.library()?;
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
        Run::Sweep { seed } => {
            check_panel(harness, *seed)?;
            let clusters = collection.clusters(work)?;
            let plan = Plan::for_seed(&corpus, &clusters, *seed, &harness.paths.panels)?;
            let built = scale::build(&corpus, &collection, &plan.held_out, jobs)?;
            drop(corpus);
            let options = engine::SweepOptions {
                seed: *seed,
                same_titles: &harness.same_titles()?,
                panels: &harness.paths.panels,
                jobs,
            };
            let sweep = engine::sweep_on(
                &built.index,
                built.build_seconds,
                &plan,
                &library,
                &clusters,
                work,
                &options,
            )?;
            let renders = engine::sweep_renders(&library, &plan.draws, work, *seed, jobs)?;
            let report = NasSweep {
                sweep,
                census: scale::sweep_census(&built.index, &renders, jobs)?,
                missing: built.missing,
            };
            write_json(&reports.join(format!("sweep-seed-{seed}.json")), &report)?;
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
            let scan = engine::scan_on(&harness.sets(), set, &built.index, &scoring, jobs)?;
            let audio_path = crate::manifest::load_set(&harness.sets(), set, scoring.referable)
                .map_err(|problems| problems.join("; "))?
                .audio;
            let audio = decode(&audio_path, PROFILE.sample_rate, Excerpt::default())
                .map_err(|error| error.to_string())?;
            let report = NasScan {
                scan,
                index_build_seconds: built.build_seconds,
                census: scale::census_of(&built.index, &audio.samples, jobs),
                missing: built.missing,
            };
            write_json(&reports.join(format!("scan-{set}.json")), &report)?;
            engine::print_scan(&report.scan);
            print_census("the mix", &report.census);
            print_missing(&report.missing);
        }
        Run::Cost { seed, queries } => {
            check_panel(harness, *seed)?;
            let clusters = collection.clusters(work)?;
            let plan = Plan::for_seed(&corpus, &clusters, *seed, &harness.paths.panels)?;
            let built = scale::build(&corpus, &collection, &plan.held_out, jobs)?;
            drop(corpus);
            let renders = engine::cost_renders(&library, &plan.draws, work, *seed, *queries, jobs)?;
            let front_end = FrontEnd::new(PROFILE);
            let timed = |search_jobs: usize| {
                engine::cost(
                    &format!("invariant, search on {search_jobs} threads"),
                    &renders,
                    PROFILE.sample_rate,
                    |samples| {
                        let started = Instant::now();
                        let events = front_end.events(samples, 1);
                        let analysis = started.elapsed().as_secs_f64();
                        let started = Instant::now();
                        let fingerprints = invariant::fingerprints(&events, &PROFILE);
                        invariant::search(&built.index, &fingerprints, &PROFILE, search_jobs);
                        (Some(analysis), started.elapsed().as_secs_f64())
                    },
                )
            };
            let report = NasCost {
                one_thread: timed(1)?,
                every_job: timed(jobs)?,
                jobs,
                indexed_assets: built.index.assets().len(),
                missing: built.missing,
            };
            write_json(
                &reports.join(format!("query-cost-seed-{seed}.json")),
                &report,
            )?;
            for cost in [&report.one_thread, &report.every_job] {
                println!(
                    "{}: {} queries of {:.0} s, one at a time, the analysis on one thread: analysis {:.4} s, search {:.4} s; total median {:.4} s, slowest {:.4} s",
                    cost.engine,
                    cost.queries,
                    cost.excerpt_seconds,
                    cost.mean_analysis_seconds.unwrap_or(0.0),
                    cost.mean_search_seconds,
                    cost.median_total_seconds,
                    cost.slowest_total_seconds
                );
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

#[derive(Serialize)]
struct Stats {
    #[serde(flatten)]
    stats: IndexStats,
    missing: Vec<String>,
}

#[derive(Serialize)]
struct NasSweep {
    #[serde(flatten)]
    sweep: InvariantSweep,
    census: SweepCensus,
    missing: Vec<String>,
}

#[derive(Serialize)]
struct NasScan {
    #[serde(flatten)]
    scan: InvariantScan,
    index_build_seconds: f64,
    census: scale::CensusSummary,
    missing: Vec<String>,
}

#[derive(Serialize)]
struct NasCost {
    one_thread: Cost,
    /// The search on `jobs` threads, one window of the query each.
    every_job: Cost,
    jobs: usize,
    indexed_assets: usize,
    missing: Vec<String>,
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
