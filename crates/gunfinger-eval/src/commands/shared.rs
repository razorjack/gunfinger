//! The shared-material commands: `shared`, `shared-mixes`, `holders`,
//! `break-search`, `identifiability` and `versions`.

use std::collections::BTreeMap;
use std::path::PathBuf;

use gunfinger_core::store::PeakStore;

use crate::files::{read_json, stem_or, write_json};
use crate::harness::{Engine, Harness, Ladder, UNCHANGED_INDEX};
use crate::invariant::variant::{Made, Panel};
use crate::library_map::LibraryMap;
use crate::padding::OTHER_LIBRARY_PREFIX;
use crate::{break_search, holders, identifiability, pair, shared, shared_mixes, versions};

#[derive(clap::Args)]
pub struct SharedArgs {
    /// The scenarios: JSON with `scenarios`, each naming `name`,
    /// `played`, `related`, `passage_start_seconds`,
    /// `passage_end_seconds` and optionally `played_recording` and
    /// `related_recording` (files of each recording beyond its
    /// duplicate cluster), and optionally `blend_partner` (`file`,
    /// `start_seconds`). The report is `<plan file stem>.json`, with
    /// `shared-` put first when the stem does not start with it.
    pub plan: PathBuf,
    /// Also measure each detection of 20 hits or more in the harmonic
    /// view (brief 66; `harmonic.rs`), with bass-killed and damaged
    /// queries added; the report is `<name>-harmonic.json`.
    #[arg(long)]
    pub harmonic: bool,
    /// Search the queries under this index only: `everything`, `played
    /// left out` or `source left out` (brief 134); the report holds that
    /// index's results alone. `source left out` exists only for
    /// scenarios whose played recording has another indexed file. Needed
    /// with `--ladder-second-grid` and `--break-lines`, whose lines are
    /// labelled by the render alone.
    #[arg(long, value_name = "NAME", value_parser = shared::INDEX_NAMES)]
    pub only_index: Option<String>,
    /// Make each scenario's only queries its `alone` cuts after 0, 1,
    /// ..., 9 s of digital silence (brief 142, as experiment 0146's), so
    /// that each passage starts at every offset of the window grid; the
    /// report is `<name>-silence-offsets.json`.
    #[arg(long, conflicts_with = "harmonic")]
    pub silence_offsets: bool,
}

#[derive(clap::Args)]
pub struct SharedMixesArgs {
    /// The plan, as `scripts/analysis/shared_mixes.py plan` writes it.
    pub plan: PathBuf,
}

#[derive(clap::Args)]
pub struct HoldersArgs {
    /// JSON: a list of `name`, `asset`, `track_start_seconds`,
    /// `track_end_seconds` and optionally `left_out`.
    pub lookups: PathBuf,
}

#[derive(clap::Args)]
pub struct BreakSearchArgs {
    /// JSON: a list of `name`, `file` (a corpus library path, or
    /// `second-library/<path>` with --other-peaks-dir), `start_seconds`,
    /// `end_seconds` and optionally `expected` (files the report lists
    /// when the index does not hold them).
    pub queries: PathBuf,
    /// The report.
    #[arg(long)]
    pub out: PathBuf,
    /// The ladder the passages are searched on: the turntable ladder
    /// (session 74's), the key-locked rungs alone (`key-lock`), or both.
    /// The global `--ladder` does not apply to this command.
    #[arg(long, value_enum, default_value = "turntable")]
    pub passage_ladder: Ladder,
}

#[derive(clap::Args)]
pub struct IdentifiabilityArgs {
    /// The panel, as `scripts/analysis/shared_panel.py` writes it.
    pub panel: PathBuf,
    #[arg(long, value_enum)]
    pub half: PanelHalf,
}

#[derive(clap::Args)]
pub struct VersionsArgs {
    /// JSON: `plays`, as `scripts/analysis/version_plays.py` writes them.
    pub plays: PathBuf,
    /// Where to write the timelines and summaries.
    #[arg(long)]
    pub out: PathBuf,
}

