#![forbid(unsafe_code)]

use std::error::Error;
use std::fs::{self, File};
use std::io::{BufWriter, Write};
use std::path::Path;
use std::sync::atomic::{AtomicUsize, Ordering};
use std::time::Duration;

use gunfinger_core::{
    confidence::Confidence,
    decode::{Excerpt, decode},
    gap_search,
    index::Index,
    library::{Asset, Timestamp},
    peaks::extract_peaks,
    plays,
    profile::Profile,
    search::{self, Matcher},
    speed::{self, Playback},
    store::{PeakRecord, RecordHeader},
};

type Result<T> = std::result::Result<T, Box<dyn Error>>;
const RATE: u32 = 8000;

fn noise(mut state: u32, seconds: u32) -> Vec<i16> {
    (0..RATE * seconds)
        .map(|_| {
            state = state.wrapping_mul(1664525).wrapping_add(1013904223);
            (state >> 16) as i16 / 2
        })
        .collect()
}

fn fixture(path: &str, data: &[i16], start: u64) -> Result<Vec<f32>> {
    let bytes = u32::try_from(data.len() * 2)?;
    let mut out = BufWriter::new(File::create_new(path)?);
    out.write_all(b"RIFF")?;
    out.write_all(&(36 + bytes).to_le_bytes())?;
    out.write_all(b"WAVEfmt \x10\0\0\0\x01\0\x01\0")?;
    out.write_all(&RATE.to_le_bytes())?;
    out.write_all(&(2 * RATE).to_le_bytes())?;
    out.write_all(b"\x02\0\x10\0data")?;
    out.write_all(&bytes.to_le_bytes())?;
    for v in data {
        out.write_all(&v.to_le_bytes())?;
    }
    out.flush()?;
    let excerpt = Excerpt {
        start: (start > 0).then(|| Duration::from_secs(start)),
        duration: None,
    };
    let decoded = decode(Path::new(path), RATE, excerpt)?;
    let samples: Vec<_> = data[start as usize * RATE as usize..]
        .iter()
        .map(|&v| f32::from(v) / 32768.)
        .collect();
    if !samples
        .iter()
        .map(|x| x.to_bits())
        .eq(decoded.samples.iter().map(|x| x.to_bits()))
    {
        return Err("unequal PCM".into());
    }
    Ok(samples)
}

fn row(
    kind: &str,
    start: f64,
    end: f64,
    reference: (f64, f64),
    speed: f64,
    mode: Playback,
    level: Confidence,
    counts: (u32, u32),
) {
    let playback = match mode {
        Playback::Turntable => "turntable",
        Playback::KeyLocked => "key-locked",
    };
    let (left, right) = reference;
    let (windows, hits) = counts;
    println!(
        "{kind} {start} {end} {left} {right} {speed} {playback} {} {windows} {hits}",
        format!("{level:?}").to_lowercase()
    );
}

fn main() -> Result<()> {
    let profile = Profile::CURRENT;
    if profile.sample_rate != RATE {
        return Err("unexpected sample rate".into());
    }
    fs::create_dir("files")?;
    let source = noise(17, 48);
    let mut records = Vec::new();
    for name in ["a.wav", "b.wav"] {
        let path = format!("files/{name}");
        let samples = fixture(&path, &source, 0)?;
        let asset = Asset {
            path: name.into(),
            size: fs::metadata(path)?.len(),
            modified: Timestamp {
                seconds: 0,
                nanos: 0,
            },
        };
        records.push(PeakRecord {
            header: RecordHeader {
                profile: profile.id(),
                source: asset,
                duration_seconds: samples.len() as f64 / f64::from(RATE),
            },
            peaks: extract_peaks(&samples, &profile),
        });
    }
    let mut mix = noise(39, 18);
    mix.extend(&source);
    let present = fixture("present.wav", &mix, 2)?;
    let absent = fixture("absent.wav", &noise(61, 64), 0)?;
    for matcher in [Matcher::Fitted, Matcher::SinglePass] {
        let index = matcher.index(Index::build(&records)?);
        for (case, samples, offset) in [("present", &present, 2.), ("absent", &absent, 0.)] {
            for mode in ["both", "turntable", "key-lock", "gaps"] {
                if matcher == Matcher::SinglePass && mode != "both" {
                    continue;
                }
                let mut rungs = speed::ladder();
                if mode == "key-lock" {
                    rungs = speed::key_lock_ladder();
                }
                if mode == "both" {
                    rungs.extend(speed::key_lock_ladder());
                }
                let progress = AtomicUsize::new(0);
                let report = |done: usize, total: usize| {
                    assert_eq!(total, rungs.len());
                    assert_eq!(done, progress.fetch_add(1, Ordering::Relaxed) + 1);
                };
                let found = if mode == "gaps" {
                    gap_search::search_key_lock_over_gaps_with_progress(
                        &index,
                        samples,
                        &profile,
                        1,
                        matcher.options(),
                        report,
                    )
                    .detections
                } else {
                    search::search_with_progress(
                        &index,
                        samples,
                        &profile,
                        &rungs,
                        1,
                        matcher.options(),
                        report,
                    )
                };
                let counts = progress.into_inner();
                assert_eq!(counts, rungs.len());
                println!("case {case} {matcher:?} {mode} {}", counts);
                for same in plays::merge_same_audio(plays::group(&found)) {
                    let p = same.play;
                    print!("files {}", index.asset(p.asset).path);
                    for id in same.also {
                        print!(" {}", index.asset(id).path);
                    }
                    println!();
                    let total = p.total_evidence();
                    row(
                        "play",
                        offset + p.start_seconds(),
                        offset + p.end_seconds(),
                        (p.track_start_seconds(), p.track_end_seconds()),
                        p.speed().0,
                        p.playback(),
                        p.confidence(),
                        (total.windows, total.hits),
                    );
                    for s in p.segments() {
                        row(
                            "segment",
                            offset + s.start_seconds,
                            offset + s.end_seconds,
                            (s.track_start_seconds, s.track_end_seconds),
                            s.speed.0,
                            s.playback,
                            s.evidence.confidence(),
                            (s.evidence.windows, s.evidence.hits),
                        );
                    }
                }
            }
        }
    }
    Ok(())
}
