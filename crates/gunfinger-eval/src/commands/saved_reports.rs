//! Commands that read saved reports again and search nothing new:
//! `seconds`, `gaps`, `self-match`, `rescore` and `families`.

use std::collections::{BTreeMap, BTreeSet};
use std::path::{Path, PathBuf};
use std::time::Duration;

use gunfinger_core::confidence::InvariantRule;
use gunfinger_core::decode::{Excerpt, decode};
use gunfinger_core::gaps::{Estimate, estimate, length_range};
use gunfinger_core::index::Index;
use gunfinger_core::indexing::load_records;
use gunfinger_core::parallel::map_in_order;
use gunfinger_core::profile::Profile;
use gunfinger_core::repeats::{self, RECORD_HITS, Repeats};
use gunfinger_core::speed::Rung;
use gunfinger_core::store::PeakRecord;
use serde::Serialize;

use crate::clusters::Clusters;
use crate::families::{self, Families, Joins};
use crate::files::{read_json, write_json};
use crate::harness::{Engine, Harness};
use crate::invariant::in_place::INVARIANT;
use crate::invariant::variant::{Made, made_under_union};
use crate::library_map::LibraryMap;
use crate::manifest::Referable;
use crate::matching::Matching;
use crate::padding::OTHER_LIBRARY_PREFIX;
use crate::padding::OtherLibrary;
use crate::scoring::check_counted;
use crate::{gaps, manifest, mixes, rescore, scan, seconds, shared_mixes};

#[derive(clap::Args)]
pub struct SecondsArgs {
    /// Reports written by `mixes`, `external-mixes`, `shared-mixes`
    /// (each rendered mix under each index) or `scan` (a scan of the
    /// larger library with --other-peaks-dir).
    #[arg(required = true)]
    pub reports: Vec<PathBuf>,
    /// Seconds either side of each manifest border in which both
    /// neighbouring tracks are right and an unlabelled second is
    /// counted apart. Scans only: generated and rendered mixes have
    /// exact truth.
    #[arg(long, default_value_t = 30.0)]
    pub margin: f64,
    /// Also score with this minimum span from the first to the last
    /// aligned hit in place of 3 windows, as `grid` compares.
    #[arg(long)]
    pub min_span: Vec<f64>,
    /// For scans, also where each track's labels start and end against
    /// the manifest's approximate starts.
    #[arg(long)]
    pub boundaries: bool,
}

#[derive(clap::Args)]
pub struct GapsArgs {
    #[arg(required = true)]
    pub reports: Vec<PathBuf>,
    /// Seconds either side of each manifest border that count as a
    /// transition. Scans only: generated and rendered mixes have exact
    /// truth.
    #[arg(long, default_value_t = 30.0)]
    pub margin: f64,
    #[arg(long, value_delimiter = ',', default_values_t = gaps::MIN_LENGTHS)]
    pub min_length: Vec<f64>,
}

#[derive(clap::Args)]
pub struct SelfMatchArgs {
    #[arg(required = true)]
    pub reports: Vec<PathBuf>,
    #[arg(long, default_value_t = 30.0)]
    pub margin: f64,
    #[arg(long, default_value_t = 30.0)]
    pub min_length: f64,
    /// Also count the blocks with repeats played at these speed ratios
    /// to their first hearing (`blocks_at_ratios`), for pitch rides.
    #[arg(long, value_delimiter = ',')]
    pub ratios: Vec<f64>,
    /// Also search each gap against the records of its neighbours, the
    /// confident plays that end where it starts or start where it ends
    /// (`neighbours`), so that blocks of a found track's own material
    /// can be told apart.
    #[arg(long)]
    pub neighbours: bool,
}

#[derive(clap::Args)]
pub struct RescoreArgs {
    /// Reports written by `mixes` or `grid`.
    #[arg(required = true)]
    pub reports: Vec<PathBuf>,
    /// Also print each rescored `mixes` report's summary, as `mixes`
    /// prints it.
    #[arg(long)]
    pub summary: bool,
}

/// `rescore`: each report scored again from its saved detections, written
/// beside it as `<stem>-rescored.json`.
pub fn rescore(harness: &Harness, args: RescoreArgs) -> Result<(), String> {
    let RescoreArgs { reports, summary } = args;
    let clusters = harness.clusters()?;
    let titles = harness.same_titles()?;
    for path in &reports {
        let report: serde_json::Value = read_json(path)?;
        made_as_now(&report, harness.search.engine, &Made::now())
            .map_err(|problem| format!("{}: {problem}", path.display()))?;
        let (out, rescored) = rescore::rescore_file(path, report, &clusters, &titles)?;
        rescore::print(path, &out, &rescored);
        if summary && !rescored.grid {
            rescore::print_mixes_summary(&out)?;
        }
    }
    Ok(())
}

