//! The invariant engine's commands (ADR 0026), and what `sweep` and
//! `scan` run under `--engine invariant`.

use std::collections::BTreeSet;
use std::path::PathBuf;

use gunfinger_core::indexing::load_records;
use gunfinger_core::invariant::Profile;
use gunfinger_core::profile::Profile as LadderProfile;

use crate::files::write_json;
use crate::harness::{Engine, Harness, UNCHANGED_INDEX};
use crate::invariant::{self, Recheck, survival};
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
    /// With --sources-from: decode these files first (a text file of paths
    /// below the library's root, one per line), then the others in an
    /// order shuffled with --order-seed, so that a store stopped early
    /// holds what a panel needs (brief 121). This orders the queue only:
    /// with several jobs a slow listed file can still be decoding when
    /// later files are written. The records do not depend on the order.
    #[arg(long, requires = "sources_from", value_name = "FILE")]
    pub first: Option<PathBuf>,
    /// With --sources-from: decode the files --first leaves in an order
    /// shuffled with this seed instead of path order.
    #[arg(long, requires = "sources_from", value_name = "SEED")]
    pub order_seed: Option<u64>,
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
    /// `event-survival-seed-<SEED>-variants.json`. A design may end in
    /// `@FRONT-END`, front-end names joined by `+`
    /// (`--invariant-front-end`, brief 121), to measure it on that front
    /// end's event points.
    #[arg(long, value_delimiter = ',')]
    pub variants: Vec<String>,
    /// The speeds played: the sweep's and the half-bin speeds (`sweep`),
    /// or 0.70 to 1.40 for turntable and key lock alike (`wide`, brief
    /// 100; the report's name then ends in `-wide`).
    #[arg(long, value_enum, default_value_t = SurvivalSpeeds::Sweep)]
    pub speeds: SurvivalSpeeds,
    /// Also follow every reference candidate before the quota to the step
    /// that loses it, count the true hits against an index of every
    /// candidate and per 10 s window, and (with `--variants`) render a
    /// bass kill and a low-pass at 2 kHz after the five damages (brief
    /// 117); the report's name then ends in `-before-quota`.
    #[arg(long)]
    pub before_quota: bool,
    /// Also describe every reference event point and give each one not
    /// found again a cause, by octave, with two more renders at speed 1.00
    /// started on the reference's grid of steps and half a step off it
    /// (brief 121); the report's name then ends in `-lost-points`.
    #[arg(long)]
    pub lost_points: bool,
    /// With `--variants`: also render each stage of the broadcast
    /// processing alone at `robust`'s two speeds, and the chain without its
    /// fast compressor, after every other damage (brief 128); the report's
    /// name then ends in `-broadcast-parts`.
    #[arg(long)]
    pub broadcast_parts: bool,
    /// An earlier `event-survival` report whose recordings (every file of
    /// their duplicate clusters) are not drawn, so that a confirmation
    /// measures other recordings (brief 121).
    #[arg(long, value_name = "REPORT")]
    pub avoid: Option<PathBuf>,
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

