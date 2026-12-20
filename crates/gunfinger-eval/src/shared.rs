//! Shared-material scenarios (roadmap, "A confidence statistic for shared
//! material"; experiments 0055, 0111): queries built from a passage two
//! different recordings share, searched with the played recording in the
//! index and left out, and measured by the peak verifier.
//!
//! Each scenario names the played file, the related file that shares the
//! passage with it (both judged different recordings by ear), and
//! the passage in the played file (`gunfinger-eval pair` finds it). Its
//! queries, at native speed:
//! - `alone`: the passage alone, 10, 20 and 30 s (no longer than the
//!   passage);
//! - `looped`: the passage looped to 60, 120 and 240 s;
//! - `beyond`: from the passage's start, 10, 20 and 30 s beyond its end,
//!   into the played file's own material;
//! - `before`: 5, 10 and 20 s of the played file's own material before
//!   the passage, then up to 30 s of the passage (only where the file has
//!   that much before it);
//! - `weak`: the 30 s `alone` and the 20 s `beyond` queries through a
//!   dull, low-bitrate transfer, a weak rip of the played recording;
//! - `blend`: the 20 s `beyond` query with the plan's partner mixed in at
//!   equal level over its last 20 s, masking the distinctive material
//!   (only when the plan names a partner);
//! - `break`: the passage's first 5 s repeated to 60 and 240 s;
//! - with `--harmonic` only (brief 66), true plays at fewer hits:
//!   `killed`, the 30 s `alone` and 20 s `beyond` queries through a DJ's
//!   bass kill, and `damaged`, robust's combined damage from the
//!   passage's start at 3% fast (only when the plan names a partner).
//!
//! With `--silence-offsets` (brief 142, rebuilding experiment 0146's
//! queries) a scenario's only queries are its `alone` cuts, each after 0,
//! 1, ..., 9 s of digital silence (`silence-led`), so that the passage
//! starts at every offset of the 10 s window grid.
//!
//! Each runs against three indexes: everything; the played recording left
//! out (its duplicate cluster and the plan's other files of it), the
//! related file kept; and, as a positive control, the played file alone
//! left out while another indexed rip of it stays. With a larger library
//! (`--other-peaks-dir`) every index also holds its records (`padding`),
//! and its files are rendered from its root. A query that cannot be
//! rendered is reported with its error and not searched. With
//! `--harmonic` each detection of `harmonic::MIN_HITS` or more is also
//! measured in the harmonic view (`harmonic.rs`).

use std::collections::BTreeSet;
use std::fs;
use std::path::{Path, PathBuf};

use gunfinger_core::confidence::Pass;
use gunfinger_core::index::Index;
use gunfinger_core::indexing::load_records;
use gunfinger_core::library::Library;
use gunfinger_core::parallel::map_in_order;
use gunfinger_core::profile::Profile;
use gunfinger_core::search::Detection;
use gunfinger_core::speed::Rung;
use gunfinger_core::store::PeakStore;
use serde::{Deserialize, Serialize};

use crate::clusters::Clusters;
use crate::harmonic::{self, Analysed, Measured, Placement};
use crate::invariant::in_place::{InPlace, Records, search_either};
use crate::matching::Matching;
use crate::padding::{OTHER_LIBRARY_PREFIX, Padding};
use crate::rarity::{self, Rarity};
use crate::render::{
    Encoding, Playback, RENDER_RATE, Recipe, encode, limited, render_excerpt, render_samples, rms,
};
use crate::robust::{COMBINED_ENCODING, render_combined};
use crate::scoring::{CountedWindows, Level, counted_record};
use crate::sweep::EXCERPT_SECONDS;
use crate::verifier::{Verification, Verifier};

const ALONE_SECONDS: [f64; 3] = [10.0, 20.0, 30.0];
const LOOPED_SECONDS: [f64; 3] = [60.0, 120.0, 240.0];
const BEYOND_SECONDS: [f64; 3] = [10.0, 20.0, 30.0];
const BEFORE_SECONDS: [f64; 3] = [5.0, 10.0, 20.0];
/// Of the passage, after a `before` query's context.
const BEFORE_PASSAGE_SECONDS: f64 = 30.0;
/// The `alone` query a weak rip repeats...
const WEAK_ALONE_SECONDS: f64 = 30.0;
/// ...and the context of the `beyond` query a weak rip and a blend repeat.
const CONTEXT_SECONDS: f64 = 20.0;
/// A dull transfer: rumble and the top cut, the bass lifted, then a low
/// bitrate.
const WEAK_RIP_FILTER: &str = "highpass=f=40,lowpass=f=3000,lowpass=f=3000,bass=g=6:f=100";
const WEAK_RIP_ENCODING: Encoding = Encoding::Mp3(64);
const BREAK_SECONDS: f64 = 5.0;
const BREAK_LOOPED_SECONDS: [f64; 2] = [60.0, 240.0];
/// A DJ mixer's bass kill: 24 dB an octave below 250 Hz.
const BASS_KILL_FILTER: &str = "highpass=f=250,highpass=f=250";
/// The speed of the `damaged` query, so that the harmonic view's render
/// at a detection's speed is exercised.
const DAMAGED_SPEED: f64 = 1.03;
/// With `--silence-offsets`: the leads of silence, 0 to 9 s.
const SILENCE_OFFSETS: u32 = 10;

