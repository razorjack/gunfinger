//! The invariant engine's front-end profile: every parameter that shapes
//! its stored event points.
//!
//! The papers leave each of them open (design note, O1-O9); the note gives
//! the reason for each value. Event points extracted under different
//! profiles are not comparable, so each record carries the identifier.
//! The profile also carries the hash's design, which the records do not
//! depend on (`hash::Design`).

use super::hash::Design;

/// Parameters of the constant-Q transform and the event-point picker.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Profile {
    /// Analysis sample rate in Hz.
    pub sample_rate: u32,
    /// Samples between successive time steps.
    pub step: usize,
    /// Centre frequency of bin 0 in Hz.
    pub lowest_hz: f64,
    /// Bins in every octave: bin `k` is centred on
    /// `lowest_hz * 2^(k / bins_per_octave)`.
    pub bins_per_octave: u32,
    /// Bins in all.
    pub bins: usize,
    /// The atoms' Q, as Brown's for this many bins per octave
    /// (`brown_q`): an atom at frequency `f` lasts `Q / f` seconds.
    pub q_of_bins_per_octave: u32,
    /// How the upper octaves are analysed (brief 121): alike in version
    /// 0.
    pub upper: Upper,
    /// Half-sizes of the tile: an event point is the largest value within
    /// `±tile_steps` steps and `±tile_bins` bins.
    pub tile_steps: usize,
    pub tile_bins: usize,
    /// Event points quieter than this, in dB against a full-scale
    /// sinusoid, are silence.
    pub floor_db: f32,
    /// Whether an event point's place is kept on the grid or refined
    /// between steps and bins (brief 101).
    pub refinement: Refinement,
    /// How triplets are formed, kept, hashed and looked up. It changes no
    /// event point, so the identifier leaves it out.
    pub hash: Design,
}

impl Profile {
    /// Version 0 (brief 89). 110 Hz to 3.5 kHz in five octaves of 72 bins:
    /// an octave lower the atoms would last twice as long, and above lies
    /// the resampler's transition band. The atoms' Q is Brown's for 36
    /// bins per octave, 51.4: 0.47 s at 110 Hz, 15 ms at the top, so a
    /// step of 8 ms is half the shortest atom. Experiment 0299 took it over
    /// Brown's Q for the grid itself (103.4), which kept fewer hashes
    /// under a change of speed. The tile's steps come nearest 50 event
    /// points per second over 12 library files (`event-density`, seed
    /// 2026: 48.5), fixed before any matching result.
    pub const VERSION_0: Profile = Profile {
        sample_rate: 8000,
        step: 64,
        lowest_hz: 110.0,
        bins_per_octave: 72,
        bins: 360,
        q_of_bins_per_octave: 36,
        upper: Upper::Alike,
        tile_steps: 11,
        tile_bins: 12,
        floor_db: -60.0,
        refinement: Refinement::Whole,
        hash: Design::VERSION_0,
    };

    /// Version 1 (session 96): version 0's event points, postings and index,
    /// with a query that hashes every triplet it forms (`Design::VERSION_1`).
    /// The invariant engine's default; version 0 stays for its results.
    pub const VERSION_1: Profile = Profile {
        hash: Design::VERSION_1,
        ..Profile::VERSION_0
    };

    /// How the identifier of every record of event points starts, and no
    /// ladder profile's.
    pub const RECORDS: &str = "events-";

    /// A stable textual identifier, stored in every record of event
    /// points. A refined profile's adds its refinement, so that its records
    /// and version 0's are never current for each other.
    pub fn id(&self) -> String {
        let id = format!(
            "{}v0 rate={} step={} cq={}/oct from={}Hz bins={} q=brown/{} tile={}x{} floor={} blur=3x3",
            Profile::RECORDS,
            self.sample_rate,
            self.step,
            self.bins_per_octave,
            self.lowest_hz,
            self.bins,
            self.q_and_upper(),
            self.tile_steps,
            self.tile_bins,
            self.floor_db,
        );
        match self.refinement {
            Refinement::Whole => id,
            Refinement::Parabola => format!("{id} refine=parabola"),
        }
    }

