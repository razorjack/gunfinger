//! The invariant engine's profiles by name (brief 93, sessions 96 and 98).
//! Without `--invariant-variant` the commands run version 1, the default
//! (`Profile::VERSION_1`), under `INVARIANT_RULE`. `--invariant-variant`
//! names version 0 (`v0`) or values of the hash's design
//! (`hash::Design`), each a change of version 0's, joined by `+`; such a
//! profile is measured under version 0's rule (`INVARIANT_RULE_VERSION_0`)
//! unless it is version 1's design or `--invariant-rule` gives the rule it
//! derived again from the calibration set. `--invariant-rule a58-or-t3-44`
//! (`UNION`) levels the detections by the union "A58 or T3-44" at the
//! profile's quota (`confidence::Union`, brief 112) in place of a rule in
//! hits.

use std::sync::OnceLock;

use gunfinger_core::confidence::{
    self, INVARIANT_RULE_VERSION_0, InvariantRule, MIN_WINDOWS, Rule, Union,
};
use gunfinger_core::invariant::hash::{Design, Neighbours};
use gunfinger_core::invariant::{Options, Profile, SpeedGrid, SpeedRange};

/// Each name with what it changes of version 0's design, in the order
/// briefs 93 and 98 register them; `query-dense` alone is version 1's
/// design. `quota-N` stands for any whole number `N` from 1.
pub const NAMES: [&str; 3] = ["neighbours-band", "query-dense", "quota-N"];

/// The design of `names`, values of version 0's changed one name at a
/// time. Two names that set one value are refused, as is a name twice.
/// `quota-N` keeps `N` fingerprints per second in the reference (and in a
/// query that keeps its quota), where versions 0 and 1 keep 20 (brief 98).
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
            _ if name.starts_with("quota-") => {
                design.quota = quota(name)?;
                "quota"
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

/// The `N` of `quota-N`: a whole number from 1, written without a sign or
/// leading zeros, so that one quota has one name and one report directory.
fn quota(name: &str) -> Result<usize, String> {
    let digits = &name["quota-".len()..];
    match digits.parse::<usize>() {
        Ok(quota) if quota >= 1 && digits == quota.to_string() => Ok(quota),
        _ => Err(format!(
            "`{name}`: a quota is `quota-N` with N a whole number from 1"
        )),
    }
}

/// The name of the union "A58 or T3-44" for `--invariant-rule`.
pub const UNION: &str = "a58-or-t3-44";

/// A rule `--invariant-rule` gives: one in hits, or the union, whose quota
/// is the profile's.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Given {
    Hits(Rule),
    Union,
}

/// A rule given as `HITS` (possible from 5 hits fewer, version 0's tier
/// width) or `HITS,POSSIBLE`, in `MIN_WINDOWS` windows, or as `UNION`.
pub fn given_rule(text: &str) -> Result<Given, String> {
    if text.trim() == UNION {
        return Ok(Given::Union);
    }
    rule(text).map(Given::Hits)
}

