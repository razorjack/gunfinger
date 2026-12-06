//! How specific a hash is over an index's postings (brief 96, step 4):
//! how many of its values are used, how the postings crowd into the
//! fullest, and how many bits the hash carries in effect. For the
//! invariant engine a value is the whole 25-bit triplet hash (bucket and
//! ratio); for the ladder, its pair hash. Read from an index; nothing is
//! written but the report.

use gunfinger_core::index::Index as LadderIndex;
use gunfinger_core::invariant::Index;
use serde::Serialize;

/// The postings of each used value of a hash with `bits` bits.
#[derive(Debug, Serialize, PartialEq)]
pub struct Specificity {
    pub bits: u32,
    pub values_used: u64,
    pub share_of_values_used: f64,
    pub postings: u64,
    /// Postings per used value: mean, median, 99th percentile (nearest
    /// rank: the smallest count at or above which a share `q` of the used
    /// values lie), largest.
    pub mean_per_value: f64,
    pub median_per_value: u64,
    pub p99_per_value: u64,
    pub largest_per_value: u64,
    /// The share of all postings held by the fullest 1% and 10% of the
    /// used values.
    pub share_in_fullest_1_percent: f64,
    pub share_in_fullest_10_percent: f64,
    /// Shannon's entropy of the value of a posting drawn at random, in bits.
    pub entropy_bits: f64,
    /// The collision entropy, `-log2(sum p^2)`: the bits that decide how
    /// many postings an exact lookup of a value drawn like the postings
    /// reads, `postings / 2^bits`.
    pub collision_bits: f64,
    /// That expected read, `sum n^2 / postings`: an exact lookup's, without
    /// the invariant engine's window of ratios.
    pub postings_per_exact_lookup: f64,
}

impl Specificity {
    /// From the posting count of every used value (unused values may be
    /// given as zeros) of a hash of `bits` bits.
    pub fn of(bits: u32, counts: impl IntoIterator<Item = u64>) -> Specificity {
        let mut used: Vec<u64> = counts.into_iter().filter(|&count| count > 0).collect();
        used.sort_unstable_by(|a, b| b.cmp(a));
        let postings: u64 = used.iter().sum();
        let total = postings.max(1) as f64;
        let in_fullest = |percent: f64| {
            let values = ((used.len() as f64) * percent / 100.0).ceil() as usize;
            used.iter().take(values).sum::<u64>() as f64 / total
        };
        let (mut entropy, mut squares) = (0.0_f64, 0.0_f64);
        for &count in &used {
            let p = count as f64 / total;
            entropy -= p * p.log2();
            squares += p * p;
        }
        // Nearest rank: the value at rank ceil(q n) in increasing order,
        // which in `used`'s decreasing order is index n - ceil(q n).
        let quantile = |q: f64| -> u64 {
            let n = used.len();
            let rank = ((q * n as f64).ceil() as usize).clamp(1, n.max(1));
            used.get(n.saturating_sub(rank)).copied().unwrap_or(0)
        };
        Specificity {
            bits,
            values_used: used.len() as u64,
            share_of_values_used: used.len() as f64 / (1_u64 << bits) as f64,
            postings,
            mean_per_value: if used.is_empty() {
                0.0
            } else {
                postings as f64 / used.len() as f64
            },
            median_per_value: quantile(0.5),
            p99_per_value: quantile(0.99),
            largest_per_value: used.first().copied().unwrap_or(0),
            share_in_fullest_1_percent: in_fullest(1.0),
            share_in_fullest_10_percent: in_fullest(10.0),
            entropy_bits: entropy,
            collision_bits: if squares > 0.0 { -squares.log2() } else { 0.0 },
            postings_per_exact_lookup: squares * postings as f64,
        }
    }
}

/// The invariant index's triplet hashes: each bucket's postings are in
/// ratio order, so each run of one ratio is one value.
pub fn of_invariant(index: &Index) -> Specificity {
    let mut counts = Vec::new();
    for bucket in index.buckets() {
        let mut run: Option<(u32, u64)> = None;
        for posting in bucket {
            run = match run {
                Some((ratio, count)) if ratio == posting.ratio() => Some((ratio, count + 1)),
                Some((_, count)) => {
                    counts.push(count);
                    Some((posting.ratio(), 1))
                }
                None => Some((posting.ratio(), 1)),
            };
        }
        if let Some((_, count)) = run {
            counts.push(count);
        }
    }
    Specificity::of(gunfinger_core::invariant::hash::HASH_BITS, counts)
}

/// The ladder index's pair hashes: one posting list per value.
pub fn of_ladder(index: &LadderIndex) -> Specificity {
    Specificity::of(
        gunfinger_core::hash::HASH_BITS,
        index.posting_lists().map(|list| list.len() as u64),
    )
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn evenly_used_values_carry_their_bits() {
        let even = Specificity::of(4, vec![3; 16]);
        assert_eq!(even.values_used, 16);
        assert_eq!(even.share_of_values_used, 1.0);
        assert!((even.entropy_bits - 4.0).abs() < 1e-12);
        assert!((even.collision_bits - 4.0).abs() < 1e-12);
        // 48 postings over 16 values: an exact lookup reads 3.
        assert!((even.postings_per_exact_lookup - 3.0).abs() < 1e-12);
        assert_eq!(even.median_per_value, 3);
    }

    #[test]
    fn crowded_values_carry_fewer_bits_and_cost_more_reads() {
        // One value of 91 postings beside 9 of one each, in 4 bits.
        let mut counts = vec![91];
        counts.extend([1; 9]);
        counts.extend([0; 6]);
        let crowded = Specificity::of(4, counts);
        assert_eq!(crowded.values_used, 10);
        assert_eq!(crowded.postings, 100);
        assert_eq!(crowded.largest_per_value, 91);
        // The fullest 1% and 10% of 10 values are both the first.
        assert!((crowded.share_in_fullest_1_percent - 0.91).abs() < 1e-12);
        assert!((crowded.share_in_fullest_10_percent - 0.91).abs() < 1e-12);
        assert!(crowded.entropy_bits < f64::from(crowded.bits));
        assert!(crowded.collision_bits < crowded.entropy_bits);
        // (91^2 + 9) / 100.
        assert!((crowded.postings_per_exact_lookup - 82.9).abs() < 1e-9);
    }

    #[test]
    fn quantiles_take_the_nearest_rank() {
        let two = Specificity::of(4, vec![1, 100]);
        assert_eq!(two.median_per_value, 1);
        assert_eq!(two.p99_per_value, 100);
        // 1..=100: the median is the 50th smallest, the 99th percentile the
        // 99th.
        let hundred = Specificity::of(8, (1..=100).collect::<Vec<u64>>());
        assert_eq!(hundred.median_per_value, 50);
        assert_eq!(hundred.p99_per_value, 99);
        assert_eq!(hundred.largest_per_value, 100);
    }

    #[test]
    fn no_postings_give_zeros() {
        let empty = Specificity::of(4, Vec::new());
        assert_eq!(empty.values_used, 0);
        assert_eq!(empty.mean_per_value, 0.0);
        assert_eq!(empty.median_per_value, 0);
        assert_eq!(empty.entropy_bits, 0.0);
        assert_eq!(empty.postings_per_exact_lookup, 0.0);
    }
}