    /// The atoms' Q.
    pub fn q(&self) -> f64 {
        brown_q(self.q_of_bins_per_octave)
    }

    /// The identifier's text for the atoms' Q, followed by the upper
    /// octaves' analysis when it is not version 0's, so that version 0's
    /// identifier is unchanged.
    fn q_and_upper(&self) -> String {
        match self.upper {
            Upper::Alike => self.q_of_bins_per_octave.to_string(),
            Upper::LongerAtoms { from_bin } => {
                format!(
                    "{} upper=atoms-as-bin-{from_bin}",
                    self.q_of_bins_per_octave
                )
            }
            Upper::PooledSteps { analyses } => {
                format!("{} upper=pooled-{analyses}", self.q_of_bins_per_octave)
            }
            Upper::SmoothedInTime { from_bin } => {
                format!(
                    "{} upper=3-steps-from-bin-{from_bin}",
                    self.q_of_bins_per_octave
                )
            }
        }
    }

    /// The centre frequency of `bin` in Hz.
    pub fn frequency(&self, bin: f64) -> f64 {
        self.lowest_hz * (bin / f64::from(self.bins_per_octave)).exp2()
    }

    /// The length in samples of the atom at `bin`: `Q` periods of its
    /// frequency (Brown 1991); under `Upper::LongerAtoms`, of the lower of
    /// its frequency and its `from_bin`'s.
    pub fn atom_samples(&self, bin: usize) -> usize {
        let bin = match self.upper {
            Upper::LongerAtoms { from_bin } => bin.min(usize::from(from_bin)),
            _ => bin,
        };
        (self.q() * f64::from(self.sample_rate) / self.frequency(bin as f64)).round() as usize
    }

    /// The bins a change of speed (or of pitch) by `ratio` moves every
    /// frequency by: `bins_per_octave * log2(ratio)`.
    pub fn bins_shifted(&self, ratio: f64) -> f64 {
        f64::from(self.bins_per_octave) * ratio.log2()
    }

    pub fn steps_per_second(&self) -> f64 {
        f64::from(self.sample_rate) / self.step as f64
    }

    pub fn seconds(&self, steps: f64) -> f64 {
        steps / self.steps_per_second()
    }

    pub fn steps(&self, seconds: f64) -> f64 {
        seconds * self.steps_per_second()
    }
}

/// How the upper octaves are analysed (brief 121). Version 0 analyses
/// every bin alike, and in the top octave a third of its event points are
/// not found again even on clean audio (experiment 0590); each other value
/// is a candidate cure.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Upper {
    /// Every bin alike: one Q, one analysis per step (version 0).
    Alike,
    /// Atoms at and above `from_bin` last as long as `from_bin`'s, so that
    /// Q rises with frequency there and the bins keep their spacing. A
    /// change of speed then maps an atom onto one of the same length, not
    /// one `s` times shorter: the transform is covariant below `from_bin`
    /// only.
    LongerAtoms { from_bin: u16 },
    /// Each step's energy at every bin is the largest of `analyses`
    /// analyses spread evenly across the step, so that a maximum shorter
    /// than a step is sampled near its top wherever the grid falls.
    PooledSteps { analyses: u8 },
    /// At and above `from_bin` each step's energy is the mean of its own
    /// analysis and those of the steps on either side, so that event
    /// points are picked, placed and levelled on energy smoothed over 24
    /// ms there.
    SmoothedInTime { from_bin: u16 },
}

/// Where an event point lies.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Refinement {
    /// On the grid: a whole step and bin, as the papers keep them
    /// (version 0).
    Whole,
    /// Refined below a step and a bin by the vertex of the parabola through
    /// the logarithms of the 3 x 3 sums at the point and its neighbours
    /// (design note, §4 item 1), each offset within `MAX_OFFSET` and kept
    /// to 1/64 as the store keeps every peak. The point's whole step and
    /// bin are version 0's; the hash's fields are computed from the
    /// refined places.
    Parabola,
}

