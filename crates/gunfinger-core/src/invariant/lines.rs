//! From hits to lines: the invariant engine's alignment check.
//!
//! A hit is a query fingerprint that met a reference posting. Hits of one
//! asset in one window of query time are aligned when they lie on one line
//! `reference time = slope * query time + offset` and share one shift of
//! pitch (Six & Leman 2014, §2.6, step 6). Six (2021, §2) fits the line by
//! regression and accepts hits within a margin of it. Here every speed of
//! the ladder is tried as the slope instead, and the hits within the
//! margin counted: a hit off the line cannot pull it, as it would pull a
//! regression. The lines are the ladder engine's (`search::lines::Line`),
//! so its chains join them across windows.
//!
//! A hit carries its own time factor, the triplet's span in the reference
//! over its span in the query (Six & Leman 2014, §2.6, step 6), read to a
//! step at each end. With `Fit::AdmittedSlopes` a group's hits are tried
//! only at the slopes that the time factors of `MIN_LINE_HITS` hits or
//! more admit: no other slope can hold a line, so the lines are those of
//! trying every slope, and a wide range of slopes costs little more than
//! the ladder's (brief 100).

#[cfg(test)]
mod oracle;

use super::probe::{self, Counter, Stage};
use super::profile::Profile;
use crate::index::AssetId;
use crate::profile::Profile as LadderProfile;
use crate::search::Line;
use crate::speed::Playback;

/// Fewer hits of an asset in a window are chance (the 2014 paper: "a
/// threshold of three or four suffices"), and no line is looked for.
pub(super) const MIN_LINE_HITS: usize = 3;
/// A line's hits have offsets within this many steps of each other: 32 ms,
/// the ladder's line span.
const LINE_SPAN_STEPS: f64 = 4.0;
/// A hit's own time factor (its triplet's span in the reference over that
/// in the query) agrees with a slope when the spans differ by at most this
/// many steps after scaling: each span is read to the step.
const SPAN_TOLERANCE_STEPS: f64 = 2.0;
/// A line's hits share a shift of pitch to within this many bins: each
/// anchor's bin is read to the bin.
const SHIFT_TOLERANCE_BINS: i32 = 1;
/// A repeated section matches its reference at several offsets; keep a
/// few, as the ladder does.
const MAX_LINES_PER_ASSET: usize = 3;

/// With `PitchRule::Tied`, a hit's shift of pitch may differ from the
/// slope's by this many bins: each anchor's bin is read to the bin, and a
/// play's speed lies within half a rung (0.2%, 0.2 bins) of the nearest
/// slope.
const TIED_SHIFT_TOLERANCE_BINS: f64 = 1.5;

/// Which of the slopes a group of hits is tried at.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(super) enum Fit {
    /// Every slope (versions 0 and 1, on the ladder's 41 speeds).
    EverySlope,
    /// The slopes at which `MIN_LINE_HITS` hits or more have spans that
    /// agree (`spans_agree`); the same lines, fewer slopes tried.
    AdmittedSlopes,
}

/// Which shifts of pitch a line's hits may have at a slope.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub enum PitchRule {
    /// Version 0: any shift, as long as the line's hits share it (Six &
    /// Leman 2014, §2.6).
    #[default]
    Free,
    /// The shift a speed implies (design note, variant list; session 92):
    /// a turntable at speed `s` shifts every frequency by `72 log2 s`
    /// bins, and key lock by none, so only those two shifts can belong to
    /// a play at that slope. A chance hit's shift can be anything.
    Tied,
}

pub(super) fn design() -> String {
    format!(
        "min-hits={MIN_LINE_HITS} line={LINE_SPAN_STEPS}st span={SPAN_TOLERANCE_STEPS}st shift={SHIFT_TOLERANCE_BINS}bin per-asset={MAX_LINES_PER_ASSET}"
    )
}

/// A query fingerprint and a reference posting its hash met.
#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord)]
pub(super) struct Hit {
    pub asset: AssetId,
    /// The window of query time the query's anchor lies in.
    pub window: u32,
    /// The anchors' steps in the query and in the reference.
    pub query_step: u32,
    pub reference_step: u32,
    /// The triplets' spans `t3 - t1` in the query and in the reference.
    pub query_span: u32,
    pub reference_span: u32,
    /// The query anchor's bin minus the reference anchor's.
    pub shift_bins: i32,
}

/// The lines of `hits`, sorted by asset and window: for each asset and
/// window, up to `MAX_LINES_PER_ASSET` lines on hits no stronger line of
/// them took, each of `MIN_LINE_HITS` hits or more. The speeds tried are
/// those of `spans`'s grid, slowest first, as `fit` selects them.
///
/// The buffers of a group's hits, of the hits each slope admits and of
/// a slope's offsets are made once and reused from group to group.
pub(super) fn lines(
    hits: &mut [Hit],
    profile: &Profile,
    spans: &SpanTable,
    fit: Fit,
    pitch: PitchRule,
) -> Vec<Line> {
    let timer = probe::start(Stage::Sort);
    hits.sort_unstable();
    timer.stop();
    let mut lines = Vec::new();
    let mut left = Vec::new();
    let mut by_slope = BySlope::default();
    let mut offsets = Vec::new();
    for group in hits.chunk_by(|a, b| (a.asset, a.window) == (b.asset, b.window)) {
        let timer = probe::start(Stage::Group);
        left.clear();
        left.extend_from_slice(group);
        timer.stop();
        probe::count(Counter::Groups, 1);
        probe::count(
            Counter::GroupsOfThree,
            usize::from(left.len() >= MIN_LINE_HITS),
        );
        for sought in 0..MAX_LINES_PER_ASSET {
            // Fewer hits hold no line, at any slope.
            if left.len() < MIN_LINE_HITS {
                break;
            }
            probe::count(Counter::LinesSought, 1);
            let timer = probe::start(Stage::Admitted);
            by_slope.fill(&left, spans);
            timer.stop();
            let tried = (0..spans.slopes().len()).filter(|&at| match fit {
                Fit::EverySlope => true,
                Fit::AdmittedSlopes => by_slope.admitted(at).len() >= MIN_LINE_HITS,
            });
            let timer = probe::start(Stage::Fit);
            let alignment = best_alignment(
                &left,
                spans.slopes(),
                tried,
                &by_slope,
                pitch,
                profile,
                &mut offsets,
            );
            timer.stop();
            count_bands(alignment.as_ref(), &left, sought == 0);
            let Some(alignment) = alignment else {
                break;
            };
            let timer = probe::start(Stage::LineOf);
            lines.push(line_of(&left, &alignment, profile));
            let mut taken = vec![false; left.len()];
            for &member in &alignment.members {
                taken[member] = true;
            }
            let mut taken = taken.into_iter();
            left.retain(|_| !taken.next().unwrap_or(false));
            timer.stop();
            probe::count(Counter::LinesFound, 1);
            probe::count(Counter::Allocations, 1);
        }
    }
    lines
}

