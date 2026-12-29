//! The second pass (`Matcher::Fitted`): each candidate's span is analysed
//! again with one STFT at its fitted speed, and its hits are counted against
//! that asset alone, in every posting list (also those
//! `Index::skipping_fullest` keeps from the first pass).
//!
//! The ladder sees a play on the rung nearest its speed, up to half a step
//! away. A clean render 0.1-0.25% from its rung keeps two thirds of the
//! hashes it keeps at its own speed (experiment 0021). Chance alignments
//! have no speed to return to.
//!
//! The speed is fitted to the chain's lines on rungs next to its strongest
//! line's, so that a chance line linked from far away cannot pull it
//! (experiment 0020). Hits are counted per 10 s window as in the first pass:
//! the densest cluster of offsets near the alignment, when it has enough
//! hits.

mod fit;

use std::ops::{Range, RangeBounds};

pub use fit::MIN_HITS_TO_FIT;

use super::chains::{chain_speed, speed_estimate, without_weak_ends};
use super::lines::{LINE_SPAN_FRAMES, Line, MIN_LINE_HITS, WINDOW_SECONDS};
use super::{Chained, Detection, Options, Search, SecondPassFit};
use crate::buffer::Buffer;
use crate::confidence::{Evidence, Overlapping, Pass, WindowRule};
use crate::hash;
use crate::index::Index;
use crate::parallel::SearchControl;
use crate::profile::Profile;
use crate::spectrogram::Signal;
use crate::speed::{self, Playback, Rung, SpeedRatio};

/// Candidates with fewer first-pass hits are left as they are: weak either
/// way, and most of a query's candidates.
pub const MIN_HITS_TO_REFINE: u32 = 10;
/// The span analysed reaches this far beyond the candidate's first and last
/// hit, where the ladder may have seen too few hits for a line.
const MARGIN_SECONDS: f64 = WINDOW_SECONDS;
/// Hits are looked for this far either side of the alignment, to follow a
/// play whose speed wanders.
const SEARCH_FRAMES: f64 = 24.0;
/// Lines on rungs this far from the strongest line's take part in the fit.
const RUNG_REACH: f64 = 1.5 * speed::STEP;

/// With `Options::speed_per_stretch`: windows measured again together at
/// their own speed.
const STRETCH_WINDOWS: u32 = 3;
/// A stretch whose speed is closer than this to the fitted speed keeps its
/// first measurement; at 0.05% about 90% of hashes survive (experiment
/// 0001).
const MIN_SPEED_CORRECTION: f64 = 0.0005;
/// Analysis around a stretch reaches this far beyond it, for the peaks'
/// neighbourhoods and the anchors' target zones.
const STRETCH_MARGIN_FRAMES: f64 = 100.0;

/// Measures each detection with at least `MIN_HITS_TO_REFINE` hits again at
/// its fitted speed; each detection comes with the indexes in `lines` of
/// its chain's lines, and keeps them. Refined evidence is `Pass::Fitted`; a
/// candidate with no window of hits there is dropped. With
/// `speed_per_stretch`, each stretch of `STRETCH_WINDOWS` windows whose
/// hits drift from the fitted speed is measured again at its own. Returns
/// the detections in the order given. With `trim_weak_ends`, boundaries
/// leave out weak windows at either end.
pub(super) fn refine(
    search: &Search,
    samples: Signal,
    lines: &[Line],
    chained: Vec<Chained>,
) -> Vec<Chained> {
    let refined = search.control.map(
        &chained,
        search.jobs,
        || (),
        |(), chained| {
            let detection = &chained.detection;
            if detection.evidence.hits < MIN_HITS_TO_REFINE {
                return Some(detection.clone());
            }
            let chain: Vec<&Line> = chained.lines.iter().map(|&line| &lines[line]).collect();
            at_fitted_speed(
                search.control,
                search.index,
                samples,
                search.profile,
                detection,
                &chain,
                search.options,
            )
        },
    );
    chained
        .into_iter()
        .zip(refined)
        .filter_map(|(chained, refined)| {
            refined.map(|detection| Chained {
                detection,
                lines: chained.lines,
            })
        })
        .collect()
}

