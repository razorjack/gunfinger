//! Fingerprints: triplets of event points, hashed so that a change of
//! speed, of tempo alone or of pitch alone leaves the hash unchanged
//! (Six & Leman 2014, §2.2-2.5; Six 2021, §2).
//!
//! Time enters a hash only as the ratio of two time differences, which a
//! stretch of time leaves alone, and frequency only as differences of
//! logarithmic bins, which a shift of pitch leaves alone, apart from the
//! coarse band of the first point. The magnitudes enter as their order.
//!
//! The papers say that an event point is combined with "two nearby event
//! points" and that the fingerprints with the least energy are discarded.
//! Version 0's reading (design note, O11, O12): an anchor's partners are
//! the loudest points in a box after it, and each second keeps the
//! fingerprints with the most energy.

use super::events::LEVEL_ORIGIN_DB;
use super::profile::Profile;
use crate::peaks::Peak;

/// Partners per anchor in version 0. With more than two, an anchor gives
/// a fingerprint for every pair of them.
pub const PARTNERS: usize = 2;
/// The box an anchor's partners lie in: this many steps after it at most
/// (1.02 s), and this many bins above or below it at most.
pub const BOX_STEPS: u32 = 128;
pub const BOX_BINS: u16 = 63;
/// A triplet spanning fewer steps is not hashed: one step of error would
/// move its ratio by more than the lookup's window.
pub const MIN_SPAN_STEPS: u32 = 16;
/// Fingerprints kept per whole second of anchor time in versions 0 and 1,
/// the upper end of the 2014 paper's range (`Design::quota`).
pub const FINGERPRINTS_PER_SECOND: usize = 20;
/// The upper zone of `Partners::UpperZone` and `Design::upper_reserve`
/// starts this many octaves above the lowest bin: 880 Hz in version 0's
/// bins (bin 216 of 360), above which a DJ mixer's bass and mid cuts and a
/// 1 kHz high-pass leave most points standing (brief 117).
const UPPER_ZONE_OCTAVES: u32 = 3;
/// The first point's coarse place: the bins cut into this many bands
/// (Six & Leman 2014, §2.3).
const BANDS: usize = 8;

// The hash's fields, most significant first (Six 2021, §2).
const UPPER_INTERVAL_BITS: u32 = 5;
const LOWER_INTERVAL_BITS: u32 = 4;
const BAND_BITS: u32 = 3;
const ORDER_BITS: u32 = 3;
pub const RATIO_BITS: u32 = 6;
pub const HASH_BITS: u32 =
    UPPER_INTERVAL_BITS + LOWER_INTERVAL_BITS + BAND_BITS + 1 + 2 * ORDER_BITS + RATIO_BITS;
/// The ratio's largest level: a ratio `r` is kept as `round(63 r)`.
pub const RATIO_LEVELS: u32 = (1 << RATIO_BITS) - 1;
/// Frequency differences are kept in classes of this many bins.
const INTERVAL_CLASS_BINS: u16 = 4;
/// The bits above the ratio that name a bucket.
const BUCKET_BITS: u32 = HASH_BITS - RATIO_BITS;
/// Flags above the hash's fields, set only under `Neighbours` other than
/// `None`: which neighbouring classes of the frequency fields a lookup
/// reads as well. They are the query's knowledge of where its exact bins
/// lie in their classes, and no part of a bucket.
const LOWER_DOWN: u32 = 1 << HASH_BITS;
const LOWER_UP: u32 = 1 << (HASH_BITS + 1);
const UPPER_DOWN: u32 = 1 << (HASH_BITS + 2);
const UPPER_UP: u32 = 1 << (HASH_BITS + 3);
const BAND_DOWN: u32 = 1 << (HASH_BITS + 4);
const BAND_UP: u32 = 1 << (HASH_BITS + 5);
const _: () = assert!(HASH_BITS + 6 <= 32);
/// Under `Neighbours::IntervalsAndBand`, an anchor this close to its
/// band's edge, in bins, is looked up in the neighbouring band too: the
/// most a turntable within 8% moves a frequency (8.66 bins), rounded up.
const BAND_EDGE_BINS: usize = 9;

// Both partners lie within `BOX_BINS` of the anchor, so they are at most
// twice that apart.
const _: () = assert!(BOX_BINS / INTERVAL_CLASS_BINS < 1 << LOWER_INTERVAL_BITS);
const _: () = assert!(2 * BOX_BINS / INTERVAL_CLASS_BINS < 1 << UPPER_INTERVAL_BITS);
const _: () = assert!(BANDS <= 1 << BAND_BITS);

/// How triplets are formed, kept, hashed and looked up. Version 0 is the
/// design note's (O11-O18); version 1 (session 96) differs in the query
/// alone; every other value is an opt-in variant (briefs 93 and 98). None
/// changes an event point, so a store of version 0's serves each.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct Design {
    /// Fingerprints the reference keeps per whole second of anchor time
    /// (O12), and a query too under `query_quota`. It changes the
    /// postings, so an index records the value it was built with
    /// (`Index::quota`).
    pub quota: usize,
    /// Whether a query keeps only its quota's triplets, as the reference
    /// does; without it a query hashes every triplet it forms.
    pub query_quota: bool,
    pub neighbours: Neighbours,
    /// How an anchor's partners are chosen; it changes the postings.
    pub partners: Partners,
    /// Of each second's quota, the slots that go first to the most
    /// energetic triplets lying wholly in the upper zone (all three points
    /// at `upper_zone` or above); the other slots are filled by energy
    /// from the rest. 0 in versions 0 and 1. It replaces slots and never
    /// adds them, so it changes which postings are made, not how many.
    pub upper_reserve: usize,
}