/// Puts the files `--first` lists first, in its order, and shuffles the
/// others with `--order-seed` (kept in the store's order without it).
fn order_sources(
    assets: &mut Vec<gunfinger_core::library::Asset>,
    args: &InvariantStoreArgs,
) -> Result<(), String> {
    let first: Vec<String> = match &args.first {
        Some(path) => std::fs::read_to_string(path)
            .map_err(|error| format!("{}: {error}", path.display()))?
            .lines()
            .filter(|line| !line.is_empty())
            .map(str::to_owned)
            .collect(),
        None => Vec::new(),
    };
    let mut rest = std::mem::take(assets);
    let mut ordered = Vec::with_capacity(rest.len());
    let mut unmatched = Vec::new();
    for path in &first {
        match rest.iter().position(|asset| &asset.path == path) {
            Some(at) => ordered.push(rest.swap_remove(at)),
            None => unmatched.push(path),
        }
    }
    if let Some(path) = unmatched.first() {
        eprintln!(
            "{} files --first lists are not among the store's sources, such as `{path}`",
            unmatched.len()
        );
    }
    rest.sort_by(|a, b| a.path.cmp(&b.path));
    if let Some(seed) = args.order_seed {
        crate::rng::Rng::new(seed).shuffle(&mut rest);
    }
    eprintln!(
        "{} of {} listed files first, then {} in {}",
        ordered.len(),
        first.len(),
        rest.len(),
        if args.order_seed.is_some() {
            "a seeded order"
        } else {
            "path order"
        }
    );
    ordered.extend(rest);
    *assets = ordered;
    Ok(())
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
            let mut sources = invariant::ladder_sources(&ladder, jobs)?;
            if args.first.is_some() || args.order_seed.is_some() {
                order_sources(&mut sources.library.assets, args)?;
            }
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
        before_quota,
        lost_points,
        broadcast_parts,
        avoid,
    } = args;
    if broadcast_parts && variants.is_empty() {
        return Err(String::from(
            "--broadcast-parts renders damages, which need --variants",
        ));
    }
    let avoid: Vec<String> = match &avoid {
        Some(path) => {
            let text = std::fs::read_to_string(path)
                .map_err(|error| format!("{}: {error}", path.display()))?;
            let report: serde_json::Value = serde_json::from_str(&text)
                .map_err(|error| format!("{}: {error}", path.display()))?;
            report["files"]
                .as_array()
                .ok_or_else(|| format!("{} lists no files", path.display()))?
                .iter()
                .map(|file| {
                    file["asset"]
                        .as_str()
                        .map(str::to_owned)
                        .ok_or_else(|| format!("{}: a file without an asset", path.display()))
                })
                .collect::<Result<_, String>>()?
        }
        None => Vec::new(),
    };
    let (variants, front_ends): (Vec<String>, Vec<Option<String>>) = variants
        .iter()
        .map(|names| match names.split_once('@') {
            Some((design, front_end)) => (design.to_owned(), Some(front_end.to_owned())),
            None => (names.clone(), None),
        })
        .unzip();
    let profiles: Vec<Profile> = if variants.is_empty() {
        vec![invariant::PROFILE]
    } else {
        variants
            .iter()
            .map(|names| invariant::variant::profile_of(names))
            .collect::<Result<_, _>>()?
    };

    let profiles = profiles
        .into_iter()
        .zip(front_ends.iter().chain(std::iter::repeat(&None)))
        .map(|(profile, front_end)| match front_end {
            Some(names) => invariant::front_end::parse(names).map(|change| change.apply(profile)),
            None => Ok(profile),
        })
        .collect::<Result<Vec<Profile>, String>>()?;
    for profile in &profiles {
        invariant::front_end::check(profile)?;
    }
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
            profiles: &profiles,
            damages: !variants.is_empty(),
            speeds: match speeds {
                SurvivalSpeeds::Sweep => survival::Speeds::Sweep,
                SurvivalSpeeds::Wide => survival::Speeds::Wide,
            },
            breakdown: if before_quota {
                survival::Breakdown::BeforeQuota
            } else {
                survival::Breakdown::Standard
            },
            lost_points,
            broadcast_parts,
            avoid: &avoid,
            jobs,
        },
    )?;
    let variants_part = if variants.is_empty() { "" } else { "-variants" };
    let speeds_part = match speeds {
        SurvivalSpeeds::Sweep => "",
        SurvivalSpeeds::Wide => "-wide",
    };
    let breakdown_part = if before_quota { "-before-quota" } else { "" };
    let lost_part = if lost_points { "-lost-points" } else { "" };
    let parts_part = if broadcast_parts {
        "-broadcast-parts"
    } else {
        ""
    };
    let name = format!(
        "event-survival-seed-{seed}{variants_part}{speeds_part}{breakdown_part}{lost_part}{parts_part}.json"
    );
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
