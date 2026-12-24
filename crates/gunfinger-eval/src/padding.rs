//! A larger index for scale experiments: the library's records, then the
//! current records of a second library (a larger real library, when one
//! exists), then reversed copies of the library's records (`synthetic`),
//! then exact copies of chosen records (`ExactCopies`), then second records
//! of some of the second library's files (`SecondRecords`, brief 82).
//! The second library is either scanned (`--second-library`) or known from
//! its store alone (`--other-peaks-dir`, less the copies corpus files
//! stand for).
//!
//! The index is built in two passes over the same records in the same
//! order, reading the second library one record at a time and making each
//! copy as it is taken, so it needs little more memory than the index.
//!
//! With a second library, the index of the library and the whole second
//! library may be saved and loaded instead of built (ADR 0014); a run that
//! leaves files out removes them from it.

use std::borrow::Cow;
use std::collections::{BTreeMap, BTreeSet};
use std::fs;
use std::path::{Path, PathBuf};
use std::time::{Duration, Instant};

use gunfinger_core::hash;
use gunfinger_core::index::Index;
use gunfinger_core::index::saved::{self, Provenance, Unusable};
use gunfinger_core::indexing::TrackLength;
use gunfinger_core::library::{Asset, Library};
use gunfinger_core::profile::Profile;
use gunfinger_core::store::{PeakRecord, PeakStore};

use crate::rng::Rng;
use crate::second_records::{SECOND_RECORD_PREFIX, SecondRecords};
use crate::synthetic;

/// What is added to the library's records.
#[derive(Default)]
pub struct Padding {
    /// Reversed copies of every record of the library.
    pub copies: usize,
    pub other: Option<OtherLibrary>,
    /// Where the index of the library and the whole second library is
    /// saved. Used only with a second library and no copies.
    pub saved: Option<SavedIndex>,
    pub exact: Option<ExactCopies>,
    /// A second record of some of the second library's files.
    pub second_records: Option<SecondRecords>,
    /// Another saved index searched in place of today's, or files left
    /// out of whichever index is searched (brief 88).
    pub replay: Option<Replay>,
}

/// A prune re-created in memory (brief 88): the files named are left out
/// of the index searched, and an earlier saved index, read by its own
/// provenance, can take the place of the current one. No store is written.
pub struct Replay {
    pub index: Option<PathBuf>,
    pub left_out: BTreeSet<String>,
}

/// Exact copies of chosen records, as a library holding many files of the
/// same recordings would have: they add postings but no new hash, so they
/// move only the ranking of the posting lists (session 50).
pub struct ExactCopies {
    /// Copies of each chosen record.
    pub count: usize,
    /// The paths of the records copied, as the index names them (the
    /// second library's with their prefix). A record the run leaves out is
    /// not copied.
    pub chosen: BTreeSet<String>,
}

/// The sources of the current records of `store`, printing each record
/// left out.
pub fn current_sources(store: &PeakStore, jobs: usize) -> Result<Vec<Asset>, String> {
    let (assets, problems) = store
        .current_sources(&Profile::CURRENT, jobs)
        .map_err(|error| error.to_string())?;
    for problem in &problems {
        eprintln!("left out: {problem}");
    }
    Ok(assets)
}

/// In the index, copy `i` of a record is named `padding-copy/<i>/<path>`.
const COPY_PREFIX: &str = "padding-copy/";

fn copy_path(copy: usize, path: &str) -> String {
    format!("{COPY_PREFIX}{copy}/{path}")
}

/// The path of the record an exact copy was made from, or of the file a
/// second record belongs to; any other path as it is.
pub fn original_path(path: &str) -> &str {
    if let Some(file) = path.strip_prefix(SECOND_RECORD_PREFIX) {
        return file;
    }
    path.strip_prefix(COPY_PREFIX)
        .and_then(|rest| rest.split_once('/'))
        .map_or(path, |(_, original)| original)
}

/// The saved index of the library and the whole second library (ADR
/// 0014), and whether a run may load it.
pub enum SavedIndex {
    /// Load it when it was built from what the run would index; otherwise
    /// build the index and save it over the file.
    Use(PathBuf),
    /// Build the index and save it over the file.
    Rebuild(PathBuf),
}

impl SavedIndex {
    fn path(&self) -> &Path {
        match self {
            SavedIndex::Use(path) | SavedIndex::Rebuild(path) => path,
        }
    }
}