/// One hit near the alignment: its window, its distance from the alignment
/// in reference frames, and its query frame.
#[derive(Clone, Copy)]
struct Hit {
    window: u32,
    deviation: f64,
    query_frame: f64,
}

/// A window's densest run of hits near an alignment.
#[derive(Clone)]
struct Measured {
    window: u32,
    hits: u32,
    /// Query frames of the first and last hit and their hit-weighted mean.
    first: f64,
    last: f64,
    centre: f64,
    /// The mean deviation from the alignment.
    deviation: f64,
    /// Reference frames of the first and last hit, on the alignment moved
    /// by the deviation.
    reference_first: f64,
    reference_last: f64,
}

/// Where a candidate is measured: a straight alignment of reference frames
/// against query frames, and the playback.
#[derive(Clone, Copy)]
struct Alignment {
    speed: f64,
    /// A query frame and the reference frame it aligns with.
    query: f64,
    reference: f64,
    playback: Playback,
}

impl Alignment {
    fn at(&self, query_frame: f64) -> f64 {
        self.reference + self.speed * (query_frame - self.query)
    }

    fn rung(&self) -> Rung {
        match self.playback {
            Playback::Turntable => Rung::Turntable(SpeedRatio(self.speed)),
            Playback::KeyLocked => Rung::KeyLocked(SpeedRatio(self.speed)),
        }
    }
}

fn at_fitted_speed(
    control: &SearchControl,
    index: &Index,
    samples: Signal,
    profile: &Profile,
    detection: &Detection,
    chain: &[&Line],
    options: Options,
) -> Option<Detection> {
    let playback = detection.playback;
    let strongest = chain
        .iter()
        .filter(|line| line.playback == playback)
        .max_by_key(|line| line.hits)?;
    let near: Vec<&Line> = chain
        .iter()
        .copied()
        .filter(|line| line.playback == playback)
        .filter(|line| (line.speed - strongest.speed).abs() <= RUNG_REACH)
        .collect();
    let fitted = Alignment {
        speed: chain_speed(&near),
        query: strongest.centre(),
        reference: strongest.reference_frame_at(strongest.centre()),
        playback,
    };

    // The chain's first and last hits: the detection's boundaries unless
    // they were trimmed.
    let start_seconds = profile.seconds(chain[0].first);
    let end_seconds = profile.seconds(chain[chain.len() - 1].last);
    let rate = f64::from(profile.sample_rate);
    let first_sample = ((start_seconds - MARGIN_SECONDS).max(0.0) * rate) as usize;
    let last_sample = (((end_seconds + MARGIN_SECONDS) * rate) as usize).min(samples.len());
    if first_sample >= last_sample {
        return None;
    }
    let candidate = Candidate {
        control,
        index,
        samples,
        profile,
        detection,
        span: first_sample..last_sample,
        shift: options.grid.shift_frames(profile),
    };
    let mut hits = candidate.hits_near(fitted, candidate.span.clone(), .., SEARCH_FRAMES);
    if control.stopped() {
        return None;
    }
    let overlapping = options
        .window_rule
        .filter(|_| {
            options.second_pass_fit == SecondPassFit::ChainSpeed && !options.speed_per_stretch
        })
        .map(|rule| overlapping(rule, &hits, candidate.shift, profile.frames(WINDOW_SECONDS)));
    let measured = measure(&mut hits, fitted);
    let (fitted, mut measured) = fit::refit(
        options.second_pass_fit,
        speed_estimate(&near),
        &candidate,
        fitted,
        measured,
    );
    if options.speed_per_stretch {
        measured = per_stretch(&candidate, fitted, measured);
    }
    if measured.is_empty() {
        return None;
    }
    let ends = if options.trim_weak_ends {
        without_weak_ends(&measured, |line| line.hits)
    } else {
        0..measured.len()
    };
    let (opening, closing) = (&measured[ends.start], &measured[ends.end - 1]);
    Some(Detection {
        asset: detection.asset,
        start_seconds: profile.seconds(opening.first),
        end_seconds: profile.seconds(closing.last),
        track_start_seconds: profile.seconds(opening.reference_first.max(0.0)),
        track_end_seconds: profile.seconds(closing.reference_last.max(0.0)),
        speed: SpeedRatio(fitted.speed),
        playback,
        evidence: Evidence {
            windows: measured.len() as u32,
            hits: measured.iter().map(|line| line.hits).sum(),
            pass: Pass::Fitted,
            counted: None,
            overlapping,
        },
    })
}