/// How an anchor's two partners are chosen from the points of its box.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Partners {
    /// The two loudest (version 0).
    Loudest,
    /// The two loudest, but an anchor in the upper zone takes them from
    /// the zone's points only, so that a filter removing the low octaves
    /// leaves an upper anchor's choice as it was; an anchor below the zone
    /// still reaches into it, which keeps clean audio's choices (brief
    /// 117).
    UpperZone,
}

/// What decides which triplets a reference keeps, and so its postings: an
/// index records it, and a search under another is refused.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct Selection {
    pub quota: usize,
    pub partners: Partners,
    pub upper_reserve: usize,
}

/// Which neighbouring values of the frequency fields a lookup reads too.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Neighbours {
    None,
    /// The next class of an interval whose exact bins lie at a class's
    /// edge, where one bin of error crosses it, and the next band of an
    /// anchor within `BAND_EDGE_BINS` of its band's edge.
    IntervalsAndBand,
}

impl Design {
    pub const VERSION_0: Design = Design {
        quota: FINGERPRINTS_PER_SECOND,
        query_quota: true,
        neighbours: Neighbours::None,
        partners: Partners::Loudest,
        upper_reserve: 0,
    };

    /// Version 1: version 0 with a query that hashes every triplet it
    /// forms (`query-dense`), recommended by experiment 0344 from the
    /// protocol of 0343. The reference keeps its quota, so the postings
    /// and the index are version 0's.
    pub const VERSION_1: Design = Design {
        query_quota: false,
        ..Design::VERSION_0
    };

    pub fn selection(&self) -> Selection {
        Selection {
            quota: self.quota,
            partners: self.partners,
            upper_reserve: self.upper_reserve,
        }
    }

    /// The design as reports record it: version 0's text, then each value
    /// that differs from version 0's.
    pub fn id(&self) -> String {
        let mut id = format!(
            "triplets-v0 partners={PARTNERS}/loudest box={BOX_STEPS}x{BOX_BINS} span>={MIN_SPAN_STEPS} quota={}/s intervals=/{INTERVAL_CLASS_BINS} bands={BANDS} ratio={RATIO_BITS}bit",
            self.quota
        );
        if !self.query_quota {
            id.push_str(" query-quota=none");
        }
        match self.neighbours {
            Neighbours::None => {}
            Neighbours::IntervalsAndBand => {
                id.push_str(&format!(" neighbours=intervals,band+-{BAND_EDGE_BINS}"));
            }
        }
        match self.partners {
            Partners::Loudest => {}
            Partners::UpperZone => {
                id.push_str(&format!(" partners-upper-zone>={UPPER_ZONE_OCTAVES}oct"));
            }
        }
        if self.upper_reserve > 0 {
            id.push_str(&format!(
                " upper-reserve={}/s>={UPPER_ZONE_OCTAVES}oct",
                self.upper_reserve
            ));
        }
        id
    }
}

/// An event point as hashing reads it.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct EventPoint {
    /// Time in steps.
    pub step: u32,
    /// Frequency in bins.
    pub bin: u16,
    /// Level in dB against a full-scale sinusoid, as stored (0.5 dB).
    pub level: f32,
}

impl From<&Peak> for EventPoint {
    fn from(peak: &Peak) -> EventPoint {
        EventPoint {
            step: peak.frame.round() as u32,
            bin: peak.bin.round() as u16,
            level: peak.magnitude - LEVEL_ORIGIN_DB,
        }
    }
}

/// Three event points in order of time: an anchor and two partners.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Triplet(pub [EventPoint; 3]);

/// A packed triplet hash (`Fields`).
#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Hash)]
pub struct TripletHash(pub u32);

/// The fields of a hash, most significant first, with the paper's names in
/// the points `1`, `2`, `3` of a triplet (`f` a bin, `t` a step, `m` a
/// level).
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct Fields {
    /// `floor(|f3 - f2| / 4)`.
    pub upper_interval: u32,
    /// `floor(|f2 - f1| / 4)`.
    pub lower_interval: u32,
    /// The band of `f1`.
    pub band: u32,
    /// `t3 - t2 > t2 - t1`.
    pub later_gap_longer: bool,
    /// `m3 > m2`, `m3 > m1`, `m1 > m2`, the first in the highest bit.
    pub magnitude_order: u32,
    /// `f3 > f1`, `f3 > f2`, `f1 > f2`, the first in the highest bit.
    pub frequency_order: u32,
    /// `round(63 (t2 - t1) / (t3 - t1))`.
    pub ratio: u32,
}

impl Triplet {
    /// `t3 - t1` in steps.
    pub fn span(&self) -> u32 {
        self.0[2].step - self.0[0].step
    }

    pub fn fields(&self, profile: &Profile) -> Fields {
        let [first, second, third] = self.0;
        let (f1, f2, f3) = (first.bin, second.bin, third.bin);
        let (t1, t2, t3) = (first.step, second.step, third.step);
        let (m1, m2, m3) = (first.level, second.level, third.level);
        let order =
            |a: bool, b: bool, c: bool| u32::from(a) << 2 | u32::from(b) << 1 | u32::from(c);
        Fields {
            upper_interval: u32::from(f3.abs_diff(f2) / INTERVAL_CLASS_BINS),
            lower_interval: u32::from(f2.abs_diff(f1) / INTERVAL_CLASS_BINS),
            band: band_of(f1, profile),
            later_gap_longer: t3 - t2 > t2 - t1,
            magnitude_order: order(m3 > m2, m3 > m1, m1 > m2),
            frequency_order: order(f3 > f1, f3 > f2, f1 > f2),
            ratio: ratio_level(t2 - t1, t3 - t1),
        }
    }

