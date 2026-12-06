//! The invariant engine's index: for every hash, where in the library its
//! fingerprints occur.
//!
//! A hash's fields above the ratio name a bucket through an offsets table.
//! The ratio sits in the posting, and a bucket's postings are ordered by
//! it, so the near-exact lookup of Six (2021, §2), which ignores the
//! ratio's last bits, is one run of a bucket: the postings whose ratio
//! lies within `RATIO_WINDOW` of the query's.

use super::hash::{
    BOX_STEPS, EventPoint, HASH_BITS, Partners, RATIO_BITS, RATIO_LEVELS, Triplet, TripletHash,
    reference_triplets,
};
use super::profile::{Profile, Refinement};
use crate::index::{AssetId, IndexError, IndexedAsset, MAX_ASSETS};
use crate::parallel::map_in_order;
use crate::store::PeakRecord;

/// A lookup takes the postings whose ratio is at most this many levels
/// from the query's ("the last couple of bits can be ignored"; design
/// note, O18). One step of error in a triplet of 64 steps moves the ratio
/// by up to two levels.
pub const RATIO_WINDOW: u32 = 2;

const SPAN_BITS: u32 = 8;
const BIN_BITS: u32 = 9;
const STEP_BITS: u32 = 17;
const ASSET_BITS: u32 = 16;
/// The steps a posting can address: 17:28 at 8 ms a step, the ladder
/// index's limit.
pub const MAX_STEPS: u32 = 1 << STEP_BITS;
pub const MAX_BINS: usize = 1 << BIN_BITS;

const _: () = assert!(BOX_STEPS < 1 << SPAN_BITS);
const _: () = assert!(MAX_ASSETS == 1 << ASSET_BITS);
const _: () = assert!(RATIO_BITS + ASSET_BITS + STEP_BITS + BIN_BITS + SPAN_BITS <= 64);

/// One occurrence of a hash, in 8 bytes. From the most significant bit
/// used, each field with what it is for (the index-size rule):
///
/// - the ratio (6 bits): the near-exact window; first, so that a bucket
///   ordered by posting is ordered by ratio;
/// - the asset (16 bits): 65,536 assets, as the ladder's posting;
/// - `t1`, the anchor's step (17 bits): where the hit lies in the asset;
/// - `f1`, the anchor's bin (9 bits): the hit's shift of pitch against the
///   query's, which the alignment checks and the playback is read from;
/// - `t3 - t1` in steps (8 bits): the hit's own time factor against the
///   query's, which the alignment checks against a line's slope.
///
/// Eight bits are unused.
#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord)]
pub struct Posting(u64);

impl Posting {
    fn new(ratio: u32, asset: AssetId, anchor: EventPoint, span: u32) -> Posting {
        let mut posting = u64::from(ratio);
        posting = posting << ASSET_BITS | u64::from(asset.0);
        posting = posting << STEP_BITS | u64::from(anchor.step);
        posting = posting << BIN_BITS | u64::from(anchor.bin);
        Posting(posting << SPAN_BITS | u64::from(span))
    }

    fn field(self, above: u32, bits: u32) -> u32 {
        ((self.0 >> above) & ((1 << bits) - 1)) as u32
    }

    pub fn ratio(self) -> u32 {
        self.field(ASSET_BITS + STEP_BITS + BIN_BITS + SPAN_BITS, RATIO_BITS)
    }

    pub fn asset(self) -> AssetId {
        AssetId(self.field(STEP_BITS + BIN_BITS + SPAN_BITS, ASSET_BITS))
    }

    /// The anchor's time step in the asset.
    pub fn step(self) -> u32 {
        self.field(BIN_BITS + SPAN_BITS, STEP_BITS)
    }

    /// The anchor's bin.
    pub fn bin(self) -> u32 {
        self.field(SPAN_BITS, BIN_BITS)
    }

    /// The triplet's `t3 - t1` in steps.
    pub fn span(self) -> u32 {
        self.field(0, SPAN_BITS)
    }
}

/// The most buckets one lookup reads (`TripletHash::buckets`).
const NEAR_BUCKETS: usize = 8;

/// The postings a lookup found, a run of each bucket it read.
pub struct Near<'a> {
    runs: [&'a [Posting]; NEAR_BUCKETS],
}

