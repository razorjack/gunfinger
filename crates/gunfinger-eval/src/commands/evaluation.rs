//! The standard evaluation and its relatives: `scan`, `calibrate`,
//! `robust`, `baseline`, `regress`, `loss` and `memory`.

use gunfinger_core::confidence::InvariantRule;

use super::sweep::{NO_FILTER_STUDY, run_sweep};
use crate::files::write_json;
use crate::harness::{Engine, Harness, IndexVariant, UNCHANGED_INDEX};
use crate::padding::Padding;
use crate::provenance::Provenance;
use crate::scan::{LeaveOut, SlotRun};
use crate::second_records::SecondRecords;
use crate::{
    calibrate, fullest, invariant, loss, memory, regress, robust, scan, second_records, stereo,
    sweep,
};

#[derive(clap::Args)]
pub struct ScanArgs {
    /// Name of the set directory under `sets/`.
    pub set: String,
    /// Leave this many referenced tracks (with their clusters) out of the
    /// index; their slots must then produce no confident detection.
    #[arg(long)]
    pub leave_out: Option<usize>,
    /// Seed for choosing the tracks to leave out.
    #[arg(long, default_value_t = 2026)]
    pub seed: u64,
    /// Leave these manifest slots (with their clusters) out of the
    /// index instead, as runs of consecutive slots: `3,7-8,12-14`. The
    /// report is `scan-<set>-leave-out-slots-3_7-8_12-14.json`.
    #[arg(
        long,
        value_delimiter = ',',
        value_parser = SlotRun::parse,
        conflicts_with = "leave_out"
    )]
    pub leave_out_slots: Vec<SlotRun>,
    /// A changed index; the report is then named `scale-scan-...` so
    /// that calibrate and regress never read it.
    #[command(flatten)]
    pub variant: IndexVariant,
}

#[derive(clap::Args)]
pub struct CalibrateArgs {
    /// The development set whose scans (and leave-outs) are read.
    #[arg(long, default_value = "stakka-skynet-knowledge")]
    pub set: String,
}

#[derive(clap::Args)]
pub struct RobustArgs {
    #[arg(long, default_value_t = 2026)]
    pub seed: u64,
    /// Run only these conditions (and the control), by name.
    #[arg(long, value_delimiter = ',')]
    pub only: Vec<String>,
    /// What is searched of each query: the core's downmix, or, as a
    /// diagnostic for the stereo faults, one channel, the louder one or
    /// the side signal (report `robust-seed-<seed>-channels-<choice>.json`).
    #[arg(long, value_enum, default_value = "downmix")]
    pub query_channels: stereo::QueryChannels,
    #[command(flatten)]
    pub variant: IndexVariant,
}

#[derive(clap::Args)]
pub struct LossArgs {
    #[arg(long, default_value = "stakka-skynet-knowledge")]
    pub set: String,
}

#[derive(clap::Args)]
pub struct BaselineArgs {
    pub name: String,
    #[arg(long, default_value = "stakka-skynet-knowledge")]
    pub set: String,
    #[arg(long, default_value_t = 2026)]
    pub seed: u64,
    /// Write only `provenance.json` beside an existing baseline saved
    /// without one, leaving its reports as they are; refused unless every
    /// current report equals the baseline's apart from timing (run
    /// `regress` first).
    #[arg(long)]
    pub provenance_only: bool,
}

#[derive(clap::Args)]
pub struct MemoryArgs {
    #[arg(long, default_value = "stakka-skynet-knowledge")]
    pub set: String,
    #[command(flatten)]
    pub variant: IndexVariant,
    /// Stop after this phase.
    #[arg(long, value_enum, default_value_t = memory::Phase::Searched)]
    pub until: memory::Phase,
    /// Search only this many minutes from the start of the set's audio.
    #[arg(long)]
    pub minutes: Option<u64>,
    /// Keep the first pass's lines and count them, instead of
    /// searching the way `identify` does.
    #[arg(long)]
    pub count_lines: bool,
}

