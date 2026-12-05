//! The invariant engine's commands (ADR 0026), and what `sweep` and
//! `scan` run under `--engine invariant`.

use std::collections::BTreeSet;

use gunfinger_core::indexing::load_records;
use gunfinger_core::invariant::Profile;
use gunfinger_core::profile::Profile as LadderProfile;

use crate::files::write_json;
use crate::harness::{Engine, Harness, UNCHANGED_INDEX};
use crate::invariant::{self, survival};
use crate::sweep::Plan;

#[derive(clap::Args)]
pub struct EventDensityArgs {
    #[arg(long, default_value_t = 2026)]
    pub seed: u64,
    /// Library files measured, drawn with the seed.
    #[arg(long, default_value_t = 12)]
    pub files: usize,
    /// The tile's half-widths in steps to measure, with each atom length.
    #[arg(long, value_delimiter = ',', required = true)]
    pub tile_steps: Vec<usize>,
}

#[derive(Clone, Copy, clap::Args)]
pub struct EventSurvivalArgs {
    #[arg(long, default_value_t = 2026)]
    pub seed: u64,
    /// Recordings measured, one excerpt of each, drawn with the seed.
    #[arg(long, default_value_t = 24)]
    pub files: usize,
}

#[derive(Clone, Copy, clap::Args)]
pub struct QueryCostArgs {
    #[arg(long, default_value_t = 2026)]
    pub seed: u64,
    /// Indexed excerpts of the seed's sweep panel timed, each at every
    /// sweep speed.
    #[arg(long, default_value_t = 10)]
    pub queries: usize,
}

/// The two atom lengths experiment 0299 decides between.
const CANDIDATES: [Profile; 2] = [Profile::Q_OF_72_BINS, Profile::Q_OF_36_BINS];

pub fn invariant_store(harness: &Harness, jobs: usize) -> Result<(), String> {
    let built = invariant::build_store(&harness.library()?, &harness.invariant_store()?, jobs)?;
    println!(
        "{}",
        serde_json::to_string(&built).map_err(|error| error.to_string())?
    );
    match built.failed.first() {
        Some(first) => Err(format!(
            "{} files have no record, such as {first}",
            built.failed.len()
        )),
        None => Ok(()),
    }
}

pub fn invariant_stats(harness: &Harness) -> Result<(), String> {
    let records = invariant::records(&harness.library()?, &harness.invariant_store()?)?;
    let stats = invariant::index_stats(&records)?;
    write_json(&reports(harness).join("index-stats.json"), &stats)?;
    invariant::print_index_stats(&stats);
    Ok(())
}

pub fn event_density(harness: &Harness, jobs: usize, args: EventDensityArgs) -> Result<(), String> {
    let EventDensityArgs {
        seed,
        files,
        tile_steps,
    } = args;
    if tile_steps.iter().any(|&steps| steps < 2) {
        return Err(String::from(
            "a tile reaches at least 2 steps to either side: the refinement reads the steps beside it",
        ));
    }
    invariant::print_density(
        &harness.library()?,
        seed,
        files,
        &CANDIDATES,
        &tile_steps,
        jobs,
    )
}

pub fn event_survival(
    harness: &Harness,
    jobs: usize,
    args: EventSurvivalArgs,
) -> Result<(), String> {
    let EventSurvivalArgs { seed, files } = args;
    let library = harness.library()?;
    // The ladder's records are read for the files' lengths only.
    let (records, _) = load_records(
        &library,
        &harness.store()?,
        &LadderProfile::CURRENT,
        &BTreeSet::new(),
    );
    let durations: Vec<(String, f64)> = records
        .into_iter()
        .map(|record| (record.header.source.path, record.header.duration_seconds))
        .collect();
    let report = survival::run(
        &library,
        &durations,
        &harness.corpus_clusters()?,
        &harness.paths.work,
        &survival::Options {
            seed,
            files,
            candidates: &CANDIDATES,
            jobs,
        },
    )?;
    write_json(
        &reports(harness).join(format!("event-survival-seed-{seed}.json")),
        &report,
    )?;
    survival::print(&report);
    Ok(())
}

/// `sweep --engine invariant`.
pub fn sweep(harness: &Harness, seed: u64, jobs: usize) -> Result<(), String> {
    let report = invariant::run_sweep(
        &harness.library()?,
        &harness.invariant_store()?,
        &harness.corpus_clusters()?,
        &harness.paths.work,
        &invariant::SweepOptions {
            seed,
            same_titles: &harness.same_titles()?,
            panels: &harness.paths.panels,
            jobs,
        },
    )?;
    write_json(
        &harness.reports().join(format!("sweep-seed-{seed}.json")),
        &report,
    )?;
    invariant::print_sweep(&report);
    Ok(())
}

/// `scan --engine invariant`.
pub fn scan(harness: &Harness, set: &str, jobs: usize) -> Result<(), String> {
    let library = harness.library()?;
    let report = invariant::run_scan(
        &harness.sets(),
        set,
        &library,
        &harness.invariant_store()?,
        &invariant::Scoring {
            referable: &harness.referable(&library)?,
            clusters: &harness.corpus_clusters()?,
            same_titles: &harness.same_titles()?,
        },
        jobs,
    )?;
    write_json(&harness.reports().join(format!("scan-{set}.json")), &report)?;
    invariant::print_scan(&report);
    Ok(())
}

/// Seconds per query of the engine `--engine` names, on the same renders
/// for either.
pub fn query_cost(harness: &Harness, jobs: usize, args: QueryCostArgs) -> Result<(), String> {
    let QueryCostArgs { seed, queries } = args;
    let library = harness.library()?;
    let ladder_profile = LadderProfile::CURRENT;
    let (records, _) = load_records(
        &library,
        &harness.store()?,
        &ladder_profile,
        &BTreeSet::new(),
    );
    let Plan { held_out, draws } = Plan::for_seed(
        &records,
        &harness.corpus_clusters()?,
        seed,
        &harness.paths.panels,
    )?;
    let renders =
        invariant::cost_renders(&library, &draws, &harness.paths.work, seed, queries, jobs)?;
    let cost = match harness.search.engine {
        Engine::Invariant => {
            drop(records);
            invariant::cost_of_invariant(
                &library,
                &harness.invariant_store()?,
                &held_out,
                &renders,
            )?
        }
        Engine::Ladder => {
            let matching = &harness.search.matching;
            let index = matching.index(harness.padding(&UNCHANGED_INDEX)?.index(
                &records,
                &ladder_profile,
                &held_out,
            )?);
            let rungs = harness.rungs();
            invariant::cost("ladder", &renders, ladder_profile.sample_rate, |samples| {
                let started = std::time::Instant::now();
                matching.search(&index, samples, &ladder_profile, &rungs, 1);
                (None, started.elapsed().as_secs_f64())
            })?
        }
    };
    write_json(
        &harness
            .reports()
            .join(format!("query-cost-seed-{seed}.json")),
        &cost,
    )?;
    invariant::print_cost(&cost);
    Ok(())
}

/// Where the invariant engine's own commands write, whatever `--engine`.
fn reports(harness: &Harness) -> std::path::PathBuf {
    harness.paths.work.join("reports").join("engine-invariant")
}