impl<'a> Near<'a> {
    pub fn iter(&self) -> impl Iterator<Item = &'a Posting> + use<'a> {
        self.runs.into_iter().flatten()
    }

    pub fn len(&self) -> usize {
        self.runs.iter().map(|run| run.len()).sum()
    }

    pub fn is_empty(&self) -> bool {
        self.len() == 0
    }
}

impl<'a> IntoIterator for Near<'a> {
    type Item = &'a Posting;
    type IntoIter = std::iter::Flatten<std::array::IntoIter<&'a [Posting], NEAR_BUCKETS>>;

    fn into_iter(self) -> Self::IntoIter {
        self.runs.into_iter().flatten()
    }
}

pub struct Index {
    /// The reference's quota of the design the postings were made under:
    /// a search under another quota would read postings its own design
    /// does not make.
    quota: usize,
    /// The partners of the design the postings were made under, for the
    /// same reason.
    partners: Partners,
    /// Whether the hashes were made of refined places, for the same reason.
    refinement: Refinement,
    assets: Vec<IndexedAsset>,
    /// The postings of bucket `b` are
    /// `postings[offsets[b]..offsets[b + 1]]`, ordered by ratio.
    offsets: Vec<u32>,
    postings: Vec<Posting>,
}

impl Index {
    /// Builds the index from records of event points; asset `i` is
    /// `records[i]`.
    pub fn build(records: &[PeakRecord], profile: &Profile) -> Result<Index, IndexError> {
        let mut builder = Builder::new(profile);
        builder.add(records, 1)?;
        Ok(builder.finish())
    }

    /// The postings a near-exact lookup of `hash` finds: in each bucket
    /// it reads (its own, then the neighbours its flags name;
    /// `TripletHash::buckets`), those whose ratio is within `RATIO_WINDOW`
    /// of its own, in order of ratio, then asset, then step. The window
    /// ends with the ratio's field: it never reaches into another bucket.
    pub fn near(&self, hash: TripletHash) -> Near<'_> {
        let lowest = hash.ratio().saturating_sub(RATIO_WINDOW);
        let highest = (hash.ratio() + RATIO_WINDOW).min(RATIO_LEVELS);
        let mut runs: [&[Posting]; NEAR_BUCKETS] = [&[]; NEAR_BUCKETS];
        for (run, bucket) in runs.iter_mut().zip(hash.buckets()) {
            let bucket = self.bucket(bucket as usize);
            let first = bucket.partition_point(|posting| posting.ratio() < lowest);
            let end = bucket.partition_point(|posting| posting.ratio() <= highest);
            *run = &bucket[first..end];
        }
        Near { runs }
    }

    /// The postings of the bucket `hash` names, whatever their ratio: its
    /// own bucket, not the neighbours a design's lookup may read too
    /// (brief 93 measures no such design with a bucket limit).
    pub fn bucket_size(&self, hash: TripletHash) -> usize {
        self.bucket(hash.bucket() as usize).len()
    }

    /// The most postings a bucket keeps when the fullest `share` of the
    /// buckets in use are set aside, by the ladder's rule for its fullest
    /// lists (`index::kept_at_cut`): the share's count is rounded, ties at
    /// the cut are kept, and `None` when the share rounds to none.
    pub fn fullest_cut(&self, share: f64) -> Option<usize> {
        let mut sizes: Vec<usize> = self
            .buckets()
            .map(<[Posting]>::len)
            .filter(|&size| size > 0)
            .collect();
        let dropped = (share * sizes.len() as f64).round() as usize;
        if dropped == 0 {
            return None;
        }
        sizes.sort_unstable_by(|a, b| b.cmp(a));
        Some(sizes.get(dropped).copied().unwrap_or(0))
    }

    fn bucket(&self, bucket: usize) -> &[Posting] {
        &self.postings[self.offsets[bucket] as usize..self.offsets[bucket + 1] as usize]
    }

    pub fn asset(&self, id: AssetId) -> &IndexedAsset {
        &self.assets[id.0 as usize]
    }

    /// The fingerprints per second of anchor time the reference kept
    /// (`Design::quota`) when the postings were made.
    pub fn quota(&self) -> usize {
        self.quota
    }

    /// The partners an anchor took (`Design::partners`) when the postings
    /// were made.
    pub fn partners(&self) -> Partners {
        self.partners
    }

    /// The refinement of the event points the hashes were made of
    /// (`Profile::refinement`).
    pub fn refinement(&self) -> Refinement {
        self.refinement
    }

    pub fn assets(&self) -> &[IndexedAsset] {
        &self.assets
    }

    pub fn posting_count(&self) -> usize {
        self.postings.len()
    }

    /// The postings of every bucket, in bucket order.
    pub fn buckets(&self) -> impl Iterator<Item = &[Posting]> {
        (0..self.offsets.len() - 1).map(|bucket| self.bucket(bucket))
    }

    /// Bytes the index occupies: the offsets table and the postings.
    pub fn size_bytes(&self) -> usize {
        size_of_val(self.offsets.as_slice()) + size_of_val(self.postings.as_slice())
    }
}

