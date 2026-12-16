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
//!
//! `--invariant-refined-records` (brief 123) makes the commands read a
//! profile with whole places from the records of its refined twin
//! (`Refinement::Parabola`, the same front end otherwise). A refined point
//! is version 0's point with its step and bin moved by less than half
//! (`profile::MAX_OFFSET`), at the same level and in the same order, and
//! the engine reads a stored place as its whole step and bin
//! (`hash::EventPoint`), so a profile with whole places makes the same
//! hashes and postings from either store.

use std::sync::OnceLock;

use gunfinger_core::invariant::Profile;
use gunfinger_core::invariant::profile::{Refinement, Upper};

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

/// Refuses a profile whose tile is too short for its refinement: the
/// refinement below the grid reads three steps beside a point, and
/// `FrontEnd::new` would panic.
pub fn check(profile: &Profile) -> Result<(), String> {
    if profile.refinement != Refinement::Whole && profile.tile_steps < 3 {
        return Err(format!(
            "a refined profile needs a tile of at least +-3 steps; `{}` has +-{}",
            profile.id(),
            profile.tile_steps
        ));
    }
    Ok(())
}

/// Where the commands read a profile's event points from.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Records {
    /// The records the profile writes.
    Own,
    /// The records of its refined twin, read as whole places
    /// (`--invariant-refined-records`).
    RefinedTwin,
}

static RECORDS: OnceLock<Records> = OnceLock::new();

/// Makes the commands read `profile`'s event points from its refined
/// twin's records. A profile that refines its points has no other twin.
pub fn choose_refined_records(profile: &Profile) -> Result<(), String> {
    if profile.refinement != Refinement::Whole {
        return Err(format!(
            "--invariant-refined-records reads a profile with whole places from refined records; `{}` refines its own",
            profile.id()
        ));
    }
    RECORDS
        .set(Records::RefinedTwin)
        .map_err(|_| String::from("the records were chosen already"))
}

/// The identifier of the records the commands read for `profile`. Writing
/// always uses `profile.id()`.
pub fn records_id(profile: &Profile) -> String {
    records_id_under(profile, RECORDS.get().copied().unwrap_or(Records::Own))
}

fn records_id_under(profile: &Profile, records: Records) -> String {
    match records {
        Records::Own => profile.id(),
        Records::RefinedTwin => Profile {
            refinement: Refinement::Parabola,
            ..*profile
        }
        .id(),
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
    fn the_refined_twins_records_differ_from_the_profiles_by_the_refinement_alone() {
        let pooled = parse("pooled-3").unwrap().apply(Profile::VERSION_1);

        assert_eq!(records_id_under(&pooled, Records::Own), pooled.id());
        assert_eq!(
            records_id_under(&pooled, Records::RefinedTwin),
            format!("{} refine=parabola", pooled.id())
        );
        assert_eq!(
            records_id_under(&Profile::VERSION_1, Records::RefinedTwin),
            format!("{} refine=parabola", Profile::VERSION_0.id())
        );
    }

    #[test]
    fn a_refined_profile_with_a_tile_shorter_than_3_steps_is_refused() {
        let refined = Profile {
            refinement: Refinement::Parabola,
            ..Profile::VERSION_1
        };

        assert!(check(&parse("tile-2").unwrap().apply(refined)).is_err());
        assert!(check(&parse("tile-3").unwrap().apply(refined)).is_ok());
        assert!(check(&parse("tile-2").unwrap().apply(Profile::VERSION_1)).is_ok());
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
