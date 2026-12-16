//! Event points: the local maxima of the constant-Q transform that the
//! fingerprints are made of (Six & Leman 2014, §2.1).
//!
//! A point is kept when it is the largest value of the tile it is the
//! centre of, so a tile holds one point. Each is then refined as the paper
//! describes: its energy and that of its eight neighbours are each mixed
//! with their own surroundings (a 3 x 3 mean), and the point moves to the
//! neighbour whose mix is largest, if one is larger than its own.
//!
//! Event points are stored as the ladder engine's peaks are (`store`), in
//! a store of their own: the step in `Peak::frame`, the bin in `Peak::bin`
//! (both whole numbers in version 0, which keeps the papers' integer
//! coordinates; refined between them under `Refinement::Parabola`), the
//! level in `Peak::magnitude`.

use std::ops::Range;

use super::profile::{MAX_OFFSET, Profile, Refinement};
use super::transform::{Transform, step_count};
use crate::peaks::{BIN_STEPS, FRAME_STEPS, MAGNITUDE_STEPS_PER_DB, Peak, vertex_offset};

/// Added to a level in dB against a full-scale sinusoid to give the
/// stored magnitude, which the store keeps from -20 to 107.5: levels from
/// -120 dB up fit.
pub const LEVEL_ORIGIN_DB: f32 = 100.0;

/// The event points of `samples` in the time steps `steps`, ordered by
/// whole step and then by whole bin (`by_whole_place`): those whose tile
/// is centred in `steps`, wherever
/// the refinement moves them. Only the steps their tiles reach are
/// analysed, so audio can be analysed a stretch at a time, and the
/// stretches' points together are the whole's.
pub fn extract_events_in(
    samples: &[f32],
    profile: &Profile,
    transform: &Transform,
    steps: Range<usize>,
) -> Vec<Peak> {
    let steps = steps.start..steps.end.min(step_count(samples.len(), profile));
    let first = steps.start.saturating_sub(profile.tile_steps);
    let end = (steps.end + profile.tile_steps).min(step_count(samples.len(), profile));
    let mut picker = EventPicker::new(profile, first, steps);
    transform.for_each_step(samples, first..end, |energies| picker.push(energies));
    let mut events = picker.finish();
    events.sort_by(by_whole_place);
    events
}

/// The order of event points: by whole step, then by whole bin, as version
/// 0's points are ordered, so that a refined point's offsets never change
/// which point comes first and with it which triplets a quota keeps; then
/// by the refined place.
pub fn by_whole_place(a: &Peak, b: &Peak) -> std::cmp::Ordering {
    a.frame
        .round()
        .total_cmp(&b.frame.round())
        .then(a.bin.round().total_cmp(&b.bin.round()))
        .then(a.frame.total_cmp(&b.frame))
        .then(a.bin.total_cmp(&b.bin))
}

/// Streams steps through a ring just tall enough for one tile.
struct EventPicker<'p> {
    profile: &'p Profile,
    /// The least energy whose level reaches the profile's floor.
    floor_energy: f32,
    /// Step `n`'s energies live at `rows[n % rows.len()]`.
    rows: Vec<Vec<f32>>,
    /// The first step pushed, and the number of the next.
    first: usize,
    received: usize,
    /// Points are picked in these steps only.
    wanted: Range<usize>,
    events: Vec<Peak>,
}

impl<'p> EventPicker<'p> {
    /// A picker whose first step pushed is `first`: step 0, or
    /// `wanted.start - tile_steps`.
    fn new(profile: &'p Profile, first: usize, wanted: Range<usize>) -> Self {
        // The move reads two steps either side of a point, the refinement
        // below the grid three.
        debug_assert!(profile.tile_steps >= 2);
        debug_assert!(profile.refinement == Refinement::Whole || profile.tile_steps >= 3);
        EventPicker {
            profile,
            floor_energy: 10.0_f32.powf(profile.floor_db / 10.0),
            rows: vec![vec![0.0; profile.bins]; 2 * profile.tile_steps + 1],
            first,
            received: first,
            wanted,
            events: Vec::new(),
        }
    }

    fn push(&mut self, energies: &[f32]) {
        let slot = self.received % self.rows.len();
        self.rows[slot].copy_from_slice(energies);
        self.received += 1;
        // The step `tile_steps` back now has its whole tile.
        if let Some(centre) = self.received.checked_sub(1 + self.profile.tile_steps)
            && centre >= self.first
        {
            self.pick(centre);
        }
    }

