#[path = "../../id-watcher/src/fixtures.rs"]
mod fixtures;

use fixtures::Fixture;
use gunfinger_core::{
    confidence::Pass,
    hash::{self, PairHash, Point},
    identify::{Method, Mode},
    index::{AssetId, Index, IndexError},
    plays,
    profile::Profile,
    search::{self, Detection},
    speed::{Rung, SpeedRatio},
    store::PeakRecord,
};
use serde_json::{Value, json};
use std::collections::{BTreeMap, BTreeSet};
use std::io::{self, Write};

type Plan = BTreeSet<PairHash>;
const PROFILE: Profile = Profile::CURRENT;

fn keys(index: &Index) -> Vec<&str> {
    index.assets().iter().map(|a| a.path.as_str()).collect()
}

fn skipped(index: &Index) -> Plan {
    let mut skipped = Plan::new();
    for (i, list) in index.posting_lists().enumerate() {
        if list.is_empty() {
            continue;
        }
        let hash = PairHash(i as u32);
        let scanned = index.scanned_postings(hash);
        if scanned.is_empty() {
            skipped.insert(hash);
        } else {
            assert_eq!(scanned, list);
        }
    }
    skipped
}

fn control(records: &[PeakRecord], policy: &Plan) -> Result<Index, IndexError> {
    Ok(Index::build(records)?.skipping_hashes(&policy.iter().copied().collect::<Vec<_>>()))
}

// Verify every raw list against independent concatenation in local ID order,
// including positions of repeated postings and the long-list lookup.
fn check_postings(index: &Index, records: &[PeakRecord]) {
    let mut expected = BTreeMap::<PairHash, Vec<_>>::new();
    for (i, record) in records.iter().enumerate() {
        let id = AssetId(i as u32);
        assert_eq!(index.asset(id).path, record.header.source.path);
        let points: Vec<_> = record.peaks.iter().map(Point::from).collect();
        hash::for_each_pair(&points, |h, a| {
            expected
                .entry(h)
                .or_default()
                .push((id, points[a].frame.round() as u32))
        });
    }
    assert_eq!(
        index.posting_count(),
        expected.values().map(Vec::len).sum::<usize>()
    );
    for (h, pairs) in expected {
        let list = index.postings(h);
        assert!(list.iter().map(|p| (p.asset(), p.frame())).eq(pairs));
        if list.len() > 64 {
            for i in 0..records.len() {
                let id = AssetId(i as u32);
                assert!(
                    index
                        .postings_for_asset(h, id)
                        .iter()
                        .eq(list.iter().filter(|p| p.asset() == id))
                );
            }
        }
    }
}

fn inventory(old: &Index, full: &Index) -> Vec<[usize; 4]> {
    let mut lists = vec![];
    for (i, list) in full.posting_lists().enumerate() {
        if list.is_empty() {
            continue;
        }
        let prior = old.postings(PairHash(i as u32));
        let mask = prior.iter().fold(0, |mask, p| mask | (1 << p.asset().0));
        lists.push([i, prior.len(), list.len(), mask]);
    }
    lists
}

fn row(d: &Detection) -> Value {
    let Detection {
        asset,
        start_seconds,
        end_seconds,
        track_start_seconds,
        track_end_seconds,
        speed,
        playback,
        evidence,
    } = d;
    let gunfinger_core::confidence::Evidence {
        windows,
        hits,
        pass,
        counted,
        overlapping,
    } = evidence;
    assert!(*pass == Pass::Fitted || (*pass == Pass::Ladder && *hits < 10));
    assert!(counted.is_none() && overlapping.is_none());
    json!([
        asset.0,
        start_seconds,
        end_seconds,
        track_start_seconds,
        track_end_seconds,
        speed.0,
        format!("{playback:?}"),
        windows,
        hits,
        format!("{pass:?}"),
        format!("{:?}", evidence.confidence())
    ])
}

