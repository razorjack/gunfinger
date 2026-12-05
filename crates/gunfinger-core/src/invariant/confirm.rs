//! The confirmation pass (brief 94): a second pass behind the invariant
//! engine's search that counts the reference's event points the query
//! confirms at each candidate's alignment.
//!
//! For each line of a detection's chain, every event point of the
//! reference whose expected place falls in the line's window of query time
//! is predicted in the query (time from the line's slope and offset,
//! frequency from the shift its playback implies) and looked for among the
//! query's event points within `TOLERANCE_STEPS` and `TOLERANCE_BINS`. The
//! same count with the reference moved by each of `DECOY_SHIFTS_SECONDS`
//! measures the chance level of that very line. This is the verification
//! stage of Sonnleitner & Widmer (2016), on event points, and the ladder
//! harness's peak verifier (`verifier.rs`, experiment 0054) with the
//! invariant engine's points. The alignment is never searched: a maximum
//! over offsets raises the chance count, and reached the next bar in 0054.
//!
//! Reference points are counted, never query points, and a query point
//! confirms at most one reference point per alignment, so a blend's extra
//! points count for no reference.

use std::collections::HashSet;

use super::profile::Profile;
use crate::confidence::Rule;
use crate::peaks::Peak;
use crate::search::WINDOW_SECONDS;
use crate::speed::Playback;

/// Detections of fewer first-pass hits are not confirmed: a quarter of
/// experiment 0304's rule, reached by a chain in 2 windows of 5 hits each.
pub const MIN_FIRST_HITS: u32 = 10;

/// How far from its expected place a query event point may lie and still
/// confirm a reference point, in steps and bins (half-widths). 0299 found
/// 99.4% of found points within 1 step of their place and 99.9% within 1
/// bin; the second step takes the slope's error (the rung lies within 0.2%
/// of the speed: 1.25 steps at the end of a window from its middle).
pub const TOLERANCE_STEPS: f64 = 2.0;
pub const TOLERANCE_BINS: f64 = 1.0;

/// The reference moved away from the alignment by these many seconds of
/// reference time measures chance. None is a whole number of bars at a
/// whole tempo between 160 and 180 beats per minute, so a loop repeating
/// every bar does not line up again (the peak verifier's shifts,
/// experiment 0054). Other tempos and shorter loops can line up with one
/// of them (5 s is 14 beats at 168), so a line's chance is the median of
/// the four, which one decoy on a repeat cannot move far.
pub const DECOY_SHIFTS_SECONDS: [f64; 4] = [-6.2, -5.0, 5.0, 6.2];

/// The acceptance registered for the pass in brief 95, opt-in in the
/// harness: confirmed evidence (`Check::evidence`) of 585, experiment
/// 0360's threshold, which 0304's procedure gives again when 2 windows
/// suffice, on a chain in 2 windows or more, and at least half the chain's
/// eligible points confirmed (`Check::meets_share`). No possible tier: it
/// starts at the confident threshold.
pub const ACCEPTED_RULE: Rule = Rule {
    min_hits: 585,
    min_windows: 2,
    min_possible_hits: 585,
};

/// The pass's settings as reports record them.
pub fn design() -> String {
    format!(
        "confirm-v1 min-hits={MIN_FIRST_HITS} tolerance=+-{TOLERANCE_STEPS}st+-{TOLERANCE_BINS}bin decoys={DECOY_SHIFTS_SECONDS:?}s"
    )
}

/// Where one line of a chain puts the reference in the query: `reference
/// step = slope x query step + offset_steps`, and `query bin = reference
/// bin + shift_bins`.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Alignment {
    /// The window of query time the line lies in.
    pub window: u32,
    pub slope: f64,
    pub offset_steps: f64,
    pub shift_bins: f64,
}

impl Alignment {
    /// The alignment of a line at `slope` with its offset in steps, its
    /// pitch shift the one `playback` implies: a turntable at speed `s`
    /// raises every frequency by `log2(s)` octaves, key lock by none.
    pub fn of_line(
        window: u32,
        slope: f64,
        offset_steps: f64,
        playback: Playback,
        profile: &Profile,
    ) -> Alignment {
        Alignment {
            window,
            slope,
            offset_steps,
            shift_bins: match playback {
                Playback::Turntable => profile.bins_shifted(slope),
                Playback::KeyLocked => 0.0,
            },
        }
    }

