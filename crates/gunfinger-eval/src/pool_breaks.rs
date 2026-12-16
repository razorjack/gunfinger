//! Pooling across one break in a play (brief 116, step 2; experiments
//! 0580-0583), in the harness: with `--pool-breaks`, every invariant
//! search of `invariant-nas panel`, `invariant-nas scan` and `robust`
//! also reports, for each file, a pair of segments of lines on either
//! side of one jump of reference time (a needle skip, a cue jump, a loop)
//! that passes the pooled rule (`RULE`), when no confident detection of
//! that file under the run's rule covers the pair's query span. Reports
//! gain a `pooled` list per query (per scan); detections and every other
//! field do not change.
//!
//! The lines are those `invariant::search_traced_on_grid(.., 0.0)` fits
//! before chaining, kept as `--break-lines` writes them (`break_lines.rs`:
//! lines of 4 x hits >= quota, of files with such lines in two windows or
//! more). The rule and its enumeration are `scripts/analysis/breaks.py`'s
//! (`segments`, `pair_stage`, `pooled`, `pooled_of`), with the same
//! floating arithmetic in the same order wherever it decides a threshold,
//! so that the harness and the script name the same pairs:
//!
//! - a side's hits and the total are compared with a setting in scaled
//!   hits by cross-multiplication, `20 x hits >= setting x quota`; the
//!   first side's hits are whole, the second side's are discounted by the
//!   share of their reference time the first side holds (a jump back, a
//!   loop) as `hits x (1 - share)` in `f64`, so the product `20 x hits`
//!   is taken in `f64` and compared with the whole `setting x quota`, as
//!   Python compares a float with a `Fraction`;
//! - sums run in the script's order and as Python's `sum` adds (whole
//!   numbers exactly, then Neumaier's compensated summation from the
//!   first float on, `python_sum`): the second side line by line, the
//!   total window by window in the order the windows first appear (the
//!   first side's lines, then the second's); a total of whole hits only
//!   is compared exactly.
//!
//! Of the pairs that pass, the one with the largest total is reported,
//! the first in the script's order of enumeration on a tie.

use std::cell::RefCell;
use std::sync::atomic::{AtomicBool, Ordering};

use gunfinger_core::confidence::Counted;
use gunfinger_core::index::IndexedAsset;
use gunfinger_core::invariant::{ChainWindow, TracedLine};
use gunfinger_core::search::Detection;
use serde::{Deserialize, Serialize};

/// The ladder's link (`chains.rs`): 4 frames of 16 ms plus 0.004 of the
/// time between the lines' centres.
const LINK_SECONDS: f64 = 4.0 * 128.0 / 8000.0;
const LINK_SLOPE: f64 = 0.004;

/// The pooled rule's settings (brief 116, step 2, registered in its D10).
pub struct Rule {
    /// Query seconds from one side's last hit to the other's first.
    pub gap: f64,
    /// The largest difference of speed among all lines of both sides.
    pub slopes: f64,
    /// Reference seconds; below it the link would have chained the sides.
    pub jump_min: f64,
    pub jump_max: f64,
    /// Scaled hits on each side.
    pub side: u32,
    /// Scaled hits over both sides, a shared window counted once.
    pub total: u32,
    /// Distinct windows over both sides.
    pub windows: usize,
}

pub const RULE: Rule = Rule {
    gap: 5.0,
    slopes: 0.004,
    jump_min: 0.5,
    jump_max: 30.0,
    side: 20,
    total: 79,
    windows: 3,
};

/// The first condition a pair fails, in the script's order (`STAGES`),
/// or `Pass`.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Stage {
    Gap,
    Slopes,
    JumpSmall,
    Jump,
    Side,
    Windows,
    Total,
    Pass,
}

/// A fitted line: its window, hits, mapping (reference seconds = speed x
/// query seconds + offset) and the query seconds of its first and last
/// hit.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Line {
    pub window: u32,
    pub hits: u32,
    pub speed: f64,
    pub offset: f64,
    pub first: f64,
    pub last: f64,
}