/// A saved index read as it is, whatever store it was built from.
fn replayed_index(path: &Path) -> Result<Index, String> {
    let unusable = |error: Unusable| format!("cannot load {}: {error}", path.display());
    let provenance = saved::provenance(path).map_err(unusable)?;
    saved::load(path, &provenance).map_err(unusable)
}

/// The harness indexes records of any length; a saved index records this
/// range.
const ANY_LENGTH: TrackLength = TrackLength {
    min: Duration::ZERO,
    max: Duration::from_secs(24 * 3600),
};

/// In the index, the second library's paths start with this, so reports
/// tell its assets from the library's.
pub const OTHER_LIBRARY_PREFIX: &str = "second-library/";

/// Another library and its peak store, as `gunfinger index` wrote it.
pub struct OtherLibrary {
    store: PeakStore,
    /// The assets with a current peak record, in library order.
    assets: Vec<Asset>,
}

impl OtherLibrary {
    pub fn open(root: &Path, peaks_dir: &Path) -> Result<OtherLibrary, String> {
        let library = Library::scan(root)
            .map_err(|error| error.to_string())
            .and_then(crate::harness::nothing_vanished)
            .map_err(|error| {
                format!(
                    "cannot read the second library at {}: {error}",
                    root.display()
                )
            })?;
        let store = PeakStore::open(peaks_dir).map_err(|error| error.to_string())?;
        store
            .check_library(root)
            .map_err(|error| error.to_string())?;
        let profile = Profile::CURRENT;
        let assets: Vec<Asset> = library
            .assets
            .into_iter()
            .filter(|asset| store.has_current(asset, &profile))
            .collect();
        if assets.is_empty() {
            return Err(format!(
                "{} holds no current peak records of {}; run `gunfinger index {} --peaks-dir {}`",
                peaks_dir.display(),
                root.display(),
                root.display(),
                peaks_dir.display()
            ));
        }
        Ok(OtherLibrary { store, assets })
    }

    /// The current records of `store`, without reading its library, less
    /// the files in `without` (paths in the store, unprefixed).
    pub fn from_store(
        store: PeakStore,
        without: &BTreeSet<String>,
    ) -> Result<OtherLibrary, String> {
        let assets = current_sources(&store, crate::available_parallelism())?;
        Ok(OtherLibrary {
            store,
            assets: assets
                .into_iter()
                .filter(|asset| !without.contains(&asset.path))
                .collect(),
        })
    }

    /// A seeded random choice of `count` of its assets, kept in library
    /// order: a smaller real library, for measuring against size.
    pub fn sampled(mut self, count: usize, seed: u64) -> OtherLibrary {
        let mut order: Vec<usize> = (0..self.assets.len()).collect();
        Rng::new(seed).shuffle(&mut order);
        let mut chosen = vec![false; self.assets.len()];
        for &index in order.iter().take(count) {
            chosen[index] = true;
        }
        let mut chosen = chosen.into_iter();
        self.assets.retain(|_| chosen.next().unwrap_or(false));
        self
    }

    pub fn len(&self) -> usize {
        self.assets.len()
    }

    /// Whether the asset the index names `path` (prefixed) is one of this
    /// library's: a copy a corpus file stands for is not.
    pub fn holds(&self, path: &str) -> bool {
        path.strip_prefix(OTHER_LIBRARY_PREFIX)
            .is_some_and(|path| self.assets.iter().any(|asset| asset.path == path))
    }

    /// The record of the asset the index names `path` (prefixed); `None`
    /// when it is not one of this library's.
    pub fn record(&self, path: &str) -> Option<Result<PeakRecord, String>> {
        let path = path.strip_prefix(OTHER_LIBRARY_PREFIX)?;
        let asset = self.assets.iter().find(|asset| asset.path == path)?;
        Some(
            self.store
                .load(asset, &Profile::CURRENT)
                .map_err(|error| error.to_string()),
        )
    }

