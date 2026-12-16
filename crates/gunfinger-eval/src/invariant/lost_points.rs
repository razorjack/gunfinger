//! Why reference event points are not found again (brief 121, step 1):
//! `event-survival --lost-points`.
//!
//! Every reference event point counted by `survival` is described on the
//! reference's side by two properties of the transform around it: its
//! margin, the level over the largest other peak of its tile (a value
//! larger than the bins beside it, outside the point's own 3 x 3), and its
//! shape, whether its energy is broad in frequency (as a drum transient's
//! is) or broad in time (as a tonal part's is). A point not found again
//! is then given the first cause that applies, on the query's transform
//! at the place the speed puts it:
//!
//! 1. moved: a query point lies a little beyond the tolerance of a point
//!    found again (at most `MOVED_STEPS` steps and `MOVED_BINS` bins away),
//!    in time, in frequency or both;
//! 2. below the floor: the largest value within the tolerance is quieter
//!    than the profile's floor;
//! 3. a neighbour won: that value is not the maximum of its tile, with
//!    the winner's lead in dB, whether it lies further in time or in
//!    frequency (each against the tile's half-size), whether it lies near
//!    (within `MOVED_STEPS` and `MOVED_BINS` of the value, so that it may
//!    be the same peak displaced rather than another), and how far the
//!    value fell below the reference point's own energy;
//! 4. other: the value is its tile's maximum but no point was kept within
//!    the tolerance (the 3 x 3 move took it away).
//!
//! The tolerances are those of a point found again in `survival`, so a
//! point counted as moved here is still lost there.

use gunfinger_core::invariant::Profile;
use gunfinger_core::invariant::hash::EventPoint;
use gunfinger_core::invariant::transform::Transform;
use serde::Serialize;

/// How far beyond the found tolerance (2 steps, 1 bin) a query point still
/// counts as the reference point moved.
const MOVED_STEPS: f64 = 4.0;
const MOVED_BINS: f64 = 2.0;
/// The found tolerance of `survival`, repeated here for the window whose
/// largest value is classified.
const FOUND_STEPS: f64 = 2.0;
const FOUND_BINS: f64 = 1.0;
/// Edges of the dB classes of a margin and of a winner's lead: under 1,
/// 1-3, 3-6, 6 and over.
const DB_EDGES: [f32; 3] = [1.0, 3.0, 6.0];
/// A sinusoid's 3 dB width in bins under version 0's atoms (design note,
/// O4); a point twice as wide is broad in frequency.
const SINUSOID_BINS: f64 = 2.9;
/// The 3 dB width in time of an atom's response to an impulse, as a share
/// of the atom's length: a Hann window squared is above half its peak over
/// 0.364 of its length.
const IMPULSE_SHARE: f64 = 0.364;

/// The energies of a stretch of steps, every bin.
pub struct Energies {
    /// The first step held.
    pub first: usize,
    pub bins: usize,
    pub values: Vec<f32>,
}

impl Energies {
    /// The energies of `samples` in `steps`.
    pub fn of(
        samples: &[f32],
        profile: &Profile,
        transform: &Transform,
        steps: std::ops::Range<usize>,
    ) -> Energies {
        let mut values = Vec::with_capacity(steps.len() * profile.bins);
        let first = steps.start;
        transform.for_each_step(samples, steps, |energies| {
            values.extend_from_slice(energies);
        });
        Energies {
            first,
            bins: profile.bins,
            values,
        }
    }

    fn get(&self, step: i64, bin: i64) -> Option<f32> {
        let row = step - self.first as i64;
        let steps = (self.values.len() / self.bins) as i64;
        ((0..steps).contains(&row) && (0..self.bins as i64).contains(&bin))
            .then(|| self.values[row as usize * self.bins + bin as usize])
    }

    /// The largest value of the tile centred on `(step, bin)`, the centre
    /// left out, and where it lies; with `peaks_apart`, only values larger
    /// than the bins beside them and outside the centre's 3 x 3.
    fn tile_rival(
        &self,
        profile: &Profile,
        step: i64,
        bin: i64,
        peaks_apart: bool,
    ) -> Option<(f32, i64, i64)> {
        let (steps, bins) = (profile.tile_steps as i64, profile.tile_bins as i64);
        let mut best: Option<(f32, i64, i64)> = None;
        for near_step in step - steps..=step + steps {
            for near_bin in bin - bins..=bin + bins {
                if (near_step, near_bin) == (step, bin) {
                    continue;
                }
                if peaks_apart {
                    let inside = (near_step - step).abs() <= 1 && (near_bin - bin).abs() <= 1;
                    let value = self.get(near_step, near_bin).unwrap_or(0.0);
                    let beside = |other: i64| self.get(near_step, other).unwrap_or(0.0);
                    if inside || beside(near_bin - 1) >= value || beside(near_bin + 1) >= value {
                        continue;
                    }
                }
                if let Some(value) = self.get(near_step, near_bin)
                    && best.is_none_or(|(largest, _, _)| value > largest)
                {
                    best = Some((value, near_step - step, near_bin - bin));
                }
            }
        }
        best
    }
}

