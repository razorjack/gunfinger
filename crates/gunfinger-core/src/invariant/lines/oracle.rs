//! The line fit as it stood before session 111 (commit `f1c6c8d`), kept
//! verbatim as the oracle that the changed fit must equal on every input
//! the tests give it (brief 111, bar I-a). Test code only.

use super::{
    Fit, Hit, LINE_SPAN_STEPS, MAX_LINES_PER_ASSET, MIN_LINE_HITS, PitchRule, SHIFT_TOLERANCE_BINS,
    SPAN_TOLERANCE_STEPS, TIED_SHIFT_TOLERANCE_BINS,
};
use crate::invariant::profile::Profile;
use crate::profile::Profile as LadderProfile;
use crate::search::Line;
use crate::speed::Playback;

/// The lines of `hits`, sorted by asset and window: for each asset and
/// window, up to `MAX_LINES_PER_ASSET` lines on hits no stronger line of
/// them took, each of `MIN_LINE_HITS` hits or more. `slopes` are the
/// speeds tried, slowest first, as `fit` selects them.
pub(super) fn lines(
    hits: &mut [Hit],
    profile: &Profile,
    slopes: &[f64],
    fit: Fit,
    pitch: PitchRule,
) -> Vec<Line> {
    hits.sort_unstable();
    let mut lines = Vec::new();
    for group in hits.chunk_by(|a, b| (a.asset, a.window) == (b.asset, b.window)) {
        let mut left = group.to_vec();
        for _ in 0..MAX_LINES_PER_ASSET {
            // Fewer hits hold no line, at any slope.
            if left.len() < MIN_LINE_HITS {
                break;
            }
            let tried = match fit {
                Fit::EverySlope => None,
                Fit::AdmittedSlopes => Some(admitted_slopes(&left, slopes)),
            };
            let tried = tried.as_deref().unwrap_or(slopes);
            let Some(alignment) = best_alignment(&left, tried, pitch, profile) else {
                break;
            };
            lines.push(line_of(&left, &alignment, profile));
            let mut taken = vec![false; left.len()];
            for &member in &alignment.members {
                taken[member] = true;
            }
            let mut taken = taken.into_iter();
            left.retain(|_| !taken.next().unwrap_or(false));
        }
    }
    lines
}

/// Hits lying on one line of slope `slope` with one shift of pitch.
struct Alignment {
    slope: f64,
    /// Their positions among the hits searched.
    members: Vec<usize>,
    /// The most frequent shift of pitch among the line's hits, in bins.
    shift_bins: i32,
    /// How far apart their offsets lie, in steps.
    spread: f64,
    /// How the hits were played, when the pitch rule decided it; otherwise
    /// it is read from the shift.
    playback: Option<Playback>,
}

impl Alignment {
    /// More hits, or as many lying closer together.
    fn is_better_than(&self, other: &Alignment) -> bool {
        self.members.len() > other.members.len()
            || (self.members.len() == other.members.len() && self.spread < other.spread)
    }
}

/// The alignment with the most hits over all slopes, the tightest of
/// equals and then the slowest, when it has `MIN_LINE_HITS` hits.
fn best_alignment(
    hits: &[Hit],
    slopes: &[f64],
    pitch: PitchRule,
    profile: &Profile,
) -> Option<Alignment> {
    if hits.len() < MIN_LINE_HITS {
        return None;
    }
    let mut best: Option<Alignment> = None;
    for &slope in slopes {
        let found = alignment_at(hits, slope, pitch, profile);
        if best.as_ref().is_none_or(|best| found.is_better_than(best)) {
            best = Some(found);
        }
    }
    best.filter(|best| best.members.len() >= MIN_LINE_HITS)
}

