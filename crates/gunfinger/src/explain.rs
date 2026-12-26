//! Evidence for the candidates retained in a fresh excerpt. The trace
//! keeps original ladder lines even when fitted counts decide confidence.

use std::path::Path;
use std::time::Duration;

use gunfinger_core::confidence::{Confidence, Evidence, Pass, Rule, WindowRule};
use gunfinger_core::decode::{Excerpt, decode};
use gunfinger_core::index::{AssetId, Index};
use gunfinger_core::profile::Profile;
use gunfinger_core::search::{
    Detection, MIN_HITS_TO_REFINE, Matcher, Options, Trace, WINDOW_SECONDS, WindowLine, trace_with,
};
use gunfinger_core::speed::Playback;
use gunfinger_core::timecode::{format_seconds, format_timecode};
use miette::{IntoDiagnostic, WrapErr};

use crate::catalog::{Catalog, Indexable, Source};
use crate::console::Console;
use crate::playback::PlaybackChoice;
use crate::report::Level;
use crate::style::Style;
use crate::table::span;

pub struct Request<'a> {
    pub audio: &'a Path,
    pub source: Source<'a>,
    pub at: Duration,
    pub around: Duration,
    pub playback: PlaybackChoice,
    pub matcher: Matcher,
    pub window_rule: Option<WindowRule>,
    /// Only assets whose path contains this, ignoring case.
    pub asset: Option<&'a str>,
    pub limit: usize,
    /// Also list each window's lines for the candidates' assets.
    pub windows: bool,
    pub style: Style,
    pub jobs: usize,
    pub console: &'a Console,
}

pub fn run(request: &Request) -> miette::Result<()> {
    std::fs::File::open(request.audio)
        .into_diagnostic()
        .wrap_err_with(|| format!("cannot read {}", request.audio.display()))?;
    let catalog = Catalog::open(
        Indexable::find(&request.source, request.console)?,
        request.matcher,
        request.console,
    )?;
    let start = on_window_grid(request.at.saturating_sub(request.around));
    let excerpt = Excerpt {
        start: Some(start),
        duration: Some(
            (request.at - start)
                .checked_add(request.around)
                .ok_or_else(|| miette::miette!("excerpt too long, reduce --around"))?,
        ),
    };
    let profile = Profile::CURRENT;
    let audio = decode(request.audio, profile.sample_rate, excerpt).into_diagnostic()?;
    let ladder = request.playback.rungs();
    let trace = trace_with(
        &catalog.index,
        &audio.samples,
        &profile,
        &ladder,
        request.jobs,
        Options {
            window_rule: request.window_rule,
            ..catalog.matcher.options()
        },
        |done, parts| {
            request
                .console
                .progress(format_args!("searching: {}%", 100 * done / parts));
        },
    );
    request.console.progress_done();

    let end = start.saturating_add(audio.duration());
    print_scope(request, start, end);
    let candidates = candidates(&trace.detections, &catalog.index, request.asset);
    if candidates.is_empty() {
        println!("{}", nothing_found(&catalog.index, request.asset));
    } else {
        print_candidates(
            request,
            &catalog.index,
            &trace,
            &candidates,
            start.as_secs_f64(),
        );
    }
    if request.windows {
        print_windows(request, &catalog.index, &trace, &candidates, start, end);
    }
    Ok(())
}

fn on_window_grid(start: Duration) -> Duration {
    let seconds = start.as_secs();
    Duration::from_secs(seconds - seconds % WINDOW_SECONDS as u64)
}

fn clock(time: Duration) -> String {
    let mut clock = format_timecode(time);
    if time.subsec_nanos() != 0 {
        let fraction = format!(".{:09}", time.subsec_nanos());
        clock.push_str(fraction.trim_end_matches('0'));
    }
    clock
}

fn print_scope(request: &Request, start: Duration, end: Duration) {
    let playback = request.playback.name();
    println!(
        "excerpt {}-{}   --at {}   playback {playback}",
        clock(start),
        clock(end),
        clock(request.at)
    );
    if request.playback == PlaybackChoice::Gaps {
        println!("For gaps, explain searches both ladders throughout the excerpt.");
    }
    if request.at >= end {
        println!("The requested time falls outside the decoded excerpt.");
    }
    println!("Candidates before grouping. A whole recording can give different matches.");
    let rule = request.matcher.pass().rule();
    if request.window_rule.is_some() {
        println!(
            "Each fit uses two grids of {WINDOW_SECONDS} s windows offset by {} s. Counts stay separate.",
            WINDOW_SECONDS / 2.0
        );
        println!(
            "Confident with at least {} hits in {} or more windows on either grid.",
            rule.min_hits, rule.min_windows
        );
        println!(
            "Possible from {} hits on the original grid.",
            rule.min_possible_hits
        );
    } else {
        println!(
            "Confident from {} hits in {} or more windows. Possible from {} hits.",
            rule.min_hits, rule.min_windows, rule.min_possible_hits
        );
    }
    println!();
}