/// A candidate being measured again: its detection, the audio, the span
/// of samples analysed and the grid's shift (`Grid::shift_frames`): a hit
/// at query frame `f` counts in window `(f + shift) / W`, as in the first
/// pass.
struct Candidate<'a> {
    control: &'a SearchControl<'a>,
    index: &'a Index,
    samples: Signal<'a>,
    profile: &'a Profile,
    detection: &'a Detection,
    span: Range<usize>,
    shift: f64,
}

impl Candidate<'_> {
    /// The hits of the detection's asset within `reach` frames of
    /// `alignment`, analysing `samples[span]` at its speed; only anchors in
    /// `windows` count.
    fn hits_near(
        &self,
        alignment: Alignment,
        span: Range<usize>,
        windows: impl RangeBounds<u32>,
        reach: f64,
    ) -> Buffer<'_, Hit> {
        let Candidate {
            index,
            samples,
            profile,
            detection,
            shift,
            ..
        } = *self;
        let rate = f64::from(profile.sample_rate);
        #[cfg(test)]
        self.control.visit("fit");
        let points = alignment.rung().points_until(
            self.control,
            samples.slice(span.clone()),
            profile,
            0..usize::MAX,
        );
        let start_frame = profile.frames(span.start as f64 / rate);
        let window_frames = profile.frames(WINDOW_SECONDS);
        let mut hits = Buffer::new(self.control.budget.as_ref(), "fitted hits");
        for anchor_point in 0..points.len() {
            if self.control.stopped() {
                hits.clear();
                return hits;
            }
            let query_frame = start_frame + points[anchor_point].frame / alignment.speed;
            let window = ((query_frame + shift) / window_frames) as u32;
            if !windows.contains(&window) {
                continue;
            }
            let expected = alignment.at(query_frame);
            for target in hash::targets(&points, anchor_point).take(hash::FAN_OUT) {
                let hash = hash::pair_hash(points[anchor_point], points[target]);
                let all = index.postings(hash);
                let postings = if all.len() <= 64 {
                    all
                } else {
                    index.postings_for_asset(hash, detection.asset)
                };
                for posting in postings {
                    if self.control.stopped() {
                        hits.clear();
                        return hits;
                    }
                    let deviation = f64::from(posting.frame()) - expected;
                    let near = posting.asset() == detection.asset && deviation.abs() <= reach;
                    if !near {
                        continue;
                    }
                    if !hits.push(Hit {
                        window,
                        deviation,
                        query_frame,
                    }) {
                        hits.clear();
                        return hits;
                    }
                }
            }
        }
        hits
    }
}

