//! The subcommands of `gunfinger-eval`, each in the module of its kind.

mod clusters;
mod evaluation;
mod figures;
mod invariant;
mod invariant_scale;
mod library;
mod listening;
mod mixes;
mod pairs;
mod recall;
mod saved_reports;
mod shared;
mod sweep;

use clap::Subcommand;
use gunfinger_core::invariant::probe;

use crate::harness::{Engine, Harness, Ladder};
use crate::invariant::search_profile;
use crate::stereo::FrontEnd;

#[derive(Subcommand)]
pub enum Command {
    /// Check every set manifest against the library; with --other-peaks-dir,
    /// `second-library/<path>` references against the other store.
    Validate(library::ValidateArgs),
    /// Measure hash survival against residual speed error.
    Survival(library::SurvivalArgs),
    /// Estimate what pairs and triplets of peaks cost (postings, lookups)
    /// and keep (hashes at the true alignment) on the robustness excerpts.
    HashCost(library::HashCostArgs),
    /// Pair each corpus file with its copies in the store of
    /// --other-peaks-dir: files with an identical peak record.
    MapLibrary,
    /// Find duplicate clusters by matching the library against itself.
    Clusters(clusters::ClustersArgs),
    /// List recordings that share material (remixes, VIPs, samples) by
    /// matching the library against itself.
    Related,
    /// Step through the listening pack by ear: each item without a verdict
    /// in --verdicts shows its sheet in short and plays its clips with
    /// ffplay; `s` or `d` appends the `same` or `different` line the sheet
    /// shows. At the end it prints the `clusters --reuse-pairs` command that
    /// applies the new verdicts.
    PairReview(listening::PairReviewArgs),
    /// Serve the listening page (ADR 0016) on 127.0.0.1 and open it in the
    /// default browser, to answer the questions of the question
    /// files by ear, one key per answer. Answers go to the answer log and,
    /// for pairs, `same` and `different` to --verdicts.
    Audition(listening::AuditionArgs),
    /// Write a question file for `audition` from evidence: the listening
    /// pack, release folders, or a report's detections.
    Questions(listening::QuestionsArgs),
    /// Search each pair's first file against its second alone, on several
    /// ladders and at the fitted speed, and list every alignment: why two
    /// rips cover less of each other than the clustering rule needs.
    Pair(pairs::PairArgs),
    /// List the other library's files whose start or end lines up with a
    /// recording other than the rest of the file, with every part of each
    /// (`docs/research/2026-10-27-files-holding-several-recordings.md`):
    /// files that may hold more than one recording, for the ear. Needs
    /// --other-peaks-dir; the other library's ignore file is read when its
    /// root can be reached.
    Parts(pairs::PartsArgs),
    /// Search queries cut from a passage two different recordings share
    /// (alone, looped, with the played file's own material before or
    /// after it, through a weak rip, under a blend, a short break
    /// repeated), with the played recording in the index and left out,
    /// and measure every detection with the peak verifier (queries of one
    /// channel only: not with --front-end power-sum-queries). With
    /// --other-peaks-dir every index holds that library too.
    Shared(shared::SharedArgs),
    /// Rendered mixes of shared material (session 21): for each seed, one
    /// mix per played file of a plan, playing it whole among drawn tracks, searched with the
    /// played recording indexed, left out and (where another rip is
    /// indexed) with the played file alone left out; and the plan's other
    /// audio searched with everything indexed. Every detection carries
    /// the verifier's share, the file's own material on each side, and,
    /// when confident, the strongest other indexed file holding its
    /// passage. The report is `<plan file stem>.json`.
    SharedMixes(shared::SharedMixesArgs),
    /// The library's map of shared passages (`shared-mixes`'s holder
    /// lookup) for a list of files and spans: each searched against the
    /// index without the files its lookup names, listing every file found
    /// with 30 hits or more. The report is `holders-<file stem>.json`.
    Holders(shared::HoldersArgs),
    /// Which files hold a passage of one file, such as a break (session
    /// 74, a measurement): each query's span of stored peaks searched on
    /// the turntable ladder against the whole index, with every posting
    /// list and with the fullest 1% set aside, each file listed once at
    /// its strongest detection of 20 hits or more, the query's own
    /// cluster apart.
    BreakSearch(shared::BreakSearchArgs),
    /// How identifiable shared material is (proposal 5's diagnostic): for
    /// each direction of one half of a shared-material panel, how closely the related file and the played
    /// recording's other rips reproduce the shared passage, in pair hashes,
    /// peaks and audio (searched against each file alone). The report is
    /// `identifiability-<half>.json`.
    Identifiability(shared::IdentifiabilityArgs),
    /// The diagnostic version verifier (sessions 24 and 26): for each play
    /// of a list, each segment's line measured from the reference's own
    /// hits, the reference rendered along it and compared with the mix in
    /// 2 s patches (supported, contradicted or unobservable; distinctive
    /// or held by a sibling), with three summaries per play. Decides
    /// nothing.
    Versions(shared::VersionsArgs),
    /// With --other-peaks-dir: draw the recall panel for a seed from the
    /// other library's records outside the corpus recordings' clusters
    /// (kept in `panels/recall-seed-<seed>.json`), render its development
    /// half's excerpts from that library's audio, and search them.
    Recall(recall::RecallArgs),
    /// Run the seeded speed sweep.
    Sweep(sweep::SweepArgs),
    /// Search a set's audio and score it against its manifest.
    Scan(evaluation::ScanArgs),
    /// Report the confidence margin from the sweep and development reports.
    Calibrate(evaluation::CalibrateArgs),
    /// Measure recall and wrong answers on the sweep's excerpts under
    /// transformations: EQ, noise, codecs, blends, speech, skips, pitch rides,
    /// speeds outside the ladder and key lock.
    Robust(evaluation::RobustArgs),
    /// How wide a seeded sample of library files is: each decoded whole as
    /// two channels, the side's energy against the mid's, how the channels
    /// correlate and the census's class (report
    /// `stereo-width-seed-<seed>.json`). With --other, a sample of the
    /// other library by kind of source (`stereo-width-other-seed-<seed>.json`);
    /// with --files, every MP3 under a folder.
    StereoWidth(library::StereoWidthArgs),
    /// Build a store of the library's files under `--front-end`'s profile
    /// (downmix or power-sum), some decoded from replacement files, for
    /// the front-end variant's experiments; never the library's store.
    VariantStore(library::VariantStoreArgs),
    /// Search audio files against the index with a second record of some
    /// of the other library's files (--second-records; brief 82), and
    /// report every play per record and at the file, where of a file's
    /// two records only the stronger play is kept and hits are never
    /// added. The report is `second-records-<name>-<records>.json`.
    SecondRecords(evaluation::SecondRecordsArgs),
    /// Render seeded mixes of library tracks with exact truth (speeds,
    /// bass swaps, crossfades, cuts, plays of 20-60 s, a returning track,
    /// held-out tracks), search them and score them against the truth.
    /// With --other-peaks-dir the index also holds the other library, less
    /// the held-out clusters' files there.
    Mixes(mixes::MixesArgs),
    /// Search mixes made elsewhere, such as a public dataset's generated
    /// mixes, with the index of the whole library, and score them against
    /// the truth file as generated mixes are scored (brief 97).
    ExternalMixes(mixes::ExternalMixesArgs),
    /// Search small generated mixes under transformations sampled within
    /// fixed realistic bounds (speed, a pitch ride, a bass kill, a blend,
    /// a channel fault), and minimize each true play lost, gap of 30 s or
    /// more in a found one, or wrong answer made to the fewest and
    /// smallest transformations that keep it
    /// (brief 68). Writes the report and one recipe per failure under
    /// --out; each render is deleted once searched.
    Counterexamples(mixes::CounterexamplesArgs),
    /// Generated mixes in which recordings left out of the index recur
    /// with different partners, cue points, bass swaps and speeds: their
    /// unidentified spans (or the whole mixes) indexed in memory and
    /// searched against each other within explicit relative-speed
    /// ranges, links reported pairwise and scored against the
    /// construction (brief 69). Writes `passages-seed-<seed>.json` under
    /// --out.
    Passages(mixes::PassagesArgs),
    /// Slide brief plays of indexed tracks across the 10 s window grid in
    /// 1 s steps, at several lengths and source positions, and compare
    /// the frozen rule with minimum aligned spans.
    Grid(mixes::GridArgs),
    /// Score saved `mixes`, `shared-mixes` or `scan` reports second by
    /// second (Sonnleitner et al. 2016, section 5): seconds labelled
    /// correctly, possibly or wrongly, or not at all, while an indexed
    /// track plays, and silence while none does (specificity); and where
    /// each identified track's labels start and end. Searches nothing and leaves the reports and
    /// their scores as they are. The scores go to `seconds/` (with another
    /// library, `seconds/library-<store directory name>/`)
    Seconds(saved_reports::SecondsArgs),
    /// Score saved `mixes` and `grid` reports again from their saved
    /// detections with today's scorer, which gives a play the highest
    /// level among its matching detections (session 77). Searches
    /// nothing; each rescored report is written beside its saved one as
    /// `<stem>-rescored.json`, never over it, and what changed is printed.
    Rescore(saved_reports::RescoreArgs),
    /// Build the family key from stored relations (duplicate clusters, the
    /// library map, the verdicts by ear, the same-title judgments and the
    /// shared-material panels' families) and
    /// score saved `sweep`, `recall` or `mixes` reports by family: the
    /// distinct recording, title and relation families beside the item
    /// counts, recall and wrong answers weighted by item and by family,
    /// with 95% intervals from resampling whole families (whole mixes for
    /// `mixes`). Searches nothing (session 87).
    Families(saved_reports::FamiliesArgs),
    /// List the gaps of saved `mixes`, `shared-mixes` or `scan` reports:
    /// the stretches no segment of a confident play covers, at each minimum
    /// length, with how many tracks each holds by its length over the
    /// median interval between the found entries (method 1), against the
    /// truth: the left-out, held-out or absent tracks each gap holds
    /// (`docs/research/2026-10-21-gap-measures.md`). Searches nothing. The
    /// listings go to `gaps/` (with another library,
    /// `gaps/library-<store directory name>/`); the summary counts every
    /// gap of every report given.
    Gaps(saved_reports::GapsArgs),
    /// Counting the tracks in a gap by matching the gap against itself:
    /// each listed gap of saved `mixes` or `scan` reports (as `gaps` lists
    /// them, at one minimum length) is decoded, its pair hashes matched
    /// with its own at speed 1.0, and the stretches joined by repeats
    /// counted as blocks, at several thresholds, beside the truth, method
    /// 1's estimate and the estimate `identify` prints (`tracks`, ADR 0024,
    /// from the gaps and intervals at this minimum length). The listing
    /// goes to
    /// `gaps/self-match-<report stem>.json` (with another library, under
    /// `gaps/library-<store directory name>/`).
    SelfMatch(saved_reports::SelfMatchArgs),
    /// Attribute where a set's identified plays lose evidence: hits per
    /// window against the reference hashes heard, on the rung, at the
    /// fitted and the best local speed, beside a clean render of the same
    /// stretch. For the development set only.
    Loss(evaluation::LossArgs),
    /// Save the reports of the standard evaluation (sweep, development scan
    /// and leave-outs) as a named baseline under `work/baselines/`, with
    /// `provenance.json` beside them: the build, the peak stores'
    /// revisions, the digests of the clusters, pair verdicts, same-title
    /// judgments and panels, the profile and the matcher's settings, which
    /// `regress` compares. Save it with the build that wrote the reports.
    Baseline(evaluation::BaselineArgs),
    /// Measure resident memory after loading the peak records, building the
    /// index and searching a set's audio, the way `identify` does; with
    /// `--synthetic-copies`, on the scale proxy. Run under
    /// `/usr/bin/time -l` (macOS) or `/usr/bin/time -v` (Linux) for the
    /// kernel's peak.
    Memory(evaluation::MemoryArgs),
    /// Count each indexed record's postings in the fullest posting lists,
    /// the lists `--skip-fullest` sets aside when looking for candidates.
    Fullest(library::FullestArgs),
    /// Derive the number of postings per list above which a list is set
    /// aside, from the whole index the run would search, and write it
    /// beside the saved index (brief 88; a variant under measurement), or
    /// with `--after` keep an earlier one unless the index has grown past
    /// its limit.
    SetAsideThreshold(library::SetAsideThresholdArgs),
    /// Rerun the standard evaluation and report what changed against a
    /// saved baseline: reports that are identical, changed, or
    /// incomparable (other queries, another scan or leave-out, or other
    /// inputs in the baseline's provenance). It returns success either way
    /// unless --strict is given.
    Regress(evaluation::RegressArgs),
    /// Bring the invariant engine's store (--invariant-peaks-dir, ADR
    /// 0026) up to date with the event points of every library file, or
    /// of the files a ladder store holds records of (--sources-from).
    InvariantStore(invariant::InvariantStoreArgs),
    /// The invariant engine's index of its store: postings and bytes per
    /// second of audio, how full the buckets are, and each octave's share
    /// of the event points and triplets (`index-stats.json`).
    InvariantStats,
    /// Event points per second of a sample of library files for several
    /// tile widths: what the invariant engine's tile is calibrated by.
    EventDensity(invariant::EventDensityArgs),
    /// The invariant engine's event points and hashes without a search
    /// (experiment 0299): lossless excerpts played on a turntable and
    /// under key lock, with the share of reference event points found
    /// again and of query hashes that meet their reference at the true
    /// alignment.
    EventSurvival(invariant::EventSurvivalArgs),
    /// Seconds per query of the engine --engine names: excerpts of the
    /// sweep's panel searched one at a time on one thread.
    QueryCost(invariant::QueryCostArgs),
    /// The invariant engine at the scale of a larger collection: its index
    /// of the corpus and the collection, the sweep, a set's scan and the
    /// cost of a query, beside the ladder's NAS-scale runs (session 92).
    InvariantNas(invariant_scale::InvariantNasArgs),
    /// Data for the website's figures (brief 147), written from the
    /// engines' own analyses and searches of public audio.
    FigureData(figures::FigureDataArgs),
}