    /// Its records by the names the index gives them (prefixed), for
    /// many lookups: `record` searches the list for each.
    pub fn lookup(&self) -> Lookup<'_> {
        Lookup {
            store: &self.store,
            by_name: self
                .assets
                .iter()
                .map(|asset| (format!("{OTHER_LIBRARY_PREFIX}{}", asset.path), asset))
                .collect(),
        }
    }

    /// Its files as the index names them, their paths prefixed.
    pub(crate) fn prefixed_assets(&self) -> impl Iterator<Item = Asset> + '_ {
        self.assets.iter().map(|asset| Asset {
            path: format!("{OTHER_LIBRARY_PREFIX}{}", asset.path),
            ..asset.clone()
        })
    }

    /// Its records one at a time, their paths prefixed, leaving out those
    /// whose prefixed path is in `excluded`.
    fn records<'a>(
        &'a self,
        profile: &'a Profile,
        excluded: &'a BTreeSet<String>,
    ) -> impl Iterator<Item = Result<PeakRecord, String>> + 'a {
        self.records_where(profile, move |path| !excluded.contains(path))
    }

    /// Its records whose prefixed path `wanted` accepts, one at a time,
    /// their paths prefixed.
    fn records_where<'a>(
        &'a self,
        profile: &'a Profile,
        wanted: impl Fn(&str) -> bool + 'a,
    ) -> impl Iterator<Item = Result<PeakRecord, String>> + 'a {
        self.assets
            .iter()
            .filter(move |asset| wanted(&format!("{OTHER_LIBRARY_PREFIX}{}", asset.path)))
            .map(move |asset| {
                let mut record = self
                    .store
                    .load(asset, profile)
                    .map_err(|error| error.to_string())?;
                record.header.source.path =
                    format!("{OTHER_LIBRARY_PREFIX}{}", record.header.source.path);
                Ok(record)
            })
    }
}

/// `OtherLibrary::lookup`.
pub struct Lookup<'a> {
    store: &'a PeakStore,
    by_name: BTreeMap<String, &'a Asset>,
}

impl Lookup<'_> {
    /// The record of the asset the index names `name`, its path prefixed;
    /// `None` when it is not one of the other library's.
    pub fn record(&self, name: &str) -> Option<Result<PeakRecord, String>> {
        let asset = self.by_name.get(name)?;
        Some(
            self.store
                .load(asset, &Profile::CURRENT)
                .map(|mut record| {
                    record.header.source.path = name.to_owned();
                    record
                })
                .map_err(|error| error.to_string()),
        )
    }
}

impl Padding {
    /// The second library's assets.
    pub fn other_assets(&self) -> usize {
        self.other.as_ref().map_or(0, OtherLibrary::len)
    }

    /// The index of `records` followed by the padding, leaving out the
    /// files `excluded` names (the library's paths, and the second
    /// library's with their prefix) and their second records: asset `i` is
    /// the `i`-th record not left out.
    ///
    /// With a saved index, a second library and no copies, the index of
    /// every record and the whole second library is loaded, or built and
    /// saved, and the files left out are then removed from it, which gives
    /// the same index (`Index::without_assets`).
    pub fn index(
        &self,
        records: &[PeakRecord],
        profile: &Profile,
        excluded: &BTreeSet<String>,
    ) -> Result<Index, String> {
        let excluded = match &self.second_records {
            Some(second) => Cow::Owned(second.with_second_records(excluded)),
            None => Cow::Borrowed(excluded),
        };
        let replay_left_out = self.replay.as_ref().map(|replay| &replay.left_out);
        let excluded = match replay_left_out {
            Some(left_out) => Cow::Owned(excluded.union(left_out).cloned().collect()),
            None => excluded,
        };
        let excluded = excluded.as_ref();
        if let Some(replay_index) = self
            .replay
            .as_ref()
            .and_then(|replay| replay.index.as_ref())
        {
            if self.copies > 0 || self.exact.is_some() {
                return Err(String::from(
                    "--replay-index searches a saved index; it takes no copies",
                ));
            }
            return Ok(replayed_index(replay_index)?.without_assets(excluded));
        }
        match (&self.saved, &self.other) {
            (Some(saved), Some(second)) if self.copies == 0 && self.exact.is_none() => Ok(self
                .whole_index(saved, second, records, profile)?
                .without_assets(excluded)),
            _ => self.build(records, profile, excluded),
        }
    }