/// The plan's scenarios, rendered into `<work>/shared/<plan name>-<render
/// key>/` (`shared::render_key`); the report is `<plan name>.json`, with
/// `shared-` put first when the name does not start with it.
pub fn shared(harness: &Harness, jobs: usize, args: SharedArgs) -> Result<(), String> {
    let SharedArgs {
        plan: plan_file,
        harmonic,
        only_index,
        silence_offsets,
    } = args;
    let views = if harmonic {
        shared::Views::Harmonic
    } else {
        shared::Views::Off
    };
    if harmonic && harness.search.engine == Engine::Invariant {
        return Err(String::from(
            "--harmonic measures the ladder's detections: it does not take --engine invariant",
        ));
    }
    let plan: shared::Plan = read_json(&plan_file)?;
    let name = stem_or(&plan_file, "shared-material");
    let other_root = other_library_root(harness.other_store()?.as_ref())?;
    let library = harness.library()?;
    let renders = harness.paths.work.join("shared").join(format!(
        "{name}-{}{}",
        shared::render_key(&plan, views),
        if silence_offsets {
            "-silence-offsets"
        } else {
            ""
        }
    ));
    eprintln!("queries rendered in {}", renders.display());
    let mut report = shared::run(
        &plan,
        &library,
        &harness.store()?,
        &harness.clusters()?,
        &shared::Roots {
            library: &library.root,
            other: other_root.as_deref(),
        },
        &renders,
        &shared::Options {
            ladder: &harness.rungs(),
            matching: &harness.search.matching,
            padding: &harness.padding(&UNCHANGED_INDEX)?,
            invariant: harness.invariant_records()?.as_ref(),
            jobs,
            views,
            rarity: harness.search.rarity,
            only_index: only_index.as_deref(),
            silence_offsets,
        },
    )?;
    if let (Some(name), true) = (only_index.as_deref(), report.results.is_empty()) {
        return Err(format!(
            "--only-index {name}: no scenario of the plan has that index"
        ));
    }
    if harness.search.engine == Engine::Invariant {
        report.invariant = Some(Made::of_run(
            "the panel's scenarios",
            Panel::file(&plan_file)?,
        ));
    }
    let report_name = if name.starts_with("shared") {
        name
    } else {
        format!("shared-{name}")
    };
    let report_name = match views {
        shared::Views::Off => report_name,
        shared::Views::Harmonic => format!("{report_name}-harmonic"),
    };
    let report_name = if silence_offsets {
        format!("{report_name}-silence-offsets")
    } else {
        report_name
    };
    write_json(
        &harness.reports().join(format!("{report_name}.json")),
        &report,
    )?;
    shared::print_summary(&report);
    Ok(())
}

/// The plan's mixes, rendered into `<work>/shared-mixes/<plan name>/`
/// (each kept while its truth file matches); the report is `<plan
/// name>.json`.
pub fn shared_mixes(harness: &Harness, jobs: usize, args: SharedMixesArgs) -> Result<(), String> {
    let SharedMixesArgs { plan: plan_file } = args;
    let plan: shared_mixes::Plan = read_json(&plan_file)?;
    let name = stem_or(&plan_file, "shared-mixes");
    let other_root = other_library_root(harness.other_store()?.as_ref())?;
    let library = harness.library()?;
    let report = shared_mixes::run(
        &plan,
        &library,
        &harness.store()?,
        &harness.clusters()?,
        &shared::Roots {
            library: &library.root,
            other: other_root.as_deref(),
        },
        &harness.paths.work.join("shared-mixes").join(&name),
        &shared_mixes::Options {
            ladder: &harness.rungs(),
            matching: &harness.search.matching,
            padding: &harness.padding(&UNCHANGED_INDEX)?,
            sets: &harness.sets(),
            jobs,
        },
    )?;
    write_json(&harness.reports().join(format!("{name}.json")), &report)?;
    shared_mixes::print_summary(&report);
    Ok(())
}

