//! The window grid: does the same brief play change level only because of
//! where the 10 s windows fall on it?
//!
//! A query is held-out audio, then a brief play of an indexed track, then
//! held-out audio again, joined by cuts. The lead-in grows by one second
//! per offset, so the brief play slides across the window grid in 1 s
//! steps while every sample of it, and the context around it, stays the
//! same. Lengths and source positions vary too.
//!
//! Rules are compared offline on the same detections: the frozen rule (200
//! hits in 3 windows) and a minimum aligned span in seconds instead of 3
//! windows, which does not depend on the grid.
//!
//! Under `--engine invariant` (brief 128) the invariant engine searches the
//! same queries in place of the ladder, under its own rule, and
//! `--chain-windows` and `--break-lines` (with `--second-grid`) record its
//! evidence as they do for `mixes`. The printed summary's columns of
//! minimum spans keep the ladder's hits and do not apply to it; its
//! levels do.

use std::collections::BTreeSet;
use std::path::{Path, PathBuf};

use gunfinger_core::confidence::Confidence;
use gunfinger_core::indexing::load_records;
use gunfinger_core::library::Library;
use gunfinger_core::parallel::map_in_order;
use gunfinger_core::speed::Rung;
use gunfinger_core::store::{PeakRecord, PeakStore};
use serde::{Deserialize, Serialize};

use crate::clusters::Clusters;
use crate::invariant::in_place::Records;
use crate::invariant::variant::{Made, Panel};
use crate::matching::Matching;
use crate::mixes::{
    MixFound, PlannedMix, PlannedPlay, Pools, Searcher, SweepIndex, draw_unused, search_mix,
    sweep_index,
};
use crate::padding::Padding;
use crate::rng::Rng;
use crate::scoring::{Level, evidence};
use crate::shared::Roots;
use crate::titles::SameTitles;
use crate::verifier::Verifier;

const LENGTHS: [f64; 6] = [10.0, 15.0, 20.0, 25.0, 30.0, 40.0];
/// Offsets of the brief play from the window grid, in seconds.
const OFFSETS: u32 = 10;
/// Indexed tracks, and source positions in each.
const TRACKS: usize = 8;
const POSITIONS: usize = 2;
/// Held-out audio before the brief play (plus the offset) and after it.
const LEAD_IN_SECONDS: f64 = 30.0;
const TAIL_SECONDS: f64 = 20.0;
const SPEED_RANGE: f64 = 0.06;
/// Minimum aligned spans tried in place of 3 windows, in seconds.
pub const SPANS: [f64; 3] = [10.0, 15.0, 20.0];

/// One brief play to slide: a track, a place in it, a speed, and the
/// held-out tracks around it.
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct Brief {
    pub asset: String,
    pub source_start_seconds: f64,
    pub speed: f64,
    pub before: String,
    pub before_ends_at_seconds: f64,
    pub after: String,
    pub after_starts_at_seconds: f64,
}

#[derive(Serialize, Deserialize)]
pub struct GridReport {
    pub seed: u64,
    pub ladder: String,
    /// Under `--engine invariant`, the invariant engine's profile and rule.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub invariant: Option<Made>,
    pub indexed_assets: usize,
    pub briefs: Vec<Brief>,
    pub queries: Vec<GridQuery>,
}

#[derive(Serialize, Deserialize)]
pub struct GridQuery {
    /// Index into `briefs`.
    pub brief: usize,
    pub seconds: f64,
    pub offset_seconds: u32,
    /// The brief play's level under the frozen rule: `confident`,
    /// `possible`, `weak` or `none`.
    pub level: Level,
    /// Detections of the brief play's cluster, or of a file judged to
    /// carry its title, that overlap it.
    pub matching: Vec<MixFound>,
    /// Confident detections that match no play.
    pub wrong_confident: usize,
    /// Confident detections that match a play only through a file judged
    /// to carry its title (ADR 0022).
    #[serde(default, skip_serializing_if = "crate::titles::no_credits")]
    pub same_title: usize,
    pub strongest_false_hits: u32,
    /// With `--verify`: every detection that matches no play.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub false_candidates: Vec<MixFound>,
}

pub struct Options<'a> {
    pub seed: u64,
    /// The files credited to another recording's title (ADR 0022).
    pub same_titles: &'a SameTitles,
    /// Where the seed's sweep panel is kept (`Plan::for_seed`).
    pub panels: &'a Path,
    pub ladder_name: &'a str,
    pub ladder: &'a [Rung],
    pub matching: &'a Matching,
    /// The index's records: the corpus's alone, as `grid` takes no other
    /// library.
    pub padding: &'a Padding,
    /// Measure every detection with the peak verifier.
    pub verify: bool,
    /// The invariant engine's records, under `--engine invariant`: it
    /// searches in place of the ladder.
    pub invariant: Option<&'a Records>,
    pub jobs: usize,
}

