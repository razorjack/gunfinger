//! Build the invented inputs once. Observe the parent core before CLI grouping.
use std::error::Error;
use std::fs::{self, File};
use std::io::Write;
use std::path::Path;

use gunfinger_core::{
    confidence::{Confidence, Evidence, Pass},
    gap_search::{self, GapJoin},
    index::{AssetId, Index},
    library::{Asset, Timestamp},
    peaks::extract_peaks,
    profile::Profile,
    search::{self, Detection, Matcher},
    speed::{self, Playback, SpeedRatio},
    store::{PeakRecord, RecordHeader},
};

type Result<T> = std::result::Result<T, Box<dyn Error>>;
const RATE: usize = 8000;

fn bursts(mut state: u32, from: usize, seconds: usize, speed: f64, pitch: f64) -> Vec<f64> {
    let mut draw = || {
        state = state.wrapping_mul(1664525).wrapping_add(1013904223);
        f64::from(state) / 4294967296.
    };
    let mut signal = vec![0.; seconds * RATE];
    let mut time = 0.;
    while time < 80. {
        let start = (time - from as f64) / speed;
        let duration = (0.09 + 0.18 * draw()) / speed;
        for _ in 0..3 {
            let frequency = (250. + 3100. * draw()) * pitch;
            let amplitude = 0.04 + 0.06 * draw();
            let first = (start * RATE as f64).ceil() as usize;
            let last = ((start + duration) * RATE as f64) as usize;
            for (i, sample) in signal.iter_mut().enumerate().take(last).skip(first) {
                let t = i as f64 / RATE as f64 - start;
                let envelope = (t / 0.005).min(1.) * (-4. * t / duration).exp();
                *sample += amplitude * envelope * (std::f64::consts::TAU * frequency * t).sin();
            }
        }
        time += 0.06 + 0.09 * draw();
    }
    signal
}

fn pcm(signal: &[f64]) -> Vec<i16> {
    signal.iter().map(|x| (x * 32767.) as i16).collect()
}

fn samples(pcm: &[i16]) -> Vec<f32> {
    pcm.iter().map(|&v| f32::from(v) / 32768.).collect()
}

fn chunk(tag: &[u8; 4], bytes: &[u8]) -> Vec<u8> {
    let mut out = tag.to_vec();
    out.extend((bytes.len() as u32).to_le_bytes());
    out.extend(bytes);
    if bytes.len() % 2 == 1 {
        out.push(0);
    }
    out
}

fn wav(path: &Path, data: &[i16], title: &str) -> Result<()> {
    let mut body = b"WAVE".to_vec();
    let mut fmt = b"\x01\0\x01\0".to_vec();
    fmt.extend((RATE as u32).to_le_bytes());
    fmt.extend((2 * RATE as u32).to_le_bytes());
    fmt.extend(b"\x02\0\x10\0");
    body.extend(chunk(b"fmt ", &fmt));
    if !title.is_empty() {
        let mut info = b"INFO".to_vec();
        info.extend(chunk(b"INAM", format!("{title}\0").as_bytes()));
        body.extend(chunk(b"LIST", &info));
    }
    let bytes: Vec<_> = data.iter().flat_map(|x| x.to_le_bytes()).collect();
    body.extend(chunk(b"data", &bytes));
    File::create_new(path)?.write_all(&chunk(b"RIFF", &body))?;
    Ok(())
}