/// The reference's side of a point: its margin class and shape class.
#[derive(Debug, Clone, Copy)]
pub struct Described {
    margin: usize,
    shape: Shape,
    /// The point's energy in the reference.
    energy: f32,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
enum Shape {
    /// Broad in frequency, not in time: a transient.
    Transient,
    /// Broad in time, not in frequency: a tonal part.
    Tonal,
    Both,
    Neither,
}

impl Shape {
    fn index(self) -> usize {
        match self {
            Shape::Transient => 0,
            Shape::Tonal => 1,
            Shape::Both => 2,
            Shape::Neither => 3,
        }
    }
}

fn db_class(decibels: f32) -> usize {
    DB_EDGES.iter().filter(|&&edge| decibels >= edge).count()
}

/// The reference's side of `point`, or none when the energies do not
/// hold its tile.
pub fn describe(profile: &Profile, energies: &Energies, point: &EventPoint) -> Option<Described> {
    let (step, bin) = (i64::from(point.step), i64::from(point.bin));
    let value = energies.get(step, bin)?;
    energies.get(step - profile.tile_steps as i64, bin)?;
    energies.get(step + profile.tile_steps as i64, bin)?;
    let rival = energies
        .tile_rival(profile, step, bin, true)
        .map_or(0.0, |(rival, _, _)| rival);
    let margin = 10.0 * (value / rival.max(f32::MIN_POSITIVE)).log10();
    // Widths at half the point's energy, along each axis, within the tile.
    let width = |along_time: bool, reach: i64| {
        let mut width = 1;
        for sign in [-1, 1] {
            for distance in 1..=reach {
                let near = if along_time {
                    energies.get(step + sign * distance, bin)
                } else {
                    energies.get(step, bin + sign * distance)
                };
                match near {
                    Some(near) if near >= 0.5 * value => width += 1,
                    _ => break,
                }
            }
        }
        f64::from(width)
    };
    let time_width = width(true, profile.tile_steps as i64);
    let bin_width = width(false, profile.tile_bins as i64);
    let impulse_steps =
        IMPULSE_SHARE * profile.atom_samples(usize::from(point.bin)) as f64 / profile.step as f64;
    let broad_in_frequency = bin_width >= 2.0 * SINUSOID_BINS;
    let broad_in_time = time_width >= (2.0 * impulse_steps).max(3.0);
    let shape = match (broad_in_frequency, broad_in_time) {
        (true, false) => Shape::Transient,
        (false, true) => Shape::Tonal,
        (true, true) => Shape::Both,
        (false, false) => Shape::Neither,
    };
    Some(Described {
        margin: db_class(margin),
        shape,
        energy: value,
    })
}

/// Counts of one octave of reference bins.
#[derive(Clone, Default, Serialize)]
pub struct LostOctave {
    /// Points described on the reference's side, and of them those lost.
    pub points: u64,
    pub lost: u64,
    /// Lost points by cause (the module's order).
    pub moved_in_time: u64,
    pub moved_in_frequency: u64,
    pub moved_in_both: u64,
    pub below_floor: u64,
    pub neighbour_won: u64,
    pub other: u64,
    /// A winning neighbour's lead in dB: under 1, 1-3, 3-6, 6 and over;
    /// and whether it lay further in time than in frequency (each against
    /// the tile's half-size) or not.
    pub neighbour_lead: [u64; 4],
    pub neighbour_further_in_time: u64,
    pub neighbour_further_in_frequency: u64,
    /// Winners within `MOVED_STEPS` steps and `MOVED_BINS` bins of the
    /// value they beat: possibly the point's own peak displaced.
    pub neighbour_near: u64,
    /// When a neighbour won: how far the largest value at the point's place
    /// lay below the reference point's energy, in the dB classes (a value
    /// above it counts as under 1 dB).
    pub neighbour_own_fall: [u64; 4],
    /// Every point, and the lost, by the reference margin's class (under
    /// 1 dB, 1-3, 3-6, 6 and over) and by shape (transient, tonal, both,
    /// neither).
    pub margin: [u64; 4],
    pub margin_lost: [u64; 4],
    pub shape: [u64; 4],
    pub shape_lost: [u64; 4],
}

impl LostOctave {
    pub fn add(&mut self, other: &LostOctave) {
        self.points += other.points;
        self.lost += other.lost;
        self.moved_in_time += other.moved_in_time;
        self.moved_in_frequency += other.moved_in_frequency;
        self.moved_in_both += other.moved_in_both;
        self.below_floor += other.below_floor;
        self.neighbour_won += other.neighbour_won;
        self.other += other.other;
        add_each(&mut self.neighbour_lead, &other.neighbour_lead);
        add_each(&mut self.neighbour_own_fall, &other.neighbour_own_fall);
        self.neighbour_further_in_time += other.neighbour_further_in_time;
        self.neighbour_further_in_frequency += other.neighbour_further_in_frequency;
        self.neighbour_near += other.neighbour_near;
        add_each(&mut self.margin, &other.margin);
        add_each(&mut self.margin_lost, &other.margin_lost);
        add_each(&mut self.shape, &other.shape);
        add_each(&mut self.shape_lost, &other.shape_lost);
    }

