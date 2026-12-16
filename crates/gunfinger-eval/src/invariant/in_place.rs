//! The invariant engine in place of the ladder in the harness's other
//! commands (brief 91): `robust`, `mixes`, `seconds` and `shared` build the
//! ladder's index as before, and under `--engine invariant` an invariant
//! index of the same assets in the same order beside it. An `AssetId` then
//! names one file under either engine, so each command reads, scores and
//! reports the invariant engine's detections as it does the ladder's; only
//! the search differs. The ladder's index is still built for its list of
//! assets, and with `--engine` not given nothing here runs.

use std::collections::BTreeMap;
use std::time::Instant;

use gunfinger_core::index::Index;
use gunfinger_core::invariant::{self, FrontEnd};
use gunfinger_core::library::{Asset, Library};
use gunfinger_core::search::Detection;
use gunfinger_core::store::{PeakRecord, PeakStore};

use super::{records, variant};
use crate::padding::OTHER_LIBRARY_PREFIX;
use crate::stereo::QueryAudio;

/// The invariant engine's records of every file a command may index, by
/// the path the ladder's index gives it, and its front end.
pub struct Records {
    front_end: FrontEnd,
    by_path: BTreeMap<String, PeakRecord>,
}

impl Records {
    /// The records of every library file in `store`, and, when `other` is
    /// given, the current records in its store of the other library's
    /// files it names (as the ladder's store of that library describes
    /// them: path, size and time), their paths prefixed as the ladder's
    /// index names them.
    pub fn load(
        library: &Library,
        store: &PeakStore,
        other: Option<OtherRecords>,
    ) -> Result<Records, String> {
        let mut by_path: BTreeMap<String, PeakRecord> = records(library, store)?
            .into_iter()
            .map(|record| (record.header.source.path.clone(), record))
            .collect();
        for mut record in other.map(OtherRecords::load).unwrap_or_default() {
            record.header.source.path =
                format!("{OTHER_LIBRARY_PREFIX}{}", record.header.source.path);
            by_path.insert(record.header.source.path.clone(), record);
        }
        Ok(Records {
            front_end: FrontEnd::new(variant::profile()),
            by_path,
        })
    }

    /// The invariant engine beside `ladder`: its index of the same assets
    /// in the same order. Every asset of `ladder` must have a record.
    pub fn in_place(&self, ladder: &Index) -> Result<InPlace<'_>, String> {
        let records: Vec<PeakRecord> = ladder
            .assets()
            .iter()
            .map(|asset| {
                self.by_path.get(&asset.path).cloned().ok_or_else(|| {
                    format!(
                        "the invariant engine has no record of {}; run `invariant-store` (with --sources-from for another library's files)",
                        asset.path
                    )
                })
            })
            .collect::<Result<_, _>>()?;
        let index = invariant::Index::build(&records, &variant::profile())
            .map_err(|error| error.to_string())?;
        Ok(InPlace {
            front_end: &self.front_end,
            index,
        })
    }
}

/// The invariant engine's index of a ladder index's assets, in their order.
pub struct InPlace<'a> {
    front_end: &'a FrontEnd,
    index: invariant::Index,
}

impl InPlace<'_> {
    /// The invariant engine's detections of `audio`, analysed and searched
    /// on `jobs` threads; their assets are those of the ladder's index
    /// beside it.
    pub fn search(&self, audio: &QueryAudio, jobs: usize) -> Result<Vec<Detection>, String> {
        let samples = audio
            .mono()
            .ok_or("the invariant engine searches the downmix only")?;
        let profile = self.front_end.profile();
        let started = Instant::now();
        let events = self.front_end.events(samples, jobs);
        let fingerprints = invariant::fingerprints(&events, profile);
        let query = crate::stretches::Query {
            seconds: samples.len() as f64 / f64::from(profile.sample_rate),
            analysis_seconds: started.elapsed().as_secs_f64(),
        };
        Ok(crate::chain_windows::record(
            self.index.assets(),
            profile.hash.quota,
            crate::break_lines::search_traced(
                &self.index,
                &fingerprints,
                profile,
                &variant::search_options(),
                jobs,
                || {
                    crate::stretches::search_traced(
                        &self.index,
                        &fingerprints,
                        profile,
                        &variant::search_options(),
                        jobs,
                        query,
                    )
                },
            ),
        ))
    }
}