#[derive(clap::Args)]
pub struct FamiliesArgs {
    /// Saved `sweep`, `recall` or `mixes` reports to score by family.
    pub reports: Vec<PathBuf>,
    /// Clusters files whose clusters and pairs join files [default: the
    /// corpus clusters and, with --other-peaks-dir, the other library's]
    #[arg(long = "clusters-file")]
    pub clusters_files: Vec<PathBuf>,
    /// A scratch clusters file read as one more source, such as session
    /// 86's library-wide clusters; the key names it among its sources.
    #[arg(long)]
    pub scratch_clusters: Option<PathBuf>,
    /// Shared-material panels whose families relate their recordings
    /// [default: shared-material-seed-2026.json and
    /// shared-material-2-seed-2026.json in --panels, where they exist]
    #[arg(long = "shared-panel")]
    pub shared_panels: Vec<PathBuf>,
    /// Write the key here: every file a join names, with its family at
    /// each tier.
    #[arg(long)]
    pub out: Option<PathBuf>,
    /// Write the reports' summaries here.
    #[arg(long)]
    pub summary: Option<PathBuf>,
}

/// `families`: the family key, and saved reports scored by family.
pub fn families(harness: &Harness, args: FamiliesArgs) -> Result<(), String> {
    let FamiliesArgs {
        reports,
        clusters_files,
        scratch_clusters,
        shared_panels,
        out,
        summary,
    } = args;
    let clusters_files = if clusters_files.is_empty() {
        let corpus = harness
            .paths
            .work
            .join("reports")
            .join("duplicate-clusters.json");
        let mut files = vec![corpus.clone()];
        if harness.clusters_file() != corpus {
            files.push(harness.clusters_file());
        }
        files
    } else {
        clusters_files
    };
    let mut joins = Joins::default();
    let mut sources = Vec::new();
    for path in clusters_files.iter().chain(&scratch_clusters) {
        joins.add_clusters(&Clusters::load(path)?);
        let scratch = if Some(path) == scratch_clusters.as_ref() {
            " (scratch)"
        } else {
            ""
        };
        sources.push(format!("clusters{scratch}: {}", path.display()));
    }
    if let Some(map) = harness.map_file().filter(|map| map.exists()) {
        for copies in &LibraryMap::load(&map)?.copies {
            for copy in std::iter::once(&copies.stands_for).chain(&copies.also) {
                joins.same_recording.push((
                    copies.corpus.clone(),
                    format!("{OTHER_LIBRARY_PREFIX}{copy}"),
                ));
            }
        }
        sources.push(format!("library map: {}", map.display()));
    }
    let shared_panels = if shared_panels.is_empty() {
        [
            "shared-material-seed-2026.json",
            "shared-material-2-seed-2026.json",
        ]
        .iter()
        .map(|name| harness.paths.panels.join(name))
        .filter(|path| path.exists())
        .collect()
    } else {
        shared_panels
    };
    for path in &shared_panels {
        joins.add_shared_panel(path)?;
        sources.push(format!("shared panel: {}", path.display()));
    }
    let verdicts = harness.verdicts()?;
    for (a, b, same) in verdicts.pairs() {
        let pair = (a.to_owned(), b.to_owned());
        if same {
            joins.same_recording.push(pair);
        } else {
            joins.related.push(pair);
        }
    }
    sources.push(format!("verdicts: {}", harness.paths.verdicts.display()));
    for (a, b) in harness.same_titles()?.pairs() {
        joins.same_title.push((a.to_owned(), b.to_owned()));
    }
    sources.push(format!(
        "same titles: {}",
        harness.paths.same_titles.display()
    ));
    let key = Families::build(sources, &joins);
    families::print_key(&key);
    if let Some(out) = &out {
        write_json(out, &key)?;
        println!("wrote the key to {}", out.display());
    }
    let mut summaries = Vec::new();
    for path in &reports {
        let scored = families::read_report(path)?;
        let summarised = families::summarise(&path.display().to_string(), &scored, &key);
        families::print_summary(&summarised);
        summaries.push(summarised);
    }
    if let Some(summary) = &summary {
        write_json(summary, &summaries)?;
    }
    Ok(())
}

