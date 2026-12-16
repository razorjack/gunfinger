//! The invariant engine at the scale of a larger collection (session 92):
//! its store of the files a ladder store holds records of (`invariant-store
//! --sources-from`), indexed with the corpus library's records as the
//! ladder's NAS-scale runs index theirs (`padding`): the corpus files, then
//! the collection's files less the copies that corpus files stand for
//! (`library-map.json`), named `second-library/<path>`, scored with the
//! clusters of both (`duplicate-clusters.json` beside the map).

use std::collections::BTreeSet;
use std::path::{Path, PathBuf};
use std::time::Instant;

use gunfinger_core::decode::{Excerpt, decode};
use gunfinger_core::invariant::{self, Census, FrontEnd, Index, index::Builder};
use gunfinger_core::library::{Asset, Library};
use gunfinger_core::parallel::map_in_order;
use gunfinger_core::store::{PeakRecord, PeakStore, Stored};
use serde::Serialize;

use super::ladder_count::LadderPeaks;
use super::{PROFILE, RecordSums, variant};
use crate::clusters::Clusters;
use crate::library_map::LibraryMap;
use crate::manifest::Referable;
use crate::padding::{OTHER_LIBRARY_PREFIX, current_sources};
use crate::sweep::Draw;

/// Records loaded and hashed at once while the index is built: about 20
/// MB of event points for tracks of six minutes.
const RECORDS_AT_ONCE: usize = 512;

/// The collection: the ladder store whose files it is, and the invariant
/// engine's store of them.
pub struct Collection {
    /// The ladder store's directory name, which names the reports.
    pub name: String,
    ladder: PeakStore,
    store: PeakStore,
    /// Every file the ladder store holds a current record of.
    files: Vec<Asset>,
    /// Those of them the index holds: less the copies corpus files stand
    /// for.
    indexed: Vec<Asset>,
}

impl Collection {
    /// The collection of the ladder store at `ladder_dir`, with the
    /// invariant engine's records in `store_dir`, whose records of the
    /// indexed files must be event points of the chosen profile's front end
    /// (`check_front_end`; a refined profile's store is its own, brief 115). The map of copies is read from
    /// `reports_of(work, name)`.
    /// With `limit` (paths below the collection's root) only those files
    /// are indexed (brief 121).
    pub fn open(
        ladder_dir: &Path,
        store_dir: &Path,
        work: &Path,
        limit: Option<&BTreeSet<String>>,
    ) -> Result<Collection, String> {
        let ladder = super::existing_store(ladder_dir)?;
        let store = super::existing_store(store_dir)?;
        let name = ladder_dir
            .canonicalize()
            .unwrap_or_else(|_| ladder_dir.to_owned())
            .file_name()
            .map(|name| name.to_string_lossy().into_owned())
            .ok_or_else(|| format!("{} has no directory name", ladder_dir.display()))?;
        let map = LibraryMap::load(&reports_of(work, &name).join("library-map.json"))?;
        let files = current_sources(&ladder, crate::available_parallelism())?;
        let stood_for = map.stood_for();
        let indexed: Vec<Asset> = files
            .iter()
            .filter(|asset| !stood_for.contains(&asset.path))
            .filter(|asset| limit.is_none_or(|limit| limit.contains(&asset.path)))
            .cloned()
            .collect();
        if let Some(limit) = limit
            && limit.len() != indexed.len()
        {
            return Err(format!(
                "{} of the {} files listed by --collection-files are not among the collection's indexed files",
                limit.len() - indexed.len(),
                limit.len()
            ));
        }
        check_front_end(&store, &indexed, &variant::profile().id())?;
        let collection = Collection {
            name,
            ladder,
            store,
            files,
            indexed,
        };
        // Every listed file must have a current record, so that two
        // systems limited to one list index the same files (`build` skips
        // a file without one).
        if let Some(limit) = limit {
            let current = collection.indexed_lengths()?.len();
            if current != limit.len() {
                return Err(format!(
                    "{} of the {} files listed by --collection-files have no current record of the chosen front end in {}",
                    limit.len() - current,
                    limit.len(),
                    store_dir.display()
                ));
            }
        }
        Ok(collection)
    }