/// The commands that take --other-peaks-dir, by `Command::name`.
const OTHER_LIBRARY_COMMANDS: [&str; 32] = [
    "validate",
    "second-records",
    "map-library",
    "clusters --from-peaks",
    "sweep",
    "grid",
    "scan",
    "calibrate",
    "robust",
    "mixes",
    "counterexamples",
    "stereo-width",
    "baseline",
    "regress",
    "memory",
    "fullest",
    "set-aside-threshold",
    "pair",
    "parts",
    "pair-review",
    "recall",
    "shared",
    "shared-mixes",
    "holders",
    "break-search",
    "identifiability",
    "versions",
    "seconds",
    "rescore",
    "families",
    "gaps",
    "self-match",
];

/// The commands that analyse audio by `--front-end` (`stereo::FrontEnd`).
const FRONT_END_COMMANDS: [&str; 6] = [
    "robust",
    "scan",
    "mixes",
    "recall",
    "shared",
    "variant-store",
];

/// The commands that measure the hits' rarity with --rarity.
const RARITY_COMMANDS: [&str; 2] = ["shared", "recall"];

/// The commands whose index takes --second-records.
const SECOND_RECORDS_COMMANDS: [&str; 3] = ["second-records", "sweep", "shared"];

/// The commands that search with `--gap-rungs` or `--gap-key-lock`
/// (`gap_search`), or read the reports such searches wrote.
const GAP_SEARCH_COMMANDS: [&str; 8] = [
    "sweep",
    "scan",
    "robust",
    "mixes",
    "recall",
    "calibrate",
    "baseline",
    "regress",
];