/// The pitch band census (session 111, step 4b; with the probes only): a
/// line whose cluster holds a band of more hits than the one it keeps,
/// and a line sought in vain where a cluster held a band of
/// `MIN_LINE_HITS`.
#[cfg(feature = "search-profile")]
fn count_bands(alignment: Option<&Alignment>, hits: &[Hit], first_of_group: bool) {
    let widest_seen = probe::take_band();
    let Some(alignment) = alignment else {
        if widest_seen >= MIN_LINE_HITS {
            probe::count(Counter::BandSoughtAcrossThree, 1);
            probe::count(Counter::BandWindowsAcrossThree, usize::from(first_of_group));
        }
        return;
    };
    let gain = alignment.widest_band - alignment.members.len();
    if gain > 0 {
        probe::count(Counter::BandLinesWider, 1);
        probe::count(Counter::BandExtraHits, gain);
        probe::count(
            match gain {
                1 => Counter::BandGainOne,
                2 => Counter::BandGainTwo,
                3 | 4 => Counter::BandGainThreeToFour,
                _ => Counter::BandGainFiveOrMore,
            },
            1,
        );
        let first = &hits[alignment.members[0]];
        probe::note_line_gain(probe::LineGain {
            asset: first.asset.0,
            window: first.window,
            hits: alignment.members.len() as u32,
            gain: gain as u32,
        });
    }
}

#[cfg(not(feature = "search-profile"))]
fn count_bands(_: Option<&Alignment>, _: &[Hit], _: bool) {}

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
    /// The most hits of the cluster within one band of `2 *
    /// SHIFT_TOLERANCE_BINS + 1` bins, wherever centred: the pitch band
    /// census's measure, with the probes only.
    #[cfg(feature = "search-profile")]
    widest_band: usize,
}

impl Alignment {
    /// More hits, or as many lying closer together.
    fn is_better_than(&self, other: &Alignment) -> bool {
        self.members.len() > other.members.len()
            || (self.members.len() == other.members.len() && self.spread < other.spread)
    }
}

/// The alignment with the most hits over the slopes `tried` (positions in
/// `slopes`, slowest first), the tightest of equals and then the slowest,
/// when it has `MIN_LINE_HITS` hits. `by_slope` lists the hits each slope
/// admits; `offsets` is a buffer.
fn best_alignment(
    hits: &[Hit],
    slopes: &[f64],
    tried: impl Iterator<Item = usize>,
    by_slope: &BySlope,
    pitch: PitchRule,
    profile: &Profile,
    offsets: &mut Vec<(f64, usize)>,
) -> Option<Alignment> {
    if hits.len() < MIN_LINE_HITS {
        return None;
    }
    let mut best: Option<Alignment> = None;
    for at in tried {
        let beaten = best.as_ref().map_or(0, |best| best.members.len());
        let slope = Slope {
            speed: slopes[at],
            admitted: by_slope.admitted(at),
        };
        let found = alignment_at(hits, &slope, pitch, profile, beaten, offsets);
        if best.as_ref().is_none_or(|best| found.is_better_than(best)) {
            best = Some(found);
        }
    }
    best.filter(|best| best.members.len() >= MIN_LINE_HITS)
}

/// A slope tried and the positions of the hits whose spans it admits
/// (`spans_agree`), in the hits' order.
struct Slope<'a> {
    speed: f64,
    admitted: &'a [usize],
}

/// For each slope of a grid, the positions of a group's hits whose spans
/// it admits, in the hits' order: each hit is listed at the run of slopes
/// `SpanTable` gives it (session 111). A slope's list is the hits that
/// `spans_agree` keeps at it, so an alignment sees the same hits in the
/// same order as by testing every hit, and a slope that fewer than
/// `MIN_LINE_HITS` hits admit cannot hold a line (`Fit::AdmittedSlopes`).
#[derive(Default)]
struct BySlope {
    /// Slope `s`'s hits are `positions[starts[s]..starts[s + 1]]`.
    starts: Vec<usize>,
    positions: Vec<usize>,
    /// Where the next position of each slope goes, while filling.
    next: Vec<usize>,
}

impl BySlope {
    fn fill(&mut self, hits: &[Hit], spans: &SpanTable) {
        let slopes = spans.slopes().len();
        let runs = || {
            hits.iter().enumerate().filter_map(|(position, hit)| {
                spans
                    .slopes_of(hit.query_span, hit.reference_span)
                    .map(|(first, last)| (position, usize::from(first)..=usize::from(last)))
            })
        };
        self.starts.clear();
        self.starts.resize(slopes + 1, 0);
        for (_, run) in runs() {
            for slope in run {
                self.starts[slope + 1] += 1;
            }
        }
        for slope in 0..slopes {
            self.starts[slope + 1] += self.starts[slope];
        }
        self.positions.clear();
        self.positions.resize(self.starts[slopes], 0);
        self.next.clear();
        self.next.extend_from_slice(&self.starts[..slopes]);
        for (position, run) in runs() {
            for slope in run {
                self.positions[self.next[slope]] = position;
                self.next[slope] += 1;
            }
        }
    }

    /// The positions of the hits slope `slope` admits, in order.
    fn admitted(&self, slope: usize) -> &[usize] {
        &self.positions[self.starts[slope]..self.starts[slope + 1]]
    }
}

/// Whether a hit's own time factor agrees with `slope`: its span in the
/// reference lies within `SPAN_TOLERANCE_STEPS` of its span in the query
/// times the slope.
fn spans_agree(query_span: u32, reference_span: u32, slope: f64) -> bool {
    let scaled = slope * f64::from(query_span);
    (f64::from(reference_span) - scaled).abs() <= SPAN_TOLERANCE_STEPS
}

/// The spans the table covers: what a posting's 8-bit field can hold.
const TABLE_SPANS: u32 = 256;

