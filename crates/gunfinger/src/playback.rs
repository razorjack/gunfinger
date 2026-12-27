//! Which playbacks a search assumes: the turntable ladder, key-locked rungs
//! (tempo only, as on CDJs with master tempo), both, the default, or both
//! with the key-locked rungs searched only where the turntable ladder finds
//! no confident play (`gaps`, ADR 0029, proposed). Both costs about half
//! again the search time of one ladder (experiment 0016).

use clap::ValueEnum;
use gunfinger_core::identify::Mode;
use serde::{Deserialize, Serialize};

#[derive(Clone, Copy, Debug, PartialEq, Eq, ValueEnum, Serialize, Deserialize)]
#[serde(rename_all = "kebab-case")]
pub enum PlaybackChoice {
    /// Pitch and tempo together, as on vinyl.
    Turntable,
    /// Tempo only, pitch unchanged.
    KeyLock,
    /// Either.
    Both,
    /// Either, with key lock searched only where the turntable search
    /// finds no confident track.
    Gaps,
}

impl PlaybackChoice {
    pub fn name(self) -> &'static str {
        match self {
            PlaybackChoice::Turntable => "turntable",
            PlaybackChoice::KeyLock => "key-lock",
            PlaybackChoice::Both => "both",
            PlaybackChoice::Gaps => "gaps",
        }
    }

    pub fn mode(self) -> Mode {
        match self {
            Self::Turntable => Mode::Turntable,
            Self::KeyLock => Mode::KeyLock,
            Self::Both => Mode::Both,
            Self::Gaps => Mode::Gaps,
        }
    }
}