/// The largest offset a refinement gives, in steps or bins: below half,
/// so that rounding the stored place gives back the whole step and bin.
pub const MAX_OFFSET: f32 = 31.0 / 64.0;

/// Brown's Q for `bins_per_octave` (Brown 1991): the centre frequency over
/// the spacing of neighbouring bins, `1 / (2^(1/b) - 1)`.
fn brown_q(bins_per_octave: u32) -> f64 {
    1.0 / ((1.0 / f64::from(bins_per_octave)).exp2() - 1.0)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn version_0_keeps_the_identifier_its_records_carry() {
        assert_eq!(
            Profile::VERSION_0.id(),
            "events-v0 rate=8000 step=64 cq=72/oct from=110Hz bins=360 q=brown/36 tile=11x12 floor=-60 blur=3x3"
        );
    }

    #[test]
    fn version_1_reads_the_records_of_version_0() {
        assert_eq!(Profile::VERSION_1.id(), Profile::VERSION_0.id());
        assert_ne!(
            Profile::VERSION_1.hash.query_quota,
            Profile::VERSION_0.hash.query_quota
        );
        assert_eq!(
            Profile::VERSION_1.hash.neighbours,
            Profile::VERSION_0.hash.neighbours
        );
    }

    #[test]
    fn an_upper_analysis_other_than_version_0s_changes_the_identifier_only_by_a_suffix() {
        let base = Profile::VERSION_0.id();
        for (upper, suffix) in [
            (
                Upper::LongerAtoms { from_bin: 216 },
                " upper=atoms-as-bin-216",
            ),
            (Upper::PooledSteps { analyses: 3 }, " upper=pooled-3"),
            (
                Upper::SmoothedInTime { from_bin: 216 },
                " upper=3-steps-from-bin-216",
            ),
        ] {
            let id = Profile {
                upper,
                ..Profile::VERSION_0
            }
            .id();
            assert_eq!(
                id,
                base.replace("q=brown/36", &format!("q=brown/36{suffix}"))
            );
        }
    }

    #[test]
    fn a_refined_profile_names_its_refinement_and_reads_no_record_of_version_0() {
        let refined = Profile {
            refinement: Refinement::Parabola,
            ..Profile::VERSION_1
        };

        assert_eq!(
            refined.id(),
            format!("{} refine=parabola", Profile::VERSION_0.id())
        );
        assert_eq!(Profile::VERSION_0.refinement, Refinement::Whole);
        assert_eq!(Profile::VERSION_1.refinement, Refinement::Whole);
    }

    #[test]
    fn atoms_last_q_periods_of_their_frequency() {
        let profile = Profile::VERSION_0;
        let twice_as_long = Profile {
            q_of_bins_per_octave: 72,
            ..profile
        };

        assert!((profile.q() - 51.44).abs() < 0.01);
        assert!((twice_as_long.q() - 103.37).abs() < 0.01);
        // 110 Hz: 51.44 periods of 72.7 samples.
        assert_eq!(profile.atom_samples(0), 3741);
        assert_eq!(profile.atom_samples(359), 118);
        assert_eq!(twice_as_long.atom_samples(0), 7518);
    }

    #[test]
    fn bins_are_spaced_evenly_in_octaves() {
        let profile = Profile::VERSION_0;

        assert!((profile.frequency(72.0) - 220.0).abs() < 1e-9);
        assert!((profile.frequency(360.0) - 3520.0).abs() < 1e-9);
        assert!((profile.bins_shifted(2.0) - 72.0).abs() < 1e-9);
        assert!((profile.bins_shifted(1.01) - 1.0336).abs() < 1e-4);
    }

    #[test]
    fn a_step_is_eight_milliseconds() {
        let profile = Profile::VERSION_0;

        assert_eq!(profile.steps_per_second(), 125.0);
        assert_eq!(profile.seconds(125.0), 1.0);
        assert_eq!(profile.steps(10.0), 1250.0);
    }
}