/// The holders of each lookup's span; the report is `holders-<file
/// stem>.json`.
pub fn holders(harness: &Harness, jobs: usize, args: HoldersArgs) -> Result<(), String> {
    let HoldersArgs {
        lookups: lookups_file,
    } = args;
    let lookups: Vec<holders::Lookup> = read_json(&lookups_file)?;
    let name = stem_or(&lookups_file, "lookups");
    let stood_for = match harness.map_file() {
        Some(map_file) => LibraryMap::load(&map_file)?.standing_corpus_files(OTHER_LIBRARY_PREFIX),
        None => BTreeMap::new(),
    };
    let looked = holders::run(
        &lookups,
        &harness.library()?,
        &harness.store()?,
        &holders::Options {
            matching: &harness.search.matching,
            padding: &harness.padding(&UNCHANGED_INDEX)?,
            stood_for: &stood_for,
            jobs,
        },
    )?;
    write_json(
        &harness.reports().join(format!("holders-{name}.json")),
        &looked,
    )?;
    eprintln!(
        "{} lookups, {} without peaks at hand",
        looked.len(),
        looked
            .iter()
            .filter(|looked| looked.error.is_some())
            .count()
    );
    Ok(())
}

/// The holders of each query's passage, with every list and filtered.
pub fn break_search(harness: &Harness, jobs: usize, args: BreakSearchArgs) -> Result<(), String> {
    let BreakSearchArgs {
        queries,
        out,
        passage_ladder,
    } = args;
    let queries: Vec<break_search::Query> = read_json(&queries)?;
    let report = break_search::run(
        &queries,
        &break_search::Sources {
            library: &harness.library()?,
            store: &harness.store()?,
            padding: &harness.padding(&UNCHANGED_INDEX)?,
            clusters: &harness.clusters()?,
        },
        passage_ladder,
        jobs,
    )?;
    write_json(&out, &report)?;
    break_search::print_summary(&report);
    println!("wrote {}", out.display());
    Ok(())
}

pub fn identifiability(harness: &Harness, args: IdentifiabilityArgs) -> Result<(), String> {
    let IdentifiabilityArgs {
        panel: panel_file,
        half,
    } = args;
    let panel: identifiability::Panel = read_json(&panel_file)?;
    let other = harness.other_store()?;
    let other_root = other_library_root(other.as_ref())?;
    let library = harness.library()?;
    let report = identifiability::run(
        &panel,
        half.name(),
        &pair::Sources {
            library: &library,
            store: &harness.store()?,
            other: other.as_ref(),
        },
        &shared::Roots {
            library: &library.root,
            other: other_root.as_deref(),
        },
    )?;
    write_json(
        &harness
            .base_reports()
            .join(format!("identifiability-{}.json", half.name())),
        &report,
    )?;
    identifiability::print_summary(&report);
    Ok(())
}

pub fn versions(harness: &Harness, jobs: usize, args: VersionsArgs) -> Result<(), String> {
    let VersionsArgs { plays, out } = args;
    let list: versions::PlayList = read_json(&plays)?;
    let other = harness.other_store()?;
    let other_root = other_library_root(other.as_ref())?;
    let library = harness.library()?;
    let verified = versions::run(
        &list.plays,
        &pair::Sources {
            library: &library,
            store: &harness.store()?,
            other: other.as_ref(),
        },
        &shared::Roots {
            library: &library.root,
            other: other_root.as_deref(),
        },
        jobs,
    )?;
    write_json(&out, &verified)?;
    versions::print_summary(&verified);
    Ok(())
}

/// A half of a shared-material panel.
#[derive(Clone, Copy, clap::ValueEnum)]
pub enum PanelHalf {
    Development,
    Validation,
}

impl PanelHalf {
    fn name(self) -> &'static str {
        match self {
            PanelHalf::Development => "development",
            PanelHalf::Validation => "validation",
        }
    }
}

/// The root of the other library's files, as its store names it.
fn other_library_root(other: Option<&PeakStore>) -> Result<Option<PathBuf>, String> {
    let Some(other) = other else {
        return Ok(None);
    };
    let root = other
        .library()
        .map_err(|error| error.to_string())?
        .ok_or_else(|| {
            format!(
                "{} names no library, so the files there cannot be found",
                other.dir().display()
            )
        })?;
    Ok(Some(PathBuf::from(root)))
}
