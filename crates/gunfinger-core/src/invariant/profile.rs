//! The invariant engine's front-end profile: every parameter that shapes
//! its stored event points.
//!
//! The papers leave each of them open (design note, O1-O9); the note gives
//! the reason for each value. Event points extracted under different
//! profiles are not comparable, so each record carries the identifier.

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
    /// Half-sizes of the tile: an event point is the largest value within
    /// `±tile_steps` steps and `±tile_bins` bins.
    pub tile_steps: usize,
    pub tile_bins: usize,
    /// Event points quieter than this, in dB against a full-scale
    /// sinusoid, are silence.
    pub floor_db: f32,
}

/// Step 4a's two candidates for Q (brief 89), on the same grid of 72 bins
/// per octave. Each has the tile's steps that come nearest 50 event
/// points per second over 12 library files (`event-density`, seed 2026:
/// 51.0 and 48.5), fixed before any matching result.
impl Profile {
    /// Atoms as long as Brown's for the grid itself: 0.94 s at 110 Hz,
    /// 30 ms at the top.
    pub const Q_OF_72_BINS: Profile = Profile {
        q_of_bins_per_octave: 72,
        tile_steps: 9,
        ..Profile::GRID
    };

    /// Atoms half as long, Brown's for 36 bins per octave.
    pub const Q_OF_36_BINS: Profile = Profile {
        q_of_bins_per_octave: 36,
        tile_steps: 11,
        ..Profile::GRID
    };

    /// What the candidates share. 110 Hz to 3.5 kHz in five octaves: below,
    /// a constant-Q atom lasts over a second; above lies the resampler's
    /// transition band. A step of 8 ms is about a quarter of the longer
    /// candidate's shortest atom (30 ms) and half of the shorter one's
    /// (15 ms).
    const GRID: Profile = Profile {
        sample_rate: 8000,
        step: 64,
        lowest_hz: 110.0,
        bins_per_octave: 72,
        bins: 360,
        q_of_bins_per_octave: 72,
        tile_steps: 9,
        tile_bins: 12,
        floor_db: -60.0,
    };

    /// How the identifier of every record of event points starts, and no
    /// ladder profile's.
    pub const RECORDS: &str = "events-";

    /// A stable textual identifier, stored in every record of event
    /// points.
    pub fn id(&self) -> String {
        format!(
            "{}v0 rate={} step={} cq={}/oct from={}Hz bins={} q=brown/{} tile={}x{} floor={} blur=3x3",
            Profile::RECORDS,
            self.sample_rate,
            self.step,
            self.bins_per_octave,
            self.lowest_hz,
            self.bins,
            self.q_of_bins_per_octave,
            self.tile_steps,
            self.tile_bins,
            self.floor_db,
        )
    }

    /// The atoms' Q.
    pub fn q(&self) -> f64 {
        brown_q(self.q_of_bins_per_octave)
    }

    /// The centre frequency of `bin` in Hz.
    pub fn frequency(&self, bin: f64) -> f64 {
        self.lowest_hz * (bin / f64::from(self.bins_per_octave)).exp2()
    }

    /// The length in samples of the atom at `bin`: `Q` periods of its
    /// frequency (Brown 1991).
    pub fn atom_samples(&self, bin: usize) -> usize {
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

/// Brown's Q for `bins_per_octave` (Brown 1991): the centre frequency over
/// the spacing of neighbouring bins, `1 / (2^(1/b) - 1)`.
fn brown_q(bins_per_octave: u32) -> f64 {
    1.0 / ((1.0 / f64::from(bins_per_octave)).exp2() - 1.0)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn the_candidates_keep_the_identifiers_their_records_carry() {
        assert_eq!(
            Profile::Q_OF_72_BINS.id(),
            "events-v0 rate=8000 step=64 cq=72/oct from=110Hz bins=360 q=brown/72 tile=9x12 floor=-60 blur=3x3"
        );
        assert_eq!(
            Profile::Q_OF_36_BINS.id(),
            "events-v0 rate=8000 step=64 cq=72/oct from=110Hz bins=360 q=brown/36 tile=11x12 floor=-60 blur=3x3"
        );
    }

    #[test]
    fn atoms_last_q_periods_of_their_frequency() {
        let long = Profile::Q_OF_72_BINS;
        let short = Profile::Q_OF_36_BINS;

        assert!((long.q() - 103.37).abs() < 0.01);
        assert!((short.q() - 51.44).abs() < 0.01);
        // 110 Hz: 103.37 periods of 72.7 samples.
        assert_eq!(long.atom_samples(0), 7518);
        assert_eq!(long.atom_samples(359), 237);
        assert_eq!(short.atom_samples(0), 3741);
        assert_eq!(short.atom_samples(359), 118);
    }

    #[test]
    fn bins_are_spaced_evenly_in_octaves() {
        let profile = Profile::Q_OF_72_BINS;

        assert!((profile.frequency(72.0) - 220.0).abs() < 1e-9);
        assert!((profile.frequency(360.0) - 3520.0).abs() < 1e-9);
        assert!((profile.bins_shifted(2.0) - 72.0).abs() < 1e-9);
        assert!((profile.bins_shifted(1.01) - 1.0336).abs() < 1e-4);
    }

    #[test]
    fn a_step_is_eight_milliseconds() {
        let profile = Profile::Q_OF_72_BINS;

        assert_eq!(profile.steps_per_second(), 125.0);
        assert_eq!(profile.seconds(125.0), 1.0);
        assert_eq!(profile.steps(10.0), 1250.0);
    }
}
