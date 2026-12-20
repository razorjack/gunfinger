//! The harness's global options and what they locate: the library, the
//! peak stores, the clusters and verdicts, the report directories, and
//! the additions to the index of scale experiments.

use std::collections::BTreeSet;
use std::path::PathBuf;

use clap::ValueEnum;
use gunfinger_core::library::Library;
use gunfinger_core::speed::{Rung, key_lock_ladder_with_extra_rungs, ladder_with_extra_rungs};
use gunfinger_core::store::PeakStore;

use crate::clusters::{self, Clusters};
use crate::files::read_lines;
use crate::invariant::in_place::{OtherRecords, Records};
use crate::library_map::LibraryMap;
use crate::manifest::Referable;
use crate::matching::Matching;
use crate::padding::{OtherLibrary, Padding, Replay, SavedIndex, current_sources};
use crate::second_records::SecondRecords;
use crate::set_aside::FixedCut;
use crate::{available_parallelism, synthetic, titles};

/// The harness's global options: where it reads and writes, how it
/// searches, and the larger library the corpus was drawn from.
#[derive(clap::Args)]
pub struct Harness {
    #[command(flatten)]
    pub paths: Paths,
    #[command(flatten)]
    pub search: SearchOptions,
    #[command(flatten)]
    pub other: OtherLibraryOptions,
}

/// Where the harness reads from and writes to.
#[derive(clap::Args)]
pub struct Paths {
    /// Corpus root containing `library/` and `sets/`.
    #[arg(long, default_value = "corpus")]
    pub corpus: PathBuf,
    /// Directory for derived data: rendered audio and `reports/`.
    #[arg(long, default_value = "work")]
    pub work: PathBuf,
    /// Peak store of the library, as written by `gunfinger index`.
    #[arg(long, default_value = "work/peaks")]
    pub peaks_dir: PathBuf,
    /// Saved sweep panels: each seed's held-out recordings and excerpts,
    /// drawn the first time the seed is used and kept as the library grows.
    #[arg(long, default_value = "docs/panels")]
    pub panels: PathBuf,
    /// The verdicts by ear on pairs of files (same recording or
    /// different), which `clusters` follows over its coverage rule.
    #[arg(long, default_value = "docs/pair-verdicts.txt")]
    pub verdicts: PathBuf,
    /// The judgments that two files carry the same track title although
    /// they are different recordings (ADR 0022): scoring credits either
    /// for the other's title, and counts such credits apart.
    #[arg(long, default_value = "docs/same-titles.txt")]
    pub same_titles: PathBuf,
    /// The invariant engine's store of the library (ADR 0026), as
    /// `invariant-store` writes it: never the ladder's store.
    #[arg(long, default_value = "work/invariant/peaks-262")]
    pub invariant_peaks_dir: PathBuf,
    /// The invariant engine's records of the other library's files that
    /// `shared` indexes beside the corpus (brief 91), as `invariant-store
    /// --sources-from` writes them when --invariant-peaks-dir names this
    /// directory: with --engine invariant and --other-peaks-dir.
    #[arg(long)]
    pub invariant_other_peaks_dir: Option<PathBuf>,
}