/// `seconds`: each report scored under today's rule and each minimum span.
pub fn seconds(harness: &Harness, args: SecondsArgs) -> Result<(), String> {
    let SecondsArgs {
        reports,
        margin,
        min_span: min_spans,
        boundaries,
    } = args;
    if !min_spans.is_empty()
        && matches!(
            gunfinger_core::confidence::invariant_rule(),
            InvariantRule::Union(_)
        )
    {
        return Err(String::from(
            "--min-span puts a span in place of 3 windows in a rule in hits, which the union is not: give no --min-span under it",
        ));
    }
    let rules: Vec<seconds::Rule> = std::iter::once(seconds::Rule::Windows)
        .chain(min_spans.iter().map(|&span| seconds::Rule::MinSpan(span)))
        .collect();
    let clusters = harness.clusters()?;
    let provenance = Provenance::AsMade(harness.search.engine);
    for (path, kind, judged) in judged_reports(harness, &reports, &clusters, margin, provenance)? {
        let scored: Vec<seconds::Scored> = judged
            .iter()
            .flat_map(|mix| {
                rules.iter().map(move |&rule| {
                    let mut score = seconds::score(
                        &mix.truth,
                        &mix.segments,
                        mix.duration_seconds,
                        mix.margin,
                        rule,
                    );
                    if kind == ReportKind::Scan && !boundaries {
                        score.boundaries.clear();
                    }
                    seconds::Scored {
                        name: mix.name.clone(),
                        rule: rule.name(),
                        score,
                    }
                })
            })
            .collect();
        write_json(
            &harness.seconds_dir().join(judged_name(&path, kind, margin)),
            &scored,
        )?;
        if kind == ReportKind::Rendered {
            let mut indexes: Vec<&str> = Vec::new();
            for index in judged.iter().filter_map(|mix| mix.index.as_deref()) {
                if !indexes.contains(&index) {
                    indexes.push(index);
                }
            }
            for index in indexes {
                let prefix = format!("{index}: ");
                let here: Vec<&seconds::Scored> = scored
                    .iter()
                    .filter(|scored| scored.name.starts_with(&prefix))
                    .collect();
                seconds::print_summary(&format!("{}, {index}", path.display()), &here);
            }
        } else {
            seconds::print_summary(
                &path.display().to_string(),
                &scored.iter().collect::<Vec<_>>(),
            );
        }
    }
    Ok(())
}

/// `gaps`: each report's gaps at each minimum length, and a summary of
/// all of them.
pub fn gaps(harness: &Harness, args: GapsArgs) -> Result<(), String> {
    let GapsArgs {
        reports,
        margin,
        min_length: min_lengths,
    } = args;
    let clusters = harness.clusters()?;
    let mut every: Vec<gaps::Listing> = Vec::new();
    let reports_read = judged_reports(harness, &reports, &clusters, margin, Provenance::NotUnion)?;
    for (path, kind, judged) in reports_read {
        let listings: Vec<gaps::Listing> = judged
            .iter()
            .map(|mix| {
                gaps::list(
                    &mix.name,
                    &mix.truth,
                    &mix.segments,
                    mix.duration_seconds,
                    mix.margin,
                    &min_lengths,
                )
            })
            .collect();
        write_json(
            &harness.gaps_dir().join(judged_name(&path, kind, margin)),
            &listings,
        )?;
        gaps::print_summary(
            &path.display().to_string(),
            &listings.iter().collect::<Vec<_>>(),
            &min_lengths,
        );
        every.extend(listings);
    }
    if reports.len() > 1 {
        gaps::print_summary(
            &format!("all {} reports", reports.len()),
            &every.iter().collect::<Vec<_>>(),
            &min_lengths,
        );
    }
    Ok(())
}

pub fn self_match(harness: &Harness, jobs: usize, args: SelfMatchArgs) -> Result<(), String> {
    let SelfMatchArgs {
        reports,
        margin,
        min_length,
        ratios,
        neighbours,
    } = args;
    match_gaps_against_themselves(
        harness,
        &reports,
        &SelfMatchOptions {
            margin,
            min_length,
            ratios: &ratios,
            neighbours,
        },
        jobs,
    )
}

/// The kinds of saved report `seconds` and `gaps` read.
#[derive(Clone, Copy, PartialEq, Eq)]
enum ReportKind {
    Mixes,
    Scan,
    /// `shared-mixes`: rendered mixes, each under several indexes.
    Rendered,
}

/// A mix of a saved report with its truth.
struct Judged {
    /// The mix's or the set's name; for a rendered mix, `<index>: <mix>`.
    name: String,
    /// The index a rendered mix was searched with.
    index: Option<String>,
    truth: Vec<seconds::Truth>,
    segments: Vec<seconds::Segment>,
    duration_seconds: f64,
    /// `margin` for a scan, whose borders are approximate; 0 for exact truth.
    margin: f64,
    /// The mix's audio, where the report names it: a set's, or a
    /// generated mix's render.
    audio: Option<PathBuf>,
}