    /// The index of every record and the whole second library: the saved
    /// one when its header names exactly these files, otherwise built and
    /// saved over the file. A file that cannot be written is a warning.
    fn whole_index(
        &self,
        saved: &SavedIndex,
        second: &OtherLibrary,
        records: &[PeakRecord],
        profile: &Profile,
    ) -> Result<Index, String> {
        let path = saved.path();
        let provenance = Provenance {
            profile: profile.id(),
            hash_design: hash::design(),
            track_length: ANY_LENGTH,
            sources: records
                .iter()
                .map(|record| record.header.source.clone())
                .chain(second.prefixed_assets())
                .chain(self.second_records.iter().flat_map(SecondRecords::sources))
                .collect(),
        };
        if let SavedIndex::Use(path) = saved {
            let started = Instant::now();
            match saved::load(path, &provenance) {
                Ok(index) => {
                    eprintln!(
                        "loaded the saved index {} in {:.1} s",
                        path.display(),
                        started.elapsed().as_secs_f64()
                    );
                    saved::remove_unfinished(path);
                    return Ok(index);
                }
                Err(Unusable::Missing) => eprintln!(
                    "building the index; it is saved for the next run in {}",
                    path.display()
                ),
                Err(unusable) => eprintln!(
                    "{unusable}; building the index again and saving it over {}",
                    path.display()
                ),
            }
        }
        let started = Instant::now();
        let index = self.build(records, profile, &BTreeSet::new())?;
        eprintln!(
            "built the index in {:.1} s",
            started.elapsed().as_secs_f64()
        );
        let started = Instant::now();
        // The atomic write needs room for a second copy, including its source table.
        let required = index.size_bytes() as u64 + (128 << 20);
        if let Err(error) = crate::storage::require(path, required) {
            eprintln!("skipping the saved index: {error}");
            return Ok(index);
        }
        let written = path
            .parent()
            .map_or(Ok(()), fs::create_dir_all)
            .and_then(|()| saved::save(path, &provenance, &index));
        match written {
            Ok(()) => eprintln!(
                "saved the index to {} in {:.1} s",
                path.display(),
                started.elapsed().as_secs_f64()
            ),
            Err(error) => eprintln!(
                "could not save the index to {} ({error}); the next run builds it again",
                path.display()
            ),
        }
        Ok(index)
    }

    fn build(
        &self,
        records: &[PeakRecord],
        profile: &Profile,
        excluded: &BTreeSet<String>,
    ) -> Result<Index, String> {
        let indexed: Vec<&PeakRecord> = records
            .iter()
            .filter(|record| !excluded.contains(&record.header.source.path))
            .collect();
        let mut counting = Index::counting();
        for record in &indexed {
            counting.count(record).map_err(|error| error.to_string())?;
        }
        if let Some(second) = &self.other {
            for record in second.records(profile, excluded) {
                counting
                    .count(&record?)
                    .map_err(|error| error.to_string())?;
            }
        }
        for copy in synthetic::copies(&indexed, self.copies, profile) {
            counting.count(&copy).map_err(|error| error.to_string())?;
        }
        for copy in self.exact_copies(&indexed, profile, excluded) {
            counting.count(&copy?).map_err(|error| error.to_string())?;
        }
        for record in self.indexed_second_records(excluded) {
            counting.count(record).map_err(|error| error.to_string())?;
        }
        let mut filling = counting.into_filling();
        for record in &indexed {
            filling.fill(record).map_err(|error| error.to_string())?;
        }
        if let Some(second) = &self.other {
            for record in second.records(profile, excluded) {
                filling.fill(&record?).map_err(|error| error.to_string())?;
            }
        }
        for copy in synthetic::copies(&indexed, self.copies, profile) {
            filling.fill(&copy).map_err(|error| error.to_string())?;
        }
        for copy in self.exact_copies(&indexed, profile, excluded) {
            filling.fill(&copy?).map_err(|error| error.to_string())?;
        }
        for record in self.indexed_second_records(excluded) {
            filling.fill(record).map_err(|error| error.to_string())?;
        }
        filling.finish().map_err(|error| error.to_string())
    }