    /// Picks the last steps, whose tiles the end of the audio cuts short.
    fn finish(mut self) -> Vec<Peak> {
        let unpicked = self
            .received
            .saturating_sub(self.profile.tile_steps)
            .max(self.first);
        for centre in unpicked..self.received {
            self.pick(centre);
        }
        self.events
    }

    /// The energy at `(step, bin)`; none where the grid or the audio ends.
    fn energy(&self, step: i64, bin: i64) -> Option<f32> {
        let held = self.first as i64..self.received as i64;
        let on_grid = held.contains(&step) && (0..self.profile.bins as i64).contains(&bin);
        on_grid.then(|| self.rows[step as usize % self.rows.len()][bin as usize])
    }

    fn pick(&mut self, centre: usize) {
        if !self.wanted.contains(&centre) {
            return;
        }
        for bin in 0..self.profile.bins {
            if self.is_tile_maximum(centre, bin) {
                let (step, bin) = self.refined(centre, bin);
                let energy = self.energy(step, bin).unwrap_or(0.0);
                // A neighbour's own energy is below the point's, and may
                // be below the floor; the floor is the least level kept.
                let level = (10.0 * energy.log10()).max(self.profile.floor_db);
                let (step_offset, bin_offset) = match self.profile.refinement {
                    Refinement::Whole => (0.0, 0.0),
                    Refinement::Parabola => self.below_the_grid(step, bin),
                };
                self.events.push(Peak {
                    frame: step as f64 + f64::from(step_offset),
                    bin: bin as f32 + bin_offset,
                    magnitude: quantise(level + LEVEL_ORIGIN_DB, MAGNITUDE_STEPS_PER_DB),
                });
            }
        }
    }

    /// Whether `(centre, bin)` reaches the floor, is a local maximum of its
    /// step (the paper's first pass) and is strictly larger than every
    /// other value of its tile that exists.
    fn is_tile_maximum(&self, centre: usize, bin: usize) -> bool {
        let height = self.rows.len();
        let row = &self.rows[centre % height];
        let value = row[bin];
        if value < self.floor_energy
            || (bin > 0 && row[bin - 1] >= value)
            || (bin + 1 < row.len() && row[bin + 1] >= value)
        {
            return false;
        }
        let first_bin = bin.saturating_sub(self.profile.tile_bins);
        let last_bin = (bin + self.profile.tile_bins).min(row.len() - 1);
        let reaches = |others: &[f32]| others.iter().any(|&other| other >= value);
        if reaches(&row[first_bin..bin]) || reaches(&row[bin + 1..=last_bin]) {
            return false;
        }
        // Nearest steps first: a larger value is likeliest there.
        for distance in 1..=self.profile.tile_steps {
            let nearby = [centre.checked_sub(distance), Some(centre + distance)];
            for step in nearby.into_iter().flatten() {
                if (self.first..self.received).contains(&step)
                    && reaches(&self.rows[step % height][first_bin..=last_bin])
                {
                    return false;
                }
            }
        }
        true
    }

    /// Where the refinement puts the point at `(centre, bin)`: the place,
    /// among it and its eight neighbours, with the largest 3 x 3 mean of
    /// energy; the point itself when none is larger than its own.
    fn refined(&self, centre: usize, bin: usize) -> (i64, i64) {
        let (centre, bin) = (centre as i64, bin as i64);
        let mut best = (centre, bin);
        let mut best_mix = self.mix(centre, bin);
        for step in centre - 1..=centre + 1 {
            for other in bin - 1..=bin + 1 {
                if self.energy(step, other).is_some() {
                    let mix = self.mix(step, other);
                    if mix > best_mix {
                        best = (step, other);
                        best_mix = mix;
                    }
                }
            }
        }
        best
    }

    /// The offsets in steps and in bins of the vertex of the parabola
    /// through the logarithms of the 3 x 3 sums at `(step, bin)` and its two
    /// neighbours along each axis, as the ladder refines its peaks
    /// (`peaks::vertex_offset`), within `MAX_OFFSET` and kept to the
    /// store's 1/64. Along an axis whose neighbour lies beyond the grid or
    /// the audio, or whose parabola is not concave (its vertex a minimum,
    /// where the 3 x 3 move stopped beside a larger sum), the offset is 0.
    fn below_the_grid(&self, step: i64, bin: i64) -> (f32, f32) {
        let level = |step: i64, bin: i64| {
            self.energy(step, bin)
                .map(|_| 10.0 * self.mix(step, bin).max(f32::MIN_POSITIVE).log10())
        };
        let offset = |before: Option<f32>, after: Option<f32>, steps_per_unit: f32| {
            let (Some(before), Some(middle), Some(after)) = (before, level(step, bin), after)
            else {
                return 0.0;
            };
            if before - 2.0 * middle + after >= 0.0 {
                return 0.0;
            }
            let offset = vertex_offset(before, middle, after).clamp(-MAX_OFFSET, MAX_OFFSET);
            quantise(offset, steps_per_unit).clamp(-MAX_OFFSET, MAX_OFFSET)
        };
        (
            offset(level(step - 1, bin), level(step + 1, bin), FRAME_STEPS),
            offset(level(step, bin - 1), level(step, bin + 1), BIN_STEPS),
        )
    }