/// How the harness searches, and where reports of other settings go.
#[derive(clap::Args)]
pub struct SearchOptions {
    /// The matching engine (ADR 0026). `invariant` searches the store of
    /// --invariant-peaks-dir with the invariant engine; it takes none of
    /// the ladder's options below, and its reports go to
    /// `reports/engine-invariant/`.
    #[arg(long, global = true, value_enum, default_value_t = Engine::Ladder)]
    pub engine: Engine,
    /// With --engine invariant, invariant-stats or invariant-nas: a profile
    /// of the invariant engine other than version 1, its default: `v0`
    /// (version 0), or changes of version 0's hash design by name, joined
    /// by `+` (brief 93; `invariant/variant.rs` lists the names). Version 0
    /// and version 1's design (`query-dense`) are measured under their own
    /// rules unless --invariant-rule is given; any other design has none,
    /// and a command that levels its detections needs --invariant-rule
    /// (brief 112). Reports go to `reports/engine-invariant/variant-<NAMES>/`.
    #[arg(long, global = true, value_name = "NAMES")]
    pub invariant_variant: Option<String>,
    /// With --engine invariant, invariant-stats, invariant-store,
    /// event-density or invariant-nas: event points made by another front end than version
    /// 0's, by name, joined by `+` (brief 121; `invariant/front_end.rs`
    /// lists the names). Its records are a store of their own: give
    /// --invariant-peaks-dir. A command that levels detections needs
    /// --invariant-rule. Reports go to `front-end-<NAMES>/` below the
    /// variant's directory.
    #[arg(long, global = true, value_name = "NAMES")]
    pub invariant_front_end: Option<String>,
    /// With --engine invariant, invariant-nas or invariant-stats: read the
    /// chosen profile's event points from the records of its refined twin
    /// (`refined` with the same front end and design) in
    /// --invariant-peaks-dir or --collection-peaks-dir, each place read as
    /// its whole step and bin (brief 123). The profile must not refine its
    /// own points. Detections are those of the profile's own store.
    #[arg(long, global = true)]
    pub invariant_refined_records: bool,
    /// With --engine invariant or invariant-nas: measure under this rule (`HITS` or
    /// `HITS,POSSIBLE`, in 3 windows) in place of the registered one, as
    /// a variant's rule derived again from the calibration set, or under
    /// `a58-or-t3-44`, the union "A58 or T3-44" at the profile's quota
    /// (brief 112; reports then record each detection's counted windows),
    /// or `a40-or-t3-36`, the union "A40 or T3-36" (experiment 0642).
    /// Reports go to the usual names, so run it in a scratch `--work`
    /// directory.
    #[arg(long, global = true, value_name = "RULE")]
    pub invariant_rule: Option<String>,
    /// With --engine invariant or invariant-nas: fit lines at the ladder's
    /// grid of speeds (0.4% apart) from SLOWEST to FASTEST, such as
    /// `0.80..1.25`, in place of the ladder's 0.92 to 1.08 (brief 100).
    /// Reports go to `speeds-<SLOWEST>-<FASTEST>/` below the profile's
    /// directory.
    #[arg(long, global = true, value_name = "SLOWEST..FASTEST")]
    pub invariant_speeds: Option<String>,
    /// With --engine invariant (sweep, scan, mixes, external-mixes,
    /// robust) or invariant-nas (sweep, scan): count the ladder's exact
    /// pair hashes from the ladder's peaks at each invariant detection's
    /// alignment of 10 hits or more, per window and at four decoys (brief
    /// 107), a diagnostic that leaves detections unchanged. Reports go to
    /// `ladder-count/` below the usual directory.
    #[arg(long, global = true)]
    pub ladder_count: bool,
    /// With --engine invariant or invariant-nas: also write every search's
    /// detections, each with the hits its chain holds in each window, to
    /// PATH, one JSON line per search (`chain_windows.rs`, brief 105).
    /// Reports, detections and rules do not change.
    #[arg(long, global = true, value_name = "PATH")]
    pub chain_windows: Option<PathBuf>,
    /// With invariant-nas panel (without --ladder-index) or scan, or
    /// --engine invariant with mixes, grid or shared (with --only-index):
    /// also
    /// write the lines each invariant search fits, before chaining, to
    /// PATH, one JSON line per search (`break_lines.rs`, brief 116; lines
    /// of a quarter of the quota in hits or more, of files with such
    /// lines in two windows or more).
    /// Reports and detections do not change.
    #[arg(long, global = true, value_name = "PATH")]
    pub break_lines: Option<PathBuf>,
    /// With --break-lines: also search each query on windows moved 5 s
    /// earlier and write that search's detections to the same line
    /// (brief 116). Reports and detections do not change.
    #[arg(long, global = true, requires = "break_lines")]
    pub second_grid: bool,
    /// With invariant-nas panel (without --ladder-index) or scan, or
    /// robust with --engine invariant, and an --invariant-rule: also
    /// report, per query (per scan) in `pooled`, each file's pair of
    /// segments of lines on either side of one break in a play that passes
    /// session 116's pooled rule, where no detection of the file confident
    /// under the run's rule covers the pair's query span (`pool_breaks.rs`,
    /// from the lines --break-lines writes). Detections and every other
    /// field do not change.
    #[arg(long, global = true)]
    pub pool_breaks: bool,
    /// With invariant-nas panel --ladder-index, or the ladder's scan or
    /// shared: also write the lines the ladder's search fits before
    /// chaining, and its detections' query spans, to PATH, one JSON line
    /// per render, scanned mix, or shared query and index
    /// (`ladder_lines.rs`, briefs 124 and 125). Reports and detections do
    /// not change.
    #[arg(long, global = true, value_name = "PATH")]
    pub ladder_lines: Option<PathBuf>,
    /// Where --ladder-lines applies: also search each query on the second
    /// grid of windows (`Grid::Second`) and write, for both grids'
    /// detections, the hits near each fitted alignment with their query
    /// times to PATH, one JSON line per query (`ladder_evidence.rs`, brief
    /// 137). Reports and detections do not change; search times include
    /// both searches.
    #[arg(long, global = true, value_name = "PATH")]
    pub ladder_evidence: Option<PathBuf>,
    /// With invariant-nas panel or pieces --ladder-index, shared with
    /// the ladder, the downmix front end and --only-index (brief 134), or
    /// grid with the ladder and the downmix front end (brief 142):
    /// also search each query
    /// with 5 s of silence in front, so that the ladder's windows fall 5 s
    /// earlier on the music, and write both searches' detections to PATH,
    /// one JSON line per render (`ladder_grid.rs`, brief 129). Reports keep
    /// the first grid's detections; their search times include both
    /// searches.
    #[arg(long, global = true, value_name = "PATH")]
    pub ladder_second_grid: Option<PathBuf>,
    /// With --ladder-second-grid: the lead of silence in seconds (a whole
    /// window, 10, puts the windows back in place: a control for the
    /// silence, though the frame phase can differ on rungs other than 1).
    #[arg(long, global = true, value_name = "SECONDS", requires = "ladder_second_grid", default_value_t = crate::ladder_grid::LEAD_SECONDS)]
    pub ladder_grid_lead: f64,
    /// With --ladder-second-grid: make the second grid the one of the
    /// removed `identify --shifted-windows` (ADR 0027, brief 136): the same
    /// samples searched again with the windows shifted by 5 s, without a
    /// lead of silence, and merged as that option merged them; PATH's
    /// `second` holds what the merge adds.
    #[arg(
        long,
        global = true,
        requires = "ladder_second_grid",
        conflicts_with = "ladder_grid_lead"
    )]
    pub ladder_grid_shifted: bool,
    /// With scan (the ladder, without --verify): search the mix after
    /// SECONDS of silence and move every detection back by them, so that
    /// the ladder's windows fall that much earlier on the mix
    /// (`ladder_grid.rs`, brief 129). Not with --ladder-lines, whose query
    /// times would include the leading silence. Run it in a scratch work
    /// directory.
    #[arg(long, global = true, value_name = "SECONDS")]
    pub scan_lead: Option<f64>,
    /// Where --chain-windows applies: search each query's windows of 10 s
    /// that the stretches PATH gives it reach (a JSON file of `queries`,
    /// each a `query`, the audio file searched, and its `spans` of query
    /// time in seconds), with the event points of the whole query, so that
    /// each searched window's lines are the full search's (`stretches.rs`,
    /// brief 113). Reports go to the usual names, so run it in a scratch
    /// `--work` directory.
    #[arg(long, global = true, value_name = "PATH")]
    pub stretches: Option<PathBuf>,
    /// Where --chain-windows applies: write what every invariant search
    /// reads to PATH, a new file, one JSON line per search (windows, audio
    /// seconds, fingerprints and postings read, the seconds of its analysis
    /// and search; `stretches.rs`). Reports do not change.
    #[arg(long, global = true, value_name = "PATH")]
    pub search_work: Option<PathBuf>,
    /// With sweep or scan (either engine) or invariant-nas sweep or scan:
    /// write each detection's place beside it, the query seconds and file
    /// seconds of its first and last aligned hits and its exact speed
    /// (brief 110), so that the two engines' detections of one file can
    /// be compared in time. Detections and every other field do not
    /// change.
    #[arg(long, global = true)]
    pub positions: bool,
    /// Rungs searched by sweep, scan, robust and regress; the default is
    /// `identify`'s. Reports of other ladders go to `reports/ladder-<name>/`,
    /// so that calibrate and regress read one ladder at a time.
    #[arg(long, global = true, value_enum, default_value_t = Ladder::Both)]
    pub ladder: Ladder,
    /// Extend each ladder by this many rungs past either end, a step
    /// (0.4%) apart; reports go to `reports/extra-rungs-<n>/`.
    #[arg(long, global = true, default_value_t = 0)]
    pub extra_rungs: u32,
    /// Opt-in matching changes; their reports go to
    /// `reports/variant-<name>/`.
    #[command(flatten)]
    pub matching: Matching,
    /// Measure every detection of sweep, scan, robust, mixes and grid, and
    /// those of recall the second pass counted, with the peak verifier, a
    /// diagnostic that leaves detections unchanged. Reports go to
    /// `reports/verified/` below the usual directory.
    #[arg(long, global = true)]
    pub verify: bool,
    /// Measure the rarity of the hits of every detection of shared and
    /// recall that the second pass counted, with 30 hits or more: each hit
    /// weighted by its hash's list length (`rarity.rs`, brief 85), a
    /// diagnostic that leaves detections unchanged. Reports go to
    /// `reports/rarity/` below the usual directory.
    #[arg(long, global = true)]
    pub rarity: bool,
    /// Set aside every posting list longer than the threshold in this file
    /// (`set-aside-threshold`, brief 88) instead of the fullest 1% of each
    /// index the run searches. A variant under measurement; reports go to
    /// `reports/variant-set-aside-above-<postings>/`.
    #[arg(long, global = true, value_name = "FILE", conflicts_with_all = ["single_pass", "drop_fullest", "set_aside_share"])]
    pub set_aside_from: Option<PathBuf>,
}