    /// The query step where a reference point at `reference_step` is
    /// expected.
    pub fn query_step(&self, reference_step: f64) -> f64 {
        (reference_step - self.offset_steps) / self.slope
    }

    pub fn reference_step(&self, query_step: f64) -> f64 {
        self.slope * query_step + self.offset_steps
    }

    pub fn query_bin(&self, reference_bin: f64) -> f64 {
        reference_bin + self.shift_bins
    }

    /// The same line with the reference moved `steps` later: query time `t`
    /// meets the reference `steps` after the place the line gives.
    pub fn moved(&self, steps: f64) -> Alignment {
        Alignment {
            offset_steps: self.offset_steps + steps,
            ..*self
        }
    }
}

/// Reference points expected in a line's window, and those the query
/// confirms.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub struct Count {
    pub eligible: u32,
    pub confirmed: u32,
}

impl Count {
    pub fn share(&self) -> Option<f64> {
        (self.eligible > 0).then(|| f64::from(self.confirmed) / f64::from(self.eligible))
    }
}

/// One line confirmed: at its alignment and at each decoy, in the order of
/// `DECOY_SHIFTS_SECONDS`.
#[derive(Clone, Debug, PartialEq)]
pub struct LineCheck {
    pub alignment: Alignment,
    pub aligned: Count,
    pub decoys: [Count; 4],
}

impl LineCheck {
    /// The median share of the decoys that have eligible points (of an
    /// even number, the mean of the middle two); 0 when none has.
    pub fn chance_share(&self) -> f64 {
        let mut shares: Vec<f64> = self.decoys.iter().filter_map(Count::share).collect();
        shares.sort_by(f64::total_cmp);
        match shares.len() {
            0 => 0.0,
            count if count % 2 == 1 => shares[count / 2],
            count => (shares[count / 2 - 1] + shares[count / 2]) / 2.0,
        }
    }

    /// The confirmed points chance gives this line's eligible points.
    pub fn expected_chance(&self) -> f64 {
        self.chance_share() * f64::from(self.aligned.eligible)
    }
}

/// A detection's chain confirmed, line by line in window order.
#[derive(Clone, Debug, PartialEq)]
pub struct Check {
    pub lines: Vec<LineCheck>,
}

impl Check {
    pub fn eligible(&self) -> u32 {
        self.lines.iter().map(|line| line.aligned.eligible).sum()
    }

    pub fn confirmed(&self) -> u32 {
        self.lines.iter().map(|line| line.aligned.confirmed).sum()
    }

    pub fn expected_chance(&self) -> f64 {
        self.lines.iter().map(LineCheck::expected_chance).sum()
    }

    /// Whether the query confirms at least half the chain's eligible
    /// points, summed over its lines (not line by line); never when no
    /// point is eligible.
    pub fn meets_share(&self) -> bool {
        let sum = |count: fn(&LineCheck) -> u32| -> u64 {
            self.lines.iter().map(|line| u64::from(count(line))).sum()
        };
        let eligible = sum(|line| line.aligned.eligible);
        eligible > 0 && 2 * sum(|line| line.aligned.confirmed) >= eligible
    }

    /// The confirmed evidence: confirmed points less those chance gives,
    /// summed over the lines, rounded down, and at least 0.
    pub fn evidence(&self) -> u32 {
        (f64::from(self.confirmed()) - self.expected_chance())
            .floor()
            .max(0.0) as u32
    }
}

/// A query's event points, ordered by step, for looking up by place.
pub struct QueryPoints {
    steps: Vec<f64>,
    bins: Vec<f64>,
    /// The query's length in steps: windows are cut to it.
    length_steps: f64,
}

impl QueryPoints {
    /// The points of `events` in a query of `length_steps` steps.
    pub fn new(events: &[Peak], length_steps: usize) -> QueryPoints {
        let mut points: Vec<(f64, f64)> = events
            .iter()
            .map(|event| (event.frame, f64::from(event.bin)))
            .collect();
        points.sort_by(|a, b| a.0.total_cmp(&b.0).then(a.1.total_cmp(&b.1)));
        QueryPoints {
            steps: points.iter().map(|point| point.0).collect(),
            bins: points.iter().map(|point| point.1).collect(),
            length_steps: length_steps as f64,
        }
    }