/// Each window's densest run of hits, when it has enough hits, in window
/// order.
fn measure(hits: &mut [Hit], alignment: Alignment) -> Vec<Measured> {
    hits.sort_unstable_by(|a, b| {
        a.window
            .cmp(&b.window)
            .then(a.deviation.total_cmp(&b.deviation))
    });
    hits.chunk_by(|a, b| a.window == b.window)
        .map(|window| &window[densest(window)])
        .filter(|line| line.len() >= MIN_LINE_HITS)
        .map(|line| {
            let count = line.len() as f64;
            let deviation = line.iter().map(|hit| hit.deviation).sum::<f64>() / count;
            let first = line
                .iter()
                .map(|hit| hit.query_frame)
                .fold(f64::INFINITY, f64::min);
            let last = line
                .iter()
                .map(|hit| hit.query_frame)
                .fold(f64::NEG_INFINITY, f64::max);
            Measured {
                window: line[0].window,
                hits: line.len() as u32,
                first,
                last,
                centre: line.iter().map(|hit| hit.query_frame).sum::<f64>() / count,
                deviation,
                reference_first: alignment.at(first) + deviation,
                reference_last: alignment.at(last) + deviation,
            }
        })
        .collect()
}

/// The windows of `hits` that `measure` counts on the grid whose shift is
/// `shift` and on the grid half a window later, and the hits of their
/// densest runs: both grids together, each hit counted once, and the second
/// grid alone (`Overlapping`, read by `rule`). The windows are assigned as
/// `hits_near` assigns them, so the first grid's are `measure`'s.
fn overlapping(rule: WindowRule, hits: &[Hit], shift: f64, window_frames: f64) -> Overlapping {
    let mut counted = vec![false; hits.len()];
    let mut windows = 0;
    let (mut shifted_windows, mut shifted_hits) = (0, 0);
    for (grid, grid_shift) in [shift, shift + window_frames / 2.0].into_iter().enumerate() {
        let mut order: Vec<(u32, usize)> = hits
            .iter()
            .enumerate()
            .map(|(i, hit)| (((hit.query_frame + grid_shift) / window_frames) as u32, i))
            .collect();
        order.sort_unstable_by(|a, b| {
            a.0.cmp(&b.0)
                .then(hits[a.1].deviation.total_cmp(&hits[b.1].deviation))
        });
        for window in order.chunk_by(|a, b| a.0 == b.0) {
            let run = densest_by(window.len(), |k| hits[window[k].1].deviation);
            if run.len() >= MIN_LINE_HITS {
                windows += 1;
                if grid == 1 {
                    shifted_windows += 1;
                    shifted_hits += run.len() as u32;
                }
                for &(_, i) in &window[run] {
                    counted[i] = true;
                }
            }
        }
    }
    Overlapping {
        rule,
        windows,
        hits: counted.iter().filter(|&&counted| counted).count() as u32,
        shifted_windows,
        shifted_hits,
    }
}

/// Measures each stretch of `STRETCH_WINDOWS` windows again at its own
/// speed and alignment, fitted to the drift of the deviations in it and
/// the window either side, when that speed is `MIN_SPEED_CORRECTION` or
/// more from the fitted one. The new measurement replaces the first, more
/// hits or fewer. `measured` is in window order.
fn per_stretch(candidate: &Candidate, fitted: Alignment, measured: Vec<Measured>) -> Vec<Measured> {
    let (profile, span) = (candidate.profile, &candidate.span);
    let Some(first_window) = measured.first().map(|line| line.window) else {
        return measured;
    };
    let last_window = measured[measured.len() - 1].window;
    let window_frames = profile.frames(WINDOW_SECONDS);
    let hop = profile.hop as f64;
    let mut result = Vec::with_capacity(measured.len());
    let mut stretch_start = first_window;
    while stretch_start <= last_window {
        let stretch = stretch_start..stretch_start + STRETCH_WINDOWS;
        stretch_start = stretch.end;
        let fit: Vec<&Measured> = measured
            .iter()
            .filter(|line| line.window + 1 >= stretch.start && line.window <= stretch.end)
            .collect();
        let kept = measured
            .iter()
            .filter(|line| stretch.contains(&line.window));
        let Some(local) = drift(&fit, fitted)
            .filter(|local| (local.speed - fitted.speed).abs() >= MIN_SPEED_CORRECTION)
        else {
            result.extend(kept.map(Measured::clone));
            continue;
        };
        let around = |window: u32, margin: f64| {
            let frame = f64::from(window) * window_frames - candidate.shift + margin;
            ((frame.max(0.0) * hop) as usize).clamp(span.start, span.end)
        };
        let samples_span = around(stretch.start, -STRETCH_MARGIN_FRAMES)
            ..around(stretch.end, STRETCH_MARGIN_FRAMES);
        if samples_span.is_empty() {
            result.extend(kept.map(Measured::clone));
            continue;
        }
        let mut hits = candidate.hits_near(local, samples_span, stretch, SEARCH_FRAMES);
        result.extend(measure(&mut hits, local));
    }
    result
}

