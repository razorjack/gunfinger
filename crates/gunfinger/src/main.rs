//! Command-line interface of Gunfinger.

mod catalog;
mod config;
mod console;
mod doctor;
mod explain;
mod export;
mod gaps;
mod identify;
mod index;
mod listen;
mod names;
mod output;
mod playback;
mod prune;
mod report;
mod review;
mod stats;
mod style;
mod survey;
mod table;
mod timeline;
mod under;

use std::num::NonZeroUsize;
use std::path::{Path, PathBuf};
use std::time::Duration;

use catalog::SavedIndex;
use clap::{CommandFactory, Parser, Subcommand, ValueEnum};
use config::{Given, Settings};
use console::{Console, Verbosity};
use gunfinger_core::decode::Excerpt;
use gunfinger_core::search::Matcher;
use gunfinger_core::timecode::parse_timecode;
use miette::IntoDiagnostic;
use output::ReportFormat;
use playback::PlaybackChoice;
use report::Report;
use style::{ColorChoice, Style};

/// Identify tracks from your own collection inside DJ mixes.
#[derive(Parser)]
#[command(name = "gunfinger", version)]
struct Cli {
    /// Configuration file [default: $XDG_CONFIG_HOME/gunfinger/config.toml].
    #[arg(long, global = true, env = "GUNFINGER_CONFIG")]
    config: Option<PathBuf>,

    /// Directory of the peak store [default: work/peaks].
    #[arg(long, global = true, env = "GUNFINGER_PEAKS_DIR")]
    peaks_dir: Option<PathBuf>,

    /// Worker threads [default: available parallelism].
    #[arg(long, global = true, env = "GUNFINGER_JOBS")]
    jobs: Option<NonZeroUsize>,

    /// Library files shorter than this are samples or loops: `index` passes
    /// over them and searches leave them out [default: `min_track` in the
    /// configuration file, else none].
    #[arg(long, global = true, value_parser = parse_timecode)]
    min_track: Option<Duration>,

    /// Library files longer than this are mixes or album rips: `index`
    /// passes over them and searches leave them out [default: `max_track`
    /// in the configuration file, else 17:00; the index addresses up to
    /// 17:28].
    #[arg(long, global = true, value_parser = parse_timecode)]
    max_track: Option<Duration>,

    /// When to colour the table, the timeline, headings and messages; the
    /// tracklist stays plain [default: auto].
    #[arg(long, global = true, value_enum)]
    color: Option<ColorChoice>,

    /// Print only results, warnings and errors.
    #[arg(long, short, global = true, conflicts_with = "verbose")]
    quiet: bool,

    /// Also print timings, the size of the index and every library file
    /// left out of it.
    #[arg(long, short, global = true)]
    verbose: bool,

    #[command(subcommand)]
    command: Command,
}

