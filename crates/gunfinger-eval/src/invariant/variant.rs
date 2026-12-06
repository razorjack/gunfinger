//! The invariant engine's profiles by name (brief 93, session 96).
//! Without `--invariant-variant` the commands run version 1, the default
//! (`Profile::VERSION_1`), under `INVARIANT_RULE`. `--invariant-variant`
//! names version 0 (`v0`) or values of the hash's design
//! (`hash::Design`), each a change of version 0's, joined by `+`; such a
//! profile is measured under version 0's rule (`INVARIANT_RULE_VERSION_0`)
//! unless it is version 1's design or `--invariant-rule` gives the rule it
//! derived again from the calibration set.

use std::sync::OnceLock;

use gunfinger_core::confidence::{self, INVARIANT_RULE_VERSION_0, MIN_WINDOWS, Rule};
use gunfinger_core::invariant::Profile;
use gunfinger_core::invariant::hash::{Design, Neighbours};

/// Each name with what it changes of version 0's design, in the order
/// brief 93 registers them; `query-dense` alone is version 1's design.
pub const NAMES: [&str; 2] = ["neighbours-band", "query-dense"];

/// The design of `names`, values of version 0's changed one name at a
/// time. Two names that set one value are refused, as is a name twice.
pub fn design(names: &str) -> Result<Design, String> {
    // Version 0's design named as a variant, so that its measures go
    // where a variant's do.
    if names == "v0" {
        return Ok(Design::VERSION_0);
    }
    let mut design = Design::VERSION_0;
    let mut set: Vec<&str> = Vec::new();
    for name in names.split('+') {
        let value = match name {
            "neighbours-band" => {
                design.neighbours = Neighbours::IntervalsAndBand;
                "neighbours"
            }
            "query-dense" => {
                design.query_quota = false;
                "query quota"
            }
            _ => {
                return Err(format!(
                    "`{name}` is no variant of the invariant engine; the names are {}",
                    NAMES.join(", ")
                ));
            }
        };
        if set.contains(&value) {
            return Err(format!("`{names}` sets the {value} twice"));
        }
        set.push(value);
    }
    Ok(design)
}

/// A rule given as `HITS` (possible from 5 hits fewer, version 0's tier
/// width) or `HITS,POSSIBLE`, in `MIN_WINDOWS` windows.
pub fn rule(text: &str) -> Result<Rule, String> {
    let number = |part: &str| {
        part.trim()
            .parse::<u32>()
            .map_err(|_| format!("`{text}` is no rule: give HITS or HITS,POSSIBLE"))
    };
    let (min_hits, min_possible_hits) = match text.split_once(',') {
        Some((hits, possible)) => (number(hits)?, number(possible)?),
        None => {
            let hits = number(text)?;
            (hits, hits.saturating_sub(5))
        }
    };
    if min_possible_hits > min_hits {
        return Err(format!(
            "`{text}`: the possible tier lies above the confident rule"
        ));
    }
    Ok(Rule {
        min_hits,
        min_windows: MIN_WINDOWS,
        min_possible_hits,
    })
}

static CHOSEN: OnceLock<Profile> = OnceLock::new();

/// Makes the profile with `design`, when given, the one this process's
/// invariant commands use, and `rule` the invariant engine's rule: when
/// none is given, version 0's for any design but version 1's, so that
/// version 0 and the variants of brief 93 keep the rule they were measured
/// under.
pub fn choose(design: Option<Design>, rule: Option<Rule>) -> Result<(), String> {
    let rule = rule.or_else(|| rule_of_design(design?));
    if let Some(design) = design {
        CHOSEN
            .set(Profile {
                hash: design,
                ..Profile::VERSION_0
            })
            .map_err(|_| String::from("an invariant variant was chosen already"))?;
    }
    if let Some(rule) = rule {
        confidence::choose_invariant_rule(rule)
            .map_err(|_| String::from("an invariant rule was chosen already"))?;
    }
    Ok(())
}

/// The rule a named design is measured under without `--invariant-rule`:
/// none to choose for version 1's design, whose rule is the default.
fn rule_of_design(design: Design) -> Option<Rule> {
    (design != Design::VERSION_1).then_some(INVARIANT_RULE_VERSION_0)
}

/// Whether a variant (`v0` among them) was chosen for this process.
pub fn chosen() -> bool {
    CHOSEN.get().is_some()
}

/// The profile the invariant commands use: version 1's unless a variant
/// was chosen.
pub fn profile() -> Profile {
    CHOSEN.get().copied().unwrap_or(Profile::VERSION_1)
}

/// The matching settings as reports record them, with the profile's hash
/// design.
pub fn design_label() -> String {
    gunfinger_core::invariant::design(&profile().hash)
}

/// The profile and rule a report of the invariant engine was made under,
/// for a report that records neither otherwise (`mixes`; session 96), so
/// that `seconds` levels its detections as they were made.
#[derive(Debug, Clone, PartialEq, Eq, serde::Serialize, serde::Deserialize)]
pub struct Made {
    pub profile: String,
    pub rule: String,
}

impl Made {
    /// This process's profile and rule.
    pub fn now() -> Made {
        Made {
            profile: profile_label(),
            rule: confidence::Pass::Invariant.rule().to_string(),
        }
    }
}

/// The profile's identifier as reports record it: the event points', with
/// the chosen design's after it when that is not version 0's.
pub fn profile_label() -> String {
    let profile = profile();
    if profile.hash == Design::VERSION_0 {
        profile.id()
    } else {
        format!("{} {}", profile.id(), profile.hash.id())
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn names_set_one_value_each_and_combine() {
        let both = design("neighbours-band+query-dense").unwrap();
        assert_eq!(both.neighbours, Neighbours::IntervalsAndBand);
        assert!(!both.query_quota);
        assert!(design("magnitude-none").is_err());
        assert!(design("query-dense+query-dense").is_err());
        assert!(design("louder").is_err());
        for name in NAMES {
            assert_ne!(design(name).unwrap(), Design::VERSION_0, "{name}");
        }
        assert_eq!(design("v0").unwrap(), Design::VERSION_0);
        assert!(design("v0+query-dense").is_err());
    }

    #[test]
    fn a_named_design_keeps_the_rule_it_was_measured_under() {
        assert_eq!(
            rule_of_design(Design::VERSION_0),
            Some(INVARIANT_RULE_VERSION_0)
        );
        assert_eq!(
            rule_of_design(design("neighbours-band").unwrap()),
            Some(INVARIANT_RULE_VERSION_0)
        );
        assert_eq!(design("query-dense").unwrap(), Design::VERSION_1);
        assert_eq!(rule_of_design(Design::VERSION_1), None);
    }

    #[test]
    fn version_1_is_labelled_as_query_dense_was() {
        let version_0 = gunfinger_core::invariant::design(&Design::VERSION_0);
        let version_1 = gunfinger_core::invariant::design(&Design::VERSION_1);
        assert!(version_0.starts_with("invariant-v0 triplets-v0 "));
        assert_eq!(
            version_1,
            version_0.replace(&Design::VERSION_0.id(), &Design::VERSION_1.id())
        );
        assert!(Design::VERSION_1.id().ends_with(" query-quota=none"));
    }

    #[test]
    fn a_rule_takes_its_hits_and_a_possible_tier() {
        assert_eq!(
            rule("45").unwrap(),
            Rule {
                min_hits: 45,
                min_windows: MIN_WINDOWS,
                min_possible_hits: 40
            }
        );
        assert_eq!(rule("40,35").unwrap().min_possible_hits, 35);
        assert!(rule("35,40").is_err());
        assert!(rule("many").is_err());
    }
}