/// The larger library the corpus was drawn from, known from its peak store.
#[derive(clap::Args)]
pub struct OtherLibraryOptions {
    /// The peak store of a larger library the corpus was drawn from, which
    /// holds a copy of every corpus file; its library need not be mounted.
    /// `map-library` pairs corpus files with their copies there and
    /// `clusters --from-peaks` finds the corpus recordings' other rips;
    /// then `sweep`, `scan`, `robust` and `memory` search an index of the
    /// corpus and the other library's remaining records (named
    /// `second-library/<path>`), counting those rips as correct. Reports go
    /// to `reports/library-<store directory name>/`.
    #[arg(long, global = true)]
    pub other_peaks_dir: Option<PathBuf>,
    /// With --other-peaks-dir: index only this many of the other library's
    /// records, a seeded random choice, for measuring against the size of
    /// the index. Reports go to `reports/library-<store>/sample-<count>/`;
    /// the map and the clusters are the whole library's.
    #[arg(long, global = true, requires = "other_peaks_dir")]
    pub other_sample: Option<usize>,
    /// With --other-peaks-dir: whether runs load the index of the corpus
    /// and the other library's records, saved in
    /// `indexes/library-<store directory name>.index` (ADR 0014). Runs that
    /// leave files out remove them from it. Not used with --other-sample,
    /// synthetic copies or `memory`.
    #[arg(long, global = true, value_enum, default_value_t = SavedIndexUse::Use)]
    pub saved_index: SavedIndexUse,
    /// With --other-peaks-dir: a peak store whose records are second
    /// records of the other library's files at the same paths, such as
    /// `variant-store --repair-inverted --repaired-only` writes (brief 82).
    /// Each is indexed as its own asset, `second-record/second-library/<path>`;
    /// `sweep` scores it as its file, `shared` by its own name. Reports go
    /// to `second-records/` below the usual directory, and the saved index
    /// is `library-<store>-second-records-<DIR's name>.index`. Its
    /// provenance holds the records' sources, not their peaks: after DIR's
    /// records change, run once with --saved-index rebuild.
    #[arg(long, global = true, requires = "other_peaks_dir")]
    pub second_records: Option<PathBuf>,
    /// With --other-peaks-dir: search this saved index, read by its own
    /// provenance, instead of today's (brief 88: a prune re-created in
    /// memory). No store or saved index is written; reports go to the
    /// usual names, so run it in a scratch `--work` directory.
    #[arg(long, global = true, value_name = "FILE", requires = "other_peaks_dir")]
    pub replay_index: Option<PathBuf>,
    /// Leave the files this list names (index paths, one per line) out of
    /// the index searched, as if pruned from the store (brief 88).
    #[arg(long, global = true, value_name = "FILE")]
    pub replay_leave_out: Option<PathBuf>,
}