    /// The packed fields, with the flags of `Neighbours` above them when
    /// the design looks neighbours up.
    pub fn hash(&self, profile: &Profile) -> TripletHash {
        let TripletHash(packed) = self.fields(profile).pack();
        TripletHash(packed | self.neighbour_flags(profile))
    }

    /// Which neighbouring classes a lookup of this triplet reads too. An
    /// interval of exact bins `4c` may read `4c - 1` (class `c - 1`) after
    /// one bin of error, and `4c + 3` may read `4c + 4` (class `c + 1`); a
    /// class beyond its field's range is never flagged.
    fn neighbour_flags(&self, profile: &Profile) -> u32 {
        if profile.hash.neighbours == Neighbours::None {
            return 0;
        }
        let [first, second, third] = self.0;
        let interval = |difference: u16, bits: u32, down: u32, up: u32| {
            let class = difference / INTERVAL_CLASS_BINS;
            let mut flags = 0;
            if difference.is_multiple_of(INTERVAL_CLASS_BINS) && class > 0 {
                flags |= down;
            }
            if difference % INTERVAL_CLASS_BINS == INTERVAL_CLASS_BINS - 1
                && u32::from(class) + 1 < 1 << bits
            {
                flags |= up;
            }
            flags
        };
        let mut flags = interval(
            second.bin.abs_diff(first.bin),
            LOWER_INTERVAL_BITS,
            LOWER_DOWN,
            LOWER_UP,
        ) | interval(
            third.bin.abs_diff(second.bin),
            UPPER_INTERVAL_BITS,
            UPPER_DOWN,
            UPPER_UP,
        );
        let band = band_of(first.bin, profile) as usize;
        let bin = usize::from(first.bin);
        if band > 0 && bin - band_start(band, profile) < BAND_EDGE_BINS {
            flags |= BAND_DOWN;
        }
        if band + 1 < BANDS && band_start(band + 1, profile) - bin <= BAND_EDGE_BINS {
            flags |= BAND_UP;
        }
        flags
    }
}

/// The band of bin `bin`: the bins cut into `BANDS` equal parts.
fn band_of(bin: u16, profile: &Profile) -> u32 {
    (usize::from(bin) * BANDS / profile.bins) as u32
}

/// The first bin of band `band`.
fn band_start(band: usize, profile: &Profile) -> usize {
    (band * profile.bins).div_ceil(BANDS)
}

/// The sum of three levels' energies, 1 for a full-scale sinusoid.
fn energy(levels: [f32; 3]) -> f64 {
    levels
        .iter()
        .map(|level| 10.0_f64.powf(f64::from(*level) / 10.0))
        .sum()
}

/// `part / whole` in the ratio's levels, rounded to the nearest (halves
/// up), in whole numbers so that equal ratios give equal levels.
fn ratio_level(part: u32, whole: u32) -> u32 {
    (2 * RATIO_LEVELS * part + whole) / (2 * whole)
}

impl Fields {
    pub fn pack(self) -> TripletHash {
        let mut hash = self.upper_interval;
        hash = hash << LOWER_INTERVAL_BITS | self.lower_interval;
        hash = hash << BAND_BITS | self.band;
        hash = hash << 1 | u32::from(self.later_gap_longer);
        hash = hash << ORDER_BITS | self.magnitude_order;
        hash = hash << ORDER_BITS | self.frequency_order;
        TripletHash(hash << RATIO_BITS | self.ratio)
    }
}

impl TripletHash {
    /// The fields above the ratio: what a near-exact lookup matches
    /// exactly.
    pub fn bucket(self) -> u32 {
        (self.0 >> RATIO_BITS) & ((1 << BUCKET_BITS) - 1)
    }

    /// The buckets a lookup reads: its own, then those its flags name, each
    /// combination of the flagged fields' values once (at most 8).
    pub fn buckets(self) -> impl Iterator<Item = u32> {
        let (fields, flags) = (self.fields(), self.0);
        let values = move |field: u32, down: u32, up: u32| {
            let below = (flags & down != 0).then(|| field - 1);
            let above = (flags & up != 0).then(|| field + 1);
            [Some(field), below, above].into_iter().flatten()
        };
        values(fields.upper_interval, UPPER_DOWN, UPPER_UP).flat_map(move |upper_interval| {
            values(fields.lower_interval, LOWER_DOWN, LOWER_UP).flat_map(move |lower_interval| {
                values(fields.band, BAND_DOWN, BAND_UP).map(move |band| {
                    Fields {
                        upper_interval,
                        lower_interval,
                        band,
                        ..fields
                    }
                    .pack()
                    .bucket()
                })
            })
        })
    }

    pub fn ratio(self) -> u32 {
        self.0 & RATIO_LEVELS
    }

    pub fn fields(self) -> Fields {
        let mut rest = self.0;
        let mut take = |bits: u32| {
            let field = rest & ((1 << bits) - 1);
            rest >>= bits;
            field
        };
        let ratio = take(RATIO_BITS);
        let frequency_order = take(ORDER_BITS);
        let magnitude_order = take(ORDER_BITS);
        let later_gap_longer = take(1) == 1;
        let band = take(BAND_BITS);
        let lower_interval = take(LOWER_INTERVAL_BITS);
        let upper_interval = take(UPPER_INTERVAL_BITS);
        Fields {
            upper_interval,
            lower_interval,
            band,
            later_gap_longer,
            magnitude_order,
            frequency_order,
            ratio,
        }
    }
}

