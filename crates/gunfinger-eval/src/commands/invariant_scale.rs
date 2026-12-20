//! `invariant-nas`: the invariant engine's runs at the scale of a larger
//! collection (session 92), beside the ladder's NAS-scale runs.

use std::cell::RefCell;
use std::collections::BTreeSet;
use std::path::{Path, PathBuf};
use std::time::Instant;

use gunfinger_core::decode::{Excerpt, decode};
use gunfinger_core::index::saved;
use gunfinger_core::indexing::load_records;
use gunfinger_core::invariant::hash::Neighbours;
use gunfinger_core::invariant::{self, FrontEnd};
use gunfinger_core::parallel::map_in_order;
use gunfinger_core::profile::Profile as LadderProfile;
use serde::Serialize;

use crate::files::write_json;
use crate::harness::{Harness, Ladder};
use crate::invariant::scale::{self, Collection, SweepCensus};
use crate::invariant::search_profile::StageProfile;
use crate::invariant::{
    self as engine, Cost, IndexStats, InvariantScan, InvariantSweep, PROFILE, variant,
};
use crate::invariant::{ladder_count, specificity};
use crate::library_map::LibraryMap;
use crate::manifest::load_set;
use crate::nas_panel::{self, Arm, Panel, PanelDetection, PanelQuery, PanelReport, Render};
use crate::padding::{OtherLibrary, Padding, Replay};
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
    /// Index only these of the collection's files: a list as `files
    /// --out` writes it (brief 121), so that two systems search a
    /// collection of the same partial size, such as the files a store
    /// being built holds so far. Every listed file must be among the
    /// collection's indexed files.
    #[arg(long, value_name = "FILE")]
    pub collection_files: Option<PathBuf>,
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
    /// The collection's indexed files with a current record, each with
    /// the length its record gives, as JSON (brief 109: the panel's draw).
    Files {
        #[arg(long, value_name = "FILE")]
        out: PathBuf,
    },
    /// A panel of excerpts of the collection's own files (brief 109):
    /// each excerpt under each of the panel's conditions at each of its
    /// speeds, searched on the index less the files the panel leaves out,
    /// after checking that the index holds every other file of the
    /// collection (`panel-<name>.json`; renders in `nas-panel/<name>/`).
    Panel {
        /// The panel, as the draw wrote it.
        #[arg(long, value_name = "FILE")]
        panel: PathBuf,
        /// The collection's root, which the panel's files are decoded
        /// from. Only read.
        #[arg(long, value_name = "DIR")]
        collection_root: PathBuf,
        /// Search with the ladder's matcher (--ladder and the matching
        /// options) instead, on this saved index of the corpus and the
        /// collection, only read; the report goes to the ladder's reports
        /// of the collection.
        #[arg(long, value_name = "FILE")]
        ladder_index: Option<PathBuf>,
        /// Make the renders and stop.
        #[arg(long)]
        render_only: bool,
        /// Search only the renders of these conditions (comma-separated
        /// names of the panel's); every render is still made. The report
        /// lists them.
        #[arg(long, value_delimiter = ',', value_name = "NAMES")]
        conditions: Vec<String>,
        /// Search only the plays of these lengths in seconds
        /// (comma-separated, of a panel with lengths); every render is
        /// still made. The report lists them.
        #[arg(long, value_delimiter = ',', value_name = "SECONDS")]
        lengths: Vec<f64>,
    },
    /// Pieces of real mixes, each searched as a query of its own on the
    /// whole index (brief 130, `pieces.rs`): every mix of the plan decoded
    /// once and its pieces cut from those samples
    /// (`pieces-<plan name>.json`).
    Pieces {
        /// The plan, as `scripts/analysis/mix_pieces.py plan` writes it.
        #[arg(long, value_name = "FILE")]
        plan: PathBuf,
        /// Search with the ladder's matcher instead, on this saved index
        /// of the corpus and the collection, only read; the report goes to
        /// the ladder's reports of the collection.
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
    if harness.search.extra_rungs > 0
        && !matches!(
            args.run,
            Run::Panel {
                ladder_index: Some(_),
                ..
            }
        )
    {
        return Err(String::from(
            "--extra-rungs extends the ladder's rungs: invariant-nas takes it only with panel --ladder-index",
        ));
    }
    if harness.search.matching.window_rule.is_some()
        && !matches!(
            args.run,
            Run::Panel {
                ladder_index: Some(_),
                ..
            } | Run::Pieces {
                ladder_index: Some(_),
                ..
            }
        )
    {
        return Err(String::from(
            "--window-rule levels the ladder's detections: invariant-nas takes it only with panel or pieces --ladder-index",
        ));
    }
    if harness.search.ladder_count && !matches!(args.run, Run::Sweep { .. } | Run::Scan { .. }) {
        return Err(String::from(
            "--ladder-count counts the pairs of invariant-nas sweep and scan only",
        ));
    }
    let limit = match &args.collection_files {
        Some(path) => Some(scale::listed_files(path)?),
        None => None,
    };
    if limit.is_some()
        && (harness.search.ladder_count
            || matches!(
                &args.run,
                Run::Specificity {
                    ladder_index: Some(_)
                } | Run::Panel {
                    ladder_index: Some(_),
                    ..
                } | Run::Pieces {
                    ladder_index: Some(_),
                    ..
                }
            ))
    {
        return Err(String::from(
            "--collection-files limits the invariant engine's index only, not a saved index of the ladder",
        ));
    }
    let collection = Collection::open(
        &args.ladder_peaks_dir,
        &args.collection_peaks_dir,
        work,
        limit.as_ref(),
    )?;
    let mut reports = harness
        .invariant_reports()
        .join(format!("library-{}", collection.name));
    if let Some(name) = changes_name(args) {
        reports.push(format!("variant-{name}"));
    }
    // A collection limited to part of its files has its own reports, so
    // that they never replace or pass for those of the whole collection.
    // Named by the count and a digest of the sorted paths, so that two
    // lists of one size never share a directory.
    if let Some(limit) = &limit {
        let joined = limit.iter().cloned().collect::<Vec<_>>().join("\n");
        let digest = crate::digest::of_bytes(joined.as_bytes());
        reports.push(format!(
            "collection-files-{}-{}",
            limit.len(),
            &digest[..12]
        ));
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
        Run::Files { out } => {
            let lengths: Vec<FileLength> = collection
                .indexed_lengths()?
                .into_iter()
                .map(|(asset, duration_seconds)| FileLength {
                    asset,
                    duration_seconds,
                })
                .collect();
            write_json(out, &lengths)?;
            println!(
                "{} of the collection's {} indexed files have a current record; wrote {}",
                lengths.len(),
                collection.indexed_paths().len(),
                out.display()
            );
        }
        Run::Panel {
            panel,
            collection_root,
            ladder_index,
            render_only,
            conditions,
            lengths,
        } => {
            let panel_sha256 = crate::digest::of_file(panel)?;
            let panel = Panel::load(panel)?;
            let indexed = collection.indexed_paths();
            panel.check(&indexed)?;
            let renders = panel.renders(&work.join("nas-panel").join(&panel.name))?;
            nas_panel::of_lengths(
                &panel,
                nas_panel::of_conditions(&panel, &renders, conditions)?,
                lengths,
            )?;
            let failures: Vec<String> = map_in_order(&renders, jobs, |render| {
                nas_panel::render_once(&panel, render, collection_root).err()
            })
            .into_iter()
            .flatten()
            .collect();
            if let Some(first) = failures.first() {
                return Err(format!(
                    "{} renders failed, such as: {first}",
                    failures.len()
                ));
            }
            println!(
                "panel {}: {} excerpts, {} renders",
                panel.name,
                panel.excerpts.len(),
                renders.len()
            );
            if *render_only {
                return Ok(());
            }
            let renders = nas_panel::of_lengths(
                &panel,
                nas_panel::of_conditions(&panel, &renders, conditions)?,
                lengths,
            )?;
            let report = match ladder_index {
                None => {
                    let built = scale::build(&corpus, &collection, &panel.excluded, jobs)?;
                    drop(corpus);
                    panel_on_invariant(args, &panel, &renders, &indexed, &built, jobs)?
                }
                Some(saved) => {
                    drop(corpus);
                    panel_on_ladder(
                        harness,
                        args,
                        &collection,
                        &panel,
                        &renders,
                        &indexed,
                        saved,
                        jobs,
                    )?
                }
            };
            // A search of part of the conditions gets its own name, so that
            // it never replaces the report of the whole panel.
            let mut file = match conditions.len() {
                0 => format!("panel-{}", panel.name),
                count => format!("panel-{}-{count}-conditions", panel.name),
            };
            if !lengths.is_empty() {
                let seconds: Vec<String> = lengths.iter().map(|s| format!("{s:.0}")).collect();
                file.push_str(&format!("-{}s", seconds.join("-")));
            }
            let file = format!("{file}.json");
            let path = match ladder_index {
                None => reports.join(file),
                Some(_) => {
                    let dir = scale::reports_of(work, &collection.name);
                    let dir = match harness.search.extra_rungs {
                        0 => dir,
                        extra => dir.join(format!("extra-rungs-{extra}")),
                    };
                    let dir = match harness.search.matching.window_rule {
                        Some(rule) => dir.join(format!("variant-{}", rule.name())),
                        None => dir,
                    };
                    dir.join(file)
                }
            };
            let report = PanelReport {
                panel_sha256,
                conditions_searched: (!conditions.is_empty()).then(|| conditions.clone()),
                lengths_searched: (!lengths.is_empty()).then(|| lengths.clone()),
                ..report
            };
            write_json(&path, &report)?;
            print_panel(&report);
            println!("wrote {}", path.display());
        }
        Run::Pieces { plan, ladder_index } => {
            let plan_sha256 = crate::digest::of_file(plan)?;
            let plan = crate::pieces::Plan::load(plan)?;
            let cut = plan.cut(jobs)?;
            println!(
                "plan {}: {} pieces of {} mixes",
                plan.name,
                cut.len(),
                plan.mixes.len()
            );
            let file = format!("pieces-{}.json", plan.name);
            let (report, path) = match ladder_index {
                None => {
                    let built = scale::build(&corpus, &collection, &Default::default(), jobs)?;
                    drop(corpus);
                    let search = search_options(args, &built.index);
                    let (pieces, mean_search_seconds) =
                        crate::pieces::on_invariant(&cut, &built, &search, jobs);
                    let report = crate::pieces::PiecesReport {
                        plan: plan.name.clone(),
                        plan_sha256,
                        engine: "invariant",
                        configuration: format!(
                            "{}; {}",
                            variant::design_label(),
                            variant::profile_label()
                        ),
                        rule: gunfinger_core::confidence::invariant_rule().to_string(),
                        indexed_assets: built.index.assets().len(),
                        index_build_seconds: built.build_seconds,
                        missing: built.missing,
                        audio: cut.audio,
                        mean_search_seconds,
                        pieces,
                    };
                    (report, reports.join(file))
                }
                Some(saved) => {
                    drop(corpus);
                    let run = crate::pieces::on_ladder(
                        harness,
                        &args.ladder_peaks_dir,
                        &collection.name,
                        &cut,
                        saved,
                        jobs,
                    )?;
                    let report = crate::pieces::PiecesReport {
                        plan: plan.name.clone(),
                        plan_sha256,
                        engine: "ladder",
                        configuration: run.configuration,
                        rule: harness.search.matching.report_rule(),
                        indexed_assets: run.indexed_assets,
                        index_build_seconds: run.index_build_seconds,
                        missing: Vec::new(),
                        audio: cut.audio,
                        mean_search_seconds: run.mean_search_seconds,
                        pieces: run.pieces,
                    };
                    let dir = scale::reports_of(work, &collection.name);
                    let dir = match harness.search.matching.window_rule {
                        Some(rule) => dir.join(format!("variant-{}", rule.name())),
                        None => dir,
                    };
                    (report, dir.join(file))
                }
            };
            write_json(&path, &report)?;
            println!(
                "{} engine: {} pieces, mean search {:.3} s; wrote {}",
                report.engine,
                report.pieces.len(),
                report.mean_search_seconds,
                path.display()
            );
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

/// The panel searched by the invariant engine on `built`, each render
/// analysed and searched on one thread, its chains written to
/// `--chain-windows`'s lines under the render's path.
fn panel_on_invariant(
    args: &InvariantNasArgs,
    panel: &Panel,
    renders: &[&Render],
    indexed: &BTreeSet<String>,
    built: &scale::Built,
    jobs: usize,
) -> Result<PanelReport, String> {
    if let Some(first) = built.missing.first() {
        return Err(format!(
            "{} of the collection's indexed files have no invariant record, such as {first}; the panel needs every one",
            built.missing.len()
        ));
    }
    let index = &built.index;
    let assets: Vec<&str> = index
        .assets()
        .iter()
        .map(|asset| asset.path.as_str())
        .collect();
    let audit = nas_panel::audit(panel, indexed, &assets)?;
    let search = search_options(args, index);
    let profile = variant::profile();
    let front_end = FrontEnd::new(profile);
    let searched: Vec<Result<(PanelQuery, f64), String>> = map_in_order(renders, jobs, |render| {
        let audio = decode(&render.path, PROFILE.sample_rate, Excerpt::default())
            .map_err(|error| error.to_string())?;
        let started = Instant::now();
        let detections = crate::chain_windows::labelled(&render.path, || {
            let events = front_end.events(&audio.samples, 1);
            let fingerprints = invariant::fingerprints(&events, &profile);
            crate::chain_windows::record(
                index.assets(),
                profile.hash.quota,
                crate::break_lines::search_traced(
                    index,
                    &fingerprints,
                    &profile,
                    &search,
                    1,
                    || invariant::search_traced(index, &fingerprints, &profile, &search, 1),
                ),
            )
        });
        let seconds = started.elapsed().as_secs_f64();
        let detections = detections
            .iter()
            .map(|detection| PanelDetection::of(&index.asset(detection.asset).path, detection))
            .collect();
        let query = PanelQuery {
            pooled: crate::pool_breaks::take(),
            ..PanelQuery::of(panel, render, seconds, detections)
        };
        Ok((query, seconds))
    });
    let (queries, seconds) = collected(searched)?;
    Ok(PanelReport {
        panel: panel.name.clone(),
        panel_sha256: String::new(),
        engine: "invariant",
        configuration: format!("{}; {}", variant::design_label(), variant::profile_label()),
        rule: gunfinger_core::confidence::invariant_rule().to_string(),
        rungs: None,
        conditions_searched: None,
        lengths_searched: None,
        indexed_assets: index.assets().len(),
        index_build_seconds: built.build_seconds,
        audit,
        mean_search_seconds: seconds,
        queries,
    })
}

/// The panel searched by the ladder's matcher on its saved index of the
/// corpus and the collection, read as it is (`Replay`, brief 88) with the
/// panel's files left out; no store or index is written.
#[allow(clippy::too_many_arguments)]
fn panel_on_ladder(
    harness: &Harness,
    args: &InvariantNasArgs,
    collection: &Collection,
    panel: &Panel,
    renders: &[&Render],
    indexed: &BTreeSet<String>,
    saved: &Path,
    jobs: usize,
) -> Result<PanelReport, String> {
    let work = &harness.paths.work;
    let map =
        LibraryMap::load(&scale::reports_of(work, &collection.name).join("library-map.json"))?;
    let other = OtherLibrary::from_store(
        engine::existing_store(&args.ladder_peaks_dir)?,
        &map.stood_for(),
    )?;
    let profile = LadderProfile::CURRENT;
    let library = harness.library()?;
    let (records, _) = load_records(
        &library,
        &engine::existing_store(&harness.paths.peaks_dir)?,
        &profile,
        &BTreeSet::new(),
    );
    // A replayed index is read by its own provenance; the panel needs the
    // index of today's corpus records and collection files.
    let provenance = saved::provenance(saved)
        .map_err(|error| format!("cannot read {}: {error}", saved.display()))?;
    let expected: Vec<gunfinger_core::library::Asset> = records
        .iter()
        .map(|record| record.header.source.clone())
        .chain(other.prefixed_assets())
        .collect();
    if provenance.profile != profile.id()
        || provenance.hash_design != gunfinger_core::hash::design()
        || provenance.sources != expected
    {
        return Err(format!(
            "{} is not the index of today's corpus records and the collection's files under the current profile and hash",
            saved.display()
        ));
    }
    let padding = Padding {
        other: Some(other),
        replay: Some(Replay {
            index: Some(saved.to_owned()),
            left_out: BTreeSet::new(),
        }),
        ..Padding::default()
    };
    let started = Instant::now();
    let matching = &harness.search.matching;
    let index = matching.index(padding.index(&records, &profile, &panel.excluded)?);
    let index_build_seconds = started.elapsed().as_secs_f64();
    drop(records);
    let assets: Vec<&str> = index
        .assets()
        .iter()
        .map(|asset| asset.path.as_str())
        .collect();
    let audit = nas_panel::audit(panel, indexed, &assets)?;
    let rungs = harness.rungs();
    let searched: Vec<Result<(PanelQuery, f64), String>> = map_in_order(renders, jobs, |render| {
        let audio = decode(&render.path, profile.sample_rate, Excerpt::default())
            .map_err(|error| error.to_string())?;
        let started = Instant::now();
        let detections = crate::ladder_lines::search(
            matching,
            &index,
            &audio.samples,
            &profile,
            &rungs,
            1,
            &render.path.display().to_string(),
        );
        let detections = crate::ladder_grid::record(
            matching,
            &index,
            &audio.samples,
            &profile,
            &rungs,
            &render.path.display().to_string(),
            detections,
        );
        let seconds = started.elapsed().as_secs_f64();
        let detections = detections
            .iter()
            .map(|detection| PanelDetection::of(&index.asset(detection.asset).path, detection))
            .collect();
        Ok((PanelQuery::of(panel, render, seconds, detections), seconds))
    });
    let (queries, seconds) = collected(searched)?;
    Ok(PanelReport {
        panel: panel.name.clone(),
        panel_sha256: String::new(),
        engine: "ladder",
        configuration: matching.name().unwrap_or_else(|| String::from("default")),
        rule: matching.report_rule(),
        rungs: (harness.search.extra_rungs > 0 || harness.search.ladder != Ladder::Both)
            .then(|| rungs_label(&rungs, harness.search.extra_rungs)),
        conditions_searched: None,
        lengths_searched: None,
        indexed_assets: index.assets().len(),
        index_build_seconds,
        audit,
        mean_search_seconds: seconds,
        queries,
    })
}

/// The ladder's rungs when `--extra-rungs` extends them: how many, past
/// either end, the speeds they span and how many rungs of each playback.
fn rungs_label(rungs: &[gunfinger_core::speed::Rung], extra: u32) -> String {
    let speeds = |key_locked: bool| -> Vec<f64> {
        rungs
            .iter()
            .filter(|rung| matches!(rung, gunfinger_core::speed::Rung::KeyLocked(_)) == key_locked)
            .map(|rung| rung.speed().0)
            .collect()
    };
    let span = |speeds: &[f64]| match (speeds.first(), speeds.last()) {
        (Some(slowest), Some(fastest)) => {
            format!("{} rungs {slowest:.3}..{fastest:.3}", speeds.len())
        }
        _ => String::from("0 rungs"),
    };
    format!(
        "{}; extra-rungs={extra} (past either end); turntable {}; key lock {}",
        gunfinger_core::speed::design(),
        span(&speeds(false)),
        span(&speeds(true))
    )
}

/// The queries in order, with the mean of their search seconds.
fn collected(
    searched: Vec<Result<(PanelQuery, f64), String>>,
) -> Result<(Vec<PanelQuery>, f64), String> {
    let mut queries = Vec::with_capacity(searched.len());
    let mut total = 0.0;
    for searched in searched {
        let (query, seconds) = searched?;
        queries.push(query);
        total += seconds;
    }
    let mean = total / queries.len().max(1) as f64;
    Ok((queries, mean))
}

fn print_panel(report: &PanelReport) {
    println!(
        "{} on {} assets ({} of the collection, {} left out; index {:.0} s), rule {}: {} queries, {:.2} s of search each",
        report.engine,
        report.indexed_assets,
        report.audit.collection_loaded,
        report.audit.left_out,
        report.index_build_seconds,
        report.rule,
        report.queries.len(),
        report.mean_search_seconds
    );
    for arm in [Arm::Present, Arm::Absent, Arm::Relatives] {
        let queries: Vec<&PanelQuery> = report
            .queries
            .iter()
            .filter(|query| query.arm == arm)
            .collect();
        let confident = queries
            .iter()
            .filter(|query| query.detections.iter().any(|detection| detection.confident))
            .count();
        println!(
            "  {arm:?}: {} queries, {confident} with a confident detection under the run's rule (unscored)",
            queries.len()
        );
    }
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
struct FileLength {
    asset: String,
    duration_seconds: f64,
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

#[cfg(test)]
mod tests {
    use super::*;
    use crate::harness::Ladder;

    #[test]
    fn the_extra_rungs_are_named_with_the_speeds_they_span() {
        let label = rungs_label(&Ladder::Both.rungs(55), 55);
        assert!(label.ends_with(
            "extra-rungs=55 (past either end); turntable 151 rungs 0.700..1.300; key lock 151 rungs 0.700..1.300"
        ));
    }
}
