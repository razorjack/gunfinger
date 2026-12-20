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
    /// The windows that hold a quota's share of hits, for the invariant
    /// engine's union rule (`Union`): set by the harness from the chain's
    /// lines, `None` for every other search.
    pub counted: Option<Counted>,
    /// The second pass's counts on both grids of windows and the rule that
    /// reads them (`identify --window-rule`, ADR 0028): with
    /// them, `Pass::Fitted` evidence is levelled by `Overlapping::level`.
    /// `None` for every search without the option.
    pub overlapping: Option<Overlapping>,
}

/// A rule of one search that relaxes the window condition of
/// `FITTED_RULE` (session 137, experiments 0790-0795; ADR 0028). Each reads
/// the second pass's hits of one search; the possible tier stays 60 hits
/// of the first grid. The product offers `Shifted` only (the user's
/// decision of 2026-12-20); the harness keeps the other two for the
/// experiments that measured them.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum WindowRule {
    /// "V3": `min_hits` distinct hits in 3 counted windows or more of both
    /// grids together, windows of 10 s starting every 5 s.
    Overlapping { min_hits: u32 },
    /// "L2r": `FITTED_RULE` on the first grid's windows or on the windows
    /// starting 5 s later, each grid's counted hits alone: the decision of
    /// ADR 0027's second search (the removed `--shifted-windows`) without
    /// that search.
    Shifted,
    /// "W2": `FITTED_RULE`'s 240 hits in 2 windows of the first grid.
    TwoWindows,
}

impl WindowRule {
    /// V3 at its threshold matched to the second grid's related versions on
    /// the shared panels (0790): 200.
    pub const OVERLAPPING_MATCHED: WindowRule = WindowRule::Overlapping { min_hits: 200 };
    /// V3 one hit above the strongest file of groups (c) and (d) it names on
    /// session 135's 3,000 absent recordings that `FITTED_RULE` does not
    /// (241 hits, experiment 0903): 242.
    pub const OVERLAPPING_ABOVE_STRANGERS: WindowRule = WindowRule::Overlapping { min_hits: 242 };

    /// The rule's short name, as the harness's reports record it.
    pub fn name(self) -> String {
        match self {
            WindowRule::Overlapping { min_hits } => format!("overlapping-{min_hits}"),
            WindowRule::Shifted => String::from("shifted-240"),
            WindowRule::TwoWindows => String::from("two-windows-240"),
        }
    }

    /// The rule a `name` names.
    pub fn from_name(name: &str) -> Option<WindowRule> {
        match name {
            "shifted-240" => Some(WindowRule::Shifted),
            "two-windows-240" => Some(WindowRule::TwoWindows),
            _ => name
                .strip_prefix("overlapping-")?
                .parse()
                .ok()
                .map(|min_hits| WindowRule::Overlapping { min_hits }),
        }
    }

    /// The rule in words, as reports record it.
    pub fn text(self) -> String {
        let possible = MIN_POSSIBLE_HITS;
        let hits = FITTED_RULE.min_hits;
        match self {
            WindowRule::Overlapping { min_hits } if min_hits <= hits => format!(
                "confident: {min_hits} distinct hits in {MIN_WINDOWS} windows of 10 s starting every 5 s; possible: {possible} hits"
            ),
            WindowRule::Overlapping { min_hits } => format!(
                "confident: {min_hits} distinct hits in {MIN_WINDOWS} windows of 10 s starting every 5 s, or {hits} hits in {MIN_WINDOWS} windows; possible: {possible} hits"
            ),
            WindowRule::Shifted => format!(
                "confident: {hits} hits in {MIN_WINDOWS} windows starting at 0 s or at 5 s; possible: {possible} hits"
            ),
            WindowRule::TwoWindows => {
                format!("confident: {hits} hits in 2 windows; possible: {possible} hits")
            }
        }
    }
}

/// A detection's counted windows on two grids of 10 s windows, the second
/// starting half a window after the first, and the hits of their densest
/// runs: both grids together (a hit counted once when both grids' windows
/// count it), and the second grid alone; the first grid's are the
/// evidence's own `windows` and `hits`. Windows of both grids overlap, so
/// `windows` counts windows starting every 5 s, not 10 s stretches of
/// music. `rule` reads them.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct Overlapping {
    pub rule: WindowRule,
    pub windows: u32,
    pub hits: u32,
    pub shifted_windows: u32,
    pub shifted_hits: u32,
}

