//! Offline driver for 1090. Search with the release core and inspect the
//! first-pass filter on the very index used for each batch.
#![forbid(unsafe_code)]

use gunfinger_core::confidence::WindowRule;
use gunfinger_core::hash::PairHash;
use gunfinger_core::index::Index;
use gunfinger_core::indexing::load_records;
use gunfinger_core::library::Library;
use gunfinger_core::parallel::map_in_order;
use gunfinger_core::profile::Profile;
use gunfinger_core::search::{Matcher, search_with};
use gunfinger_core::speed::{key_lock_ladder, ladder};
use gunfinger_core::store::PeakStore;
use serde_json::{Value, json};
use std::collections::BTreeSet;
use std::env;
use std::fs;
use std::io;
use std::path::Path;

fn build(members: &Path) -> Result<Index, String> {
    let library = Library::scan(Path::new("library")).map_err(|e| e.to_string())?;
    let store = PeakStore::open(Path::new("peaks")).map_err(|e| e.to_string())?;
    let wanted: BTreeSet<String> =
        serde_json::from_slice(&fs::read(members).map_err(|e| e.to_string())?)
            .map_err(|e| e.to_string())?;
    let excluded = library
        .assets
        .iter()
        .filter(|a| !wanted.contains(&a.path))
        .map(|a| a.path.clone())
        .collect();
    let (records, errors) = load_records(&library, &store, &Profile::CURRENT, &excluded);
    if !errors.is_empty() || records.len() != wanted.len() {
        return Err("missing library files or stale peak records".into());
    }
    Index::build(&records).map_err(|e| e.to_string())
}

fn omitted(index: &Index) -> Vec<PairHash> {
    index
        .posting_lists()
        .enumerate()
        .filter_map(|(i, list)| {
            let hash = PairHash(i as u32);
            (!list.is_empty() && index.scanned_postings(hash).is_empty()).then_some(hash)
        })
        .collect()
}

fn samples(name: &str) -> io::Result<Vec<f32>> {
    let data = fs::read(Path::new("queries").join(name))?;
    if data.is_empty() || data.len() % 4 != 0 || Profile::CURRENT.sample_rate != 8000 {
        return Err(io::Error::other("expected mono 8 kHz float samples"));
    }
    Ok(data
        .as_chunks::<4>()
        .0
        .iter()
        .map(|bytes| f32::from_le_bytes(*bytes))
        .collect())
}

fn search(index: &Index, name: &str, check: bool) -> io::Result<Value> {
    let audio = samples(name)?;
    let mut rungs = ladder();
    rungs.extend(key_lock_ladder());
    let mut options = Matcher::Fitted.options();
    options.window_rule = Some(WindowRule::Shifted);
    let mut found = search_with(index, &audio, &Profile::CURRENT, &rungs, 1, options);
    let mut rows = Vec::new();
    for d in &mut found {
        let shifted = d.evidence.is_confident();
        let other = d.evidence.overlapping.take();
        rows.push(json!({
            "file": index.asset(d.asset).path, "speed": d.speed.0,
            "start": d.start_seconds, "end": d.end_seconds,
            "reference": d.track_start_seconds, "mode": format!("{:?}", d.playback),
            "hits": d.evidence.hits, "windows": d.evidence.windows,
            "later": other.map(|o| [o.shifted_hits, o.shifted_windows]),
            "default": d.evidence.is_confident(), "shifted": shifted,
        }));
    }
    if check
        && found
            != search_with(
                index,
                &audio,
                &Profile::CURRENT,
                &rungs,
                1,
                Matcher::Fitted.options(),
            )
    {
        return Err(io::Error::other(
            "default search differs from first-grid output",
        ));
    }
    Ok(json!({"query": name, "samples": audio.len(), "found": rows}))
}

fn main() -> Result<(), String> {
    let args: Vec<_> = env::args().skip(1).collect();
    let [members, setting, queries, jobs, check] = args.as_slice() else {
        return Err("expected MEMBERS SHARE|fixed QUERIES JOBS check|single".into());
    };
    let jobs = jobs.parse::<usize>().map_err(|e| e.to_string())?;
    let names = fs::read_to_string(queries).map_err(|e| e.to_string())?;
    let names: Vec<_> = names.lines().collect();
    let base = Path::new(members).with_file_name("base.json");
    let mask = omitted(&Matcher::Fitted.index(build(&base)?));
    let index = build(Path::new(members))?;
    let index = match setting.as_str() {
        "fixed" => index.skipping_hashes(&mask),
        "default" => Matcher::Fitted.index(index),
        _ => index.skipping_fullest(setting.parse().map_err(|_| "invalid share")?),
    };
    let skipped = omitted(&index);
    let postings =
        |hashes: &[PairHash]| -> usize { hashes.iter().map(|&h| index.postings(h).len()).sum() };
    // Compare the two masks on this same library, including newly occupied lists.
    let moved: usize = index
        .posting_lists()
        .enumerate()
        .filter(|(i, list)| {
            let hash = PairHash(*i as u32);
            !list.is_empty()
                && (mask.binary_search_by_key(&hash.0, |h| h.0).is_ok()
                    != index.scanned_postings(hash).is_empty())
        })
        .map(|(_, list)| list.len())
        .sum();
    println!(
        "{}",
        json!({"files": index.assets().len(), "postings": index.posting_count(),
        "skipped_lists": skipped.len(), "skipped": postings(&skipped), "moved": moved})
    );
    for batch in names.chunks(60) {
        for row in map_in_order(batch, jobs, |name| search(&index, name, check == "check")) {
            println!("{}", row.map_err(|e| e.to_string())?);
        }
    }
    Ok(())
}
