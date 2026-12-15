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