/// For every pair of spans, a query's and a reference's, the first and
/// last of the slopes searched that `spans_agree` admits (session 111). A
/// hit whose pair no slope admits lies on no line at any of them, so it
/// need not be made: `alignment_among` keeps only hits whose spans agree
/// with its slope, and leaving such a hit out keeps the order of the rest
/// and so every tie.
///
/// The slopes a pair admits are consecutive in a grid ordered slowest
/// first: `slope * query_span` does not fall as the slope rises
/// (floating-point multiplication by a positive number is monotone), so
/// neither does its difference from the reference's span, and the slopes
/// within the tolerance form one run.
pub(super) struct SpanTable {
    /// The grid, slowest first.
    slopes: Vec<f64>,
    /// `ranges[query_span * TABLE_SPANS + reference_span]`: the positions
    /// in the grid of the first and last slope admitted.
    ranges: Vec<Option<(u16, u16)>>,
}

impl SpanTable {
    /// The table of `slopes`, slowest first. Each slope is tested only at
    /// the reference spans near its scaled query span: within the
    /// tolerance and a step more on each side, so that rounding leaves
    /// none out, and `spans_agree` decides each.
    pub(super) fn new(slopes: &[f64]) -> SpanTable {
        assert!(
            slopes.len() <= usize::from(u16::MAX),
            "a grid of slopes this long"
        );
        let spans = TABLE_SPANS as usize;
        let mut ranges = vec![None; spans * spans];
        for query_span in 0..TABLE_SPANS {
            for (position, &slope) in slopes.iter().enumerate() {
                let scaled = slope * f64::from(query_span);
                let widest = SPAN_TOLERANCE_STEPS + 1.0;
                let lowest = (scaled - widest).ceil().max(0.0);
                let highest = (scaled + widest).floor().min(f64::from(TABLE_SPANS - 1));
                if lowest > highest {
                    continue;
                }
                for reference_span in lowest as u32..=highest as u32 {
                    if spans_agree(query_span, reference_span, slope) {
                        let position = position as u16;
                        let range =
                            &mut ranges[(query_span * TABLE_SPANS + reference_span) as usize];
                        *range = Some(
                            range.map_or((position, position), |(first, _)| (first, position)),
                        );
                    }
                }
            }
        }
        SpanTable {
            slopes: slopes.to_vec(),
            ranges,
        }
    }

    pub(super) fn slopes(&self) -> &[f64] {
        &self.slopes
    }

    /// The positions of the first and last slope that a hit of these
    /// spans agrees with, if any. Spans beyond the table's, which no
    /// triplet has, are tested slope by slope.
    fn slopes_of(&self, query_span: u32, reference_span: u32) -> Option<(u16, u16)> {
        if query_span < TABLE_SPANS && reference_span < TABLE_SPANS {
            return self.ranges[(query_span * TABLE_SPANS + reference_span) as usize];
        }
        let admits = |&at: &usize| spans_agree(query_span, reference_span, self.slopes[at]);
        let first = (0..self.slopes.len()).find(admits)?;
        let last = (0..self.slopes.len()).rev().find(admits)?;
        Some((first as u16, last as u16))
    }

    /// Whether some slope admits a hit of these spans.
    pub(super) fn admits_any(&self, query_span: u32, reference_span: u32) -> bool {
        self.slopes_of(query_span, reference_span).is_some()
    }
}

