mod update;

use gunfinger_core::{
    hash::{HASH_BITS, PairHash},
    identify::Method,
    index::{AssetId, Index, IndexError},
    store::PeakRecord,
};
use serde_json::{Value, json};
use std::io::{self, Write};

// Use the original generators, independent pair inventory, trace and row
// format. The earlier executable's other study arms are not invoked.
mod previous {
    #![allow(dead_code)]

    pub(super) fn inputs(case: &str) -> Result<Fixture, IndexError> {
        let f = match case {
            "copies" => fixtures::make(22101, "copies"),
            "short" => short(22551),
            "isolated" => isolated(22501)?,
            _ => unreachable!(),
        };
        Ok(f)
    }

    pub(super) fn capture(index: &Index, records: &[PeakRecord], mix: &[f32]) -> Value {
        let mut cells = json!({});
        run(index, records, mix, &mut cells, "search");
        cells["search"].take()
    }

    pub(super) fn query_visits(
        index: &Index,
        mix: &[f32],
        hash: PairHash,
        expected: &Value,
    ) -> Value {
        use gunfinger_core::index::visits;
        visits::start(hash);
        let raw = search::search_with(
            index,
            mix,
            &PROFILE,
            &Mode::Both.rungs(),
            1,
            Method::Fitted.options(),
        );
        let [all, scan, narrow] = visits::finish();
        assert!(result(&raw) == expected["result"]);
        // Both scanned_postings and postings_for_asset call postings once.
        let refine = all.checked_sub(scan + narrow).unwrap();
        json!([hash.0, scan, refine, narrow])
    }

    include!("../../old-evidence/src/main.rs");
}

fn inventory(candidate: &Index, clean: &Index, records: &[PeakRecord]) -> Value {
    assert!(candidate.assets() == clean.assets());
    assert_eq!(candidate.assets().len(), records.len());
    for (a, r) in candidate.assets().iter().zip(records) {
        assert!(a.path == r.header.source.path);
        assert_eq!(
            a.duration_seconds.to_bits(),
            r.header.duration_seconds.to_bits()
        );
    }
    let mut lengths = Vec::new();
    let mut by_file = vec![0; records.len()];
    let mut duplicates = 0;
    for h in 0..1 << HASH_BITS {
        let hash = PairHash(h);
        let list = candidate.postings(hash);
        assert!(list == clean.postings(hash), "raw postings");
        assert!(
            candidate.scanned_postings(hash) == clean.scanned_postings(hash),
            "scan slice"
        );
        if list.is_empty() {
            continue;
        }
        lengths.push([h, list.len() as u32]);
        for p in list {
            by_file[p.asset().0 as usize] += 1;
        }
        duplicates += list.windows(2).filter(|pair| pair[0] == pair[1]).count();
        if list.len() > 64 {
            for i in 0..records.len() {
                let id = AssetId(i as u32);
                assert!(
                    candidate
                        .postings_for_asset(hash, id)
                        .iter()
                        .eq(list.iter().filter(|p| p.asset() == id))
                );
            }
        }
    }
    assert_eq!(candidate.posting_count(), by_file.iter().sum::<usize>());
    json!({"lengths": lengths, "by_file": by_file, "duplicates": duplicates,
        "bytes": candidate.size_bytes()})
}

struct Trial {
    case: &'static str,
    mix: Vec<f32>,
    records: Vec<PeakRecord>,
    witness: Option<PairHash>,
    index: Index,
}

fn prepared(records: &[PeakRecord]) -> Result<Index, IndexError> {
    Ok(Method::Fitted.matcher().index(Index::build(records)?))
}

impl Trial {
    fn compare(&self, step: &str, work: Value) -> io::Result<()> {
        let clean = prepared(&self.records).map_err(io::Error::other)?;
        let lists = inventory(&self.index, &clean, &self.records);
        let candidate = previous::capture(&self.index, &self.records, &self.mix);
        let reference = previous::capture(&clean, &self.records, &self.mix);
        let visits = self
            .witness
            .map(|h| previous::query_visits(&self.index, &self.mix, h, &candidate));
        let mut output = io::stdout().lock();
        writeln!(
            output,
            "{}",
            json!({"case": self.case, "step": step, "samples": self.mix.len(),
            "work": work, "visits": visits, "lists": lists, "candidate": candidate, "reference": reference})
        )?;
        output.flush()?;
        assert!(
            serde_json::to_vec(&candidate)? == serde_json::to_vec(&reference)?,
            "search changed"
        );
        Ok(())
    }

    fn edit(mut self, name: &str, remove: &[&str], put: &[PeakRecord]) -> io::Result<Self> {
        let (index, work) = update::apply(self.index, remove, put).map_err(io::Error::other)?;
        self.index = index;
        self.records.retain(|r| {
            let key = &r.header.source.path;
            !remove.contains(&key.as_str()) && !put.iter().any(|p| p.header.source.path == *key)
        });
        self.records.extend_from_slice(put);
        self.records
            .sort_by(|a, b| a.header.source.path.cmp(&b.header.source.path));
        self.compare(name, work)?;
        Ok(self)
    }
}

fn study(case: &'static str) -> Result<(), Box<dyn std::error::Error>> {
    let input = previous::inputs(case)?;
    let records = input.old;
    let original = records[..1].to_vec();
    let mix = input.mix;
    let mut batch = input.added;
    let witness = if case == "isolated" {
        let pairs = gunfinger_core::index::HashedRecord::new(&batch[0])?.into_pairs();
        assert_eq!(pairs.len(), 1);
        Some(pairs[0].0)
    } else {
        None
    };
    let index = prepared(&records)?;
    let trial = Trial {
        case,
        witness,
        mix,
        records,
        index,
    };
    trial.compare("initial", Value::Null)?;
    batch.reverse();
    let trial = trial.edit("add", &[], &batch)?;
    let keys: Vec<_> = batch
        .iter()
        .map(|r| r.header.source.path.as_str())
        .collect();
    match case {
        "copies" => {
            let one = |key| {
                let i = keys.iter().position(|k| *k == key).unwrap();
                &batch[i..=i]
            };
            let mut replace = one("z")[0].clone();
            replace.header.source.path = "b".into();
            let trial = trial
                .edit("drop-first", &["a", "d"], &[])?
                .edit("replace", &[], &[replace])?
                .edit("restore", &[], one("b"))?
                .edit("mixed", &["c", "z"], one("a"))?
                .edit("back", &["a", "b"], &[])?
                .edit("again", &[], &batch)?;
            trial.edit("return", &keys, &[])?;
        }
        "short" => {
            trial
                .edit("drop-old", &["m"], &[])?
                .edit("return", &keys, &original)?;
        }
        "isolated" => {
            let mut duplicate = batch[0].clone();
            duplicate.peaks.push(duplicate.peaks[1]);
            trial
                .edit("boundary", &[keys[0]], &[])?
                .edit("duplicate", &[], &[duplicate])?
                .edit("return", &keys, &[])?;
        }
        _ => unreachable!(),
    }
    Ok(())
}

fn main() -> Result<(), Box<dyn std::error::Error>> {
    for case in ["copies", "short", "isolated"] {
        study(case)?;
    }
    Ok(())
}

#[cfg(test)]
mod tests;