    /// Counts a reference point described as `described`, found again or
    /// not; a lost point is classified at the query place `(step, bin)`
    /// among `query` points (ordered by step) and the query's energies.
    #[allow(clippy::too_many_arguments)]
    pub fn count(
        &mut self,
        profile: &Profile,
        described: Described,
        found: bool,
        query: &[EventPoint],
        energies: &Energies,
        step: f64,
        bin: f64,
    ) {
        self.points += 1;
        self.margin[described.margin] += 1;
        self.shape[described.shape.index()] += 1;
        if found {
            return;
        }
        self.lost += 1;
        self.margin_lost[described.margin] += 1;
        self.shape_lost[described.shape.index()] += 1;

        // 1. A query point a little beyond the tolerance.
        let from = query.partition_point(|point| f64::from(point.step) < step - MOVED_STEPS);
        let moved = query[from..]
            .iter()
            .take_while(|point| f64::from(point.step) <= step + MOVED_STEPS)
            .filter(|point| (f64::from(point.bin) - bin).abs() <= MOVED_BINS)
            .map(|point| {
                (
                    (f64::from(point.step) - step).abs(),
                    (f64::from(point.bin) - bin).abs(),
                )
            })
            .min_by(|a, b| {
                (a.0 / MOVED_STEPS + a.1 / MOVED_BINS)
                    .total_cmp(&(b.0 / MOVED_STEPS + b.1 / MOVED_BINS))
            });
        if let Some((steps, bins)) = moved {
            match (steps > FOUND_STEPS, bins > FOUND_BINS) {
                (true, false) => self.moved_in_time += 1,
                (false, true) => self.moved_in_frequency += 1,
                _ => self.moved_in_both += 1,
            }
            return;
        }

        // 2-4. The largest value within the tolerance.
        let mut largest: Option<(f32, i64, i64)> = None;
        for near_step in (step - FOUND_STEPS).ceil() as i64..=(step + FOUND_STEPS).floor() as i64 {
            for near_bin in (bin - FOUND_BINS).ceil() as i64..=(bin + FOUND_BINS).floor() as i64 {
                if let Some(value) = energies.get(near_step, near_bin)
                    && largest.is_none_or(|(best, _, _)| value > best)
                {
                    largest = Some((value, near_step, near_bin));
                }
            }
        }
        let Some((value, at_step, at_bin)) = largest else {
            self.other += 1;
            return;
        };
        if 10.0 * value.max(f32::MIN_POSITIVE).log10() < profile.floor_db {
            self.below_floor += 1;
            return;
        }
        match energies.tile_rival(profile, at_step, at_bin, false) {
            Some((rival, steps, bins)) if rival >= value => {
                self.neighbour_won += 1;
                let fall = 10.0 * (described.energy / value.max(f32::MIN_POSITIVE)).log10();
                self.neighbour_own_fall[db_class(fall)] += 1;
                let lead = 10.0 * (rival / value.max(f32::MIN_POSITIVE)).log10();
                self.neighbour_lead[db_class(lead)] += 1;
                if steps.unsigned_abs() as f64 <= MOVED_STEPS
                    && bins.unsigned_abs() as f64 <= MOVED_BINS
                {
                    self.neighbour_near += 1;
                }
                let in_time = steps.unsigned_abs() as f64 / profile.tile_steps as f64;
                let in_frequency = bins.unsigned_abs() as f64 / profile.tile_bins as f64;
                if in_time > in_frequency {
                    self.neighbour_further_in_time += 1;
                } else {
                    self.neighbour_further_in_frequency += 1;
                }
            }
            _ => self.other += 1,
        }
    }
}

fn add_each(sums: &mut [u64], other: &[u64]) {
    for (sum, other) in sums.iter_mut().zip(other) {
        *sum += other;
    }
}

#[cfg(test)]
mod tests {
    use gunfinger_core::peaks::Peak;

    use super::*;