/// Whether detections are also measured in the harmonic view, with the
/// queries that only it needs.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Views {
    Off,
    Harmonic,
}

/// The scenarios to run, as written by hand or by
/// `scripts/analysis/shared_panel.py`.
#[derive(Deserialize)]
pub struct Plan {
    /// Mixed into the `blend` queries; without one, none are made.
    #[serde(default)]
    pub blend_partner: Option<Partner>,
    pub scenarios: Vec<Scenario>,
}

#[derive(Clone, Serialize, Deserialize)]
pub struct Partner {
    pub file: String,
    pub start_seconds: f64,
}

#[derive(Clone, Serialize, Deserialize)]
pub struct Scenario {
    pub name: String,
    pub played: String,
    pub related: String,
    /// The shared passage in the played file, in seconds.
    pub passage_start_seconds: f64,
    pub passage_end_seconds: f64,
    /// Files of each recording beyond its duplicate cluster, such as rips
    /// indexed after the clusters were made.
    #[serde(default)]
    pub played_recording: Vec<String>,
    #[serde(default)]
    pub related_recording: Vec<String>,
}

#[derive(Serialize)]
pub struct SharedReport {
    pub blend_partner: Option<Partner>,
    pub scenarios: Vec<Scenario>,
    pub results: Vec<QueryResult>,
    /// Under `--engine invariant`, how the report was made
    /// (`variant::Made`, brief 112), set by the command.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub invariant: Option<crate::invariant::variant::Made>,
}

/// One query searched against one index.
#[derive(Serialize)]
pub struct QueryResult {
    pub scenario: String,
    pub kind: Kind,
    pub query: String,
    pub seconds: f64,
    /// Where the query starts in the played file.
    pub start_seconds: f64,
    /// `everything`, `played left out` or `source left out`.
    pub index: String,
    pub left_out: Vec<String>,
    /// Why the query could not be rendered; it was then not searched.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub error: Option<String>,
    /// Every detection with two windows or more, strongest first.
    pub detections: Vec<SharedFound>,
}

/// Whose a detection is: the played recording's files, the related
/// recording's, the blend partner's cluster, or anything else.
#[derive(Clone, Copy, Debug, PartialEq, Serialize)]
#[serde(rename_all = "lowercase")]
pub enum Role {
    Played,
    Related,
    Partner,
    Other,
}

#[derive(Serialize)]
pub struct SharedFound {
    pub asset: String,
    pub role: Role,
    pub start_seconds: f64,
    pub end_seconds: f64,
    /// Where the detection lies in the file, for a later lookup of the
    /// files that hold that span (`gunfinger-eval holders`).
    pub track_start_seconds: f64,
    pub track_end_seconds: f64,
    pub speed: f64,
    pub windows: u32,
    pub hits: u32,
    pub level: Level,
    /// Counted by the second pass (`Pass::Fitted`).
    pub fitted: bool,
    /// Absent where the verifier finds no alignment, and for a query
    /// analysed by both channels (`--front-end power-sum-queries`): the
    /// verifier analyses one.
    pub verified: Option<Verification>,
    /// The harmonic view (`--harmonic`, detections of `harmonic::MIN_HITS`
    /// or more), or why it could not be measured.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub views: Option<Measured>,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub views_error: Option<String>,
    /// The hits' rarity, with `--rarity`.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub rarity: Option<Rarity>,
    /// Under the union, the invariant engine's counted windows
    /// (`scoring::counted_record`).
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub counted: Option<CountedWindows>,
    /// With `--overlapping-windows`, the windows starting every 5 s that
    /// level the evidence (ADR 0028).
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub overlapping: Option<crate::scoring::OverlappingWindows>,
}

/// How a query is cut from the played file.
#[derive(Clone, Copy, Debug, PartialEq, Serialize)]
#[serde(rename_all = "lowercase")]
pub enum Kind {
    Alone,
    Looped,
    Beyond,
    Before,
    Weak,
    Blend,
    Break,
    Killed,
    Damaged,
    /// An `alone` cut after digital silence: `seconds` less
    /// `source_seconds` of zeros, then the passage.
    #[serde(rename = "silence-led")]
    SilenceLed,
}

impl Kind {
    /// The extension of the query's rendered file.
    fn extension(self) -> &'static str {
        match self {
            Kind::Damaged => COMBINED_ENCODING.extension(),
            _ => "mp3",
        }
    }
}

/// A query to render: where in the played file, how long, looped or not.
#[derive(Debug)]
struct Query {
    kind: Kind,
    name: String,
    start_seconds: f64,
    /// Of the played file's audio; a looped query or a break repeats it.
    source_seconds: f64,
    seconds: f64,
}

/// Where the plan's files are: the library's root, and the larger
/// library's for `second-library/` paths.
pub struct Roots<'a> {
    pub library: &'a Path,
    pub other: Option<&'a Path>,
}

impl Roots<'_> {
    pub(crate) fn path(&self, file: &str) -> Result<PathBuf, String> {
        match file.strip_prefix(OTHER_LIBRARY_PREFIX) {
            None => Ok(self.library.join(file)),
            Some(path) => self.other.map(|root| root.join(path)).ok_or_else(|| {
                format!("{file} is in the other library, whose root is unknown (--other-peaks-dir)")
            }),
        }
    }
}