fn print_candidates(
    request: &Request,
    index: &Index,
    trace: &Trace,
    candidates: &[usize],
    offset: f64,
) {
    for (rank, &candidate) in candidates.iter().enumerate().take(request.limit) {
        let detection = &trace.detections[candidate];
        let level = Level::from(detection.evidence.confidence());
        let label = match level {
            Level::Confident => request.style.green(level.label()),
            Level::Possible => request.style.yellow(level.label()),
            Level::Weak => request.style.dim(level.label()),
        };
        println!(
            "#{}  {label}  {}",
            rank + 1,
            index.asset(detection.asset).path
        );
        println!(
            "    mix {}   in track {}   {:+.2}% {}",
            span(
                offset + detection.start_seconds,
                offset + detection.end_seconds
            ),
            span(detection.track_start_seconds, detection.track_end_seconds),
            (detection.speed.0 - 1.0) * 100.0,
            playback_name(detection.playback)
        );
        println!(
            "{}",
            counts(detection.evidence, request.matcher, request.window_rule)
        );
    }
    if candidates.len() > request.limit {
        println!(
            "... and {} more (increase --limit to show them)",
            candidates.len() - request.limit
        );
    }
}

fn playback_name(playback: Playback) -> &'static str {
    match playback {
        Playback::Turntable => "turntable",
        Playback::KeyLocked => "key lock",
    }
}

fn print_windows(
    request: &Request,
    index: &Index,
    trace: &Trace,
    candidates: &[usize],
    start: Duration,
    end: Duration,
) {
    let mut taken_by = vec![None; trace.lines.len()];
    for (rank, &candidate) in candidates.iter().enumerate() {
        for &line in &trace.chains[candidate] {
            taken_by[line] = Some(rank + 1);
        }
    }
    let shown: Vec<AssetId> = candidates
        .iter()
        .take(request.limit)
        .map(|&candidate| trace.detections[candidate].asset)
        .collect();
    let wanted = request
        .asset
        .filter(|_| candidates.is_empty())
        .map(str::to_lowercase);
    let numbered: Vec<usize> = (0..trace.lines.len()).collect();
    for same_asset in numbered.chunk_by(|&a, &b| trace.lines[a].asset == trace.lines[b].asset) {
        let asset = trace.lines[same_asset[0]].asset;
        let path = &index.asset(asset).path;
        let listed = match &wanted {
            Some(wanted) => path.to_lowercase().contains(wanted),
            None => shown.contains(&asset),
        };
        if !listed {
            continue;
        }
        println!();
        println!(
            "{}",
            request.style.bold(&format!(
                "{path}: lines per window (first pass, original grid only)"
            ))
        );
        println!("{}", request.style.dim(&window_heading(end)));
        for same_window in
            same_asset.chunk_by(|&a, &b| trace.lines[a].window == trace.lines[b].window)
        {
            let mut ordered = same_window.to_vec();
            let shown = order_lines(&mut ordered, &taken_by, request.limit);
            for &line in ordered.iter().take(shown) {
                let chain = match taken_by[line] {
                    Some(rank) if rank > request.limit => format!("#{rank} (hidden)"),
                    Some(rank) => format!("#{rank}"),
                    None => String::from("-"),
                };
                println!("{}", window_line(&trace.lines[line], &chain, start, end));
            }
            if ordered.len() > shown {
                let more = amount((ordered.len() - shown) as u32, "more line");
                println!("{}", request.style.dim(&format!("    {more}")));
            }
        }
    }
}

/// Keep every listed candidate's line. Fill up to four rows with
/// other chains, then unchained lines in descending hit order.
fn order_lines(lines: &mut [usize], taken_by: &[Option<usize>], limit: usize) -> usize {
    lines.sort_by_key(|&line| taken_by[line].unwrap_or(usize::MAX));
    let listed = lines.partition_point(|&line| taken_by[line].is_some_and(|rank| rank <= limit));
    listed.max(4).min(lines.len())
}

fn window_heading(end: Duration) -> String {
    window_row(
        end,
        [
            "window",
            "hits from-to",
            "hits",
            "rung",
            "playback",
            "in track",
            "chain",
        ],
    )
}