fn result(raw: &[Detection]) -> Value {
    let groups: Vec<_> = plays::merge_same_audio(plays::group(raw))
        .into_iter()
        .map(|g| {
            let ids: Vec<_> = std::iter::once(g.play.asset.0)
                .chain(g.also.iter().map(|id| id.0))
                .collect();
            json!([ids, g.play.segments().iter().map(row).collect::<Vec<_>>()])
        })
        .collect();
    json!({"raw":raw.iter().map(row).collect::<Vec<_>>(),"groups":groups})
}

fn run(
    index: &Index,
    records: &[PeakRecord],
    pcm: &[f32],
    cells: &mut Value,
    name: &str,
) -> Vec<Detection> {
    check_postings(index, records);
    let trace = search::trace_with(
        index,
        pcm,
        &PROFILE,
        &Mode::Both.rungs(),
        1,
        Method::Fitted.options(),
        |_, _| {},
    );
    let lines: Vec<_> = trace
        .lines
        .iter()
        .map(|l| {
            json!([
                l.asset.0,
                l.window,
                l.start_seconds,
                l.end_seconds,
                l.track_seconds,
                l.speed.0,
                format!("{:?}", l.playback),
                l.hits
            ])
        })
        .collect();
    cells[name] = json!({"keys":keys(index),"skipped":skipped(index).iter().map(|h|h.0).collect::<Vec<_>>(),
        "result":result(&trace.detections),"lines":lines,"chains":trace.chains});
    trace.detections
}

fn remap(detections: &[Detection], from: &Index, to: &Index) -> Vec<Detection> {
    detections
        .iter()
        .map(|d| {
            let key = &from.asset(d.asset).path;
            let i = to.assets().partition_point(|a| a.path < *key);
            let asset = AssetId(i as u32);
            assert_eq!(&to.asset(asset).path, key);
            Detection { asset, ..d.clone() }
        })
        .collect()
}

// The first ten seconds are well inside the first twelve-window block.
// At unity the turntable points here have the same neighbours in the full query.
fn witness(pcm: &[f32], old: &Index, forward: &Index) -> Option<(PairHash, Value)> {
    let points = Rung::Turntable(SpeedRatio(1.)).points(pcm, &PROFILE);
    let mut found = None;
    hash::for_each_pair(&points, |h, a| {
        let frame = points[a].frame;
        if found.is_some() || frame >= PROFILE.frames(10.) {
            return;
        }
        let scanned = |idx: &Index| {
            idx.scanned_postings(h)
                .iter()
                .any(|p| p.asset() == AssetId(0) && p.frame() == frame.round() as u32)
        };
        if scanned(old) != scanned(forward) {
            found = Some((
                h,
                json!([
                    h.0,
                    a,
                    frame,
                    frame.round() as u32,
                    scanned(old),
                    scanned(forward)
                ]),
            ));
        }
    });
    found
}

fn study(seed: u32, case: &str, fixture: Fixture) -> Result<Value, IndexError> {
    let Fixture { mix, old, added } = fixture;
    let mut records = old.clone();
    records.extend_from_slice(&added);
    records.sort_by(|a, b| a.header.source.path.cmp(&b.header.source.path));
    let normal = |r: &[PeakRecord]| Index::build(r).map(|i| Method::Fitted.matcher().index(i));
    let before = normal(&old)?;
    let full = normal(&records)?;
    let previous = skipped(&before);
    let current = skipped(&full);
    let forward = control(&old, &current)?;
    let delta = control(&added, &current)?;
    let mut hybrid = previous.clone();
    hybrid.extend(current.iter().filter(|&&h| before.postings(h).is_empty()));
    let mut cells = json!({});
    let prior = run(&before, &old, &mix, &mut cells, "old");
    run(&full, &records, &mix, &mut cells, "full");
    let updated = run(&forward, &old, &mix, &mut cells, "forward");
    run(
        &control(&records, &hybrid)?,
        &records,
        &mix,
        &mut cells,
        "reverse",
    );
    run(
        &control(&records, &previous)?,
        &records,
        &mix,
        &mut cells,
        "open",
    );
    let fresh = run(&delta, &added, &mix, &mut cells, "new");
    let regroup = |d: &[Detection]| {
        let mut combined = remap(d, &before, &full);
        combined.extend(remap(&fresh, &delta, &full));
        result(&combined)
    };
    let mut data = json!({"seed":seed,"case":case,"samples":mix.len(),"lists":inventory(&before,&full),
        "stale":regroup(&prior),"updated":regroup(&updated)});
    if case == "copies" && seed == 22101 {
        let mut permuted = records.clone();
        permuted.reverse();
        run(&normal(&permuted)?, &permuted, &mix, &mut cells, "permuted");
        if let Some((hash, hit)) = witness(&mix, &before, &forward) {
            data["witness"] = hit;
            let mut once = previous;
            if !once.remove(&hash) {
                once.insert(hash);
            }
            let single = run(&control(&old, &once)?, &old, &mix, &mut cells, "one");
            data["single_flip"] = regroup(&single);
        }
    }
    data["cells"] = cells;
    Ok(data)
}

