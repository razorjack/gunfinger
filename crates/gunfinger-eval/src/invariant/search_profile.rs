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

/// Whether `path` names the file `write_if_probed` writes in `work`,
/// however either is spelled (`..`, symbolic links).
pub fn is_written_to(work: &Path, path: &Path) -> bool {
    let profile = path_in(work);
    path == profile || resolved(path).is_some_and(|path| Some(path) == resolved(&profile))
}

/// `path` with every link and `..` resolved: the file itself when it
/// exists, otherwise its directory's resolved path and its name.
fn resolved(path: &Path) -> Option<PathBuf> {
    if let Ok(full) = std::fs::canonicalize(path) {
        return Some(full);
    }
    let directory = match path.parent() {
        Some(parent) if !parent.as_os_str().is_empty() => parent,
        _ => Path::new("."),
    };
    Some(
        std::fs::canonicalize(directory)
            .ok()?
            .join(path.file_name()?),
    )
}

/// Writes what the probes counted since the last `probe::take` to
/// `path_in(work)`, in a build with the probes and when a search was
/// counted; does nothing in any other build. A command's searches add to
/// one total, so a sweep's file holds the profile and census of all its
/// queries; `invariant-nas cost` takes the total after each query and
/// keeps its profiles in its report, so it leaves nothing to write.
pub fn write_if_probed(work: &Path) -> Result<(), String> {
    match probe::take() {
        Some(profile) if profile.count(Counter::Fingerprints) > 0 => {
            write_json(&path_in(work), &StageProfile::of(&profile))
        }
        _ => Ok(()),
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn the_profile_is_recognised_however_it_is_spelled() {
        let base = std::env::temp_dir().join(format!("gunfinger-profile-{}", std::process::id()));
        let work = base.join("run");
        let _ = std::fs::remove_dir_all(&base);
        std::fs::create_dir_all(&work).unwrap();
        std::os::unix::fs::symlink(&work, base.join("link")).unwrap();
        assert!(is_written_to(&work, &work.join("search-profile.json")));
        assert!(is_written_to(
            &work,
            &base.join("run/../run/search-profile.json")
        ));
        assert!(is_written_to(&work, &base.join("link/search-profile.json")));
        assert!(!is_written_to(&work, &work.join("chains.jsonl")));
        assert!(!is_written_to(&work, &base.join("search-profile.json")));
        std::fs::remove_dir_all(&base).unwrap();
    }
}