/// Searches `audio` with `in_place` when it is given, otherwise with
/// `ladder`, the command's own search.
pub fn search_either(
    in_place: Option<&InPlace>,
    audio: &QueryAudio,
    jobs: usize,
    ladder: impl FnOnce() -> Vec<Detection>,
) -> Result<Vec<Detection>, String> {
    match in_place {
        Some(in_place) => in_place.search(audio, jobs),
        None => Ok(ladder()),
    }
}

/// How a summary names the search a report's `ladder` field records:
/// `both ladder` as before, or `the invariant engine`.
pub fn searched_with(ladder: &str) -> String {
    match ladder {
        INVARIANT => String::from("the invariant engine"),
        ladder => format!("{ladder} ladder"),
    }
}

/// The name reports give the invariant engine's search in place of a
/// ladder's (`Harness::engine_name`).
pub const INVARIANT: &str = "invariant";

/// The invariant engine's store of another library's files, and the files
/// wanted from it.
pub struct OtherRecords<'a> {
    pub store: &'a PeakStore,
    /// As the ladder's store of that library describes them.
    pub assets: &'a [Asset],
}

impl OtherRecords<'_> {
    /// The current record of each asset; a file without one is left out,
    /// and the index beside the ladder's then refuses it by name.
    fn load(self) -> Vec<PeakRecord> {
        let profile = super::records_id();
        self.assets
            .iter()
            .filter_map(|asset| self.store.load_under(asset, &profile).ok())
            .collect()
    }
}

#[cfg(test)]
mod tests {
    use gunfinger_core::library::Timestamp;
    use gunfinger_core::peaks::Peak;
    use gunfinger_core::store::RecordHeader;

    use super::super::PROFILE;
    use super::*;

    fn record(path: &str, bins: &[f32]) -> PeakRecord {
        PeakRecord {
            header: RecordHeader {
                profile: PROFILE.id(),
                source: Asset {
                    path: path.to_owned(),
                    size: 0,
                    modified: Timestamp {
                        seconds: 0,
                        nanos: 0,
                    },
                },
                duration_seconds: 60.0,
            },
            peaks: bins
                .iter()
                .enumerate()
                .map(|(step, &bin)| Peak {
                    frame: 20.0 * step as f64,
                    bin,
                    magnitude: 50.0 + bin,
                })
                .collect(),
        }
    }

    fn records(paths: &[&str]) -> Records {
        Records {
            front_end: FrontEnd::new(PROFILE),
            by_path: paths
                .iter()
                .map(|&path| (path.to_owned(), record(path, &[100.0, 130.0, 110.0])))
                .collect(),
        }
    }

    #[test]
    fn the_invariant_index_holds_the_ladders_assets_in_the_ladders_order() {
        let ladder = Index::build(&[
            record("b.mp3", &[10.0, 20.0]),
            record("second-library/x.opus", &[30.0, 40.0]),
            record("a.mp3", &[50.0, 60.0]),
        ])
        .unwrap();
        let records = records(&["a.mp3", "b.mp3", "second-library/x.opus", "unused.mp3"]);

        let in_place = records.in_place(&ladder).unwrap();

        let paths = |assets: &[gunfinger_core::index::IndexedAsset]| -> Vec<String> {
            assets.iter().map(|asset| asset.path.clone()).collect()
        };
        assert_eq!(paths(in_place.index.assets()), paths(ladder.assets()));
    }

    #[test]
    fn a_ladder_asset_without_an_invariant_record_is_refused() {
        let ladder = Index::build(&[record("a.mp3", &[10.0]), record("b.mp3", &[20.0])]).unwrap();

        let refused = records(&["a.mp3"]).in_place(&ladder).err();

        assert!(refused.is_some_and(|message| message.contains("b.mp3")));
    }
}