    /// The sum of the energies at a place and its eight neighbours, which
    /// orders places as their means do. Beyond the grid there is no energy.
    fn mix(&self, step: i64, bin: i64) -> f32 {
        let mut sum = 0.0;
        for near_step in step - 1..=step + 1 {
            for near_bin in bin - 1..=bin + 1 {
                sum += self.energy(near_step, near_bin).unwrap_or(0.0);
            }
        }
        sum
    }
}

fn quantise(value: f32, steps_per_unit: f32) -> f32 {
    (value * steps_per_unit).round() / steps_per_unit
}

#[cfg(test)]
mod tests {
    use std::f64::consts::PI;

    use super::*;

    /// Two octaves from 440 Hz, so that a test's frames are short.
    const SMALL: Profile = Profile {
        lowest_hz: 440.0,
        bins: 144,
        ..Profile::VERSION_0
    };

    /// Short tones, each a Hann-shaped burst at a bin's frequency centred
    /// on a time step.
    fn bursts(tones: &[(usize, usize, f64)], seconds: f64) -> Vec<f32> {
        let rate = f64::from(SMALL.sample_rate);
        let length = 0.3 * rate;
        let mut samples = vec![0.0_f32; (seconds * rate) as usize];
        for &(step, bin, amplitude) in tones {
            let centre = (step * SMALL.step) as f64;
            let frequency = SMALL.frequency(bin as f64);
            for (n, sample) in samples.iter_mut().enumerate() {
                let offset = n as f64 - centre;
                if offset.abs() < length / 2.0 {
                    let window = 0.5 + 0.5 * (2.0 * PI * offset / length).cos();
                    *sample +=
                        (amplitude * window * (2.0 * PI * frequency * offset / rate).cos()) as f32;
                }
            }
        }
        samples
    }

    fn events_of(samples: &[f32]) -> Vec<Peak> {
        let transform = Transform::new(&SMALL);
        extract_events_in(samples, &SMALL, &transform, 0..usize::MAX)
    }

    fn places(events: &[Peak]) -> Vec<(u32, u32)> {
        events
            .iter()
            .map(|event| (event.frame as u32, event.bin as u32))
            .collect()
    }

    /// One Hann-shaped burst of `seconds` long centred at a step and a bin
    /// that need not be whole.
    fn burst_between(step: f64, bin: f64, seconds: f64) -> Vec<f32> {
        let rate = f64::from(SMALL.sample_rate);
        let length = 0.3 * rate;
        let centre = step * SMALL.step as f64;
        let frequency = SMALL.frequency(bin);
        (0..(seconds * rate) as usize)
            .map(|n| {
                let offset = n as f64 - centre;
                if offset.abs() < length / 2.0 {
                    let window = 0.5 + 0.5 * (2.0 * PI * offset / length).cos();
                    (0.5 * window * (2.0 * PI * frequency * offset / rate).cos()) as f32
                } else {
                    0.0
                }
            })
            .collect()
    }

