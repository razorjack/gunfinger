//! `gunfinger index`: bring the peak store up to date with a library.

use std::path::Path;
use std::sync::atomic::{AtomicUsize, Ordering};
use std::time::{Duration, Instant};

use gunfinger_core::decode::Decoder;
use gunfinger_core::indexing::{IndexingOptions, Outcome, TrackLength, index_library};
use gunfinger_core::library::Library;
use gunfinger_core::profile::Profile;
use gunfinger_core::store::{PeakStore, SkipReason};
use miette::{IntoDiagnostic, miette};

use crate::catalog::{absolute, report_vanished, scan_library};
use crate::console::Console;

pub fn run(
    library_root: &Path,
    peaks_dir: &Path,
    jobs: usize,
    track_length: TrackLength,
    retry_skipped: bool,
    console: &Console,
) -> miette::Result<()> {
    let started = Instant::now();
    let library = scan_library(library_root, console)?;
    report_vanished(&library, console);
    let store = PeakStore::open(peaks_dir).into_diagnostic()?;
    store.claim_library(library_root).into_diagnostic()?;
    let options = IndexingOptions {
        jobs,
        length: track_length,
        retry_skipped,
        decoder: Decoder::default(),
    };
    console.info(format_args!(
        "indexing {} audio files from {} into {} with {} jobs; tracks are {track_length}",
        library.assets.len(),
        library_root.display(),
        absolute(store.dir()).display(),
        options.jobs
    ));

    let finished = AtomicUsize::new(0);
    let total = library.assets.len();
    let outcomes = index_library(
        &library,
        &store,
        &Profile::CURRENT,
        &options,
        |asset, outcome| {
            let count = finished.fetch_add(1, Ordering::Relaxed) + 1;
            match outcome {
                Outcome::Extracted { peaks } => {
                    console.info(format_args!(
                        "[{count}/{total}] {peaks} peaks: {}",
                        asset.path
                    ));
                }
                Outcome::Tagged => {
                    console.info(format_args!("[{count}/{total}] tags: {}", asset.path));
                }
                Outcome::UpToDate | Outcome::Remembered(_) => {}
                Outcome::Rejected(reason) => console.info(format_args!(
                    "[{count}/{total}] skipped {}: {reason}",
                    asset.path
                )),
                Outcome::Failed { reason } => {
                    console.error(format_args!("[{count}/{total}] {reason}"));
                }
            }
        },
    );

    print_summary(&library, &outcomes, started.elapsed(), console);
    let failed = outcomes
        .iter()
        .filter(|outcome| matches!(outcome, Outcome::Failed { .. }))
        .count();
    if failed > 0 {
        return Err(miette!(
            "{failed} of {total} audio files could not be indexed; see the errors above, deal with their causes and run index again"
        ));
    }
    Ok(())
}

fn print_summary(library: &Library, outcomes: &[Outcome], elapsed: Duration, console: &Console) {
    let count =
        |wanted: fn(&Outcome) -> bool| outcomes.iter().filter(|outcome| wanted(outcome)).count();
    let remembered: Vec<&SkipReason> = outcomes
        .iter()
        .filter_map(|outcome| match outcome {
            Outcome::Remembered(reason) => Some(reason),
            _ => None,
        })
        .collect();
    console.info(format_args!(
        "done in {:.1} s: {} extracted, {} up to date, {} tagged, {} too short, {} too long, {} failed, {} passed over as before",
        elapsed.as_secs_f64(),
        count(|outcome| matches!(outcome, Outcome::Extracted { .. })),
        count(|outcome| matches!(outcome, Outcome::UpToDate)),
        count(|outcome| matches!(outcome, Outcome::Tagged)),
        count(|outcome| matches!(outcome, Outcome::Rejected(SkipReason::TooShort { .. }))),
        count(|outcome| matches!(outcome, Outcome::Rejected(SkipReason::TooLong { .. }))),
        count(|outcome| matches!(outcome, Outcome::Failed { .. })),
        remembered.len(),
    ));
    if !remembered.is_empty() {
        let earlier = |wanted: fn(&SkipReason) -> bool| {
            remembered.iter().filter(|reason| wanted(reason)).count()
        };
        console.info(format_args!(
            "  {} failed, {} were too short and {} too long in an earlier run and have not changed since; --retry-skipped tries them again",
            earlier(|reason| matches!(reason, SkipReason::Failed(_))),
            earlier(|reason| matches!(reason, SkipReason::TooShort { .. })),
            earlier(|reason| matches!(reason, SkipReason::TooLong { .. })),
        ));
    }
    if library.skipped_total() > 0 {
        console.info(format_args!(
            "skipped {} other files and folders:",
            library.skipped_total()
        ));
        for (reason, count) in &library.skipped {
            console.info(format_args!("  {count:>5}  {reason}"));
        }
    }
    if let Some(file) = &library.ignore_file {
        console.info(format_args!(
            "left out {} audio files that {} lists (`gunfinger doctor` counts them by pattern, `gunfinger prune` lists their records)",
            library.ignored_total(),
            file.display()
        ));
    }
    for (asset, outcome) in library.assets.iter().zip(outcomes) {
        if let Outcome::Failed { reason } = outcome {
            console.error(format_args!("{}: {reason}", asset.path));
        }
    }
}
