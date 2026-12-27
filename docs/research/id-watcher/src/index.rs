use gunfinger_core::{hash::PairHash, index::Index, search::SKIPPED_SHARE};
use serde_json::{Value, json};

pub fn cut(lengths: &mut [usize]) -> usize {
    lengths.sort_unstable_by(|a, b| b.cmp(a));
    let rank = (SKIPPED_SHARE * lengths.len() as f64).round() as usize;
    lengths.get(rank).copied().unwrap_or(0)
}

pub fn audit(index: &Index, policy: Option<&[PairHash]>) -> (Value, Vec<PairHash>) {
    let lists: Vec<_> = index
        .posting_lists()
        .enumerate()
        .filter(|(_, list)| !list.is_empty())
        .map(|(i, list)| (i as u32, list.len()))
        .collect();
    let cutoff = cut(&mut lists.iter().map(|(_, n)| *n).collect::<Vec<_>>());
    let mut skipped = Vec::new();
    for &(id, len) in &lists {
        let hash = PairHash(id);
        let omit = match policy {
            None => len > cutoff,
            Some(hashes) => hashes.binary_search_by_key(&id, |h| h.0).is_ok(),
        };
        let scanned = index.scanned_postings(hash);
        assert_eq!(index.postings(hash).len(), len);
        assert_eq!(scanned.is_empty(), omit);
        if omit {
            skipped.push(hash);
        } else {
            assert_eq!(scanned, index.postings(hash));
        }
    }
    let ids: Vec<_> = skipped.iter().map(|h| h.0).collect();
    let keys: Vec<_> = index.assets().iter().map(|a| &a.path).collect();
    (json!({"keys":keys,"lists":lists,"skipped":ids}), skipped)
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn retain_the_whole_boundary_tie() {
        let mut lengths = vec![1; 200];
        lengths[..4].copy_from_slice(&[4, 6, 4, 4]);
        assert_eq!(cut(&mut lengths), 4);
        assert_eq!(cut(&mut [3, 1]), 3);
        assert_eq!(cut(&mut []), 0);
    }
}