fn window_row(end: Duration, fields: [&str; 7]) -> String {
    let [window, span, hits, rung, playback, track, chain] = fields;
    // Only the last window's end can carry a fraction.
    let stamp = format_timecode(end).len();
    let window_width = (stamp + 1 + clock(end).len()).max(13);
    let span_width = (2 * stamp + 1).max(13);
    let row = format!(
        "  {window:<window_width$} {span:<span_width$} {hits:>5} {rung:>7} {playback:<9} {track:<8}"
    );
    if row.len() + 1 + chain.len().max("chain".len()) > 80 {
        format!("{}\n    {chain}", row.trim_end())
    } else {
        format!("{row} {chain}")
    }
}

fn window_line(line: &WindowLine, chain: &str, start: Duration, end: Duration) -> String {
    let offset = start.as_secs_f64();
    let width = Duration::from_secs_f64(WINDOW_SECONDS);
    let window_start = start + width * line.window;
    let window_end = (window_start + width).min(end);
    window_row(
        end,
        [
            &format!("{}-{}", clock(window_start), clock(window_end)),
            &span(offset + line.start_seconds, offset + line.end_seconds),
            &line.hits.to_string(),
            &format!("{:+.2}%", (line.speed.0 - 1.0) * 100.0),
            playback_name(line.playback),
            &format_seconds(line.track_seconds),
            chain,
        ],
    )
}

/// Indexes of the detections strongest first, of matching assets only when
/// `asset` is given.
fn candidates(detections: &[Detection], index: &Index, asset: Option<&str>) -> Vec<usize> {
    let wanted = asset.map(str::to_lowercase);
    let mut candidates: Vec<usize> = (0..detections.len())
        .filter(|&candidate| {
            wanted.as_ref().is_none_or(|wanted| {
                index
                    .asset(detections[candidate].asset)
                    .path
                    .to_lowercase()
                    .contains(wanted)
            })
        })
        .collect();
    candidates.sort_by_key(|&candidate| std::cmp::Reverse(detections[candidate].evidence.hits));
    candidates
}

fn nothing_found(index: &Index, asset: Option<&str>) -> String {
    let Some(asset) = asset else {
        return String::from("no candidate retained in this excerpt");
    };
    let wanted = asset.to_lowercase();
    let matching = index
        .assets()
        .iter()
        .filter(|entry| entry.path.to_lowercase().contains(&wanted))
        .count();
    if matching == 0 {
        format!("no asset in the index has \"{asset}\" in its path")
    } else {
        let files = amount(matching as u32, "indexed file");
        format!("no candidate retained in this excerpt for {files} matching \"{asset}\"")
    }
}

fn counts(evidence: Evidence, matcher: Matcher, window_rule: Option<WindowRule>) -> String {
    let rule = evidence.pass.rule();
    let mut lines = Vec::new();
    let unrefined = matcher == Matcher::Fitted && evidence.pass == Pass::Ladder;
    if unrefined {
        // Ladder hits can't be subtracted from a fitted threshold.
        lines.push(format!(
            "    ladder    {} in {}   below {MIN_HITS_TO_REFINE} hits, no fit",
            amount(evidence.hits, "hit"),
            amount(evidence.windows, "window")
        ));
    } else {
        lines.push(grid_count(
            "original",
            evidence.hits,
            evidence.windows,
            rule,
        ));
    }
    if window_rule.is_some() {
        lines.push(match evidence.overlapping {
            Some(other) => grid_count("shifted", other.shifted_hits, other.shifted_windows, rule),
            None => String::from("    shifted   unavailable (no shifted counts in the trace)"),
        });
    }
    if !unrefined && evidence.confidence() == Confidence::Weak {
        let missing = rule.min_possible_hits - evidence.hits;
        lines.push(format!(
            "    needs {} on the original grid for possible",
            amount(missing, "more hit")
        ));
    }
    lines.join("\n")
}

fn grid_count(name: &str, hits: u32, windows: u32, rule: Rule) -> String {
    let mut missing = Vec::new();
    if hits < rule.min_hits {
        missing.push(amount(rule.min_hits - hits, "hit"));
    }
    if windows < rule.min_windows {
        missing.push(amount(rule.min_windows - windows, "window"));
    }
    let outcome = if missing.is_empty() {
        String::from("passes")
    } else {
        format!("short by {}", missing.join(", "))
    };
    format!(
        "    {name:<9} {} in {}   {outcome}",
        amount(hits, "hit"),
        amount(windows, "window")
    )
}

fn amount(n: u32, unit: &str) -> String {
    let plural = if n == 1 { "" } else { "s" };
    format!("{n} {unit}{plural}")
}

#[cfg(test)]
mod tests {
    use super::*;

    use gunfinger_core::confidence::Overlapping;

    fn shifted(hits: u32, windows: u32, shifted_hits: u32, shifted_windows: u32) -> Evidence {
        Evidence {
            pass: Pass::Fitted,
            overlapping: Some(Overlapping {
                rule: WindowRule::Shifted,
                hits: hits + shifted_hits,
                windows: windows + shifted_windows,
                shifted_hits,
                shifted_windows,
            }),
            ..Evidence::new(windows, hits)
        }
    }