/// The commands that run the invariant engine under `--engine invariant`
/// (ADR 0026; `seconds` and `rescore` read the reports it wrote). The engine's own
/// commands (`invariant-store`, `invariant-stats`, `event-density`,
/// `event-survival`, `invariant-nas`) take no
/// engine.
const ENGINE_COMMANDS: [&str; 11] = [
    "sweep",
    "grid",
    "scan",
    "query-cost",
    "calibrate",
    "robust",
    "mixes",
    "external-mixes",
    "seconds",
    "rescore",
    "shared",
];

/// The commands whose searches name their query in `--chain-windows`'s
/// lines (`chain_windows::labelled`), the label `--stretches` and
/// `--search-work` read too.
const CHAIN_COMMANDS: [&str; 7] = [
    "sweep",
    "grid",
    "scan",
    "robust",
    "mixes",
    "external-mixes",
    "shared",
];

/// The commands that take --invariant-variant without --engine invariant.
const VARIANT_COMMANDS: [&str; 3] = ["invariant-stats", "invariant-nas", "invariant-store"];

/// The commands that take --other-peaks-dir with `--engine invariant`:
/// the invariant engine has records of a few of its files only.
const ENGINE_OTHER_LIBRARY_COMMANDS: [&str; 1] = ["shared"];

/// The commands that take --other-sample.
const OTHER_SAMPLE_COMMANDS: [&str; 7] = [
    "sweep",
    "grid",
    "scan",
    "calibrate",
    "baseline",
    "regress",
    "memory",
];

impl Command {
    /// The command's name on the command line, with `clusters --from-peaks`
    /// told apart from `clusters`: only the first takes another library.
    fn name(&self) -> &'static str {
        match self {
            Command::Validate(_) => "validate",
            Command::Survival(_) => "survival",
            Command::HashCost(_) => "hash-cost",
            Command::MapLibrary => "map-library",
            Command::Clusters(args) if args.from_peaks => "clusters --from-peaks",
            Command::Clusters(_) => "clusters",
            Command::Related => "related",
            Command::PairReview(_) => "pair-review",
            Command::Audition(_) => "audition",
            Command::Questions(_) => "questions",
            Command::Pair(_) => "pair",
            Command::Parts(_) => "parts",
            Command::Shared(_) => "shared",
            Command::SharedMixes(_) => "shared-mixes",
            Command::Holders(_) => "holders",
            Command::BreakSearch(_) => "break-search",
            Command::Identifiability(_) => "identifiability",
            Command::Versions(_) => "versions",
            Command::Recall(_) => "recall",
            Command::Sweep(_) => "sweep",
            Command::Scan(_) => "scan",
            Command::Calibrate(_) => "calibrate",
            Command::Robust(_) => "robust",
            Command::StereoWidth(_) => "stereo-width",
            Command::VariantStore(_) => "variant-store",
            Command::SecondRecords(_) => "second-records",
            Command::Mixes(_) => "mixes",
            Command::ExternalMixes(_) => "external-mixes",
            Command::Counterexamples(_) => "counterexamples",
            Command::Passages(_) => "passages",
            Command::Grid(_) => "grid",
            Command::Seconds(_) => "seconds",
            Command::Rescore(_) => "rescore",
            Command::Families(_) => "families",
            Command::Gaps(_) => "gaps",
            Command::SelfMatch(_) => "self-match",
            Command::Loss(_) => "loss",
            Command::Baseline(_) => "baseline",
            Command::Memory(_) => "memory",
            Command::Fullest(_) => "fullest",
            Command::SetAsideThreshold(_) => "set-aside-threshold",
            Command::Regress(_) => "regress",
            Command::InvariantStore(_) => "invariant-store",
            Command::InvariantStats => "invariant-stats",
            Command::EventDensity(_) => "event-density",
            Command::EventSurvival(_) => "event-survival",
            Command::QueryCost(_) => "query-cost",
            Command::InvariantNas(_) => "invariant-nas",
            Command::FigureData(_) => "figure-data",
        }
    }
}

