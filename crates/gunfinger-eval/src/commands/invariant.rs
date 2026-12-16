//! The invariant engine's commands (ADR 0026), and what `sweep` and
//! `scan` run under `--engine invariant`.

use std::collections::BTreeSet;
use std::path::PathBuf;

use gunfinger_core::indexing::load_records;
use gunfinger_core::invariant::Profile;
use gunfinger_core::profile::Profile as LadderProfile;

use crate::files::write_json;
use crate::harness::{Engine, Harness, UNCHANGED_INDEX};
use crate::invariant::{self, Recheck, blend_bound, survival};
use crate::scan::LeaveOut;
use crate::sweep::{Plan, Speeds};

#[derive(clap::Args)]
pub struct InvariantStoreArgs {
    /// Instead of the corpus library, take the files this ladder store
    /// holds a current record of, in the library it names (its
    /// `library.txt`), so that both engines index the same files. A file
    /// whose size or modification time differs from its ladder record, or
    /// changes while it is decoded, is reported and gets no record. The
    /// ladder store is only read.
    #[arg(long, value_name = "DIR")]
    pub sources_from: Option<PathBuf>,
    /// With --sources-from: print the files that would be decoded, and
    /// those left out, and decode nothing; fails when any is left out.
    #[arg(long, requires = "sources_from")]
    pub list: bool,
}

#[derive(clap::Args)]
pub struct EventDensityArgs {
    #[arg(long, default_value_t = 2026)]
    pub seed: u64,
    /// Library files measured, drawn with the seed.
    #[arg(long, default_value_t = 12)]
    pub files: usize,
    /// The tile's half-widths in steps to measure.
    #[arg(long, value_delimiter = ',', required = true)]
    pub tile_steps: Vec<usize>,
}

#[derive(Clone, clap::Args)]
pub struct EventSurvivalArgs {
    #[arg(long, default_value_t = 2026)]
    pub seed: u64,
    /// Recordings measured, one excerpt of each, drawn with the seed.
    #[arg(long, default_value_t = 24)]
    pub files: usize,
    /// Hash designs measured side by side on the same renders: `v0`, or
    /// variant names joined by `+` (`--invariant-variant`), separated by
    /// commas. The renders then include five damages as `robust` makes
    /// them (briefs 93 and 101), and the report is
    /// `event-survival-seed-<SEED>-variants.json`.
    #[arg(long, value_delimiter = ',')]
    pub variants: Vec<String>,
    /// The speeds played: the sweep's and the half-bin speeds (`sweep`),
    /// or 0.70 to 1.40 for turntable and key lock alike (`wide`, brief
    /// 100; the report's name then ends in `-wide`).
    #[arg(long, value_enum, default_value_t = SurvivalSpeeds::Sweep)]
    pub speeds: SurvivalSpeeds,
    /// Measure blends instead (brief 120, step 1): each excerpt with the
    /// next one drawn under it at 0, -6 and -10 dB, plain or beatmatched,
    /// and the quieter record's true hits with the louder record's event
    /// points kept, left out of the partners and removed
    /// (`event-survival-seed-<SEED>-second-record.json`).
    #[arg(long, conflicts_with = "speeds")]
    pub second_record: bool,
}

