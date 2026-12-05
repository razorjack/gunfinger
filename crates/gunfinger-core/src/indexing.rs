//! Extracting the peaks of every library asset into the peak store.

use std::collections::BTreeSet;
use std::fmt;
use std::path::Path;
use std::sync::mpsc;
use std::thread;
use std::time::Duration;

use crate::decode::{Decoder, Excerpt};
use crate::engine::Engine;
use crate::index::{HashedRecord, Index, IndexError};
use crate::library::{Asset, Library};
use crate::parallel::map_in_order;
use crate::profile::Profile;
use crate::store::{
    PeakRecord, PeakStore, RecordHeader, SkipNote, SkipReason, StoreError, TagNote, fnv1a,
};
use crate::timecode::format_timecode;

/// A declared length decides on its own only when it is this far outside
/// the range, so that a bitrate estimate a little off cannot reject a
/// track; nearer a limit, the decoded length decides.
const DECLARED_LENGTH_MARGIN: f64 = 1.1;
/// Records an index build hashes at once: about 7 MB of hashes for tracks
/// of six minutes. Larger batches are no faster and raise peak memory
/// (experiment 0106).
const HASHED_AT_ONCE: usize = 32;

/// What indexing did with one asset.
#[derive(Debug)]
pub enum Outcome {
    Extracted {
        peaks: usize,
    },
    UpToDate,
    /// Up to date, and its tags, which the store lacked, were read from the
    /// file's header.
    Tagged,
    /// Not a track: `TooShort` or `TooLong` for the track length range.
    Rejected(SkipReason),
    Failed {
        reason: String,
    },
    /// Passed over because an earlier run failed on or rejected this exact
    /// file.
    Remembered(SkipReason),
}

/// The lengths of library files that count as tracks. Shorter files are
/// samples and loops; longer ones are mixes and album rips.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct TrackLength {
    pub min: Duration,
    pub max: Duration,
}

impl fmt::Display for TrackLength {
    fn fmt(&self, f: &mut fmt::Formatter) -> fmt::Result {
        if self.min.is_zero() {
            write!(f, "up to {}", format_timecode(self.max))
        } else {
            write!(
                f,
                "{} to {}",
                format_timecode(self.min),
                format_timecode(self.max)
            )
        }
    }
}

impl TrackLength {
    pub fn admits(&self, length: Duration) -> bool {
        self.rejects(length).is_none()
    }

    /// Why a file of this length is not a track, if it is not.
    pub fn rejects(&self, length: Duration) -> Option<SkipReason> {
        self.rejects_beyond(length, 1.0)
    }

    /// As `rejects`, for a length that may be off by up to `factor`.
    fn rejects_beyond(&self, length: Duration, factor: f64) -> Option<SkipReason> {
        if length.mul_f64(factor) < self.min {
            Some(SkipReason::TooShort { limit: self.min })
        } else if length > self.max.mul_f64(factor) {
            Some(SkipReason::TooLong { limit: self.max })
        } else {
            None
        }
    }

    /// The length of a peak record outside the range, if it is. Records
    /// indexed under a wider range stay in the store, so widening it again
    /// needs no decoding.
    fn leaves_out(&self, header: &RecordHeader) -> Option<Duration> {
        Duration::try_from_secs_f64(header.duration_seconds)
            .ok()
            .filter(|&length| !self.admits(length))
    }
}

pub struct IndexingOptions {
    pub jobs: usize,
    pub length: TrackLength,
    /// Try files again that earlier runs failed on or rejected.
    pub retry_skipped: bool,
    /// FFmpeg and FFprobe, with the time they may stay silent. A file whose
    /// decode stalls fails for this run only: a share that hangs often
    /// answers again later, so it is not remembered as damaged.
    pub decoder: Decoder,
}

/// Brings the store up to date with the library, one asset per worker
/// thread. `report` is called from the workers as each asset finishes.
/// Returns the outcomes in library order.
pub fn index_library(
    library: &Library,
    store: &PeakStore,
    profile: &Profile,
    options: &IndexingOptions,
    report: impl Fn(&Asset, &Outcome) + Sync,
) -> Vec<Outcome> {
    index_library_for(library, store, &Engine::Ladder(*profile), options, report)
}