/// Fails when --other-peaks-dir or --other-sample, which are global, is
/// given to a command that does not take it.
fn check_global_options(harness: &Harness, command: &Command) -> Result<(), String> {
    let name = command.name();
    let invariant = harness.search.engine == Engine::Invariant;
    if harness.search.invariant_variant.is_some()
        && !(invariant || VARIANT_COMMANDS.contains(&name))
    {
        return Err(format!(
            "--invariant-variant needs --engine invariant, or one of {}",
            listed(&VARIANT_COMMANDS)
        ));
    }
    if harness.search.invariant_rule.is_some() && !(invariant || name == "invariant-nas") {
        return Err(String::from(
            "--invariant-rule needs --engine invariant, or invariant-nas",
        ));
    }
    if harness.search.invariant_speeds.is_some() && !(invariant || name == "invariant-nas") {
        return Err(String::from(
            "--invariant-speeds needs --engine invariant, or invariant-nas",
        ));
    }
    if harness.search.ladder_count
        && !(LADDER_COUNT_COMMANDS.contains(&name) && invariant || name == "invariant-nas")
    {
        return Err(format!(
            "--ladder-count needs --engine invariant with {}, or invariant-nas",
            listed(&LADDER_COUNT_COMMANDS)
        ));
    }
    if harness.search.chain_windows.is_some() {
        let labelled = match command {
            Command::InvariantNas(args) => matches!(
                args.run,
                invariant_scale::Run::Sweep { .. }
                    | invariant_scale::Run::Scan { .. }
                    | invariant_scale::Run::Panel {
                        ladder_index: None,
                        ..
                    }
            ),
            _ => invariant && CHAIN_COMMANDS.contains(&name),
        };
        if !labelled {
            return Err(format!(
                "--chain-windows needs --engine invariant with {}, or invariant-nas sweep, scan or panel without --ladder-index",
                listed(&CHAIN_COMMANDS)
            ));
        }
    }
    if let Command::Shared(args) = command {
        let lined =
            harness.search.ladder_second_grid.is_some() || harness.search.break_lines.is_some();
        if lined && args.only_index.is_none() {
            return Err(String::from(
                "shared with --ladder-second-grid or --break-lines needs --only-index: their lines name the render, not the index",
            ));
        }
    }
    if harness.search.break_lines.is_some() {
        let lined = match command {
            Command::InvariantNas(args) => matches!(
                args.run,
                invariant_scale::Run::Scan { .. }
                    | invariant_scale::Run::Panel {
                        ladder_index: None,
                        ..
                    }
            ),
            _ => invariant && (name == "mixes" || name == "grid" || name == "shared"),
        };
        if !lined {
            return Err(String::from(
                "--break-lines needs invariant-nas scan, panel without --ladder-index, or --engine invariant with mixes, grid or shared",
            ));
        }
        if harness.search.stretches.is_some() || harness.search.search_work.is_some() {
            return Err(String::from(
                "--break-lines searches every window: give neither --stretches nor --search-work",
            ));
        }
    }
    if harness.search.ladder_lines.is_some() || harness.search.ladder_evidence.is_some() {
        let lined = match command {
            Command::InvariantNas(args) => matches!(
                args.run,
                invariant_scale::Run::Panel {
                    ladder_index: Some(_),
                    ..
                }
            ),
            Command::Scan(_) | Command::ExternalMixes(_) => !invariant,
            Command::Shared(args) => !invariant && !args.harmonic,
            _ => false,
        };
        if !lined || !harness.search.matching.gap_search().is_off() {
            return Err(String::from(
                "--ladder-lines and --ladder-evidence need invariant-nas panel with --ladder-index, or the ladder's scan, external-mixes or shared without --harmonic, and no search over the gaps",
            ));
        }
        if harness.search.ladder_evidence.is_some()
            && (harness.search.ladder_second_grid.is_some() || harness.search.scan_lead.is_some())
        {
            return Err(String::from(
                "--ladder-evidence searches both grids itself: give neither --ladder-second-grid nor --scan-lead",
            ));
        }
        if harness.search.ladder_evidence.is_some() && harness.search.matching.name().is_some() {
            return Err(String::from(
                "--ladder-evidence rebuilds the default matcher's second pass: give no matching option",
            ));
        }
        if harness.search.ladder_evidence.is_some()
            && harness.search.ladder_evidence == harness.search.ladder_lines
        {
            return Err(String::from(
                "--ladder-lines and --ladder-evidence write two files: give them different paths",
            ));
        }
    }
    if harness.search.ladder_second_grid.is_some() {
        let ladder_panel = matches!(
            command,
            Command::InvariantNas(args) if matches!(
                args.run,
                invariant_scale::Run::Panel {
                    ladder_index: Some(_),
                    ..
                } | invariant_scale::Run::Pieces {
                    ladder_index: Some(_),
                    ..
                }
            )
        );
        let ladder_shared = matches!(command, Command::Shared(_) | Command::Grid(_))
            && !invariant
            && harness.search.matching.front_end == FrontEnd::Downmix;
        if !ladder_panel && !ladder_shared {
            return Err(String::from(
                "--ladder-second-grid needs invariant-nas panel or pieces with --ladder-index, or shared or grid with the ladder and the downmix front end",
            ));
        }
        if harness.search.ladder_lines == harness.search.ladder_second_grid {
            return Err(String::from(
                "--ladder-lines and --ladder-second-grid write two files: give them different paths",
            ));
        }
    }
    if harness.search.scan_lead.is_some()
        && (!matches!(command, Command::Scan(_))
            || invariant
            || harness.search.verify
            || harness.search.ladder_lines.is_some())
    {
        return Err(String::from(
            "--scan-lead needs scan with the ladder, without --verify and without --ladder-lines (the lines' query times would include the leading silence)",
        ));
    }
    if harness.search.pool_breaks {
        let pooling = match command {
            Command::InvariantNas(args) => matches!(
                args.run,
                invariant_scale::Run::Scan { .. }
                    | invariant_scale::Run::Panel {
                        ladder_index: None,
                        ..
                    }
            ),
            Command::Robust(_) => invariant,
            _ => false,
        };
        if !pooling {
            return Err(String::from(
                "--pool-breaks needs invariant-nas scan, panel without --ladder-index, or robust with --engine invariant",
            ));
        }
        if harness.search.invariant_rule.is_none() {
            return Err(String::from(
                "--pool-breaks leaves out the spans of confident detections: give --invariant-rule, such as a58-or-t3-44",
            ));
        }
        if harness.search.stretches.is_some() || harness.search.search_work.is_some() {
            return Err(String::from(
                "--pool-breaks searches every window: give neither --stretches nor --search-work",
            ));
        }
    }
    if harness.search.matching.window_rule.is_some() && WITHOUT_OVERLAPPING.contains(&name) {
        return Err(format!(
            "--window-rule is not recorded by {}",
            listed(&WITHOUT_OVERLAPPING)
        ));
    }
    // The searches that go through `stretches::search_traced`: the panel's
    // search (`invariant-nas panel`) does not, so it takes neither flag.
    let restrictable = match command {
        Command::InvariantNas(args) => matches!(
            args.run,
            invariant_scale::Run::Sweep { .. } | invariant_scale::Run::Scan { .. }
        ),
        _ => invariant && CHAIN_COMMANDS.contains(&name),
    };
    for (given, flag) in [
        (harness.search.stretches.is_some(), "--stretches"),
        (harness.search.search_work.is_some(), "--search-work"),
    ] {
        if given && !restrictable {
            return Err(format!(
                "{flag} needs --engine invariant with {}, or invariant-nas sweep or scan",
                listed(&CHAIN_COMMANDS)
            ));
        }
    }
    if harness.search.positions {
        let placed = match command {
            Command::InvariantNas(args) => matches!(
                args.run,
                invariant_scale::Run::Sweep { .. } | invariant_scale::Run::Scan { .. }
            ),
            _ => POSITIONS_COMMANDS.contains(&name),
        };
        if !placed {
            return Err(format!(
                "--positions needs {}, or invariant-nas sweep or scan",
                listed(&POSITIONS_COMMANDS)
            ));
        }
    }
    if harness.search.engine == Engine::Invariant {
        if !ENGINE_COMMANDS.contains(&name) {
            return Err(format!(
                "this command does not take --engine; {} do",
                listed(&ENGINE_COMMANDS)
            ));
        }
        let other_library = harness.other.other_peaks_dir.is_some();
        if harness.has_search_options()
            || (other_library && !ENGINE_OTHER_LIBRARY_COMMANDS.contains(&name))
        {
            return Err(format!(
                "--engine invariant takes none of the ladder's options (--ladder, --extra-rungs, a matching variant, --verify, --rarity, a sample or replay of the other library), and another library only with {}",
                listed(&ENGINE_OTHER_LIBRARY_COMMANDS)
            ));
        }
    }
    if harness.other.other_sample.is_some() && !OTHER_SAMPLE_COMMANDS.contains(&name) {
        return Err(format!(
            "this command does not take --other-sample; {} do",
            listed(&OTHER_SAMPLE_COMMANDS)
        ));
    }
    let front_end = harness.search.matching.front_end;
    if front_end != FrontEnd::Downmix && !FRONT_END_COMMANDS.contains(&name) {
        return Err(format!(
            "this command does not take --front-end; {} do",
            listed(&FRONT_END_COMMANDS)
        ));
    }
    if front_end == FrontEnd::PowerSum && harness.other.other_peaks_dir.is_some() {
        return Err(String::from(
            "the other library's records are the downmix's: --front-end power-sum takes no --other-peaks-dir (power-sum-queries does)",
        ));
    }
    if front_end != FrontEnd::Downmix && harness.search.verify {
        return Err(String::from(
            "the peak verifier analyses one channel: --verify takes the downmix front end only",
        ));
    }
    if harness.search.rarity && !RARITY_COMMANDS.contains(&name) {
        return Err(format!(
            "this command does not take --rarity; {} do",
            listed(&RARITY_COMMANDS)
        ));
    }
    if harness.search.rarity && harness.search.matching.name().is_some() {
        return Err(String::from(
            "--rarity counts hits as the default second pass counts them: it takes no matching variant",
        ));
    }
    if harness.other.second_records.is_some() && !SECOND_RECORDS_COMMANDS.contains(&name) {
        return Err(format!(
            "this command does not take --second-records; {} do",
            listed(&SECOND_RECORDS_COMMANDS)
        ));
    }
    let gap_search = harness.search.matching.gap_search();
    if !gap_search.is_off() && !GAP_SEARCH_COMMANDS.contains(&name) {
        return Err(format!(
            "this command does not take --gap-rungs or --gap-key-lock; {} do",
            listed(&GAP_SEARCH_COMMANDS)
        ));
    }
    if gap_search.key_lock && harness.search.ladder != Ladder::Turntable {
        return Err(String::from(
            "--gap-key-lock searches key lock over the gaps of the turntable ladder: give --ladder turntable",
        ));
    }
    if harness.other.other_peaks_dir.is_some() && !OTHER_LIBRARY_COMMANDS.contains(&name) {
        return Err(format!(
            "this command does not take --other-peaks-dir; {} do",
            listed(&OTHER_LIBRARY_COMMANDS)
        ));
    }
    Ok(())
}

