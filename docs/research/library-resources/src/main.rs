#[cfg(feature = "controlled")]
mod pool;
#[cfg(feature = "controlled")]
mod study;
#[cfg(feature = "controlled")]
mod update;

use gunfinger_core::{
    hash::PairHash,
    identify::{Method, Mode},
    index::Index,
    plays::{self, SameAudio},
    profile::Profile,
    search::{self, Trace},
};
use serde_json::{Value, json};
use std::io::{self, Write};

mod previous {
    #![allow(dead_code)]

    pub(super) fn fixture(i: usize) -> Fixture {
        match i {
            0 => fixtures::make(22101, "copies"),
            1 => short(22551),
            2 => isolated(22501).unwrap(),
            _ => {
                let mut f = fixtures::make(22101, "copies");
                let mut replacement = f.old[1].clone();
                f.old = vec![f.old[0].clone(); 12];
                for (i, record) in f.old.iter_mut().enumerate() {
                    record.header.source.path = format!("copy{i:02}");
                }
                replacement.header.source.path = f.old[1].header.source.path.clone();
                f.added = vec![replacement];
                f.mix.truncate(36 * fixtures::RATE);
                f
            }
        }
    }

    pub(super) fn detection(d: &Detection) -> Value {
        let mut v = row(d);
        for i in 1..=5 {
            v[i] = json!(v[i].as_f64().unwrap().to_bits());
        }
        v
    }
    include!("../../old-evidence/src/main.rs");
}

struct Answer {
    trace: Trace,
    groups: Vec<SameAudio>,
    keys: Vec<String>,
}

#[cfg(feature = "controlled")]
fn search_all(
    index: &Index,
    samples: &[f32],
    jobs: usize,
    progress: impl Fn(usize, usize) + Sync,
) -> Result<Answer, pool::Error> {
    use gunfinger_core::control;
    let trace = search::trace_with(
        index,
        samples,
        &Profile::CURRENT,
        &Mode::Both.rungs(),
        jobs,
        Method::Fitted.options(),
        progress,
    );
    if control::stopped() {
        return Err(pool::Error::Cancelled);
    }
    let output = answer(index, trace);
    if output.allocated_bytes() > pool::OUTPUT {
        return Err(pool::Error::Budget);
    }
    Ok(output)
}

#[cfg(feature = "controlled")]
impl Answer {
    fn allocated_bytes(&self) -> usize {
        fn storage<T>(v: &Vec<T>) -> usize {
            v.capacity() * size_of::<T>()
        }
        storage(&self.trace.lines)
            + storage(&self.trace.detections)
            + storage(&self.trace.chains)
            + self.trace.chains.iter().map(storage).sum::<usize>()
            + storage(&self.keys)
            + self.keys.iter().map(String::capacity).sum::<usize>()
            + storage(&self.groups)
            + self
                .groups
                .iter()
                .map(|g| {
                    storage(&g.also) + g.play.segment_capacity() * size_of::<search::Detection>()
                })
                .sum::<usize>()
    }
}

fn answer(index: &Index, trace: Trace) -> Answer {
    let groups = plays::merge_same_audio(plays::group(&trace.detections));
    let keys = index.assets().iter().map(|a| a.path.clone()).collect();
    Answer {
        trace,
        groups,
        keys,
    }
}

fn details(a: &Answer) -> Value {
    let lines: Vec<_> = a
        .trace
        .lines
        .iter()
        .map(|l| {
            json!([
                l.asset.0,
                l.window,
                l.start_seconds.to_bits(),
                l.end_seconds.to_bits(),
                l.track_seconds.to_bits(),
                l.speed.0.to_bits(),
                format!("{:?}", l.playback),
                l.hits
            ])
        })
        .collect();
    let groups: Vec<_> = a
        .groups
        .iter()
        .map(|g| {
            json!([
                g.play.asset.0,
                g.also.iter().map(|id| id.0).collect::<Vec<_>>(),
                g.play
                    .segments()
                    .iter()
                    .map(previous::detection)
                    .collect::<Vec<_>>(),
                format!("{:?}", g.play.confidence()),
                g.play.speed().0.to_bits(),
                format!("{:?}", g.play.playback()),
                g.play.total_evidence().hits,
                g.play.total_evidence().windows
            ])
        })
        .collect();
    json!({"keys":a.keys,"lines":lines,"chains":a.trace.chains,"groups":groups,
           "raw":a.trace.detections.iter().map(previous::detection).collect::<Vec<_>>()})
}

// Capture outside the measured operation, after all workers join.
fn write(index: &Index, a: &Answer) -> io::Result<()> {
    let mut out = io::BufWriter::new(io::stdout().lock());
    writeln!(out, "{}", details(a))?;
    let durations: Vec<_> = index
        .assets()
        .iter()
        .map(|a| a.duration_seconds.to_bits())
        .collect();
    writeln!(out, "{}", json!(durations))?;
    for (h, list) in index
        .posting_lists()
        .enumerate()
        .filter(|(_, l)| !l.is_empty())
    {
        let scan = index.scanned_postings(PairHash(h as u32));
        assert!(scan.is_empty() || scan == list);
        write!(out, "{h} {}", scan.len())?;
        for p in list {
            write!(out, " {} {}", p.asset().0, p.frame())?;
        }
        writeln!(out)?;
    }
    writeln!(out, "end")?;
    out.flush()
}

#[cfg(not(feature = "controlled"))]
fn combined(
    old: &[gunfinger_core::store::PeakRecord],
    put: &[gunfinger_core::store::PeakRecord],
) -> Vec<gunfinger_core::store::PeakRecord> {
    let mut all = old.to_vec();
    all.extend_from_slice(put);
    all.sort_by(|a, b| a.header.source.path.cmp(&b.header.source.path));
    all
}

#[cfg(not(feature = "controlled"))]
fn main() -> Result<(), Box<dyn std::error::Error>> {
    use gunfinger_core::identify::PreparedIndex;
    for i in 0..4 {
        let f = previous::fixture(i);
        let edited = if i == 3 {
            combined(&f.old[2..], &f.added)
        } else {
            combined(&f.old, &f.added)
        };
        for records in [&f.old, &edited] {
            let prepared = PreparedIndex::new(Index::build(records)?, Method::Fitted);
            let index = prepared.index();
            let trace = search::trace_with(
                index,
                &f.mix,
                &Profile::CURRENT,
                &Mode::Both.rungs(),
                1,
                Method::Fitted.options(),
                |_, _| {},
            );
            let a = answer(index, trace);
            let operation = prepared.identify(&f.mix, Mode::Both, 1, |_, _| {});
            assert!(
                operation.plays == a.groups
                    && operation.stretches.is_empty()
                    && operation.sample_ranges.is_empty()
                    && operation.settings == Method::Fitted.settings(Mode::Both)
            );
            write(index, &a)?;
        }
    }
    Ok(())
}

#[cfg(feature = "controlled")]
fn main() -> io::Result<()> {
    study::run()
}