    const PROFILE: Profile = Profile {
        lowest_hz: 1760.0,
        bins: 40,
        tile_steps: 3,
        tile_bins: 6,
        ..Profile::VERSION_0
    };

    /// Energies of 20 steps of 40 bins, silent but for `(step, bin, value)`.
    fn energies(values: &[(usize, usize, f32)]) -> Energies {
        let mut grid = vec![0.0; 20 * 40];
        for &(step, bin, value) in values {
            grid[step * 40 + bin] = value;
        }
        Energies {
            first: 0,
            bins: 40,
            values: grid,
        }
    }

    fn point(step: u32, bin: u16) -> EventPoint {
        EventPoint::from(&Peak {
            frame: f64::from(step),
            bin: f32::from(bin),
            magnitude: 100.0,
        })
    }

    #[test]
    fn a_point_a_little_beyond_the_tolerance_moved_in_time() {
        let reference = energies(&[(10, 20, 1.0)]);
        let described = describe(&PROFILE, &reference, &point(10, 20)).unwrap();
        let mut octave = LostOctave::default();

        octave.count(
            &PROFILE,
            described,
            false,
            &[point(13, 20)],
            &energies(&[]),
            10.0,
            20.0,
        );

        assert_eq!(
            (octave.points, octave.lost, octave.moved_in_time),
            (1, 1, 1)
        );
    }

    #[test]
    fn a_louder_neighbour_in_the_tile_won_and_its_lead_is_counted() {
        let reference = energies(&[(10, 20, 1.0)]);
        let described = describe(&PROFILE, &reference, &point(10, 20)).unwrap();
        // In the query the point is there, but a value 4 dB louder lies in
        // its tile, 3 steps later and a bin up, and no point was kept.
        let query = energies(&[(10, 20, 1e-3), (13, 21, 2.5e-3)]);
        let mut octave = LostOctave::default();

        octave.count(&PROFILE, described, false, &[], &query, 10.0, 20.0);

        assert_eq!(octave.neighbour_won, 1);
        assert_eq!(octave.neighbour_lead, [0, 0, 1, 0]);
        // 1 against 1e-3: 30 dB below the reference's point.
        assert_eq!(octave.neighbour_own_fall, [0, 0, 0, 1]);
        assert_eq!(octave.neighbour_further_in_time, 1);
        assert_eq!(octave.neighbour_near, 1);
    }

    #[test]
    fn a_quiet_place_is_below_the_floor_and_a_found_point_is_not_lost() {
        let reference = energies(&[(10, 20, 1.0)]);
        let described = describe(&PROFILE, &reference, &point(10, 20)).unwrap();
        let mut octave = LostOctave::default();

        octave.count(
            &PROFILE,
            described,
            false,
            &[],
            &energies(&[(10, 20, 1e-8)]),
            10.0,
            20.0,
        );
        octave.count(&PROFILE, described, true, &[], &energies(&[]), 10.0, 20.0);

        assert_eq!((octave.points, octave.lost, octave.below_floor), (2, 1, 1));
    }

    #[test]
    fn the_margin_is_over_the_largest_other_peak_outside_the_points_own_three_by_three() {
        let margin = |values: &[(usize, usize, f32)]| {
            describe(&PROFILE, &energies(values), &point(10, 20))
                .unwrap()
                .margin
        };

        // Alone, and beside its own neighbours: 6 dB and over.
        assert_eq!(margin(&[(10, 20, 1.0)]), 3);
        assert_eq!(margin(&[(10, 20, 1.0), (11, 21, 0.95), (10, 19, 0.9)]), 3);
        // Another peak in the tile at 0.9: under 1 dB; at 0.4: 3-6 dB.
        assert_eq!(margin(&[(10, 20, 1.0), (12, 24, 0.9)]), 0);
        assert_eq!(margin(&[(10, 20, 1.0), (12, 24, 0.4)]), 2);
    }

    #[test]
    fn a_point_broad_in_frequency_is_a_transient_and_one_broad_in_time_tonal() {
        let wide: Vec<(usize, usize, f32)> = (14..=26).map(|bin| (10, bin, 0.9)).collect();
        let mut transient = wide.clone();
        transient.push((10, 20, 1.0));
        let long: Vec<(usize, usize, f32)> = (5..=15).map(|step| (step, 20, 0.9)).collect();
        let mut tonal = long.clone();
        tonal.push((10, 20, 1.0));

        let shape = |values: &[(usize, usize, f32)]| {
            describe(&PROFILE, &energies(values), &point(10, 20))
                .unwrap()
                .shape
        };

        assert_eq!(shape(&transient), Shape::Transient);
        assert_eq!(shape(&tonal), Shape::Tonal);
        assert_eq!(shape(&[(10, 20, 1.0)]), Shape::Neither);
    }
}