impl Line {
    fn reference(&self, t: f64) -> f64 {
        self.speed * t + self.offset
    }

    fn centre(&self) -> f64 {
        (self.first + self.last) / 2.0
    }

    fn reference_span(&self) -> (f64, f64) {
        let (a, b) = (self.reference(self.first), self.reference(self.last));
        (a.min(b), a.max(b))
    }
}

/// The ladder's link between a line and one in a later window.
fn links(e: &Line, l: &Line) -> bool {
    let t = l.centre();
    (e.reference(t) - l.reference(t)).abs() <= LINK_SECONDS + LINK_SLOPE * (t - e.centre()).abs()
}

/// Every chain of linked lines in consecutive windows, of 2 lines or
/// more, one per window, as indexes into `lines`, in the script's order:
/// from each line in turn, depth first, a chain listed before its
/// extensions.
fn segments(lines: &[Line]) -> Vec<Vec<usize>> {
    fn extend(lines: &[Line], path: &mut Vec<usize>, last: usize, out: &mut Vec<Vec<usize>>) {
        if path.len() >= 2 {
            out.push(path.clone());
        }
        let last = &lines[last];
        for (next, line) in lines.iter().enumerate() {
            if line.window == last.window + 1 && links(last, line) {
                path.push(next);
                extend(lines, path, next, out);
                path.pop();
            }
        }
    }
    let mut out = Vec::new();
    for start in 0..lines.len() {
        extend(lines, &mut vec![start], start, &mut out);
    }
    out
}

/// The length of `(a, b)` that the union of `spans` covers.
fn overlap((a, b): (f64, f64), spans: &[(f64, f64)]) -> f64 {
    let mut pieces: Vec<(f64, f64)> = spans
        .iter()
        .filter(|&&(x, y)| b.min(y) > a.max(x))
        .map(|&(x, y)| (a.max(x), b.min(y)))
        .collect();
    // As Python sorts the tuples: -0.0 and 0.0 are equal, so the ends
    // decide.
    pieces.sort_by(|p, q| p.partial_cmp(q).unwrap_or(std::cmp::Ordering::Equal));
    let (mut covered, mut end) = (0.0, a);
    for (x, y) in pieces {
        let x = x.max(end);
        if y > x {
            covered += y - x;
            end = y;
        }
    }
    covered
}

/// The share of the line's reference span that `spans` cover; a line of
/// one instant counts as covered when an interval holds it.
fn reused_share(line: &Line, spans: &[(f64, f64)]) -> f64 {
    let (a, b) = line.reference_span();
    if b - a <= 0.0 {
        return if spans.iter().any(|&(x, y)| x <= a && a <= y) {
            1.0
        } else {
            0.0
        };
    }
    overlap((a, b), spans) / (b - a)
}

fn scaled(hits: f64, quota: usize) -> f64 {
    hits * 20.0 / quota as f64
}

/// Whether whole `hits` reach `setting` scaled hits.
fn reaches(hits: u32, setting: u32, quota: usize) -> bool {
    20 * u128::from(hits) >= u128::from(setting) * quota as u128
}

/// Whether `hits`, discounted and so not whole, reach `setting` scaled
/// hits: `20 x hits` rounded in `f64`, then compared exactly with the
/// whole `setting x quota` (exact in `f64` below 2^53).
fn reaches_discounted(hits: f64, setting: u32, quota: usize) -> bool {
    20.0 * hits >= (u64::from(setting) * quota as u64) as f64
}

/// Hits as `breaks.py` holds them: whole, or discounted by a share of
/// reused reference time and so a float.
#[derive(Debug, Clone, Copy)]
enum Hits {
    Whole(u32),
    Discounted(f64),
}

impl Hits {
    fn value(self) -> f64 {
        match self {
            Hits::Whole(hits) => f64::from(hits),
            Hits::Discounted(hits) => hits,
        }
    }

