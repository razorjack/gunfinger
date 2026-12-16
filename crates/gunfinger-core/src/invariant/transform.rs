//! The constant-Q transform: the energy of the signal against atoms whose
//! length shrinks as their frequency rises, on a grid of time steps and
//! logarithmically spaced bins.
//!
//! An atom is a Hann window of `Q` periods of its bin's frequency times a
//! complex exponential of that frequency (Brown 1991). Speeding audio up by
//! `s` shortens every feature by `s` and moves it up by `log2(s)` octaves;
//! since an atom `log2(s)` octaves higher is `s` times shorter, it sees the
//! sped-up audio as the lower atom saw the original. The transform of the
//! sped-up audio is therefore the original's, moved along the frequency
//! axis and compressed in time, which the hashes rely on.
//!
//! It is computed after Brown & Puckette (1992): one real FFT of a frame
//! centred on the step, multiplied with each atom's spectrum, which is
//! narrow and so has few values worth keeping. By Parseval's relation
//! `sum_n x[n] conj(a[n]) = (1/N) sum_j X[j] conj(A[j])`.

use std::f64::consts::PI;
use std::ops::Range;
use std::sync::Arc;

use realfft::num_complex::Complex;
use realfft::{RealFftPlanner, RealToComplex};

use super::profile::{Profile, Upper};

/// Values of an atom's spectrum below this share of its largest are left
/// out: with a Hann window, everything past the third side lobe.
const KERNEL_FLOOR: f32 = 0.005;

/// The atoms of a profile, ready to analyse audio.
pub struct Transform {
    fft: Arc<dyn RealToComplex<f32>>,
    /// Samples in a frame: a power of two holding the longest atom.
    frame: usize,
    step: usize,
    kernels: Vec<Kernel>,
    /// The offsets in samples from a step of the analyses whose largest
    /// energy is the step's: `[0]` but under `Upper::PooledSteps`.
    offsets: Vec<i64>,
    /// Bins from which a step's energy is the mean of three steps'
    /// (`Upper::SmoothedInTime`); `None` otherwise.
    smoothed_from: Option<usize>,
}

/// One atom's spectrum where it is not negligible, conjugated and scaled
/// so that the products' sum is the bin's value.
struct Kernel {
    /// The FFT bin of the first weight.
    first: usize,
    weights: Vec<Complex<f32>>,
}

/// The time steps of `samples` samples of audio: step `n` is centred on
/// sample `n * step`.
pub fn step_count(samples: usize, profile: &Profile) -> usize {
    samples.div_ceil(profile.step)
}

impl Transform {
    pub fn new(profile: &Profile) -> Transform {
        let frame = profile.atom_samples(0).next_power_of_two();
        let fft = RealFftPlanner::<f32>::new().plan_fft_forward(frame);
        let kernels = (0..profile.bins)
            .map(|bin| kernel(profile, bin, frame, fft.as_ref()))
            .collect();
        let offsets = match profile.upper {
            Upper::PooledSteps { analyses } => {
                let analyses = i64::from(analyses.max(1));
                let step = profile.step as i64;
                // Evenly spread: the middles of `analyses` equal parts of
                // the step, rounded to a sample.
                (0..analyses)
                    .map(|part| ((2 * part + 1) * step + analyses) / (2 * analyses) - step / 2)
                    .collect()
            }
            _ => vec![0],
        };
        let smoothed_from = match profile.upper {
            Upper::SmoothedInTime { from_bin } => Some(usize::from(from_bin)),
            _ => None,
        };
        Transform {
            fft,
            frame,
            step: profile.step,
            kernels,
            offsets,
            smoothed_from,
        }
    }