    /// The unused point nearest to (`step`, `bin`) within the tolerance,
    /// distances counted in half-widths.
    fn nearest(&self, step: f64, bin: f64, used: &HashSet<usize>) -> Option<usize> {
        let first = self
            .steps
            .partition_point(|&other| other < step - TOLERANCE_STEPS);
        let mut best: Option<(f64, usize)> = None;
        for point in first..self.steps.len() {
            let steps_away = self.steps[point] - step;
            if steps_away > TOLERANCE_STEPS {
                break;
            }
            let bins_away = self.bins[point] - bin;
            if bins_away.abs() > TOLERANCE_BINS || used.contains(&point) {
                continue;
            }
            let distance =
                (steps_away / TOLERANCE_STEPS).powi(2) + (bins_away / TOLERANCE_BINS).powi(2);
            if best.is_none_or(|(nearest, _)| distance < nearest) {
                best = Some((distance, point));
            }
        }
        best.map(|(_, point)| point)
    }
}

/// The reference points `reference` (ordered by step, as a record keeps
/// them) expected in `alignment`'s window of query time and in the
/// transform's bins, and those the query confirms.
pub fn count(
    query: &QueryPoints,
    reference: &[Peak],
    alignment: &Alignment,
    profile: &Profile,
) -> Count {
    let window_steps = profile.steps(WINDOW_SECONDS);
    let start = f64::from(alignment.window) * window_steps;
    let end = (start + window_steps).min(query.length_steps);
    let mut count = Count::default();
    if end <= start {
        return count;
    }
    let (first, last) = (
        alignment.reference_step(start),
        alignment.reference_step(end),
    );
    let from = reference.partition_point(|point| point.frame < first.min(last));
    let highest_bin = (profile.bins - 1) as f64;
    let mut used = HashSet::new();
    for point in &reference[from..] {
        if point.frame > first.max(last) {
            break;
        }
        let step = alignment.query_step(point.frame);
        let bin = alignment.query_bin(f64::from(point.bin));
        if !(start..end).contains(&step) || !(0.0..=highest_bin).contains(&bin) {
            continue;
        }
        count.eligible += 1;
        if let Some(found) = query.nearest(step, bin, &used) {
            used.insert(found);
            count.confirmed += 1;
        }
    }
    count
}

/// One line confirmed at its alignment and at each decoy.
pub fn check_line(
    query: &QueryPoints,
    reference: &[Peak],
    alignment: &Alignment,
    profile: &Profile,
) -> LineCheck {
    LineCheck {
        alignment: *alignment,
        aligned: count(query, reference, alignment, profile),
        decoys: DECOY_SHIFTS_SECONDS.map(|seconds| {
            count(
                query,
                reference,
                &alignment.moved(profile.steps(seconds)),
                profile,
            )
        }),
    }
}