    fn reaches(self, setting: u32, quota: usize) -> bool {
        match self {
            Hits::Whole(hits) => reaches(hits, setting, quota),
            Hits::Discounted(hits) => reaches_discounted(hits, setting, quota),
        }
    }
}

/// The sum that Python's built-in `sum` returns (CPython 3.12 and later):
/// whole numbers exactly until the first float, which is added to them
/// with one rounding; every later item, whole or not, through Neumaier's
/// compensated summation, the compensation added once at the end.
fn python_sum(items: impl IntoIterator<Item = Hits>) -> Hits {
    let mut items = items.into_iter();
    let mut whole: u64 = 0;
    let mut sum = loop {
        match items.next() {
            None => return Hits::Whole(u32::try_from(whole).unwrap_or(u32::MAX)),
            Some(Hits::Whole(hits)) => whole += u64::from(hits),
            Some(Hits::Discounted(hits)) => break whole as f64 + hits,
        }
    };
    let mut compensation = 0.0;
    for item in items {
        let x = item.value();
        let t = sum + x;
        if sum.abs() >= x.abs() {
            compensation += (sum - t) + x;
        } else {
            compensation += (x - t) + sum;
        }
        sum = t;
    }
    Hits::Discounted(sum + compensation)
}

/// A pair's evidence once it reaches the side test: both sides in scaled
/// hits (the second discounted), and from the window test on, the total
/// and the query spans the sides cover.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Evidence {
    pub jump: f64,
    pub side1: f64,
    pub side2: f64,
    pub total: f64,
    pub windows: usize,
}

/// The first condition the pair (`s1` before `s2`) fails, or `Pass`,
/// with its evidence where the script computes it.
fn pair_stage(
    lines: &[Line],
    s1: &[usize],
    s2: &[usize],
    quota: usize,
    rule: &Rule,
) -> (Stage, Option<Evidence>) {
    let a = &lines[s1[s1.len() - 1]];
    let b = &lines[s2[0]];
    if b.first - a.last > rule.gap {
        return (Stage::Gap, None);
    }
    let speeds = s1.iter().chain(s2).map(|&i| lines[i].speed);
    let fastest = speeds.clone().fold(f64::NEG_INFINITY, f64::max);
    let slowest = speeds.fold(f64::INFINITY, f64::min);
    if fastest - slowest > rule.slopes + 1e-12 {
        return (Stage::Slopes, None);
    }
    let t = (a.last + b.first) / 2.0;
    let jump = b.reference(t) - a.reference(t);
    if jump.abs() < rule.jump_min {
        return (Stage::JumpSmall, None);
    }
    if jump.abs() > rule.jump_max {
        return (Stage::Jump, None);
    }
    // The second side's hits on reference time the first side holds are
    // not counted again (a jump back, a loop), pro rata over its span.
    let first_spans: Vec<(f64, f64)> = s1.iter().map(|&i| lines[i].reference_span()).collect();
    let side1: u32 = s1.iter().map(|&i| lines[i].hits).sum();
    let kept2: Vec<(u32, f64)> = s2
        .iter()
        .map(|&i| {
            let line = &lines[i];
            let kept = f64::from(line.hits) * (1.0 - reused_share(line, &first_spans));
            (line.window, kept)
        })
        .collect();
    let side2 = python_sum(kept2.iter().map(|&(_, hits)| Hits::Discounted(hits))).value();
    let mut evidence = Evidence {
        jump,
        side1: scaled(f64::from(side1), quota),
        side2: scaled(side2, quota),
        total: 0.0,
        windows: 0,
    };
    if !(reaches(side1, rule.side, quota) && reaches_discounted(side2, rule.side, quota)) {
        return (Stage::Side, Some(evidence));
    }
    // Each window's strongest line, windows in the order they first appear.
    // As the script's `max(per_window.get(window, 0), hits)`: the held
    // value stays on a tie, and a new window starts from a whole 0.
    let mut per_window: Vec<(u32, Hits)> = Vec::new();
    let first_side = s1
        .iter()
        .map(|&i| (lines[i].window, Hits::Whole(lines[i].hits)));
    let second_side = kept2
        .iter()
        .map(|&(window, hits)| (window, Hits::Discounted(hits)));
    for (window, hits) in first_side.chain(second_side) {
        let held = match per_window.iter().position(|(w, _)| *w == window) {
            Some(at) => at,
            None => {
                per_window.push((window, Hits::Whole(0)));
                per_window.len() - 1
            }
        };
        if hits.value() > per_window[held].1.value() {
            per_window[held].1 = hits;
        }
    }
    let total = python_sum(per_window.iter().map(|&(_, hits)| hits));
    evidence.total = scaled(total.value(), quota);
    evidence.windows = per_window.len();
    if per_window.len() < rule.windows {
        return (Stage::Windows, Some(evidence));
    }
    if !total.reaches(rule.total, quota) {
        return (Stage::Total, Some(evidence));
    }
    (Stage::Pass, Some(evidence))
}