/// The matching engine a command measures.
#[derive(Clone, Copy, PartialEq, Eq, ValueEnum)]
pub enum Engine {
    Ladder,
    Invariant,
}

/// Whether runs with --other-peaks-dir use the saved index, as
/// `identify --saved-index`.
#[derive(Clone, Copy, PartialEq, Eq, ValueEnum)]
pub enum SavedIndexUse {
    /// Load it when it was built from what the run would index; otherwise
    /// build the index and save it over the file.
    Use,
    /// Build the index and save it over the file.
    Rebuild,
    /// Build the index in memory only.
    Off,
}

/// The turntable ladder, key-locked rungs at the same tempos, or both (the
/// default, as for `identify`); or the turntable ladder's rung at the
/// original speed alone, no speed searched (session 146's ablation).
#[derive(Clone, Copy, PartialEq, Eq, ValueEnum)]
pub enum Ladder {
    Turntable,
    KeyLock,
    Both,
    Original,
}

impl Ladder {
    pub fn name(self) -> &'static str {
        match self {
            Ladder::Turntable => "turntable",
            Ladder::KeyLock => "key-lock",
            Ladder::Both => "both",
            Ladder::Original => "original",
        }
    }

    pub fn rungs(self, extra: u32) -> Vec<Rung> {
        let turntable = || ladder_with_extra_rungs(extra);
        let key_lock = || key_lock_ladder_with_extra_rungs(extra);
        match self {
            Ladder::Turntable => turntable(),
            Ladder::KeyLock => key_lock(),
            Ladder::Both => turntable().into_iter().chain(key_lock()).collect(),
            Ladder::Original => turntable()
                .into_iter()
                .min_by(|a, b| {
                    (a.speed().0 - 1.0)
                        .abs()
                        .total_cmp(&(b.speed().0 - 1.0).abs())
                })
                .into_iter()
                .collect(),
        }
    }
}