    /// The clusters of the corpus recordings with the collection's rips of
    /// them, which the ladder's NAS-scale runs score by.
    pub fn clusters(&self, work: &Path) -> Result<Clusters, String> {
        Clusters::load(&reports_of(work, &self.name).join("duplicate-clusters.json"))
    }

    /// The ladder's records of `library`'s files in `store` and of the
    /// collection's files in its ladder store, under the names the index
    /// gives them (`--ladder-count`, brief 107).
    pub fn ladder_peaks(&self, library: &Library, store: PeakStore) -> Result<LadderPeaks, String> {
        let ladder = super::existing_store(self.ladder.dir())?;
        Ok(LadderPeaks::of(library, store).with(ladder, &self.files, OTHER_LIBRARY_PREFIX))
    }

    /// The collection's files the index holds, by the names the index
    /// gives them (`second-library/<path>`).
    pub fn indexed_paths(&self) -> BTreeSet<String> {
        self.indexed
            .iter()
            .map(|asset| prefixed(&asset.path))
            .collect()
    }

    /// The collection's indexed files with a current record of the
    /// engine's front end, by index path, with the length the record
    /// gives (brief 109: the panel's draw reads it).
    pub fn indexed_lengths(&self) -> Result<Vec<(String, f64)>, String> {
        let indexed: std::collections::BTreeMap<&str, &Asset> = self
            .indexed
            .iter()
            .map(|asset| (asset.path.as_str(), asset))
            .collect();
        let profile_id = variant::profile().id();
        Ok(self
            .store
            .survey()
            .map_err(|error| error.to_string())?
            .into_iter()
            .filter_map(|stored| match stored {
                Stored::Record { header, .. }
                    if header.profile == profile_id
                        && indexed
                            .get(header.source.path.as_str())
                            .is_some_and(|asset| **asset == header.source) =>
                {
                    Some((prefixed(&header.source.path), header.duration_seconds))
                }
                _ => None,
            })
            .collect())
    }

    /// The files a manifest may name: the corpus library's and the
    /// collection's.
    pub fn referable(&self, library: &Library) -> Referable {
        Referable::corpus(library).with_other(&self.files, self.ladder.dir())
    }
}

/// Refuses a store whose record of an indexed file holds event points of
/// another front end than `profile_id`'s. `build` loads records under
/// `profile_id` only and leaves out a file whose record is of another
/// front end as it leaves out a file without one, so the index would lack
/// that file without an error.
fn check_front_end(store: &PeakStore, indexed: &[Asset], profile_id: &str) -> Result<(), String> {
    let paths: BTreeSet<&str> = indexed.iter().map(|asset| asset.path.as_str()).collect();
    let foreign: Vec<(String, String)> = store
        .survey()
        .map_err(|error| error.to_string())?
        .into_iter()
        .filter_map(|stored| match stored {
            Stored::Record { header, .. }
                if header.profile != profile_id && paths.contains(header.source.path.as_str()) =>
            {
                Some((header.source.path, header.profile))
            }
            _ => None,
        })
        .collect();
    match foreign.first() {
        Some((path, other)) => Err(format!(
            "{} holds event points of another front end than the chosen profile's (`{profile_id}`) for {} indexed files, among them {path} (`{other}`); give --collection-peaks-dir the store that `invariant-store --sources-from` wrote under the same --invariant-variant",
            store.dir().display(),
            foreign.len()
        )),
        None => Ok(()),
    }
}

/// Where the ladder's runs with this collection keep its map and clusters.
pub fn reports_of(work: &Path, name: &str) -> PathBuf {
    work.join("reports").join(format!("library-{name}"))
}