impl Overlapping {
    /// The level of `evidence`, whose counts these are, under `rule`.
    /// Whenever `FITTED_RULE` passes on the first grid, each rule passes:
    /// `Shifted` and `TwoWindows` read the first grid's counts directly, and
    /// `Overlapping` accepts them besides its own count, since a threshold
    /// above 240 could otherwise drop a detection whose second grid adds no
    /// hit.
    pub fn level(self, evidence: &Evidence) -> Confidence {
        let hits = FITTED_RULE.min_hits;
        let first = evidence.hits >= hits && evidence.windows >= MIN_WINDOWS;
        let confident = match self.rule {
            WindowRule::Overlapping { min_hits } => {
                first || (self.hits >= min_hits && self.windows >= MIN_WINDOWS)
            }
            WindowRule::Shifted => {
                first || (self.shifted_hits >= hits && self.shifted_windows >= MIN_WINDOWS)
            }
            WindowRule::TwoWindows => evidence.hits >= hits && evidence.windows >= 2,
        };
        if confident {
            Confidence::Confident
        } else if evidence.hits >= MIN_POSSIBLE_HITS {
            Confidence::Possible
        } else {
            Confidence::Weak
        }
    }
}

/// The windows of one chain that each hold at least a quarter of the
/// reference's quota in hits (5 hits x 20 / quota or more, brief 105's
/// floor), and the hits of those windows.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct Counted {
    pub windows: u32,
    pub hits: u32,
}

impl Counted {
    /// The windows of `window_hits`, a chain's hits in each of its windows,
    /// that hold at least a quarter of `quota` (4 x hits >= quota, so that
    /// no scaled value is rounded), and their hits. The products are taken
    /// in `u128`, so no quota a `usize` holds overflows them.
    pub fn of(window_hits: impl IntoIterator<Item = u32>, quota: usize) -> Counted {
        let mut counted = Counted {
            windows: 0,
            hits: 0,
        };
        for hits in window_hits {
            if 4 * u128::from(hits) >= quota as u128 {
                counted.windows += 1;
                counted.hits = counted.hits.saturating_add(hits);
            }
        }
        counted
    }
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

/// "A58 or T3-44" (briefs 108 and 112), the candidate statement of the
/// invariant engine's rule for any reference quota, in hits scaled by
/// 20 / quota and compared by cross-multiplication, so that no scaled
/// value is rounded. A detection is confident when its chain holds hits
/// in 3 windows or more and its hits reach 58 scaled hits (A58,
/// experiment 0451), or when 3 windows or more each hold at least 5
/// scaled hits (`Counted`) and those windows sum to at least 44 scaled
/// hits (T3-44, fixed in 0485 from detections of no known relation,
/// met in 0486). Otherwise it is possible from 45 scaled hits, version
/// 1's tier (`INVARIANT_RULE`) at any quota, which is checked only
/// after both confident clauses fail.
///
/// "A40 or T3-36" (brief 122, experiment 0642) is the same statement with
/// 40 scaled hits over the chain and 36 over the counted windows, and the
/// same possible tier.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct Union {
    /// The reference's triplets per second (`hash::Design::quota`).
    pub quota: usize,
    /// The scaled hits over a chain of 3 windows or more (58 in A58).
    pub total: u32,
    /// The scaled hits over 3 counted windows or more (44 in T3-44).
    pub counted: u32,
}

impl Union {
    /// A58's scaled hits over the chain.
    pub const TOTAL: u32 = 58;
    /// T3's scaled hits over the counted windows.
    pub const COUNTED: u32 = 44;
    /// The possible tier's scaled hits over the chain.
    pub const POSSIBLE: u32 = 45;

    /// "A58 or T3-44" at `quota`.
    pub const fn a58_or_t3_44(quota: usize) -> Union {
        Union {
            quota,
            total: Union::TOTAL,
            counted: Union::COUNTED,
        }
    }

    /// "A40 or T3-36" at `quota`.
    pub const fn a40_or_t3_36(quota: usize) -> Union {
        Union {
            quota,
            total: 40,
            counted: 36,
        }
    }

    /// The level of `evidence` under the union. Evidence without its
    /// counted windows can pass A58 alone: the harness counts the windows
    /// of every invariant detection it searches, and refuses a saved
    /// report that lacks them (`Union` in its reports' records).
    pub fn level(self, evidence: &Evidence) -> Confidence {
        let total = evidence.windows >= MIN_WINDOWS && self.reaches(evidence.hits, self.total);
        let counted = evidence.counted.is_some_and(|counted| {
            counted.windows >= MIN_WINDOWS && self.reaches(counted.hits, self.counted)
        });
        if total || counted {
            Confidence::Confident
        } else if self.reaches(evidence.hits, Union::POSSIBLE) {
            Confidence::Possible
        } else {
            Confidence::Weak
        }
    }