/// `index_library` for either engine: the store is brought up to date with
/// the records of `engine`'s front end (ADR 0026). A store holds one
/// engine's records.
pub fn index_library_for(
    library: &Library,
    store: &PeakStore,
    engine: &Engine,
    options: &IndexingOptions,
    report: impl Fn(&Asset, &Outcome) + Sync,
) -> Vec<Outcome> {
    map_in_order(&library.assets, options.jobs, |asset| {
        let outcome = index_asset(library, asset, store, engine, options);
        report(asset, &outcome);
        outcome
    })
}

fn index_asset(
    library: &Library,
    asset: &Asset,
    store: &PeakStore,
    engine: &Engine,
    options: &IndexingOptions,
) -> Outcome {
    let path = library.absolute_path(asset);
    let profile_id = engine.record_profile();
    if store.has_current_under(asset, &profile_id) {
        if let Err(error) = store.forget_skip(&asset.path) {
            return Outcome::Failed {
                reason: error.to_string(),
            };
        }
        return match store.tags(asset) {
            Some(_) => Outcome::UpToDate,
            None => tag(store, asset, &path, &options.decoder),
        };
    }
    let length = options.length;
    if !options.retry_skipped
        && let Some(note) = store.skip_note(asset)
    {
        let still_applies = match note.reason {
            SkipReason::Failed(_) => true,
            // A widened range may admit the file now.
            SkipReason::TooLong { limit } => length.max <= limit,
            SkipReason::TooShort { limit } => length.min >= limit,
        };
        if still_applies {
            return Outcome::Remembered(note.reason);
        }
    }
    let probe = match options.decoder.probe(&path) {
        Ok(probe) => probe,
        Err(error) => {
            return Outcome::Failed {
                reason: error.to_string(),
            };
        }
    };
    // A set in a folder of tracks is rejected from its header alone.
    if let Some(reason) = probe
        .as_ref()
        .and_then(|probe| probe.length)
        .and_then(|declared| length.rejects_beyond(declared, DECLARED_LENGTH_MARGIN))
    {
        return remember_rejection(store, asset, reason);
    }
    // Decoding stops just past the limit, so a mix whose header declares no
    // length costs little more than a long track.
    let excerpt = Excerpt {
        start: None,
        duration: Some(length.max + Duration::from_secs(1)),
    };
    let audio = match options.decoder.decode(&path, engine.sample_rate(), excerpt) {
        Ok(audio) => audio,
        Err(error) => {
            let reason = error.to_string();
            // A file that vanished or changed during the run, or a network
            // share that went away or hung, is not a damaged file.
            if error.is_about_the_file()
                && asset.matches_file(&path)
                && let Err(error) = remember(store, asset, SkipReason::Failed(reason.clone()))
            {
                return Outcome::Failed {
                    reason: format!("{reason}; cannot invalidate the earlier record: {error}"),
                };
            }
            return Outcome::Failed { reason };
        }
    };
    if let Some(reason) = length.rejects(audio.duration()) {
        return remember_rejection(store, asset, reason);
    }
    let record = PeakRecord {
        header: RecordHeader {
            profile: profile_id,
            source: asset.clone(),
            duration_seconds: audio.duration().as_secs_f64(),
        },
        peaks: engine.peaks(&audio.samples),
    };
    if let Err(error) = store.save(&record) {
        return Outcome::Failed {
            reason: error.to_string(),
        };
    }
    // Without tags the record still serves; the next run reads them.
    if let Some(probe) = probe {
        let _ = store.save_tags(&TagNote {
            source: asset.clone(),
            tags: probe.tags,
        });
    }
    Outcome::Extracted {
        peaks: record.peaks.len(),
    }
}

/// Stores the tags of an up-to-date asset, reading only its header. A file
/// without tags gets an empty note, so it is not read again; one whose
/// header cannot be read now is read on the next run.
fn tag(store: &PeakStore, asset: &Asset, path: &Path, decoder: &Decoder) -> Outcome {
    let Ok(Some(probe)) = decoder.probe(path) else {
        return Outcome::UpToDate;
    };
    let saved = store.save_tags(&TagNote {
        source: asset.clone(),
        tags: probe.tags,
    });
    match saved {
        Ok(()) => Outcome::Tagged,
        Err(_) => Outcome::UpToDate,
    }
}

fn remember_rejection(store: &PeakStore, asset: &Asset, reason: SkipReason) -> Outcome {
    match remember(store, asset, reason.clone()) {
        Ok(()) => Outcome::Rejected(reason),
        Err(error) => Outcome::Failed {
            reason: error.to_string(),
        },
    }
}