/// The triplets a query hashes from `points` (ordered by step, then bin),
/// in the order of their anchors: the reference's (`reference_triplets`),
/// or every candidate when the design keeps no quota on the query side.
pub fn triplets(points: &[EventPoint], profile: &Profile) -> Vec<Triplet> {
    let candidates = scored_candidates(points, profile);
    if profile.hash.query_quota {
        within_quota(&candidates, profile)
    } else {
        candidates.into_iter().map(|(triplet, _)| triplet).collect()
    }
}

/// The triplets the index holds of `points` (ordered by step, then bin),
/// in the order of their anchors: every anchor's, less those a second's
/// quota leaves out.
pub fn reference_triplets(points: &[EventPoint], profile: &Profile) -> Vec<Triplet> {
    within_quota(&scored_candidates(points, profile), profile)
}

/// Every anchor with each pair of its partners, when the three span
/// enough steps.
pub fn candidates(points: &[EventPoint], profile: &Profile) -> Vec<Triplet> {
    scored_candidates(points, profile)
        .into_iter()
        .map(|(triplet, _)| triplet)
        .collect()
}

/// `candidates`, each with the energy the quota ranks it by.
fn scored_candidates(points: &[EventPoint], profile: &Profile) -> Vec<(Triplet, f64)> {
    let mut triplets = Vec::new();
    for anchor in 0..points.len() {
        let partners = partners(points, anchor, lowest_partner_bin(points[anchor], profile));
        for (position, &second) in partners.iter().enumerate() {
            for &third in &partners[position + 1..] {
                let triplet = Triplet([points[anchor], second, third]);
                if triplet.span() >= MIN_SPAN_STEPS {
                    let energy = energy(triplet.0.map(|point| point.level));
                    triplets.push((triplet, energy));
                }
            }
        }
    }
    triplets
}

/// The first bin of the upper zone (`UPPER_ZONE_OCTAVES`).
pub fn upper_zone(profile: &Profile) -> u16 {
    (UPPER_ZONE_OCTAVES * profile.bins_per_octave) as u16
}

/// The lowest bin an anchor's partner may lie in: the upper zone's first
/// for an anchor in the zone under `Partners::UpperZone`, else any.
fn lowest_partner_bin(anchor: EventPoint, profile: &Profile) -> u16 {
    let zone = upper_zone(profile);
    match profile.hash.partners {
        Partners::UpperZone if anchor.bin >= zone => zone,
        Partners::Loudest | Partners::UpperZone => 0,
    }
}

/// Whether all three points lie in the upper zone.
pub fn wholly_upper(triplet: &Triplet, profile: &Profile) -> bool {
    let zone = upper_zone(profile);
    triplet.0.iter().all(|point| point.bin >= zone)
}

/// The loudest `PARTNERS` points at `lowest_bin` or above in the box after
/// `points[anchor]`, in order of time (then bin). Of equally loud points
/// the earlier, then the lower, is taken. A change of speed alters the
/// choice only where a partner crosses the box's far end, or the anchor or
/// a partner crosses `lowest_bin`.
fn partners(points: &[EventPoint], anchor: usize, lowest_bin: u16) -> Vec<EventPoint> {
    let from = points[anchor];
    let mut inside: Vec<EventPoint> = points[anchor + 1..]
        .iter()
        .take_while(|point| point.step - from.step <= BOX_STEPS)
        .filter(|point| {
            point.step > from.step
                && point.bin.abs_diff(from.bin) <= BOX_BINS
                && point.bin >= lowest_bin
        })
        .copied()
        .collect();
    inside.sort_by(|a, b| {
        b.level
            .total_cmp(&a.level)
            .then(a.step.cmp(&b.step))
            .then(a.bin.cmp(&b.bin))
    });
    inside.truncate(PARTNERS);
    inside.sort_by_key(|point| (point.step, point.bin));
    inside
}

/// `candidates` (in anchor order) less those their second's quota leaves
/// out: of the triplets whose anchors lie in one whole second, the
/// design's `quota` with the most energy stay, the earlier of equals (Six
/// & Leman 2014, §2.1). A second holding no more candidates than the
/// quota keeps them all, so a larger quota only adds triplets. Under
/// `Design::upper_reserve` the reserved slots are filled first, by the
/// second's most energetic triplets wholly in the upper zone, and the
/// rest by energy from the others; a second with fewer such triplets
/// gives the slots it cannot fill back to the others.
fn within_quota(candidates: &[(Triplet, f64)], profile: &Profile) -> Vec<Triplet> {
    let second = |triplet: &Triplet| profile.seconds(f64::from(triplet.0[0].step)) as u64;
    let quota = profile.hash.quota;
    let reserve = profile.hash.upper_reserve.min(quota);
    let mut kept = Vec::new();
    for same_second in candidates.chunk_by(|(a, _), (b, _)| second(a) == second(b)) {
        let mut ranked: Vec<usize> = (0..same_second.len()).collect();
        ranked.sort_by(|&a, &b| {
            same_second[b]
                .1
                .total_cmp(&same_second[a].1)
                .then(a.cmp(&b))
        });
        let mut chosen: Vec<usize> = ranked
            .iter()
            .copied()
            .filter(|&position| wholly_upper(&same_second[position].0, profile))
            .take(reserve)
            .collect();
        let reserved = chosen.len();
        for position in ranked {
            if chosen.len() == quota {
                break;
            }
            if !chosen[..reserved].contains(&position) {
                chosen.push(position);
            }
        }
        chosen.sort_unstable();
        kept.extend(chosen.into_iter().map(|position| same_second[position].0));
    }
    kept
}

#[cfg(test)]
mod tests {
    use super::*;

    const PROFILE: Profile = Profile::VERSION_0;

    fn point(step: u32, bin: u16, level: f32) -> EventPoint {
        EventPoint { step, bin, level }
    }