pub fn run(
    library: &Library,
    store: &PeakStore,
    clusters: &Clusters,
    work: &Path,
    options: &Options,
) -> Result<GridReport, String> {
    let SweepIndex {
        records,
        held_out,
        index,
    } = sweep_index(
        load_records(
            library,
            store,
            &options.matching.profile(),
            &BTreeSet::new(),
        )
        .0,
        clusters,
        options.seed,
        options.panels,
        options.matching,
        options.padding,
        &BTreeSet::new(),
    )?;
    options.same_titles.warn_outside(&index, &held_out);
    let verifier = options.verify.then(|| Verifier::new(&records, None));
    let pools = Pools::new(&records, &held_out);
    let briefs = draw_briefs(&pools, clusters, &mut Rng::new(options.seed))
        .ok_or("the library has too few long tracks for the grid")?;
    let dir = work.join("grid").join(format!("seed-{}", options.seed));
    let mut planned: Vec<(usize, f64, u32, PlannedMix, PathBuf)> = Vec::new();
    for (number, brief) in briefs.iter().enumerate() {
        for seconds in LENGTHS {
            for offset in 0..OFFSETS {
                let name = format!("{number:02}-{seconds:02.0}s-{offset}");
                let path = dir.join(format!("{name}.mp3"));
                let mix = query(&name, brief, seconds, offset);
                planned.push((number, seconds, offset, mix, path));
            }
        }
    }
    let in_place = options
        .invariant
        .map(|records| records.in_place(&index))
        .transpose()?;
    let searcher = Searcher {
        index: &index,
        ladder: options.ladder,
        matching: options.matching,
        in_place: in_place.as_ref(),
        verifier: verifier.as_ref(),
        fault: None,
    };
    let queries = map_in_order(
        &planned,
        options.jobs,
        |(number, seconds, offset, mix, path)| {
            let roots = Roots {
                library: &library.root,
                other: None,
            };
            let result = search_mix(mix, path, &roots, clusters, options.same_titles, &searcher)?;
            let brief = &result.score.plays[1];
            Ok(GridQuery {
                brief: *number,
                seconds: *seconds,
                offset_seconds: *offset,
                level: brief.level,
                matching: matching_the_play(
                    &result.detections,
                    &brief.truth,
                    clusters,
                    options.same_titles,
                ),
                wrong_confident: result.score.wrong_confident.len(),
                same_title: result.score.same_title,
                strongest_false_hits: result
                    .score
                    .false_candidates
                    .first()
                    .map_or(0, |found| found.hits),
                false_candidates: if verifier.is_some() {
                    result.score.false_candidates.clone()
                } else {
                    Vec::new()
                },
            })
        },
    );
    let invariant = match options.invariant {
        Some(_) => {
            let panel = options
                .panels
                .join(format!("sweep-seed-{}.json", options.seed));
            Some(Made::of_run("grid", Panel::file(&panel)?))
        }
        None => None,
    };
    Ok(GridReport {
        seed: options.seed,
        ladder: options.ladder_name.to_owned(),
        invariant,
        indexed_assets: index.assets().len(),
        briefs,
        queries: queries
            .into_iter()
            .collect::<Result<Vec<GridQuery>, String>>()?,
    })
}

/// `TRACKS` indexed tracks from distinct clusters at `POSITIONS` places
/// each, every one between two different held-out tracks.
fn draw_briefs(pools: &Pools, clusters: &Clusters, rng: &mut Rng) -> Option<Vec<Brief>> {
    let mut tracks_used = BTreeSet::new();
    let mut briefs = Vec::new();
    for _ in 0..TRACKS {
        let track = draw_unused(&pools.indexed, &mut tracks_used, clusters, rng)?;
        for _ in 0..POSITIONS {
            let mut context_used = BTreeSet::new();
            let before = draw_unused(&pools.held_out, &mut context_used, clusters, rng)?;
            let after = draw_unused(&pools.held_out, &mut context_used, clusters, rng)?;
            let speed = 1.0 + (2.0 * rng.unit() - 1.0) * SPEED_RANGE;
            let longest = LENGTHS[LENGTHS.len() - 1] * speed;
            let in_track = |record: &PeakRecord, needed: f64, rng: &mut Rng| {
                let duration = record.header.duration_seconds;
                let earliest = 0.15 * duration;
                let latest = 0.85 * duration - needed;
                earliest + rng.unit() * (latest - earliest).max(0.0)
            };
            let lead_in = LEAD_IN_SECONDS + f64::from(OFFSETS);
            briefs.push(Brief {
                asset: track.header.source.path.clone(),
                source_start_seconds: in_track(track, longest, rng),
                speed,
                before: before.header.source.path.clone(),
                before_ends_at_seconds: in_track(before, lead_in, rng) + lead_in,
                after: after.header.source.path.clone(),
                after_starts_at_seconds: in_track(after, TAIL_SECONDS, rng),
            });
        }
    }
    Some(briefs)
}