#[derive(clap::Args)]
pub struct RegressArgs {
    /// Name of the baseline under `work/baselines/`.
    pub name: String,
    /// Compare the existing reports without running the evaluation.
    #[arg(long)]
    pub no_rerun: bool,
    #[arg(long, default_value = "stakka-skynet-knowledge")]
    pub set: String,
    #[arg(long, default_value_t = 2026)]
    pub seed: u64,
    /// Exit with an error on any difference from the baseline's reports
    /// apart from timing, any incomparable pair, any input that differs
    /// from the baseline's provenance and any report the baseline lacks:
    /// for changes meant to keep every result, such as a refactor.
    #[arg(long)]
    pub strict: bool,
}

pub fn scan(harness: &Harness, jobs: usize, args: ScanArgs) -> Result<(), String> {
    let ScanArgs {
        set,
        leave_out,
        seed,
        leave_out_slots,
        variant,
    } = args;
    let leave_out = match leave_out {
        Some(count) => Some(LeaveOut::Drawn { count, seed }),
        None if !leave_out_slots.is_empty() => Some(LeaveOut::Slots(leave_out_slots)),
        None => None,
    };
    if harness.search.engine == Engine::Invariant {
        if !variant.suffix().is_empty() {
            return Err(String::from(
                "scan --engine invariant adds nothing to the index: it takes the set and --leave-out only",
            ));
        }
        let name = scan_report_name(&set, leave_out.as_ref(), "");
        return super::invariant::scan(harness, &set, leave_out.as_ref(), &name, jobs);
    }
    run_scan(harness, &set, leave_out.as_ref(), &variant, jobs)
}

pub fn calibrate(harness: &Harness, args: CalibrateArgs) -> Result<(), String> {
    let CalibrateArgs { set } = args;
    match harness.search.engine {
        Engine::Ladder => calibrate::run(&harness.reports(), &set, harness.search.matching.rule()),
        Engine::Invariant => match gunfinger_core::confidence::invariant_rule() {
            InvariantRule::Hits(rule) => invariant::margin::run(&harness.reports(), &set, rule),
            InvariantRule::Union(_) => Err(String::from(
                "calibrate --engine invariant derives a rule in hits, which the union is not: give --invariant-rule HITS or none",
            )),
        },
    }
}

pub fn robust(harness: &Harness, jobs: usize, args: RobustArgs) -> Result<(), String> {
    let RobustArgs {
        seed,
        only,
        query_channels,
        variant,
    } = args;
    let ladder = harness.search.ladder;
    harness.check_panel(seed)?;
    if harness.search.engine == Engine::Invariant && !variant.suffix().is_empty() {
        return Err(String::from(
            "robust --engine invariant adds nothing to the index: the invariant engine has records of the library's files only",
        ));
    }
    let padding = harness.padding(&variant)?;
    let report = robust::run(
        &harness.library()?,
        &harness.store()?,
        &harness.clusters()?,
        &harness.paths.work,
        &robust::Options {
            same_titles: &harness.same_titles()?,
            seed,
            panels: &harness.paths.panels,
            only: &only,
            ladder_name: harness.engine_name(ladder),
            ladder: &harness.rungs(),
            padding: &padding,
            matching: &harness.search.matching,
            invariant: harness.invariant_records()?.as_ref(),
            verify: harness.search.verify,
            query_channels,
            jobs,
        },
    )?;
    let suffix = variant.suffix();
    let channels = match query_channels {
        stereo::QueryChannels::Downmix => String::new(),
        choice => format!("-channels-{}", choice.name()),
    };
    write_json(
        &harness
            .reports()
            .join(format!("robust-seed-{seed}{suffix}{channels}.json")),
        &report,
    )?;
    robust::print_summary(&report);
    Ok(())
}

pub fn loss(harness: &Harness, jobs: usize, args: LossArgs) -> Result<(), String> {
    let LossArgs { set } = args;
    let report = loss::run(
        &harness.sets(),
        &harness.library()?,
        &harness.store()?,
        &harness.clusters()?,
        &harness.paths.work,
        &loss::Options {
            set: &set,
            ladder: &harness.rungs(),
            jobs,
        },
    )?;
    write_json(&harness.reports().join(format!("loss-{set}.json")), &report)?;
    loss::print_summary(&report);
    Ok(())
}