    /// The second records the index holds.
    fn indexed_second_records<'a>(
        &'a self,
        excluded: &'a BTreeSet<String>,
    ) -> impl Iterator<Item = &'a PeakRecord> + 'a {
        self.second_records
            .iter()
            .flat_map(SecondRecords::records)
            .filter(move |record| !excluded.contains(&record.header.source.path))
    }

    /// The exact copies of the chosen records the index holds, each
    /// record's copies together: the library's records first, then the
    /// second library's, read from its store one at a time.
    fn exact_copies<'a>(
        &'a self,
        indexed: &'a [&'a PeakRecord],
        profile: &'a Profile,
        excluded: &'a BTreeSet<String>,
    ) -> impl Iterator<Item = Result<PeakRecord, String>> + 'a {
        let (count, chosen) = match &self.exact {
            Some(exact) => (exact.count, Some(&exact.chosen)),
            None => (0, None),
        };
        let is_chosen = move |path: &str| chosen.is_some_and(|chosen| chosen.contains(path));
        let library = indexed
            .iter()
            .filter(move |record| is_chosen(&record.header.source.path))
            .map(|&record| Ok(record.clone()));
        let second = self.other.iter().flat_map(move |second| {
            second.records_where(profile, move |path| {
                is_chosen(path) && !excluded.contains(path)
            })
        });
        library.chain(second).flat_map(move |record| {
            (1..=count).map(move |copy| {
                let mut record = record.clone()?;
                record.header.source.path = copy_path(copy, &record.header.source.path);
                Ok(record)
            })
        })
    }
}

#[cfg(test)]
mod tests {
    use std::fs;

    use gunfinger_core::index::AssetId;
    use gunfinger_core::peaks::Peak;
    use gunfinger_core::store::RecordHeader;

    use super::*;

    fn record(asset: Asset, bins: &[f32]) -> PeakRecord {
        PeakRecord {
            header: RecordHeader {
                profile: Profile::CURRENT.id(),
                source: asset,
                duration_seconds: 10.0,
            },
            peaks: bins
                .iter()
                .enumerate()
                .map(|(frame, &bin)| Peak {
                    frame: 10.0 * frame as f64,
                    bin,
                    magnitude: 10.0,
                })
                .collect(),
        }
    }

    #[test]
    fn the_second_library_follows_the_library_and_precedes_the_copies() {
        let dir = std::env::temp_dir().join(format!("gunfinger-padding-{}", std::process::id()));
        let root = dir.join("second");
        fs::create_dir_all(&root).unwrap();
        fs::write(root.join("b.mp3"), b"not decoded here").unwrap();
        let store = PeakStore::open(&dir.join("peaks")).unwrap();
        let scanned = Library::scan(&root).unwrap();
        store
            .save(&record(scanned.assets[0].clone(), &[100.0, 120.0, 90.0]))
            .unwrap();
        store.claim_library(&root).unwrap();
        let mut first = scanned.assets[0].clone();
        first.path = String::from("a.mp3");

        let padding = Padding {
            copies: 1,
            other: Some(OtherLibrary::open(&root, &dir.join("peaks")).unwrap()),
            saved: None,
            exact: None,
            second_records: None,
            replay: None,
        };
        let index = padding
            .index(
                &[record(first, &[200.0, 220.0, 190.0])],
                &Profile::CURRENT,
                &BTreeSet::new(),
            )
            .unwrap();
        fs::remove_dir_all(&dir).unwrap();

        let paths: Vec<&str> = (0..3)
            .map(|asset| index.asset(AssetId(asset)).path.as_str())
            .collect();
        assert_eq!(
            paths,
            ["a.mp3", "second-library/b.mp3", "synthetic/000/a.mp3"]
        );
        assert_eq!(padding.other_assets(), 1);
    }

    /// A second library of `files` (name, peak bins) with their records,
    /// in a fresh folder under the system's temporary folder.
    fn other_library(dir: &Path, files: &[(&str, &[f32])]) -> OtherLibrary {
        let root = dir.join("second");
        fs::create_dir_all(&root).unwrap();
        for (name, _) in files {
            // Written once, so that every call sees the same files.
            if !root.join(name).exists() {
                fs::write(root.join(name), b"not decoded here").unwrap();
            }
        }
        let store = PeakStore::open(&dir.join("peaks")).unwrap();
        for asset in Library::scan(&root).unwrap().assets {
            let (_, bins) = files.iter().find(|(name, _)| *name == asset.path).unwrap();
            store.save(&record(asset, bins)).unwrap();
        }
        store.claim_library(&root).unwrap();
        OtherLibrary::open(&root, &dir.join("peaks")).unwrap()
    }

    fn corpus() -> Vec<PeakRecord> {
        ["a.mp3", "d.mp3"]
            .iter()
            .zip([[200.0, 220.0, 190.0], [100.0, 120.0, 90.0]])
            .map(|(path, bins)| {
                let asset = Asset {
                    path: (*path).to_owned(),
                    size: 1,
                    modified: gunfinger_core::library::Timestamp {
                        seconds: 1,
                        nanos: 0,
                    },
                };
                record(asset, &bins)
            })
            .collect()
    }