/// What a reader of saved reports checks of how each was made, on the
/// report it scores.
#[derive(Clone, Copy)]
enum Provenance {
    /// Levelled under this process's engine, profile and rule: they must
    /// be the report's (`made_as_now`).
    AsMade(Engine),
    /// Levelled under the process's rule in hits whatever the report
    /// records, as `gaps` and `self-match` do: a report the union levelled
    /// is refused.
    NotUnion,
}

impl Provenance {
    fn check(self, report: &serde_json::Value) -> Result<(), String> {
        match self {
            Provenance::AsMade(engine) => made_as_now(report, engine, &Made::now()),
            Provenance::NotUnion if made_under_union(report) => Err(String::from(
                "levelled by the union, which this command does not apply: read it with `seconds --engine invariant` and the options it was made with",
            )),
            Provenance::NotUnion => Ok(()),
        }
    }
}

/// Reads `reports`, each with the mixes it holds and their truth, each
/// checked by `provenance` as read.
fn judged_reports(
    harness: &Harness,
    reports: &[PathBuf],
    clusters: &Clusters,
    margin: f64,
    provenance: Provenance,
) -> Result<Vec<(PathBuf, ReportKind, Vec<Judged>)>, String> {
    let mut loaded = Vec::new();
    for path in reports {
        let report: serde_json::Value = read_json(path)?;
        provenance
            .check(&report)
            .map_err(|problem| format!("{}: {problem}", path.display()))?;
        loaded.push((path, report));
    }
    let referable = if loaded.iter().any(|(_, report)| report.get("set").is_some()) {
        Some(harness.referable(&harness.library()?)?)
    } else {
        None
    };
    loaded
        .into_iter()
        .map(|(path, report)| {
            let (kind, judged) =
                judged(harness, path, report, clusters, referable.as_ref(), margin)?;
            Ok((path.clone(), kind, judged))
        })
        .collect()
}

fn judged(
    harness: &Harness,
    path: &Path,
    report: serde_json::Value,
    clusters: &Clusters,
    referable: Option<&Referable>,
    margin: f64,
) -> Result<(ReportKind, Vec<Judged>), String> {
    let parse = |error: serde_json::Error| format!("{}: {error}", path.display());
    if report.get("runs").is_some() {
        let report: shared_mixes::Report = serde_json::from_value(report).map_err(parse)?;
        let judged = report
            .runs
            .iter()
            .filter_map(|run| {
                // Runs on the development mixes have no planned truth.
                let rendered = report
                    .mixes
                    .iter()
                    .find(|rendered| rendered.mix.name == run.name)?;
                let left_out: BTreeSet<String> = run.left_out.iter().cloned().collect();
                Some(Judged {
                    name: format!("{}: {}", run.index, run.name),
                    index: Some(run.index.clone()),
                    truth: seconds::rendered_truth(&rendered.mix, clusters, &left_out),
                    segments: run
                        .detections
                        .iter()
                        .map(|measured| seconds::Segment::from(&measured.found))
                        .collect(),
                    duration_seconds: rendered.mix.seconds,
                    margin: 0.0,
                    audio: None,
                })
            })
            .collect();
        return Ok((ReportKind::Rendered, judged));
    }
    if report.get("truth").is_some() {
        let report: mixes::external::ExternalMixesReport =
            serde_json::from_value(report).map_err(parse)?;
        let judged = report
            .mixes
            .iter()
            .map(|result| Judged {
                name: result.mix.name.clone(),
                index: None,
                truth: seconds::mix_truth(&result.mix, clusters),
                segments: result
                    .detections
                    .iter()
                    .map(seconds::Segment::from)
                    .collect(),
                duration_seconds: result.mix.seconds,
                margin: 0.0,
                // The report keeps the truth's plays, not the audio's path.
                audio: None,
            })
            .collect();
        return Ok((ReportKind::Mixes, judged));
    }
    match (report.get("mixes").is_some(), referable) {
        (true, _) => {
            let report: mixes::MixesReport = serde_json::from_value(report).map_err(parse)?;
            let judged = report
                .mixes
                .iter()
                .map(|result| Judged {
                    name: result.mix.name.clone(),
                    index: None,
                    truth: seconds::mix_truth(&result.mix, clusters),
                    segments: result
                        .detections
                        .iter()
                        .map(seconds::Segment::from)
                        .collect(),
                    duration_seconds: result.mix.seconds,
                    margin: 0.0,
                    audio: Some(
                        report
                            .kind
                            .renders(&harness.paths.work, report.seed, report.label().as_deref())
                            .join(format!("{}.mp3", result.mix.name)),
                    ),
                })
                .collect();
            Ok((ReportKind::Mixes, judged))
        }
        (false, Some(referable)) => {
            let report: scan::ScanReport = serde_json::from_value(report).map_err(parse)?;
            let set = manifest::load_set(&harness.sets(), &report.set, referable)
                .map_err(|problems| format!("{}: {}", report.set, problems.join("; ")))?;
            let left_out: BTreeSet<String> = report.left_out_assets.iter().cloned().collect();
            Ok((
                ReportKind::Scan,
                vec![Judged {
                    name: report.set.clone(),
                    index: None,
                    truth: seconds::set_truth(&set, report.duration_seconds, clusters, &left_out),
                    segments: report
                        .detections
                        .iter()
                        .map(seconds::Segment::from)
                        .collect(),
                    duration_seconds: report.duration_seconds,
                    margin,
                    audio: Some(set.audio.clone()),
                }],
            ))
        }
        (false, None) => Err(format!(
            "{} is neither a mixes nor a scan report",
            path.display()
        )),
    }
}