/// A larger index for scale experiments (`padding`).
#[derive(clap::Args)]
pub struct IndexVariant {
    /// Add this many time-reversed, stretched copies of every indexed record
    /// to the index, to measure a larger library.
    #[arg(long, default_value_t = 0)]
    synthetic_copies: usize,
    /// Add the current peak records of a second library to the index, named
    /// `second-library/<path>`, to measure a larger real library: the
    /// library's root directory...
    #[arg(long, requires = "second_peaks_dir")]
    second_library: Option<PathBuf>,
    /// ...and its peak store, as `gunfinger index <root> --peaks-dir`
    /// wrote it.
    #[arg(long, requires = "second_library")]
    second_peaks_dir: Option<PathBuf>,
}

impl IndexVariant {
    /// What to add to the index, with the second library opened.
    pub fn padding(&self) -> Result<Padding, String> {
        if self.synthetic_copies > synthetic::MAX_COPIES {
            return Err(format!(
                "at most {} synthetic copies are distinct",
                synthetic::MAX_COPIES
            ));
        }
        let other = match (&self.second_library, &self.second_peaks_dir) {
            (Some(root), Some(peaks_dir)) => Some(OtherLibrary::open(root, peaks_dir)?),
            _ => None,
        };
        Ok(Padding {
            copies: self.synthetic_copies,
            other,
            saved: None,
            exact: None,
            second_records: None,
            replay: None,
        })
    }

    /// Report name suffix; empty for the unchanged index.
    pub fn suffix(&self) -> String {
        variant_suffix(self.synthetic_copies, self.second_library.is_some())
    }
}

pub fn variant_suffix(synthetic_copies: usize, second_library: bool) -> String {
    let mut suffix = String::new();
    if second_library {
        suffix.push_str("-second-library");
    }
    if synthetic_copies > 0 {
        suffix.push_str(&format!("-copies-{synthetic_copies}"));
    }
    suffix
}

pub const UNCHANGED_INDEX: IndexVariant = IndexVariant {
    synthetic_copies: 0,
    second_library: None,
    second_peaks_dir: None,
};

/// The library, if nothing vanished while it was listed (ADR 0015): an
/// evaluation on a library missing files that are still there would not be
/// repeatable.
pub fn nothing_vanished(library: Library) -> Result<Library, String> {
    match library.vanished.first() {
        None => Ok(library),
        Some(first) => Err(format!(
            "files or folders vanished while it was listed (`{first}`, {} in all); run again when nothing moves files in it",
            library.vanished.len()
        )),
    }
}

// What the options locate: the library, the peak stores, and the
// clusters, verdicts and judgments the evaluations read.
impl Harness {
    pub fn library(&self) -> Result<Library, String> {
        let root = self.paths.corpus.join("library");
        Library::scan(&root)
            .map_err(|error| error.to_string())
            .and_then(nothing_vanished)
            .map_err(|error| format!("cannot read the library at {}: {error}", root.display()))
    }

    pub fn store(&self) -> Result<PeakStore, String> {
        PeakStore::open(&self.paths.peaks_dir).map_err(|error| error.to_string())
    }

