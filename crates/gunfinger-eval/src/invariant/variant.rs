//! The invariant engine's variants by name (brief 93): `--invariant-variant`
//! names values of the hash's design (`hash::Design`), joined by `+` (or
//! `v0`, version 0's design itself), and
//! `--invariant-rule` the rule a variant is measured under once it has been
//! derived again from the calibration set. Without either, every path is
//! version 0's under `INVARIANT_RULE`.

use std::sync::OnceLock;

use gunfinger_core::confidence::{self, MIN_WINDOWS, Rule};
use gunfinger_core::invariant::Profile;
use gunfinger_core::invariant::hash::{
    Design, Magnitude, MagnitudeBit, Neighbours, Quota, Ranking,
};

/// Each name with what it sets, in the order the brief registers them.
pub const NAMES: [&str; 10] = [
    "magnitude-none",
    "magnitude-only-32",
    "magnitude-only-31",
    "magnitude-only-12",
    "quota-octave",
    "rank-octave",
    "neighbours-intervals",
    "neighbours-band",
    "partners-3",
    "query-dense",
];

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
            "magnitude-none" | "magnitude-only-32" | "magnitude-only-31" | "magnitude-only-12" => {
                design.magnitude = match name {
                    "magnitude-none" => Magnitude::None,
                    "magnitude-only-32" => Magnitude::One(MagnitudeBit::ThirdOverSecond),
                    "magnitude-only-31" => Magnitude::One(MagnitudeBit::ThirdOverFirst),
                    _ => Magnitude::One(MagnitudeBit::FirstOverSecond),
                };
                "magnitude"
            }
            "quota-octave" => {
                design.quota = Quota::PerOctave;
                "quota"
            }
            "rank-octave" => {
                design.ranking = Ranking::BandRelative;
                "ranking"
            }
            "neighbours-intervals" | "neighbours-band" => {
                design.neighbours = if name == "neighbours-band" {
                    Neighbours::IntervalsAndBand
                } else {
                    Neighbours::Intervals
                };
                "neighbours"
            }
            "partners-3" => {
                design.partners = 3;
                "partners"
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
/// invariant commands use, and `rule`, when given, the invariant engine's
/// rule.
pub fn choose(design: Option<Design>, rule: Option<Rule>) -> Result<(), String> {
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

/// Whether a variant (`v0` among them) was chosen for this process.
pub fn chosen() -> bool {
    CHOSEN.get().is_some()
}

/// The profile the invariant commands use: version 0's unless a variant
/// was chosen.
pub fn profile() -> Profile {
    CHOSEN.get().copied().unwrap_or(Profile::VERSION_0)
}

/// The matching settings as reports record them: version 0's text with
/// the chosen design's in place of version 0's hash design.
pub fn design_label() -> String {
    let design = gunfinger_core::invariant::design();
    let chosen = profile().hash;
    if chosen == Design::VERSION_0 {
        design
    } else {
        design.replace(&Design::VERSION_0.id(), &chosen.id())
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
        assert_eq!(design("magnitude-none").unwrap().magnitude, Magnitude::None);
        let both = design("quota-octave+partners-3").unwrap();
        assert_eq!(both.quota, Quota::PerOctave);
        assert_eq!(both.partners, 3);
        assert_eq!(both.magnitude, Magnitude::All);
        assert!(design("magnitude-none+magnitude-only-12").is_err());
        assert!(design("partners-3+partners-3").is_err());
        assert!(design("louder").is_err());
        for name in NAMES {
            assert_ne!(design(name).unwrap(), Design::VERSION_0, "{name}");
        }
        assert_eq!(design("v0").unwrap(), Design::VERSION_0);
        assert!(design("v0+partners-3").is_err());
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
