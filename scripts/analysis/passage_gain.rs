//! 1180. Blind paired search of one catalogue and one directory of queries.
#![forbid(unsafe_code)]
use gunfinger_core::confidence::{Evidence, Pass, WindowRule};
use gunfinger_core::decode::{Excerpt, decode};
use gunfinger_core::index::Index;
use gunfinger_core::library::Library;
use gunfinger_core::parallel::map_in_order;
use gunfinger_core::peaks::extract_peaks;
use gunfinger_core::profile::Profile;
use gunfinger_core::search::{Detection, Grid, Matcher, Measurement, Pair, compare};
use gunfinger_core::speed::{Playback, key_lock_ladder, ladder};
use gunfinger_core::store::{PeakRecord, RecordHeader};
use serde_json::{Value, json};
use std::error::Error;
use std::path::Path;

type Result<T> = std::result::Result<T, Box<dyn Error + Send + Sync>>;
const P: Profile = Profile::CURRENT;

fn amplify(audio: &[f32]) -> Vec<f32> {
    let factor = 10_f64.powf(6.0 / 20.0) as f32;
    audio.iter().map(|x| x * factor).collect()
}

fn detection(id: usize, d: &Detection) -> Value {
    let e = d.evidence;
    let native = Evidence {
        overlapping: None,
        ..e
    };
    json!({"id":id,"file":d.asset.0,"span":[d.start_seconds,d.end_seconds],
        "track":[d.track_start_seconds,d.track_end_seconds],
        "speed":d.speed.0,"locked":d.playback==Playback::KeyLocked,
        "native":[e.hits,e.windows],"shift":e.overlapping.map_or([0,0],|o|[o.shifted_hits,o.shifted_windows]),
        "overlap":e.overlapping.map_or([0,0],|o|[o.hits,o.windows]),
        "L":native.is_confident(),"B":e.is_confident(),"fitted":e.pass==Pass::Fitted})
}

fn records(m: &Measurement) -> Value {
    let rows: Vec<_> = m
        .candidates
        .iter()
        .enumerate()
        .filter_map(|(id, d)| Some(detection(id, d.as_ref()?)))
        .collect();
    json!({"rows":rows,"kept":m.kept,"elapsed":m.elapsed.as_secs_f64()})
}

fn grid(pair: &Pair) -> Value {
    let fits: Vec<_> = pair
        .attempts
        .iter()
        .map(|(id, a)| {
            json!({
                "id":id,"file":a.asset.0,"slice":[a.span.start,a.span.end],"pivot":a.pivot,
                "speed":a.rung.speed().0,"locked":a.rung.playback()==Playback::KeyLocked
            })
        })
        .collect();
    json!({"fits":fits,"ordinary":records(&pair.ordinary),"gain":records(&pair.raised)})
}

fn same(a: &Measurement, b: &Measurement) -> bool {
    a.kept == b.kept
        && a.candidates.len() == b.candidates.len()
        && a.candidates.iter().zip(&b.candidates).all(|(x, y)| {
            let mut plain = y.clone();
            if let Some(d) = &mut plain {
                d.evidence.overlapping = None;
            }
            x == &plain
        })
}

fn run(index: &Index, path: &Path) -> Result<Value> {
    let audio = decode(path, P.sample_rate, Excerpt::default())?.samples;
    let start = std::time::Instant::now();
    let raised = amplify(&audio);
    let scale = start.elapsed().as_secs_f64();
    let mut rungs = ladder();
    rungs.extend(key_lock_ladder());
    if !raised.iter().all(|x| x.is_finite()) || audio.len() != raised.len() || rungs.len() != 82 {
        return Err("invalid samples or ladder".into());
    }
    let search = |grid, window_rule| {
        let mut options = Matcher::Fitted.options();
        options.grid = grid;
        options.window_rule = window_rule;
        compare(index, &audio, &raised, &rungs, options)
    };
    let l = search(Grid::First, None)?;
    let b = search(Grid::First, Some(WindowRule::Shifted))?;
    if l.attempts != b.attempts || !same(&l.ordinary, &b.ordinary) || !same(&l.raised, &b.raised) {
        return Err("shifted recount changed first grid".into());
    }
    let s = search(Grid::Second, None)?;
    Ok(
        json!({"samples":audio.len(),"scale":scale,"default":[l.ordinary.elapsed.as_secs_f64(),l.raised.elapsed.as_secs_f64()],
        "first":grid(&b),"second":grid(&s)}),
    )
}

fn main() -> Result<()> {
    let args: Vec<_> = std::env::args().skip(1).collect();
    let [root, queries, jobs] = args.as_slice() else {
        return Err("expected library queries jobs".into());
    };
    let jobs = jobs.parse()?;
    if !(1..=16).contains(&jobs) {
        return Err("bad mode or jobs".into());
    }
    let library = Library::scan(Path::new(root))?;
    let records = map_in_order(&library.assets, jobs, |asset| -> Result<_> {
        let audio = decode(
            &library.absolute_path(asset),
            P.sample_rate,
            Excerpt::default(),
        )?;
        let peaks = extract_peaks(&audio.samples, &P);
        if peaks.is_empty() || !audio.samples.iter().all(|v| v.is_finite()) {
            return Err("invalid reference".into());
        }
        Ok(PeakRecord {
            header: RecordHeader {
                profile: P.id(),
                source: asset.clone(),
                duration_seconds: audio.duration().as_secs_f64(),
            },
            peaks,
        })
    })
    .into_iter()
    .collect::<Result<Vec<_>>>()?;
    let index = Matcher::Fitted.index(Index::build(&records)?);
    if !index
        .assets()
        .iter()
        .map(|a| &a.path)
        .eq(records.iter().map(|r| &r.header.source.path))
    {
        return Err("index differs".into());
    }
    let excluded: Vec<_> = index
        .posting_lists()
        .enumerate()
        .filter_map(|(i, p)| {
            (!p.is_empty()
                && index
                    .scanned_postings(gunfinger_core::hash::PairHash(i as u32))
                    .is_empty())
            .then_some(i)
        })
        .collect();
    println!(
        "{}",
        json!({"files":index.assets().iter().map(|a|(&a.path,a.duration_seconds)).collect::<Vec<_>>(),
        "postings":index.posting_count(),"excluded":excluded})
    );
    let batch = Library::scan(Path::new(queries))?;
    for chunk in batch.assets.chunks(32) {
        for (q, result) in chunk.iter().zip(map_in_order(chunk, jobs, |a| {
            run(&index, &batch.absolute_path(a))
        })) {
            println!("{}", json!({"query":q.path,"rows":result?}));
        }
    }
    Ok(())
}