/// Whether `seconds` or `rescore`, under `engine` and this process's
/// invariant profile and rule (`now`), scores `report`'s detections as
/// they were made: it levels them under its own rule, so an invariant
/// mixes report must record the profile and rule it was made under and
/// they must be these, and under the union every invariant detection must
/// record its counted windows.
fn made_as_now(report: &serde_json::Value, engine: Engine, now: &Made) -> Result<(), String> {
    let invariant = report.get("ladder").and_then(serde_json::Value::as_str) == Some(INVARIANT);
    match (engine, invariant) {
        (Engine::Ladder, false) => Ok(()),
        (Engine::Ladder, true) => Err(String::from(
            "a report of the invariant engine: give --engine invariant with the profile and rule it was made under",
        )),
        (Engine::Invariant, false) => Err(String::from(
            "not a report of `mixes --engine invariant`, the only one `seconds --engine invariant` reads",
        )),
        (Engine::Invariant, true) => {
            let made: Option<Made> = report
                .get("invariant")
                .and_then(|made| serde_json::from_value(made.clone()).ok());
            match made {
                Some(made) if made.levels_as(now) => {
                    counted_everywhere(report, gunfinger_core::confidence::invariant_rule())
                }
                Some(made) => Err(format!(
                    "made under {}, and these options give profile {} with {}: give the --invariant-variant and --invariant-rule it was made with",
                    made.describe(),
                    now.profile,
                    now.rule
                )),
                None => Err(String::from(
                    "it records no profile or rule (a report from before session 96), so it cannot be levelled as it was made",
                )),
            }
        }
    }
}

/// Fails when `rule` is the union and a detection of `report`, a report
/// of the invariant engine (any object holding its `hits` and `windows`),
/// records no counted windows or counted windows that do not fit in its
/// totals (`scoring::check_counted`). Every detection is checked, whatever
/// its `invariant` flag says, since a flag lost from a report would make it
/// a ladder detection.
fn counted_everywhere(report: &serde_json::Value, rule: InvariantRule) -> Result<(), String> {
    match report {
        serde_json::Value::Object(fields) => {
            if fields.contains_key("hits") && fields.contains_key("windows") {
                let counted = fields
                    .get("counted")
                    .map(|counted| serde_json::from_value(counted.clone()))
                    .transpose()
                    .map_err(|error| format!("a detection's counted windows: {error}"))?;
                let asset = fields
                    .get("asset")
                    .and_then(serde_json::Value::as_str)
                    .unwrap_or("an unnamed file");
                let total = |name: &str| fields.get(name).and_then(serde_json::Value::as_u64);
                check_counted(rule, true, counted, asset)?;
                if let Some(counted) = counted {
                    let fits = |within: Option<u64>, value: u32| {
                        within.is_some_and(|within| u64::from(value) <= within)
                    };
                    if !fits(total("windows"), counted.windows)
                        || !fits(total("hits"), counted.hits)
                    {
                        return Err(format!(
                            "a detection of {asset} records more counted windows or hits than it holds"
                        ));
                    }
                }
            }
            // A detection's own counted windows hold `hits` and
            // `windows` too, and are no detection.
            fields
                .iter()
                .filter(|(name, _)| name.as_str() != "counted")
                .try_for_each(|(_, value)| counted_everywhere(value, rule))
        }
        serde_json::Value::Array(values) => values
            .iter()
            .try_for_each(|value| counted_everywhere(value, rule)),
        _ => Ok(()),
    }
}

/// The name a report's scores or gaps are written under: its stem, and
/// for a scan the margin.
fn judged_name(path: &Path, kind: ReportKind, margin: f64) -> String {
    let stem = path
        .file_stem()
        .map(|stem| stem.to_string_lossy().into_owned())
        .unwrap_or_default();
    match kind {
        ReportKind::Scan => format!("{stem}-margin-{margin:.0}.json"),
        ReportKind::Mixes | ReportKind::Rendered => format!("{stem}.json"),
    }
}