#[derive(Subcommand)]
enum Command {
    /// Extract the peaks of every audio file in a library into the peak
    /// store, except those its .gunfingerignore leaves out.
    Index {
        /// Root directory of the library; asset identities are relative to it
        /// [default: `library` in the configuration file].
        library: Option<PathBuf>,
        /// Try files again that an earlier run failed on or found too short
        /// or too long; otherwise they are passed over until they change.
        #[arg(long)]
        retry_skipped: bool,
    },
    /// Find library tracks inside recordings.
    Identify {
        /// The recordings to search, typically DJ mixes.
        #[arg(required = true)]
        audio: Vec<PathBuf>,
        /// Root directory of the indexed library [default: `library` in the
        /// configuration file]. Without one, or when its root is missing, the
        /// peak store's own records are searched.
        #[arg(long)]
        library: Option<PathBuf>,
        /// Search the peak store's own records without reading the library,
        /// for example from a copy of the store on another computer.
        #[arg(long, conflicts_with = "library")]
        store_only: bool,
        /// Start of the part to search (seconds, M:SS or H:MM:SS).
        #[arg(long, value_parser = parse_timecode)]
        start: Option<Duration>,
        /// Length of the part to search.
        #[arg(long, value_parser = parse_timecode)]
        duration: Option<Duration>,
        /// How the records were played: `turntable` (vinyl: pitch and tempo
        /// together), `key-lock` (CDJ master tempo: tempo only) or `both`;
        /// one alone searches about a third faster. `gaps` searches like
        /// `both`, but key lock only where the turntable search finds no
        /// confident track, at little more than the turntable search's
        /// cost when it finds most of a mix; it misses a key-locked track
        /// that plays under a confident one (ADR 0029, proposed)
        /// [default: `playback` in the configuration file, else both].
        #[arg(long, value_enum)]
        playback: Option<PlaybackChoice>,
        /// Search with the single-pass matcher, the default before
        /// session 6: every posting list on the speed ladder, confident at
        /// 200 hits in 3 windows. The default sets the most common hashes
        /// aside when looking for candidates and measures each candidate
        /// again at its fitted speed (240 hits in 3 windows; ADR 0008).
        #[arg(long)]
        single_pass: bool,
        /// File listing library paths to leave out of the index, one per line.
        #[arg(long)]
        exclude_from: Option<PathBuf>,
        /// Whether to load the index saved for the peak store (in
        /// $XDG_CACHE_HOME/gunfinger/indexes): `use` loads it when it was
        /// built from the files searched, else builds and saves it;
        /// `rebuild` builds and saves it; `off` builds it in memory only.
        #[arg(long, value_enum, default_value_t = SavedIndex::Use)]
        saved_index: SavedIndex,
        /// Output format.
        #[arg(long, short, value_enum, default_value_t = ReportFormat::Tracklist)]
        format: ReportFormat,
        /// Also write each recording's JSON report into this directory, as
        /// <recording name>.json; recordings with a report there are passed
        /// over.
        #[arg(long)]
        save_dir: Option<PathBuf>,
        /// Search recordings again that already have a report in --save-dir.
        #[arg(long, requires = "save_dir")]
        again: bool,
        /// Also look for a quieter track under each confident one: take the
        /// confident track's audio, decoded from the library, out of the
        /// recording and search what is left. A confident find is listed
        /// as "(under N.)", N being the louder track's entry. Needs the
        /// library's audio, so it does not run on the peak store's own
        /// records (ADR 0025, proposed; off by default while its cost is
        /// measured).
        #[arg(long)]
        under: bool,
        /// Also search with the 10 s windows shifted by 5 s, and list the
        /// tracks only that search makes confident. A play of 15-25 s
        /// reaches the third window the rule needs only at some places on
        /// one set of windows; the shifted set gives many of them their
        /// third. A track the first search finds confidently is listed as
        /// without the option, and the matches of the two searches are
        /// never added together. The second search shares the first one's
        /// analysis of the audio: it adds about a tenth to the search time
        /// with a few hundred library files and about four fifths with
        /// 40,000 (ADR 0027, proposed; off by default).
        #[arg(long)]
        shifted_windows: bool,
        /// Relax the rule's 3 windows of 10 s for short plays, in the same
        /// search: `shifted` also counts each match's hits in windows
        /// starting 5 s later and accepts 240 hits in 3 windows of either
        /// set (what --shifted-windows decides, without its second search);
        /// `two-windows` accepts 240 hits in 2 windows; `overlapping`
        /// counts windows starting every 5 s and accepts 242 distinct hits
        /// in 3 of them, or the default rule's 240 hits in 3 windows. A track listed without the option is listed with
        /// it (ADR 0028, proposed; off by default).
        #[arg(long, value_enum, conflicts_with_all = ["shifted_windows", "single_pass"])]
        window_rule: Option<WindowRuleChoice>,
    },
    /// List every candidate around a moment of a recording, weak ones
    /// included, with what each lacks for the next level.
    Explain {
        /// The recording, typically a DJ mix.
        audio: PathBuf,
        /// Root directory of the indexed library [default: `library` in the
        /// configuration file]. Without one, or when its root is missing, the
        /// peak store's own records are searched.
        #[arg(long)]
        library: Option<PathBuf>,
        /// Search the peak store's own records without reading the library,
        /// for example from a copy of the store on another computer.
        #[arg(long, conflicts_with = "library")]
        store_only: bool,
        /// The moment to explain (seconds, M:SS or H:MM:SS).
        #[arg(long, value_parser = parse_timecode)]
        at: Duration,
        /// How much to search on either side of the moment.
        #[arg(long, value_parser = parse_timecode, default_value = "60")]
        around: Duration,
        /// How the records were played; `gaps` searches both ladders here
        /// [default: `playback` in the configuration file, else both].
        #[arg(long, value_enum)]
        playback: Option<PlaybackChoice>,
        /// Search with the single-pass matcher, the default before
        /// session 6: every posting list on the speed ladder, confident at
        /// 200 hits in 3 windows. The default sets the most common hashes
        /// aside when looking for candidates and measures each candidate
        /// again at its fitted speed (240 hits in 3 windows; ADR 0008).
        #[arg(long)]
        single_pass: bool,
        /// Only assets whose path contains this text (ignoring case).
        #[arg(long)]
        asset: Option<String>,
        /// Candidates to list.
        #[arg(long, default_value_t = 12)]
        limit: usize,
        /// Also list the evidence of each 10 s window for the candidates'
        /// assets (or every asset matching --asset): its lines of hits, the
        /// rung, the place in the track and the candidate whose chain took
        /// them. Windows lie on the grid of a search of the whole recording.
        #[arg(long)]
        windows: bool,
        /// File listing library paths to leave out of the index, one per line.
        #[arg(long)]
        exclude_from: Option<PathBuf>,
        /// Whether to load the index saved for the peak store (in
        /// $XDG_CACHE_HOME/gunfinger/indexes): `use` loads it when it was
        /// built from the files searched, else builds and saves it;
        /// `rebuild` builds and saves it; `off` builds it in memory only.
        #[arg(long, value_enum, default_value_t = SavedIndex::Use)]
        saved_index: SavedIndex,
    },
    /// Print a saved JSON report of `identify` again, as a tracklist or in
    /// another format, without searching.
    Show {
        /// A report written by `identify --format json` or `--save-dir`.
        report: PathBuf,
        /// Output format.
        #[arg(long, short, value_enum, default_value_t = ReportFormat::Tracklist)]
        format: ReportFormat,
    },
    /// Play the recording at a moment, then each track found there from the
    /// same place and at the same speed.
    Listen {
        /// A report written by `identify --format json`.
        report: PathBuf,
        /// The moment in the recording (seconds, M:SS or H:MM:SS).
        #[arg(long, value_parser = parse_timecode)]
        at: Duration,
        /// Seconds of each clip.
        #[arg(long, default_value_t = 8.0)]
        seconds: f64,
        /// Library root, when it has moved since the report was written.
        #[arg(long)]
        library: Option<PathBuf>,
        /// Print the ffplay commands instead of playing.
        #[arg(long)]
        print: bool,
    },
    /// Step through a saved report by ear: list its plays, then play the
    /// recording and the tracks found in any of them.
    Review {
        /// A report written by `identify --format json`.
        report: PathBuf,
        /// Seconds of each clip.
        #[arg(long, default_value_t = 8.0)]
        seconds: f64,
        /// Library root, when it has moved since the report was written.
        #[arg(long)]
        library: Option<PathBuf>,
    },
    /// Print a completion script for a shell, for example
    /// `gunfinger completions zsh > ~/.zfunc/_gunfinger`.
    Completions { shell: clap_complete::Shell },
    /// Print the man page, for example `gunfinger man > gunfinger.1`.
    Man,
    /// Check FFmpeg, the settings, the library, its .gunfingerignore and the
    /// peak store.
    Doctor {
        /// Root directory of the library [default: `library` in the
        /// configuration file].
        #[arg(long)]
        library: Option<PathBuf>,
    },
    /// Delete peak records and notes of files no longer in the library or
    /// left out by its .gunfingerignore, and leftovers of interrupted runs.
    /// Lists them unless --yes is given.
    Prune {
        /// Root directory of the library [default: `library` in the
        /// configuration file].
        #[arg(long)]
        library: Option<PathBuf>,
        /// Delete what would be listed.
        #[arg(long)]
        yes: bool,
        /// Prune even when most of the store would go.
        #[arg(long)]
        force: bool,
    },
    /// Measure the peak store and the index of a library.
    Stats {
        /// Root directory of the indexed library [default: `library` in the
        /// configuration file]. Without one, or when its root is missing, the
        /// peak store's own records are searched.
        #[arg(long)]
        library: Option<PathBuf>,
        /// Search the peak store's own records without reading the library,
        /// for example from a copy of the store on another computer.
        #[arg(long, conflicts_with = "library")]
        store_only: bool,
        /// Whether to load the index saved for the peak store (in
        /// $XDG_CACHE_HOME/gunfinger/indexes): `use` loads it when it was
        /// built from the files searched, else builds and saves it;
        /// `rebuild` builds and saves it; `off` builds it in memory only.
        #[arg(long, value_enum, default_value_t = SavedIndex::Use)]
        saved_index: SavedIndex,
        /// Output format.
        #[arg(long, short, value_enum, default_value_t = Format::Human)]
        format: Format,
    },
}