pub struct Options<'a> {
    pub ladder: &'a [Rung],
    pub matching: &'a Matching,
    pub padding: &'a Padding,
    /// Under `--engine invariant`, the invariant engine's records: it
    /// searches in place of the ladder (`invariant::in_place`).
    pub invariant: Option<&'a Records>,
    pub jobs: usize,
    pub views: Views,
    /// Measure the hits' rarity of every detection the second pass counted
    /// with `rarity::MIN_HITS` or more (brief 85).
    pub rarity: bool,
    /// Search under this index only (`--only-index`).
    pub only_index: Option<&'a str>,
    /// Make only the silence-led `alone` cuts (`--silence-offsets`).
    pub silence_offsets: bool,
}

/// The names `indexes` gives.
pub const INDEX_NAMES: [&str; 3] = ["everything", "played left out", "source left out"];

pub fn run(
    plan: &Plan,
    library: &Library,
    store: &PeakStore,
    clusters: &Clusters,
    roots: &Roots,
    dir: &Path,
    options: &Options,
) -> Result<SharedReport, String> {
    let profile = options.matching.profile();
    let (records, _) = load_records(library, store, &profile, &BTreeSet::new());
    let verifier = Verifier::new(&records, options.padding.other.as_ref());
    fs::create_dir_all(dir).map_err(|error| error.to_string())?;
    let partner = plan
        .blend_partner
        .as_ref()
        .map(|partner| clusters.cluster_of(&partner.file))
        .unwrap_or_default();
    let indexed = |file: &str| {
        records
            .iter()
            .any(|record| record.header.source.path == file)
            || options
                .padding
                .other
                .as_ref()
                .is_some_and(|second| second.holds(file))
    };
    let mut results = Vec::new();
    for scenario in &plan.scenarios {
        let queries = if options.silence_offsets {
            silence_led(scenario)
        } else {
            queries(scenario, plan.blend_partner.is_some(), options.views)
        };
        let rendered = render_each(roots, scenario, &queries, plan.blend_partner.as_ref(), dir);
        let roles = Roles {
            played: recording(clusters, &scenario.played, &scenario.played_recording),
            related: recording(clusters, &scenario.related, &scenario.related_recording),
            partner: &partner,
        };
        for (index_name, left_out) in indexes(&scenario.played, &roles.played, &indexed) {
            if options.only_index.is_some_and(|only| only != index_name) {
                continue;
            }
            let index = options
                .matching
                .index(options.padding.index(&records, &profile, &left_out)?);
            let in_place = options
                .invariant
                .map(|records| records.in_place(&index))
                .transpose()?;
            let searcher = QuerySearcher {
                index,
                index_name,
                in_place,
                roles: &roles,
                verifier: &verifier,
                roots,
                dir,
                options,
            };
            let searched: Vec<Result<QueryResult, String>> =
                map_in_order(&rendered, options.jobs, |(query, render_error)| {
                    let (error, detections) = match render_error {
                        Some(error) => (Some(error.clone()), Vec::new()),
                        None => (None, searcher.search(query)?),
                    };
                    Ok(QueryResult {
                        scenario: scenario.name.clone(),
                        kind: query.kind,
                        query: query.name.clone(),
                        seconds: query.seconds,
                        start_seconds: query.start_seconds,
                        index: index_name.to_owned(),
                        left_out: left_out.iter().cloned().collect(),
                        error,
                        detections,
                    })
                });
            for result in searched {
                results.push(result?);
            }
        }
    }
    Ok(SharedReport {
        blend_partner: plan.blend_partner.clone(),
        scenarios: plan.scenarios.clone(),
        results,
        invariant: None,
    })
}

/// The files of a scenario's played and related recordings and of the
/// blend partner's cluster.
struct Roles<'a> {
    played: BTreeSet<String>,
    related: BTreeSet<String>,
    partner: &'a BTreeSet<String>,
}

impl Roles<'_> {
    fn of(&self, asset: &str) -> Role {
        if self.played.contains(asset) {
            Role::Played
        } else if self.related.contains(asset) {
            Role::Related
        } else if self.partner.contains(asset) {
            Role::Partner
        } else {
            Role::Other
        }
    }
}

/// What a scenario's rendered queries are searched with under one index.
struct QuerySearcher<'a> {
    index: Index,
    /// As `indexes` names it, for the label of `--ladder-lines`.
    index_name: &'static str,
    /// The invariant engine in place of the ladder, under `--engine
    /// invariant`.
    in_place: Option<InPlace<'a>>,
    roles: &'a Roles<'a>,
    verifier: &'a Verifier<'a>,
    roots: &'a Roots<'a>,
    dir: &'a Path,
    options: &'a Options<'a>,
}

