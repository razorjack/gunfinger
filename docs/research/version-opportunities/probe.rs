//! Release client for the two scratch copies. Input contains no roles.
#![forbid(unsafe_code)]
use gunfinger_core::{
    decode::{Excerpt, decode},
    identify::{Method, Mode, PreparedIndex},
    index::Index,
    library::{Asset, Timestamp},
    peaks::extract_peaks,
    profile::Profile,
    search::{Detection, search_with},
    store::{PeakRecord, RecordHeader},
};
use std::error::Error;
use std::io::{self, BufRead};
use std::path::Path;

fn samples(path: &Path) -> Result<Vec<f32>, Box<dyn Error>> {
    Ok(decode(path, Profile::CURRENT.sample_rate, Excerpt::default())?.samples)
}

fn record(root: &Path, name: &str) -> Result<PeakRecord, Box<dyn Error>> {
    let audio = samples(&root.join("library").join(name))?;
    let profile = Profile::CURRENT;
    Ok(PeakRecord {
        header: RecordHeader {
            profile: profile.id(),
            source: Asset {
                path: name.into(),
                size: 0,
                modified: Timestamp {
                    seconds: 0,
                    nanos: 0,
                },
            },
            duration_seconds: audio.len() as f64 / f64::from(profile.sample_rate),
        },
        peaks: extract_peaks(&audio, &profile),
    })
}

fn report(d: &Detection) {
    println!(
        "D {} {:?} {:?} {:?} {} {} {:?} {:?}",
        d.asset.0,
        d.playback,
        d.evidence.pass,
        d.evidence.confidence(),
        d.evidence.windows,
        d.evidence.hits,
        [
            d.speed.0,
            d.start_seconds,
            d.end_seconds,
            d.track_start_seconds,
            d.track_end_seconds
        ],
        d
    );
}

fn main() -> Result<(), Box<dyn Error>> {
    let arg = std::env::args().nth(1).ok_or("missing input root")?;
    let root = Path::new(&arg);
    let mut lines = io::stdin().lock().lines();
    let names = lines.next().ok_or("missing membership")??;
    let records = names
        .split_whitespace()
        .map(|n| record(root, n))
        .collect::<Result<Vec<_>, _>>()?;
    let profile = Profile::CURRENT;
    let method = Method::Fitted;
    let ladder = Mode::Both.rungs();
    println!("S {} {:?}", ladder.len(), method.settings(Mode::Both));
    for line in lines {
        let line = line?;
        let (assets, queries) = line.split_once('|').ok_or("expected index and queries")?;
        let subset = assets
            .split_whitespace()
            .map(|n| {
                records
                    .get(n.parse::<usize>()?)
                    .cloned()
                    .ok_or_else(|| "bad ordinal".into())
            })
            .collect::<Result<Vec<_>, Box<dyn Error>>>()?;
        let index = PreparedIndex::new(Index::build(&subset)?, method);
        println!("I {}", index.index().posting_count());
        for a in index.index().assets() {
            println!(
                "A {} {:?}",
                a.path,
                (a.duration_seconds * f64::from(profile.sample_rate)).round() as usize
            );
        }
        for query in queries.split_whitespace() {
            let audio = samples(&root.join("queries").join(query))?;
            println!("Q {} {}", query, audio.len());
            for d in search_with(
                index.index(),
                &audio,
                &profile,
                &ladder,
                6,
                method.options(),
            ) {
                report(&d);
            }
            println!("E");
        }
    }
    Ok(())
}