/// The alignment through the hit-weighted deviations of `lines` from
/// `fitted`: its slope added to the fitted speed. `None` without two
/// windows to fit.
fn drift(lines: &[&Measured], fitted: Alignment) -> Option<Alignment> {
    if lines.len() < 2 {
        return None;
    }
    let total: f64 = lines.iter().map(|line| f64::from(line.hits)).sum();
    let mean = |value: &dyn Fn(&Measured) -> f64| {
        lines
            .iter()
            .map(|line| f64::from(line.hits) * value(line))
            .sum::<f64>()
            / total
    };
    let centre = mean(&|line| line.centre);
    let deviation = mean(&|line| line.deviation);
    let variance = mean(&|line| (line.centre - centre).powi(2));
    if variance <= 0.0 {
        return None;
    }
    let slope = mean(&|line| (line.centre - centre) * (line.deviation - deviation)) / variance;
    Some(Alignment {
        speed: fitted.speed + slope,
        query: centre,
        reference: fitted.at(centre) + deviation,
        playback: fitted.playback,
    })
}

/// The index range of the largest run of hits (sorted by deviation) whose
/// deviations lie within `LINE_SPAN_FRAMES`.
fn densest(hits: &[Hit]) -> Range<usize> {
    densest_by(hits.len(), |i| hits[i].deviation)
}

/// `densest` over `len` hits sorted by deviation, the `i`th's `deviation(i)`.
fn densest_by(len: usize, deviation: impl Fn(usize) -> f64) -> Range<usize> {
    let mut best = 0..0;
    let mut end = 0;
    for start in 0..len {
        end = end.max(start);
        while end < len && deviation(end) - deviation(start) <= LINE_SPAN_FRAMES {
            end += 1;
        }
        if end - start > best.len() {
            best = start..end;
        }
    }
    best
}

#[cfg(test)]
mod overlapping_tests {
    use super::{Hit, WindowRule, overlapping};

    const V3: WindowRule = WindowRule::OVERLAPPING_MATCHED;

    /// `count` hits at query frames `from`, `from + step`, ... on one
    /// deviation.
    fn hits(from: f64, step: f64, count: usize, deviation: f64) -> Vec<Hit> {
        (0..count)
            .map(|i| {
                let query_frame = from + step * i as f64;
                Hit {
                    window: (query_frame / 100.0) as u32,
                    deviation,
                    query_frame,
                }
            })
            .collect()
    }

    #[test]
    fn a_hit_both_grids_count_is_counted_once() {
        // Windows of 100 frames: 100 hits over frames 50-149 lie in windows
        // 0 and 1 of the first grid and in window 1 of the second.
        let found = overlapping(V3, &hits(50.0, 1.0, 100, 0.0), 0.0, 100.0);
        assert_eq!((found.windows, found.hits), (3, 100));
        // The second grid alone: window 1 (frames 50-149).
        assert_eq!((found.shifted_windows, found.shifted_hits), (1, 100));
    }

