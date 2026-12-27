//! Differential client for 1420. Run in the generated 1410 inputs directory.
use std::error::Error;
use std::fs;
use std::path::Path;
use std::sync::Mutex;
use std::time::Duration;

use gunfinger_core::{
    confidence::{Confidence, WindowRule},
    decode::{Excerpt, decode},
    gap_search::{self, GapJoin},
    hash,
    identify::{Identification, Method, Mode, PreparedIndex, Settings},
    index::Index,
    library::{Asset, Timestamp},
    peaks::extract_peaks,
    plays::{self, SameAudio},
    profile::Profile,
    search::{self, Matcher, Options},
    speed,
    store::{PeakRecord, RecordHeader},
};

type Result<T> = std::result::Result<T, Box<dyn Error>>;

// These particular WAVs end with one little-endian i16 data chunk.
fn samples(path: &Path, start: u64) -> Result<Vec<f32>> {
    let bytes = fs::read(path)?;
    let at = bytes
        .windows(4)
        .position(|w| w == b"data")
        .ok_or("missing data")?;
    let size = u32::from_le_bytes(bytes[at + 4..at + 8].try_into()?) as usize;
    assert_eq!(at + 8 + size, bytes.len());
    let pcm: Vec<_> = bytes[at + 8 + start as usize * 16000..]
        .chunks_exact(2)
        .map(|pair| f32::from(i16::from_le_bytes([pair[0], pair[1]])) / 32768.)
        .collect();
    let excerpt = Excerpt {
        start: Some(Duration::from_secs(start)),
        duration: None,
    };
    assert_eq!(decode(path, 8000, excerpt)?.samples, pcm);
    Ok(pcm)
}

fn library() -> Result<Vec<PeakRecord>> {
    let profile = Profile::CURRENT;
    assert_eq!(profile.sample_rate, 8000);
    let mut records = Vec::new();
    for file in [
        "a.wav",
        "b.wav",
        "cover.wav",
        "locked.wav",
        "loud.wav",
        "quiet.wav",
    ] {
        let path = Path::new("files").join(file);
        let pcm = samples(&path, 0)?;
        records.push(PeakRecord {
            header: RecordHeader {
                profile: profile.id(),
                source: Asset {
                    path: file.into(),
                    size: fs::metadata(path)?.len(),
                    modified: Timestamp {
                        seconds: 0,
                        nanos: 0,
                    },
                },
                duration_seconds: pcm.len() as f64 / 8000.,
            },
            peaks: extract_peaks(&pcm, &profile),
        });
    }
    Ok(records)
}

fn files<'a>(index: &'a Index, group: &SameAudio) -> Vec<&'a str> {
    std::iter::once(group.play.asset)
        .chain(group.also.iter().copied())
        .map(|id| index.asset(id).path.as_str())
        .collect()
}