/// The largest set of `hits` aligned at `slope`, when it holds at least
/// `beaten` hits (`alignment_among`). With `PitchRule::Tied` the
/// turntable's shift and key lock's are tried apart, each admitting only
/// the hits near its own shift, and the better case wins (more hits, then
/// the smaller spread, then the turntable), so a line never mixes the two.
fn alignment_at(
    hits: &[Hit],
    slope: &Slope,
    pitch: PitchRule,
    profile: &Profile,
    beaten: usize,
    offsets: &mut Vec<(f64, usize)>,
) -> Alignment {
    match pitch {
        PitchRule::Free => alignment_among(hits, slope, |_| true, None, beaten, offsets),
        PitchRule::Tied => {
            let near = |expected: f64| {
                move |shift: i32| (f64::from(shift) - expected).abs() <= TIED_SHIFT_TOLERANCE_BINS
            };
            let turntable = alignment_among(
                hits,
                slope,
                near(profile.bins_shifted(slope.speed)),
                Some(Playback::Turntable),
                beaten,
                offsets,
            );
            let key_locked = alignment_among(
                hits,
                slope,
                near(0.0),
                Some(Playback::KeyLocked),
                beaten,
                offsets,
            );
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
/// Of the hits whose own time factor agrees with the slope (those it
/// admits, in order; `offsets` is a buffer for theirs), every cluster
/// of offsets within `LINE_SPAN_STEPS` is reduced to the hits near its
/// most frequent shift of pitch; the cluster that keeps the most hits
/// wins, the tightest of equals, then the one with the lowest offsets.
/// Clusters are compared after the shift's filter: a cluster of many hits
/// with scattered shifts must not hide a smaller one whose hits agree.
///
/// A cluster of fewer hits than a line holds, than `beaten` (the best
/// alignment of the slopes tried before) or than the best cluster so far
/// is not scored (session 111): the shift's filter keeps at most the
/// cluster's hits, and an alignment wins only with more hits, or as many
/// closer together, so it could not win here or at the slopes after, and
/// one of fewer than `MIN_LINE_HITS` hits is never a line. A cluster of
/// equal size is scored, since it may win on its spread. What such a
/// skipped cluster would have replaced is then left as it was, which can
/// change only an alignment that no line takes.
fn alignment_among(
    hits: &[Hit],
    slope: &Slope,
    admits: impl Fn(i32) -> bool,
    playback: Option<Playback>,
    beaten: usize,
    offsets: &mut Vec<(f64, usize)>,
) -> Alignment {
    let sampled = probe::sample();
    let timer = probe::start_sampled(Stage::FitOffsets, sampled);
    let speed = slope.speed;
    offsets.clear();
    offsets.extend(
        slope
            .admitted
            .iter()
            .map(|&position| (position, &hits[position]))
            .filter(|(_, hit)| admits(hit.shift_bins))
            .map(|(position, hit)| (offset(hit, speed), position)),
    );
    offsets.sort_by(|a, b| a.0.total_cmp(&b.0).then(a.1.cmp(&b.1)));
    timer.stop();
    probe::count(Counter::SlopesTried, 1);
    probe::count(Counter::SampledSlopes, usize::from(sampled));
    probe::count(Counter::SpanTests, slope.admitted.len());
    probe::count(Counter::SpansAgreeing, offsets.len());
    let timer = probe::start_sampled(Stage::FitClusters, sampled);
    let mut best = Alignment {
        slope: speed,
        members: Vec::new(),
        shift_bins: 0,
        spread: 0.0,
        playback,
        #[cfg(feature = "search-profile")]
        widest_band: 0,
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
        probe::count(Counter::Clusters, 1);
        probe::count(
            Counter::ClustersUnderThree,
            usize::from(end - start < MIN_LINE_HITS),
        );
        let least = MIN_LINE_HITS.max(beaten).max(best.members.len());
        if end - start < least {
            continue;
        }
        probe::count(Counter::ClustersScored, 1);
        // Two for the shift's filter, and with the probes one for the
        // census's band.
        probe::count(Counter::Allocations, 3);
        let found = of_one_shift(hits, &offsets[start..end], speed, playback);
        if found.is_better_than(&best) {
            best = found;
        }
    }
    timer.stop();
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
    #[cfg(feature = "search-profile")]
    let widest_band = widest_band(cluster.iter().map(|&(_, hit)| hits[hit].shift_bins));
    #[cfg(feature = "search-profile")]
    probe::note_band(widest_band);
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
        #[cfg(feature = "search-profile")]
        widest_band,
    }
}

#[cfg(any(test, feature = "search-profile"))]
/// The most of `shifts` that lie within one band of `2 *
/// SHIFT_TOLERANCE_BINS + 1` bins: the band a line would keep if its
/// centre were chosen by the hits it holds (the pitch band census).
fn widest_band(shifts: impl Iterator<Item = i32>) -> usize {
    let mut sorted: Vec<i32> = shifts.collect();
    sorted.sort_unstable();
    let mut widest = 0;
    let mut first = 0;
    for last in 0..sorted.len() {
        while sorted[last] - sorted[first] > 2 * SHIFT_TOLERANCE_BINS {
            first += 1;
        }
        widest = widest.max(last - first + 1);
    }
    widest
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
pub(super) fn ladder_frames(profile: &Profile, steps: f64) -> f64 {
    LadderProfile::CURRENT.frames(profile.seconds(steps))
}

#[cfg(test)]
mod tests {
    use super::*;

    const PROFILE: Profile = Profile::VERSION_0;
    const SLOPES: [f64; 5] = [0.92, 0.96, 1.0, 1.04, 1.08];

    /// A hit of a play at `speed` that starts `start` steps into the
    /// reference: its anchor at `query_step`, its triplet spanning
    /// `query_span` steps of the query.
    fn hit(query_step: u32, query_span: u32, speed: f64, start: f64, shift_bins: i32) -> Hit {
        Hit {
            asset: AssetId(4),
            window: 0,
            query_step,
            reference_step: (start + speed * f64::from(query_step)).round() as u32,
            query_span,
            reference_span: (speed * f64::from(query_span)).round() as u32,
            shift_bins,
        }
    }

    #[test]
    fn hits_of_a_faster_play_form_a_line_at_its_speed_and_offset() {
        // 4% faster on a turntable: 72 log2(1.04) = 4.07 bins up.
        let mut hits: Vec<Hit> = [100, 250, 420, 610, 800, 1100]
            .into_iter()
            .map(|step| hit(step, 90, 1.04, 5000.0, 4))
            .collect();

        let lines = lines(
            &mut hits,
            &PROFILE,
            &SpanTable::new(&SLOPES),
            Fit::EverySlope,
            PitchRule::Free,
        );

        assert_eq!(lines.len(), 1);
        let line = &lines[0];
        assert_eq!(line.asset, AssetId(4));
        assert_eq!(line.speed, 1.04);
        assert_eq!(line.hits, 6);
        assert_eq!(line.playback, Playback::Turntable);
        // Two steps are one of the ladder's frames.
        assert_eq!(line.first, 50.0);
        assert_eq!(line.last, 550.0);
        assert!((line.offset - 2500.0).abs() < 0.5);
        assert!((line.reference_frame_at(550.0) - (2500.0 + 1.04 * 550.0)).abs() < 0.5);
    }

    #[test]
    fn a_tempo_change_without_a_shift_of_pitch_is_key_locked() {
        let mut hits: Vec<Hit> = [100, 250, 420, 610]
            .into_iter()
            .map(|step| hit(step, 90, 1.04, 5000.0, 0))
            .collect();

        let lines = lines(
            &mut hits,
            &PROFILE,
            &SpanTable::new(&SLOPES),
            Fit::EverySlope,
            PitchRule::Free,
        );

        assert_eq!(lines.len(), 1);
        assert_eq!(lines[0].speed, 1.04);
        assert_eq!(lines[0].playback, Playback::KeyLocked);
    }

    #[test]
    fn two_hits_are_no_line_and_hits_off_the_line_are_left_out() {
        let mut two: Vec<Hit> = [100, 250]
            .into_iter()
            .map(|step| hit(step, 90, 1.0, 5000.0, 0))
            .collect();
        assert!(
            lines(
                &mut two,
                &PROFILE,
                &SpanTable::new(&SLOPES),
                Fit::EverySlope,
                PitchRule::Free
            )
            .is_empty()
        );

        let mut hits: Vec<Hit> = [100, 250, 420, 610]
            .into_iter()
            .map(|step| hit(step, 90, 1.0, 5000.0, 0))
            .collect();
        // Elsewhere in the reference, alone.
        hits.push(hit(300, 90, 1.0, 9000.0, 0));
        // On the line in time, but nine bins away in pitch.
        hits.push(hit(500, 90, 1.0, 5000.0, 9));
        // On the line by its anchors, but its triplet is 8% shorter in
        // the reference, as no slope near 1 allows.
        hits.push(Hit {
            reference_span: 83,
            ..hit(700, 90, 1.0, 5000.0, 0)
        });

        let found = lines(
            &mut hits,
            &PROFILE,
            &SpanTable::new(&SLOPES),
            Fit::EverySlope,
            PitchRule::Free,
        );

        assert_eq!(found.len(), 1);
        assert_eq!(found[0].hits, 4);
        assert_eq!(found[0].speed, 1.0);
    }

    #[test]
    fn a_cluster_of_scattered_shifts_does_not_hide_a_smaller_one_that_agrees() {
        // Four hits at one offset, each with its own shift of pitch.
        let mut hits: Vec<Hit> = [(100, 0), (250, 4), (420, 8), (610, 12)]
            .into_iter()
            .map(|(step, shift)| hit(step, 90, 1.0, 5000.0, shift))
            .collect();
        // Three at another offset that share one.
        hits.extend(
            [150, 300, 500]
                .into_iter()
                .map(|step| hit(step, 90, 1.0, 7000.0, 0)),
        );

        let found = lines(
            &mut hits,
            &PROFILE,
            &SpanTable::new(&SLOPES),
            Fit::EverySlope,
            PitchRule::Free,
        );

        assert_eq!(found.len(), 1);
        assert_eq!(found[0].hits, 3);
        assert_eq!(found[0].offset, 3500.0);
    }

    #[test]
    fn hits_one_bin_and_a_few_steps_off_still_count() {
        let mut hits: Vec<Hit> = [100, 250, 420, 610]
            .into_iter()
            .map(|step| hit(step, 90, 1.0, 5000.0, 0))
            .collect();
        hits[1].shift_bins = 1;
        hits[2].reference_step += 3;
        hits[3].reference_span += 2;

        let found = lines(
            &mut hits,
            &PROFILE,
            &SpanTable::new(&SLOPES),
            Fit::EverySlope,
            PitchRule::Free,
        );

        assert_eq!(found.len(), 1);
        assert_eq!(found[0].hits, 4);
    }

    #[test]
    fn a_repeated_section_gives_a_line_per_offset_and_each_window_its_own() {
        let mut hits: Vec<Hit> = [100, 250, 420, 610, 800]
            .into_iter()
            .map(|step| hit(step, 90, 1.0, 5000.0, 0))
            .collect();
        // The same section 1,000 steps later in the reference.
        hits.extend(
            [150, 300, 500]
                .into_iter()
                .map(|step| hit(step, 90, 1.0, 6000.0, 0)),
        );
        // And the play going on in the next window.
        hits.extend([1300, 1500, 1700].into_iter().map(|step| Hit {
            window: 1,
            ..hit(step, 90, 1.0, 5000.0, 0)
        }));

        let found = lines(
            &mut hits,
            &PROFILE,
            &SpanTable::new(&SLOPES),
            Fit::EverySlope,
            PitchRule::Free,
        );

        let summary: Vec<(u32, u32, f64)> = found
            .iter()
            .map(|line| (line.window, line.hits, line.offset))
            .collect();
        assert_eq!(summary, [(0, 5, 2500.0), (0, 3, 3000.0), (1, 3, 2500.0)]);
    }

    #[test]
    fn tied_to_the_speed_a_line_takes_only_the_turntables_shift_or_none() {
        // 4% faster: 72 log2(1.04) = 4.07 bins on a turntable.
        let at_shift = |shift: i32| -> Vec<Hit> {
            [100, 250, 420, 610]
                .into_iter()
                .map(|step| hit(step, 90, 1.04, 5000.0, shift))
                .collect()
        };

        for (shift, free, tied) in [
            (4, true, true),
            (5, true, true),
            (0, true, true),
            (-1, true, true),
            (2, true, false),
            (9, true, false),
            (-20, true, false),
        ] {
            let found = |rule| {
                !lines(
                    &mut at_shift(shift),
                    &PROFILE,
                    &SpanTable::new(&SLOPES),
                    Fit::EverySlope,
                    rule,
                )
                .is_empty()
            };
            assert_eq!(found(PitchRule::Free), free, "shift {shift}, free");
            assert_eq!(found(PitchRule::Tied), tied, "shift {shift}, tied");
        }
    }

    #[test]
    fn tied_to_the_speed_a_line_never_mixes_the_turntables_shift_and_none() {
        // At 1.04 the turntable's shift is 4.07 bins: three hits at none
        // and two at 4, on one line in time.
        let mut hits: Vec<Hit> = [(100, 0), (250, 0), (420, 1), (610, 4), (800, 4)]
            .into_iter()
            .map(|(step, shift)| hit(step, 90, 1.04, 5000.0, shift))
            .collect();

        let found = lines(
            &mut hits,
            &PROFILE,
            &SpanTable::new(&SLOPES),
            Fit::EverySlope,
            PitchRule::Tied,
        );

        assert_eq!(found.len(), 1);
        assert_eq!(found[0].hits, 3);
        assert_eq!(found[0].playback, Playback::KeyLocked);
    }

    /// The ladder's grid, 0.4% apart, from 0.70 to 1.40.
    fn wide_slopes() -> Vec<f64> {
        (-55..=120)
            .map(|rung| 0.92 + f64::from(rung) * 0.004)
            .collect()
    }

    #[test]
    fn a_play_past_the_ladder_forms_a_line_on_a_wider_grid_of_admitted_slopes() {
        // 20% faster on a turntable: 72 log2(1.2) = 18.9 bins up.
        let play = || -> Vec<Hit> {
            [100, 250, 420, 610, 800]
                .into_iter()
                .map(|step| hit(step, 90, 1.2, 5000.0, 19))
                .collect()
        };

        assert!(
            lines(
                &mut play(),
                &PROFILE,
                &SpanTable::new(&SLOPES),
                Fit::EverySlope,
                PitchRule::Free
            )
            .is_empty()
        );
        let found = lines(
            &mut play(),
            &PROFILE,
            &SpanTable::new(&wide_slopes()),
            Fit::AdmittedSlopes,
            PitchRule::Free,
        );

        assert_eq!(found.len(), 1);
        assert!((found[0].speed - 1.2).abs() < 1e-9);
        assert_eq!(found[0].hits, 5);
        assert_eq!(found[0].playback, Playback::Turntable);
    }

    #[test]
    fn a_slope_is_admitted_when_three_hits_spans_agree_with_it() {
        // Spans of 90 steps in the query and 108 in the reference agree
        // with slopes from 106/90 to 110/90, 1.178 to 1.222.
        let at = |reference_span: u32| Hit {
            reference_span,
            ..hit(100, 90, 1.0, 5000.0, 0)
        };
        let slopes = wide_slopes();
        let spans = SpanTable::new(&slopes);
        // The slopes three or more of `hits` admit, as `lines` tries them
        // under `Fit::AdmittedSlopes`.
        let admitted_slopes = |hits: &[Hit], slopes: &[f64]| -> Vec<f64> {
            let mut by_slope = BySlope::default();
            by_slope.fill(hits, &spans);
            (0..slopes.len())
                .filter(|&at| by_slope.admitted(at).len() >= MIN_LINE_HITS)
                .map(|at| slopes[at])
                .collect()
        };

        let admitted = admitted_slopes(&[at(108), at(108), at(108)], &slopes);
        assert!(!admitted.is_empty());
        assert!(
            admitted
                .iter()
                .all(|&slope| (106.0 / 90.0..=110.0 / 90.0).contains(&slope))
        );
        let every: Vec<f64> = slopes
            .iter()
            .copied()
            .filter(|&slope| (108.0 - slope * 90.0).abs() <= 2.0)
            .collect();
        assert_eq!(admitted, every);

        assert!(admitted_slopes(&[at(108), at(108)], &slopes).is_empty());
        // Two spans of 108 and one of 120 (from 1.311): no slope has three.
        assert!(admitted_slopes(&[at(108), at(108), at(120)], &slopes).is_empty());
    }

    #[test]
    fn admitted_slopes_keep_the_slowest_of_tied_slopes_and_a_second_line() {
        // Four hits at one query step: their offsets agree at any slope,
        // and spans of 90 against 92 steps agree from 1.0 to 1.044, so
        // every slope there ties; the slowest of the grid's wins.
        let mut hits: Vec<Hit> = (0..4)
            .map(|_| Hit {
                reference_span: 92,
                ..hit(600, 90, 1.0, 5000.0, 0)
            })
            .collect();
        // A second line, of a play at 1.2 at another offset.
        hits.extend(
            [100, 250, 420]
                .into_iter()
                .map(|step| hit(step, 90, 1.2, 9000.0, 0)),
        );
        let slopes = wide_slopes();

        let every = lines(
            &mut hits.clone(),
            &PROFILE,
            &SpanTable::new(&slopes),
            Fit::EverySlope,
            PitchRule::Free,
        );
        let admitted = lines(
            &mut hits,
            &PROFILE,
            &SpanTable::new(&slopes),
            Fit::AdmittedSlopes,
            PitchRule::Free,
        );

        assert_eq!(admitted, every);
        assert_eq!(admitted.len(), 2);
        assert_eq!((admitted[0].hits, admitted[1].hits), (4, 3));
        assert!((admitted[0].speed - 1.0).abs() < 1e-9);
        assert!((admitted[1].speed - 1.2).abs() < 1e-9);
    }

    #[test]
    fn admitted_slopes_find_the_lines_every_slope_finds() {
        // Two plays at speeds between rungs and chance hits around them,
        // in several assets and windows, from a fixed sequence.
        let mut state: u64 = 2037;
        let mut next = |below: u32| {
            state = state
                .wrapping_mul(6_364_136_223_846_793_005)
                .wrapping_add(1_442_695_040_888_963_407);
            ((state >> 33) % u64::from(below)) as u32
        };
        let mut hits = Vec::new();
        for asset in 0..6 {
            for window in 0..3 {
                let speed = 0.75 + 0.6 * f64::from(next(1000)) / 1000.0;
                for _ in 0..(3 + next(12)) {
                    let query_step = window * 1250 + next(1250);
                    let query_span = 16 + next(110);
                    hits.push(Hit {
                        asset: AssetId(asset),
                        window,
                        ..hit(query_step, query_span, speed, 4000.0, 0)
                    });
                }
                for _ in 0..next(25) {
                    hits.push(Hit {
                        asset: AssetId(asset),
                        window,
                        query_step: window * 1250 + next(1250),
                        reference_step: next(30_000),
                        query_span: 16 + next(110),
                        reference_span: 16 + next(110),
                        shift_bins: next(9) as i32 - 4,
                    });
                }
            }
        }
        let slopes = wide_slopes();

        for pitch in [PitchRule::Free, PitchRule::Tied] {
            let every = lines(
                &mut hits.clone(),
                &PROFILE,
                &SpanTable::new(&slopes),
                Fit::EverySlope,
                pitch,
            );
            let admitted = lines(
                &mut hits.clone(),
                &PROFILE,
                &SpanTable::new(&slopes),
                Fit::AdmittedSlopes,
                pitch,
            );
            assert!(every.len() >= 10, "{pitch:?}: {} lines", every.len());
            assert_eq!(every, admitted, "{pitch:?}");
        }
    }

    /// The grids of both ranges of speeds searched at NAS scale: the
    /// ladder's 41 and 0.80..1.30.
    fn both_grids() -> [Vec<f64>; 2] {
        let ladder = crate::speed::ladder()
            .iter()
            .map(|rung| rung.speed().0)
            .collect();
        let wide = crate::invariant::SpeedGrid::new(0.80, 1.30)
            .unwrap()
            .speeds();
        [ladder, wide]
    }

    #[test]
    fn the_span_table_holds_exactly_the_slopes_that_spans_agree_admits() {
        for slopes in both_grids() {
            let table = SpanTable::new(&slopes);
            for query_span in 0..TABLE_SPANS {
                for reference_span in 0..TABLE_SPANS {
                    let admitted: Vec<usize> = (0..slopes.len())
                        .filter(|&at| spans_agree(query_span, reference_span, slopes[at]))
                        .collect();
                    let expected = admitted
                        .first()
                        .zip(admitted.last())
                        .map(|(&first, &last)| (first as u16, last as u16));
                    assert_eq!(
                        table.slopes_of(query_span, reference_span),
                        expected,
                        "spans {query_span} and {reference_span}, {} slopes",
                        slopes.len()
                    );
                    // One run of consecutive slopes.
                    if let Some((&first, &last)) = admitted.first().zip(admitted.last()) {
                        assert_eq!(admitted.len(), last - first + 1);
                    }
                    assert_eq!(
                        table.admits_any(query_span, reference_span),
                        expected.is_some()
                    );
                }
            }
            // Past the table's spans, the run is found slope by slope.
            for (query_span, reference_span) in [(300, 330), (300, 390), (20, 300), (400, 1)] {
                let admitted: Vec<usize> = (0..slopes.len())
                    .filter(|&at| spans_agree(query_span, reference_span, slopes[at]))
                    .collect();
                let expected = admitted
                    .first()
                    .zip(admitted.last())
                    .map(|(&first, &last)| (first as u16, last as u16));
                assert_eq!(table.slopes_of(query_span, reference_span), expected);
            }
        }
    }

    #[test]
    fn a_span_on_the_tolerance_is_admitted_and_one_past_it_is_not() {
        // 90 steps at speed 1 against 92 and 88: exactly 2 steps apart.
        let slopes = [0.996, 1.0, 1.004];
        let table = SpanTable::new(&slopes);
        assert_eq!(table.slopes_of(90, 92), Some((1, 2)));
        assert_eq!(table.slopes_of(90, 88), Some((0, 1)));
        assert_eq!(table.slopes_of(90, 93), None);
        // Somewhere on both grids a pair lies on the tolerance to the last
        // bit at a slope other than 1; the table admits it there.
        for slopes in both_grids() {
            let table = SpanTable::new(&slopes);
            let on_the_edge = (16..=128_u32)
                .flat_map(|query| (0..TABLE_SPANS).map(move |reference| (query, reference)))
                .flat_map(|(query, reference)| {
                    slopes
                        .iter()
                        .enumerate()
                        .map(move |(at, &slope)| (query, reference, at, slope))
                })
                .filter(|&(query, reference, _, slope)| {
                    slope != 1.0
                        && (f64::from(reference) - slope * f64::from(query)).abs()
                            == SPAN_TOLERANCE_STEPS
                })
                .collect::<Vec<_>>();
            assert!(!on_the_edge.is_empty());
            for (query, reference, at, _) in on_the_edge {
                let (first, last) = table.slopes_of(query, reference).unwrap();
                assert!((usize::from(first)..=usize::from(last)).contains(&at));
            }
        }
    }

    /// Groups of seeded hits: plays at speeds across 0.75-1.35 and chance
    /// hits with every span a posting can hold, several assets and windows,
    /// with ties (repeated hits, equal offsets) and spans on the tolerance.
    fn seeded_hits(seed: u64) -> Vec<Hit> {
        let mut state = seed;
        let mut next = |below: u32| {
            state = state
                .wrapping_mul(6_364_136_223_846_793_005)
                .wrapping_add(1_442_695_040_888_963_407);
            ((state >> 33) % u64::from(below)) as u32
        };
        let mut hits = Vec::new();
        for asset in 0..8 {
            for window in 0..3 {
                let speed = 0.75 + 0.6 * f64::from(next(1000)) / 1000.0;
                let start = 4000.0 + f64::from(next(40));
                for _ in 0..(2 + next(14)) {
                    let query_step = window * 1250 + next(1250);
                    let query_span = 16 + next(113);
                    let mut found = Hit {
                        asset: AssetId(asset),
                        window,
                        ..hit(query_step, query_span, speed, start, next(5) as i32 - 2)
                    };
                    // A span moved onto or just past the tolerance.
                    found.reference_span = (found.reference_span + next(5)).saturating_sub(2);
                    hits.push(found);
                    if next(6) == 0 {
                        hits.push(found);
                    }
                }
                for _ in 0..next(40) {
                    hits.push(Hit {
                        asset: AssetId(asset),
                        window,
                        query_step: window * 1250 + next(1250),
                        reference_step: 3990 + next(60),
                        query_span: 16 + next(113),
                        reference_span: next(256),
                        shift_bins: next(13) as i32 - 6,
                    });
                }
            }
        }
        hits
    }

    #[test]
    fn hits_that_no_slope_admits_change_no_line() {
        let mut found = 0;
        for slopes in both_grids() {
            let table = SpanTable::new(&slopes);
            for seed in 0..40 {
                let hits = seeded_hits(seed);
                let admitted: Vec<Hit> = hits
                    .iter()
                    .copied()
                    .filter(|hit| table.admits_any(hit.query_span, hit.reference_span))
                    .collect();
                assert!(admitted.len() < hits.len());
                for fit in [Fit::EverySlope, Fit::AdmittedSlopes] {
                    for pitch in [PitchRule::Free, PitchRule::Tied] {
                        let every = lines(&mut hits.clone(), &PROFILE, &table, fit, pitch);
                        let fewer = lines(&mut admitted.clone(), &PROFILE, &table, fit, pitch);
                        assert_eq!(every, fewer, "seed {seed}, {fit:?}, {pitch:?}");
                        found += every.len();
                    }
                }
            }
        }
        assert!(found > 2000, "{found} lines");
    }

    /// Groups built for ties: plays at slopes of the grid with a few
    /// offsets that share their spacing, shifts drawn from 0, 1, 9, 10 and
    /// 11 bins, repeated hits, hits a step off their line and chance hits
    /// near the plays, so that clusters of equal size, equal spread and
    /// equal offsets meet at several slopes.
    fn tied_hits(seed: u64, slopes: &[f64]) -> Vec<Hit> {
        let mut state = seed ^ 0x5DEE_CE66;
        let mut next = |below: u32| {
            state = state
                .wrapping_mul(6_364_136_223_846_793_005)
                .wrapping_add(1_442_695_040_888_963_407);
            ((state >> 33) % u64::from(below)) as u32
        };
        let shifts = [0, 1, 9, 10, 11];
        let mut hits = Vec::new();
        for asset in 0..6 {
            let window = next(2);
            let speed = slopes[next(slopes.len() as u32) as usize];
            let offsets: Vec<f64> = (0..=next(3))
                .map(|_| 3000.0 + f64::from(next(4) * 1000))
                .collect();
            for &start in &offsets {
                for _ in 0..(3 + next(5)) {
                    let query_step = window * 1250 + 10 * next(125);
                    let mut found = Hit {
                        asset: AssetId(asset),
                        window,
                        ..hit(
                            query_step,
                            40 + next(80),
                            speed,
                            start,
                            shifts[next(5) as usize],
                        )
                    };
                    found.reference_step = (found.reference_step + next(3)).saturating_sub(1);
                    hits.push(found);
                    if next(4) == 0 {
                        hits.push(found);
                    }
                }
            }
            for _ in 0..next(12) {
                let query_step = window * 1250 + next(1250);
                let query_span = 40 + next(80);
                hits.push(Hit {
                    asset: AssetId(asset),
                    window,
                    reference_step: (3000.0 + speed * f64::from(query_step)) as u32 + next(9),
                    ..hit(
                        query_step,
                        query_span,
                        speed,
                        3000.0,
                        shifts[next(5) as usize],
                    )
                });
            }
        }
        hits
    }

    #[test]
    fn the_fit_equals_the_fit_before_session_111() {
        let mut found = 0;
        for slopes in both_grids() {
            let spans = SpanTable::new(&slopes);
            for seed in 0..60 {
                for hits in [seeded_hits(seed), tied_hits(seed, &slopes)] {
                    for fit in [Fit::EverySlope, Fit::AdmittedSlopes] {
                        for pitch in [PitchRule::Free, PitchRule::Tied] {
                            let now = lines(&mut hits.clone(), &PROFILE, &spans, fit, pitch);
                            let before =
                                oracle::lines(&mut hits.clone(), &PROFILE, &slopes, fit, pitch);
                            assert_eq!(now, before, "seed {seed}, {fit:?}, {pitch:?}");
                            found += now.len();
                        }
                    }
                }
            }
        }
        assert!(found > 5000, "{found} lines");
    }

    /// The tie fixtures of bar I-a, each against the fit before session
    /// 111 and against the outcome the rules give.
    fn as_before(hits: &[Hit], slopes: &[f64]) -> Vec<Line> {
        let mut found = None;
        for fit in [Fit::EverySlope, Fit::AdmittedSlopes] {
            for pitch in [PitchRule::Free, PitchRule::Tied] {
                let now = lines(
                    &mut hits.to_vec(),
                    &PROFILE,
                    &SpanTable::new(slopes),
                    fit,
                    pitch,
                );
                let before = oracle::lines(&mut hits.to_vec(), &PROFILE, slopes, fit, pitch);
                assert_eq!(now, before, "{fit:?}, {pitch:?}");
                if (fit, pitch) == (Fit::EverySlope, PitchRule::Free) {
                    found = Some(now);
                }
            }
        }
        found.unwrap()
    }

    #[test]
    fn of_two_offsets_with_equal_hits_and_spread_the_lower_wins() {
        let mut hits: Vec<Hit> = [100, 250, 420]
            .into_iter()
            .map(|step| hit(step, 90, 1.0, 7000.0, 0))
            .collect();
        hits.extend(
            [100, 250, 420]
                .into_iter()
                .map(|step| hit(step, 90, 1.0, 5000.0, 0)),
        );
        let found = as_before(&hits, &SLOPES);
        let offsets: Vec<f64> = found.iter().map(|line| line.offset).collect();
        assert_eq!(offsets, [2500.0, 3500.0]);
    }

    #[test]
    fn of_two_alignments_with_equal_hits_the_tighter_wins_and_then_the_slower() {
        // Three hits at one query step agree at every slope with spread 0;
        // three others spread over 2 steps at speed 1.
        let mut hits: Vec<Hit> = (0..3).map(|_| hit(600, 90, 1.0, 5000.0, 0)).collect();
        hits.extend(
            [(100, 0), (250, 1), (420, 2)]
                .into_iter()
                .map(|(step, off)| Hit {
                    reference_step: 9000 + step + off,
                    ..hit(step, 90, 1.0, 9000.0, 0)
                }),
        );
        let found = as_before(&hits, &SLOPES);
        assert_eq!(found.len(), 2);
        assert_eq!(found[0].hits, 3);
        assert_eq!(found[0].speed, 1.0);
        assert_eq!(found[0].first, found[0].last);
    }

    #[test]
    fn a_later_slope_with_as_many_hits_closer_together_wins() {
        // Spans of 100 and 102 agree with 1.0 and 1.04; both slopes keep the
        // four hits, whose offsets spread over 3 steps at 1.0 and none at
        // 1.04, so 1.04 replaces 1.0 on an equal count.
        let hits: Vec<Hit> = [(100, 5104), (125, 5130), (150, 5156), (175, 5182)]
            .into_iter()
            .map(|(query_step, reference_step)| Hit {
                asset: AssetId(4),
                window: 0,
                query_step,
                reference_step,
                query_span: 100,
                reference_span: 102,
                shift_bins: 0,
            })
            .collect();
        let found = as_before(&hits, &[1.0, 1.04]);
        assert_eq!(found.len(), 1);
        assert_eq!((found[0].hits, found[0].speed), (4, 1.04));
    }

    #[test]
    fn a_cluster_ending_where_a_larger_one_ends_is_not_scored_again() {
        // The outside review's case: offsets 0 to 3 steps apart with shifts
        // 0, 9, 10 and 11. The cluster's most frequent shift is 0 (a tie,
        // nearest to none), one hit; the cluster of the last three ends at
        // the same place and is skipped, so no line forms.
        let hits: Vec<Hit> = [(100, 0), (250, 9), (420, 10), (610, 11)]
            .into_iter()
            .enumerate()
            .map(|(at, (step, shift))| Hit {
                reference_step: 5000 + step + at as u32,
                ..hit(step, 90, 1.0, 5000.0, shift)
            })
            .collect();
        assert!(as_before(&hits, &SLOPES).is_empty());
    }

    #[test]
    fn a_span_on_a_slopes_boundary_counts_as_before() {
        // At speed 1 a reference span of 92 against 90 lies exactly on the
        // tolerance and counts; 93 does not.
        let mut hits: Vec<Hit> = [100, 250, 420]
            .into_iter()
            .map(|step| Hit {
                reference_span: 92,
                ..hit(step, 90, 1.0, 5000.0, 0)
            })
            .collect();
        hits.push(Hit {
            reference_span: 93,
            ..hit(610, 90, 1.0, 5000.0, 0)
        });
        let found = as_before(&hits, &[0.996, 1.0]);
        assert_eq!(found.len(), 1);
        assert_eq!(found[0].hits, 3);
    }

    #[test]
    fn three_lines_of_one_asset_and_window_come_as_before() {
        let mut hits = Vec::new();
        for (start, count) in [(5000.0, 6), (6000.0, 4), (7000.0, 4), (8000.0, 3)] {
            hits.extend(
                [100, 250, 420, 610, 800, 1000]
                    .into_iter()
                    .take(count)
                    .map(|step| hit(step, 90, 1.0, start, 0)),
            );
        }
        let found = as_before(&hits, &SLOPES);
        let summary: Vec<(u32, f64)> = found.iter().map(|line| (line.hits, line.offset)).collect();
        assert_eq!(summary, [(6, 2500.0), (4, 3000.0), (4, 3500.0)]);
    }

    #[test]
    fn the_widest_band_is_counted_wherever_it_is_centred() {
        // The outside review's case: a band around 10 holds three.
        assert_eq!(widest_band([0, 9, 10, 11].into_iter()), 3);
        assert_eq!(widest_band([4, 4, 5, 3, 4].into_iter()), 5);
        assert_eq!(widest_band([-3, 0, 3, 6].into_iter()), 1);
        assert_eq!(widest_band([2, 4, 4, 6].into_iter()), 3);
        assert_eq!(widest_band(std::iter::empty()), 0);
    }

    #[test]
    fn the_most_frequent_shift_wins_and_ties_go_to_the_smaller_shift() {
        assert_eq!(most_frequent_shift([4, 4, 5, 3, 4].into_iter()), 4);
        assert_eq!(most_frequent_shift([2, -1, 2, -1].into_iter()), -1);
        assert_eq!(most_frequent_shift([1, -1].into_iter()), -1);
        assert_eq!(most_frequent_shift(std::iter::empty()), 0);
    }
}