#[derive(Clone, Copy, PartialEq, Eq, clap::ValueEnum)]
pub enum SurvivalSpeeds {
    Sweep,
    Wide,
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

pub fn invariant_store(
    harness: &Harness,
    jobs: usize,
    args: &InvariantStoreArgs,
) -> Result<(), String> {
    let built = match &args.sources_from {
        None => invariant::build_store(
            &harness.library()?,
            &harness.invariant_store()?,
            Recheck::None,
            jobs,
        )?,
        Some(dir) => {
            let ladder = invariant::existing_store(dir)?;
            let sources = invariant::ladder_sources(&ladder, jobs)?;
            if args.list {
                return list(&sources);
            }
            let destination = &harness.paths.invariant_peaks_dir;
            invariant::refuse_inside(destination, ladder.dir())?;
            invariant::refuse_inside(destination, &sources.library.root)?;
            let store = harness.invariant_store()?;
            let mut built =
                invariant::build_store(&sources.library, &store, Recheck::SourceUnchanged, jobs)?;
            built.files += sources.left_out.len();
            built.failed.extend(sources.left_out);
            built
        }
    };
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

/// `invariant-store --list`: the files a build would decode, then those it
/// would leave out, which fail the command so that an incomplete list is
/// never taken for the whole.
fn list(sources: &invariant::LadderSources) -> Result<(), String> {
    for asset in &sources.library.assets {
        println!("{}", asset.path);
    }
    for left_out in &sources.left_out {
        println!("left out: {left_out}");
    }
    match sources.left_out.len() {
        0 => Ok(()),
        count => Err(format!("{count} of the ladder store's files are left out")),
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
    invariant::print_density(&harness.library()?, seed, files, &tile_steps, jobs)
}

pub fn event_survival(
    harness: &Harness,
    jobs: usize,
    args: EventSurvivalArgs,
) -> Result<(), String> {
    let EventSurvivalArgs {
        seed,
        files,
        variants,
        speeds,
        second_record,
    } = args;
    let profiles: Vec<Profile> = if variants.is_empty() {
        vec![invariant::PROFILE]
    } else {
        variants
            .iter()
            .map(|names| match names.as_str() {
                "v0" => Ok(invariant::PROFILE),
                names => invariant::variant::design(names).map(|hash| Profile {
                    hash,
                    ..invariant::PROFILE
                }),
            })
            .collect::<Result<_, _>>()?
    };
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
    if second_record {
        let report = blend_bound::run(
            &library,
            &durations,
            &harness.corpus_clusters()?,
            &harness.paths.work,
            &blend_bound::Options {
                seed,
                files,
                profiles: &profiles,
                jobs,
            },
        )?;
        let name = format!("event-survival-seed-{seed}-second-record.json");
        write_json(&reports(harness).join(name), &report)?;
        blend_bound::print(&report);
        return Ok(());
    }
    let report = survival::run(
        &library,
        &durations,
        &harness.corpus_clusters()?,
        &harness.paths.work,
        &survival::Options {
            seed,
            files,
            profiles: &profiles,
            damages: !variants.is_empty(),
            speeds: match speeds {
                SurvivalSpeeds::Sweep => survival::Speeds::Sweep,
                SurvivalSpeeds::Wide => survival::Speeds::Wide,
            },
            jobs,
        },
    )?;
    let variants_part = if variants.is_empty() { "" } else { "-variants" };
    let speeds_part = match speeds {
        SurvivalSpeeds::Sweep => "",
        SurvivalSpeeds::Wide => "-wide",
    };
    let name = format!("event-survival-seed-{seed}{variants_part}{speeds_part}.json");
    write_json(&reports(harness).join(name), &report)?;
    survival::print(&report);
    Ok(())
}

/// `sweep --engine invariant`.
pub fn sweep(harness: &Harness, seed: u64, speeds: Speeds, jobs: usize) -> Result<(), String> {
    let report = invariant::run_sweep(
        &harness.library()?,
        &harness.invariant_store()?,
        &harness.corpus_clusters()?,
        &harness.paths.work,
        &invariant::SweepOptions {
            seed,
            speeds,
            same_titles: &harness.same_titles()?,
            panels: &harness.paths.panels,
            jobs,
        },
    )?;
    write_json(
        &harness
            .reports()
            .join(format!("sweep-seed-{seed}{}.json", speeds.suffix())),
        &report,
    )?;
    invariant::print_sweep(&report);
    Ok(())
}

/// `scan --engine invariant`, written to `report_name`.
pub fn scan(
    harness: &Harness,
    set: &str,
    leave_out: Option<&LeaveOut>,
    report_name: &str,
    jobs: usize,
) -> Result<(), String> {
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
        leave_out,
        jobs,
    )?;
    write_json(&harness.reports().join(report_name), &report)?;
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

/// Where the invariant engine's own commands write, whatever `--engine`:
/// below the chosen variant's directory when one is chosen.
fn reports(harness: &Harness) -> std::path::PathBuf {
    harness.invariant_reports()
}