/// Makes the invariant variant and rule the options name this process's
/// (`invariant::variant`); without them nothing is chosen. Detections are
/// levelled where `levels_invariant_detections` says so.
fn choose_invariant_variant(harness: &Harness, command: &Command) -> Result<(), String> {
    let levels = if levels_invariant_detections(harness, command) {
        crate::invariant::variant::Levels::Detections
    } else {
        crate::invariant::variant::Levels::Nothing
    };
    let profile = match &harness.search.invariant_variant {
        Some(names) => Some(crate::invariant::variant::profile_of(names)?),
        None => None,
    };
    let rule = match &harness.search.invariant_rule {
        Some(text) => Some(crate::invariant::variant::given_rule(text)?),
        None => None,
    };
    if let Some(text) = &harness.search.invariant_speeds {
        crate::invariant::variant::choose_speeds(crate::invariant::variant::speeds(text)?)?;
    }
    crate::invariant::variant::choose(profile, rule, levels)
}

/// Whether the command levels the invariant engine's detections: under
/// `--engine invariant` (not `query-cost`, which times searches), and
/// `invariant-nas` when it sweeps, scans or searches a panel with its own
/// engine (not `--render-only`).
fn levels_invariant_detections(harness: &Harness, command: &Command) -> bool {
    match command {
        Command::InvariantNas(args) => matches!(
            args.run,
            invariant_scale::Run::Sweep { .. }
                | invariant_scale::Run::Scan { .. }
                | invariant_scale::Run::Panel {
                    ladder_index: None,
                    render_only: false,
                    ..
                }
        ),
        _ => harness.search.engine == Engine::Invariant && command.name() != "query-cost",
    }
}

/// The commands that take --invariant-front-end without --engine
/// invariant (brief 121; `invariant-nas` from briefs 121 and 123, so that
/// a store of the collection under another front end can be read).
const INVARIANT_FRONT_END_COMMANDS: [&str; 4] = [
    "invariant-stats",
    "invariant-store",
    "event-density",
    "invariant-nas",
];

/// With --invariant-front-end, makes the front end it names the one this
/// process's invariant commands use (`invariant::front_end`). A command
/// that levels detections (`levels_invariant_detections`: under
/// `--engine invariant` other than `query-cost`, and `invariant-nas` when it
/// levels) needs --invariant-rule, since a front end has no rule of its own.
fn choose_front_end(harness: &Harness, command: &Command) -> Result<(), String> {
    let Some(names) = &harness.search.invariant_front_end else {
        return Ok(());
    };
    let invariant = harness.search.engine == Engine::Invariant;
    if !(invariant || INVARIANT_FRONT_END_COMMANDS.contains(&command.name())) {
        return Err(format!(
            "--invariant-front-end needs --engine invariant, or one of {}",
            listed(&INVARIANT_FRONT_END_COMMANDS)
        ));
    }
    if levels_invariant_detections(harness, command) && harness.search.invariant_rule.is_none() {
        return Err(String::from(
            "a front end has no rule of its own: give --invariant-rule",
        ));
    }
    crate::invariant::front_end::choose(names)?;
    crate::invariant::front_end::check(&crate::invariant::variant::profile())
}

/// The commands that read the invariant engine's stored event points
/// without --engine invariant.
const REFINED_RECORDS_COMMANDS: [&str; 2] = ["invariant-stats", "invariant-nas"];

/// With --invariant-refined-records, makes the commands read the chosen
/// profile's event points from its refined twin's records (brief 123).
/// Commands that write records or analyse audio alone refuse it.
fn choose_refined_records(harness: &Harness, command: &Command) -> Result<(), String> {
    if !harness.search.invariant_refined_records {
        return Ok(());
    }
    let reads = harness.search.engine == Engine::Invariant
        || REFINED_RECORDS_COMMANDS.contains(&command.name());
    if !reads || command.name() == "invariant-store" {
        return Err(format!(
            "--invariant-refined-records needs --engine invariant, or one of {}",
            listed(&REFINED_RECORDS_COMMANDS)
        ));
    }
    crate::invariant::front_end::choose_refined_records(&crate::invariant::variant::profile())
}

/// Commands whose reports keep the first grid's counts without the window
/// rule's, so that a later reading (calibrate, recall's misses) would level
/// them by the fitted rule: they refuse `--window-rule`.
const WITHOUT_OVERLAPPING: [&str; 6] = [
    "recall",
    "sweep",
    "calibrate",
    "robust",
    "baseline",
    "regress",
];

/// `a, b and c`.
fn listed(names: &[&str]) -> String {
    match names.split_last() {
        Some((last, [])) => (*last).to_owned(),
        Some((last, rest)) => format!("{} and {last}", rest.join(", ")),
        None => String::new(),
    }
}

/// The commands whose invariant detections `--ladder-count` counts the
/// ladder's pairs at (brief 107); `invariant-nas` counts them too.
const LADDER_COUNT_COMMANDS: [&str; 5] = ["sweep", "scan", "mixes", "external-mixes", "robust"];

/// The commands whose reports `--positions` adds detections' places to
/// (brief 110), for either engine; `invariant-nas` sweep and scan too.
const POSITIONS_COMMANDS: [&str; 2] = ["sweep", "scan"];

/// With --ladder-count, makes the ladder's records of the library's files
/// the ones this process counts pairs from; `invariant-nas` adds the
/// collection's itself.
fn choose_ladder_count(harness: &Harness, command: &Command) -> Result<(), String> {
    if !harness.search.ladder_count || command.name() == "invariant-nas" {
        return Ok(());
    }
    crate::invariant::ladder_count::choose(crate::invariant::ladder_count::LadderPeaks::of(
        &harness.library()?,
        crate::invariant::existing_store(&harness.paths.peaks_dir)?,
    ))
}