/// One side of a pooled play: the query span its lines cover, from its
/// first line's first hit to its last line's last, and the mapping of its
/// line at the break (the first side's last line, the second side's
/// first), whose difference at the break is the jump.
#[derive(Debug, Clone, Copy, PartialEq, Serialize, Deserialize)]
pub struct Side {
    pub start_seconds: f64,
    pub end_seconds: f64,
    pub speed: f64,
    pub offset_seconds: f64,
    /// The side's hits x 20 / quota; the second side's without its hits
    /// on reference time the first side holds.
    pub scaled_hits: f64,
    pub lines: usize,
}

/// A pair of segments of one file that passes the pooled rule.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct Pooled {
    pub asset: String,
    /// Both sides' hits x 20 / quota, each window's strongest line once.
    pub scaled_hits: f64,
    pub windows: usize,
    /// Reference seconds the second side's mapping lies after the
    /// first's at the break (negative: a jump back).
    pub jump_seconds: f64,
    pub sides: [Side; 2],
}

/// The pair of `lines` (one file's) that passes `rule` with the largest
/// total, the first in the script's order on a tie; pairs whose query
/// span overlaps one of `confident` (that file's confident detections)
/// are left out.
pub fn pooled(
    lines: &[Line],
    quota: usize,
    rule: &Rule,
    confident: &[(f64, f64)],
) -> Option<(Vec<usize>, Vec<usize>, Evidence)> {
    let segments = segments(lines);
    let mut best: Option<(&Vec<usize>, &Vec<usize>, Evidence)> = None;
    for s1 in &segments {
        let a = &lines[s1[s1.len() - 1]];
        for s2 in &segments {
            let b = &lines[s2[0]];
            if b.window != a.window && b.window != a.window + 1 {
                continue;
            }
            if a.last >= b.first || s1.len() + s2.len() < 3 {
                continue;
            }
            let (lo, hi) = (lines[s1[0]].first, lines[s2[s2.len() - 1]].last);
            if confident.iter().any(|&(x, y)| x < hi && lo < y) {
                continue;
            }
            if let (Stage::Pass, Some(evidence)) = pair_stage(lines, s1, s2, quota, rule)
                && best.is_none_or(|(_, _, held)| evidence.total > held.total)
            {
                best = Some((s1, s2, evidence));
            }
        }
    }
    best.map(|(s1, s2, evidence)| (s1.clone(), s2.clone(), evidence))
}

/// The pooled play of `lines`, one file's, as reports give it.
fn play(asset: &str, lines: &[Line], quota: usize, confident: &[(f64, f64)]) -> Option<Pooled> {
    let (s1, s2, evidence) = pooled(lines, quota, &RULE, confident)?;
    let side = |segment: &[usize], at: usize, scaled_hits: f64| {
        let line = &lines[segment[at]];
        Side {
            start_seconds: lines[segment[0]].first,
            end_seconds: lines[segment[segment.len() - 1]].last,
            speed: line.speed,
            offset_seconds: line.offset,
            scaled_hits,
            lines: segment.len(),
        }
    };
    Some(Pooled {
        asset: asset.to_owned(),
        scaled_hits: evidence.total,
        windows: evidence.windows,
        jump_seconds: evidence.jump,
        sides: [
            side(&s1, s1.len() - 1, evidence.side1),
            side(&s2, 0, evidence.side2),
        ],
    })
}