/// A rule given as `HITS` (possible from 5 hits fewer, version 0's tier
/// width) or `HITS,POSSIBLE`, in `MIN_WINDOWS` windows.
pub fn rule(text: &str) -> Result<Rule, String> {
    let number = |part: &str| {
        part.trim()
            .parse::<u32>()
            .map_err(|_| format!("`{text}` is no rule: give HITS, HITS,POSSIBLE or {UNION}"))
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

/// The range of `--invariant-speeds`, `SLOWEST..FASTEST` (brief 100): the
/// ladder's grid of speeds from SLOWEST to FASTEST (`SpeedGrid::new`
/// refuses speeds outside 0.5 to 2.0, the wrong order and a range that
/// holds none of the grid's speeds).
pub fn speeds(text: &str) -> Result<SpeedRange, String> {
    let refused =
        |why: String| format!("`{text}` is no range of speeds for --invariant-speeds: {why}");
    let (slowest, fastest) = text
        .split_once("..")
        .ok_or_else(|| refused(String::from("give SLOWEST..FASTEST, such as 0.80..1.30")))?;
    let number = |part: &str| {
        part.trim()
            .parse::<f64>()
            .map_err(|_| refused(format!("`{part}` is no number")))
    };
    let grid = SpeedGrid::new(number(slowest)?, number(fastest)?).map_err(refused)?;
    Ok(SpeedRange::Wider(grid))
}

/// The reports' directory of a range given as `text`: `speeds-0.80-1.25`
/// for `0.80..1.25`.
pub fn speeds_directory(text: &str) -> String {
    format!("speeds-{}", text.trim().replace("..", "-"))
}

static CHOSEN_SPEEDS: OnceLock<SpeedRange> = OnceLock::new();

/// Makes `range` the speeds this process's invariant searches fit lines at.
pub fn choose_speeds(range: SpeedRange) -> Result<(), String> {
    CHOSEN_SPEEDS
        .set(range)
        .map_err(|_| String::from("a range of speeds was chosen already"))
}

/// The search's options: version 0's search, with the chosen range of
/// speeds when one was chosen (the ladder's otherwise).
pub fn search_options() -> Options {
    Options {
        speeds: CHOSEN_SPEEDS.get().copied().unwrap_or_default(),
        ..Options::default()
    }
}

static CHOSEN: OnceLock<Profile> = OnceLock::new();

/// Makes the profile with `design`, when given, the one this process's
/// invariant commands use, and `rule` the invariant engine's rule (the
/// union at that profile's quota): when none is given, version 0's for
/// any design but version 1's, so that version 0 and the variants of
/// brief 93 keep the rule they were measured under.
pub fn choose(design: Option<Design>, rule: Option<Given>) -> Result<(), String> {
    let quota = design.map_or(Profile::VERSION_1.hash.quota, |design| design.quota);
    let rule = match rule {
        Some(Given::Hits(rule)) => Some(InvariantRule::Hits(rule)),
        Some(Given::Union) => Some(InvariantRule::Union(Union { quota })),
        None => design.and_then(rule_of_design).map(InvariantRule::Hits),
    };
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
/// design and, when one was chosen, the range of speeds.
pub fn design_label() -> String {
    let design = gunfinger_core::invariant::design(&profile().hash);
    match search_options().speeds.design() {
        Some(speeds) => format!("{design} {speeds}"),
        None => design,
    }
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
            rule: confidence::invariant_rule().to_string(),
        }
    }
}

/// Whether `report`, a saved report of the invariant engine, records that
/// the union levelled it (its `rule`, or its `invariant` record's): a
/// reader that levels detections under a rule in hits refuses it.
pub fn made_under_union(report: &serde_json::Value) -> bool {
    let rule = report
        .get("rule")
        .or_else(|| report.get("invariant").and_then(|made| made.get("rule")));
    rule.and_then(serde_json::Value::as_str)
        .is_some_and(|rule| rule.starts_with(UNION_RULE_PREFIX))
}

/// How `confidence::Union` states itself, up to its quota.
const UNION_RULE_PREFIX: &str = "confident: A58 or T3-44 at quota ";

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
        for name in NAMES.map(|name| name.replace("-N", "-40")) {
            assert_ne!(design(&name).unwrap(), Design::VERSION_0, "{name}");
        }
        assert_eq!(design("v0").unwrap(), Design::VERSION_0);
        assert!(design("v0+query-dense").is_err());
    }

    #[test]
    fn a_quota_is_named_by_its_number_alone() {
        let denser = design("query-dense+quota-40").unwrap();
        assert_eq!(denser.quota, 40);
        assert!(!denser.query_quota);
        assert_eq!(denser.neighbours, Design::VERSION_1.neighbours);
        assert_eq!(design("quota-60").unwrap().quota, 60);
        assert!(design("quota-60").unwrap().query_quota);
        for refused in [
            "quota-0",
            "quota-",
            "quota-040",
            "quota-+40",
            "quota-4.5",
            "quota-x",
        ] {
            assert!(design(refused).is_err(), "{refused}");
        }
        assert!(design("quota-30+quota-40").is_err());
        assert!(
            design("query-dense+quota-40")
                .unwrap()
                .id()
                .contains(" quota=40/s ")
        );
    }

    #[test]
    fn a_range_of_speeds_is_two_speeds_in_order() {
        assert_eq!(
            speeds("0.80..1.25"),
            Ok(SpeedRange::Wider(SpeedGrid::new(0.8, 1.25).unwrap()))
        );
        for refused in [
            "0.801..0.803",
            "1.25..0.80",
            "0.80",
            "0.80-1.25",
            "0.4..1.25",
            "0.8..2.5",
            "a..b",
            "1..1",
        ] {
            assert!(speeds(refused).is_err(), "{refused}");
        }
        assert_eq!(speeds_directory("0.80..1.25"), "speeds-0.80-1.25");
    }

    #[test]
    fn without_a_range_the_search_is_version_0s() {
        // No test chooses a range: the process-wide choice stays empty.
        assert_eq!(search_options(), Options::default());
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
        assert!(rule(UNION).is_err());
    }

    #[test]
    fn a_report_made_under_the_union_says_so() {
        let union = Union { quota: 40 }.to_string();
        let hits = confidence::INVARIANT_RULE.to_string();

        assert!(made_under_union(&serde_json::json!({ "rule": union })));
        assert!(made_under_union(
            &serde_json::json!({ "invariant": { "profile": "p", "rule": union } })
        ));
        assert!(!made_under_union(&serde_json::json!({ "rule": hits })));
        assert!(!made_under_union(&serde_json::json!({ "seed": 1 })));
    }

    #[test]
    fn the_union_is_given_by_its_name() {
        assert_eq!(given_rule("a58-or-t3-44"), Ok(Given::Union));
        assert_eq!(given_rule("50,45"), Ok(Given::Hits(rule("50,45").unwrap())));
        for refused in ["a58-or-t3-43", "union", "A58-or-T3-44", "58"] {
            assert_ne!(given_rule(refused), Ok(Given::Union), "{refused}");
        }
        assert!(given_rule("a58-or-t3-43").is_err());
    }
}