#[derive(Clone, Copy, ValueEnum)]
pub enum Format {
    /// An aligned table for people.
    Human,
    /// JSON on stdout, with a `schema_version`.
    Json,
}

fn main() -> miette::Result<()> {
    let cli = Cli::parse();
    let settings = Settings::resolve(Given {
        config: cli.config,
        peaks_dir: cli.peaks_dir,
        jobs: cli.jobs,
        color: cli.color,
        min_track: cli.min_track,
        max_track: cli.max_track,
    })?;
    color_error_reports(settings.color);
    let verbosity = match (cli.quiet, cli.verbose) {
        (true, _) => Verbosity::Quiet,
        (_, true) => Verbosity::Verbose,
        _ => Verbosity::Normal,
    };
    let console = Console::new(settings.color, verbosity);
    run(cli.command, &settings, &console)
}

fn run(command: Command, settings: &Settings, console: &Console) -> miette::Result<()> {
    let peaks_dir = &settings.peaks_dir;
    let jobs = settings.jobs;
    let stdout_style = Style::for_stdout(settings.color);
    match command {
        Command::Index {
            library,
            retry_skipped,
        } => index::run(
            &settings.library(library)?,
            peaks_dir,
            jobs,
            settings.track_length,
            retry_skipped,
            console,
        ),
        Command::Identify {
            audio,
            library,
            store_only,
            start,
            duration,
            playback,
            single_pass,
            exclude_from,
            saved_index,
            format,
            save_dir,
            again,
            under,
            shifted_windows,
            window_rule,
        } => identify::run(&identify::Request {
            audio: &audio,
            source: source(
                settings,
                settings.library_if_any(library).as_deref(),
                store_only,
                exclude_from.as_deref(),
                saved_index,
            ),
            excerpt: Excerpt { start, duration },
            playback: playback.unwrap_or(settings.playback),
            matcher: matcher(single_pass),
            format,
            save_dir: save_dir.as_deref(),
            again,
            under,
            shifted_windows,
            window_rule: window_rule.map(WindowRuleChoice::rule),
            style: stdout_style,
            jobs,
            console,
        }),
        Command::Explain {
            audio,
            library,
            store_only,
            at,
            around,
            playback,
            single_pass,
            asset,
            limit,
            windows,
            exclude_from,
            saved_index,
        } => explain::run(&explain::Request {
            audio: &audio,
            source: source(
                settings,
                settings.library_if_any(library).as_deref(),
                store_only,
                exclude_from.as_deref(),
                saved_index,
            ),
            at,
            around,
            playback: playback.unwrap_or(settings.playback),
            matcher: matcher(single_pass),
            asset: asset.as_deref(),
            limit,
            windows,
            style: stdout_style,
            jobs,
            console,
        }),
        Command::Show { report, format } => {
            let report = Report::read(&report)?;
            print!("{}", output::render(&report, format, stdout_style)?);
            Ok(())
        }
        Command::Listen {
            report,
            at,
            seconds,
            library,
            print,
        } => {
            let mut report = Report::read(&report)?;
            if let Some(library) = library {
                report.library = catalog::absolute(&library);
            }
            let clips = listen::clips(&report, at.as_secs_f64())?;
            if print {
                print!("{}", listen::commands(&clips, seconds));
                Ok(())
            } else {
                listen::play(&clips, seconds, console)
            }
        }
        Command::Review {
            report,
            seconds,
            library,
        } => {
            let mut report = Report::read(&report)?;
            if let Some(library) = library {
                report.library = catalog::absolute(&library);
            }
            review::run(&report, seconds, stdout_style, console)
        }
        Command::Completions { shell } => {
            clap_complete::generate(
                shell,
                &mut Cli::command(),
                "gunfinger",
                &mut std::io::stdout(),
            );
            Ok(())
        }
        Command::Man => clap_mangen::Man::new(Cli::command())
            .render(&mut std::io::stdout())
            .into_diagnostic(),
        Command::Doctor { library } => doctor::run(settings, library, stdout_style, console),
        Command::Prune {
            library,
            yes,
            force,
        } => prune::run(&prune::Request {
            library: &settings.library(library)?,
            peaks_dir,
            yes,
            force,
            console,
        }),
        Command::Stats {
            library,
            store_only,
            saved_index,
            format,
        } => stats::run(
            &source(
                settings,
                settings.library_if_any(library).as_deref(),
                store_only,
                None,
                saved_index,
            ),
            format,
            console,
        ),
    }
}