static ENABLED: AtomicBool = AtomicBool::new(false);

thread_local! {
    static LAST: RefCell<Option<Vec<Pooled>>> = const { RefCell::new(None) };
}

/// Makes every invariant search of this process pool its lines.
pub fn enable() {
    ENABLED.store(true, Ordering::Relaxed);
}

pub fn enabled() -> bool {
    ENABLED.load(Ordering::Relaxed)
}

/// The pooled plays of the last search on this thread, taken so that
/// the next search starts afresh; `None` unless pooling is enabled.
pub fn take() -> Option<Vec<Pooled>> {
    LAST.with(|cell| cell.borrow_mut().take())
}

/// Pools a search's `lines` (in asset and window order, as the search
/// returns them) for each file of `assets` with lines in two windows,
/// leaving out the query spans of the file's `traced` detections that are
/// confident under the run's rule at the reference's `quota`, and keeps
/// the plays for `take` on this thread.
pub fn record(
    assets: &[IndexedAsset],
    lines: &[TracedLine],
    traced: &[(Detection, Vec<ChainWindow>)],
    quota: usize,
) {
    let mut plays = Vec::new();
    for (path, kept) in crate::break_lines::kept_lines(assets, lines, quota) {
        let lines: Vec<Line> = kept
            .iter()
            .map(|&(window, hits, speed, offset, first, last)| Line {
                window,
                hits,
                speed,
                offset,
                first,
                last,
            })
            .collect();
        let confident: Vec<(f64, f64)> = traced
            .iter()
            .filter(|(detection, _)| assets[detection.asset.0 as usize].path == path)
            .filter(|(detection, windows)| {
                let mut evidence = detection.evidence;
                evidence.counted = Some(Counted::of(windows.iter().map(|w| w.hits), quota));
                evidence.is_confident()
            })
            .map(|(detection, _)| (detection.start_seconds, detection.end_seconds))
            .collect();
        plays.extend(play(path, &lines, quota, &confident));
    }
    LAST.with(|cell| *cell.borrow_mut() = Some(plays));
}

#[cfg(test)]
mod tests {
    use super::*;

    /// A line of `hits` in `window` (10 s each), on the mapping
    /// reference = `speed` x t + `offset`, from `first` to `last`.
    fn line(window: u32, hits: u32, speed: f64, offset: f64, first: f64, last: f64) -> Line {
        Line {
            window,
            hits,
            speed,
            offset,
            first,
            last,
        }
    }

    /// A needle skip forward of 2 s at 15 s: two lines on each side,
    /// window 1 holding one of each, at quota 40 (10 hits make 5 scaled).
    fn skip_forward() -> Vec<Line> {
        vec![
            line(0, 60, 1.0, 100.0, 0.1, 9.9),
            line(1, 40, 1.0, 100.0, 10.1, 14.9),
            line(1, 30, 1.0, 102.0, 15.2, 19.9),
            line(2, 60, 1.0, 102.0, 20.1, 29.9),
        ]
    }

    #[test]
    fn segments_are_linked_lines_in_consecutive_windows_in_the_scripts_order() {
        let lines = skip_forward();
        assert_eq!(segments(&lines), [vec![0, 1], vec![2, 3]]);
        // A line linking two in the next window starts two chains.
        let mut forked = lines.clone();
        forked.push(line(1, 20, 1.0, 100.01, 10.5, 12.0));
        assert_eq!(
            segments(&forked),
            [vec![0, 1], vec![0, 4], vec![2, 3]],
            "depth first from each line in turn"
        );
    }