    fn same_index(a: &Index, b: &Index) -> bool {
        a.assets() == b.assets() && a.posting_lists().eq(b.posting_lists())
    }

    fn excluded(paths: &[&str]) -> BTreeSet<String> {
        paths.iter().map(|path| (*path).to_owned()).collect()
    }

    /// The second records in a store at `dir/second-records`: a record of
    /// each named file with these bins.
    fn second_records(dir: &Path, other: &OtherLibrary, files: &[(&str, &[f32])]) -> SecondRecords {
        let store = PeakStore::open(&dir.join("second-records")).unwrap();
        for (path, bins) in files {
            let asset = Asset {
                path: (*path).to_owned(),
                size: 1,
                modified: gunfinger_core::library::Timestamp {
                    seconds: 1,
                    nanos: 0,
                },
            };
            store.save(&record(asset, bins)).unwrap();
        }
        SecondRecords::load(&dir.join("second-records"), other).unwrap()
    }

    #[test]
    fn second_records_follow_every_record_and_leave_with_their_file() {
        let dir = std::env::temp_dir().join(format!("gunfinger-second-{}", std::process::id()));
        let files: &[(&str, &[f32])] = &[
            ("b.mp3", &[100.0, 120.0, 90.0]),
            ("c.mp3", &[150.0, 130.0, 160.0]),
        ];
        let repaired: &[(&str, &[f32])] = &[("b.mp3", &[300.0, 320.0, 290.0])];
        let padding = |saved: Option<SavedIndex>| {
            let other = other_library(&dir, files);
            Padding {
                second_records: Some(second_records(&dir, &other, repaired)),
                other: Some(other),
                saved,
                ..Padding::default()
            }
        };
        let built = padding(None);
        let saved = padding(Some(SavedIndex::Use(
            dir.join("indexes")
                .join("library-peaks-second-records.index"),
        )));
        let records = corpus();
        let profile = Profile::CURRENT;

        let whole = built.index(&records, &profile, &excluded(&[])).unwrap();
        let paths: Vec<&str> = whole
            .assets()
            .iter()
            .map(|asset| asset.path.as_str())
            .collect();
        assert_eq!(
            paths,
            [
                "a.mp3",
                "d.mp3",
                "second-library/b.mp3",
                "second-library/c.mp3",
                "second-record/second-library/b.mp3"
            ]
        );
        for left_out in [excluded(&[]), excluded(&["second-library/b.mp3"])] {
            let expected = built.index(&records, &profile, &left_out).unwrap();
            // The first call builds the whole index and saves it; the
            // second loads the saved file.
            assert!(same_index(
                &saved.index(&records, &profile, &left_out).unwrap(),
                &expected
            ));
            assert!(
                dir.join("indexes")
                    .join("library-peaks-second-records.index")
                    .exists()
            );
            assert!(same_index(
                &saved.index(&records, &profile, &left_out).unwrap(),
                &expected
            ));
        }
        let without_b = built
            .index(&records, &profile, &excluded(&["second-library/b.mp3"]))
            .unwrap();
        assert!(
            without_b
                .assets()
                .iter()
                .all(|asset| !asset.path.ends_with("b.mp3")),
            "leaving the file out leaves out both its records"
        );
        fs::remove_dir_all(&dir).unwrap();
    }

    #[test]
    fn a_second_record_of_a_file_outside_the_other_library_is_refused() {
        let dir = std::env::temp_dir().join(format!("gunfinger-second-out-{}", std::process::id()));
        let other = other_library(&dir, &[("b.mp3", &[100.0, 120.0, 90.0])]);
        let store = PeakStore::open(&dir.join("second-records")).unwrap();
        let asset = Asset {
            path: String::from("elsewhere.mp3"),
            size: 1,
            modified: gunfinger_core::library::Timestamp {
                seconds: 1,
                nanos: 0,
            },
        };
        store.save(&record(asset, &[100.0, 120.0, 90.0])).unwrap();
        let loaded = SecondRecords::load(&dir.join("second-records"), &other);
        fs::remove_dir_all(&dir).unwrap();
        assert!(loaded.is_err());
    }