/// The slopes of `slopes` (slowest first) at which the spans of
/// `MIN_LINE_HITS` of `hits` or more agree. A slope that fewer admit
/// cannot hold a line (`alignment_among` keeps only hits whose spans
/// agree), so trying only these finds the same best alignment: every
/// slope left out has fewer hits than any line, and the order of the rest
/// is kept for the ties.
fn admitted_slopes(hits: &[Hit], slopes: &[f64]) -> Vec<f64> {
    let mut admitting = vec![0_usize; slopes.len()];
    for hit in hits {
        let query_span = f64::from(hit.query_span);
        let reference_span = f64::from(hit.reference_span);
        // The slopes `spans_agree` admits lie within the tolerance's
        // interval; a step more on each side keeps rounding from leaving
        // one out, and `spans_agree` decides each slope inside.
        let widest = SPAN_TOLERANCE_STEPS + 1.0;
        let slowest = (reference_span - widest) / query_span;
        let fastest = (reference_span + widest) / query_span;
        let from = slopes.partition_point(|&slope| slope < slowest);
        let to = slopes.partition_point(|&slope| slope <= fastest).max(from);
        for (slope, count) in slopes[from..to].iter().zip(&mut admitting[from..to]) {
            if spans_agree(hit, *slope) {
                *count += 1;
            }
        }
    }
    slopes
        .iter()
        .zip(admitting)
        .filter(|&(_, count)| count >= MIN_LINE_HITS)
        .map(|(&slope, _)| slope)
        .collect()
}

/// Whether a hit's own time factor agrees with `slope`: its span in the
/// reference lies within `SPAN_TOLERANCE_STEPS` of its span in the query
/// times the slope.
fn spans_agree(hit: &Hit, slope: f64) -> bool {
    let scaled = slope * f64::from(hit.query_span);
    (f64::from(hit.reference_span) - scaled).abs() <= SPAN_TOLERANCE_STEPS
}

/// The largest set of `hits` aligned at `slope`. With `PitchRule::Tied`
/// the turntable's shift and key lock's are tried apart, each admitting
/// only the hits near its own shift, and the case with more hits wins (the
/// turntable of equals), so a line never mixes the two.
fn alignment_at(hits: &[Hit], slope: f64, pitch: PitchRule, profile: &Profile) -> Alignment {
    match pitch {
        PitchRule::Free => alignment_among(hits, slope, |_| true, None),
        PitchRule::Tied => {
            let near = |expected: f64| {
                move |shift: i32| (f64::from(shift) - expected).abs() <= TIED_SHIFT_TOLERANCE_BINS
            };
            let turntable = alignment_among(
                hits,
                slope,
                near(profile.bins_shifted(slope)),
                Some(Playback::Turntable),
            );
            let key_locked = alignment_among(hits, slope, near(0.0), Some(Playback::KeyLocked));
            if key_locked.is_better_than(&turntable) {
                key_locked
            } else {
                turntable
            }
        }
    }
}

/// The largest set of `hits` aligned at `slope` among those whose shift of
/// pitch `admits`, played as `playback` (read from the shift when `None`).
/// Of the hits whose own time factor agrees with the slope, every cluster
/// of offsets within `LINE_SPAN_STEPS` is reduced to the hits near its
/// most frequent shift of pitch; the cluster that keeps the most hits
/// wins, the tightest of equals, then the one with the lowest offsets.
/// Clusters are compared after the shift's filter: a cluster of many hits
/// with scattered shifts must not hide a smaller one whose hits agree.
fn alignment_among(
    hits: &[Hit],
    slope: f64,
    admits: impl Fn(i32) -> bool,
    playback: Option<Playback>,
) -> Alignment {
    let mut offsets: Vec<(f64, usize)> = hits
        .iter()
        .enumerate()
        .filter(|(_, hit)| spans_agree(hit, slope))
        .filter(|(_, hit)| admits(hit.shift_bins))
        .map(|(position, hit)| (offset(hit, slope), position))
        .collect();
    offsets.sort_by(|a, b| a.0.total_cmp(&b.0).then(a.1.cmp(&b.1)));
    let mut best = Alignment {
        slope,
        members: Vec::new(),
        shift_bins: 0,
        spread: 0.0,
        playback,
    };
    let mut end = 0;
    let mut last_end = 0;
    for start in 0..offsets.len() {
        while end < offsets.len() && offsets[end].0 - offsets[start].0 <= LINE_SPAN_STEPS {
            end += 1;
        }
        // A cluster that ends where the one before it ended lies inside it.
        if start > 0 && end == last_end {
            continue;
        }
        last_end = end;
        let found = of_one_shift(hits, &offsets[start..end], slope, playback);
        if found.is_better_than(&best) {
            best = found;
        }
    }
    best
}