    fn triplet(points: [(u32, u16, f32); 3]) -> Triplet {
        Triplet(points.map(|(step, bin, level)| point(step, bin, level)))
    }

    /// The triplet played `slower` times slower (every time multiplied)
    /// and `bins` bins higher.
    fn played(original: &Triplet, slower: u32, bins: u16) -> Triplet {
        Triplet(original.0.map(|event| EventPoint {
            step: event.step * slower,
            bin: event.bin + bins,
            ..event
        }))
    }

    const EXAMPLE: [(u32, u16, f32); 3] = [(100, 128, -20.0), (165, 170, -12.0), (175, 112, -30.0)];

    #[test]
    fn a_hash_holds_its_fields_in_the_papers_order() {
        let fields = triplet(EXAMPLE).fields(&PROFILE);

        assert_eq!(
            fields,
            Fields {
                // |112 - 170| = 58 bins, |170 - 128| = 42 bins.
                upper_interval: 14,
                lower_interval: 10,
                // Bin 128 of 360 in eight bands of 45.
                band: 2,
                // 10 steps after 65.
                later_gap_longer: false,
                // m3 > m2: no; m3 > m1: no; m1 > m2: no.
                magnitude_order: 0b000,
                // f3 > f1: no; f3 > f2: no; f1 > f2: no.
                frequency_order: 0b000,
                // 65 / 75 of 63.
                ratio: 55,
            }
        );
        let hash = fields.pack();
        assert_eq!(hash, TripletHash(14 << 20 | 10 << 16 | 2 << 13 | 55));
        assert_eq!(hash.fields(), fields);
        assert_eq!(hash.bucket(), hash.0 >> 6);
        assert_eq!(hash.ratio(), 55);
        assert_eq!(HASH_BITS, 25);
    }

    #[test]
    fn the_orders_tell_which_point_is_louder_and_which_higher() {
        let fields = triplet([(0, 100, -30.0), (20, 90, -40.0), (60, 130, -10.0)]).fields(&PROFILE);

        // m3 > m2, m3 > m1, m1 > m2: all three.
        assert_eq!(fields.magnitude_order, 0b111);
        // f3 > f1, f3 > f2, f1 > f2: all three.
        assert_eq!(fields.frequency_order, 0b111);
        assert!(fields.later_gap_longer);
        // Equal is "not greater".
        let level = triplet([(0, 100, -30.0), (20, 100, -30.0), (60, 100, -30.0)]);
        assert_eq!(level.fields(&PROFILE).magnitude_order, 0b000);
        assert_eq!(level.fields(&PROFILE).frequency_order, 0b000);
    }

    #[test]
    fn a_change_of_tempo_leaves_the_hash_unchanged() {
        let original = triplet(EXAMPLE);

        // Half speed with the pitch kept: every time doubles.
        assert_eq!(
            played(&original, 2, 0).hash(&PROFILE),
            original.hash(&PROFILE)
        );
        assert_eq!(
            played(&original, 3, 0).hash(&PROFILE),
            original.hash(&PROFILE)
        );
    }

    #[test]
    fn a_change_of_pitch_within_the_band_leaves_the_hash_unchanged() {
        let original = triplet(EXAMPLE);

        // Bin 128 is in the band of bins 90-134.
        assert_eq!(
            played(&original, 1, 6).hash(&PROFILE),
            original.hash(&PROFILE)
        );
    }

    #[test]
    fn a_change_of_speed_leaves_the_hash_unchanged() {
        let original = triplet(EXAMPLE);

        // A turntable changes both: slower and lower, or faster and higher.
        assert_eq!(
            played(&original, 2, 6).hash(&PROFILE),
            original.hash(&PROFILE)
        );
    }

    #[test]
    fn a_change_of_level_leaves_the_hash_unchanged() {
        let original = triplet(EXAMPLE);
        let quieter = Triplet(original.0.map(|event| EventPoint {
            level: event.level - 17.5,
            ..event
        }));

        assert_eq!(quieter.hash(&PROFILE), original.hash(&PROFILE));
    }

    #[test]
    fn a_shift_across_a_band_edge_changes_the_band_alone() {
        let original = triplet(EXAMPLE);

        // Bin 128 + 7 = 135, the first bin of the next band.
        let shifted = played(&original, 1, 7).fields(&PROFILE);

        assert_eq!(
            shifted,
            Fields {
                band: 3,
                ..original.fields(&PROFILE)
            }
        );
    }

    #[test]
    fn the_ratio_is_rounded_to_one_of_64_levels() {
        assert_eq!(ratio_level(1, 2), 32);
        assert_eq!(ratio_level(50, 100), 32);
        assert_eq!(ratio_level(100, 100), 63);
        assert_eq!(ratio_level(1, 128), 0);
        assert_eq!(ratio_level(1, 126), 1);
        // 16 / 21 of 63 is 48 exactly.
        assert_eq!(ratio_level(16, 21), 48);
    }

    #[test]
    fn an_anchors_partners_are_the_two_loudest_points_of_its_box() {
        let points = [
            point(10, 100, -20.0),
            // In the box, quiet.
            point(20, 110, -40.0),
            // In the box, the loudest two.
            point(50, 60, -10.0),
            point(90, 150, -15.0),
            // Louder still, but 64 bins away, and 129 steps away.
            point(60, 164, -1.0),
            point(139, 100, -1.0),
        ];
        let mut sorted = points;
        sorted.sort_by_key(|point| (point.step, point.bin));

        let of_first: Vec<Triplet> = candidates(&sorted, &PROFILE)
            .into_iter()
            .filter(|triplet| triplet.0[0] == points[0])
            .collect();

        assert_eq!(of_first, [Triplet([points[0], points[2], points[3]])]);
    }