    #[test]
    fn a_skip_forward_pools_both_sides() {
        let lines = skip_forward();
        let (s1, s2, evidence) = pooled(&lines, 40, &RULE, &[]).unwrap();
        assert_eq!((s1, s2), (vec![0, 1], vec![2, 3]));
        // Sides of 100 and 90 hits; window 1 keeps its stronger line (40).
        assert_eq!(evidence.side1, 50.0);
        assert_eq!(evidence.side2, 45.0);
        assert_eq!(evidence.total, 80.0);
        assert_eq!(evidence.windows, 3);
        assert!((evidence.jump - 2.0).abs() < 1e-9);

        let play = play("a.mp3", &lines, 40, &[]).unwrap();
        assert_eq!(play.sides[0].start_seconds, 0.1);
        assert_eq!(play.sides[0].end_seconds, 14.9);
        assert_eq!(play.sides[1].start_seconds, 15.2);
        assert_eq!(play.sides[1].offset_seconds, 102.0);
        assert_eq!(play.scaled_hits, 80.0);
    }

    #[test]
    fn the_total_decides_at_its_threshold() {
        // 158 hits at quota 40 make 79 scaled hits, the rule's total.
        let mut lines = skip_forward();
        lines[3].hits = 58;
        assert_eq!(pooled(&lines, 40, &RULE, &[]).unwrap().2.total, 79.0);
        lines[3].hits = 57;
        let (s1, s2) = (vec![0, 1], vec![2, 3]);
        assert_eq!(pair_stage(&lines, &s1, &s2, 40, &RULE).0, Stage::Total);
        assert!(pooled(&lines, 40, &RULE, &[]).is_none());
    }

    #[test]
    fn sums_follow_python_so_a_total_a_rounding_below_the_setting_fails() {
        // Review 2's case: a plain left fold gives a total of exactly 79
        // scaled hits, Python's compensated `sum` 78.99999999999999.
        let rows = [
            (19, 0.0, 7.0),
            (19, 12.0, 19.0),
            (18, 20.0, 29.0),
            (111, 30.0, 37.0),
            (12, 41.0, 47.0),
            (64, 52.0, 59.0),
        ];
        let lines: Vec<Line> = rows
            .iter()
            .enumerate()
            .map(|(i, &(hits, first, last))| {
                let offset = if i < 3 { 0.0 } else { -26.0 };
                line((first / 10.0) as u32, hits, 1.0, offset, first, last)
            })
            .collect();
        let (s1, s2) = (vec![0, 1, 2], vec![3, 4, 5]);
        let (stage, evidence) = pair_stage(&lines, &s1, &s2, 40, &RULE);
        assert_eq!(stage, Stage::Total);
        assert_eq!(evidence.unwrap().total, 78.99999999999999);
        assert!(pooled(&lines, 40, &RULE, &[]).is_none());
    }

    #[test]
    fn python_sum_compensates_from_the_first_float_on() {
        let sum = |items: &[Hits]| python_sum(items.iter().copied()).value();
        assert_eq!(sum(&[Hits::Whole(2), Hits::Whole(3)]), 5.0);
        assert!(matches!(
            python_sum([Hits::Whole(2), Hits::Whole(3)]),
            Hits::Whole(5)
        ));
        assert_eq!(sum(&[Hits::Discounted(0.1); 10]), 1.0);
        assert_eq!(
            sum(&[Hits::Discounted(1e16), Hits::Whole(1), Hits::Whole(1)]),
            1.0000000000000002e16
        );
    }

    #[test]
    fn a_confident_detection_over_the_pair_leaves_it_out() {
        let lines = skip_forward();
        assert!(pooled(&lines, 40, &RULE, &[(20.0, 29.9)]).is_none());
        assert!(pooled(&lines, 40, &RULE, &[(29.0, 40.0)]).is_none());
        // A span that only touches the pair's end does not overlap it.
        assert!(pooled(&lines, 40, &RULE, &[(29.9, 40.0)]).is_some());
    }