    /// Calls `visit` with the energy of every bin at each of `steps`, in
    /// order: the squared magnitude, 1 for a full-scale sinusoid at the
    /// bin's frequency (under `Upper::PooledSteps` the largest of the
    /// step's analyses, under `Upper::SmoothedInTime` the mean of three
    /// steps' in the upper bins). Samples before the start and after the
    /// end of the audio count as silence. A step's energies depend on the
    /// samples alone, so any range of steps gives the values the whole
    /// gives.
    pub fn for_each_step(
        &self,
        samples: &[f32],
        steps: Range<usize>,
        mut visit: impl FnMut(&[f32]),
    ) {
        let mut buffers = Buffers {
            frame: self.fft.make_input_vec(),
            spectrum: self.fft.make_output_vec(),
            scratch: self.fft.make_scratch_vec(),
            analysis: vec![0.0_f32; self.kernels.len()],
        };
        let mut energies = vec![0.0_f32; self.kernels.len()];
        let Some(from) = self.smoothed_from else {
            for step in steps {
                self.step_energies(samples, step as i64, &mut buffers, &mut energies);
                visit(&energies);
            }
            return;
        };
        // The steps before, at and after the one visited.
        let mut before = vec![0.0_f32; self.kernels.len()];
        let mut after = vec![0.0_f32; self.kernels.len()];
        let mut at = vec![0.0_f32; self.kernels.len()];
        if steps.is_empty() {
            return;
        }
        self.step_energies(samples, steps.start as i64 - 1, &mut buffers, &mut before);
        self.step_energies(samples, steps.start as i64, &mut buffers, &mut at);
        for step in steps {
            self.step_energies(samples, step as i64 + 1, &mut buffers, &mut after);
            energies.copy_from_slice(&at);
            for bin in from.min(energies.len())..energies.len() {
                energies[bin] = (before[bin] + at[bin] + after[bin]) / 3.0;
            }
            visit(&energies);
            std::mem::swap(&mut before, &mut at);
            std::mem::swap(&mut at, &mut after);
        }
    }

    /// The energies of step `step` (it may lie before the audio) into
    /// `energies`: the largest over the analyses at `offsets`.
    fn step_energies(
        &self,
        samples: &[f32],
        step: i64,
        buffers: &mut Buffers,
        energies: &mut [f32],
    ) {
        energies.fill(0.0);
        let half = (self.frame / 2) as i64;
        for offset in &self.offsets {
            // The frame covers `centre - half .. centre + half`.
            let centre = step * self.step as i64 + offset;
            let first = (centre - half).max(0);
            let end = (centre + half).min(samples.len() as i64);
            buffers.frame.fill(0.0);
            if first < end {
                let at = (first - (centre - half)) as usize;
                let (first, end) = (first as usize, end as usize);
                buffers.frame[at..at + (end - first)].copy_from_slice(&samples[first..end]);
            }
            let transformed = self.fft.process_with_scratch(
                &mut buffers.frame,
                &mut buffers.spectrum,
                &mut buffers.scratch,
            );
            debug_assert!(transformed.is_ok(), "buffers come from the plan");
            for (energy, kernel) in buffers.analysis.iter_mut().zip(&self.kernels) {
                let mut value = Complex::new(0.0_f32, 0.0);
                for (weight, bin) in kernel.weights.iter().zip(&buffers.spectrum[kernel.first..]) {
                    value += weight * bin;
                }
                *energy = value.norm_sqr();
            }
            if self.offsets.len() == 1 {
                energies.copy_from_slice(&buffers.analysis);
            } else {
                for (energy, analysed) in energies.iter_mut().zip(&buffers.analysis) {
                    *energy = energy.max(*analysed);
                }
            }
        }
    }
}

/// What one analysis works in.
struct Buffers {
    frame: Vec<f32>,
    spectrum: Vec<Complex<f32>>,
    scratch: Vec<Complex<f32>>,
    analysis: Vec<f32>,
}