    #[test]
    fn a_point_of_the_anchors_own_step_is_no_partner_and_a_short_triplet_is_not_hashed() {
        let same_step = [
            point(10, 100, -20.0),
            point(10, 130, -5.0),
            point(40, 110, -9.0),
            point(70, 120, -9.0),
        ];
        // Each of the first two takes the two later points.
        assert_eq!(
            candidates(&same_step, &PROFILE),
            [
                Triplet([same_step[0], same_step[2], same_step[3]]),
                Triplet([same_step[1], same_step[2], same_step[3]]),
            ]
        );

        let short = [
            point(10, 100, -20.0),
            point(15, 110, -9.0),
            point(25, 120, -9.0),
        ];
        assert_eq!(candidates(&short, &PROFILE), []);
        let long_enough = [
            point(10, 100, -20.0),
            point(15, 110, -9.0),
            point(26, 120, -9.0),
        ];
        assert_eq!(candidates(&long_enough, &PROFILE).len(), 1);
    }

    #[test]
    fn a_second_keeps_its_twenty_most_energetic_fingerprints_in_anchor_order() {
        // 30 anchors in the first second, each louder than the one before,
        // all sharing two partners louder than any of them.
        let mut points: Vec<EventPoint> = (0..30)
            .map(|anchor| point(anchor * 2, 100, -50.0 + anchor as f32))
            .collect();
        points.push(point(100, 110, -5.0));
        points.push(point(120, 120, -5.0));

        let kept = triplets(&points, &PROFILE);

        // The partners' own triplets do not exist (one point follows the
        // first, none the second), so the anchors' are all there is.
        assert_eq!(candidates(&points, &PROFILE).len(), 30);
        assert_eq!(kept.len(), FINGERPRINTS_PER_SECOND);
        let anchors: Vec<u32> = kept.iter().map(|triplet| triplet.0[0].step).collect();
        let loudest_twenty: Vec<u32> = (10..30).map(|anchor| anchor * 2).collect();
        assert_eq!(anchors, loudest_twenty);
    }

    #[test]
    fn a_larger_quota_keeps_more_of_a_seconds_fingerprints_and_drops_none() {
        let mut points: Vec<EventPoint> = (0..30)
            .map(|anchor| point(anchor * 2, 100, -50.0 + anchor as f32))
            .collect();
        points.push(point(100, 110, -5.0));
        points.push(point(120, 120, -5.0));
        let quota = |quota| {
            reference_triplets(
                &points,
                &with(Design {
                    quota,
                    ..Design::VERSION_1
                }),
            )
        };

        let twenty = quota(20);
        let twenty_five = quota(25);
        assert_eq!(twenty, reference_triplets(&points, &PROFILE));
        assert_eq!(twenty_five.len(), 25);
        assert!(twenty.iter().all(|triplet| twenty_five.contains(triplet)));
        assert_eq!(quota(40), candidates(&points, &PROFILE));
        assert_eq!(quota(60), quota(40));
    }

    #[test]
    fn a_quota_counts_by_the_anchors_second_and_keeps_the_earlier_of_equals() {
        // Four equally loud anchors sharing two partners: steps 122-124
        // lie in the first second (125 steps), step 125 in the next.
        let mut points: Vec<EventPoint> = (122..126).map(|step| point(step, 100, -40.0)).collect();
        points.push(point(150, 110, -5.0));
        points.push(point(160, 120, -5.0));
        let capped = with(Design {
            quota: 1,
            ..Design::VERSION_0
        });
        let dense = with(Design {
            quota: 1,
            ..Design::VERSION_1
        });
        let anchors = |triplets: Vec<Triplet>| -> Vec<u32> {
            triplets.iter().map(|triplet| triplet.0[0].step).collect()
        };

        assert_eq!(candidates(&points, &PROFILE).len(), 4);
        assert_eq!(anchors(reference_triplets(&points, &capped)), [122, 125]);
        assert_eq!(anchors(triplets(&points, &capped)), [122, 125]);
        assert_eq!(anchors(reference_triplets(&points, &dense)), [122, 125]);
        assert_eq!(anchors(triplets(&points, &dense)), [122, 123, 124, 125]);
    }

    #[test]
    fn the_same_points_played_at_another_speed_give_the_same_hashes() {
        let original = [
            point(10, 100, -20.0),
            point(22, 140, -12.0),
            point(40, 95, -9.0),
            point(58, 120, -30.0),
            point(71, 101, -14.0),
        ];
        // Slower on a turntable: every time grows and every bin drops.
        // Here times double and bins drop by 5, which keeps every anchor
        // in its band and every partner in its box.
        let slower: Vec<EventPoint> = original
            .iter()
            .map(|event| point(event.step * 2, event.bin - 5, event.level))
            .collect();

        let hashes = |points: &[EventPoint]| -> Vec<TripletHash> {
            triplets(points, &PROFILE)
                .iter()
                .map(|triplet| triplet.hash(&PROFILE))
                .collect()
        };

        assert_eq!(hashes(&original).len(), 3);
        assert_eq!(hashes(&slower), hashes(&original));
    }

    fn with(design: Design) -> Profile {
        Profile {
            hash: design,
            ..PROFILE
        }
    }