/// The query for `brief` played for `seconds`, starting `offset` seconds
/// after a window boundary. The lead-in always ends at the same place in
/// its track, so only the grid moves.
fn query(name: &str, brief: &Brief, seconds: f64, offset: u32) -> PlannedMix {
    let lead_in = LEAD_IN_SECONDS + f64::from(offset);
    let cut = |asset: &str, source_start_seconds, speed, start_seconds, end_seconds| PlannedPlay {
        asset: asset.to_owned(),
        held_out: true,
        source_start_seconds,
        speed,
        start_seconds,
        end_seconds,
        fade_in_seconds: 0.0,
        fade_out_seconds: 0.0,
        bass_cut_until: None,
        bass_cut_from: None,
        ride: None,
        gain_db: 0.0,
        scenario: None,
        side: None,
        drop_seconds: None,
        key_locked: false,
        left_out: false,
    };
    let end = lead_in + seconds;
    PlannedMix {
        name: name.to_owned(),
        seconds: end + TAIL_SECONDS,
        plays: vec![
            cut(
                &brief.before,
                brief.before_ends_at_seconds - lead_in,
                1.0,
                0.0,
                lead_in,
            ),
            PlannedPlay {
                held_out: false,
                ..cut(
                    &brief.asset,
                    brief.source_start_seconds,
                    brief.speed,
                    lead_in,
                    end,
                )
            },
            cut(
                &brief.after,
                brief.after_starts_at_seconds,
                1.0,
                end,
                end + TAIL_SECONDS,
            ),
        ],
    }
}

/// Whether any matching detection is confident when `min_span` seconds
/// between its first and last hit replace the 3-window minimum; `None` is
/// the frozen rule.
pub fn confident_under(matching: &[MixFound], min_span: Option<f64>) -> bool {
    matching.iter().any(|found| match min_span {
        None => found.confidence() == Confidence::Confident,
        Some(span) => {
            found.hits
                >= evidence(found.windows, found.hits, found.fitted)
                    .pass
                    .rule()
                    .min_hits
                && found.end_seconds - found.start_seconds >= span
        }
    })
}

pub fn print_summary(report: &GridReport) {
    println!(
        "window grid, seed {}, {} ladder: {} brief plays slid over {OFFSETS} offsets",
        report.seed,
        report.ladder,
        report.briefs.len()
    );
    let wrong: usize = report
        .queries
        .iter()
        .map(|query| query.wrong_confident)
        .sum();
    let strongest_false = report
        .queries
        .iter()
        .map(|query| query.strongest_false_hits)
        .max()
        .unwrap_or(0);
    let same_title: usize = report.queries.iter().map(|query| query.same_title).sum();
    println!("wrong confident: {wrong}; strongest false candidate {strongest_false} hits");
    println!("same-title credits (ADR 0022): {same_title} confident");
    let rules: Vec<(String, Option<f64>)> = std::iter::once((String::from("3 windows"), None))
        .chain(
            SPANS
                .iter()
                .map(|&span| (format!("span {span:.0} s"), Some(span))),
        )
        .collect();
    print!("{:>7} {:>10}", "length", "possible+");
    for (name, _) in &rules {
        print!(" {:>22}", format!("confident ({name})"));
    }
    println!();
    for seconds in LENGTHS {
        let here: Vec<&GridQuery> = report
            .queries
            .iter()
            .filter(|query| query.seconds == seconds)
            .collect();
        let possible = here
            .iter()
            .filter(|query| query.level >= Level::Possible)
            .count();
        print!("{seconds:>6.0}s {possible:>5}/{:<4}", here.len());
        for (_, rule) in &rules {
            let confident = here
                .iter()
                .filter(|query| confident_under(&query.matching, *rule))
                .count();
            // Brief plays whose verdict changes with the offset alone.
            let flipping = (0..report.briefs.len())
                .filter(|&brief| {
                    let verdicts: BTreeSet<bool> = here
                        .iter()
                        .filter(|query| query.brief == brief)
                        .map(|query| confident_under(&query.matching, *rule))
                        .collect();
                    verdicts.len() > 1
                })
                .count();
            print!(
                " {:>22}",
                format!("{confident}/{}, {flipping} flip", here.len())
            );
        }
        println!();
    }
}