/// One gap matched against itself, beside its truth.
#[derive(Serialize)]
struct SelfMatched {
    mix: String,
    start_seconds: f64,
    end_seconds: f64,
    missed_tracks: usize,
    indexed_tracks: usize,
    estimate: Option<u32>,
    blocks: Vec<BlocksAt>,
    /// With `--ratios`: the blocks with repeats at those ratios too.
    #[serde(skip_serializing_if = "Option::is_none")]
    blocks_at_ratios: Option<Vec<BlocksAt>>,
    /// The product's estimate (ADR 0024) from this gap's repeats at speed
    /// 1.0 and the listing's clean intervals, by the code `identify` uses.
    tracks: Option<TracksAt>,
    /// With `--neighbours`: the gap searched against its neighbours'
    /// records, in seconds from the gap's start.
    #[serde(skip_serializing_if = "Option::is_none")]
    neighbours: Option<Vec<NeighbourMatch>>,
}

/// The thresholds compared, in hits per cell and lag.
const MIN_HITS: [u32; 4] = [5, 10, 20, 40];

/// A gap's blocks at one threshold (`repeats::Blocks`).
#[derive(Serialize)]
struct BlocksAt {
    min_hits: u32,
    /// Each block's first and last cell, in seconds from the gap's start.
    spans: Vec<(f64, f64)>,
    /// Cells in a block, of all cells.
    cells_in_blocks: usize,
    cells: usize,
}

impl BlocksAt {
    fn each(repeats: &Repeats) -> Vec<BlocksAt> {
        MIN_HITS
            .iter()
            .map(|&min_hits| {
                let blocks = repeats.blocks(min_hits);
                BlocksAt {
                    min_hits: blocks.min_hits,
                    spans: blocks.spans,
                    cells_in_blocks: blocks.cells_in_blocks,
                    cells: blocks.cells,
                }
            })
            .collect()
    }
}

/// The product's estimate of a gap, as its JSON report writes it.
#[derive(Serialize)]
struct TracksAt {
    low: u32,
    high: u32,
    method: &'static str,
}

impl From<Estimate> for TracksAt {
    fn from(estimate: Estimate) -> TracksAt {
        TracksAt {
            low: estimate.low,
            high: estimate.high,
            method: estimate.method.name(),
        }
    }
}

/// A detection of a neighbour's record inside a gap.
#[derive(Serialize)]
struct NeighbourMatch {
    asset: String,
    start_seconds: f64,
    end_seconds: f64,
    windows: u32,
    hits: u32,
}

struct SelfMatchOptions<'a> {
    margin: f64,
    min_length: f64,
    ratios: &'a [f64],
    neighbours: bool,
}

/// A gap to match: the mix's audio and name, the gap, its neighbours'
/// files and the mix's clean intervals.
type ListedGap<'a> = (&'a Path, String, gaps::Gap, Vec<String>, Vec<f64>);