fn remember(store: &PeakStore, asset: &Asset, reason: SkipReason) -> Result<(), StoreError> {
    store.save_skip(&SkipNote {
        source: asset.clone(),
        reason,
    })
}

/// The current peak records of the library's assets, in library order,
/// leaving out the paths in `excluded`. Assets without a current record are
/// returned as errors rather than failing the whole load.
pub fn load_records(
    library: &Library,
    store: &PeakStore,
    profile: &Profile,
    excluded: &BTreeSet<String>,
) -> (Vec<PeakRecord>, Vec<StoreError>) {
    load_records_under(library, store, &profile.id(), excluded)
}

/// `load_records`, for the profile with this identifier: either engine's.
pub fn load_records_under(
    library: &Library,
    store: &PeakStore,
    profile_id: &str,
    excluded: &BTreeSet<String>,
) -> (Vec<PeakRecord>, Vec<StoreError>) {
    let mut records = Vec::new();
    let mut problems = Vec::new();
    for asset in &library.assets {
        if excluded.contains(&asset.path) {
            continue;
        }
        match store.load_under(asset, profile_id) {
            Ok(record) => records.push(record),
            Err(problem) => problems.push(problem),
        }
    }
    (records, problems)
}

/// An index built from the peak store.
pub struct BuiltIndex {
    pub index: Index,
    /// The library revision of the assets indexed.
    pub revision: String,
    /// Assets left out because they have no current peak record.
    pub problems: Vec<StoreError>,
    /// Assets left out because their length is outside the track length
    /// range, with that length.
    pub outside: Vec<(String, Duration)>,
    /// The files indexed, in the order of their asset ids.
    pub sources: Vec<Asset>,
}

/// What an index built now would hold, from the headers of the peak
/// records alone.
pub struct IndexPlan {
    /// The files to index, in the order of their asset ids.
    pub sources: Vec<Asset>,
    /// Assets left out because they have no current peak record.
    pub problems: Vec<StoreError>,
    /// Assets left out because their length is outside the track length
    /// range, with that length.
    pub outside: Vec<(String, Duration)>,
}

/// The files of `assets` (a library's, or a store's own `current_sources`)
/// with a current peak record within `length`, leaving out the paths in
/// `excluded`, reading only the records' headers, on `jobs` threads.
pub fn plan_index(
    assets: &[Asset],
    store: &PeakStore,
    profile: &Profile,
    excluded: &BTreeSet<String>,
    length: TrackLength,
    jobs: usize,
) -> IndexPlan {
    let mut sources = Vec::new();
    let mut problems = Vec::new();
    let mut outside = Vec::new();
    let wanted: Vec<&Asset> = assets
        .iter()
        .filter(|asset| !excluded.contains(&asset.path))
        .collect();
    let headers = map_in_order(&wanted, jobs, |asset| store.load_header(asset, profile));
    for (asset, header) in wanted.into_iter().zip(headers) {
        match header {
            Ok(header) => match length.leaves_out(&header) {
                Some(duration) => outside.push((asset.path.clone(), duration)),
                None => sources.push(asset.clone()),
            },
            Err(problem) => problems.push(problem),
        }
    }
    IndexPlan {
        sources,
        problems,
        outside,
    }
}

/// The index of the current peak records of `assets` within `length`,
/// leaving out the paths in `excluded` (see `plan_index`).
pub fn build_index(
    assets: &[Asset],
    store: &PeakStore,
    profile: &Profile,
    excluded: &BTreeSet<String>,
    length: TrackLength,
    jobs: usize,
) -> Result<BuiltIndex, IndexError> {
    build_planned(
        plan_index(assets, store, profile, excluded, length, jobs),
        store,
        profile,
        jobs,
    )
}