    #[test]
    fn version_0s_design_keeps_its_text() {
        let version_0 = Design::VERSION_0.id();
        assert_eq!(
            version_0,
            "triplets-v0 partners=2/loudest box=128x63 span>=16 quota=20/s intervals=/4 bands=8 ratio=6bit"
        );
        assert_eq!(
            Design::VERSION_1.id(),
            format!("{version_0} query-quota=none")
        );
        assert_eq!(
            Design {
                quota: 40,
                ..Design::VERSION_1
            }
            .id(),
            format!(
                "{} query-quota=none",
                version_0.replace("quota=20/s", "quota=40/s")
            )
        );
        let mut variant = Design::VERSION_0;
        variant.query_quota = false;
        variant.neighbours = Neighbours::IntervalsAndBand;
        assert_eq!(
            variant.id(),
            format!("{version_0} query-quota=none neighbours=intervals,band+-9")
        );
    }

    #[test]
    fn version_0_flags_no_neighbours_and_reads_its_own_bucket() {
        let hash = triplet(EXAMPLE).hash(&PROFILE);

        assert_eq!(hash.0 >> HASH_BITS, 0);
        assert_eq!(hash.buckets().collect::<Vec<_>>(), [hash.bucket()]);
    }

    #[test]
    fn an_interval_at_a_class_edge_reads_the_next_class_too() {
        // Anchors at bin 100 lie 10 bins inside band 2, so only intervals
        // are flagged.
        let intervals = with(Design {
            neighbours: Neighbours::IntervalsAndBand,
            ..Design::VERSION_0
        });
        // |f2 - f1| = 40, class 10 at its lower edge; |f3 - f2| = 43,
        // class 10 at its upper edge.
        let edges = triplet([(100, 100, -20.0), (150, 140, -12.0), (175, 183, -30.0)]);
        let hash = edges.hash(&intervals);

        assert_eq!(hash.bucket(), edges.hash(&PROFILE).bucket());
        assert_eq!(hash.fields(), edges.fields(&PROFILE));
        let read: Vec<u32> = hash.buckets().collect();
        assert_eq!(read.len(), 4);
        assert_eq!(read[0], hash.bucket());
        // One bin of error on either partner moves an interval across the
        // edge; every such twin's bucket is read.
        for (second, third) in [(139, 183), (140, 184), (139, 184)] {
            let twin = triplet([(100, 100, -20.0), (150, second, -12.0), (175, third, -30.0)]);
            assert!(read.contains(&twin.hash(&PROFILE).bucket()));
        }
        // Inside a class, nothing more is read.
        let inside = triplet([(100, 100, -20.0), (150, 141, -12.0), (175, 183, -30.0)]);
        assert_eq!(inside.hash(&intervals).buckets().count(), 1);
    }

    #[test]
    fn a_class_beyond_its_field_is_never_read() {
        // Anchors at bin 100 lie 10 bins inside band 2, so only intervals
        // are flagged.
        let intervals = with(Design {
            neighbours: Neighbours::IntervalsAndBand,
            ..Design::VERSION_0
        });
        // |f2 - f1| = 63, the lower field's last class at its upper edge;
        // |f3 - f2| = 0, the upper field's first class at its lower edge.
        let widest = triplet([(100, 100, -20.0), (150, 163, -12.0), (175, 163, -30.0)]);

        assert_eq!(widest.hash(&intervals).buckets().count(), 1);
    }

    #[test]
    fn an_anchor_near_a_band_edge_reads_the_next_band_too() {
        let band = with(Design {
            neighbours: Neighbours::IntervalsAndBand,
            ..Design::VERSION_0
        });
        // Bands of 45 bins: bin 37 is 8 bins below band 1, bin 53 is 8 bins
        // above band 1's first, bin 22 is 22 bins from either edge, and
        // bin 12 lies in the first band.
        let anchored = |bin: u16| {
            triplet([
                (100, bin, -20.0),
                (150, bin - 5, -12.0),
                (175, bin - 10, -30.0),
            ])
            .hash(&band)
        };
        let bands = |hash: TripletHash| -> Vec<u32> {
            hash.buckets()
                .map(|bucket| TripletHash(bucket << RATIO_BITS).fields().band)
                .collect()
        };

        assert_eq!(bands(anchored(37)), [0, 1]);
        assert_eq!(bands(anchored(53)), [1, 0]);
        assert_eq!(bands(anchored(22)), [0]);
        assert_eq!(bands(anchored(12)), [0]);
        assert_eq!(bands(anchored(355)), [7]);
        assert_eq!(bands(anchored(318)), [7, 6]);
    }

    #[test]
    fn an_upper_anchor_takes_its_partners_from_the_upper_zone_under_the_zone_design() {
        let zone = with(Design {
            partners: Partners::UpperZone,
            ..Design::VERSION_1
        });
        assert_eq!(upper_zone(&PROFILE), 216);
        let points = [
            // An anchor in the zone, with the box's two loudest below it.
            point(10, 230, -20.0),
            point(30, 180, -5.0),
            point(40, 215, -6.0),
            // Quieter, in the zone.
            point(50, 216, -15.0),
            point(70, 260, -18.0),
        ];
        let of_first = |profile: &Profile| -> Vec<Triplet> {
            candidates(&points, profile)
                .into_iter()
                .filter(|triplet| triplet.0[0] == points[0])
                .collect()
        };

        assert_eq!(
            of_first(&PROFILE),
            [Triplet([points[0], points[1], points[2]])]
        );
        assert_eq!(
            of_first(&zone),
            [Triplet([points[0], points[3], points[4]])]
        );
        // An anchor below the zone still reaches into it: bin 215's box
        // holds bins 216 and 260, and it takes them under either design.
        let below = |profile: &Profile| -> Vec<Triplet> {
            candidates(&points, profile)
                .into_iter()
                .filter(|triplet| triplet.0[0] == points[2])
                .collect()
        };
        assert_eq!(below(&zone), below(&PROFILE));
        assert_eq!(below(&zone), [Triplet([points[2], points[3], points[4]])]);
    }