pub fn baseline(harness: &Harness, jobs: usize, args: BaselineArgs) -> Result<(), String> {
    let BaselineArgs {
        name,
        set,
        seed,
        provenance_only,
    } = args;
    let provenance = Provenance::now(harness, &set, seed, jobs)?;
    let (reports, baseline) = (harness.reports(), harness.baseline(&name));
    if provenance_only {
        regress::save_provenance_only(&reports, &baseline, &set, seed, &provenance)
    } else {
        regress::save(&reports, &baseline, &set, seed, &provenance)
    }
}

pub fn memory(harness: &Harness, jobs: usize, args: MemoryArgs) -> Result<(), String> {
    let MemoryArgs {
        set,
        variant,
        until,
        minutes,
        count_lines,
    } = args;
    let report = memory::run(
        &harness.sets(),
        &harness.library()?,
        &harness.store()?,
        &memory::Options {
            set: &set,
            // The measurement is the build's memory: never the saved index.
            padding: &Padding {
                saved: None,
                ..harness.padding(&variant)?
            },
            until,
            minutes,
            count_lines,
            ladder: &harness.rungs(),
            matching: harness.search.matching,
            jobs,
        },
    )?;
    let library = harness
        .other_name()
        .map_or_else(String::new, |name| format!("-library-{name}"));
    let matcher = harness
        .search
        .matching
        .name()
        .map_or_else(String::new, |name| format!("-{name}"));
    let lines = if count_lines { "-lines" } else { "" };
    let name = format!(
        "memory{library}{}-jobs-{jobs}-until-{}{matcher}{lines}.json",
        variant.suffix(),
        until.name()
    );
    write_json(&harness.paths.work.join("memory").join(name), &report)?;
    memory::print_summary(&report);
    Ok(())
}

pub fn regress(harness: &Harness, jobs: usize, args: RegressArgs) -> Result<(), String> {
    let RegressArgs {
        name,
        no_rerun,
        set,
        seed,
        strict,
    } = args;
    if !no_rerun {
        run_standard_evaluation(harness, &set, seed, jobs)?;
    }
    let now = Provenance::now(harness, &set, seed, jobs)?;
    let verdict = regress::compare(
        &harness.baseline(&name),
        &harness.reports(),
        &set,
        seed,
        &now,
    )?;
    if strict && !verdict.identical() {
        return Err(String::from(
            "regress --strict: the reports or inputs differ from the baseline's",
        ));
    }
    if strict && !verdict.complete() {
        return Err(format!(
            "regress --strict: the baseline has no {}; save a new baseline with `baseline NAME`",
            verdict.incomplete.join(", ")
        ));
    }
    Ok(())
}

/// The sweep, the development scan and its leave-outs, and the other
/// development sets' scans.
fn run_standard_evaluation(
    harness: &Harness,
    set: &str,
    seed: u64,
    jobs: usize,
) -> Result<(), String> {
    run_sweep(
        harness,
        seed,
        false,
        sweep::Speeds::Sweep,
        &NO_FILTER_STUDY,
        jobs,
    )?;
    run_scan(harness, set, None, &UNCHANGED_INDEX, jobs)?;
    for count in regress::LEAVE_OUTS {
        run_scan(
            harness,
            set,
            Some(&LeaveOut::Drawn { count, seed }),
            &UNCHANGED_INDEX,
            jobs,
        )?;
    }
    for other in regress::other_sets(set) {
        run_scan(harness, other, None, &UNCHANGED_INDEX, jobs)?;
    }
    Ok(())
}

fn run_scan(
    harness: &Harness,
    set: &str,
    leave_out: Option<&LeaveOut>,
    variant: &IndexVariant,
    jobs: usize,
) -> Result<(), String> {
    let padding = harness.padding(variant)?;
    let library = harness.library()?;
    let report = scan::run(
        &harness.sets(),
        set,
        &library,
        &harness.store()?,
        &harness.clusters()?,
        &scan::Options {
            same_titles: &harness.same_titles()?,
            referable: &harness.referable(&library)?,
            leave_out,
            padding: &padding,
            matching: &harness.search.matching,
            ladder: &harness.rungs(),
            verify: harness.search.verify,
            jobs,
        },
    )?;
    let name = scan_report_name(set, leave_out, &variant.suffix());
    write_json(&harness.reports().join(name), &report)?;
    scan::print_summary(&report);
    Ok(())
}