/// The index of a plan's files. It is built in two passes that read the
/// records from the store (`Index::counting`), hashing them on `jobs`
/// threads a batch at a time, so it needs little more memory than the
/// index itself. A record whose peaks cannot be read is left out and
/// returned among the problems rather than failing the build.
pub fn build_planned(
    plan: IndexPlan,
    store: &PeakStore,
    profile: &Profile,
    jobs: usize,
) -> Result<BuiltIndex, IndexError> {
    let IndexPlan {
        sources,
        mut problems,
        outside,
    } = plan;
    let mut counting = Index::counting();
    let mut indexed = Vec::new();
    let hash_to_count = |asset: &Asset| {
        store
            .load(asset, profile)
            .map(|record| HashedRecord::new(&record))
    };
    hashed_in_batches(&sources, jobs, hash_to_count, |batch, hashed| {
        for (asset, hashed) in batch.iter().zip(hashed) {
            match hashed {
                Ok(hashed) => {
                    // As in `Counting::count`, a full index comes first.
                    counting.room()?;
                    counting.count_hashed(&hashed?)?;
                    indexed.push(asset.clone());
                }
                Err(problem) => problems.push(problem),
            }
        }
        Ok(())
    })?;
    let mut filling = counting.into_filling();
    let hash_to_fill = |asset: &Asset| {
        let record = store
            .load(asset, profile)
            .map_err(|_| IndexError::Changed)?;
        HashedRecord::new(&record)
    };
    hashed_in_batches(&indexed, jobs, hash_to_fill, |_, hashed| {
        for hashed in hashed {
            filling.fill_hashed(&hashed?)?;
        }
        Ok(())
    })?;
    Ok(BuiltIndex {
        index: filling.finish()?,
        revision: library_revision(&indexed),
        problems,
        outside,
        sources: indexed,
    })
}

/// Hashes `assets` in order, `HASHED_AT_ONCE` at a time on `jobs` threads,
/// handing each batch to `take` while the next one is hashed.
fn hashed_in_batches<T: Send>(
    assets: &[Asset],
    jobs: usize,
    hash: impl Fn(&Asset) -> T + Sync,
    mut take: impl FnMut(&[Asset], Vec<T>) -> Result<(), IndexError>,
) -> Result<(), IndexError> {
    thread::scope(|scope| {
        let (sender, batches) = mpsc::sync_channel(0);
        let hash = &hash;
        scope.spawn(move || {
            for batch in assets.chunks(HASHED_AT_ONCE) {
                // The channel closes when `take` fails.
                if sender
                    .send((batch, map_in_order(batch, jobs, hash)))
                    .is_err()
                {
                    break;
                }
            }
        });
        for (batch, hashed) in batches {
            take(batch, hashed)?;
        }
        Ok(())
    })
}

/// The assets an index built now would hold, reading only the headers of
/// their peak records: `library_revision` of these is the revision
/// `build_index` would give, unless a record's peaks turn out unreadable.
pub fn indexable_assets<'a>(
    assets: &'a [Asset],
    store: &'a PeakStore,
    profile: &'a Profile,
    excluded: &'a BTreeSet<String>,
    length: TrackLength,
) -> impl Iterator<Item = &'a Asset> {
    assets.iter().filter(move |asset| {
        !excluded.contains(&asset.path)
            && store
                .current_header(asset, profile)
                .is_some_and(|header| length.leaves_out(&header).is_none())
    })
}