pub fn run(harness: &Harness, jobs: usize, command: Command) -> Result<(), String> {
    use crate::storage::{GIB, require};
    check_global_options(harness, &command)?;
    match &command {
        Command::VariantStore(args) => require(&args.out, 5 * GIB)?,
        Command::InvariantStore(args) if !args.list => {
            require(&harness.paths.invariant_peaks_dir, 5 * GIB)?;
        }
        Command::Counterexamples(args) => require(&args.out, GIB)?,
        Command::Passages(args) => require(&args.out, GIB)?,
        Command::Versions(args) => require(&args.out, GIB)?,
        Command::Sweep(_)
        | Command::Shared(_)
        | Command::SharedMixes(_)
        | Command::Robust(_)
        | Command::Recall(_)
        | Command::Mixes(_)
        | Command::Grid(_) => require(&harness.paths.work, GIB)?,
        _ => {}
    }
    choose_invariant_variant(harness, &command)?;
    choose_front_end(harness, &command)?;
    choose_refined_records(harness, &command)?;
    choose_ladder_count(harness, &command)?;
    if harness.search.positions {
        crate::positions::write();
    }
    if let Some(path) = &harness.search.chain_windows {
        if probe::ENABLED && *path == search_profile::path_in(&harness.paths.work) {
            return Err(format!(
                "{} is where this build writes its search profile; give --chain-windows another file",
                path.display()
            ));
        }
        crate::chain_windows::open(path)?;
    }
    if let Some(path) = &harness.search.break_lines {
        crate::break_lines::open(path, harness.search.second_grid)?;
    }
    if harness.search.pool_breaks {
        crate::pool_breaks::enable();
    }
    if let Some(path) = &harness.search.ladder_lines {
        crate::ladder_lines::open(path)?;
    }
    if let Some(path) = &harness.search.ladder_evidence {
        crate::ladder_evidence::open(path)?;
    }
    if let Some(seconds) = harness.search.scan_lead {
        crate::ladder_grid::lead_scans(seconds)?;
    }
    if harness.search.matching.window_rule.is_some()
        && (harness.search.ladder_second_grid.is_some() || harness.search.ladder_evidence.is_some())
    {
        return Err(String::from(
            "--window-rule is one search under its own rule: no --ladder-second-grid or --ladder-evidence",
        ));
    }
    if let Some(path) = &harness.search.ladder_second_grid {
        if harness.search.ladder_grid_shifted {
            if harness.search.matching.gap_rungs > 0 || harness.search.matching.gap_key_lock {
                return Err(String::from(
                    "--ladder-grid-shifted takes no search over the gaps (--gap-rungs, --gap-key-lock)",
                ));
            }
            if harness.search.ladder_grid_lead != crate::ladder_grid::LEAD_SECONDS {
                return Err(String::from(
                    "--ladder-grid-shifted takes no --ladder-grid-lead: the shifted grid has no lead",
                ));
            }
        }
        crate::ladder_grid::open(
            path,
            harness.search.ladder_grid_lead,
            harness.search.ladder_grid_shifted,
        )?;
    }
    if let Some(path) = &harness.search.stretches {
        crate::stretches::open_stretches(path)?;
    }
    if let Some(path) = &harness.search.search_work {
        crate::stretches::open_work(path)?;
    }
    match command {
        Command::Validate(args) => library::validate(harness, args),
        Command::Survival(args) => library::survival(harness, args),
        Command::HashCost(args) => library::hash_cost(harness, jobs, args),
        Command::MapLibrary => library::map_library(harness, jobs),
        Command::Clusters(args) => clusters::clusters(harness, jobs, args),
        Command::Related => library::related(harness, jobs),
        Command::PairReview(args) => listening::pair_review(harness, args),
        Command::Audition(args) => listening::audition(harness, args),
        Command::Questions(args) => listening::questions(harness, args),
        Command::Pair(args) => pairs::pair(harness, jobs, args),
        Command::Parts(args) => pairs::parts(harness, jobs, args),
        Command::Shared(args) => shared::shared(harness, jobs, args),
        Command::SharedMixes(args) => shared::shared_mixes(harness, jobs, args),
        Command::Holders(args) => shared::holders(harness, jobs, args),
        Command::BreakSearch(args) => shared::break_search(harness, jobs, args),
        Command::Identifiability(args) => shared::identifiability(harness, args),
        Command::Versions(args) => shared::versions(harness, jobs, args),
        Command::Recall(args) => recall::recall(harness, jobs, args),
        Command::Sweep(args) => sweep::sweep(harness, jobs, args),
        Command::Scan(args) => evaluation::scan(harness, jobs, args),
        Command::Calibrate(args) => evaluation::calibrate(harness, args),
        Command::Robust(args) => evaluation::robust(harness, jobs, args),
        Command::StereoWidth(args) => library::stereo_width(harness, jobs, args),
        Command::VariantStore(args) => library::variant_store(harness, jobs, args),
        Command::SecondRecords(args) => evaluation::second_records(harness, jobs, args),
        Command::Mixes(args) => mixes::mixes(harness, jobs, args),
        Command::ExternalMixes(args) => mixes::external_mixes(harness, jobs, args),
        Command::Counterexamples(args) => mixes::counterexamples(harness, jobs, args),
        Command::Passages(args) => mixes::passages(harness, jobs, args),
        Command::Grid(args) => mixes::grid(harness, jobs, args),
        Command::Seconds(args) => saved_reports::seconds(harness, args),
        Command::Rescore(args) => saved_reports::rescore(harness, args),
        Command::Families(args) => saved_reports::families(harness, args),
        Command::Gaps(args) => saved_reports::gaps(harness, args),
        Command::SelfMatch(args) => saved_reports::self_match(harness, jobs, args),
        Command::Loss(args) => evaluation::loss(harness, jobs, args),
        Command::Baseline(args) => evaluation::baseline(harness, jobs, args),
        Command::Memory(args) => evaluation::memory(harness, jobs, args),
        Command::Fullest(args) => library::fullest(harness, args),
        Command::SetAsideThreshold(args) => library::set_aside_threshold(harness, args),
        Command::Regress(args) => evaluation::regress(harness, jobs, args),
        Command::InvariantStore(args) => invariant::invariant_store(harness, jobs, &args),
        Command::InvariantStats => invariant::invariant_stats(harness),
        Command::EventDensity(args) => invariant::event_density(harness, jobs, args),
        Command::EventSurvival(args) => invariant::event_survival(harness, jobs, args),
        Command::QueryCost(args) => invariant::query_cost(harness, jobs, args),
        Command::InvariantNas(args) => invariant_scale::invariant_nas(harness, jobs, &args),
        Command::FigureData(args) => figures::figure_data(jobs, args),
    }?;
    // The probes' total over the command's searches, in a build with them.
    search_profile::write_if_probed(
        &harness.paths.work,
        &[
            ("--chain-windows", harness.search.chain_windows.as_deref()),
            ("--search-work", harness.search.search_work.as_deref()),
            ("--stretches", harness.search.stretches.as_deref()),
        ],
    )?;
    crate::chain_windows::finish()?;
    crate::break_lines::finish()?;
    crate::ladder_lines::finish()?;
    crate::ladder_evidence::finish()?;
    crate::ladder_grid::finish()?;
    crate::stretches::finish()
}

#[cfg(test)]
mod tests {
    use clap::Parser;

    use super::*;

    #[derive(Parser)]
    struct Cli {
        #[command(flatten)]
        harness: Harness,
        #[command(subcommand)]
        command: Command,
    }

    fn checked(arguments: &[&str]) -> Result<(), String> {
        let cli = Cli::try_parse_from([&["gunfinger-eval"], arguments].concat())
            .map_err(|error| error.to_string())?;
        check_global_options(&cli.harness, &cli.command)
    }

    #[test]
    fn an_invariant_variant_and_rule_need_the_invariant_engine() {
        let variant = ["--invariant-variant", "query-dense"];
        assert!(checked(&[&variant[..], &["sweep"]].concat()).is_err());
        assert!(checked(&[&variant[..], &["--engine", "invariant", "sweep"]].concat()).is_ok());
        assert!(checked(&[&variant[..], &["invariant-stats"]].concat()).is_ok());
        assert!(checked(&["--invariant-rule", "45", "sweep"]).is_err());
        assert!(checked(&["--engine", "invariant", "--invariant-rule", "45", "sweep"]).is_ok());
        let speeds = ["--invariant-speeds", "0.80..1.30"];
        assert!(checked(&[&speeds[..], &["sweep"]].concat()).is_err());
        assert!(checked(&[&speeds[..], &["--engine", "invariant", "sweep"]].concat()).is_ok());
        let chains = ["--chain-windows", "chains.jsonl"];
        assert!(checked(&[&chains[..], &["sweep"]].concat()).is_err());
        assert!(checked(&[&chains[..], &["--engine", "invariant", "sweep"]].concat()).is_ok());
        let unlabelled = ["--engine", "invariant", "query-cost"];
        assert!(checked(&[&chains[..], &unlabelled[..]].concat()).is_err());
    }

    #[test]
    fn invariant_nas_takes_a_variant_and_a_rule() {
        let nas = [
            "invariant-nas",
            "--ladder-peaks-dir",
            "ladder",
            "--collection-peaks-dir",
            "collection",
            "stats",
        ];
        assert_eq!(checked(&nas), Ok(()));
        for option in [
            &["--invariant-variant", "v0"][..],
            &["--invariant-variant", "neighbours-band"],
            &["--invariant-rule", "45"],
            &["--invariant-speeds", "0.80..1.30"],
        ] {
            assert_eq!(checked(&[option, &nas[..]].concat()), Ok(()), "{option:?}");
        }
        let chains = ["--chain-windows", "chains.jsonl"];
        assert!(checked(&[&chains[..], &nas[..]].concat()).is_err());
        let sweep = [&nas[..5], &["sweep"]].concat();
        assert_eq!(checked(&[&chains[..], &sweep[..]].concat()), Ok(()));
    }

