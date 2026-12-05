//! The two matching engines (ADR 0026), as far as filling a peak store
//! goes: each has its own front end, and so its own stores.
//!
//! The ladder engine (ADR 0001) picks peaks on a short-time Fourier
//! transform and searches a query on a ladder of assumed speeds. The
//! invariant engine picks event points on a constant-Q transform and
//! hashes them so that speed does not matter. Both keep what they pick in
//! records of one format (`store`), told apart by the profile's
//! identifier, and a store holds the records of one engine.

use crate::invariant;
use crate::peaks::{Peak, extract_peaks};
use crate::profile::Profile;

/// An engine with its front end.
pub enum Engine {
    Ladder(Profile),
    Invariant(invariant::FrontEnd),
}

impl Engine {
    /// The identifier its records carry.
    pub fn record_profile(&self) -> String {
        match self {
            Engine::Ladder(profile) => profile.id(),
            Engine::Invariant(front_end) => front_end.profile().id(),
        }
    }

    /// The rate audio is decoded at, in Hz.
    pub fn sample_rate(&self) -> u32 {
        match self {
            Engine::Ladder(profile) => profile.sample_rate,
            Engine::Invariant(front_end) => front_end.profile().sample_rate,
        }
    }

    /// What a record of `samples` holds: the ladder's peaks, or the
    /// invariant engine's event points.
    pub fn peaks(&self, samples: &[f32]) -> Vec<Peak> {
        match self {
            Engine::Ladder(profile) => extract_peaks(samples, profile),
            Engine::Invariant(front_end) => front_end.events(samples, 1),
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn each_engine_names_its_own_records_and_no_others() {
        let ladder = Engine::Ladder(Profile::CURRENT);
        let invariant = Engine::Invariant(invariant::FrontEnd::new(invariant::Profile {
            lowest_hz: 880.0,
            bins: 72,
            ..invariant::Profile::Q_OF_72_BINS
        }));

        assert_eq!(ladder.record_profile(), Profile::CURRENT.id());
        assert!(ladder.record_profile().starts_with("peaks-v2 "));
        assert!(invariant.record_profile().starts_with("events-v0 "));
        assert_eq!(ladder.sample_rate(), 8000);
        assert_eq!(invariant.sample_rate(), 8000);
    }

    #[test]
    fn each_engine_picks_its_own_points_from_the_same_audio() {
        let tone: Vec<f32> = (0..16_000)
            .map(|n| (2.0 * std::f32::consts::PI * 1000.0 * n as f32 / 8000.0).sin() * 0.5)
            .collect();
        let invariant = Engine::Invariant(invariant::FrontEnd::new(invariant::Profile {
            lowest_hz: 880.0,
            bins: 72,
            ..invariant::Profile::Q_OF_72_BINS
        }));

        let peaks = Engine::Ladder(Profile::CURRENT).peaks(&tone);
        let events = invariant.peaks(&tone);

        // 1 kHz is bin 128 of the STFT, and 72 log2(1000 / 880) = 13.3
        // bins above 880 Hz.
        assert!(!peaks.is_empty() && !events.is_empty());
        assert!(peaks.iter().all(|peak| (peak.bin - 128.0).abs() < 0.5));
        assert!(events.iter().all(|event| event.bin == 13.0));
    }
}