/// The scan report's file name: by what was left out of the index, or by
/// what was added to it (`suffix`).
fn scan_report_name(set: &str, leave_out: Option<&LeaveOut>, suffix: &str) -> String {
    match leave_out {
        _ if !suffix.is_empty() => format!("scale-scan-{set}{suffix}.json"),
        Some(LeaveOut::Drawn { count, seed }) => {
            format!("scan-{set}-leave-out-{count}-seed-{seed}.json")
        }
        Some(LeaveOut::Slots(runs)) => format!(
            "scan-{set}-leave-out-slots-{}.json",
            runs.iter()
                .map(|run| run.name())
                .collect::<Vec<_>>()
                .join("_")
        ),
        None => format!("scan-{set}.json"),
    }
}

#[derive(clap::Args)]
pub struct SecondRecordsArgs {
    /// The audio files to search (rendered queries, never a mix the
    /// session rules leave out).
    #[arg(required = true)]
    pub queries: Vec<std::path::PathBuf>,
    /// Which records to index when --second-records is given; without it,
    /// today's index.
    #[arg(long, value_enum, default_value_t = second_records::Records::Both)]
    pub records: second_records::Records,
    /// The report is `second-records-<name>-<records>.json`.
    #[arg(long)]
    pub name: String,
    /// Set aside the lists the index saved here sets aside instead of the
    /// arm's own fullest (as `sweep --set-aside-like`): the one check that
    /// tells a move of the set-aside cut from the second records' own
    /// effect. The report's name gains `-set-aside-like`.
    #[arg(long)]
    pub set_aside_like: Option<std::path::PathBuf>,
}

/// Searches audio files against the index, with or without second records
/// (brief 82), and reports every play per record and at the file.
pub fn second_records(
    harness: &Harness,
    jobs: usize,
    args: SecondRecordsArgs,
) -> Result<(), String> {
    let SecondRecordsArgs {
        queries,
        records,
        name,
        set_aside_like,
    } = args;
    if records == second_records::Records::Second && harness.other.second_records.is_none() {
        return Err(String::from("--records second needs --second-records"));
    }
    let padding = harness.padding(&UNCHANGED_INDEX)?;
    let matching = harness.search.matching;
    let profile = matching.profile();
    let started = std::time::Instant::now();
    let (library_records, _) = gunfinger_core::indexing::load_records(
        &harness.library()?,
        &harness.store()?,
        &profile,
        &std::collections::BTreeSet::new(),
    );
    let index = padding.index(
        &library_records,
        &profile,
        &std::collections::BTreeSet::new(),
    )?;
    drop(library_records);
    let index_seconds = started.elapsed().as_secs_f64();
    let second = padding.second_records.as_ref();
    let (index, arm) = second_records::arm(index, second, records);
    // The other index's cut is taken with the same files left out.
    let left_out = match arm {
        second_records::Arm::Second => second.map(SecondRecords::files).unwrap_or_default(),
        _ => std::collections::BTreeSet::new(),
    };
    let (index, like) = match &set_aside_like {
        Some(saved) => {
            let (index, like) =
                fullest::setting_aside_like(index, saved, &left_out, matching.cut())?;
            fullest::print_like(&like);
            (index, "-set-aside-like")
        }
        None => (matching.index(index), ""),
    };
    let report = second_records::Report {
        index_seconds,
        ..second_records::search(
            &index,
            arm,
            padding.second_records.as_ref(),
            &queries,
            &matching,
            &harness.rungs(),
            jobs,
        )?
    };
    let path = harness
        .reports()
        .join(format!("second-records-{name}-{}{like}.json", arm.name()));
    write_json(&path, &report)?;
    println!(
        "{} queries, {} assets, {} postings ({} of second records); wrote {}",
        report.queries.len(),
        report.assets,
        report.postings,
        report.second_record_postings,
        path.display()
    );
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_scan_report_is_named_by_what_was_left_out_or_added() {
        let drawn = LeaveOut::Drawn {
            count: 3,
            seed: 2026,
        };

        assert_eq!(scan_report_name("set", None, ""), "scan-set.json");
        assert_eq!(
            scan_report_name("set", Some(&drawn), ""),
            "scan-set-leave-out-3-seed-2026.json"
        );
        assert_eq!(
            scan_report_name("set", Some(&drawn), "-copies-2"),
            "scale-scan-set-copies-2.json"
        );
    }
}