/// The kernel of `bin`: the spectrum of its atom, centred in a frame of
/// `frame` samples.
///
/// The atom is `w[n] exp(i 2 pi f (n - centre) / rate)`. Its spectrum is
/// the transform of its real part plus `i` times that of its imaginary
/// part, two real transforms. It sits around the positive frequency `f`;
/// the mirror image at `-f` is negligible, the lowest frequency being many
/// times the atom's bandwidth, so the first half of the spectrum is enough.
/// Dividing by half the window's sum makes a full-scale sinusoid read 1.
fn kernel(profile: &Profile, bin: usize, frame: usize, fft: &dyn RealToComplex<f32>) -> Kernel {
    let length = profile.atom_samples(bin).clamp(2, frame);
    let start = (frame - length) / 2;
    let centre = (frame / 2) as f64;
    let radians_per_sample =
        2.0 * PI * profile.frequency(bin as f64) / f64::from(profile.sample_rate);
    let mut real = fft.make_input_vec();
    let mut imaginary = fft.make_input_vec();
    let mut window_sum = 0.0;
    for n in 0..length {
        // A Hann window sampled at the middle of each of its `length`
        // parts, so it is symmetric and never zero.
        let window = 0.5 - 0.5 * (2.0 * PI * (n as f64 + 0.5) / length as f64).cos();
        let phase = radians_per_sample * ((start + n) as f64 - centre);
        real[start + n] = (window * phase.cos()) as f32;
        imaginary[start + n] = (window * phase.sin()) as f32;
        window_sum += window;
    }
    let mut real_spectrum = fft.make_output_vec();
    let mut imaginary_spectrum = fft.make_output_vec();
    let transformed = fft
        .process(&mut real, &mut real_spectrum)
        .and(fft.process(&mut imaginary, &mut imaginary_spectrum));
    debug_assert!(transformed.is_ok(), "buffers come from the plan");
    let spectrum: Vec<Complex<f32>> = real_spectrum
        .iter()
        .zip(&imaginary_spectrum)
        // `real + i * imaginary`, both complex.
        .map(|(real, imaginary)| Complex::new(real.re - imaginary.im, real.im + imaginary.re))
        .collect();

    let largest = spectrum
        .iter()
        .map(|value| value.norm())
        .fold(0.0_f32, f32::max);
    let kept = |value: &Complex<f32>| value.norm() >= KERNEL_FLOOR * largest;
    let first = spectrum.iter().position(kept).unwrap_or(0);
    let last = spectrum.iter().rposition(kept).unwrap_or(0);
    // Parseval's `1/N`, and half the window's sum.
    let scale = (1.0 / (frame as f64 * 0.5 * window_sum)) as f32;
    Kernel {
        first,
        weights: spectrum[first..=last]
            .iter()
            .map(|value| value.conj() * scale)
            .collect(),
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    /// Two octaves from 440 Hz, so that a test's frames are short.
    pub(crate) const SMALL: Profile = Profile {
        lowest_hz: 440.0,
        bins: 144,
        ..Profile::VERSION_0
    };

    fn sine(frequency: f64, amplitude: f64, profile: &Profile, seconds: f64) -> Vec<f32> {
        let rate = f64::from(profile.sample_rate);
        (0..(seconds * rate) as usize)
            .map(|n| (amplitude * (2.0 * PI * frequency * n as f64 / rate).sin()) as f32)
            .collect()
    }

    fn energies_at(samples: &[f32], profile: &Profile, step: usize) -> Vec<f32> {
        let mut found = Vec::new();
        Transform::new(profile).for_each_step(samples, step..step + 1, |energies| {
            found = energies.to_vec();
        });
        found
    }

    fn loudest(energies: &[f32]) -> usize {
        (0..energies.len())
            .max_by(|&a, &b| energies[a].total_cmp(&energies[b]))
            .unwrap()
    }

    #[test]
    fn a_full_scale_sinusoid_reads_one_at_its_bin_whatever_the_bin() {
        for bin in [10, 72, 130] {
            let samples = sine(SMALL.frequency(bin as f64), 1.0, &SMALL, 2.0);

            let energies = energies_at(&samples, &SMALL, 125);

            assert_eq!(loudest(&energies), bin);
            assert!(
                (energies[bin] - 1.0).abs() < 0.01,
                "bin {bin} reads {}",
                energies[bin]
            );
        }
    }

    #[test]
    fn half_the_amplitude_is_a_quarter_of_the_energy() {
        let samples = sine(SMALL.frequency(40.0), 0.5, &SMALL, 2.0);

        let energies = energies_at(&samples, &SMALL, 125);

        assert!((energies[40] - 0.25).abs() < 0.005);
    }

    #[test]
    fn neighbouring_bins_fall_off_as_a_hann_window_does() {
        let samples = sine(SMALL.frequency(72.0), 1.0, &SMALL, 2.0);

        let energies = energies_at(&samples, &SMALL, 125);

        // With Brown's Q for half the grid's bins, two bins are as wide as
        // a bin of an FFT of the atom's own length: two bins off, a Hann
        // window's response is half the amplitude, -6 dB; four bins off
        // lies its null; one bin off it has lost 1.4 dB.
        let decibels = |bin: usize| 10.0 * (energies[bin] / energies[72]).log10();
        assert!((-1.7..=-1.1).contains(&decibels(73)), "{} dB", decibels(73));
        assert!((-6.8..=-5.2).contains(&decibels(74)), "{} dB", decibels(74));
        assert!(energies[76] < 0.01 * energies[72]);
        assert!(energies[68] < 0.01 * energies[72]);
    }

    /// The covariance the engine rests on: audio sped up by a whole number
    /// of bins has the same energies, that many bins higher.
    #[test]
    fn a_change_of_speed_moves_the_energies_along_the_bins() {
        let bins_up = 7.0;
        let speed = (bins_up / f64::from(SMALL.bins_per_octave)).exp2();
        let chord = |speed: f64| {
            let tones = [SMALL.frequency(20.0), SMALL.frequency(51.3)];
            let rate = f64::from(SMALL.sample_rate);
            (0..(2.0 * rate) as usize)
                .map(|n| {
                    tones
                        .iter()
                        .map(|tone| (2.0 * PI * tone * speed * n as f64 / rate).sin() * 0.4)
                        .sum::<f64>() as f32
                })
                .collect::<Vec<f32>>()
        };

        let original = energies_at(&chord(1.0), &SMALL, 125);
        let faster = energies_at(&chord(speed), &SMALL, 125);

        // Far below a tone's level (-30 dB) the two tones' side lobes
        // meet, and their sum depends on the tones' phases at the step;
        // the kernels' cut at `KERNEL_FLOOR` adds to the difference there.
        for bin in 10..70 {
            let (before, after) = (original[bin], faster[bin + 7]);
            assert!(
                (before - after).abs() <= 0.03 * before.max(1e-3),
                "bin {bin}: {before} against {after}"
            );
        }
        assert!(original[20] > 0.1 && faster[27] > 0.1);
    }

    #[test]
    fn a_range_of_steps_gives_the_values_of_the_whole() {
        let samples = sine(SMALL.frequency(30.0), 0.7, &SMALL, 1.0);
        let transform = Transform::new(&SMALL);
        let mut whole = Vec::new();
        transform.for_each_step(&samples, 0..step_count(samples.len(), &SMALL), |energies| {
            whole.push(energies.to_vec());
        });
        let mut part = Vec::new();
        transform.for_each_step(&samples, 40..45, |energies| part.push(energies.to_vec()));

        assert_eq!(whole.len(), 125);
        assert_eq!(part, whole[40..45]);
    }

    #[test]
    fn silence_and_the_time_past_the_audio_hold_no_energy() {
        let transform = Transform::new(&SMALL);
        let mut loudest_seen = 0.0_f32;

        transform.for_each_step(&[0.0; 4000], 0..80, |energies| {
            loudest_seen = energies.iter().copied().fold(loudest_seen, f32::max);
        });

        assert_eq!(loudest_seen, 0.0);
        assert_eq!(step_count(4000, &SMALL), 63);
        assert_eq!(step_count(4033, &SMALL), 64);
        assert_eq!(step_count(0, &SMALL), 0);
    }

    fn steps_of(profile: &Profile, samples: &[f32], steps: Range<usize>) -> Vec<Vec<f32>> {
        let mut found = Vec::new();
        Transform::new(profile).for_each_step(samples, steps, |energies| {
            found.push(energies.to_vec());
        });
        found
    }

    /// Clicks: short bursts at the top of `SMALL`, one every 0.3 s, each a
    /// little off the grid of steps.
    fn clicks() -> Vec<f32> {
        let rate = f64::from(SMALL.sample_rate);
        let frequency = SMALL.frequency(130.0);
        let mut samples = vec![0.0_f32; (2.0 * rate) as usize];
        for click in 0..6 {
            let centre = 1000.0 + 2400.0 * f64::from(click) + 9.0 * f64::from(click);
            for (n, sample) in samples.iter_mut().enumerate() {
                let offset = n as f64 - centre;
                if offset.abs() < 40.0 {
                    let window = 0.5 + 0.5 * (PI * offset / 40.0).cos();
                    *sample += (0.5 * window * (2.0 * PI * frequency * offset / rate).cos()) as f32;
                }
            }
        }
        samples
    }

    #[test]
    fn pooled_steps_take_the_largest_analysis_and_never_lose_the_centre() {
        let samples = clicks();
        let pooled = Profile {
            upper: Upper::PooledSteps { analyses: 3 },
            ..SMALL
        };

        let alike = steps_of(&SMALL, &samples, 0..250);
        let largest = steps_of(&pooled, &samples, 0..250);

        // Three analyses: one at the step itself, the others 21 samples on
        // either side, so no energy is below version 0's.
        assert_eq!(Transform::new(&pooled).offsets, [-21, 0, 21]);
        for (alike, largest) in alike.iter().zip(&largest) {
            for (alike, largest) in alike.iter().zip(largest) {
                assert!(largest >= alike);
            }
        }
        // A click between two steps reads louder.
        let top = |rows: &[Vec<f32>]| rows.iter().map(|row| row[130]).fold(0.0_f32, f32::max);
        assert!(top(&largest) > top(&alike));
        assert_eq!(steps_of(&pooled, &samples, 40..45), largest[40..45]);
    }

    #[test]
    fn smoothed_bins_are_the_mean_of_three_steps_and_lower_bins_are_unchanged() {
        let samples = clicks();
        let smoothed = Profile {
            upper: Upper::SmoothedInTime { from_bin: 100 },
            ..SMALL
        };

        let alike = steps_of(&SMALL, &samples, 0..250);
        let mean = steps_of(&smoothed, &samples, 0..250);

        for step in 1..249 {
            assert_eq!(mean[step][..100], alike[step][..100]);
            for bin in 100..SMALL.bins {
                let expected =
                    (alike[step - 1][bin] + alike[step][bin] + alike[step + 1][bin]) / 3.0;
                assert!((mean[step][bin] - expected).abs() <= 1e-6 * expected.max(1e-6));
            }
        }
        assert_eq!(steps_of(&smoothed, &samples, 40..45), mean[40..45]);
    }

    #[test]
    fn longer_atoms_stop_shrinking_at_their_bin_and_read_a_sinusoid_as_one() {
        let longer = Profile {
            upper: Upper::LongerAtoms { from_bin: 72 },
            ..SMALL
        };
        assert_eq!(longer.atom_samples(100), SMALL.atom_samples(72));
        assert_eq!(longer.atom_samples(40), SMALL.atom_samples(40));
        assert_ne!(longer.id(), SMALL.id());

        let bin = 120;
        let samples = sine(SMALL.frequency(bin as f64), 1.0, &SMALL, 2.0);
        let energies = steps_of(&longer, &samples, 125..126).remove(0);

        assert_eq!(loudest(&energies), bin);
        assert!((energies[bin] - 1.0).abs() < 0.01, "{}", energies[bin]);
    }

    #[test]
    fn a_kernel_keeps_only_its_main_lobe_and_nearest_side_lobes() {
        let transform = Transform::new(&Profile::VERSION_0);

        // The lowest atom lasts 3,741 samples.
        assert_eq!(transform.frame, 4096);
        // It nearly fills the frame: its spectrum is a few bins wide.
        assert!(transform.kernels[0].weights.len() < 16);
        // The highest is 32 times shorter and as much wider.
        assert!(transform.kernels[359].weights.len() > 150);
        let products: usize = transform
            .kernels
            .iter()
            .map(|kernel| kernel.weights.len())
            .sum();
        assert!(products < 40_000, "{products} products a step");
    }
}