/// The detections that overlap `play` and name its title: its
/// recording's files, or those judged to carry the same title (ADR 0022).
fn matching_the_play(
    detections: &[MixFound],
    play: &PlannedPlay,
    clusters: &Clusters,
    titles: &SameTitles,
) -> Vec<MixFound> {
    let cluster = clusters.cluster_of(&play.asset);
    let accepted: BTreeSet<String> = titles
        .credited(clusters, &cluster)
        .into_iter()
        .chain(cluster)
        .collect();
    detections
        .iter()
        .filter(|found| {
            accepted.contains(&found.asset)
                && found.start_seconds < play.end_seconds
                && play.start_seconds < found.end_seconds
        })
        .cloned()
        .collect()
}

#[cfg(test)]
mod tests {
    use super::*;

    fn brief() -> Brief {
        Brief {
            asset: String::from("a.mp3"),
            source_start_seconds: 60.0,
            speed: 1.03,
            before: String::from("b.mp3"),
            before_ends_at_seconds: 100.0,
            after: String::from("c.mp3"),
            after_starts_at_seconds: 30.0,
        }
    }

    fn found(asset: &str, start_seconds: f64, end_seconds: f64) -> MixFound {
        MixFound {
            asset: asset.to_owned(),
            start_seconds,
            end_seconds,
            track_start_seconds: 60.0,
            speed: 1.03,
            windows: 3,
            hits: 300,
            fitted: true,
            invariant: false,
            verified: None,
            counted: None,
            overlapping: None,
        }
    }

    #[test]
    fn a_detection_of_a_file_with_the_plays_title_matches_it() {
        let mix = query("q", &brief(), 20.0, 0);
        let play = &mix.plays[1];
        let (start, end) = (play.start_seconds, play.end_seconds);
        let clusters = Clusters {
            criterion: String::new(),
            duplicates: vec![vec![String::from("a.mp3"), String::from("a-rip.mp3")]],
            pairs: Vec::new(),
            cut_links: Vec::new(),
        };
        let titles = SameTitles::parse("same-title\ta.mp3\ta-version.opus\n").unwrap();
        let detections = [
            found("a-rip.mp3", start, end),
            found("a-version.opus", start + 2.0, end),
            found("a-version.opus", end + 5.0, end + 30.0),
            found("unrelated.opus", start, end),
        ];

        let matching = matching_the_play(&detections, play, &clusters, &titles);
        let unjudged = matching_the_play(&detections, play, &clusters, &SameTitles::default());

        let names = |found: &[MixFound]| -> Vec<(String, f64)> {
            found
                .iter()
                .map(|found| (found.asset.clone(), found.start_seconds))
                .collect()
        };
        assert_eq!(
            names(&matching),
            [
                (String::from("a-rip.mp3"), start),
                (String::from("a-version.opus"), start + 2.0),
            ]
        );
        assert_eq!(names(&unjudged), [(String::from("a-rip.mp3"), start)]);
    }

    #[test]
    fn sliding_moves_the_brief_play_on_the_grid_and_nothing_else() {
        let first = query("q", &brief(), 20.0, 0);
        let slid = query("q", &brief(), 20.0, 7);

        let played = |mix: &PlannedMix| {
            let play = &mix.plays[1];
            (
                play.source_start_seconds,
                play.end_seconds - play.start_seconds,
            )
        };
        assert_eq!(played(&first), played(&slid));
        assert_eq!(
            slid.plays[1].start_seconds - first.plays[1].start_seconds,
            7.0
        );
        for mix in [&first, &slid] {
            let lead_in = &mix.plays[0];
            assert!((lead_in.source_at(lead_in.end_seconds) - 100.0).abs() < 1e-9);
            assert_eq!(mix.plays[2].start_seconds, mix.plays[1].end_seconds);
        }
    }

    #[test]
    fn a_span_rule_ignores_the_window_count() {
        let found = MixFound {
            asset: String::from("a.mp3"),
            start_seconds: 31.0,
            end_seconds: 47.0,
            track_start_seconds: 0.0,
            speed: 1.0,
            windows: 2,
            hits: 450,
            fitted: false,
            invariant: false,
            verified: None,
            counted: None,
            overlapping: None,
        };

        assert!(!confident_under(std::slice::from_ref(&found), None));
        assert!(confident_under(std::slice::from_ref(&found), Some(15.0)));
        assert!(!confident_under(std::slice::from_ref(&found), Some(20.0)));
    }
}
