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

/// Partners per anchor. With more than two, an anchor gives a fingerprint
/// for every pair of them.
pub const PARTNERS: usize = 2;
/// The box an anchor's partners lie in: this many steps after it at most
/// (1.02 s), and this many bins above or below it at most.
pub const BOX_STEPS: u32 = 128;
pub const BOX_BINS: u16 = 63;
/// A triplet spanning fewer steps is not hashed: one step of error would
/// move its ratio by more than the lookup's window.
pub const MIN_SPAN_STEPS: u32 = 16;
/// Fingerprints kept per whole second of anchor time, the upper end of
/// the 2014 paper's range.
pub const FINGERPRINTS_PER_SECOND: usize = 20;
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

// Both partners lie within `BOX_BINS` of the anchor, so they are at most
// twice that apart.
const _: () = assert!(BOX_BINS / INTERVAL_CLASS_BINS < 1 << LOWER_INTERVAL_BITS);
const _: () = assert!(2 * BOX_BINS / INTERVAL_CLASS_BINS < 1 << UPPER_INTERVAL_BITS);
const _: () = assert!(BANDS <= 1 << BAND_BITS);

/// The hash design as reports record it: results made under another design
/// are not comparable.
pub fn design() -> String {
    format!(
        "triplets-v0 partners={PARTNERS}/loudest box={BOX_STEPS}x{BOX_BINS} span>={MIN_SPAN_STEPS} quota={FINGERPRINTS_PER_SECOND}/s intervals=/{INTERVAL_CLASS_BINS} bands={BANDS} ratio={RATIO_BITS}bit"
    )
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
            band: (usize::from(f1) * BANDS / profile.bins) as u32,
            later_gap_longer: t3 - t2 > t2 - t1,
            magnitude_order: order(m3 > m2, m3 > m1, m1 > m2),
            frequency_order: order(f3 > f1, f3 > f2, f1 > f2),
            ratio: ratio_level(t2 - t1, t3 - t1),
        }
    }

    pub fn hash(&self, profile: &Profile) -> TripletHash {
        self.fields(profile).pack()
    }

    /// The sum of the three points' energies, 1 for a full-scale sinusoid.
    fn energy(&self) -> f64 {
        self.0
            .iter()
            .map(|point| 10.0_f64.powf(f64::from(point.level) / 10.0))
            .sum()
    }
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
    /// Everything above the ratio: what a near-exact lookup matches
    /// exactly.
    pub fn bucket(self) -> u32 {
        self.0 >> RATIO_BITS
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

/// The triplets of `points` (ordered by step, then bin) that are hashed,
/// in the order of their anchors: every anchor's, less those a second's
/// quota leaves out.
pub fn triplets(points: &[EventPoint], profile: &Profile) -> Vec<Triplet> {
    within_quota(&candidates(points), profile)
}

/// Every anchor with each pair of its partners, when the three span
/// enough steps.
pub fn candidates(points: &[EventPoint]) -> Vec<Triplet> {
    let mut triplets = Vec::new();
    for anchor in 0..points.len() {
        let partners = partners(points, anchor);
        for (position, &second) in partners.iter().enumerate() {
            for &third in &partners[position + 1..] {
                let triplet = Triplet([points[anchor], second, third]);
                if triplet.span() >= MIN_SPAN_STEPS {
                    triplets.push(triplet);
                }
            }
        }
    }
    triplets
}

/// The loudest `PARTNERS` points in the box after `points[anchor]`, in
/// order of time (then bin). Of equally loud points the earlier, then the
/// lower, is taken. A change of speed alters the choice only where a
/// partner crosses the box's far end.
fn partners(points: &[EventPoint], anchor: usize) -> Vec<EventPoint> {
    let from = points[anchor];
    let mut inside: Vec<EventPoint> = points[anchor + 1..]
        .iter()
        .take_while(|point| point.step - from.step <= BOX_STEPS)
        .filter(|point| point.step > from.step && point.bin.abs_diff(from.bin) <= BOX_BINS)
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
/// `FINGERPRINTS_PER_SECOND` with the most energy stay, the earlier of
/// equals (Six & Leman 2014, §2.1).
fn within_quota(candidates: &[Triplet], profile: &Profile) -> Vec<Triplet> {
    let second = |triplet: &Triplet| profile.seconds(f64::from(triplet.0[0].step)) as u64;
    let mut kept = Vec::new();
    for same_second in candidates.chunk_by(|a, b| second(a) == second(b)) {
        let mut ranked: Vec<usize> = (0..same_second.len()).collect();
        ranked.sort_by(|&a, &b| {
            same_second[b]
                .energy()
                .total_cmp(&same_second[a].energy())
                .then(a.cmp(&b))
        });
        ranked.truncate(FINGERPRINTS_PER_SECOND);
        ranked.sort_unstable();
        kept.extend(ranked.into_iter().map(|position| same_second[position]));
    }
    kept
}

#[cfg(test)]
mod tests {
    use super::*;

    const PROFILE: Profile = Profile::Q_OF_72_BINS;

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

        let of_first: Vec<Triplet> = candidates(&sorted)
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
            candidates(&same_step),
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
        assert_eq!(candidates(&short), []);
        let long_enough = [
            point(10, 100, -20.0),
            point(15, 110, -9.0),
            point(26, 120, -9.0),
        ];
        assert_eq!(candidates(&long_enough).len(), 1);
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
        assert_eq!(candidates(&points).len(), 30);
        assert_eq!(kept.len(), FINGERPRINTS_PER_SECOND);
        let anchors: Vec<u32> = kept.iter().map(|triplet| triplet.0[0].step).collect();
        let loudest_twenty: Vec<u32> = (10..30).map(|anchor| anchor * 2).collect();
        assert_eq!(anchors, loudest_twenty);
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

    #[test]
    fn an_event_point_reads_a_stored_peak() {
        let peak = Peak {
            frame: 1234.0,
            bin: 77.0,
            magnitude: LEVEL_ORIGIN_DB - 12.5,
        };

        assert_eq!(EventPoint::from(&peak), point(1234, 77, -12.5));
    }
}