/// The hits of `cluster` (offsets in order, with the hits' positions)
/// near the cluster's most frequent shift of pitch.
fn of_one_shift(
    hits: &[Hit],
    cluster: &[(f64, usize)],
    slope: f64,
    playback: Option<Playback>,
) -> Alignment {
    let shift_bins = most_frequent_shift(cluster.iter().map(|&(_, hit)| hits[hit].shift_bins));
    let aligned: Vec<(f64, usize)> = cluster
        .iter()
        .copied()
        .filter(|&(_, hit)| (hits[hit].shift_bins - shift_bins).abs() <= SHIFT_TOLERANCE_BINS)
        .collect();
    Alignment {
        slope,
        shift_bins,
        playback,
        spread: match (aligned.first(), aligned.last()) {
            (Some(first), Some(last)) => last.0 - first.0,
            _ => 0.0,
        },
        members: aligned.into_iter().map(|(_, hit)| hit).collect(),
    }
}

/// Where a hit puts the reference at query time 0 on a line of slope
/// `slope`, in steps.
fn offset(hit: &Hit, slope: f64) -> f64 {
    f64::from(hit.reference_step) - slope * f64::from(hit.query_step)
}

/// The value most of `shifts` take; of equally frequent ones, the nearest
/// to no shift, then the lower. 0 when there are none.
fn most_frequent_shift(shifts: impl Iterator<Item = i32>) -> i32 {
    let mut sorted: Vec<i32> = shifts.collect();
    sorted.sort_unstable();
    sorted
        .chunk_by(|a, b| a == b)
        .max_by(|a, b| {
            a.len()
                .cmp(&b.len())
                .then(b[0].abs().cmp(&a[0].abs()))
                .then(b[0].cmp(&a[0]))
        })
        .map_or(0, |most| most[0])
}

/// The line of an alignment's hits, in the ladder's frames.
fn line_of(hits: &[Hit], alignment: &Alignment, profile: &Profile) -> Line {
    let members = || alignment.members.iter().map(|&member| &hits[member]);
    let query_steps = || members().map(|hit| f64::from(hit.query_step));
    let mean_offset = members()
        .map(|hit| offset(hit, alignment.slope))
        .sum::<f64>()
        / members().count() as f64;
    let first = &hits[alignment.members[0]];
    Line {
        asset: first.asset,
        window: first.window,
        speed: alignment.slope,
        playback: alignment
            .playback
            .unwrap_or_else(|| playback(alignment.shift_bins, alignment.slope, profile)),
        offset: ladder_frames(profile, mean_offset),
        hits: alignment.members.len() as u32,
        first: ladder_frames(profile, query_steps().fold(f64::INFINITY, f64::min)),
        last: ladder_frames(profile, query_steps().fold(f64::NEG_INFINITY, f64::max)),
    }
}

/// How the line's audio was played, read from its shift of pitch. A
/// turntable at speed `s` raises every frequency by `log2(s)` octaves;
/// key lock changes the tempo and leaves the pitch. Key-locked when the
/// shift is nearer none than the turntable's.
fn playback(shift_bins: i32, slope: f64, profile: &Profile) -> Playback {
    let shift = f64::from(shift_bins);
    if shift.abs() < (shift - profile.bins_shifted(slope)).abs() {
        Playback::KeyLocked
    } else {
        Playback::Turntable
    }
}

/// `steps` of the invariant engine's time in the ladder engine's frames,
/// the unit of a line and of the chains' tolerances.
fn ladder_frames(profile: &Profile, steps: f64) -> f64 {
    LadderProfile::CURRENT.frames(profile.seconds(steps))
}