// A constructed peak record with one pair. Change one list's length
// without changing the rank population, and cross the 64-posting branch.
fn isolated(seed: u32) -> Result<Fixture, IndexError> {
    let mut f = fixtures::make(seed, "negative");
    f.old.append(&mut f.added);
    let old = Index::build(&f.old)?;
    let m = &f.old[0];
    let points: Vec<_> = m.peaks.iter().map(Point::from).collect();
    for a in 0..points.len() {
        if points[a].frame >= PROFILE.frames(10.) {
            break;
        }
        for b in hash::targets(&points, a).take(hash::FAN_OUT) {
            let h = hash::pair_hash(points[a], points[b]);
            if old.postings(h).len() != 1 {
                continue;
            }
            let mut pair = m.clone();
            pair.peaks = vec![m.peaks[a], m.peaks[b]];
            for i in 0..64 {
                pair.header.source.path = format!("a{i:02}");
                f.added.push(pair.clone());
            }
            return Ok(f);
        }
    }
    panic!("isolated fixture has no unique pair")
}

fn short(seed: u32) -> Fixture {
    let mut f = fixtures::make(seed, "copies");
    for (i, x) in f.mix.iter_mut().enumerate() {
        let t = i as f64 / fixtures::RATE as f64;
        if !(8.0..12.).contains(&t) && !(109.65..110.35).contains(&t) {
            *x = 0.;
        }
    }
    f
}

fn main() -> Result<(), Box<dyn std::error::Error>> {
    assert_eq!(PROFILE.sample_rate as usize, fixtures::RATE);
    let mut out = io::BufWriter::new(io::stdout().lock());
    let mut emit = |v: Value| -> io::Result<()> {
        serde_json::to_writer(&mut out, &v)?;
        writeln!(out)?;
        out.flush()
    };
    for seed in [22101, 22151] {
        for case in fixtures::CASES {
            emit(study(seed, case, fixtures::make(seed, case))?)?;
        }
    }
    emit(study(22501, "isolated", isolated(22501)?)?)?;
    emit(study(22551, "shorter", short(22551))?)?;
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;
    use gunfinger_core::{confidence::Evidence, speed::Playback};

    fn hit() -> Detection {
        Detection {
            asset: AssetId(0),
            start_seconds: 0.,
            end_seconds: 31.,
            track_start_seconds: 1.,
            track_end_seconds: 32.,
            speed: SpeedRatio(1.),
            playback: Playback::Turntable,
            evidence: Evidence {
                pass: Pass::Fitted,
                ..Evidence::new(4, 240)
            },
        }
    }

    #[test]
    fn exact_copy_equality_uses_the_source_clock() {
        let first = hit();
        let mut second = Detection {
            asset: AssetId(1),
            ..hit()
        };
        assert_eq!(
            result(&[first.clone(), second.clone()])["groups"][0][0],
            json!([0, 1])
        );
        second.track_end_seconds = second.track_end_seconds.next_up();
        assert_eq!(
            result(&[first, second])["groups"].as_array().unwrap().len(),
            2
        );
    }

    #[test]
    fn every_grade_keeps_its_pass() {
        let weak = Detection {
            evidence: Evidence::new(2, 7),
            ..hit()
        };
        assert_eq!(row(&weak)[9], "Ladder");
        assert_eq!(row(&weak)[10], "Weak");
        assert_eq!(row(&hit())[9], "Fitted");
    }
}