/// A digest of the files an index is made from: each asset's path, size and
/// modification time, in library order. Indexes of the same revision built
/// under the same profile and hash design hold the same postings.
pub fn library_revision<'a>(assets: impl IntoIterator<Item = &'a Asset>) -> String {
    let mut bytes = Vec::new();
    for asset in assets {
        bytes.extend(asset.path.as_bytes());
        bytes.push(0);
        bytes.extend(asset.size.to_le_bytes());
        bytes.extend(asset.modified.seconds.to_le_bytes());
        bytes.extend(asset.modified.nanos.to_le_bytes());
    }
    format!("{:016x}", fnv1a(&bytes))
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::hash::{HASH_BITS, PairHash};
    use crate::library::Timestamp;
    use crate::peaks::Peak;
    use std::fs;
    use std::path::PathBuf;

    const LENGTH: TrackLength = TrackLength {
        min: Duration::from_secs(90),
        max: Duration::from_secs(900),
    };

    fn numbered(number: usize) -> Asset {
        Asset {
            path: format!("{number:03}.mp3"),
            size: 1000,
            modified: Timestamp {
                seconds: 1,
                nanos: 0,
            },
        }
    }

    /// A store with a record for each of `count` numbered files but
    /// `missing`, whose peaks shift from record to record so that most
    /// hashes hold postings of many assets; record `long` ends past the
    /// frames a posting can address.
    fn numbered_store(
        test: &str,
        count: usize,
        missing: usize,
        long: usize,
    ) -> (PathBuf, PeakStore, Vec<Asset>) {
        let dir = std::env::temp_dir().join(format!("gunfinger-{test}-{}", std::process::id()));
        let store = PeakStore::open(&dir).unwrap();
        let sources: Vec<Asset> = (0..count).map(numbered).collect();
        for (number, source) in sources.iter().enumerate().filter(|(n, _)| *n != missing) {
            let mut peaks: Vec<Peak> = (0..60)
                .map(|step| Peak {
                    frame: (step * 7 + number % 5) as f64,
                    bin: 20.0 + ((step * 13 + number) % 90) as f32,
                    magnitude: 0.0,
                })
                .collect();
            if number == long {
                peaks.push(Peak {
                    frame: 70_000.0,
                    bin: 30.0,
                    magnitude: 0.0,
                });
            }
            let header = RecordHeader {
                profile: Profile::CURRENT.id(),
                source: source.clone(),
                duration_seconds: 200.0,
            };
            store.save(&PeakRecord { header, peaks }).unwrap();
        }
        (dir, store, sources)
    }

    fn plan(sources: &[Asset]) -> IndexPlan {
        IndexPlan {
            sources: sources.to_vec(),
            problems: Vec::new(),
            outside: Vec::new(),
        }
    }

    #[test]
    fn an_index_built_on_threads_is_the_one_built_in_order() {
        let profile = Profile::CURRENT;
        // Several batches, the second with a file that has no record.
        let missing = HASHED_AT_ONCE + 7;
        let (dir, store, sources) =
            numbered_store("threads", 2 * HASHED_AT_ONCE + 5, missing, usize::MAX);

        let built = build_planned(plan(&sources), &store, &profile, 3).unwrap();
        let records: Vec<PeakRecord> = sources
            .iter()
            .filter_map(|source| store.load(source, &profile).ok())
            .collect();
        let expected = Index::build(&records).unwrap();
        fs::remove_dir_all(&dir).unwrap();

        assert!(
            matches!(&built.problems[..], [StoreError::Missing { asset }] if *asset == sources[missing].path)
        );
        assert_eq!(built.sources.len(), sources.len() - 1);
        let index = built.index;
        assert_eq!(index.assets(), expected.assets());
        assert_eq!(index.posting_count(), expected.posting_count());
        assert!(
            (0..1 << HASH_BITS)
                .map(PairHash)
                .all(|hash| index.postings(hash) == expected.postings(hash))
        );
    }

    #[test]
    fn a_record_failing_in_a_later_batch_stops_the_build() {
        let (dir, store, sources) = numbered_store(
            "failing",
            3 * HASHED_AT_ONCE,
            usize::MAX,
            HASHED_AT_ONCE + 3,
        );

        let built = build_planned(plan(&sources), &store, &Profile::CURRENT, 3);
        fs::remove_dir_all(&dir).unwrap();

        assert!(
            matches!(&built, Err(IndexError::TooLong { path }) if *path == sources[HASHED_AT_ONCE + 3].path)
        );
    }

    #[test]
    fn a_track_length_rejects_samples_and_sets() {
        assert_eq!(
            LENGTH.rejects(Duration::from_secs(12)),
            Some(SkipReason::TooShort {
                limit: Duration::from_secs(90)
            })
        );
        assert_eq!(
            LENGTH.rejects(Duration::from_secs(3600)),
            Some(SkipReason::TooLong {
                limit: Duration::from_secs(900)
            })
        );
        assert!(LENGTH.admits(Duration::from_secs(90)));
        assert!(LENGTH.admits(Duration::from_secs(900)));
        assert_eq!(LENGTH.to_string(), "1:30 to 15:00");
    }

    #[test]
    fn a_declared_length_near_a_limit_does_not_decide() {
        let near = [Duration::from_secs(85), Duration::from_secs(960)];
        let far = [Duration::from_secs(80), Duration::from_secs(1000)];

        for length in near {
            assert_eq!(
                LENGTH.rejects_beyond(length, DECLARED_LENGTH_MARGIN),
                None,
                "{length:?}"
            );
        }
        for length in far {
            assert!(
                LENGTH
                    .rejects_beyond(length, DECLARED_LENGTH_MARGIN)
                    .is_some(),
                "{length:?}"
            );
        }
    }
}