    #[test]
    fn exact_copies_follow_every_record_of_the_chosen_files_the_index_holds() {
        let dir = std::env::temp_dir().join(format!("gunfinger-exact-{}", std::process::id()));
        let files: &[(&str, &[f32])] = &[
            ("b.mp3", &[100.0, 120.0, 90.0]),
            ("c.mp3", &[150.0, 130.0, 160.0]),
        ];
        let padding = Padding {
            other: Some(other_library(&dir, files)),
            exact: Some(ExactCopies {
                count: 2,
                chosen: excluded(&["a.mp3", "d.mp3", "second-library/c.mp3"]),
            }),
            ..Padding::default()
        };

        let index = padding
            .index(&corpus(), &Profile::CURRENT, &excluded(&["d.mp3"]))
            .unwrap();
        fs::remove_dir_all(&dir).unwrap();

        let paths: Vec<&str> = index
            .assets()
            .iter()
            .map(|asset| asset.path.as_str())
            .collect();
        assert_eq!(
            paths,
            [
                "a.mp3",
                "second-library/b.mp3",
                "second-library/c.mp3",
                "padding-copy/1/a.mp3",
                "padding-copy/2/a.mp3",
                "padding-copy/1/second-library/c.mp3",
                "padding-copy/2/second-library/c.mp3",
            ]
        );
        let postings_of = |asset: u32| {
            index
                .posting_lists()
                .map(|list| {
                    list.iter()
                        .filter(|posting| posting.asset() == AssetId(asset))
                        .count()
                })
                .collect::<Vec<usize>>()
        };
        assert_eq!(postings_of(0), postings_of(3));
        assert_eq!(postings_of(2), postings_of(6));
        assert_eq!(
            original_path("padding-copy/2/second-library/c.mp3"),
            "second-library/c.mp3"
        );
        assert_eq!(
            original_path("second-library/c.mp3"),
            "second-library/c.mp3"
        );
    }

    #[test]
    fn the_saved_index_gives_the_built_index_also_with_files_left_out() {
        let dir = std::env::temp_dir().join(format!("gunfinger-saved-{}", std::process::id()));
        let files: &[(&str, &[f32])] = &[
            ("b.mp3", &[100.0, 120.0, 90.0]),
            ("c.mp3", &[150.0, 130.0, 160.0]),
        ];
        let built = Padding {
            other: Some(other_library(&dir, files)),
            ..Padding::default()
        };
        let file = dir.join("indexes").join("library-peaks.index");
        let saved = Padding {
            other: Some(other_library(&dir, files)),
            saved: Some(SavedIndex::Use(file.clone())),
            ..Padding::default()
        };
        let records = corpus();
        let profile = Profile::CURRENT;

        for left_out in [
            excluded(&[]),
            excluded(&["a.mp3", "second-library/b.mp3"]),
            excluded(&["d.mp3", "second-library/c.mp3", "not-indexed.mp3"]),
        ] {
            let expected = built.index(&records, &profile, &left_out).unwrap();
            let first = saved.index(&records, &profile, &left_out).unwrap();
            let written = fs::read(&file).unwrap();
            let second = saved.index(&records, &profile, &left_out).unwrap();
            assert!(same_index(&first, &expected), "{left_out:?}");
            assert!(same_index(&second, &expected), "{left_out:?}");
            assert_eq!(fs::read(&file).unwrap(), written);
        }
        // The file holds the whole index, whatever the runs left out.
        let whole = saved.index(&records, &profile, &excluded(&[])).unwrap();
        assert_eq!(whole.assets().len(), 4);
        fs::remove_dir_all(&dir).unwrap();
    }

    #[test]
    fn a_replayed_index_is_a_saved_index_read_as_it_is_less_the_files_left_out() {
        let dir = std::env::temp_dir().join(format!("gunfinger-replay-{}", std::process::id()));
        let files: &[(&str, &[f32])] = &[
            ("b.mp3", &[100.0, 120.0, 90.0]),
            ("c.mp3", &[150.0, 130.0, 160.0]),
        ];
        let file = dir.join("indexes").join("library-peaks.index");
        let saved = Padding {
            other: Some(other_library(&dir, files)),
            saved: Some(SavedIndex::Use(file.clone())),
            ..Padding::default()
        };
        let records = corpus();
        let profile = Profile::CURRENT;
        let whole = saved.index(&records, &profile, &excluded(&[])).unwrap();
        let written = fs::read(&file).unwrap();

        // The saved index's own provenance: it need not name the current records.
        let current_records = vec![records[0].clone()];
        let replayed = Padding {
            other: Some(other_library(&dir, files)),
            replay: Some(Replay {
                index: Some(file.clone()),
                left_out: excluded(&["second-library/b.mp3"]),
            }),
            ..Padding::default()
        };
        let index = replayed
            .index(&current_records, &profile, &excluded(&["d.mp3"]))
            .unwrap();
        let expected = whole.without_assets(&excluded(&["second-library/b.mp3", "d.mp3"]));
        assert!(same_index(&index, &expected));
        assert_eq!(
            fs::read(&file).unwrap(),
            written,
            "the saved index is only read"
        );
        fs::remove_dir_all(&dir).unwrap();
    }