    /// The invariant engine's store, which must not be the ladder's.
    pub fn invariant_store(&self) -> Result<PeakStore, String> {
        let dir = &self.paths.invariant_peaks_dir;
        let same = |a: &PathBuf, b: &PathBuf| match (a.canonicalize(), b.canonicalize()) {
            (Ok(a), Ok(b)) => a == b,
            _ => a == b,
        };
        if same(dir, &self.paths.peaks_dir) {
            return Err(format!(
                "{} is the ladder's store; the invariant engine keeps its own",
                dir.display()
            ));
        }
        PeakStore::open(dir).map_err(|error| error.to_string())
    }

    /// The other library's store, which must exist.
    pub fn other_store(&self) -> Result<Option<PeakStore>, String> {
        let Some(dir) = &self.other.other_peaks_dir else {
            return Ok(None);
        };
        if !dir.is_dir() {
            return Err(format!("no peak store at {}", dir.display()));
        }
        PeakStore::open(dir)
            .map(Some)
            .map_err(|error| error.to_string())
    }

    /// The name of the other library's store directory.
    pub fn other_name(&self) -> Option<String> {
        let dir = self.other.other_peaks_dir.as_ref()?;
        let name = dir
            .canonicalize()
            .unwrap_or_else(|_| dir.clone())
            .file_name()?
            .to_string_lossy()
            .into_owned();
        Some(name)
    }

    /// The files a manifest's references may name: the corpus library's
    /// and, with --other-peaks-dir, those the other store holds a current
    /// record of.
    pub fn referable(&self, library: &Library) -> Result<Referable, String> {
        let referable = Referable::corpus(library);
        let Some(store) = self.other_store()? else {
            return Ok(referable);
        };
        let assets = current_sources(&store, available_parallelism())?;
        Ok(referable.with_other(&assets, store.dir()))
    }

    pub fn clusters(&self) -> Result<Clusters, String> {
        Clusters::load(&self.clusters_file())
    }

    /// The corpus clusters, also when another library is given.
    pub fn corpus_clusters(&self) -> Result<Clusters, String> {
        Clusters::load(
            &self
                .paths
                .work
                .join("reports")
                .join("duplicate-clusters.json"),
        )
    }

    pub fn verdicts(&self) -> Result<clusters::Verdicts, String> {
        clusters::Verdicts::load(&self.paths.verdicts)
    }

    pub fn same_titles(&self) -> Result<titles::SameTitles, String> {
        titles::SameTitles::load(&self.paths.same_titles)
    }
}

// Where the harness reads sets and writes reports, which depends on
// the search options and the other library.
impl Harness {
    pub fn sets(&self) -> PathBuf {
        self.paths.corpus.join("sets")
    }

    pub fn reports(&self) -> PathBuf {
        match self.search.engine {
            Engine::Ladder => self.ladder_reports(),
            Engine::Invariant => {
                let reports = self.invariant_reports();
                match self.other_name() {
                    Some(name) => reports.join(format!("library-{name}")),
                    None => reports,
                }
            }
        }
    }

    /// The invariant engine's reports of the library: below the chosen
    /// variant's directory when one is chosen.
    pub fn invariant_reports(&self) -> PathBuf {
        let reports = self.paths.work.join("reports").join("engine-invariant");
        let reports = match &self.search.invariant_variant {
            Some(names) => reports.join(format!("variant-{names}")),
            None => reports,
        };
        let reports = match &self.search.invariant_front_end {
            Some(names) => reports.join(format!("front-end-{names}")),
            None => reports,
        };
        let reports = self.below_invariant_speeds(reports);
        if self.search.ladder_count {
            reports.join("ladder-count")
        } else {
            reports
        }
    }

    /// `dir`, or with --invariant-speeds the range's directory in it.
    fn below_invariant_speeds(&self, dir: PathBuf) -> PathBuf {
        match &self.search.invariant_speeds {
            Some(range) => dir.join(crate::invariant::variant::speeds_directory(range)),
            None => dir,
        }
    }

    /// Whether a ladder option other than the other library itself is
    /// given: one that moves the ladder's reports below the library's
    /// directory, a sample of the other library, or a replayed index.
    pub fn has_search_options(&self) -> bool {
        self.ladder_reports() != self.library_reports()
            || self.other.replay_index.is_some()
            || self.other.replay_leave_out.is_some()
    }

