//! Data for the website's figures (brief 147).

use std::fs;
use std::path::PathBuf;

use crate::figure_data;

#[derive(clap::Args)]
pub struct FigureDataArgs {
    #[command(subcommand)]
    pub figure: Figure,
}

#[derive(clap::Subcommand)]
pub enum Figure {
    /// One excerpt of one file under a series of speeds and damages: the
    /// file alone is indexed by both engines; each render's peaks, pairs,
    /// event points, fingerprints, hits and both searches' evidence are
    /// written, one JSON file per render, with the reference's view.
    Speed(SpeedArgs),
    /// Generated plays between other audio, each at a series of phases
    /// against the 10 s windows: the files of --library are indexed by the
    /// ladder, and each query is searched on the first grid and on the
    /// second, the evidence of both written to --evidence as
    /// `--ladder-evidence` writes it (session 137).
    Grid(GridArgs),
    /// One mix searched against a library's peak store: its detections
    /// with their chains, each found file's hits in every 10 s window, and
    /// every hash hit of the windows named, for the website's figures
    /// (brief 158). Only files with a detection are named, by their tags.
    Mix(MixArgs),
}

#[derive(clap::Args)]
pub struct MixArgs {
    /// The mix.
    #[arg(long, value_name = "FILE")]
    pub audio: PathBuf,
    /// The library root.
    #[arg(long, value_name = "DIR")]
    pub library: PathBuf,
    /// The library's peak store, which is only read.
    #[arg(long, value_name = "DIR")]
    pub peaks_dir: PathBuf,
    /// The 10 s windows of mix time whose hits are written, counted from 0.
    #[arg(long, value_name = "WINDOW", value_delimiter = ',')]
    pub windows: Vec<u32>,
    /// The directory `mix.json` is written to.
    #[arg(long, value_name = "DIR")]
    pub output: PathBuf,
}

#[derive(clap::Args)]
pub struct GridArgs {
    /// The directory the paths of --library and --plays are below.
    #[arg(long, value_name = "DIR")]
    pub root: PathBuf,
    /// A text file of the audio files indexed, one path below --root per
    /// line.
    #[arg(long, value_name = "FILE")]
    pub library: PathBuf,
    /// A JSON list of plays: `{"name", "play", "starts": [s...],
    /// "seconds", "speed", "before", "before_start", "after",
    /// "after_start"}`, paths below --root.
    #[arg(long, value_name = "FILE")]
    pub plays: PathBuf,
    /// Phases from 0 up to the window's length, this many seconds apart.
    #[arg(long, default_value_t = 0.5)]
    pub phase_step: f64,
    /// The evidence file, which must not exist.
    #[arg(long, value_name = "FILE")]
    pub evidence: PathBuf,
}

#[derive(serde::Deserialize)]
struct PlayEntry {
    name: String,
    play: String,
    starts: Vec<f64>,
    seconds: f64,
    speed: f64,
    before: String,
    before_start: f64,
    after: String,
    after_start: f64,
}

#[derive(clap::Args)]
pub struct SpeedArgs {
    /// The audio file: the only file indexed and the source of the excerpt.
    #[arg(long, value_name = "FILE")]
    pub source: PathBuf,
    /// Where the excerpt starts in the file, in seconds.
    #[arg(long)]
    pub start: f64,
    /// The excerpt's length in seconds.
    #[arg(long, default_value_t = 20.0)]
    pub seconds: f64,
    /// A JSON file copied into every reference file as `credit`: the
    /// licence and attribution of the source.
    #[arg(long, value_name = "FILE")]
    pub credit: PathBuf,
    /// The directory the files are written to.
    #[arg(long, value_name = "DIR")]
    pub output: PathBuf,
}

pub fn figure_data(jobs: usize, args: FigureDataArgs) -> Result<(), String> {
    match args.figure {
        Figure::Grid(args) => grid(jobs, &args),
        Figure::Mix(args) => figure_data::mix(
            &args.audio,
            &args.library,
            &args.peaks_dir,
            &args.windows,
            &args.output,
            jobs,
        ),
        Figure::Speed(args) => {
            let text = fs::read_to_string(&args.credit)
                .map_err(|error| format!("cannot read {}: {error}", args.credit.display()))?;
            let credit = serde_json::from_str(&text)
                .map_err(|error| format!("{} is not JSON: {error}", args.credit.display()))?;
            figure_data::speed(
                &args.source,
                args.start,
                args.seconds,
                credit,
                &args.output,
                jobs,
            )
        }
    }
}

fn grid(jobs: usize, args: &GridArgs) -> Result<(), String> {
    let read = |path: &PathBuf| {
        fs::read_to_string(path).map_err(|error| format!("cannot read {}: {error}", path.display()))
    };
    let files: Vec<String> = read(&args.library)?
        .lines()
        .map(str::trim)
        .filter(|line| !line.is_empty())
        .map(String::from)
        .collect();
    let entries: Vec<PlayEntry> = serde_json::from_str(&read(&args.plays)?)
        .map_err(|error| format!("{}: {error}", args.plays.display()))?;
    if !(args.phase_step > 0.0 && args.phase_step <= gunfinger_core::search::WINDOW_SECONDS) {
        return Err(String::from("--phase-step lies above 0 and at most 10 s"));
    }
    let steps = (gunfinger_core::search::WINDOW_SECONDS / args.phase_step).round() as usize;
    let phases: Vec<f64> = (0..steps).map(|k| k as f64 * args.phase_step).collect();
    let paths: Vec<(PathBuf, PathBuf, PathBuf)> = entries
        .iter()
        .map(|entry| {
            (
                args.root.join(&entry.play),
                args.root.join(&entry.before),
                args.root.join(&entry.after),
            )
        })
        .collect();
    let mut plays = Vec::new();
    for (entry, (play, before, after)) in entries.iter().zip(&paths) {
        for &start in &entry.starts {
            plays.push((
                entry.name.clone(),
                figure_data::GridPlay {
                    play,
                    play_start: start,
                    seconds: entry.seconds,
                    speed: entry.speed,
                    before: (before, entry.before_start),
                    after: (after, entry.after_start),
                },
            ));
        }
    }
    let index = figure_data::ladder_index(&args.root, &files, jobs)?;
    crate::ladder_evidence::open(&args.evidence)?;
    let scratch = args.evidence.with_extension("render.wav");
    figure_data::grid(&index, &plays, &phases, &scratch, jobs)
}