/// An index of the corpus and the collection, with what it was built from.
pub struct Built {
    pub index: Index,
    pub sums: RecordSums,
    pub build_seconds: f64,
    /// Indexed files of the collection without a current record of the
    /// invariant engine's: left out, so the two engines' libraries differ
    /// by these.
    pub missing: Vec<String>,
}

/// The index of `corpus` (less `excluded`), then of the collection's
/// indexed files (less `excluded`, by their prefixed names), loading and
/// hashing `RECORDS_AT_ONCE` of the collection's records at a time on
/// `jobs` threads, under the chosen profile (`variant::profile()`), whose
/// quota decides the postings (brief 98).
pub fn build(
    corpus: &[PeakRecord],
    collection: &Collection,
    excluded: &BTreeSet<String>,
    jobs: usize,
) -> Result<Built, String> {
    let started = Instant::now();
    let mut builder = Builder::new(&variant::profile());
    let mut sums = RecordSums::new();
    let kept: Vec<PeakRecord> = corpus
        .iter()
        .filter(|record| !excluded.contains(&record.header.source.path))
        .cloned()
        .collect();
    builder
        .add(&kept, jobs)
        .map_err(|error| error.to_string())?;
    // After the builder has checked every point's bin, which the octaves
    // are counted by.
    for record in &kept {
        sums.add(record);
    }
    drop(kept);
    let wanted: Vec<&Asset> = collection
        .indexed
        .iter()
        .filter(|asset| !excluded.contains(&prefixed(&asset.path)))
        .collect();
    let profile_id = variant::profile().id();
    let mut missing = Vec::new();
    let mut loaded_records = 0;
    for batch in wanted.chunks(RECORDS_AT_ONCE) {
        let loaded = map_in_order(batch, jobs, |asset| {
            collection.store.load_under(asset, &profile_id)
        });
        let mut records = Vec::with_capacity(batch.len());
        for (asset, loaded) in batch.iter().zip(loaded) {
            match loaded {
                Ok(mut record) => {
                    record.header.source.path = prefixed(&record.header.source.path);
                    records.push(record);
                }
                Err(error) => missing.push(format!("{}: {error}", asset.path)),
            }
        }
        builder
            .add(&records, jobs)
            .map_err(|error| error.to_string())?;
        for record in &records {
            sums.add(record);
        }
        loaded_records += records.len();
    }
    // A store with no record of this front end at all (tags alone, or
    // unreadable records) would give a report of the corpus alone.
    if loaded_records == 0 && !wanted.is_empty() {
        return Err(format!(
            "{} holds no current record of the collection's {} files under `{profile_id}`; run `invariant-store --sources-from` into it first",
            collection.store.dir().display(),
            wanted.len()
        ));
    }
    Ok(Built {
        index: builder.finish(),
        sums,
        build_seconds: started.elapsed().as_secs_f64(),
        missing,
    })
}

/// The files of a list `invariant-nas files --out` wrote, as paths below
/// the collection's root.
pub fn listed_files(path: &Path) -> Result<BTreeSet<String>, String> {
    let text =
        std::fs::read_to_string(path).map_err(|error| format!("{}: {error}", path.display()))?;
    let listed: Vec<serde_json::Value> =
        serde_json::from_str(&text).map_err(|error| format!("{}: {error}", path.display()))?;
    listed
        .iter()
        .map(|file| {
            file["asset"]
                .as_str()
                .and_then(|asset| asset.strip_prefix(OTHER_LIBRARY_PREFIX))
                .map(str::to_owned)
                .ok_or_else(|| format!("{}: an entry without a collection path", path.display()))
        })
        .collect()
}

fn prefixed(path: &str) -> String {
    format!("{OTHER_LIBRARY_PREFIX}{path}")
}