    /// The name a report gives the search: the ladder's, or `invariant`.
    pub fn engine_name(&self, ladder: Ladder) -> &'static str {
        match self.search.engine {
            Engine::Ladder => ladder.name(),
            Engine::Invariant => crate::invariant::in_place::INVARIANT,
        }
    }

    /// Under `--engine invariant`, the invariant engine's records of the
    /// library and, with --other-peaks-dir, of the other library's files
    /// in --invariant-other-peaks-dir: what it searches in place of the
    /// ladder (`invariant::in_place`). `None` for the ladder.
    pub fn invariant_records(&self) -> Result<Option<Records>, String> {
        if self.search.engine == Engine::Ladder {
            return Ok(None);
        }
        let library = self.library()?;
        let store = self.invariant_store()?;
        let Some(ladder_store) = self.other_store()? else {
            return Records::load(&library, &store, None).map(Some);
        };
        let dir = self
            .paths
            .invariant_other_peaks_dir
            .as_ref()
            .ok_or("--engine invariant with --other-peaks-dir needs --invariant-other-peaks-dir, the invariant engine's records of the other library's files (`--invariant-peaks-dir DIR invariant-store --sources-from` the other library's ladder store)")?;
        let other = PeakStore::open(dir).map_err(|error| error.to_string())?;
        let library_of = |store: &PeakStore| store.library().map_err(|error| error.to_string());
        if library_of(&other)? != library_of(&ladder_store)? {
            return Err(format!(
                "{} describes another library than {}",
                dir.display(),
                ladder_store.dir().display()
            ));
        }
        let assets = current_sources(&ladder_store, available_parallelism())?;
        Records::load(
            &library,
            &store,
            Some(OtherRecords {
                store: &other,
                assets: &assets,
            }),
        )
        .map(Some)
    }

    fn ladder_reports(&self) -> PathBuf {
        let mut reports = self.base_reports();
        if self.search.ladder != Ladder::Both {
            reports.push(format!("ladder-{}", self.search.ladder.name()));
        }
        if self.search.extra_rungs > 0 {
            reports.push(format!("extra-rungs-{}", self.search.extra_rungs));
        }
        if let Some(name) = self.search.matching.name() {
            reports.push(format!("variant-{name}"));
        }
        if self.search.verify {
            reports.push("verified");
        }
        if self.search.rarity {
            reports.push("rarity");
        }
        if self.other.second_records.is_some() {
            reports.push("second-records");
        }
        reports
    }

    /// `reports/`, or with another library its own directory there, and a
    /// sample of it a directory below that.
    pub fn base_reports(&self) -> PathBuf {
        let library = self.library_reports();
        match self.other.other_sample {
            Some(count) => library.join(format!("sample-{count}")),
            None => library,
        }
    }

    /// `reports/`, or with another library its own directory there: where
    /// its map and clusters are, whether or not a sample of it is searched.
    pub fn library_reports(&self) -> PathBuf {
        let reports = self.paths.work.join("reports");
        match self.other_name() {
            Some(name) => reports.join(format!("library-{name}")),
            None => reports,
        }
    }

    pub fn baseline(&self, name: &str) -> PathBuf {
        self.paths.work.join("baselines").join(name)
    }

    /// Clusters come from library audio alone, whatever the ladder; with
    /// another library, they are the corpus clusters with the other
    /// library's rips of the corpus recordings (`clusters --from-peaks`).
    pub fn clusters_file(&self) -> PathBuf {
        self.library_reports().join("duplicate-clusters.json")
    }

    pub fn map_file(&self) -> Option<PathBuf> {
        self.other
            .other_peaks_dir
            .as_ref()
            .map(|_| self.library_reports().join("library-map.json"))
    }

    /// Where `seconds` writes: `seconds/`, or with another library its own
    /// directory there, as for reports.
    pub fn seconds_dir(&self) -> PathBuf {
        let dir = match self.search.engine {
            Engine::Ladder => self.paths.work.join("seconds"),
            Engine::Invariant => {
                let dir = self.paths.work.join("seconds").join("engine-invariant");
                let dir = match &self.search.invariant_variant {
                    Some(names) => dir.join(format!("variant-{names}")),
                    None => dir,
                };
                self.below_invariant_speeds(dir)
            }
        };
        match self.other_name() {
            Some(name) => dir.join(format!("library-{name}")),
            None => dir,
        }
    }

    /// Where `gaps` writes, beside `seconds_dir`.
    pub fn gaps_dir(&self) -> PathBuf {
        let dir = self.paths.work.join("gaps");
        match self.other_name() {
            Some(name) => dir.join(format!("library-{name}")),
            None => dir,
        }
    }
}