impl QuerySearcher<'_> {
    /// The detections of the rendered query as the front end analyses it,
    /// each measured with the peak verifier under the downmix front end
    /// only (another front end decodes every query as two channels).
    fn search(&self, query: &Query) -> Result<Vec<SharedFound>, String> {
        let path = query_path(self.dir, query);
        let audio = self.options.matching.decode_query(&path)?;
        let detections = crate::chain_windows::labelled(&path, || {
            search_either(self.in_place.as_ref(), &audio, 1, || {
                let first = crate::ladder_lines::search_audio(
                    self.options.matching,
                    &self.index,
                    &audio,
                    self.options.ladder,
                    1,
                    &format!("{} | {}", path.display(), self.index_name),
                );
                // With --ladder-second-grid, also searched after a lead of
                // silence; the downmix front end only (commands.rs).
                match audio.mono() {
                    Some(samples) => crate::ladder_grid::record(
                        self.options.matching,
                        &self.index,
                        samples,
                        &self.options.matching.profile(),
                        self.options.ladder,
                        &path.display().to_string(),
                        first,
                    ),
                    None => first,
                }
            })
        })?;
        let query = detections
            .iter()
            .any(|detection| self.measured(detection))
            .then(|| {
                audio
                    .mono()
                    .map(|samples| Analysed::of(samples, &Profile::CURRENT))
                    .ok_or_else(|| String::from(harmonic::DOWNMIX_ONLY))
            });
        Ok(detections
            .iter()
            .map(|detection| {
                let mut found = self.found(detection, audio.mono());
                if let Some(query) = query.as_ref().filter(|_| self.measured(detection)) {
                    let views = query
                        .as_ref()
                        .map_err(String::clone)
                        .and_then(|query| self.views(detection, query));
                    match views {
                        Ok(views) => found.views = Some(views),
                        Err(error) => found.views_error = Some(error),
                    }
                }
                found
            })
            .collect())
    }

    /// Whether `detection` is measured in the harmonic view.
    fn measured(&self, detection: &Detection) -> bool {
        self.options.views == Views::Harmonic && detection.evidence.hits >= harmonic::MIN_HITS
    }

    /// `detection` in the harmonic view, its file's reference rendered
    /// along its line.
    fn views(&self, detection: &Detection, query: &Analysed) -> Result<Measured, String> {
        let placement = Placement::of(detection)
            .ok_or("no line through the detection's ends (an empty or reversed span)")?;
        let asset = &self.index.asset(detection.asset).path;
        let reference = harmonic::reference(
            &self.roots.path(asset)?,
            &placement,
            detection.playback,
            self.options.matching,
            &self.dir.join("references"),
        )?;
        let profile = Profile::CURRENT;
        Ok(harmonic::measure(
            query,
            &Analysed::of(&reference, &profile),
            &placement,
            &profile,
        ))
    }

    fn found(&self, detection: &Detection, samples: Option<&[f32]>) -> SharedFound {
        let asset = &self.index.asset(detection.asset).path;
        SharedFound {
            asset: asset.clone(),
            role: self.roles.of(asset),
            start_seconds: detection.start_seconds,
            end_seconds: detection.end_seconds,
            track_start_seconds: detection.track_start_seconds,
            track_end_seconds: detection.track_end_seconds,
            speed: detection.speed.0,
            windows: detection.evidence.windows,
            hits: detection.evidence.hits,
            level: detection.evidence.confidence().into(),
            fitted: detection.evidence.pass == Pass::Fitted,
            verified: samples.and_then(|samples| {
                self.verifier
                    .verify(&self.index, detection, samples, &Profile::CURRENT)
            }),
            views: None,
            views_error: None,
            rarity: samples.filter(|_| self.options.rarity).and_then(|samples| {
                rarity::measure(&self.index, detection, samples, &Profile::CURRENT)
            }),
            counted: counted_record(&detection.evidence),
            overlapping: crate::scoring::overlapping_record(&detection.evidence),
        }
    }
}

/// Where `query` is rendered.
fn query_path(dir: &Path, query: &Query) -> PathBuf {
    dir.join(format!("{}.{}", query.name, query.kind.extension()))
}

/// A recording's files: `file`'s duplicate cluster and `also`.
pub(crate) fn recording(clusters: &Clusters, file: &str, also: &[String]) -> BTreeSet<String> {
    let mut files = clusters.cluster_of(file);
    files.extend(also.iter().cloned());
    files
}

/// The `alone` cuts, each after every lead of silence in
/// `SILENCE_OFFSETS`, named `<scenario>-silence-<lead>s-alone-<cut>s`.
fn silence_led(scenario: &Scenario) -> Vec<Query> {
    let mut out = Vec::new();
    for cut in queries(scenario, false, Views::Off)
        .into_iter()
        .filter(|query| query.kind == Kind::Alone)
    {
        for lead in 0..SILENCE_OFFSETS {
            out.push(Query {
                kind: Kind::SilenceLed,
                name: format!(
                    "{}-silence-{lead}s-alone-{:.0}s",
                    scenario.name, cut.seconds
                ),
                start_seconds: cut.start_seconds,
                source_seconds: cut.seconds,
                seconds: f64::from(lead) + cut.seconds,
            });
        }
    }
    out
}