    #[test]
    fn a_refined_point_lies_between_bins_where_its_tone_does_and_rounds_to_version_0s() {
        let refined = Profile {
            refinement: Refinement::Parabola,
            ..SMALL
        };
        let transform = Transform::new(&SMALL);
        for (step, bin) in [(100.0, 60.3), (100.4, 60.0), (100.0, 59.75), (99.7, 70.45)] {
            let samples = burst_between(step, bin, 2.0);
            let whole = extract_events_in(&samples, &SMALL, &transform, 0..usize::MAX);
            let fine = extract_events_in(&samples, &refined, &transform, 0..usize::MAX);

            assert_eq!(whole.len(), 1);
            assert_eq!(fine.len(), 1);
            let (whole, fine) = (whole[0], fine[0]);
            assert_eq!(fine.frame.round(), whole.frame);
            assert_eq!(fine.bin.round(), whole.bin);
            assert_eq!(fine.magnitude, whole.magnitude);
            assert!((fine.bin - whole.bin).abs() <= MAX_OFFSET);
            assert!((fine.frame - whole.frame).abs() <= f64::from(MAX_OFFSET));
            assert_eq!((fine.bin * BIN_STEPS).fract(), 0.0);
            assert_eq!((fine.frame * f64::from(FRAME_STEPS)).fract(), 0.0);
            // Within a tenth of a bin and of a step of the tone.
            assert!(
                (f64::from(fine.bin) - bin).abs() < 0.1,
                "{bin}: {}",
                fine.bin
            );
            assert!((fine.frame - step).abs() < 0.1, "{step}: {}", fine.frame);
        }
    }

    #[test]
    fn points_are_ordered_by_whole_place_whatever_their_offsets() {
        let peak = |frame: f64, bin: f32| Peak {
            frame,
            bin,
            magnitude: 60.0,
        };
        let mut events = [
            peak(100.0 - 1.0 / 64.0, 80.0),
            peak(100.0 + 1.0 / 64.0, 40.0),
            peak(99.0 + 31.0 / 64.0, 10.0),
            peak(100.0, 40.0 - 31.0 / 64.0),
        ];

        events.sort_by(by_whole_place);

        let places: Vec<(f64, f32)> = events
            .iter()
            .map(|event| (event.frame, event.bin))
            .collect();
        assert_eq!(
            places,
            [
                (99.0 + 31.0 / 64.0, 10.0),
                (100.0, 40.0 - 31.0 / 64.0),
                (100.0 + 1.0 / 64.0, 40.0),
                (100.0 - 1.0 / 64.0, 80.0),
            ]
        );
    }

    #[test]
    fn a_burst_is_one_event_point_at_its_step_and_bin_with_its_level() {
        let events = events_of(&bursts(&[(100, 60, 0.5)], 2.0));

        assert_eq!(places(&events), [(100, 60)]);
        // Half of full scale is -6 dB.
        assert!((events[0].magnitude - (LEVEL_ORIGIN_DB - 6.0)).abs() <= 0.5);
        assert_eq!(events[0].frame.fract(), 0.0);
        assert_eq!(events[0].bin.fract(), 0.0);
    }

    #[test]
    fn a_tile_holds_one_point_and_points_tiles_apart_are_all_kept() {
        // The second burst is quieter and inside the first one's tile (5
        // steps and 6 bins away); the third is two tiles away in time, the
        // fourth in frequency.
        let events = events_of(&bursts(
            &[
                (100, 60, 0.5),
                (105, 66, 0.3),
                (160, 60, 0.3),
                (100, 110, 0.3),
            ],
            2.5,
        ));

        assert_eq!(places(&events), [(100, 60), (100, 110), (160, 60)]);
    }

    #[test]
    fn silence_and_sounds_below_the_floor_give_no_points() {
        assert!(events_of(&vec![0.0; 16_000]).is_empty());
        // -66 dB: below the floor of -60.
        assert!(events_of(&bursts(&[(100, 60, 0.0005)], 2.0)).is_empty());
    }

    #[test]
    fn stretches_of_steps_give_together_the_points_of_the_whole() {
        let samples = bursts(
            &[
                (30, 20, 0.4),
                (61, 80, 0.5),
                (64, 120, 0.3),
                (99, 50, 0.4),
                (131, 100, 0.5),
            ],
            2.0,
        );
        let transform = Transform::new(&SMALL);

        let whole = extract_events_in(&samples, &SMALL, &transform, 0..usize::MAX);
        let mut parts = Vec::new();
        for start in (0..250).step_by(31) {
            parts.extend(extract_events_in(
                &samples,
                &SMALL,
                &transform,
                start..start + 31,
            ));
        }

        assert_eq!(whole.len(), 5);
        assert_eq!(parts, whole);
    }

    #[test]
    fn the_refinement_moves_a_point_towards_the_energy_beside_it() {
        // Two tones a bin apart and equally loud around bin 60.5: the
        // maximum is at one of them, and nothing moves it further than the
        // neighbouring bin.
        let events = events_of(&bursts(&[(100, 60, 0.4), (100, 61, 0.4)], 2.0));

        assert_eq!(events.len(), 1);
        assert!((60.0..=61.0).contains(&events[0].bin));
        assert!((99.0..=101.0).contains(&events[0].frame));
    }
}