fn compare(
    records: &[PeakRecord],
    pcm: &[f32],
    method: Method,
    mode: Mode,
    jobs: usize,
) -> Result<Identification> {
    let (matcher, window_rule) = match method {
        Method::Fitted => (Matcher::Fitted, None),
        Method::FittedShifted => (Matcher::Fitted, Some(WindowRule::Shifted)),
        Method::SinglePass => (Matcher::SinglePass, None),
    };
    let options = Options {
        window_rule,
        ..matcher.options()
    };
    let profile = Profile::CURRENT;
    let index = matcher.index(Index::build(records)?);
    let ladder = match mode {
        Mode::Both => speed::ladder()
            .into_iter()
            .chain(speed::key_lock_ladder())
            .collect(),
        Mode::Turntable | Mode::Gaps => speed::ladder(),
        Mode::KeyLock => speed::key_lock_ladder(),
    };
    let expected = Mutex::new(Vec::new());
    let first = search::search_with_progress(
        &index,
        pcm,
        &profile,
        &ladder,
        jobs,
        options,
        |done, total| expected.lock().unwrap().push((done, total)),
    );
    let mut ranges = Vec::new();
    let (detections, spans) = if mode == Mode::Gaps {
        let over = gap_search::over_gaps(
            first,
            pcm.len(),
            8000,
            GapJoin::ConfidentFirst,
            options,
            |range| {
                ranges.push(range.clone());
                search::search_with(
                    &index,
                    &pcm[range],
                    &profile,
                    &speed::key_lock_ladder(),
                    jobs,
                    options,
                )
            },
        );
        (over.detections, over.stretches)
    } else {
        (first, Vec::new())
    };
    let groups = plays::merge_same_audio(plays::group(&detections));
    let settings = Settings {
        method,
        mode,
        profile: profile.id(),
        hashes: hash::design(),
        matching: search::design(matcher),
        confidence: match window_rule {
            Some(rule) => format!("{}; play=max-segment", rule.text()),
            None => format!("{}; play=max-segment", matcher.pass().rule()),
        },
        key_lock_over_gaps: (mode == Mode::Gaps).then(gap_search::key_lock_over_gaps_design),
    };

    let prepared = PreparedIndex::new(Index::build(records)?, method);
    let progress = Mutex::new(Vec::new());
    assert_eq!(method.settings(mode), settings);
    let result = prepared.identify(pcm, mode, jobs, |done, total| {
        progress.lock().unwrap().push((done, total))
    });
    assert_eq!(result.settings, settings);
    assert_eq!(result.stretches, spans);
    assert_eq!(result.sample_ranges, ranges);
    assert_eq!(result.plays, groups);
    for (a, b) in result.plays.iter().zip(&groups) {
        assert_eq!(files(prepared.index(), a), files(&index, b));
        assert_eq!(a.play.confidence(), b.play.confidence());
        assert_eq!(a.play.total_evidence(), b.play.total_evidence());
    }
    let parts = ladder.len() * if pcm.len() > 120 * 8000 { 2 } else { 1 };
    for counts in [expected, progress] {
        let mut counts = counts.into_inner().unwrap();
        if jobs > 1 {
            counts.sort_unstable();
        }
        assert_eq!(counts, (1..=parts).map(|i| (i, parts)).collect::<Vec<_>>());
    }
    println!(
        "{method:?} {mode:?} jobs={jobs} parts={parts} plays={} ranges={ranges:?}",
        groups.len()
    );
    Ok(result)
}

fn main() -> Result<()> {
    let mut records = library()?;
    let mix = samples(Path::new("mix.wav"), 3)?;
    let covered = compare(&records, &mix, Method::Fitted, Mode::Gaps, 1)?;
    assert!(covered.stretches.is_empty() && covered.sample_ranges.is_empty());
    let all = Index::build(&records)?;
    assert!(
        covered
            .plays
            .iter()
            .any(|g| files(&all, g) == ["cover.wav"])
    );
    assert!(
        !covered
            .plays
            .iter()
            .any(|g| files(&all, g).contains(&"locked.wav"))
    );
    let short = samples(Path::new("short.wav"), 3)?;
    for (method, grade) in [
        (Method::Fitted, Confidence::Possible),
        (Method::FittedShifted, Confidence::Confident),
    ] {
        let result = compare(&records, &short, method, Mode::Turntable, 1)?;
        assert_eq!(result.plays.len(), 1);
        assert_eq!(result.plays[0].play.confidence(), grade);
        assert_eq!(files(&all, &result.plays[0]), ["a.wav", "b.wav"]);
    }
    let absent = samples(Path::new("absent.wav"), 0)?;
    assert!(
        compare(&records, &absent, Method::Fitted, Mode::Both, 2)?
            .plays
            .is_empty()
    );
    let blend = samples(Path::new("blend.wav"), 0)?;
    assert!(
        !compare(&records, &blend, Method::Fitted, Mode::Turntable, 1)?
            .plays
            .is_empty()
    );
    records.retain(|r| r.header.source.path != "cover.wav");
    let index = Index::build(&records)?;
    for mode in [Mode::Both, Mode::Turntable, Mode::KeyLock, Mode::Gaps] {
        for method in [Method::Fitted, Method::FittedShifted, Method::SinglePass] {
            let result = compare(&records, &mix, method, mode, 2)?;
            if method == Method::Fitted && mode == Mode::Gaps {
                assert_eq!(result.stretches, [(27.588953125000003, 100.027046875)]);
                assert_eq!(result.sample_ranges, [220712..800216]);
                assert!(result.plays.iter().any(
                    |g| files(&index, g) == ["a.wav", "b.wav"] && g.play.segments().len() == 2
                ));
                assert!(
                    result
                        .plays
                        .iter()
                        .any(|g| files(&index, g) == ["locked.wav"]
                            && g.play.confidence() == Confidence::Confident)
                );
            }
        }
    }
    Ok(())
}