fn queries(scenario: &Scenario, with_partner: bool, views: Views) -> Vec<Query> {
    let start = scenario.passage_start_seconds;
    let passage = scenario.passage_end_seconds - start;
    let mut queries = Vec::new();
    let mut alone: Vec<f64> = ALONE_SECONDS
        .iter()
        .map(|&seconds| seconds.min(passage))
        .collect();
    alone.dedup_by(|a, b| (*a - *b).abs() < 1e-9);
    for seconds in alone {
        queries.push(Query {
            kind: Kind::Alone,
            name: format!("{}-alone-{seconds:.0}s", scenario.name),
            start_seconds: start,
            source_seconds: seconds,
            seconds,
        });
    }
    for seconds in LOOPED_SECONDS {
        queries.push(Query {
            kind: Kind::Looped,
            name: format!("{}-looped-{seconds:.0}s", scenario.name),
            start_seconds: start,
            source_seconds: passage,
            seconds,
        });
    }
    for beyond in BEYOND_SECONDS {
        queries.push(Query {
            kind: Kind::Beyond,
            name: format!("{}-beyond-{beyond:.0}s", scenario.name),
            start_seconds: start,
            source_seconds: passage + beyond,
            seconds: passage + beyond,
        });
    }
    for before in BEFORE_SECONDS.into_iter().filter(|&before| before <= start) {
        let seconds = before + passage.min(BEFORE_PASSAGE_SECONDS);
        queries.push(Query {
            kind: Kind::Before,
            name: format!("{}-before-{before:.0}s", scenario.name),
            start_seconds: start - before,
            source_seconds: seconds,
            seconds,
        });
    }
    let weak_alone = passage.min(WEAK_ALONE_SECONDS);
    queries.push(Query {
        kind: Kind::Weak,
        name: format!("{}-weak-alone-{weak_alone:.0}s", scenario.name),
        start_seconds: start,
        source_seconds: weak_alone,
        seconds: weak_alone,
    });
    let with_context = passage + CONTEXT_SECONDS;
    queries.push(Query {
        kind: Kind::Weak,
        name: format!("{}-weak-beyond-{CONTEXT_SECONDS:.0}s", scenario.name),
        start_seconds: start,
        source_seconds: with_context,
        seconds: with_context,
    });
    if with_partner {
        queries.push(Query {
            kind: Kind::Blend,
            name: format!("{}-blend-beyond-{CONTEXT_SECONDS:.0}s", scenario.name),
            start_seconds: start,
            source_seconds: with_context,
            seconds: with_context,
        });
    }
    let piece = passage.min(BREAK_SECONDS);
    for seconds in BREAK_LOOPED_SECONDS {
        queries.push(Query {
            kind: Kind::Break,
            name: format!("{}-break-{piece:.0}s-looped-{seconds:.0}s", scenario.name),
            start_seconds: start,
            source_seconds: piece,
            seconds,
        });
    }
    if views == Views::Harmonic {
        queries.push(Query {
            kind: Kind::Killed,
            name: format!("{}-killed-alone-{weak_alone:.0}s", scenario.name),
            start_seconds: start,
            source_seconds: weak_alone,
            seconds: weak_alone,
        });
        queries.push(Query {
            kind: Kind::Killed,
            name: format!("{}-killed-beyond-{CONTEXT_SECONDS:.0}s", scenario.name),
            start_seconds: start,
            source_seconds: with_context,
            seconds: with_context,
        });
        if with_partner {
            queries.push(Query {
                kind: Kind::Damaged,
                name: format!("{}-damaged", scenario.name),
                start_seconds: start,
                source_seconds: DAMAGED_SPEED * EXCERPT_SECONDS,
                seconds: EXCERPT_SECONDS,
            });
        }
    }
    queries
}

/// Renders `query` from the played file unless an earlier run made the
/// same render (`render::once`).
fn render(
    roots: &Roots,
    scenario: &Scenario,
    query: &Query,
    partner: Option<&Partner>,
    dir: &Path,
) -> Result<(), String> {
    let path = query_path(dir, query);
    let source = roots.path(&scenario.played)?;
    // Only these kinds play the partner.
    let partner = match query.kind {
        Kind::Damaged | Kind::Blend => partner,
        _ => None,
    };
    let partner_file = partner
        .map(|partner| roots.path(&partner.file))
        .transpose()?;
    let sources: Vec<&Path> = std::iter::once(source.as_path())
        .chain(partner_file.as_deref())
        .collect();
    let steps = format!(
        "shared query {query:?}, partner from {:?} s",
        partner.map(|partner| partner.start_seconds)
    );
    crate::render::once(&path, &Recipe::new(&sources, steps)?, || {
        render_query(roots, &source, query, partner, &path)
    })
}

fn render_query(
    roots: &Roots,
    source: &Path,
    query: &Query,
    partner: Option<&Partner>,
    path: &Path,
) -> Result<(), String> {
    let native = Playback::Turntable(1.0);
    match query.kind {
        Kind::Alone | Kind::Beyond | Kind::Before => render_excerpt(
            source,
            query.start_seconds,
            query.seconds,
            1.0,
            Encoding::Mp3(128),
            path,
        ),
        Kind::Looped | Kind::Break => {
            let piece = render_samples(
                source,
                query.start_seconds,
                query.source_seconds,
                native,
                None,
            )?;
            encode(
                &looped(&piece, query.seconds / query.source_seconds),
                None,
                Encoding::Mp3(128),
                path,
            )
        }
        Kind::Weak => {
            let samples = render_samples(
                source,
                query.start_seconds,
                query.seconds,
                native,
                Some(WEAK_RIP_FILTER),
            )?;
            encode(&samples, None, WEAK_RIP_ENCODING, path)
        }
        Kind::Killed => {
            let samples = render_samples(
                source,
                query.start_seconds,
                query.seconds,
                native,
                Some(BASS_KILL_FILTER),
            )?;
            encode(&samples, None, Encoding::Mp3(128), path)
        }
        Kind::SilenceLed => {
            let samples = render_samples(
                source,
                query.start_seconds,
                query.source_seconds,
                native,
                None,
            )?;
            encode(
                &silence_before(&samples, query.seconds - query.source_seconds),
                None,
                Encoding::Mp3(128),
                path,
            )
        }
        Kind::Damaged => {
            let partner = partner.ok_or("a damaged query needs the plan's blend_partner")?;
            render_combined(
                source,
                query.start_seconds,
                DAMAGED_SPEED,
                (&roots.path(&partner.file)?, partner.start_seconds),
                &query.name,
                path,
            )
        }
        Kind::Blend => {
            let partner = partner.ok_or("a blend query needs the plan's blend_partner")?;
            let samples = render_samples(source, query.start_seconds, query.seconds, native, None)?;
            let partner = render_samples(
                &roots.path(&partner.file)?,
                partner.start_seconds,
                CONTEXT_SECONDS,
                native,
                None,
            )?;
            let context_from = query.seconds - CONTEXT_SECONDS;
            let from = (context_from * f64::from(RENDER_RATE)) as usize;
            encode(
                &limited(blended(&samples, &partner, from)),
                None,
                Encoding::Mp3(128),
                path,
            )
        }
    }
}