/// What a search reads: the library given or configured, or the peak
/// store's own records, under the configured track length range.
fn source<'a>(
    settings: &'a Settings,
    library: Option<&'a Path>,
    store_only: bool,
    exclude_from: Option<&'a Path>,
    saved_index: SavedIndex,
) -> catalog::Source<'a> {
    catalog::Source {
        library,
        peaks_dir: &settings.peaks_dir,
        store_only,
        exclude_from,
        track_length: settings.track_length,
        saved_index,
        jobs: settings.jobs,
    }
}

fn matcher(single_pass: bool) -> Matcher {
    if single_pass {
        Matcher::SinglePass
    } else {
        Matcher::Fitted
    }
}

/// miette decides on colour by itself unless told. Errors in the
/// configuration file itself are reported before this, with its choice.
fn color_error_reports(color: ColorChoice) {
    let forced = match color {
        ColorChoice::Auto => return,
        ColorChoice::Always => true,
        ColorChoice::Never => false,
    };
    // Fails only when a hook is already installed, and none is.
    let _ = miette::set_hook(Box::new(move |_| {
        Box::new(miette::MietteHandlerOpts::new().color(forced).build())
    }));
}

/// `identify --window-rule`'s values (ADR 0028).
#[derive(clap::ValueEnum, Clone, Copy, Debug, PartialEq, Eq)]
enum WindowRuleChoice {
    Shifted,
    TwoWindows,
    Overlapping,
}

impl WindowRuleChoice {
    fn rule(self) -> gunfinger_core::confidence::WindowRule {
        use gunfinger_core::confidence::WindowRule;
        match self {
            WindowRuleChoice::Shifted => WindowRule::Shifted,
            WindowRuleChoice::TwoWindows => WindowRule::TwoWindows,
            WindowRuleChoice::Overlapping => WindowRule::OVERLAPPING_ABOVE_STRANGERS,
        }
    }
}
