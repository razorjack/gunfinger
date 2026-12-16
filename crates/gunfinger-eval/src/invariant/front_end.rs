//! The invariant engine's front ends by name (brief 121):
//! `--invariant-front-end NAMES` changes how event points are made, beside
//! `--invariant-variant`, which changes the hash's design. Records made
//! under a front end carry its identifier (`Profile::id`), so a store of
//! one front end is never read as another's.
//!
//! The names, joined by `+`: `atoms-B` (`Upper::LongerAtoms` from bin
//! `B`), `pooled-N` (`Upper::PooledSteps` with `N` analyses),
//! `smoothed-B` (`Upper::SmoothedInTime` from bin `B`), and `tile-N`, the
//! tile's half-width in steps (version 0's is 11), to keep the density of
//! event points near version 0's.

use std::sync::OnceLock;

use gunfinger_core::invariant::Profile;
use gunfinger_core::invariant::profile::Upper;

/// The names, with `N` and `B` standing for whole numbers.
pub const NAMES: [&str; 4] = ["atoms-B", "pooled-N", "smoothed-B", "tile-N"];

/// A front end: what it changes of a profile's.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct FrontEndChange {
    upper: Upper,
    tile_steps: Option<usize>,
}

impl FrontEndChange {
    /// `profile` with this front end.
    pub fn apply(self, profile: Profile) -> Profile {
        Profile {
            upper: self.upper,
            tile_steps: self.tile_steps.unwrap_or(profile.tile_steps),
            ..profile
        }
    }
}

/// The front end `names` give. A name twice, two analyses of the upper
/// octaves, and values out of range are refused.
pub fn parse(names: &str) -> Result<FrontEndChange, String> {
    let mut change = FrontEndChange {
        upper: Upper::Alike,
        tile_steps: None,
    };
    let bins = Profile::VERSION_0.bins;
    let number = |name: &str, prefix: &str, least: usize, most: usize| {
        let digits = &name[prefix.len()..];
        match digits.parse::<usize>() {
            Ok(value) if (least..=most).contains(&value) && digits == value.to_string() => {
                Ok(value)
            }
            _ => Err(format!(
                "`{name}`: give {prefix}N with N a whole number from {least} to {most}"
            )),
        }
    };
    for name in names.split('+') {
        let upper = if name.starts_with("atoms-") {
            Some(Upper::LongerAtoms {
                from_bin: number(name, "atoms-", 1, bins - 1)? as u16,
            })
        } else if name.starts_with("pooled-") {
            Some(Upper::PooledSteps {
                analyses: number(name, "pooled-", 2, 8)? as u8,
            })
        } else if name.starts_with("smoothed-") {
            Some(Upper::SmoothedInTime {
                from_bin: number(name, "smoothed-", 0, bins - 1)? as u16,
            })
        } else if name.starts_with("tile-") {
            if change.tile_steps.is_some() {
                return Err(format!("`{names}` sets the tile twice"));
            }
            // The refinement reads two steps beside a point.
            change.tile_steps = Some(number(name, "tile-", 2, 40)?);
            None
        } else {
            return Err(format!(
                "`{name}` is no front end of the invariant engine; the names are {}",
                NAMES.join(", ")
            ));
        };
        if let Some(upper) = upper {
            if change.upper != Upper::Alike {
                return Err(format!("`{names}` sets the upper octaves' analysis twice"));
            }
            change.upper = upper;
        }
    }
    Ok(change)
}

static CHOSEN: OnceLock<FrontEndChange> = OnceLock::new();

/// Makes the front end `names` give the one this process's invariant
/// commands use.
pub fn choose(names: &str) -> Result<(), String> {
    CHOSEN
        .set(parse(names)?)
        .map_err(|_| String::from("a front end was chosen already"))
}

/// `profile` with the chosen front end, when one was chosen.
pub fn apply(profile: Profile) -> Profile {
    match CHOSEN.get() {
        Some(change) => change.apply(profile),
        None => profile,
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn each_name_changes_its_part_of_the_front_end_and_the_identifier() {
        let base = Profile::VERSION_1;
        for (names, upper, tile) in [
            ("atoms-216", Upper::LongerAtoms { from_bin: 216 }, 11),
            ("pooled-3", Upper::PooledSteps { analyses: 3 }, 11),
            (
                "smoothed-216+tile-12",
                Upper::SmoothedInTime { from_bin: 216 },
                12,
            ),
            ("tile-10", Upper::Alike, 10),
        ] {
            let profile = parse(names).unwrap().apply(base);
            assert_eq!(profile.upper, upper, "{names}");
            assert_eq!(profile.tile_steps, tile, "{names}");
            assert_eq!(profile.hash, base.hash, "{names}");
            assert_ne!(profile.id(), base.id(), "{names}");
        }
    }

    #[test]
    fn names_twice_two_analyses_and_values_out_of_range_are_refused() {
        for refused in [
            "atoms-216+pooled-3",
            "tile-10+tile-12",
            "atoms-0",
            "atoms-360",
            "pooled-1",
            "pooled-03",
            "tile-1",
            "smoothed",
            "louder",
        ] {
            assert!(parse(refused).is_err(), "{refused}");
        }
    }
}