/// `samples` at `RENDER_RATE` after `seconds` of digital silence.
fn silence_before(samples: &[f32], seconds: f64) -> Vec<f32> {
    let lead = (seconds * f64::from(RENDER_RATE)).round() as usize;
    crate::ladder_grid::led(samples, lead)
}

/// `piece` repeated end to end for `times` its length.
fn looped(piece: &[f32], times: f64) -> Vec<f32> {
    let length = (times * piece.len() as f64) as usize;
    piece.iter().copied().cycle().take(length).collect()
}

/// `partner` added to `samples` from sample `from` on, at the level (RMS)
/// of the samples it covers.
fn blended(samples: &[f32], partner: &[f32], from: usize) -> Vec<f32> {
    let covered = &samples[from.min(samples.len())..];
    let covered = &covered[..covered.len().min(partner.len())];
    let gain = rms(covered) / rms(partner).max(1e-12);
    let mut out = samples.to_vec();
    for (slot, &other) in out.iter_mut().skip(from).zip(partner) {
        *slot += (gain * f64::from(other)) as f32;
    }
    out
}

/// The indexes a played file runs against, by name, as the files left
/// out: `played` is its recording's files. The positive control needs
/// another rip of the played recording that the index holds: a copy a
/// corpus file stands for is not indexed.
pub(crate) fn indexes(
    played_file: &str,
    played: &BTreeSet<String>,
    indexed: &dyn Fn(&str) -> bool,
) -> Vec<(&'static str, BTreeSet<String>)> {
    let mut indexes = vec![
        ("everything", BTreeSet::new()),
        ("played left out", played.clone()),
    ];
    if played
        .iter()
        .any(|file| file != played_file && indexed(file))
    {
        indexes.push(("source left out", BTreeSet::from([played_file.to_owned()])));
    }
    indexes
}

/// Renders each query, or says why it could not be rendered.
fn render_each<'q>(
    roots: &Roots,
    scenario: &Scenario,
    queries: &'q [Query],
    partner: Option<&Partner>,
    dir: &Path,
) -> Vec<(&'q Query, Option<String>)> {
    queries
        .iter()
        .map(|query| {
            let error = render(roots, scenario, query, partner, dir).err();
            if let Some(error) = &error {
                eprintln!("{}: not rendered: {error}", query.name);
            }
            (query, error)
        })
        .collect()
}

/// A digest of what the plan's queries sound like besides the source files:
/// the plan and the settings above. Rendered queries are kept in a
/// directory named with it, so a changed plan or setting renders afresh.
pub fn render_key(plan: &Plan, views: Views) -> String {
    let mut settings = format!(
        "{ALONE_SECONDS:?} {LOOPED_SECONDS:?} {BEYOND_SECONDS:?} {BEFORE_SECONDS:?} \
         {BEFORE_PASSAGE_SECONDS} {WEAK_ALONE_SECONDS} {CONTEXT_SECONDS} {WEAK_RIP_FILTER} \
         {WEAK_RIP_ENCODING:?} {BREAK_SECONDS} {BREAK_LOOPED_SECONDS:?} {RENDER_RATE}"
    );
    if views == Views::Harmonic {
        settings.push_str(&format!(
            " {BASS_KILL_FILTER} {DAMAGED_SPEED} {EXCERPT_SECONDS} {COMBINED_ENCODING:?}"
        ));
    }
    let plan = serde_json::to_vec(&(&plan.blend_partner, &plan.scenarios)).unwrap_or_default();
    format!("{:016x}", fnv1a(&[settings.as_bytes(), &plan].concat()))
}

/// 64-bit FNV-1a.
fn fnv1a(bytes: &[u8]) -> u64 {
    bytes.iter().fold(0xcbf2_9ce4_8422_2325, |hash, &byte| {
        (hash ^ u64::from(byte)).wrapping_mul(0x0000_0100_0000_01b3)
    })
}