/// `self-match`: every listed gap of each report, matched against itself,
/// one gap per worker.
fn match_gaps_against_themselves(
    harness: &Harness,
    reports: &[PathBuf],
    options: &SelfMatchOptions,
    jobs: usize,
) -> Result<(), String> {
    let clusters = harness.clusters()?;
    let profile = Profile::CURRENT;
    let min_length = options.min_length;
    let records = if options.neighbours {
        Some(NeighbourRecords::open(harness)?)
    } else {
        None
    };
    let ladder = harness.rungs();
    let reports_read = judged_reports(
        harness,
        reports,
        &clusters,
        options.margin,
        Provenance::NotUnion,
    )?;
    for (path, kind, judged) in reports_read {
        let mut gaps: Vec<ListedGap> = Vec::new();
        for mix in &judged {
            let Some(audio) = &mix.audio else { continue };
            let listing = gaps::list(
                &mix.name,
                &mix.truth,
                &mix.segments,
                mix.duration_seconds,
                mix.margin,
                &[min_length],
            );
            for at in listing.at {
                for gap in at.gaps {
                    let neighbours = gaps::neighbours(&mix.segments, &gap);
                    gaps.push((
                        audio,
                        mix.name.clone(),
                        gap,
                        neighbours,
                        at.intervals.clone(),
                    ));
                }
            }
        }
        let matched: Vec<SelfMatched> =
            map_in_order(&gaps, jobs, |(audio, mix, gap, neighbours, intervals)| {
                let excerpt = Excerpt {
                    start: Some(Duration::from_secs_f64(gap.start_seconds)),
                    duration: Some(Duration::from_secs_f64(gap.length_seconds())),
                };
                let samples = decode(audio, profile.sample_rate, excerpt)
                    .map_err(|error| format!("{}: {error}", audio.display()))?
                    .samples;
                let neighbours = match &records {
                    Some(records) => Some(records.search(
                        neighbours,
                        &samples,
                        &harness.search.matching,
                        &ladder,
                    )?),
                    None => None,
                };
                let at_one = Repeats::find(&samples, &profile, &[]);
                let records = repeats::stretches(&at_one.blocks(RECORD_HITS)).len();
                Ok(SelfMatched {
                    mix: mix.clone(),
                    start_seconds: gap.start_seconds,
                    end_seconds: gap.end_seconds,
                    missed_tracks: gap.missed_tracks.len(),
                    indexed_tracks: gap.indexed_tracks.len(),
                    estimate: gap.estimate,
                    blocks: BlocksAt::each(&at_one),
                    blocks_at_ratios: (!options.ratios.is_empty()).then(|| {
                        BlocksAt::each(&Repeats::find(&samples, &profile, options.ratios))
                    }),
                    tracks: estimate(records, length_range(gap.length_seconds(), intervals))
                        .map(TracksAt::from),
                    neighbours,
                })
            })
            .into_iter()
            .collect::<Result<_, String>>()?;
        let name = format!("self-match-{}", judged_name(&path, kind, options.margin));
        write_json(&harness.gaps_dir().join(name), &matched)?;
        println!(
            "{}: {} gaps of at least {min_length:.0} s",
            path.display(),
            matched.len()
        );
        for gap in &matched {
            let counts: Vec<String> = gap
                .blocks
                .iter()
                .map(|blocks| format!("{}@{}", blocks.spans.len(), blocks.min_hits))
                .collect();
            println!(
                "  {} {:.0}-{:.0} s: {} missed, estimate {}, blocks {}",
                gap.mix,
                gap.start_seconds,
                gap.end_seconds,
                gap.missed_tracks,
                gap.estimate
                    .map_or_else(|| String::from("-"), |n| n.to_string()),
                counts.join(" ")
            );
        }
    }
    Ok(())
}

/// The peak records a gap's neighbours are searched with: the corpus
/// library's, and with --other-peaks-dir the other store's.
struct NeighbourRecords {
    corpus: BTreeMap<String, PeakRecord>,
    other: Option<OtherLibrary>,
}

impl NeighbourRecords {
    fn open(harness: &Harness) -> Result<NeighbourRecords, String> {
        let (records, _) = load_records(
            &harness.library()?,
            &harness.store()?,
            &Profile::CURRENT,
            &BTreeSet::new(),
        );
        let other = match harness.other_store()? {
            Some(store) => Some(OtherLibrary::from_store(store, &BTreeSet::new())?),
            None => None,
        };
        Ok(NeighbourRecords {
            corpus: records
                .into_iter()
                .map(|record| (record.header.source.path.clone(), record))
                .collect(),
            other,
        })
    }

    fn record(&self, asset: &str) -> Result<PeakRecord, String> {
        if let Some(record) = self.corpus.get(asset) {
            return Ok(record.clone());
        }
        self.other
            .as_ref()
            .and_then(|other| other.record(asset))
            .unwrap_or_else(|| Err(format!("no peak record of {asset}")))
            .map(|mut record| {
                record.header.source.path = asset.to_owned();
                record
            })
    }