// What is searched: the ladder and the index.
impl Harness {
    pub fn rungs(&self) -> Vec<Rung> {
        self.search.ladder.rungs(self.search.extra_rungs)
    }

    /// The variant's padding, with the other library's records less the
    /// copies corpus files stand for, and their saved index.
    pub fn padding(&self, variant: &IndexVariant) -> Result<Padding, String> {
        let mut padding = variant.padding()?;
        padding.replay = self.replay()?;
        let (Some(store), Some(map_file)) = (self.other_store()?, self.map_file()) else {
            return Ok(padding);
        };
        if padding.other.is_some() {
            return Err(String::from(
                "--second-library and --other-peaks-dir cannot be combined",
            ));
        }
        let map = LibraryMap::load(&map_file)?;
        let second = OtherLibrary::from_store(store, &map.stood_for())?;
        let second = match self.other.other_sample {
            Some(count) => second.sampled(count, OTHER_SAMPLE_SEED),
            None => second,
        };
        padding.second_records = match &self.other.second_records {
            Some(dir) => Some(SecondRecords::load(dir, &second)?),
            None => None,
        };
        padding.other = Some(second);
        padding.saved = self.saved_index();
        Ok(padding)
    }

    /// The prune re-created in memory, from `--replay-index` and
    /// `--replay-leave-out`.
    fn replay(&self) -> Result<Option<Replay>, String> {
        if self.other.replay_index.is_none() && self.other.replay_leave_out.is_none() {
            return Ok(None);
        }
        Ok(Some(Replay {
            index: self.other.replay_index.clone(),
            left_out: match &self.other.replay_leave_out {
                Some(file) => read_lines(file)?.into_iter().collect(),
                None => BTreeSet::new(),
            },
        }))
    }

    /// Fills in the threshold `--set-aside-from` names.
    pub fn resolve_fixed_cut(&mut self) -> Result<(), String> {
        if let Some(file) = &self.search.set_aside_from {
            self.search.matching.set_aside_above = Some(FixedCut::read(file)?.postings_per_list);
        }
        Ok(())
    }

    /// The saved index of the corpus and the whole other library, unless
    /// the run searches a sample of it or uses none.
    pub fn saved_index(&self) -> Option<SavedIndex> {
        // Under the invariant engine the ladder's index of the other
        // library only lists the assets: it is built in memory, never saved.
        if self.other.other_sample.is_some() || self.search.engine == Engine::Invariant {
            return None;
        }
        let name = self.other_name()?;
        let file = self
            .paths
            .work
            .join("indexes")
            .join(match &self.other.second_records {
                Some(dir) => format!(
                    "library-{name}-second-records-{}.index",
                    dir.file_name()?.to_string_lossy()
                ),
                None => format!("library-{name}.index"),
            });
        match self.other.saved_index {
            SavedIndexUse::Use => Some(SavedIndex::Use(file)),
            SavedIndexUse::Rebuild => Some(SavedIndex::Rebuild(file)),
            SavedIndexUse::Off => None,
        }
    }

    /// With another library, the seed's panel must have been drawn from
    /// the corpus alone: its clusters would put the other library's files
    /// among the held-out recordings.
    pub fn check_panel(&self, seed: u64) -> Result<(), String> {
        let panel = self.paths.panels.join(format!("sweep-seed-{seed}.json"));
        if self.other.other_peaks_dir.is_some() && !panel.exists() {
            return Err(format!(
                "{} does not exist; draw it with `sweep --seed {seed}` without --other-peaks-dir first",
                panel.display()
            ));
        }
        Ok(())
    }
}

/// The draw of `--other-sample`: one subset per size, the same in every run.
pub const OTHER_SAMPLE_SEED: u64 = 2026;

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn the_original_ladder_is_the_default_ladders_rung_at_the_original_speed() {
        let rungs = Ladder::Original.rungs(0);

        assert_eq!(rungs.len(), 1);
        assert!(matches!(rungs[0], Rung::Turntable(_)));
        assert!((rungs[0].speed().0 - 1.0).abs() < 1e-9);
        assert!(Ladder::Both.rungs(0).contains(&rungs[0]));
        assert_eq!(Ladder::Original.name(), "original");
    }
}