/// The census of each query's hits (`invariant::census`), pooled over the
/// sweep's indexed queries and over its held-out ones apart: the held-out
/// ones give the chance level, since nothing of their recordings is
/// indexed.
#[derive(Serialize)]
pub struct SweepCensus {
    pub indexed: CensusSummary,
    pub held_out: CensusSummary,
}

/// A pooled census: hits per fingerprint (the postings a lookup reads)
/// and how the hits of an asset in a window are distributed.
#[derive(Serialize)]
pub struct CensusSummary {
    pub queries: usize,
    pub fingerprints: u64,
    pub hits: u64,
    pub hits_per_fingerprint: f64,
    /// Pairs of an asset and a window with at least one hit.
    pub groups: u64,
    pub mean_group_hits: f64,
    pub median_group_hits: usize,
    /// The percentiles count a pair of `CENSUS_MOST_HITS` hits or more as
    /// `CENSUS_MOST_HITS`.
    pub p99_group_hits: usize,
    pub p999_group_hits: usize,
    pub largest_group_hits: u64,
    /// Of the pairs, the share with at least 3 hits: version 0's first
    /// filter lets these through to the alignment.
    pub share_with_3_or_more: f64,
    /// `groups_by_hits[n]` pairs with `n` hits (the last entry, more).
    pub groups_by_hits: Vec<u64>,
}

impl CensusSummary {
    fn of(queries: usize, census: &Census) -> CensusSummary {
        let groups: u64 = census.groups.iter().sum();
        let quantile = |share: f64| {
            let wanted = (groups as f64 * share).ceil().max(1.0) as u64;
            let mut seen = 0;
            census
                .groups
                .iter()
                .position(|&count| {
                    seen += count;
                    seen >= wanted
                })
                .unwrap_or(0)
        };
        let below_3: u64 = census.groups.iter().take(3).sum();
        let mut by_hits = census.groups.clone();
        while by_hits.len() > 1 && by_hits.last() == Some(&0) {
            by_hits.pop();
        }
        CensusSummary {
            queries,
            fingerprints: census.fingerprints,
            hits: census.hits,
            hits_per_fingerprint: census.hits as f64 / census.fingerprints.max(1) as f64,
            groups,
            mean_group_hits: census.hits as f64 / groups.max(1) as f64,
            median_group_hits: quantile(0.5),
            p99_group_hits: quantile(0.99),
            p999_group_hits: quantile(0.999),
            largest_group_hits: census.largest,
            share_with_3_or_more: (groups - below_3) as f64 / groups.max(1) as f64,
            groups_by_hits: by_hits,
        }
    }
}

/// The census of every render of the sweep, each analysed and counted on
/// one thread.
pub fn sweep_census(
    index: &Index,
    search: &invariant::Options,
    renders: &[(&Draw, f64, PathBuf)],
    jobs: usize,
) -> Result<SweepCensus, String> {
    let profile = variant::profile();
    let front_end = FrontEnd::new(profile);
    let counted: Vec<Result<(bool, Census), String>> =
        map_in_order(renders, jobs, |(draw, _, path)| {
            let audio = decode(path, PROFILE.sample_rate, Excerpt::default())
                .map_err(|error| error.to_string())?;
            let fingerprints =
                invariant::fingerprints(&front_end.events(&audio.samples, 1), &profile);
            Ok((
                draw.held_out,
                invariant::census(index, &fingerprints, &profile, search, 1),
            ))
        });
    let mut indexed = (0, Census::new());
    let mut held_out = (0, Census::new());
    for counted in counted {
        let (is_held_out, census) = counted?;
        let pool = if is_held_out {
            &mut held_out
        } else {
            &mut indexed
        };
        pool.0 += 1;
        pool.1.add(&census);
    }
    Ok(SweepCensus {
        indexed: CensusSummary::of(indexed.0, &indexed.1),
        held_out: CensusSummary::of(held_out.0, &held_out.1),
    })
}