    /// `samples` searched against an index of the `assets`' records alone,
    /// every detection kept.
    fn search(
        &self,
        assets: &[String],
        samples: &[f32],
        matching: &Matching,
        ladder: &[Rung],
    ) -> Result<Vec<NeighbourMatch>, String> {
        if assets.is_empty() {
            return Ok(Vec::new());
        }
        let records: Vec<PeakRecord> = assets
            .iter()
            .map(|asset| self.record(asset))
            .collect::<Result<_, _>>()?;
        let index = matching.index(Index::build(&records).map_err(|error| error.to_string())?);
        Ok(matching
            .search(&index, samples, &Profile::CURRENT, ladder, 1)
            .iter()
            .map(|detection| NeighbourMatch {
                asset: index.asset(detection.asset).path.clone(),
                start_seconds: detection.start_seconds,
                end_seconds: detection.end_seconds,
                windows: detection.evidence.windows,
                hits: detection.evidence.hits,
            })
            .collect())
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use gunfinger_core::gaps::Method;

    #[test]
    fn self_match_lists_the_blocks_at_each_threshold_in_order() {
        let profile = Profile::CURRENT;
        let silence = vec![0.0_f32; 40 * profile.sample_rate as usize];

        let blocks = BlocksAt::each(&Repeats::find(&silence, &profile, &[]));

        let thresholds: Vec<u32> = blocks.iter().map(|blocks| blocks.min_hits).collect();
        assert_eq!(thresholds, MIN_HITS);
        assert!(
            blocks
                .iter()
                .all(|blocks| blocks.spans.is_empty() && blocks.cells == 8)
        );
    }

    #[test]
    fn self_match_writes_the_estimate_as_a_report_does() {
        let tracks = TracksAt::from(Estimate {
            low: 1,
            high: 3,
            method: Method::RepeatsWithinLength,
        });

        assert_eq!(
            serde_json::to_value(&tracks).ok(),
            Some(serde_json::json!({ "low": 1, "high": 3, "method": "repeats-within-length" }))
        );
    }

    #[test]
    fn seconds_levels_an_invariant_report_only_under_its_own_profile_and_rule() {
        let made = |profile: &str, rule: &str| Made {
            profile: profile.to_owned(),
            rule: rule.to_owned(),
            quota: None,
            speeds: None,
            playback: None,
            panel: None,
        };
        let now = made("version 1", "50 hits");
        let invariant = |recorded: Option<&Made>| {
            let mut report = serde_json::json!({ "ladder": INVARIANT, "mixes": [] });
            if let Some(recorded) = recorded {
                report["invariant"] = serde_json::to_value(recorded).unwrap();
            }
            report
        };
        let ladder = serde_json::json!({ "ladder": "both", "mixes": [] });

        assert!(made_as_now(&invariant(Some(&now)), Engine::Invariant, &now).is_ok());
        assert!(made_as_now(&ladder, Engine::Ladder, &now).is_ok());
        let other_rule = made("version 1", "40 hits");
        assert!(made_as_now(&invariant(Some(&other_rule)), Engine::Invariant, &now).is_err());
        let other_profile = made("version 0", "50 hits");
        assert!(made_as_now(&invariant(Some(&other_profile)), Engine::Invariant, &now).is_err());
        assert!(made_as_now(&invariant(None), Engine::Invariant, &now).is_err());
        assert!(made_as_now(&invariant(Some(&now)), Engine::Ladder, &now).is_err());
        assert!(made_as_now(&ladder, Engine::Invariant, &now).is_err());
        // A report from before session 112 records no quota, speeds,
        // playback or panel, and this one records them where `now` does
        // not: each is levelled again by its profile and rule alone.
        let recorded = Made {
            quota: Some(20),
            playback: Some(String::from("mixes")),
            ..made("version 1", "50 hits")
        };
        assert!(made_as_now(&invariant(Some(&recorded)), Engine::Invariant, &now).is_ok());
    }

    #[test]
    fn under_the_union_every_invariant_detection_needs_its_counted_windows() {
        let union = InvariantRule::Union(gunfinger_core::confidence::Union::a58_or_t3_44(20));
        let hits = InvariantRule::Hits(gunfinger_core::confidence::INVARIANT_RULE);
        let report = |counted: Option<serde_json::Value>| {
            let mut detection = serde_json::json!({
                "asset": "a.mp3", "windows": 3, "hits": 46, "invariant": true
            });
            if let Some(counted) = counted {
                detection["counted"] = counted;
            }
            serde_json::json!({
                "ladder": INVARIANT,
                "mixes": [{ "detections": [
                    { "asset": "b.mp3", "windows": 3, "hits": 400,
                      "counted": { "windows": 3, "hits": 400 } },
                    detection
                ] }]
            })
        };
        let counted = serde_json::json!({ "windows": 3, "hits": 44 });

        assert!(counted_everywhere(&report(Some(counted)), union).is_ok());
        let missing = counted_everywhere(&report(None), union);
        assert!(missing.is_err_and(|error| error.contains("a.mp3")));
        assert!(counted_everywhere(&report(None), hits).is_ok());
        let malformed = serde_json::json!({ "windows": "three" });
        assert!(counted_everywhere(&report(Some(malformed)), union).is_err());
        let flag_lost = serde_json::json!({
            "ladder": INVARIANT,
            "mixes": [{ "detections": [{ "asset": "c.mp3", "windows": 3, "hits": 46 }] }]
        });
        assert!(counted_everywhere(&flag_lost, union).is_err());
        let too_many = serde_json::json!({ "windows": 4, "hits": 44 });
        assert!(counted_everywhere(&report(Some(too_many)), union).is_err());
        let too_strong = serde_json::json!({ "windows": 3, "hits": 47 });
        assert!(counted_everywhere(&report(Some(too_strong)), union).is_err());
    }
}