    #[test]
    fn a_reserve_gives_its_slots_to_the_loudest_upper_triplets_and_adds_none() {
        // 30 anchors in the first second sharing two loud partners at
        // bins 230 and 250: the even ones at bin 200, louder than any odd
        // one; the odd ones at bin 240, so that their triplets lie wholly
        // in the upper zone.
        let mut points: Vec<EventPoint> = (0..30)
            .map(|anchor| {
                let (bin, level) = if anchor % 2 == 0 {
                    (200, -30.0)
                } else {
                    (240, -60.0 + anchor as f32)
                };
                point(anchor * 2, bin, level)
            })
            .collect();
        points.push(point(100, 230, -5.0));
        points.push(point(120, 250, -5.0));
        let reserved = |upper_reserve| {
            reference_triplets(
                &points,
                &with(Design {
                    upper_reserve,
                    ..Design::VERSION_1
                }),
            )
        };
        let upper = |triplets: &[Triplet]| -> Vec<u32> {
            triplets
                .iter()
                .filter(|triplet| wholly_upper(triplet, &PROFILE))
                .map(|triplet| triplet.0[0].step)
                .collect()
        };

        // Without a reserve the 15 louder lower anchors and the 5 loudest
        // upper ones fill the 20 slots.
        assert_eq!(upper(&reserved(0)), [42, 46, 50, 54, 58]);
        // A reserve of 8 keeps the 8 loudest upper ones, and the quota's
        // count.
        let eight = reserved(8);
        assert_eq!(eight.len(), FINGERPRINTS_PER_SECOND);
        assert_eq!(upper(&eight), [30, 34, 38, 42, 46, 50, 54, 58]);
        // Every lower triplet kept is among the loudest of the lower ones.
        assert_eq!(eight.len() - upper(&eight).len(), 12);
        // A reserve larger than the quota takes the whole quota.
        assert_eq!(upper(&reserved(25)).len(), 15);
        assert_eq!(reserved(25).len(), FINGERPRINTS_PER_SECOND);
    }

    #[test]
    fn a_reserve_or_a_zone_names_itself_in_the_design() {
        let design = Design {
            quota: 40,
            partners: Partners::UpperZone,
            upper_reserve: 8,
            ..Design::VERSION_1
        };

        assert!(
            design
                .id()
                .ends_with(" query-quota=none partners-upper-zone>=3oct upper-reserve=8/s>=3oct")
        );
        assert_ne!(design.selection(), Design::VERSION_1.selection());
        assert_eq!(Design::VERSION_0.selection(), Design::VERSION_1.selection());
    }

    #[test]
    fn a_query_without_its_quota_hashes_every_candidate() {
        let mut points: Vec<EventPoint> = (0..30)
            .map(|anchor| point(anchor * 2, 100, -50.0 + anchor as f32))
            .collect();
        points.push(point(100, 110, -5.0));
        points.push(point(120, 120, -5.0));
        let dense = with(Design {
            query_quota: false,
            ..Design::VERSION_0
        });

        assert_eq!(triplets(&points, &dense).len(), 30);
        assert_eq!(
            reference_triplets(&points, &dense).len(),
            FINGERPRINTS_PER_SECOND
        );
        assert_eq!(
            triplets(&points, &PROFILE),
            reference_triplets(&points, &PROFILE)
        );
    }

    #[test]
    fn an_event_point_reads_a_stored_peak() {
        let peak = Peak {
            frame: 1234.0,
            bin: 77.0,
            magnitude: LEVEL_ORIGIN_DB - 12.5,
        };

        assert_eq!(EventPoint::from(&peak), point(1234, 77, -12.5));
    }

    /// The time-order bit says `t3 - t2 > t2 - t1`, that is `2 p < w` for
    /// `p = t2 - t1` and `w = t3 - t1`; the ratio's level `round(63 p / w)`
    /// is at most 31 exactly when `126 p + w < 64 w`, the same condition.
    /// So the bit is a function of the ratio, and the 25 bits of a hash
    /// hold at most 24 bits of information (session 111, step 4a). Every span a
    /// triplet can have, and every place of its middle point after the
    /// anchor (a partner always lies after the anchor; it may share the
    /// third point's step).
    #[test]
    fn the_time_order_bit_is_the_ratio_at_most_31() {
        for whole in MIN_SPAN_STEPS..=BOX_STEPS {
            for part in 1..=whole {
                let fields = triplet([(0, 100, -5.0), (part, 110, -6.0), (whole, 120, -7.0)])
                    .fields(&PROFILE);
                assert_eq!(
                    fields.later_gap_longer,
                    fields.ratio <= 31,
                    "t2 - t1 = {part}, t3 - t1 = {whole}, ratio {}",
                    fields.ratio
                );
            }
        }
    }

    /// The bit is part of a bucket, and `Index::near` reads only the
    /// buckets `TripletHash::buckets` names, so a near lookup reads the ratios
    /// within its window on its own side of the levels 31 and 32 only: a
    /// query at level 30 or 31 never meets a posting at 32 or 33 that
    /// agrees in every other field, and the reverse, though the window of
    /// ±2 levels spans them.
    #[test]
    fn a_near_lookup_does_not_cross_from_level_31_to_32() {
        let at = |part: u32| triplet([(0, 100, -5.0), (part, 110, -6.0), (64, 120, -7.0)]);
        let (below, above) = (at(31).hash(&PROFILE), at(33).hash(&PROFILE));
        assert_eq!((below.ratio(), above.ratio()), (31, 32));
        // The buckets differ in the time-order bit alone.
        assert_eq!((below.bucket() ^ above.bucket()).count_ones(), 1);
    }
}