    /// Whether `hits` x 20 / quota reaches `scaled`.
    fn reaches(self, hits: u32, scaled: u32) -> bool {
        20 * u128::from(hits) >= u128::from(scaled) * self.quota as u128
    }
}

impl std::fmt::Display for Union {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        write!(
            f,
            "confident: A{} or T3-{} at quota {} (hits x 20 / {} of at least {} in {} windows, or at least {} windows of hits x 4 >= {} summing to at least {} scaled hits); possible: {} scaled hits",
            self.total,
            self.counted,
            self.quota,
            self.quota,
            self.total,
            MIN_WINDOWS,
            MIN_WINDOWS,
            self.quota,
            self.counted,
            Union::POSSIBLE
        )
    }
}

/// How the harness levels the invariant engine's evidence in place of
/// `INVARIANT_RULE`: a rule in hits (version 0's, or a variant's derived
/// again from the calibration set, brief 93), or the union (brief 112).
/// Nothing in the product sets it.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum InvariantRule {
    Hits(Rule),
    Union(Union),
}

impl std::fmt::Display for InvariantRule {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        match self {
            InvariantRule::Hits(rule) => rule.fmt(f),
            InvariantRule::Union(union) => union.fmt(f),
        }
    }
}

static CHOSEN_INVARIANT_RULE: OnceLock<InvariantRule> = OnceLock::new();

/// Makes `rule` the invariant engine's for the rest of the process. Fails,
/// returning the rule already chosen, when one was.
pub fn choose_invariant_rule(rule: InvariantRule) -> Result<(), InvariantRule> {
    CHOSEN_INVARIANT_RULE.set(rule)?;
    Ok(())
}

/// The invariant engine's rule in this process: the chosen one, or
/// `INVARIANT_RULE`.
pub fn invariant_rule() -> InvariantRule {
    CHOSEN_INVARIANT_RULE
        .get()
        .copied()
        .unwrap_or(InvariantRule::Hits(INVARIANT_RULE))
}

impl Pass {
    /// The pass's rule in hits. Under the union (`invariant_rule`), the
    /// invariant engine's evidence is levelled by `Union`, which no count
    /// of hits states; this returns `INVARIANT_RULE` for it then, and the
    /// harness refuses the union where a rule in hits is needed.
    pub fn rule(self) -> Rule {
        match self {
            Pass::Ladder => Rule {
                min_hits: MIN_HITS,
                min_windows: MIN_WINDOWS,
                min_possible_hits: MIN_POSSIBLE_HITS,
            },
            Pass::Fitted => FITTED_RULE,
            Pass::Invariant => match invariant_rule() {
                InvariantRule::Hits(rule) => rule,
                InvariantRule::Union(_) => INVARIANT_RULE,
            },
        }
    }
}

impl Rule {
    /// The level of `evidence` under this rule.
    pub fn level(&self, evidence: &Evidence) -> Confidence {
        if evidence.hits >= self.min_hits && evidence.windows >= self.min_windows {
            Confidence::Confident
        } else if evidence.hits >= self.min_possible_hits {
            Confidence::Possible
        } else {
            Confidence::Weak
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
            counted: None,
            overlapping: None,
        }
    }

