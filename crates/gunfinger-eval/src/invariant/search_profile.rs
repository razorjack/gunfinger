//! The invariant engine's search profile by stage and its pitch band
//! census (`gunfinger_core::invariant::probe`, session 111), as reports
//! record them. Only a build with the feature `search-profile` has one.

use std::collections::BTreeMap;
use std::path::{Path, PathBuf};

use gunfinger_core::invariant::probe::{self, Counter, SearchProfile, Stage};
use serde::Serialize;

use crate::files::write_json;

/// `SearchProfile` by name. The sampled stages are timed on one alignment
/// in `probe::SAMPLE_EVERY`: their seconds here are scaled to every
/// alignment.
#[derive(Serialize)]
pub struct StageProfile {
    seconds: BTreeMap<&'static str, f64>,
    counts: BTreeMap<&'static str, u64>,
    /// The census's detections whose lines' clusters hold wider bands:
    /// `[hits, windows, the hits those bands hold beyond the lines']`.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    detection_gains: Vec<[u32; 3]>,
}

impl StageProfile {
    pub fn of(profile: &SearchProfile) -> StageProfile {
        let sampled = profile.count(Counter::SampledSlopes);
        let scale = if sampled == 0 {
            0.0
        } else {
            profile.count(Counter::SlopesTried) as f64 / sampled as f64
        };
        let seconds = Stage::ALL
            .iter()
            .map(|&stage| {
                let seconds = profile.seconds(stage);
                match stage {
                    Stage::FitOffsets | Stage::FitClusters => (stage.name(), seconds * scale),
                    _ => (stage.name(), seconds),
                }
            })
            .collect();
        let counts = Counter::ALL
            .iter()
            .map(|&counter| (counter.name(), profile.count(counter)))
            .collect();
        StageProfile {
            seconds,
            counts,
            detection_gains: profile
                .detection_gains
                .iter()
                .map(|found| [found.hits, found.windows, found.gain])
                .collect(),
        }
    }
}

/// Where `write_if_probed` writes in `work`.
pub fn path_in(work: &Path) -> PathBuf {
    work.join("search-profile.json")
}

/// Whether `a` and `b` name one existing file, however each is spelled
/// (links, `..`, letter case on a volume that ignores it).
fn same_file(a: &Path, b: &Path) -> bool {
    use std::os::unix::fs::MetadataExt;
    match (std::fs::metadata(a), std::fs::metadata(b)) {
        (Ok(a), Ok(b)) => a.dev() == b.dev() && a.ino() == b.ino(),
        _ => false,
    }
}

/// Writes what the probes counted since the last `probe::take` to
/// `path_in(work)`, in a build with the probes and when a search was
/// counted; does nothing in any other build. A command's searches add to
/// one total, so a sweep's file holds the profile and census of all its
/// queries; `invariant-nas cost` takes the total after each query and
/// keeps its profiles in its report, so it leaves nothing to write. It
/// refuses to write over any of `files`, those other options of the same
/// run write or read (`--chain-windows`, `--search-work`, `--stretches`),
/// each named by its option.
pub fn write_if_probed(work: &Path, files: &[(&str, Option<&Path>)]) -> Result<(), String> {
    match probe::take() {
        Some(profile) if profile.count(Counter::Fingerprints) > 0 => {
            let path = path_in(work);
            if let Some((option, _)) = files
                .iter()
                .find(|(_, file)| file.is_some_and(|file| same_file(&path, file)))
            {
                return Err(format!(
                    "{} is the file of {option}; the search profile was not written",
                    path.display()
                ));
            }
            write_json(&path, &StageProfile::of(&profile))
        }
        _ => Ok(()),
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn one_file_is_recognised_however_it_is_reached() {
        let base = std::env::temp_dir()
            .canonicalize()
            .unwrap()
            .join(format!("gunfinger-profile-{}", std::process::id()));
        std::fs::create_dir_all(base.join("run")).unwrap();
        let chains = base.join("run/chains.jsonl");
        std::fs::write(&chains, "").unwrap();
        std::fs::write(base.join("run/other.jsonl"), "").unwrap();
        std::os::unix::fs::symlink(&chains, base.join("run/search-profile.json")).unwrap();
        let checks = [
            same_file(&base.join("run/search-profile.json"), &chains),
            same_file(&base.join("run/../run/chains.jsonl"), &chains),
            !same_file(&base.join("run/other.jsonl"), &chains),
            !same_file(&base.join("run/absent.json"), &chains),
        ];
        std::fs::remove_dir_all(&base).unwrap();
        assert_eq!(checks, [true; 4]);
    }
}