/// A chain's lines confirmed, in the order given.
pub fn check(
    query: &QueryPoints,
    reference: &[Peak],
    alignments: &[Alignment],
    profile: &Profile,
) -> Check {
    Check {
        lines: alignments
            .iter()
            .map(|alignment| check_line(query, reference, alignment, profile))
            .collect(),
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    const PROFILE: Profile = Profile::VERSION_0;

    fn point(step: f64, bin: f32) -> Peak {
        Peak {
            frame: step,
            bin,
            magnitude: -20.0,
        }
    }

    /// Points spread over 30 s of steps and the bins, in step order, none
    /// two within a tile of each other.
    fn reference() -> Vec<Peak> {
        let mut points = Vec::new();
        let mut step = 3.0;
        let mut bin = 11.0_f32;
        while step < 3700.0 {
            points.push(point(step, bin));
            step += 13.0;
            bin = (bin + 97.0) % 340.0 + 5.0;
        }
        points
    }

    /// The reference played at `slope` from `offset_steps`, on a turntable:
    /// each point where the alignment puts it, rounded as event points are
    /// read.
    fn played(reference: &[Peak], alignment: &Alignment) -> Vec<Peak> {
        reference
            .iter()
            .map(|peak| {
                point(
                    alignment.query_step(peak.frame).round(),
                    alignment.query_bin(f64::from(peak.bin)).round() as f32,
                )
            })
            .filter(|peak| peak.frame >= 0.0 && (0.0..360.0).contains(&peak.bin))
            .collect()
    }

    #[test]
    fn a_faster_turntable_play_puts_the_reference_earlier_and_higher() {
        // 4% faster: the reference advances 1.04 steps per query step and
        // every frequency rises by 72 log2(1.04) = 4.07 bins.
        let alignment = Alignment::of_line(0, 1.04, 500.0, Playback::Turntable, &PROFILE);

        assert!((alignment.shift_bins - 4.074).abs() < 0.001);
        assert!((alignment.query_step(1540.0) - 1000.0).abs() < 1e-9);
        assert!((alignment.reference_step(1000.0) - 1540.0).abs() < 1e-9);
        assert!((alignment.query_bin(100.0) - 104.074).abs() < 0.001);
        let key_locked = Alignment::of_line(0, 1.04, 500.0, Playback::KeyLocked, &PROFILE);
        assert_eq!(key_locked.shift_bins, 0.0);
    }

    #[test]
    fn a_decoy_moves_the_reference_later_by_its_shift() {
        let alignment = Alignment::of_line(1, 0.97, 200.0, Playback::Turntable, &PROFILE);
        let decoy = alignment.moved(PROFILE.steps(5.0));

        // 5 s are 625 steps; the query meets the reference 625 steps later.
        assert_eq!(decoy.offset_steps, 825.0);
        assert!(
            (decoy.reference_step(300.0) - alignment.reference_step(300.0) - 625.0).abs() < 1e-9
        );
        assert_eq!(decoy.slope, alignment.slope);
        assert_eq!(decoy.shift_bins, alignment.shift_bins);
        // At no whole tempo of 160-180 beats per minute does a decoy lie
        // within the tolerance of a whole number of bars.
        for seconds in DECOY_SHIFTS_SECONDS {
            for bpm in 160..=180 {
                let bars = seconds.abs() * f64::from(bpm) / 240.0;
                let steps_off = (bars - bars.round()).abs() * 240.0 / f64::from(bpm) * 125.0;
                assert!(steps_off > TOLERANCE_STEPS, "{seconds} s at {bpm} BPM");
            }
        }
    }

    #[test]
    fn a_play_confirms_its_points_and_its_decoys_confirm_none() {
        let reference = reference();
        for (slope, playback) in [
            (1.0, Playback::Turntable),
            (0.93, Playback::Turntable),
            (1.07, Playback::Turntable),
            (1.05, Playback::KeyLocked),
        ] {
            let alignment = Alignment::of_line(1, slope, 150.0, playback, &PROFILE);
            let query = QueryPoints::new(&played(&reference, &alignment), 3750);

            let line = check_line(&query, &reference, &alignment, &PROFILE);

            assert!(line.aligned.eligible > 80, "{slope}: {line:?}");
            assert_eq!(line.aligned.confirmed, line.aligned.eligible, "{slope}");
            assert!(line.decoys.iter().all(|decoy| decoy.confirmed == 0));
            assert_eq!(line.chance_share(), 0.0);
        }
    }

    #[test]
    fn only_points_in_the_lines_window_and_the_query_are_eligible() {
        let reference = reference();
        let alignment = Alignment::of_line(2, 1.0, 0.0, Playback::Turntable, &PROFILE);
        // A query of 27 s: window 2 holds 20-27 s only.
        let query = QueryPoints::new(&played(&reference, &alignment), 3375);

        let counted = count(&query, &reference, &alignment, &PROFILE);

        let expected = reference
            .iter()
            .filter(|point| (2500.0..3375.0).contains(&point.frame))
            .count();
        assert_eq!(counted.eligible as usize, expected);
        assert_eq!(counted.confirmed, counted.eligible);
    }

    #[test]
    fn points_moved_beyond_the_tolerance_are_not_confirmed() {
        let reference = reference();
        let alignment = Alignment::of_line(0, 1.0, 0.0, Playback::Turntable, &PROFILE);
        let shifted = |steps: f64, bins: f32| -> Vec<Peak> {
            played(&reference, &alignment)
                .into_iter()
                .map(|peak| point(peak.frame + steps, peak.bin + bins))
                .collect()
        };

        let within = count(
            &QueryPoints::new(&shifted(2.0, 1.0), 1250),
            &reference,
            &alignment,
            &PROFILE,
        );
        let late = count(
            &QueryPoints::new(&shifted(2.5, 0.0), 1250),
            &reference,
            &alignment,
            &PROFILE,
        );
        let high = count(
            &QueryPoints::new(&shifted(0.0, 1.5), 1250),
            &reference,
            &alignment,
            &PROFILE,
        );

        assert!(within.eligible > 50);
        assert_eq!(within.confirmed, within.eligible);
        assert_eq!(late.confirmed, 0);
        assert_eq!(high.confirmed, 0);
    }

    #[test]
    fn a_query_point_confirms_one_reference_point_at_most() {
        // Two reference points one step apart, one query point between.
        let reference = vec![point(100.0, 50.0), point(101.0, 50.0)];
        let alignment = Alignment::of_line(0, 1.0, 0.0, Playback::Turntable, &PROFILE);
        let query = QueryPoints::new(&[point(100.6, 50.0)], 1250);

        let counted = count(&query, &reference, &alignment, &PROFILE);

        assert_eq!(
            counted,
            Count {
                eligible: 2,
                confirmed: 1
            }
        );
    }

    #[test]
    fn the_evidence_is_the_confirmed_points_less_chances() {
        let alignment = Alignment::of_line(0, 1.0, 0.0, Playback::Turntable, &PROFILE);
        let line = |confirmed: u32, eligible: u32, decoys: [(u32, u32); 4]| LineCheck {
            alignment,
            aligned: Count {
                eligible,
                confirmed,
            },
            decoys: decoys.map(|(confirmed, eligible)| Count {
                eligible,
                confirmed,
            }),
        };
        let check = Check {
            lines: vec![
                // Decoy shares 0.02, 0.04, none (no eligible point), 0.03.
                line(400, 500, [(10, 500), (20, 500), (0, 0), (15, 500)]),
                line(5, 400, [(4, 400), (8, 400), (6, 400), (6, 400)]),
            ],
        };

        assert!((check.lines[0].chance_share() - 0.03).abs() < 1e-12);
        assert!((check.expected_chance() - (15.0 + 6.0)).abs() < 1e-9);
        assert_eq!(check.confirmed(), 405);
        assert_eq!(check.eligible(), 900);
        assert_eq!(check.evidence(), 384);
        // One decoy on a repeat of the music moves the median little.
        let repeat = line(400, 500, [(5, 500), (5, 500), (10, 500), (250, 500)]);
        assert!((repeat.chance_share() - 0.015).abs() < 1e-12);
        let chance = Check {
            lines: vec![line(3, 400, [(6, 400), (6, 400), (6, 400), (6, 400)])],
        };
        assert_eq!(chance.evidence(), 0);
    }

    #[test]
    fn the_share_is_taken_over_the_chain_and_half_suffices() {
        let alignment = Alignment::of_line(0, 1.0, 0.0, Playback::Turntable, &PROFILE);
        let check = |counts: &[(u32, u32)]| Check {
            lines: counts
                .iter()
                .map(|&(confirmed, eligible)| LineCheck {
                    alignment,
                    aligned: Count {
                        eligible,
                        confirmed,
                    },
                    decoys: [Count::default(); 4],
                })
                .collect(),
        };

        assert!(check(&[(250, 500)]).meets_share());
        assert!(!check(&[(249, 500)]).meets_share());
        // An odd count: 251 of 501 is above half, 250 below it.
        assert!(check(&[(251, 501)]).meets_share());
        assert!(!check(&[(250, 501)]).meets_share());
        // One line at 0.2 and one at 0.68: 380 of 700 over the chain.
        assert!(check(&[(40, 200), (340, 500)]).meets_share());
        assert!(!check(&[(40, 200), (300, 500)]).meets_share());
        assert!(!check(&[(0, 0)]).meets_share());
        assert!(!check(&[]).meets_share());
        // Totals beyond u32 neither wrap nor overflow.
        assert!(check(&[(u32::MAX, u32::MAX), (1, 2)]).meets_share());
        assert!(!check(&[(0, u32::MAX), (1, u32::MAX)]).meets_share());
    }

    #[test]
    fn the_accepted_rule_is_585_points_in_2_windows_without_a_possible_tier() {
        assert_eq!(
            ACCEPTED_RULE,
            Rule {
                min_hits: 585,
                min_windows: 2,
                min_possible_hits: 585
            }
        );
    }
}