fn main() -> Result<()> {
    let profile = Profile::CURRENT;
    assert_eq!(profile.sample_rate as usize, RATE);
    fs::create_dir("files")?;
    let locked = pcm(&bursts(302, 8, 42, 1.052, 1.));
    let vinyl = pcm(&bursts(301, 0, 64, 1., 1.));
    let mut records = Vec::new();
    for (name, data, title) in [
        ("a.wav", vinyl.clone(), "Burst Alpha"),
        ("b.wav", vinyl, "Burst Beta"),
        ("cover.wav", locked.clone(), ""),
        ("locked.wav", pcm(&bursts(302, 0, 64, 1., 1.)), ""),
        ("loud.wav", pcm(&bursts(303, 0, 70, 1., 1.)), ""),
        ("quiet.wav", pcm(&bursts(304, 0, 64, 1., 1.)), ""),
    ] {
        let file = Path::new("files").join(name);
        wav(&file, &data, title)?;
        records.push(PeakRecord {
            header: RecordHeader {
                profile: profile.id(),
                source: Asset {
                    path: name.into(),
                    size: fs::metadata(file)?.len(),
                    modified: Timestamp {
                        seconds: 0,
                        nanos: 0,
                    },
                },
                duration_seconds: data.len() as f64 / RATE as f64,
            },
            peaks: extract_peaks(&samples(&data), &profile),
        });
    }
    let mut mix = vec![0; 131 * RATE];
    let repeated = pcm(&bursts(301, 7, 38, 1.032, 1.032));
    mix[3 * RATE..41 * RATE].copy_from_slice(&repeated);
    mix[46 * RATE..88 * RATE].copy_from_slice(&locked);
    mix[93 * RATE..].copy_from_slice(&repeated);
    wav(Path::new("mix.wav"), &mix, "")?;

    let mut short = vec![0; 23 * RATE];
    short[4 * RATE..22 * RATE].copy_from_slice(&pcm(&bursts(301, 9, 18, 1.032, 1.032)));
    wav(Path::new("short.wav"), &short, "")?;
    let mut blend = bursts(303, 4, 60, 1.02, 1.02);
    for (left, right) in blend[10 * RATE..]
        .iter_mut()
        .zip(bursts(304, 6, 40, 0.98, 0.98))
    {
        *left += 0.25 * right;
    }
    wav(Path::new("blend.wav"), &pcm(&blend), "")?;
    wav(
        Path::new("absent.wav"),
        &pcm(&bursts(305, 0, 32, 1., 1.)),
        "",
    )?;

    let query = samples(&mix[3 * RATE..]);
    observe("covered", &records, &query)?;
    records.retain(|record| record.header.source.path != "cover.wav");
    observe("open", &records, &query)?;
    check_join();
    Ok(())
}

fn observe(label: &str, records: &[PeakRecord], query: &[f32]) -> Result<()> {
    let index = Matcher::Fitted.index(Index::build(records)?);
    let options = Matcher::Fitted.options();
    let profile = Profile::CURRENT;
    let actual = gap_search::search_key_lock_over_gaps_with_progress(
        &index,
        query,
        &profile,
        1,
        options,
        |_, _| {},
    );
    let first = search::search_with(&index, query, &profile, &speed::ladder(), 1, options);
    let mut ranges = Vec::new();
    let traced = gap_search::over_gaps(
        first,
        query.len(),
        profile.sample_rate,
        GapJoin::ConfidentFirst,
        options,
        |range| {
            ranges.push(range.clone());
            search::search_with(
                &index,
                &query[range],
                &profile,
                &speed::key_lock_ladder(),
                1,
                options,
            )
        },
    );
    assert_eq!(actual.detections, traced.detections);
    assert_eq!(actual.stretches, traced.stretches);
    assert_eq!(ranges.len(), actual.stretches.len());
    println!("{label} {}", ranges.len());
    for ((start, end), range) in actual.stretches.iter().zip(ranges) {
        println!("{start} {end} {} {}", range.start, range.end);
    }
    Ok(())
}

fn check_join() {
    let detection = |id, hits, windows| Detection {
        asset: AssetId(id),
        start_seconds: 10.,
        end_seconds: 40.,
        track_start_seconds: 0.,
        track_end_seconds: 30.,
        speed: SpeedRatio(1.),
        playback: Playback::Turntable,
        evidence: Evidence {
            hits,
            windows,
            pass: Pass::Fitted,
            counted: None,
            overlapping: None,
        },
    };
    let confident = detection(0, 317, 3);
    let possible = Detection {
        start_seconds: 20.,
        end_seconds: 38.,
        track_start_seconds: 10.,
        track_end_seconds: 28.072,
        playback: Playback::KeyLocked,
        speed: SpeedRatio(1.004),
        ..detection(0, 426, 2)
    };
    assert_eq!(possible.evidence.confidence(), Confidence::Possible);
    assert_eq!(confident.evidence.confidence(), Confidence::Confident);
    let tie = detection(1, 317, 2);
    let high = detection(2, 510, 2);
    let options = Matcher::Fitted.options();
    let input = vec![
        tie.clone(),
        possible.clone(),
        confident.clone(),
        high.clone(),
    ];
    assert_eq!(
        GapJoin::Hits.join(input.clone(), options),
        [high.clone(), possible, tie.clone()]
    );
    assert_eq!(
        GapJoin::ConfidentFirst.join(input, options),
        [high, tie, confident]
    );
    println!("join ok");
}