pub fn print_summary(report: &SharedReport) {
    for result in &report.results {
        let strongest = |role: Role| {
            result
                .detections
                .iter()
                .filter(|found| found.role == role)
                .max_by_key(|found| found.hits)
                .map_or_else(
                    || String::from("-"),
                    |found| {
                        let share = found
                            .verified
                            .as_ref()
                            .map_or(0.0, |verified| verified.aligned.share);
                        format!(
                            "{} hits/{} windows {} share {share:.2}",
                            found.hits, found.windows, found.level
                        )
                    },
                )
        };
        println!(
            "{:<28} {:<16} played {:<40} related {:<40} other {}",
            result.query,
            result.index,
            strongest(Role::Played),
            strongest(Role::Related),
            strongest(Role::Other)
        );
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn scenario(passage: f64) -> Scenario {
        Scenario {
            name: String::from("x"),
            played: String::from("a.mp3"),
            related: String::from("b.mp3"),
            passage_start_seconds: 100.0,
            passage_end_seconds: 100.0 + passage,
            played_recording: Vec::new(),
            related_recording: Vec::new(),
        }
    }

    fn of_kind(queries: &[Query], kind: Kind) -> Vec<(f64, f64, f64)> {
        queries
            .iter()
            .filter(|query| query.kind == kind)
            .map(|query| (query.start_seconds, query.source_seconds, query.seconds))
            .collect()
    }

    #[test]
    fn queries_alone_are_no_longer_than_the_passage() {
        let queries = queries(&scenario(18.0), false, Views::Off);

        let alone: Vec<f64> = queries
            .iter()
            .filter(|query| query.kind == Kind::Alone)
            .map(|query| query.seconds)
            .collect();
        let beyond: Vec<f64> = queries
            .iter()
            .filter(|query| query.kind == Kind::Beyond)
            .map(|query| query.seconds)
            .collect();
        assert_eq!(alone, [10.0, 18.0]);
        assert_eq!(beyond, [28.0, 38.0, 48.0]);
    }

    #[test]
    fn context_before_the_passage_is_the_played_files_own_material() {
        let queries = queries(&scenario(45.0), false, Views::Off);

        assert_eq!(
            of_kind(&queries, Kind::Before),
            [(95.0, 35.0, 35.0), (90.0, 40.0, 40.0), (80.0, 50.0, 50.0)]
        );
    }

    #[test]
    fn context_before_needs_that_much_of_the_file_before_the_passage() {
        let mut early = scenario(18.0);
        early.passage_start_seconds = 8.0;
        early.passage_end_seconds = 26.0;

        let queries = queries(&early, false, Views::Off);

        assert_eq!(of_kind(&queries, Kind::Before), [(3.0, 23.0, 23.0)]);
    }

    #[test]
    fn a_weak_rip_repeats_the_longest_alone_and_the_20_s_beyond_queries() {
        let long = queries(&scenario(45.0), false, Views::Off);
        let short = queries(&scenario(18.0), false, Views::Off);

        assert_eq!(
            of_kind(&long, Kind::Weak),
            [(100.0, 30.0, 30.0), (100.0, 65.0, 65.0)]
        );
        assert_eq!(
            of_kind(&short, Kind::Weak),
            [(100.0, 18.0, 18.0), (100.0, 38.0, 38.0)]
        );
    }

    #[test]
    fn a_blend_is_made_only_with_a_partner() {
        assert!(of_kind(&queries(&scenario(18.0), false, Views::Off), Kind::Blend).is_empty());
        assert_eq!(
            of_kind(&queries(&scenario(18.0), true, Views::Off), Kind::Blend),
            [(100.0, 38.0, 38.0)]
        );
    }

    #[test]
    fn a_break_repeats_the_passages_first_seconds() {
        let queries = queries(&scenario(18.0), false, Views::Off);

        assert_eq!(
            of_kind(&queries, Kind::Break),
            [(100.0, 5.0, 60.0), (100.0, 5.0, 240.0)]
        );
    }

    #[test]
    fn query_names_are_distinct() {
        let queries = queries(&scenario(45.0), true, Views::Off);
        let names: BTreeSet<&str> = queries.iter().map(|query| query.name.as_str()).collect();

        assert_eq!(names.len(), queries.len());
        assert_eq!(queries.len(), 3 + 3 + 3 + 3 + 2 + 1 + 2);
    }

    #[test]
    fn silence_leads_each_alone_cut_at_every_offset_of_the_window_grid() {
        let queries = silence_led(&scenario(18.0));

        assert_eq!(queries.len(), 2 * 10);
        assert!(queries.iter().all(|query| query.kind == Kind::SilenceLed));
        let names: BTreeSet<&str> = queries.iter().map(|query| query.name.as_str()).collect();
        assert_eq!(names.len(), queries.len());
        let cut = |name: &str| {
            let query = queries.iter().find(|query| query.name == name).unwrap();
            (query.start_seconds, query.source_seconds, query.seconds)
        };
        assert_eq!(cut("x-silence-0s-alone-10s"), (100.0, 10.0, 10.0));
        assert_eq!(cut("x-silence-9s-alone-10s"), (100.0, 10.0, 19.0));
        assert_eq!(cut("x-silence-3s-alone-18s"), (100.0, 18.0, 21.0));
    }

    #[test]
    fn the_silence_comes_before_the_passage() {
        let samples = [0.5_f32, -0.5];

        let out = silence_before(&samples, 2.0 / f64::from(RENDER_RATE));

        assert_eq!(out, [0.0, 0.0, 0.5, -0.5]);
        assert_eq!(silence_before(&samples, 0.0), samples);
    }

    #[test]
    fn a_piece_loops_end_to_end() {
        assert_eq!(looped(&[1.0, 2.0], 2.5), [1.0, 2.0, 1.0, 2.0, 1.0]);
    }

    #[test]
    fn the_partner_plays_at_equal_level_over_the_context_only() {
        let samples = [0.5_f32; 10];
        let partner = [2.0_f32; 4];

        let out = blended(&samples, &partner, 6);

        assert_eq!(out[..6], [0.5; 6]);
        assert_eq!(out[6..], [1.0; 4]);
    }

    #[test]
    fn files_of_the_other_library_are_found_under_its_root() {
        let roots = Roots {
            library: Path::new("/corpus/library"),
            other: Some(Path::new("/nas/dnb")),
        };
        let corpus_only = Roots {
            library: Path::new("/corpus/library"),
            other: None,
        };

        assert_eq!(
            roots.path("extra/a.mp3"),
            Ok(PathBuf::from("/corpus/library/extra/a.mp3"))
        );
        assert_eq!(
            roots.path("second-library/x/b.m4a"),
            Ok(PathBuf::from("/nas/dnb/x/b.m4a"))
        );
        assert!(corpus_only.path("second-library/x/b.m4a").is_err());
    }

    #[test]
    fn a_recording_holds_its_cluster_and_the_plans_other_files() {
        let clusters = Clusters {
            criterion: String::new(),
            duplicates: vec![vec![String::from("a.mp3"), String::from("a-rip.mp3")]],
            pairs: Vec::new(),
            cut_links: Vec::new(),
        };

        let files = recording(&clusters, "a.mp3", &[String::from("a-upload.m4a")]);

        assert_eq!(
            files,
            BTreeSet::from([
                String::from("a.mp3"),
                String::from("a-rip.mp3"),
                String::from("a-upload.m4a")
            ])
        );
        assert_eq!(indexes("a.mp3", &files, &|_| true)[1].1, files);
    }

    #[test]
    fn the_positive_control_needs_another_rip() {
        let alone = BTreeSet::from([String::from("a.mp3")]);
        let ripped = BTreeSet::from([String::from("a.mp3"), String::from("a-rip.mp3")]);

        assert_eq!(indexes("a.mp3", &alone, &|_| true).len(), 2);
        assert_eq!(indexes("a.mp3", &ripped, &|_| true).len(), 3);
    }

    #[test]
    fn a_rip_the_index_does_not_hold_is_no_positive_control() {
        let ripped = BTreeSet::from([String::from("a.mp3"), String::from("a-rip.mp3")]);
        let only_the_played_file = |file: &str| file == "a.mp3";

        assert_eq!(indexes("a.mp3", &ripped, &only_the_played_file).len(), 2);
    }

    #[test]
    fn a_query_that_cannot_be_rendered_is_reported() {
        let dir = std::env::temp_dir().join(format!("gunfinger-shared-{}", std::process::id()));
        let roots = Roots {
            library: &dir,
            other: None,
        };
        let scenario = scenario(60.0);
        let queries = queries(&scenario, false, Views::Off);

        let rendered = render_each(&roots, &scenario, &queries, None, &dir);

        assert_eq!(rendered.len(), queries.len());
        assert!(rendered.iter().all(|(_, error)| error.is_some()));
        let _ = fs::remove_dir_all(dir);
    }

    #[test]
    fn the_render_key_follows_the_plan() {
        let plan = |end: f64| Plan {
            blend_partner: None,
            scenarios: vec![Scenario {
                passage_end_seconds: end,
                ..scenario(60.0)
            }],
        };

        assert_eq!(
            render_key(&plan(160.0), Views::Off),
            render_key(&plan(160.0), Views::Off)
        );
        assert_ne!(
            render_key(&plan(160.0), Views::Off),
            render_key(&plan(161.0), Views::Off)
        );
        assert_ne!(
            render_key(&plan(160.0), Views::Off),
            render_key(&plan(160.0), Views::Harmonic)
        );
    }

    #[test]
    fn only_the_harmonic_view_adds_killed_and_damaged_queries() {
        let off = queries(&scenario(45.0), true, Views::Off);
        let on = queries(&scenario(45.0), true, Views::Harmonic);

        assert!(of_kind(&off, Kind::Killed).is_empty());
        assert!(of_kind(&off, Kind::Damaged).is_empty());
        let names = |queries: &[Query]| -> Vec<String> {
            queries.iter().map(|query| query.name.clone()).collect()
        };
        assert_eq!(names(&on[..off.len()]), names(&off));
        // The 30 s alone and the 20 s beyond queries, killed.
        assert_eq!(
            of_kind(&on, Kind::Killed),
            vec![(100.0, 30.0, 30.0), (100.0, 65.0, 65.0)]
        );
        assert_eq!(
            of_kind(&on, Kind::Damaged),
            vec![(100.0, DAMAGED_SPEED * EXCERPT_SECONDS, EXCERPT_SECONDS)]
        );
        let without_partner = queries(&scenario(45.0), false, Views::Harmonic);
        assert!(of_kind(&without_partner, Kind::Damaged).is_empty());
    }

    #[test]
    fn a_damaged_query_is_rendered_as_robusts_combined_damage_is_encoded() {
        let queries = queries(&scenario(45.0), true, Views::Harmonic);
        let dir = Path::new("renders");
        let paths: Vec<PathBuf> = queries.iter().map(|query| query_path(dir, query)).collect();

        assert!(paths.iter().any(|path| path.ends_with("x-damaged.m4a")));
        assert!(
            paths
                .iter()
                .filter(|path| !path.ends_with("x-damaged.m4a"))
                .all(|path| path.extension().is_some_and(|extension| extension == "mp3"))
        );
    }
}
