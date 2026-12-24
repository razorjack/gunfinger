//! Development harness for Gunfinger: manifests, the speed sweep and scoring.
//!
//! This crate is the only one that reads ground truth. The core and the CLI
//! never see a manifest.

mod audition;
mod break_lines;
mod break_search;
mod calibrate;
mod chain_windows;
mod clusters;
mod commands;
mod counterexamples;
mod digest;
mod families;
mod figure_data;
mod files;
mod fullest;
mod gap_search;
mod gaps;
mod grid;
mod harmonic;
mod harness;
mod hash_cost;
mod holders;
mod identifiability;
mod invariant;
mod ladder_evidence;
mod ladder_grid;
mod ladder_lines;
mod library_map;
mod loss;
mod manifest;
mod matching;
mod memory;
mod mixes;
mod nas_panel;
mod padding;
mod pair;
mod pair_review;
mod parts;
mod passages;
mod pieces;
mod platform;
mod pool_breaks;
mod positions;
mod provenance;
mod rarity;
mod recall;
mod regress;
mod related;
mod render;
mod rescore;
mod residual;
mod rng;
mod robust;
mod scan;
mod scoring;
mod second_records;
mod seconds;
mod set_aside;
mod shared;
mod shared_mixes;
mod stereo;
mod storage;
mod stretches;
mod survival;
mod sweep;
mod synthetic;
mod tempo;
mod titles;
mod verifier;
mod versions;

use std::num::NonZeroUsize;
use std::process::ExitCode;

use clap::Parser;

use crate::harness::Harness;

/// Development harness for Gunfinger: manifests, the speed sweep and scoring.
#[derive(Parser)]
#[command(name = "gunfinger-eval")]
struct Cli {
    #[command(flatten)]
    harness: Harness,

    /// Worker threads [default: one per core].
    #[arg(long, global = true)]
    jobs: Option<NonZeroUsize>,

    #[command(subcommand)]
    command: commands::Command,
}

fn main() -> ExitCode {
    let Cli {
        mut harness,
        jobs,
        command,
    } = Cli::parse();
    if let Err(message) = harness.resolve_fixed_cut() {
        eprintln!("error: {message}");
        return ExitCode::FAILURE;
    }
    let jobs = jobs.map_or_else(available_parallelism, NonZeroUsize::get);
    match harness
        .search
        .matching
        .check()
        .and_then(|()| commands::run(&harness, jobs, command))
    {
        Ok(()) => ExitCode::SUCCESS,
        Err(message) => {
            eprintln!("error: {message}");
            ExitCode::FAILURE
        }
    }
}

/// One worker thread per core.
fn available_parallelism() -> usize {
    std::thread::available_parallelism().map_or(1, NonZeroUsize::get)
}
