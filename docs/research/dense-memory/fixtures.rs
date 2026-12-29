use gunfinger_core::hash::{PairHash, for_each_pair};
use gunfinger_core::identify::{Method, Mode, PreparedIndex};
use gunfinger_core::index::{HashedRecord, Index};
use gunfinger_core::library::{Asset, Timestamp};
use gunfinger_core::peaks::{Peak, extract_peaks};
use gunfinger_core::profile::Profile;
use gunfinger_core::store::{PeakRecord, RecordHeader};
use std::hash::{DefaultHasher, Hash, Hasher};

pub const CASES: [&str; 5] = ["normal", "long", "gap", "wide", "skew"];

pub struct Fixture {
    pub index: PreparedIndex,
    pub samples: Vec<f32>,
    pub mode: Mode,
}

fn noise(seconds: usize) -> Vec<f32> {
    let mut state = 235_u32;
    (0..seconds * 8000)
        .map(|_| {
            state = state.wrapping_mul(1664525).wrapping_add(1013904223);
            (state >> 8) as f32 / 8388608.0 - 1.0
        })
        .collect()
}

fn record(id: usize, seconds: usize, peaks: Vec<Peak>) -> PeakRecord {
    PeakRecord {
        header: RecordHeader {
            profile: Profile::CURRENT.id(),
            source: Asset {
                path: id.to_string(),
                size: 0,
                modified: Timestamp {
                    seconds: 0,
                    nanos: 0,
                },
            },
            duration_seconds: seconds as f64,
        },
        peaks,
    }
}

fn records(case: &str, seconds: usize, samples: &[f32]) -> Vec<PeakRecord> {
    let profile = Profile::CURRENT;
    let peaks = extract_peaks(samples, &profile);
    match case {
        "normal" => {
            let sparse = (0..2)
                .flat_map(|window| {
                    peaks
                        .iter()
                        .copied()
                        .filter(move |p| (p.frame / 625.0) as usize == window)
                        .take(12)
                })
                .collect();
            vec![
                record(0, seconds, peaks.clone()),
                record(1, seconds, peaks),
                record(2, seconds, sparse),
            ]
        }
        "long" => vec![record(0, seconds, peaks)],
        "gap" => vec![record(
            0,
            15,
            extract_peaks(&samples[..15 * 8000], &profile),
        )],
        "wide" => {
            assert!(peaks.len() * 96 * 24 <= 3_000_000);
            let repeated: Vec<_> = (0..96)
                .flat_map(|i| {
                    peaks.iter().map(move |p| Peak {
                        frame: p.frame + f64::from(i * 680),
                        ..*p
                    })
                })
                .collect();
            (0..24).map(|i| record(i, 1045, repeated.clone())).collect()
        }
        "skew" => {
            assert!(peaks.len() * 256 * 2 <= 3_000_000);
            let repeated: Vec<_> = peaks
                .into_iter()
                .flat_map(|p| std::iter::repeat_n(p, 256))
                .collect();
            vec![
                record(0, seconds, repeated.clone()),
                record(1, seconds, repeated),
            ]
        }
        _ => unreachable!(),
    }
}

pub fn make(case: &str) -> Fixture {
    let seconds = match case {
        "long" => 130,
        "gap" => 30,
        "wide" => 9,
        _ => 24,
    };
    let samples = noise(seconds);
    let mode = if case == "gap" {
        Mode::Gaps
    } else {
        Mode::Both
    };
    assert!(samples.len() <= 1_100_000);
    let records = records(case, seconds, &samples);
    assert!(records.iter().map(|r| r.peaks.len()).sum::<usize>() <= 3_000_000);
    let mut counting = Index::counting();
    let hashed: Vec<_> = records
        .iter()
        .map(|r| HashedRecord::new(r).unwrap())
        .collect();
    for r in &hashed {
        counting.count_hashed(r).unwrap();
    }
    let mut filling = counting.into_filling();
    for r in &hashed {
        filling.fill_hashed(r).unwrap();
    }
    let index = PreparedIndex::new(filling.finish().unwrap(), Method::Fitted);
    let raw = index.index();
    assert!(raw.posting_count() <= 6_000_000);
    let mut digest = DefaultHasher::new();
    for sample in &samples {
        sample.to_bits().hash(&mut digest);
    }
    for a in raw.assets() {
        a.path.hash(&mut digest);
        a.duration_seconds.to_bits().hash(&mut digest);
    }
    let mut skipped = 0;
    let mut longest = 0;
    for (i, list) in raw.posting_lists().enumerate() {
        if !list.is_empty() {
            let len = raw.scanned_postings(PairHash(i as u32)).len();
            (i, len, list.len()).hash(&mut digest);
            for posting in list {
                (posting.asset().0, posting.frame()).hash(&mut digest);
            }
            skipped += usize::from(len == 0);
            longest = longest.max(len);
        }
    }
    let mut most = 0_u64;
    if matches!(case, "wide" | "skew") {
        for rung in mode.rungs() {
            let points = rung.points(&samples, &Profile::CURRENT);
            let mut count = 0_u64;
            for_each_pair(&points, |hash, _| {
                count += raw.scanned_postings(hash).len() as u64
            });
            most = most.max(count);
        }
        assert!(most <= 5_000_000);
    }
    println!(
        "input {case} {} {} {} {skipped} {longest} {most} {:016x}",
        samples.len(),
        raw.posting_count(),
        raw.size_bytes(),
        digest.finish()
    );
    Fixture {
        index,
        samples,
        mode,
    }
}