    pub fn confidence(&self) -> Confidence {
        match (self.pass, invariant_rule(), self.overlapping) {
            (Pass::Invariant, InvariantRule::Union(union), _) => union.level(self),
            (Pass::Fitted, _, Some(overlapping)) => overlapping.level(self),
            (pass, _, _) => pass.rule().level(self),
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

    fn invariant(windows: u32, hits: u32, counted: Option<(u32, u32)>) -> Evidence {
        Evidence {
            windows,
            hits,
            pass: Pass::Invariant,
            counted: counted.map(|(windows, hits)| Counted { windows, hits }),
            overlapping: None,
        }
    }

    const VERSION_1: Union = Union::a58_or_t3_44(20);
    const QUOTA_40: Union = Union::a58_or_t3_44(40);

    #[test]
    fn a_window_counts_from_a_quarter_of_the_quota() {
        assert_eq!(
            Counted::of([5, 4, 20], 20),
            Counted {
                windows: 2,
                hits: 25
            }
        );
        assert_eq!(
            Counted::of([10, 9, 40], 40),
            Counted {
                windows: 2,
                hits: 50
            }
        );
        // A quota that 4 does not divide: 4 x 8 = 32 < 33 <= 4 x 9.
        assert_eq!(Counted::of([8, 9], 33).windows, 1);
    }

    #[test]
    fn the_total_clause_is_58_scaled_hits_in_3_windows() {
        assert_eq!(
            VERSION_1.level(&invariant(3, 57, None)),
            Confidence::Possible
        );
        assert_eq!(
            VERSION_1.level(&invariant(3, 58, None)),
            Confidence::Confident
        );
        assert_eq!(
            VERSION_1.level(&invariant(2, 580, None)),
            Confidence::Possible
        );
        assert_eq!(
            QUOTA_40.level(&invariant(3, 115, None)),
            Confidence::Possible
        );
        assert_eq!(
            QUOTA_40.level(&invariant(3, 116, None)),
            Confidence::Confident
        );
    }

    #[test]
    fn the_counted_clause_is_44_scaled_hits_in_3_counted_windows() {
        let sum_43 = Counted::of([15, 14, 14, 3], 20);
        let sum_44 = Counted::of([15, 15, 14, 3], 20);
        assert_eq!((sum_43.windows, sum_43.hits), (3, 43));
        assert_eq!(
            VERSION_1.level(&invariant(4, 46, Some((3, 43)))),
            Confidence::Possible
        );
        assert_eq!(
            VERSION_1.level(&invariant(4, 47, Some((sum_44.windows, sum_44.hits)))),
            Confidence::Confident
        );
        let q40_87 = Counted::of([30, 29, 28, 9], 40);
        let q40_88 = Counted::of([30, 29, 29, 9], 40);
        assert_eq!((q40_87.windows, q40_87.hits), (3, 87));
        assert_eq!(
            QUOTA_40.level(&invariant(4, 96, Some((3, 87)))),
            Confidence::Possible
        );
        assert_eq!(
            QUOTA_40.level(&invariant(4, 97, Some((q40_88.windows, q40_88.hits)))),
            Confidence::Confident
        );
    }

    #[test]
    fn two_counted_windows_never_pass_the_counted_clause() {
        let two = Counted::of([26, 30, 1], 20);
        assert_eq!((two.windows, two.hits), (2, 56));
        assert_eq!(
            VERSION_1.level(&invariant(3, 57, Some((two.windows, two.hits)))),
            Confidence::Possible
        );
        // A58 still holds on the total, whatever the counted windows.
        assert_eq!(
            VERSION_1.level(&invariant(4, 63, Some((2, 55)))),
            Confidence::Confident
        );
    }

    #[test]
    fn the_possible_tier_is_45_scaled_hits_below_both_clauses() {
        assert_eq!(
            VERSION_1.level(&invariant(2, 45, None)),
            Confidence::Possible
        );
        assert_eq!(VERSION_1.level(&invariant(2, 44, None)), Confidence::Weak);
        assert_eq!(
            QUOTA_40.level(&invariant(2, 90, None)),
            Confidence::Possible
        );
        assert_eq!(QUOTA_40.level(&invariant(2, 89, None)), Confidence::Weak);
        // Confident on its counted windows below the possible tier's
        // total: the tier never overrides a confident result.
        assert_eq!(
            VERSION_1.level(&invariant(3, 44, Some((3, 44)))),
            Confidence::Confident
        );
    }

    #[test]
    fn without_counted_windows_only_the_total_clause_can_pass() {
        assert_eq!(
            VERSION_1.level(&invariant(3, 50, None)),
            Confidence::Possible
        );
        assert_eq!(
            VERSION_1.level(&invariant(3, 50, Some((3, 50)))),
            Confidence::Confident
        );
    }

    #[test]
    fn the_union_states_its_quota_and_clauses() {
        let text = QUOTA_40.to_string();
        assert!(text.contains("A58 or T3-44 at quota 40"), "{text}");
        assert!(text.contains("possible: 45 scaled hits"), "{text}");
    }

    #[test]
    fn a40_or_t3_36_lowers_both_clauses() {
        let union = Union::a40_or_t3_36(40);
        // A40 at quota 40: 80 hits in 3 windows.
        assert_eq!(union.level(&invariant(3, 80, None)), Confidence::Confident);
        assert_eq!(union.level(&invariant(3, 79, None)), Confidence::Weak);
        // T3-36: 72 hits over 3 counted windows.
        assert_eq!(
            union.level(&invariant(4, 79, Some((3, 72)))),
            Confidence::Confident
        );
        assert_eq!(
            union.level(&invariant(4, 79, Some((3, 71)))),
            Confidence::Weak
        );
        assert_eq!(union.level(&invariant(2, 90, None)), Confidence::Possible);
        let text = union.to_string();
        assert!(
            text.starts_with("confident: A40 or T3-36 at quota 40 (hits x 20 / 40 of at least 40 in 3 windows, or at least 3 windows of hits x 4 >= 40 summing to at least 36 scaled hits)"),
            "{text}"
        );
    }

    fn fitted(windows: u32, hits: u32, rule: WindowRule, counts: Option<[u32; 4]>) -> Evidence {
        Evidence {
            windows,
            hits,
            pass: Pass::Fitted,
            counted: None,
            overlapping: counts.map(
                |[windows, hits, shifted_windows, shifted_hits]| Overlapping {
                    rule,
                    windows,
                    hits,
                    shifted_windows,
                    shifted_hits,
                },
            ),
        }
    }

    const V3: WindowRule = WindowRule::OVERLAPPING_MATCHED;

    #[test]
    fn overlapping_windows_take_their_threshold_of_distinct_hits_in_3_windows() {
        // Two windows of the first grid, a third on the shifted grid.
        let level = |w, h, c| fitted(w, h, V3, c).confidence();
        assert_eq!(level(2, 230, Some([3, 200, 1, 50])), Confidence::Confident);
        assert_eq!(level(2, 230, Some([3, 199, 1, 50])), Confidence::Possible);
        assert_eq!(level(2, 230, Some([2, 400, 0, 0])), Confidence::Possible);
        assert_eq!(level(1, 59, Some([2, 59, 1, 3])), Confidence::Weak);
        // The possible tier reads the first grid's hits.
        assert_eq!(level(1, 60, Some([2, 61, 1, 3])), Confidence::Possible);
        let above = WindowRule::OVERLAPPING_ABOVE_STRANGERS;
        assert_eq!(
            fitted(2, 230, above, Some([3, 241, 1, 50])).confidence(),
            Confidence::Possible
        );
        assert_eq!(
            fitted(2, 230, above, Some([3, 242, 1, 50])).confidence(),
            Confidence::Confident
        );
        // Above 240, today's rule still passes when the shifted grid adds
        // no hit.
        assert_eq!(
            fitted(3, 240, above, Some([3, 240, 0, 0])).confidence(),
            Confidence::Confident
        );
        assert_eq!(
            above.text(),
            "confident: 242 distinct hits in 3 windows of 10 s starting every 5 s, or 240 hits in 3 windows; possible: 60 hits"
        );
        // Without the counts, the fitted rule as before.
        assert_eq!(level(2, 400, None), Confidence::Possible);
        assert_eq!(level(3, 240, None), Confidence::Confident);
        assert_eq!(level(3, 239, None), Confidence::Possible);
    }

    #[test]
    fn the_shifted_decision_reads_either_grid_alone_at_240_in_3_windows() {
        let level = |w, h, c| fitted(w, h, WindowRule::Shifted, Some(c)).confidence();
        assert_eq!(level(2, 300, [5, 330, 3, 240]), Confidence::Confident);
        assert_eq!(level(2, 300, [5, 330, 3, 239]), Confidence::Possible);
        assert_eq!(level(2, 300, [5, 330, 2, 300]), Confidence::Possible);
        assert_eq!(level(3, 240, [4, 240, 1, 10]), Confidence::Confident);
        // Both grids' hits are never added.
        assert_eq!(level(2, 200, [4, 239, 2, 200]), Confidence::Possible);
    }

    #[test]
    fn two_windows_take_240_hits_of_the_first_grid() {
        let level = |w, h| fitted(w, h, WindowRule::TwoWindows, Some([0, 0, 0, 0])).confidence();
        assert_eq!(level(2, 240), Confidence::Confident);
        assert_eq!(level(2, 239), Confidence::Possible);
        assert_eq!(level(1, 900), Confidence::Possible);
    }

    #[test]
    fn the_counts_apply_only_to_the_second_pass() {
        // Single-pass evidence under 200 hits in 3 windows stays possible
        // whatever counts it carries.
        let ladder = Evidence {
            pass: Pass::Ladder,
            ..fitted(2, 150, WindowRule::TwoWindows, Some([3, 300, 3, 300]))
        };
        assert_eq!(ladder.confidence(), Confidence::Possible);
        assert_eq!(
            WindowRule::OVERLAPPING_MATCHED.text(),
            "confident: 200 distinct hits in 3 windows of 10 s starting every 5 s; possible: 60 hits"
        );
        assert_eq!(
            WindowRule::Shifted.text(),
            "confident: 240 hits in 3 windows starting at 0 s or at 5 s; possible: 60 hits"
        );
        assert_eq!(
            WindowRule::TwoWindows.text(),
            "confident: 240 hits in 2 windows; possible: 60 hits"
        );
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