/// An index built from records added a batch at a time, so that a library
/// too large to hold in memory as records is indexed with only a batch of
/// them loaded. Assets are numbered in the order their records are added;
/// the index does not depend on how the records are batched or on the
/// threads that hash them.
pub struct Builder {
    profile: Profile,
    assets: Vec<IndexedAsset>,
    /// Each posting with its bucket, in the order filed; sorted by
    /// `finish`.
    filed: Vec<(u32, Posting)>,
}

impl Builder {
    pub fn new(profile: &Profile) -> Builder {
        assert!(
            profile.bins <= MAX_BINS,
            "a posting holds bins below {MAX_BINS}"
        );
        Builder {
            profile: *profile,
            assets: Vec::new(),
            filed: Vec::new(),
        }
    }

    /// Adds `records` as the next assets, hashing them on `jobs` threads.
    /// On an error nothing of `records` is added.
    pub fn add(&mut self, records: &[PeakRecord], jobs: usize) -> Result<(), IndexError> {
        if self.assets.len() + records.len() > MAX_ASSETS {
            return Err(IndexError::TooManyAssets);
        }
        let first = self.assets.len();
        let numbered: Vec<(usize, &PeakRecord)> = records
            .iter()
            .enumerate()
            .map(|(number, record)| (first + number, record))
            .collect();
        let profile = &self.profile;
        let hashed = map_in_order(&numbered, jobs, |&(asset, record)| {
            let points = points_of(record, profile)?;
            Ok(reference_triplets(&points, profile)
                .iter()
                .map(|triplet| file(triplet, AssetId(asset as u32), profile))
                .collect::<Vec<_>>())
        });
        let hashed = hashed
            .into_iter()
            .collect::<Result<Vec<Vec<(u32, Posting)>>, IndexError>>()?;
        let added: usize = hashed.iter().map(Vec::len).sum();
        if (self.filed.len() + added) as u64 > u64::from(u32::MAX) {
            return Err(IndexError::TooManyPostings);
        }
        self.filed.reserve(added);
        for postings in hashed {
            self.filed.extend(postings);
        }
        self.assets
            .extend(records.iter().map(|record| IndexedAsset {
                path: record.header.source.path.clone(),
                duration_seconds: record.header.duration_seconds,
            }));
        Ok(())
    }

    pub fn finish(self) -> Index {
        let Builder {
            profile,
            mut filed,
            assets,
        } = self;
        filed.sort_unstable();
        let mut offsets = vec![0_u32; (1 << (HASH_BITS - RATIO_BITS)) + 1];
        for &(bucket, _) in &filed {
            offsets[bucket as usize + 1] += 1;
        }
        for bucket in 1..offsets.len() {
            offsets[bucket] += offsets[bucket - 1];
        }
        Index {
            quota: profile.hash.quota,
            partners: profile.hash.partners,
            refinement: profile.refinement,
            assets,
            offsets,
            postings: filed.into_iter().map(|(_, posting)| posting).collect(),
        }
    }
}