    #[test]
    fn a_jump_back_does_not_count_reused_reference_twice() {
        // A jump back of 4 s at 15 s: the second side plays reference
        // 111.2-115.9 (its line in window 1), of which the first side's
        // line in window 1 held 111.2-114.9.
        let lines = vec![
            line(0, 60, 1.0, 100.0, 0.1, 9.9),
            line(1, 40, 1.0, 100.0, 10.1, 14.9),
            line(1, 47, 1.0, 96.0, 15.2, 19.9),
            line(2, 60, 1.0, 96.0, 20.1, 29.9),
        ];
        let (s1, s2) = (vec![0, 1], vec![2, 3]);
        let (stage, evidence) = pair_stage(&lines, &s1, &s2, 40, &RULE);
        let evidence = evidence.unwrap();
        assert!((evidence.jump + 4.0).abs() < 1e-9);
        // Reference spans: the first side 100.1-109.9 and 110.1-114.9;
        // the second side's line in window 1 covers 111.2-115.9, of which
        // 111.2-114.9 (3.7 of 4.7 s) is the first side's; window 2's
        // (116.1-125.9) is new.
        let share = (114.9 - 111.2) / (115.9 - 111.2);
        let kept = 47.0 * (1.0 - share);
        assert!((evidence.side2 - (kept + 60.0) * 0.5).abs() < 1e-9);
        // Window 1 keeps the first side's 40 hits, stronger than the kept.
        assert!(kept < 40.0);
        assert!((evidence.total - (60.0 + 40.0 + 60.0) * 0.5).abs() < 1e-9);
        assert_eq!(stage, Stage::Pass);

        // A loop that plays the first side's reference wholly again keeps
        // none of the second side's line in the shared window.
        let looped = vec![
            line(0, 60, 1.0, 100.0, 0.1, 9.9),
            line(1, 40, 1.0, 100.0, 10.1, 14.9),
            line(1, 47, 1.0, 95.0, 15.2, 19.9),
            line(2, 60, 1.0, 95.0, 20.1, 29.9),
        ];
        let (_, evidence) = pair_stage(&looped, &s1, &s2, 40, &RULE);
        // 110.2-114.9 lies within the first side's 110.1-114.9.
        let evidence = evidence.unwrap();
        assert!((evidence.side2 - 60.0 * 0.5).abs() < 1e-9);
    }

    #[test]
    fn each_condition_stops_the_pair_in_the_scripts_order() {
        let (s1, s2) = (vec![0, 1], vec![2, 3]);
        let stage = |lines: &[Line]| pair_stage(lines, &s1, &s2, 40, &RULE).0;
        let mut gap = skip_forward();
        gap[2].first = 20.0;
        gap[2].window = 2;
        gap[3].window = 3;
        assert_eq!(stage(&gap), Stage::Gap);
        let mut slopes = skip_forward();
        slopes[3].speed = 1.005;
        assert_eq!(stage(&slopes), Stage::Slopes);
        let mut small = skip_forward();
        small[2].offset = 100.3;
        assert_eq!(stage(&small), Stage::JumpSmall);
        let mut far = skip_forward();
        far[2].offset = 140.0;
        assert_eq!(stage(&far), Stage::Jump);
        let mut weak = skip_forward();
        weak[0].hits = 0;
        weak[1].hits = 39;
        assert_eq!(stage(&weak), Stage::Side);
    }

    #[test]
    fn the_largest_total_is_reported_and_the_first_on_a_tie() {
        // Two candidate second sides in window 1: the stronger wins.
        let mut lines = skip_forward();
        lines.push(line(1, 35, 1.0, 104.0, 15.3, 19.9));
        lines.push(line(2, 80, 1.0, 104.0, 20.1, 29.9));
        let (_, s2, _) = pooled(&lines, 40, &RULE, &[]).unwrap();
        assert_eq!(s2, vec![4, 5]);
        // Equal totals: the first enumerated stays.
        lines[5].hits = 60;
        lines[4].hits = 30;
        let (_, s2, _) = pooled(&lines, 40, &RULE, &[]).unwrap();
        assert_eq!(s2, vec![2, 3]);
    }
}
