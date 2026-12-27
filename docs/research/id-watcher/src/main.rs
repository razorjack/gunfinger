mod fixtures;
mod index;

use fixtures::{CASES, RATE};
use gunfinger_core::{
    confidence::{Confidence, Pass},
    gaps,
    identify::{Method, Mode, PreparedIndex},
    index::{AssetId, Index},
    plays::{self, SameAudio},
    profile::Profile,
    search::{self, Detection},
};
use serde_json::{Value, json};
use std::io::{self, Write};
use std::ops::Range;

const JOBS: usize = 1;
const METHOD: Method = Method::Fitted;
const MODE: Mode = Mode::Both;

fn group(d: &[Detection]) -> Vec<SameAudio> {
    plays::merge_same_audio(plays::group(d))
}

fn row(d: &Detection) -> Value {
    let e = d.evidence;
    assert_eq!(e.pass, Pass::Fitted);
    assert!(e.counted.is_none() && e.overlapping.is_none());
    json!([
        d.asset.0,
        d.start_seconds,
        d.end_seconds,
        d.track_start_seconds,
        d.track_end_seconds,
        d.speed.0,
        format!("{:?}", d.playback),
        e.windows,
        e.hits,
        format!("{:?}", e.confidence())
    ])
}

fn groups(plays: &[SameAudio]) -> Vec<Value> {
    plays
        .iter()
        .map(|g| {
            let ids: Vec<_> = std::iter::once(&g.play.asset)
                .chain(&g.also)
                .map(|id| id.0)
                .collect();
            let segments: Vec<_> = g.play.segments().iter().map(row).collect();
            json!([ids, segments])
        })
        .collect()
}

fn capture(d: &[Detection]) -> Value {
    json!({"raw":d.iter().map(row).collect::<Vec<_>>(), "groups":groups(&group(d))})
}

fn search(index: &Index, pcm: &[f32]) -> Vec<Detection> {
    search::search_with(
        index,
        pcm,
        &Profile::CURRENT,
        &MODE.rungs(),
        JOBS,
        METHOD.options(),
    )
}

fn intervals(gaps: &[(f64, f64)], pad: f64, end: usize) -> Vec<Range<usize>> {
    let mut ranges: Vec<Range<usize>> = vec![];
    for &(a, b) in gaps {
        let lo = ((a - pad).max(0.) * RATE as f64).floor() as usize;
        let hi = end.min(((b + pad) * RATE as f64).ceil() as usize);
        if let Some(last) = ranges.last_mut()
            && lo <= last.end
        {
            last.end = last.end.max(hi);
        } else {
            ranges.push(lo..hi);
        }
    }
    ranges
}

fn run(prepared: &PreparedIndex, mix: &[f32], ranges: &[Range<usize>]) -> (Value, Vec<Detection>) {
    let mut all = vec![];
    let mut calls = vec![];
    for range in ranges {
        let pcm = &mix[range.clone()];
        let actual = prepared.identify(pcm, MODE, JOBS, |_, _| {});
        let mut d = search(prepared.index(), pcm);
        assert_eq!(actual.settings, METHOD.settings(MODE));
        assert!(actual.sample_ranges.is_empty() && actual.stretches.is_empty());
        assert_eq!(actual.plays, group(&d));
        calls.push(
            json!({"range":[range.start,range.end],"actual":groups(&actual.plays),
            "local":d.iter().map(row).collect::<Vec<_>>()}),
        );
        let offset = range.start as f64 / RATE as f64;
        for segment in &mut d {
            segment.start_seconds += offset;
            segment.end_seconds += offset;
        }
        all.extend(d);
    }
    if ranges.len() > 1 {
        all = search::joined(all, METHOD.options());
    }
    (json!({"calls":calls,"result":capture(&all)}), all)
}

fn remap(d: &[Detection], from: &Index, to: &Index) -> Vec<Detection> {
    d.iter()
        .map(|item| {
            let path = &from.asset(item.asset).path;
            let id = to.assets().partition_point(|a| a.path < *path);
            let asset = AssetId(id as u32);
            assert_eq!(&to.asset(asset).path, path);
            Detection {
                asset,
                ..item.clone()
            }
        })
        .collect()
}

fn study(seed: u32, case: &str) -> Result<Value, gunfinger_core::index::IndexError> {
    let fixtures::Fixture { mix, old, added } = fixtures::make(seed, case);
    let before = PreparedIndex::new(Index::build(&old)?, METHOD);
    let delta = PreparedIndex::new(Index::build(&added)?, METHOD);
    let raw = Index::build(&added)?;
    let mut records = old;
    records.extend(added);
    records.sort_by(|x, y| x.header.source.path.cmp(&y.header.source.path));
    let full = PreparedIndex::new(Index::build(&records)?, METHOD);
    let (old_info, _) = index::audit(before.index(), None);
    let (full_info, skipped) = index::audit(full.index(), None);
    let (new_info, _) = index::audit(delta.index(), None);
    // Preparing again would rank the additions' own lists instead.
    let controlled = raw.skipping_hashes(&skipped);
    let (control_info, _) = index::audit(&controlled, Some(&skipped));
    let whole = 0..mix.len();
    let (baseline, prior) = run(&before, &mix, std::slice::from_ref(&whole));
    let covered: Vec<_> = group(&prior)
        .iter()
        .filter(|g| g.play.confidence() == Confidence::Confident)
        .flat_map(|g| g.play.segments())
        .map(|d| (d.start_seconds, d.end_seconds))
        .collect();
    let gaps = gaps::uncovered(&covered, 0., mix.len() as f64 / RATE as f64, 45.);
    let mut cells = json!({"old":baseline});
    for (name, idx) in [("full", &full), ("added", &delta)] {
        cells[name] = run(idx, &mix, std::slice::from_ref(&whole)).0;
        for (suffix, pad) in [("gap", 0.), ("pad", 15.)] {
            cells[format!("{name}_{suffix}")] = run(idx, &mix, &intervals(&gaps, pad, mix.len())).0;
        }
    }
    let fresh = search(&controlled, &mix);
    let mut retained = remap(&prior, before.index(), full.index());
    retained.extend(remap(&fresh, &controlled, full.index()));
    Ok(
        json!({"seed":seed,"case":case,"samples":mix.len(),"gaps":gaps,
        "indexes":{"old":old_info,"added":new_info,"full":full_info,"control":control_info},
        "cells":cells,"control":capture(&fresh),"regroup":capture(&retained)}),
    )
}

fn main() -> Result<(), Box<dyn std::error::Error>> {
    assert_eq!(Profile::CURRENT.sample_rate as usize, RATE);
    let mut out = io::BufWriter::new(io::stdout().lock());
    for seed in [22101, 22151] {
        for case in CASES {
            serde_json::to_writer(&mut out, &study(seed, case)?)?;
            writeln!(out)?;
            out.flush()?;
        }
    }
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn clip_merge_and_round_out() {
        assert_eq!(
            intervals(&[(0.1, 46.), (76., 127.)], 15., 128 * RATE),
            vec![0..128 * RATE]
        );
        assert_eq!(
            intervals(&[(0.0001, 45.0001), (60., 106.)], 0., 107 * RATE),
            vec![0..360001, 480000..848000]
        );
        assert!(intervals(&[], 15., 100).is_empty());
    }
}
