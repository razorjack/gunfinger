//! The CLI's synchronous identification path (ADR 0031). This is an internal
//! interface. File selection, decoding, report policy and tags belong to the caller.

use std::ops::Range;

use crate::confidence::WindowRule;
use crate::gap_search::{key_lock_over_gaps_design, search_key_lock_over_gaps_with_progress};
use crate::hash;
use crate::index::Index;
use crate::plays::{self, SameAudio};
use crate::profile::Profile;
use crate::search::{self, Matcher, Options, search_with_progress};
use crate::speed::{Rung, key_lock_ladder, ladder};

/// Which motion to search for, distinct from the motion found in a segment.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Mode {
    Turntable,
    KeyLock,
    Both,
    Gaps,
}

impl Mode {
    /// All eligible rungs. Only a gap search restricts where key lock runs.
    pub fn rungs(self) -> Vec<Rung> {
        match self {
            Self::Turntable => ladder(),
            Self::KeyLock => key_lock_ladder(),
            Self::Both | Self::Gaps => ladder().into_iter().chain(key_lock_ladder()).collect(),
        }
    }
}

/// Shifted grading requires the fitted second pass.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Method {
    Fitted,
    FittedShifted,
    SinglePass,
}

impl Method {
    pub fn matcher(self) -> Matcher {
        match self {
            Self::Fitted | Self::FittedShifted => Matcher::Fitted,
            Self::SinglePass => Matcher::SinglePass,
        }
    }

    pub fn window_rule(self) -> Option<WindowRule> {
        (self == Self::FittedShifted).then_some(WindowRule::Shifted)
    }

    pub fn options(self) -> Options {
        Options {
            window_rule: self.window_rule(),
            ..self.matcher().options()
        }
    }

    /// Available before loading an index, so a client can check a saved report.
    pub fn settings(self, mode: Mode) -> Settings {
        let matcher = self.matcher();
        let rule = match self.window_rule() {
            Some(rule) => rule.text(),
            None => matcher.pass().rule().to_string(),
        };
        Settings {
            method: self,
            mode,
            profile: Profile::CURRENT.id(),
            hashes: hash::design(),
            matching: search::design(matcher),
            confidence: format!("{rule}; play=max-segment"),
            key_lock_over_gaps: (mode == Mode::Gaps).then(key_lock_over_gaps_design),
        }
    }
}

#[derive(Debug, PartialEq, Eq)]
pub struct Settings {
    pub method: Method,
    pub mode: Mode,
    pub profile: String,
    pub hashes: String,
    pub matching: String,
    pub confidence: String,
    pub key_lock_over_gaps: Option<String>,
}

pub struct Identification {
    /// Possible and confident plays, with all matching files in index order
    /// within each group. Resolve IDs against the index that made this result.
    pub plays: Vec<SameAudio>,
    /// Unrounded seconds and the corresponding half-open sample ranges of
    /// the key-lock recovery pass. Empty outside gap mode or under full coverage.
    pub stretches: Vec<(f64, f64)>,
    pub sample_ranges: Vec<Range<usize>>,
    pub settings: Settings,
}

pub struct PreparedIndex {
    index: Index,
    method: Method,
}

impl PreparedIndex {
    /// Takes a raw index for the current profile, before any posting lists
    /// have been set aside. Cache the raw index before calling this.
    pub fn new(raw: Index, method: Method) -> Self {
        Self {
            index: method.matcher().index(raw),
            method,
        }
    }

    pub fn index(&self) -> &Index {
        &self.index
    }

    pub fn method(&self) -> Method {
        self.method
    }

    /// Search canonical mono samples at the current profile's rate. All query
    /// times start at sample zero. Progress counts first-pass parts only and
    /// can arrive out of order from different workers.
    pub fn identify(
        &self,
        samples: &[f32],
        mode: Mode,
        jobs: usize,
        progress: impl Fn(usize, usize) + Sync,
    ) -> Identification {
        let options = self.method.options();
        let profile = Profile::CURRENT;
        let (detections, stretches, sample_ranges) = if mode == Mode::Gaps {
            let over = search_key_lock_over_gaps_with_progress(
                &self.index,
                samples,
                &profile,
                jobs,
                options,
                progress,
            );
            (over.detections, over.stretches, over.sample_ranges)
        } else {
            let detections = search_with_progress(
                &self.index,
                samples,
                &profile,
                &mode.rungs(),
                jobs,
                options,
                progress,
            );
            (detections, Vec::new(), Vec::new())
        };
        Identification {
            plays: plays::merge_same_audio(plays::group(&detections)),
            stretches,
            sample_ranges,
            settings: self.method.settings(mode),
        }
    }
}