    #[test]
    fn pooling_needs_a_rule_and_a_search_that_reports_it() {
        let rule = ["--pool-breaks", "--invariant-rule", "a40-or-t3-36"];
        let nas = [
            "invariant-nas",
            "--ladder-peaks-dir",
            "ladder",
            "--collection-peaks-dir",
            "collection",
        ];
        let scan = [&nas[..], &["scan", "a-set"]].concat();
        assert_eq!(checked(&[&rule[..], &scan[..]].concat()), Ok(()));
        assert!(checked(&[&rule[..1], &scan[..]].concat()).is_err());
        let robust = ["--engine", "invariant", "robust"];
        assert_eq!(checked(&[&rule[..], &robust[..]].concat()), Ok(()));
        assert!(checked(&["--pool-breaks", "robust"]).is_err());
        let sweep = [&nas[..], &["sweep"]].concat();
        assert!(checked(&[&rule[..], &sweep[..]].concat()).is_err());
        let stretches = ["--stretches", "s.json"];
        assert!(checked(&[&rule[..], &stretches[..], &scan[..]].concat()).is_err());
    }

    #[test]
    fn the_ladders_lines_are_written_by_its_panel_scan_and_shared_searches_only() {
        let lines = ["--ladder-lines", "l.jsonl"];
        assert_eq!(checked(&[&lines[..], &["scan", "a-set"]].concat()), Ok(()));
        assert_eq!(
            checked(&[&lines[..], &["shared", "p.json"]].concat()),
            Ok(())
        );
        assert!(checked(&[&lines[..], &["shared", "--harmonic", "p.json"]].concat()).is_err());
        assert!(
            checked(&[&lines[..], &["--engine", "invariant", "scan", "a-set"]].concat()).is_err()
        );
        assert!(checked(&[&lines[..], &["sweep"]].concat()).is_err());
        assert!(checked(&[&lines[..], &["--gap-rungs", "2", "scan", "a-set"]].concat()).is_err());
        let panel = [
            "invariant-nas",
            "--ladder-peaks-dir",
            "ladder",
            "--collection-peaks-dir",
            "collection",
            "panel",
            "--panel",
            "p.json",
            "--collection-root",
            "root",
        ];
        assert!(checked(&[&lines[..], &panel[..]].concat()).is_err());
        let ladder = [&panel[..], &["--ladder-index", "i.index"]].concat();
        assert_eq!(checked(&[&lines[..], &ladder[..]].concat()), Ok(()));
    }

    #[test]
    fn positions_are_written_by_sweeps_and_scans_of_either_engine_only() {
        assert_eq!(checked(&["--positions", "sweep"]), Ok(()));
        assert_eq!(checked(&["--positions", "scan", "a-set"]), Ok(()));
        assert_eq!(
            checked(&["--positions", "--engine", "invariant", "sweep"]),
            Ok(())
        );
        assert!(checked(&["--positions", "mixes"]).is_err());
        assert!(checked(&["--positions", "--engine", "invariant", "robust"]).is_err());
        let nas = [
            "invariant-nas",
            "--ladder-peaks-dir",
            "ladder",
            "--collection-peaks-dir",
            "collection",
        ];
        assert!(checked(&[&["--positions"][..], &nas[..], &["stats"]].concat()).is_err());
        assert_eq!(
            checked(&[&["--positions"][..], &nas[..], &["sweep"]].concat()),
            Ok(())
        );
    }

    #[test]
    fn stretches_and_search_work_go_only_to_the_invariant_searches_that_name_their_query() {
        for flag in ["--stretches", "--search-work"] {
            let invariant = [flag, "s.json", "--engine", "invariant"];
            assert_eq!(
                checked(&[&invariant[..], &["mixes"]].concat()),
                Ok(()),
                "{flag}"
            );
            assert_eq!(
                checked(&[&invariant[..], &["scan", "a-set"]].concat()),
                Ok(()),
                "{flag}"
            );
            assert!(checked(&[flag, "s.json", "mixes"]).is_err(), "{flag}");
            assert!(
                checked(&[&invariant[..], &["query-cost"]].concat()).is_err(),
                "{flag}"
            );
            let nas = [
                "invariant-nas",
                "--ladder-peaks-dir",
                "ladder",
                "--collection-peaks-dir",
                "collection",
            ];
            assert_eq!(
                checked(&[&[flag, "s.json"][..], &nas[..], &["scan", "a-set"]].concat()),
                Ok(()),
                "{flag}"
            );
            assert!(
                checked(&[&[flag, "s.json"][..], &nas[..], &["cost"]].concat()).is_err(),
                "{flag}"
            );
        }
    }

    #[test]
    fn a_threshold_of_postings_excludes_the_other_ways_of_setting_lists_aside() {
        let refused = |arguments: &[&str]| {
            Cli::try_parse_from([&["gunfinger-eval"], arguments].concat()).is_err()
        };
        assert!(refused(&[
            "--set-aside-from",
            "cut.json",
            "--set-aside-share",
            "0.02",
            "sweep"
        ]));
        assert!(refused(&[
            "--set-aside-from",
            "cut.json",
            "--drop-fullest",
            "0.1",
            "sweep"
        ]));
        assert_eq!(checked(&["--set-aside-from", "cut.json", "sweep"]), Ok(()));
        let mut harness = Cli::try_parse_from([
            "gunfinger-eval",
            "--set-aside-from",
            "/no/such/cut",
            "sweep",
        ])
        .unwrap()
        .harness;
        assert!(harness.resolve_fixed_cut().is_err());
    }

    #[test]
    fn the_invariant_engine_goes_only_to_its_commands_and_takes_no_ladder_option() {
        assert_eq!(checked(&["--engine", "invariant", "sweep"]), Ok(()));
        assert_eq!(checked(&["--engine", "invariant", "scan", "set"]), Ok(()));
        assert_eq!(checked(&["--engine", "invariant", "query-cost"]), Ok(()));
        assert_eq!(checked(&["--engine", "ladder", "calibrate"]), Ok(()));
        for command in [
            &["calibrate"][..],
            &["robust"],
            &["mixes"],
            &["grid"],
            &["seconds", "mixes.json"],
            &["shared", "plan.json"],
        ] {
            let arguments = [&["--engine", "invariant"], command].concat();
            assert_eq!(checked(&arguments), Ok(()), "{command:?}");
        }
        assert_eq!(
            checked(&[
                "--engine",
                "invariant",
                "--chain-windows",
                "chains.jsonl",
                "--break-lines",
                "lines.jsonl",
                "--second-grid",
                "grid"
            ]),
            Ok(())
        );
        assert!(
            checked(&["--break-lines", "lines.jsonl", "grid"])
                .is_err_and(|message| message.contains("--break-lines needs"))
        );
        assert!(
            checked(&["--engine", "invariant", "map-library"])
                .is_err_and(|message| message.contains("does not take --engine"))
        );
        for ladder_option in [
            &["--ladder", "turntable"][..],
            &["--extra-rungs", "2"],
            &["--verify"],
            &["--other-peaks-dir", "work/other"],
        ] {
            let arguments = [&["--engine", "invariant"], ladder_option, &["sweep"]].concat();
            assert!(
                checked(&arguments)
                    .is_err_and(|message| message.contains("none of the ladder's options")),
                "{ladder_option:?}"
            );
        }
    }

