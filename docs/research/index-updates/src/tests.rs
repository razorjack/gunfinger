use super::*;
use gunfinger_core::{
    index::Posting,
    library::{Asset, Timestamp},
    peaks::Peak,
    store::RecordHeader,
};

fn record(path: &str) -> PeakRecord {
    PeakRecord {
        header: RecordHeader {
            profile: String::new(),
            source: Asset {
                path: path.into(),
                size: 0,
                modified: Timestamp {
                    seconds: 0,
                    nanos: 0,
                },
            },
            duration_seconds: 4.,
        },
        peaks: [1., 3., 3., 90., 92.]
            .into_iter()
            .map(|frame| Peak {
                frame,
                bin: 20.,
                magnitude: 1.,
            })
            .collect(),
    }
}

#[test]
fn reverse_merge_interleaves_ids_and_preserves_duplicate_frames() {
    let (updated, counts) = update::apply(
        prepared(&[record("b"), record("d")]).unwrap(),
        &[],
        &[record("e"), record("a"), record("c")],
    )
    .unwrap();
    let raw = updated.posting_lists().find(|p| !p.is_empty()).unwrap();
    let expected: Vec<_> = (0..5)
        .flat_map(|i| [1, 1, 90].map(|f| Posting::pack(AssetId(i), f)))
        .collect();
    assert_eq!(raw, expected);
    assert_eq!(counts["renumbered"], 6);
}

#[test]
fn remove_last_record_and_insert_again() {
    let (empty, _) = update::apply(prepared(&[record("b")]).unwrap(), &["b"], &[]).unwrap();
    assert!(empty.assets().is_empty() && empty.posting_lists().all(|l| l.is_empty()));
    let (new, _) = update::apply(empty, &[], &[record("a")]).unwrap();
    assert_eq!(new.posting_count(), 3);
}

#[test]
fn reset_policy_when_rank_rounds_to_zero() {
    let initial = prepared(&[record("a")]).unwrap();
    let h = PairHash(initial.posting_lists().position(|l| !l.is_empty()).unwrap() as u32);
    let hidden = initial.skipping_hashes(&[h]);
    assert!(hidden.scanned_postings(h).is_empty());
    let (new, _) = update::apply(hidden, &[], &[record("b")]).unwrap();
    assert_eq!(new.scanned_postings(h).len(), 6);
}

fn fault(change: impl FnOnce(Index) -> Index) {
    let records = [record("a"), record("b")];
    let wrong = change(prepared(&records).unwrap());
    inventory(&wrong, &prepared(&records).unwrap(), &records);
}

#[test]
#[should_panic(expected = "raw postings")]
fn reject_wrong_order() {
    fault(|mut index| {
        index.edit_parts().2.swap(0, 2);
        index
    });
}

#[test]
#[should_panic(expected = "raw postings")]
fn reject_lost_duplicate() {
    fault(|mut index| {
        let (_, offsets, list) = index.edit_parts();
        list.remove(0);
        for end in offsets {
            *end = end.saturating_sub(1);
        }
        index
    });
}

#[test]
#[should_panic(expected = "scan slice")]
fn reject_wrong_scan_with_identical_raw_lists() {
    fault(|index| {
        let h = PairHash(index.posting_lists().position(|l| !l.is_empty()).unwrap() as u32);
        index.skipping_hashes(&[h])
    });
}

#[test]
#[should_panic(expected = "raw postings")]
fn reject_stale_local_id() {
    fault(|mut index| {
        index.edit_parts().2[0] = Posting::pack(AssetId(1), 1);
        index
    });
}

#[test]
fn replacing_the_first_file_moves_each_survivor_twice() {
    // All postings share a hash. Each surviving posting moves three places
    // left during compaction and three places right during insertion.
    let index = prepared(&[record("a"), record("b"), record("c")]).unwrap();
    let (_, counts) = update::apply(index, &[], &[record("a")]).unwrap();
    assert_eq!(counts["renumbered"], 0);
    assert_eq!(counts["compact_writes"], 6);
    assert_eq!(counts["merge_writes"], 6);
    assert_eq!(counts["initialized"], 3);
}