/// The census of one whole recording, on `jobs` threads.
pub fn census_of(
    index: &Index,
    search: &invariant::Options,
    samples: &[f32],
    jobs: usize,
) -> CensusSummary {
    let profile = variant::profile();
    let front_end = FrontEnd::new(profile);
    let fingerprints = invariant::fingerprints(&front_end.events(samples, jobs), &profile);
    CensusSummary::of(
        1,
        &invariant::census(index, &fingerprints, &profile, search, jobs),
    )
}

#[cfg(test)]
mod tests {
    use gunfinger_core::library::Timestamp;
    use gunfinger_core::store::RecordHeader;

    use super::*;

    fn track() -> Asset {
        Asset {
            path: String::from("a/track.mp3"),
            size: 1,
            modified: Timestamp {
                seconds: 0,
                nanos: 0,
            },
        }
    }

    fn store_of(name: &str, profile_id: &str) -> PeakStore {
        let dir = std::env::temp_dir().join(format!("gunfinger-{name}-{}", std::process::id()));
        let store = PeakStore::open(&dir).unwrap();
        store
            .save(&PeakRecord {
                header: RecordHeader {
                    profile: profile_id.to_owned(),
                    source: track(),
                    duration_seconds: 60.0,
                },
                peaks: Vec::new(),
            })
            .unwrap();
        store
    }

    #[test]
    fn a_collection_store_is_read_only_under_the_chosen_front_end() {
        let ours = PROFILE.id();
        let refined = format!("{ours} refine=parabola");
        let our_store = store_of("collection-ours", &ours);
        let refined_store = store_of("collection-refined", &refined);

        let indexed = [track()];
        let on_ours = check_front_end(&our_store, &indexed, &ours);
        let on_refined = check_front_end(&refined_store, &indexed, &ours);
        let on_refined_unindexed = check_front_end(&refined_store, &[], &ours);
        let refined_on_refined = check_front_end(&refined_store, &indexed, &refined);
        let refined_on_ours = check_front_end(&our_store, &indexed, &refined);
        std::fs::remove_dir_all(our_store.dir()).unwrap();
        std::fs::remove_dir_all(refined_store.dir()).unwrap();

        assert_eq!(on_ours, Ok(()));
        assert_eq!(on_refined_unindexed, Ok(()));
        assert_eq!(refined_on_refined, Ok(()));
        let refused = on_refined.unwrap_err();
        assert!(
            refused.contains(&format!(
                "another front end than the chosen profile's (`{ours}`) for 1 indexed files, among them a/track.mp3 (`{refined}`)"
            )),
            "{refused}"
        );
        let refused = refined_on_ours.unwrap_err();
        assert!(
            refused.contains(&format!(
                "another front end than the chosen profile's (`{refined}`) for 1 indexed files, among them a/track.mp3 (`{ours}`)"
            )),
            "{refused}"
        );
    }

    #[test]
    fn a_pooled_census_reads_its_quantiles_from_the_counts() {
        let mut census = Census::new();
        census.fingerprints = 10;
        // 100 pairs: 60 of one hit, 30 of two, 9 of three, 1 of forty.
        census.groups[1] = 60;
        census.groups[2] = 30;
        census.groups[3] = 9;
        census.groups[40] = 1;
        census.largest = 40;
        census.hits = 60 + 60 + 27 + 40;

        let summary = CensusSummary::of(2, &census);

        assert_eq!(summary.groups, 100);
        assert_eq!(summary.median_group_hits, 1);
        assert_eq!(summary.p99_group_hits, 3);
        assert_eq!(summary.p999_group_hits, 40);
        assert_eq!(summary.largest_group_hits, 40);
        assert!((summary.share_with_3_or_more - 0.10).abs() < 1e-12);
        assert!((summary.mean_group_hits - 1.87).abs() < 1e-12);
        assert!((summary.hits_per_fingerprint - 18.7).abs() < 1e-12);
        assert_eq!(summary.groups_by_hits.len(), 41);
    }
}