    #[test]
    fn hour_long_clocks_align_with_the_heading_and_wrap_hidden_chains() {
        let start = Duration::from_secs(3600);
        let end = start + Duration::from_micros(9_000_125);
        let line = WindowLine {
            asset: AssetId(0),
            window: 0,
            start_seconds: 1.0,
            end_seconds: 8.0,
            track_seconds: 120.0,
            speed: gunfinger_core::speed::SpeedRatio(1.03),
            playback: Playback::Turntable,
            hits: 125,
        };
        let heading = window_heading(end);
        let row = window_line(&line, "#1", start, end);
        let hidden = window_line(&line, "#15 (hidden)", start, end);
        assert!(row.starts_with("  1:00:00-1:00:09.000125"));
        for (label, value) in [
            ("hits from-to", "1:00:01-1:00:08"),
            ("playback", "turntable"),
            ("in track", "2:00"),
            ("chain", "#1"),
        ] {
            assert_eq!(heading.find(label).unwrap(), row.find(value).unwrap());
        }
        assert!(hidden.ends_with("\n    #15 (hidden)"));
        let late = Duration::from_secs(36_000);
        let late_end = late + (end - start);
        let late_row = window_line(&line, "#1", late, late_end);
        let late_heading = window_heading(late_end);
        assert!(late_heading.ends_with("\n    chain") && late_row.ends_with("\n    #1"));
        for text in [heading, row, hidden, late_heading, late_row] {
            assert!(text.lines().all(|line| line.len() <= 80), "{text}");
        }
    }

    #[test]
    fn displayed_chains_take_priority_over_other_window_lines() {
        let ranks = [None, Some(6), Some(5), Some(4), Some(3), Some(2), Some(1)];
        let mut lines = [0, 1, 2, 3, 4, 5, 6];
        assert_eq!(order_lines(&mut lines, &ranks, 1), 4);
        assert_eq!(lines, [6, 5, 4, 3, 2, 1, 0]);
        assert_eq!(order_lines(&mut lines, &ranks, 5), 5);
    }

    #[test]
    fn each_grid_must_pass_on_its_own() {
        let evidence = shifted(240, 2, 239, 3);
        assert_eq!(evidence.confidence(), Confidence::Possible);
        assert_eq!(
            counts(evidence, Matcher::Fitted, Some(WindowRule::Shifted)),
            "    original  240 hits in 2 windows   short by 1 window\n    shifted   239 hits in 3 windows   short by 1 hit"
        );
        for (original, other, passes) in [(240, 239, 1), (239, 240, 1), (240, 240, 2)] {
            let evidence = shifted(original, 3, other, 3);
            assert_eq!(evidence.confidence(), Confidence::Confident);
            assert_eq!(
                counts(evidence, Matcher::Fitted, Some(WindowRule::Shifted))
                    .matches("passes")
                    .count(),
                passes
            );
        }
    }

    #[test]
    fn possible_uses_only_original_hits() {
        let evidence = shifted(59, 1, 150, 2);
        let text = counts(evidence, Matcher::Fitted, Some(WindowRule::Shifted));
        assert!(text.contains("59 hits in 1 window   short by 181 hits, 2 windows"));
        assert!(text.contains("needs 1 more hit on the original grid for possible"));
        assert!(
            !counts(
                shifted(60, 1, 59, 2),
                Matcher::Fitted,
                Some(WindowRule::Shifted)
            )
            .contains("needs")
        );
    }

    #[test]
    fn missing_counts_are_not_zeroes() {
        let ladder = Evidence::new(2, 9);
        let fitted = Evidence {
            pass: Pass::Fitted,
            ..ladder
        };
        let text = counts(ladder, Matcher::Fitted, Some(WindowRule::Shifted));
        assert!(text.contains("no fit") && text.contains("shifted   unavailable"));
        assert!(!text.contains("needs"));
        assert!(
            counts(fitted, Matcher::Fitted, Some(WindowRule::Shifted))
                .contains("no shifted counts")
        );
        assert!(!counts(fitted, Matcher::Fitted, None).contains("shifted"));
    }

    #[test]
    fn each_matcher_uses_its_own_threshold() {
        let fitted = Evidence {
            pass: Pass::Fitted,
            ..Evidence::new(4, 220)
        };
        assert!(counts(fitted, Matcher::Fitted, None).contains("short by 20 hits"));
        assert!(
            counts(Evidence::new(3, 199), Matcher::SinglePass, None).contains("short by 1 hit")
        );
        assert!(counts(Evidence::new(3, 200), Matcher::SinglePass, None).contains("passes"));
    }
}