/// A record's event points, checked against the steps a posting can
/// address and the profile's bins: a point beyond either would spill
/// into a neighbouring field of its hash or posting. The points are in
/// step order, so the last is the latest.
fn points_of(record: &PeakRecord, profile: &Profile) -> Result<Vec<EventPoint>, IndexError> {
    let path = || record.header.source.path.clone();
    if record
        .peaks
        .iter()
        .any(|peak| !(0.0..profile.bins as f32).contains(&peak.bin.round()))
    {
        return Err(IndexError::NotEventPoints { path: path() });
    }
    let points: Vec<EventPoint> = record.peaks.iter().map(EventPoint::from).collect();
    if points.last().is_some_and(|last| last.step >= MAX_STEPS) {
        return Err(IndexError::TooLong { path: path() });
    }
    Ok(points)
}

/// A triplet's bucket and its posting.
fn file(triplet: &Triplet, asset: AssetId, profile: &Profile) -> (u32, Posting) {
    let hash = triplet.hash(profile);
    (
        hash.bucket(),
        Posting::new(hash.ratio(), asset, triplet.0[0], triplet.span()),
    )
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::index::addressable_length;
    use crate::invariant::events::LEVEL_ORIGIN_DB;
    use crate::library::{Asset, Timestamp};
    use crate::peaks::Peak;
    use crate::store::RecordHeader;

    const PROFILE: Profile = Profile::VERSION_0;

    fn record(path: &str, points: &[(u32, u16, f32)]) -> PeakRecord {
        PeakRecord {
            header: RecordHeader {
                profile: PROFILE.id(),
                source: Asset {
                    path: path.to_owned(),
                    size: 1,
                    modified: Timestamp {
                        seconds: 0,
                        nanos: 0,
                    },
                },
                duration_seconds: 60.0,
            },
            peaks: points
                .iter()
                .map(|&(step, bin, level)| Peak {
                    frame: f64::from(step),
                    bin: f32::from(bin),
                    magnitude: level + LEVEL_ORIGIN_DB,
                })
                .collect(),
        }
    }

    fn hash_of(points: [(u32, u16, f32); 3]) -> TripletHash {
        Triplet(points.map(|(step, bin, level)| EventPoint::whole(step, bin, level))).hash(&PROFILE)
    }

    #[test]
    fn a_posting_holds_its_five_fields() {
        let anchor = EventPoint::whole(131_071, 359, -3.0);

        let posting = Posting::new(63, AssetId(65_535), anchor, 128);

        assert_eq!(posting.ratio(), 63);
        assert_eq!(posting.asset(), AssetId(65_535));
        assert_eq!(posting.step(), 131_071);
        assert_eq!(posting.bin(), 359);
        assert_eq!(posting.span(), 128);
        assert_eq!(size_of::<Posting>(), 8);
        assert_eq!(posting.0 >> 56, 0);
    }

    #[test]
    fn the_steps_a_posting_addresses_are_the_ladder_indexs_length() {
        let seconds = PROFILE.seconds(f64::from(MAX_STEPS));

        assert_eq!(seconds, addressable_length().as_secs_f64());
    }

    #[test]
    fn a_lookup_finds_the_fingerprint_where_it_occurs() {
        let points = [(100, 128, -20.0), (165, 170, -12.0), (175, 112, -30.0)];
        let index = Index::build(
            &[
                record("other.mp3", &[(7, 20, -9.0)]),
                record("track.mp3", &points),
            ],
            &PROFILE,
        )
        .unwrap();

        let found: Vec<&Posting> = index.near(hash_of(points)).iter().collect();

        assert_eq!(index.posting_count(), 1);
        assert_eq!(found.len(), 1);
        assert_eq!(found[0].asset(), AssetId(1));
        assert_eq!(found[0].step(), 100);
        assert_eq!(found[0].bin(), 128);
        assert_eq!(found[0].span(), 75);
        assert_eq!(index.asset(AssetId(1)).path, "track.mp3");
        assert_eq!(index.assets().len(), 2);
    }

    #[test]
    fn a_lookup_reaches_two_levels_of_ratio_either_way_and_no_further() {
        // 65 of 75 steps is level 55.
        let points = [(100, 128, -20.0), (165, 170, -12.0), (175, 112, -30.0)];
        let index = Index::build(&[record("track.mp3", &points)], &PROFILE).unwrap();
        let moved = |second_step: u32| {
            let mut moved = points;
            moved[1].0 = second_step;
            hash_of(moved)
        };

        assert_eq!(moved(165).ratio(), 55);
        // 63 of 75 is level 53; 67 of 75 is level 56.
        assert_eq!(moved(163).ratio(), 53);
        assert_eq!(index.near(moved(163)).len(), 1);
        assert_eq!(index.near(moved(167)).len(), 1);
        // 61 of 75 is level 51, four away.
        assert_eq!(moved(161).ratio(), 51);
        assert_eq!(index.near(moved(161)).len(), 0);
    }

    #[test]
    fn a_lookup_matches_every_other_field_exactly() {
        let points = [(100, 128, -20.0), (165, 170, -12.0), (175, 112, -30.0)];
        let index = Index::build(&[record("track.mp3", &points)], &PROFILE).unwrap();

        // The second point four bins higher: another class of interval.
        let other_interval = [(100, 128, -20.0), (165, 174, -12.0), (175, 112, -30.0)];
        // The third point the loudest: another order of magnitudes.
        let other_order = [(100, 128, -20.0), (165, 170, -12.0), (175, 112, -3.0)];

        assert_eq!(index.near(hash_of(other_interval)).len(), 0);
        assert_eq!(index.near(hash_of(other_order)).len(), 0);
    }

    #[test]
    fn a_buckets_postings_are_in_order_of_ratio_then_asset_then_step() {
        // The same shape at three places of two files, once stretched.
        let shape = |start: u32, stretch: u32| {
            [
                (start, 128, -20.0),
                (start + 30 * stretch, 170, -12.0),
                (start + 40 * stretch, 112, -30.0),
            ]
        };
        let first = [shape(1000, 1), shape(200, 1)].concat();
        let mut first_sorted = first.clone();
        first_sorted.sort_by_key(|point| point.0);
        let index = Index::build(
            &[
                record("a.mp3", &first_sorted),
                record("b.mp3", &shape(50, 2)),
            ],
            &PROFILE,
        )
        .unwrap();

        let found: Vec<(u32, u32)> = index
            .near(hash_of(shape(0, 1)))
            .iter()
            .map(|posting| (posting.asset().0, posting.step()))
            .collect();

        assert_eq!(found, [(0, 200), (0, 1000), (1, 50)]);
        let sizes: Vec<usize> = index.buckets().map(<[Posting]>::len).collect();
        assert_eq!(sizes.iter().sum::<usize>(), 3);
        assert_eq!(sizes.len(), 1 << 19);
        assert_eq!(index.size_bytes(), ((1 << 19) + 1) * 4 + 3 * 8);
    }

    #[test]
    fn an_index_built_in_batches_on_threads_is_the_index_built_at_once() {
        let shape = |start: u32, bin: u16| {
            [
                (start, bin, -20.0),
                (start + 30, bin + 40, -12.0),
                (start + 40, bin - 16, -30.0),
                (start + 70, bin + 8, -25.0),
            ]
        };
        let records: Vec<PeakRecord> = (0..7)
            .map(|number| {
                let points = [shape(100, 120 + number), shape(400, 200 - number)].concat();
                record(&format!("{number}.mp3"), &points)
            })
            .collect();
        let at_once = Index::build(&records, &PROFILE).unwrap();

        let mut builder = Builder::new(&PROFILE);
        builder.add(&records[..3], 4).unwrap();
        builder.add(&records[3..], 2).unwrap();
        let in_batches = builder.finish();

        assert!(at_once.posting_count() > 7);
        assert_eq!(in_batches.offsets, at_once.offsets);
        assert_eq!(in_batches.postings, at_once.postings);
        let paths = |index: &Index| -> Vec<String> {
            index
                .assets()
                .iter()
                .map(|asset| asset.path.clone())
                .collect()
        };
        assert_eq!(paths(&in_batches), paths(&at_once));
    }

    #[test]
    fn a_batch_with_a_refused_record_adds_nothing() {
        let triplet = [(100, 128, -20.0), (165, 170, -12.0), (175, 112, -30.0)];
        let good = record("good.mp3", &triplet);
        let alone = Index::build(std::slice::from_ref(&good), &PROFILE).unwrap();
        let mut builder = Builder::new(&PROFILE);
        builder.add(&[good], 1).unwrap();

        let refused = builder.add(
            &[
                record("also-good.mp3", &triplet),
                record("long.mp3", &[(MAX_STEPS, 100, -9.0)]),
            ],
            2,
        );

        assert!(matches!(refused, Err(IndexError::TooLong { path }) if path == "long.mp3"));
        let index = builder.finish();
        assert_eq!(index.assets().len(), 1);
        assert_eq!(index.posting_count(), 1);
        assert_eq!(index.offsets, alone.offsets);
        assert_eq!(index.postings, alone.postings);
    }

    #[test]
    fn the_fullest_cut_leaves_the_fullest_share_of_the_buckets_in_use_above_it() {
        // Ten shapes in their own buckets, the first in four files, the
        // second in two, the rest in one.
        let shape = |interval: u16| {
            [
                (100, 128, -20.0),
                (130, 128 + 4 * interval, -12.0),
                (140, 112, -30.0),
            ]
        };
        let mut records = Vec::new();
        for (number, interval) in [1, 1, 1, 1, 2, 2, 3, 4, 5, 6, 7, 8, 9, 10]
            .iter()
            .enumerate()
        {
            records.push(record(&format!("{number}.mp3"), &shape(*interval)));
        }
        let index = Index::build(&records, &PROFILE).unwrap();

        assert_eq!(
            index.buckets().filter(|bucket| !bucket.is_empty()).count(),
            10
        );
        // The fullest 10%: one bucket of four lies above a cut of two.
        assert_eq!(index.fullest_cut(0.1), Some(2));
        // 6% of ten buckets rounds to one, 4% to none.
        assert_eq!(index.fullest_cut(0.06), Some(2));
        assert_eq!(index.fullest_cut(0.04), None);
        // The fullest 20%: the buckets of four and two; ties at one kept.
        assert_eq!(index.fullest_cut(0.2), Some(1));
        assert_eq!(index.fullest_cut(1.0), Some(0));
        let hash = |interval| hash_of(shape(interval));
        assert_eq!(index.bucket_size(hash(1)), 4);
        assert_eq!(index.bucket_size(hash(2)), 2);
    }

    #[test]
    fn a_record_past_the_addressable_steps_is_refused() {
        let long = record("long.mp3", &[(MAX_STEPS, 100, -9.0)]);

        assert!(matches!(
            Index::build(&[long], &PROFILE),
            Err(IndexError::TooLong { path }) if path == "long.mp3"
        ));
    }

    #[test]
    fn a_record_with_a_point_outside_the_bins_is_refused() {
        let foreign = record("foreign.mp3", &[(10, PROFILE.bins as u16, -9.0)]);

        assert!(matches!(
            Index::build(&[foreign], &PROFILE),
            Err(IndexError::NotEventPoints { path }) if path == "foreign.mp3"
        ));
        let last_bin = record("own.mp3", &[(10, PROFILE.bins as u16 - 1, -9.0)]);
        assert!(Index::build(&[last_bin], &PROFILE).is_ok());
    }

    #[test]
    fn a_lookup_reads_the_neighbouring_class_its_flags_name() {
        use crate::invariant::hash::{Design, Neighbours};
        let neighbours = Profile {
            hash: Design {
                neighbours: Neighbours::IntervalsAndBand,
                ..Design::VERSION_0
            },
            ..PROFILE
        };
        // The anchor, bin 100, lies 10 bins inside band 2, so only the
        // interval is flagged. Indexed: |f2 - f1| = 39 (class 9). The query reads 40 (class 10
        // at its lower edge), one bin off.
        let index = Index::build(
            &[record(
                "a.mp3",
                &[(100, 100, -20.0), (150, 139, -12.0), (175, 150, -30.0)],
            )],
            &neighbours,
        )
        .unwrap();
        let query = Triplet(
            [(100, 100, -20.0), (150, 140, -12.0), (175, 151, -30.0)]
                .map(|(step, bin, level)| EventPoint::whole(step, bin, level)),
        );

        assert_eq!(index.near(query.hash(&PROFILE)).len(), 0);
        let found = index.near(query.hash(&neighbours));
        assert_eq!(found.len(), 1);
        assert!(!found.is_empty());
        assert_eq!(found.iter().next().unwrap().step(), 100);
    }
}