    #[test]
    fn shared_takes_a_second_grid_for_one_index_of_the_ladder_or_the_invariant_engine() {
        let one = ["shared", "plan.json", "--only-index", "played left out"];
        let grid = ["--ladder-second-grid", "grid.jsonl"];
        let lines = [
            "--engine",
            "invariant",
            "--break-lines",
            "l.jsonl",
            "--second-grid",
        ];
        assert_eq!(checked(&[&grid[..], &one].concat()), Ok(()));
        assert_eq!(checked(&[&lines[..], &one].concat()), Ok(()));
        for arguments in [
            [&grid[..], &["shared", "plan.json"]].concat(),
            [&lines[..], &["shared", "plan.json"]].concat(),
        ] {
            assert!(
                checked(&arguments).is_err_and(|message| message.contains("needs --only-index")),
                "{arguments:?}"
            );
        }
        for refused in [
            [&["--engine", "invariant"], &grid[..], &one].concat(),
            [&["--front-end", "power-sum"], &grid[..], &one].concat(),
        ] {
            assert!(
                checked(&refused)
                    .is_err_and(|message| message.contains("--ladder-second-grid needs")),
                "{refused:?}"
            );
        }
        assert!(
            Cli::try_parse_from(
                [
                    &["gunfinger-eval"],
                    &["shared", "plan.json", "--only-index", "all"][..]
                ]
                .concat()
            )
            .is_err()
        );
    }

    #[test]
    fn grid_takes_the_ladders_shifted_grid_and_shared_its_silence_offsets() {
        let shifted = [
            "--ladder-second-grid",
            "grid.jsonl",
            "--ladder-grid-shifted",
        ];
        assert_eq!(checked(&[&shifted[..], &["grid"]].concat()), Ok(()));
        assert!(
            checked(&[&["--engine", "invariant"], &shifted[..], &["grid"]].concat())
                .is_err_and(|message| message.contains("--ladder-second-grid needs"))
        );
        assert!(
            checked(&[&shifted[..], &["sweep"]].concat())
                .is_err_and(|message| message.contains("--ladder-second-grid needs"))
        );
        let one = ["--only-index", "everything"];
        assert_eq!(
            checked(
                &[
                    &shifted[..],
                    &["shared", "plan.json", "--silence-offsets"],
                    &one
                ]
                .concat()
            ),
            Ok(())
        );
        assert!(
            Cli::try_parse_from([
                "gunfinger-eval",
                "shared",
                "plan.json",
                "--silence-offsets",
                "--harmonic"
            ])
            .is_err()
        );
    }

    #[test]
    fn the_invariant_engine_takes_another_library_for_shared_only_and_no_sample_of_it() {
        let other = ["--engine", "invariant", "--other-peaks-dir", "work/other"];

        assert_eq!(
            checked(&[&other[..], &["shared", "plan.json"]].concat()),
            Ok(())
        );
        assert!(
            checked(&[&other[..], &["--other-sample", "9", "shared", "plan.json"]].concat())
                .is_err_and(|message| message.contains("none of the ladder's options"))
        );
        assert!(
            checked(&[&other[..], &["robust"]].concat())
                .is_err_and(|message| message.contains("none of the ladder's options"))
        );
    }

    #[test]
    fn the_engine_moves_the_reports_to_a_directory_of_its_own() {
        let reports = |arguments: &[&str]| {
            Cli::try_parse_from([&["gunfinger-eval"], arguments].concat())
                .unwrap()
                .harness
                .reports()
        };
        assert_eq!(reports(&["sweep"]), std::path::Path::new("work/reports"));
        assert_eq!(
            reports(&["--engine", "invariant", "sweep"]),
            std::path::Path::new("work/reports/engine-invariant")
        );
        assert_eq!(
            reports(&[
                "--engine",
                "invariant",
                "--other-peaks-dir",
                "work/s91/other",
                "shared",
                "plan.json"
            ]),
            std::path::Path::new("work/reports/engine-invariant/library-other")
        );
    }

    #[test]
    fn the_search_over_the_gaps_goes_only_to_the_commands_that_search_with_it() {
        assert_eq!(checked(&["--gap-rungs", "1", "sweep"]), Ok(()));
        assert_eq!(checked(&["--gap-rungs", "1", "scan", "stakka"]), Ok(()));
        assert!(
            checked(&["--gap-rungs", "1", "grid"])
                .is_err_and(|message| message.contains("does not take --gap-rungs"))
        );
        assert_eq!(
            checked(&["--ladder", "turntable", "--gap-key-lock", "mixes"]),
            Ok(())
        );
        assert!(
            checked(&["--gap-key-lock", "mixes"])
                .is_err_and(|message| message.contains("--ladder turntable"))
        );
    }

    #[test]
    fn the_hits_rarity_is_measured_only_by_shared_and_recall() {
        assert_eq!(checked(&["--rarity", "recall"]), Ok(()));
        assert_eq!(checked(&["--rarity", "shared", "plan.json"]), Ok(()));
        assert!(
            checked(&["--rarity", "sweep"])
                .is_err_and(|message| message.contains("does not take --rarity"))
        );
        assert!(
            checked(&["--rarity", "--speed-per-stretch", "recall"])
                .is_err_and(|message| message.contains("no matching variant"))
        );
    }

    #[test]
    fn second_records_go_only_to_the_commands_whose_index_holds_them() {
        let other = [
            "--other-peaks-dir",
            "/nonexistent",
            "--second-records",
            "/x",
        ];
        assert_eq!(
            checked(&[&other[..], &["second-records", "q.mp3", "--name", "n"]].concat()),
            Ok(())
        );
        assert_eq!(checked(&[&other[..], &["sweep"]].concat()), Ok(()));
        assert_eq!(
            checked(&[&other[..], &["shared", "plan.json"]].concat()),
            Ok(())
        );
        assert!(
            checked(&[&other[..], &["scan", "stakka"]].concat())
                .is_err_and(|message| message.contains("does not take --second-records"))
        );
    }

    #[test]
    fn the_front_end_goes_only_to_the_commands_that_analyse_by_it() {
        assert_eq!(checked(&["--front-end", "power-sum", "robust"]), Ok(()));
        assert_eq!(
            checked(&["--front-end", "power-sum-queries", "scan", "stakka"]),
            Ok(())
        );
        assert_eq!(
            checked(&["--front-end", "power-sum-queries", "recall"]),
            Ok(())
        );
        assert_eq!(
            checked(&["--front-end", "power-sum-queries", "shared", "plan.json"]),
            Ok(())
        );
        assert_eq!(checked(&["robust", "--verify"]), Ok(()));
        let other = ["--other-peaks-dir", "/nonexistent"];
        assert_eq!(
            checked(&[&other[..], &["mixes", "--seed", "2026"]].concat()),
            Ok(())
        );
        assert_eq!(
            checked(&[&other[..], &["stereo-width", "--other"]].concat()),
            Ok(())
        );
        let refused = |arguments: &[&str], words: &str| {
            checked(arguments).is_err_and(|message| message.contains(words))
        };
        assert!(refused(
            &["--front-end", "power-sum", "sweep"],
            "does not take --front-end"
        ));
        assert!(refused(
            &["--front-end", "power-sum", "robust", "--verify"],
            "--verify"
        ));
    }

    #[test]
    fn power_sum_records_are_not_searched_beside_the_other_librarys() {
        let other = ["--other-peaks-dir", "/nonexistent"];

        assert!(
            checked(&[&other[..], &["--front-end", "power-sum", "scan", "stakka"]].concat())
                .is_err_and(|message| message.contains("takes no --other-peaks-dir"))
        );
        assert_eq!(
            checked(
                &[
                    &other[..],
                    &["--front-end", "power-sum-queries", "scan", "stakka"]
                ]
                .concat()
            ),
            Ok(())
        );
    }
}
