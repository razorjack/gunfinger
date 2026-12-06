//! Confidence: how far the evidence for a detection goes.
//!
//! Only absolute, sustained, aligned evidence counts: hash hits lying on one
//! line through query and reference time, in several windows of query time.
//! Fractions of query hashes are not used (a blend dilutes them), nor is the
//! margin over the runner-up (duplicate rips of one recording tie).
//!
//! Both thresholds were calibrated on the sweep and the development set at
//! 262 library tracks (`docs/calibration.md`). Measure them again when the
//! library grows: chance alignments get stronger with more postings. Wang
//! 2003 (§2.3.1) likewise scores a match by its aligned hits and sets the
//! threshold from the strongest wrong track, given the number of tracks.

use std::sync::OnceLock;

/// How much aligned evidence supports a detection.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct Evidence {
    /// Windows of query time in which the line has hits.
    pub windows: u32,
    /// Hash hits on the line.
    pub hits: u32,
    pub pass: Pass,
}

/// The search that counted the evidence. Each counts hits on its own scale,
/// so each has its own thresholds.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Pass {
    /// The speed ladder (`Matcher::SinglePass`).
    Ladder,
    /// Each candidate's span analysed again at its fitted speed
    /// (`Matcher::Fitted`, the default).
    Fitted,
    /// The invariant engine's search (ADR 0026): near-exact triplet hits
    /// aligned on lines.
    Invariant,
}

/// The thresholds of one pass.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct Rule {
    pub min_hits: u32,
    pub min_windows: u32,
    pub min_possible_hits: u32,
}

/// What a detection's evidence supports, weakest first.
#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord)]
pub enum Confidence {
    /// At the level of chance alignments with unrelated recordings.
    Weak,
    /// Stronger than any unrelated recording produced, but short of the
    /// frozen rule: this recording, or one sharing material with it (a
    /// remix, a VIP), probably plays here. Shown to help, never counted as
    /// an identification (ADR 0006).
    Possible,
    /// The frozen rule: an identification.
    Confident,
}

/// The frozen rule (experiment 0004): about twice the strongest false
/// candidate measured (95 hits, a remix sharing a section with the played
/// original) and two and a half times below the weakest identifying
/// detection (501 hits, a 30 s excerpt between two rungs).
pub const MIN_HITS: u32 = 200;
/// Hits in three 10 s windows of one chain span more than 10 s of query
/// time; a 30 s excerpt always covers 3, a 15-20 s play only at some places
/// on the window grid (experiment 0020).
pub const MIN_WINDOWS: u32 = 3;
/// About twice the strongest detection of an unrelated recording measured
/// (28 hits); only remixes of the played recording went higher (experiment
/// 0006).
pub const MIN_POSSIBLE_HITS: u32 = 60;

/// The second pass's rule (opt-in). Measured over a candidate's whole span
/// in every posting list, the passage the Stakka remix of Clockwork shares
/// with the original reaches 119 hits; 240 is about twice that and 2.2
/// times below the weakest identifying detection over four sweep draws
/// (experiment 0026).
pub const FITTED_RULE: Rule = Rule {
    min_hits: 240,
    min_windows: MIN_WINDOWS,
    min_possible_hits: MIN_POSSIBLE_HITS,
};

/// The invariant engine's rule for version 1, its default (session 96),
/// for the harness's measurements and not a product rule. Derived by
/// experiment 0304's procedure from version 1's own calibration set at 262
/// tracks (experiment 0343): twice its strongest false candidate (25 hits,
/// the passage the Stakka remix of Clockwork shares with the original),
/// below its weakest identifying detection (58 hits); three windows; the
/// possible tier 5 hits below, set mechanically.
pub const INVARIANT_RULE: Rule = Rule {
    min_hits: 50,
    min_windows: MIN_WINDOWS,
    min_possible_hits: 45,
};

/// The invariant engine's rule for version 0 (brief 91, experiment 0304),
/// registered for the harness's measurements and not a product rule. Set by the
/// procedure of `docs/calibration.md` on sweep seed 2026, the development
/// scan and its leave-outs (84 recordings): about twice the strongest
/// false candidate (20 hits, the passage the Stakka remix of Clockwork
/// shares with the original) and below the weakest identifying detection
/// (47 hits, a 30 s excerpt at +8%); three windows as the ladder's rules.
/// The possible tier is about twice the strongest false candidate without
/// a documented remix or version relation to the played recording (16
/// hits).
pub const INVARIANT_RULE_VERSION_0: Rule = Rule {
    min_hits: 40,
    min_windows: MIN_WINDOWS,
    min_possible_hits: 35,
};

/// A rule the harness measures the invariant engine under in place of
/// `INVARIANT_RULE`: version 0's, or a variant's, derived again from the
/// calibration set (brief 93). Nothing in the product sets it.
static CHOSEN_INVARIANT_RULE: OnceLock<Rule> = OnceLock::new();

/// Makes `rule` the invariant engine's for the rest of the process. Fails,
/// returning the rule already chosen, when one was.
pub fn choose_invariant_rule(rule: Rule) -> Result<(), Rule> {
    CHOSEN_INVARIANT_RULE.set(rule)?;
    Ok(())
}

impl Pass {
    pub fn rule(self) -> Rule {
        match self {
            Pass::Ladder => Rule {
                min_hits: MIN_HITS,
                min_windows: MIN_WINDOWS,
                min_possible_hits: MIN_POSSIBLE_HITS,
            },
            Pass::Fitted => FITTED_RULE,
            Pass::Invariant => *CHOSEN_INVARIANT_RULE.get().unwrap_or(&INVARIANT_RULE),
        }
    }
}

impl std::fmt::Display for Rule {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        write!(
            f,
            "confident: {} hits in {} windows; possible: {} hits",
            self.min_hits, self.min_windows, self.min_possible_hits
        )
    }
}

impl Evidence {
    /// Evidence of the default search.
    pub const fn new(windows: u32, hits: u32) -> Evidence {
        Evidence {
            windows,
            hits,
            pass: Pass::Ladder,
        }
    }

    pub fn confidence(&self) -> Confidence {
        let rule = self.pass.rule();
        if self.hits >= rule.min_hits && self.windows >= rule.min_windows {
            Confidence::Confident
        } else if self.hits >= rule.min_possible_hits {
            Confidence::Possible
        } else {
            Confidence::Weak
        }
    }

    pub fn is_confident(&self) -> bool {
        self.confidence() == Confidence::Confident
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn both_strength_and_persistence_are_required() {
        let confident = Evidence::new(MIN_WINDOWS, MIN_HITS);
        let brief = Evidence::new(MIN_WINDOWS - 1, 10 * MIN_HITS);
        let faint = Evidence::new(10 * MIN_WINDOWS, MIN_HITS - 1);

        assert!(confident.is_confident());
        assert!(!brief.is_confident());
        assert!(!faint.is_confident());
    }

    #[test]
    fn evidence_short_of_the_rule_can_still_be_possible() {
        let possible = Evidence::new(2, MIN_POSSIBLE_HITS);
        let weak = Evidence::new(10, MIN_POSSIBLE_HITS - 1);
        let brief_but_strong = Evidence::new(MIN_WINDOWS - 1, 10 * MIN_HITS);

        assert_eq!(possible.confidence(), Confidence::Possible);
        assert_eq!(weak.confidence(), Confidence::Weak);
        assert_eq!(brief_but_strong.confidence(), Confidence::Possible);
    }
}
