use gunfinger_core::{
    hash::PairHash,
    identify::Method,
    index::{AssetId, HashedRecord, Index, IndexError, IndexedAsset, MAX_ASSETS, Posting},
    store::PeakRecord,
};
use serde_json::{Value, json};
use std::collections::BTreeMap;

#[derive(Default)]
struct Work {
    kept: usize,
    renumbered: usize,
    compact_writes: usize,
    merge_writes: usize,
    expanded_offsets: usize,
}

// Stable keys sort in the same order before and after the edit. A missing
// destination discards the old record, including on a same-key replacement.
fn compact(
    offsets: &mut [u32],
    postings: &mut Vec<Posting>,
    destinations: &[Option<AssetId>],
    work: &mut Work,
) {
    let mut start = 0;
    for end in &mut offsets[1..] {
        let limit = *end as usize;
        for i in start..limit {
            let p = postings[i];
            if let Some(id) = destinations[p.asset().0 as usize] {
                let changed = id != p.asset();
                work.renumbered += usize::from(changed);
                if changed || i != work.kept {
                    postings[work.kept] = Posting::pack(id, p.frame());
                    work.compact_writes += 1;
                }
                work.kept += 1;
            }
        }
        start = limit;
        *end = work.kept as u32;
    }
    postings.truncate(work.kept);
}

// Merge backwards. Unread old postings precede the output cursor by the
// number of incoming postings still to insert. Old and new IDs are disjoint.
fn insert(
    offsets: &mut [u32],
    postings: &mut Vec<Posting>,
    incoming: &[(PairHash, Posting)],
    work: &mut Work,
) -> Result<(), IndexError> {
    let total = postings.len() + incoming.len();
    u32::try_from(total).map_err(|_| IndexError::TooManyPostings)?;
    if incoming.is_empty() {
        return Ok(());
    }
    postings.resize(total, incoming[0].1);
    let mut old = work.kept;
    let mut new = incoming.len();
    for h in (0..offsets.len() - 1).rev() {
        if new == 0 {
            break;
        }
        work.expanded_offsets += 1;
        offsets[h + 1] = (old + new) as u32;
        let start = offsets[h] as usize;
        while new > 0 && incoming[new - 1].0.0 as usize == h {
            let p = incoming[new - 1].1;
            if old > start && postings[old - 1].asset() > p.asset() {
                old -= 1;
                postings[old + new] = postings[old];
                work.merge_writes += 1;
            } else {
                new -= 1;
                postings[old + new] = p;
            }
        }
        if new > 0 {
            postings.copy_within(start..old, start + new);
            work.merge_writes += old - start;
            old = start;
        }
    }
    assert_eq!(new, 0);
    Ok(())
}

pub fn apply(
    mut index: Index,
    remove: &[&str],
    put: &[PeakRecord],
) -> Result<(Index, Value), IndexError> {
    let (assets, offsets, postings) = index.edit_parts();
    let mut next = BTreeMap::new();
    for (i, asset) in assets.iter().enumerate() {
        next.insert(asset.path.as_str(), (Some(i), asset.duration_seconds));
    }
    for key in remove {
        assert!(next.remove(key).is_some());
    }
    for record in put {
        let header = &record.header;
        next.insert(&header.source.path, (None, header.duration_seconds));
    }
    if next.len() > MAX_ASSETS {
        return Err(IndexError::TooManyAssets);
    }
    let mut destinations = vec![None; assets.len()];
    let mut updated = Vec::with_capacity(next.len());
    for (path, (prior, duration_seconds)) in next {
        if let Some(i) = prior {
            destinations[i] = Some(AssetId(updated.len() as u32));
        }
        updated.push(IndexedAsset {
            path: path.into(),
            duration_seconds,
        });
    }
    *assets = updated;
    let mut incoming = Vec::new();
    for record in put {
        let i = assets
            .binary_search_by(|a| a.path.cmp(&record.header.source.path))
            .map_err(|_| IndexError::Changed)?;
        let pairs = HashedRecord::new(record)?.into_pairs();
        incoming.extend(
            pairs
                .into_iter()
                .map(|(h, frame)| (h, Posting::pack(AssetId(i as u32), frame))),
        );
    }
    // Preserve pair emission order within each file, including equal frames.
    incoming.sort_by_key(|(h, p)| (h.0, p.asset()));
    let mut work = Work::default();
    let before = postings.len();
    let capacity = postings.capacity();
    compact(offsets, postings, &destinations, &mut work);
    insert(offsets, postings, &incoming, &mut work)?;
    let counts = json!({
        "records_kept": destinations.iter().flatten().count(), "hashed": put.len(),
        "compact_offsets": offsets.len()-1, "expanded_offsets": work.expanded_offsets,
        "initialized": incoming.len(),
        "kept": work.kept, "removed": before-work.kept, "inserted": incoming.len(),
        "renumbered": work.renumbered, "compact_writes": work.compact_writes,
        "merge_writes": work.merge_writes, "before_capacity": capacity,
        "capacity": postings.capacity(), "delta_bytes": incoming.capacity()*size_of::<(PairHash, Posting)>(),
    });
    drop(incoming);
    Ok((Method::Fitted.matcher().index(index), counts))
}