    #[test]
    fn files_left_out_of_a_replay_are_left_out_of_a_built_index_too() {
        let records = corpus();
        let profile = Profile::CURRENT;
        let built = Padding::default()
            .index(&records, &profile, &excluded(&["d.mp3"]))
            .unwrap();
        let replayed = Padding {
            replay: Some(Replay {
                index: None,
                left_out: excluded(&["d.mp3"]),
            }),
            ..Padding::default()
        }
        .index(&records, &profile, &excluded(&[]))
        .unwrap();
        assert!(same_index(&replayed, &built));
    }

    #[test]
    fn a_replayed_index_takes_no_copies() {
        let replayed = Padding {
            copies: 1,
            replay: Some(Replay {
                index: Some(PathBuf::from("not-read.index")),
                left_out: BTreeSet::new(),
            }),
            ..Padding::default()
        };
        let refused = replayed
            .index(&corpus(), &Profile::CURRENT, &excluded(&[]))
            .err()
            .expect("--replay-index takes no copies");
        assert!(refused.contains("--replay-index"), "{refused}");
    }

    #[test]
    fn a_damaged_or_stale_saved_index_is_built_again_and_replaced() {
        let dir = std::env::temp_dir().join(format!("gunfinger-stale-{}", std::process::id()));
        let file = dir.join("indexes").join("library-peaks.index");
        let records = corpus();
        let profile = Profile::CURRENT;
        let left_out = excluded(&["a.mp3"]);
        let files: &[(&str, &[f32])] = &[("b.mp3", &[100.0, 120.0, 90.0])];
        let saved = |files: &[(&str, &[f32])]| Padding {
            other: Some(other_library(&dir, files)),
            saved: Some(SavedIndex::Use(file.clone())),
            ..Padding::default()
        };
        let built = |files: &[(&str, &[f32])]| Padding {
            other: Some(other_library(&dir, files)),
            ..Padding::default()
        };
        saved(files).index(&records, &profile, &left_out).unwrap();
        let whole = fs::read(&file).unwrap();

        // Damaged: the last byte of the digest changed.
        let mut damaged = whole.clone();
        *damaged.last_mut().unwrap() ^= 1;
        fs::write(&file, &damaged).unwrap();
        let index = saved(files).index(&records, &profile, &left_out).unwrap();
        assert!(same_index(
            &index,
            &built(files).index(&records, &profile, &left_out).unwrap()
        ));
        assert_eq!(fs::read(&file).unwrap(), whole);

        // Truncated.
        fs::write(&file, &whole[..whole.len() / 2]).unwrap();
        saved(files).index(&records, &profile, &left_out).unwrap();
        assert_eq!(fs::read(&file).unwrap(), whole);

        // Stale: the second library's store gained a record.
        let grown: &[(&str, &[f32])] = &[
            ("b.mp3", &[100.0, 120.0, 90.0]),
            ("e.mp3", &[170.0, 140.0, 180.0]),
        ];
        let index = saved(grown).index(&records, &profile, &left_out).unwrap();
        assert!(same_index(
            &index,
            &built(grown).index(&records, &profile, &left_out).unwrap()
        ));
        assert_eq!(index.assets().len(), 3);
        assert_ne!(fs::read(&file).unwrap(), whole);

        // Stale: a corpus record changed (its modification time).
        let mut changed = corpus();
        changed[1].header.source.modified.seconds = 2;
        let before = fs::read(&file).unwrap();
        saved(grown).index(&changed, &profile, &left_out).unwrap();
        assert_ne!(fs::read(&file).unwrap(), before);
        fs::remove_dir_all(&dir).unwrap();
    }
}