    #[test]
    fn each_grid_counts_its_windows_densest_run_of_three_or_more() {
        let mut all = hits(10.0, 10.0, 8, 0.0);
        // Two hits far off the run: never counted.
        all.extend(hits(12.0, 30.0, 2, 10.0));
        // First grid: window 0 (frames 10-90, 8 hits); second grid: window 0
        // (frames 10-40, 4 hits) and window 1 (frames 50-90, 4 hits).
        let found = overlapping(V3, &all, 0.0, 100.0);
        assert_eq!((found.windows, found.hits), (3, 8));
        // Two hits in a window do not count it.
        let found = overlapping(V3, &hits(10.0, 10.0, 2, 0.0), 0.0, 100.0);
        assert_eq!((found.windows, found.hits), (0, 0));
    }

    #[test]
    fn the_second_grid_starts_half_a_window_after_the_searched_one() {
        // Hits at frames 60-90 only: window 0 of the first grid, window 1
        // of the shifted one (60 + 50 = 110).
        let found = overlapping(V3, &hits(60.0, 10.0, 4, 0.0), 0.0, 100.0);
        assert_eq!((found.windows, found.hits), (2, 4));
        // Searched on the second grid, the other grid is a whole window on:
        // the same windows again.
        let found = overlapping(V3, &hits(60.0, 10.0, 4, 0.0), 50.0, 100.0);
        assert_eq!((found.windows, found.hits), (2, 4));
    }
}

#[cfg(test)]
mod tests {
    use crate::index::Index;
    use crate::profile::Profile;
    use crate::search::test_audio::{played, record, track};
    use crate::search::{Options, search, search_with};
    use crate::speed::{Rung, SpeedRatio};

    #[test]
    fn a_speed_that_changes_within_a_play_is_followed_per_stretch() {
        let profile = Profile::CURRENT;
        let rate = profile.sample_rate;
        let reference = track(120.0, rate);
        let index = Index::build(&[record("a.wav", &reference)]).unwrap();
        // 40 s at 0.999 then 40 s at 1.003, without a jump in the record.
        let mut query = played(&reference, 0.999, 10.0, 40.0, rate);
        query.extend(played(&reference, 1.003, 10.0 + 0.999 * 40.0, 40.0, rate));
        let ladder: Vec<Rung> = [0.996, 1.0, 1.004]
            .map(|speed| Rung::Turntable(SpeedRatio(speed)))
            .to_vec();
        let options = |speed_per_stretch| Options {
            second_pass: true,
            speed_per_stretch,
            ..Options::default()
        };

        let once = &search_with(&index, &query, &profile, &ladder, 1, options(false))[0];
        let stretched = &search_with(&index, &query, &profile, &ladder, 1, options(true))[0];

        assert!(
            stretched.evidence.hits > once.evidence.hits * 11 / 10,
            "{} after {}",
            stretched.evidence.hits,
            once.evidence.hits
        );
        assert!((stretched.track_start_seconds - 10.0).abs() < 0.5);
    }

    #[test]
    fn the_second_pass_finds_the_speed_between_rungs_and_more_hits() {
        let profile = Profile::CURRENT;
        let reference = track(90.0, profile.sample_rate);
        let index = Index::build(&[record("a.wav", &reference)]).unwrap();
        let query = played(&reference, 1.0018, 20.0, 40.0, profile.sample_rate);
        let ladder: Vec<Rung> = [0.996, 1.0, 1.004]
            .map(|speed| Rung::Turntable(SpeedRatio(speed)))
            .to_vec();

        let first = &search(&index, &query, &profile, &ladder, 1)[0];
        let second_pass = Options {
            second_pass: true,
            ..Options::default()
        };
        let second = &search_with(&index, &query, &profile, &ladder, 1, second_pass)[0];

        assert!(
            (second.speed.0 - 1.0018).abs() < 0.0003,
            "{:?}",
            second.speed
        );
        assert!(
            second.evidence.hits > first.evidence.hits,
            "{} after {}",
            second.evidence.hits,
            first.evidence.hits
        );
        assert!((second.track_start_seconds - 20.0).abs() < 0.5);
        assert_eq!(second.evidence.windows, 4);
    }
}
