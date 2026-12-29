#![forbid(unsafe_code)]

mod fixtures;

use fixtures::{CASES, Fixture};
use gunfinger_core::confidence::Confidence;
use gunfinger_core::gap_search::{GapJoin, over_gaps};
use gunfinger_core::identify::{Cancellation, Identification, Method, Mode};
use gunfinger_core::plays::{group, merge_same_audio};
use gunfinger_core::profile::Profile;
use gunfinger_core::search::{Detection, Trace, trace_with};
use gunfinger_core::speed::ladder;
use std::sync::Mutex;

fn traced(f: &Fixture, samples: &[f32], mode: Mode, jobs: usize) -> Trace {
    let trace = trace_with(
        f.index.index(),
        samples,
        &Profile::CURRENT,
        &mode.rungs(),
        jobs,
        Method::Fitted.options(),
        |_, _| {},
    );
    assert_eq!(trace.chains.len(), trace.detections.len());
    for (chain, d) in trace.chains.iter().zip(&trace.detections) {
        assert!(chain.len() >= 2 && chain.iter().all(|&i| trace.lines[i].asset == d.asset));
    }
    println!(
        "trace {:?} {:?} {:?}",
        trace.lines, trace.chains, trace.detections
    );
    trace
}

fn explicit(f: &Fixture, jobs: usize, answer: &Identification) -> Vec<Detection> {
    let first = if f.mode == Mode::Gaps {
        Mode::Turntable
    } else {
        f.mode
    };
    let mut detections = traced(f, &f.samples, first, jobs).detections;
    if f.mode == Mode::Gaps {
        let recovery = over_gaps(
            detections,
            f.samples.len(),
            8000,
            GapJoin::ConfidentFirst,
            Method::Fitted.options(),
            |span| traced(f, &f.samples[span], Mode::KeyLock, jobs).detections,
        );
        assert!(!recovery.sample_ranges.is_empty());
        assert_eq!(answer.sample_ranges, recovery.sample_ranges);
        assert_eq!(answer.stretches, recovery.stretches);
        detections = recovery.detections;
    }
    assert_eq!(answer.plays, merge_same_audio(group(&detections)));
    detections
}

fn check(
    case: &str,
    f: &Fixture,
    jobs: usize,
    answer: &Identification,
    mut progress: Vec<(usize, usize)>,
) -> Vec<Detection> {
    let blocks = if case == "long" { 2 } else { 1 };
    let parts = blocks
        * if f.mode == Mode::Gaps {
            ladder().len()
        } else {
            f.mode.rungs().len()
        };
    progress.sort_unstable();
    assert!(progress.iter().copied().eq((1..=parts).map(|p| (p, parts))));
    assert_eq!(answer.settings, Method::Fitted.settings(f.mode));
    println!(
        "result {case} {:?} {:?} {:?} {:?} {progress:?}",
        answer.settings, answer.plays, answer.stretches, answer.sample_ranges
    );
    let detections = explicit(f, jobs, answer);
    for d in &detections {
        println!(
            "clock {:?} {} {:016x}",
            d.evidence.confidence(),
            d.asset.0,
            d.track_end_seconds.to_bits()
        );
    }
    match case {
        "normal" => {
            assert!(
                detections
                    .iter()
                    .any(|d| d.evidence.confidence() == Confidence::Weak)
            );
            assert!(
                answer
                    .plays
                    .iter()
                    .any(|p| !p.also.is_empty() && p.play.confidence() == Confidence::Confident)
            );
        }
        "wide" => assert!(detections.is_empty()),
        "long" | "skew" => assert!(
            answer
                .plays
                .iter()
                .any(|p| p.play.confidence() == Confidence::Confident)
        ),
        _ => (),
    }
    detections
}

#[cfg(feature = "measured")]
fn interrupted(f: &Fixture, case: &str, jobs: usize) {
    use gunfinger_core::{identify::SearchError, meter::Request};
    if jobs != 3 {
        return;
    }
    if case == "wide" {
        let r = Request::new(Some(1 << 20), false);
        let result = r.run(|| f.index.identify(&f.samples, f.mode, jobs, |_, _| {}));
        r.report("tight");
        assert!(matches!(result, Err(SearchError::Capacity)));
    }
    if case == "normal" {
        let r = Request::new(Some(1 << 30), false);
        let stop = Cancellation::default();
        let result = r.run(|| {
            f.index
                .identify_with_cancel(&f.samples, f.mode, jobs, &stop, |_, _| stop.cancel())
        });
        r.report("cancel");
        assert!(matches!(result, Err(SearchError::Cancelled)));
    }
}

fn main() {
    let jobs: usize = std::env::args().nth(1).unwrap().parse().unwrap();
    assert!(matches!(jobs, 1 | 3));
    for case in CASES {
        let f = fixtures::make(case);
        let progress = Mutex::new(Vec::new());
        let search = || {
            f.index
                .identify_with_cancel(
                    &f.samples,
                    f.mode,
                    jobs,
                    &Cancellation::default(),
                    |a, b| progress.lock().unwrap().push((a, b)),
                )
                .unwrap()
        };
        #[cfg(not(feature = "measured"))]
        let answer = search();
        #[cfg(feature = "measured")]
        let answer = {
            use gunfinger_core::meter::Request;
            let limit = match std::env::args().nth(2).unwrap().as_str() {
                "native" => None,
                "budget" => Some(1 << 30),
                _ => unreachable!(),
            };
            if limit.is_some() {
                interrupted(&f, case, jobs);
            }
            let r = Request::new(limit, false);
            let answer = r.run(search);
            r.report(case);
            assert!(r.evidence().is_none());
            let diagnostic = Request::new(limit, true);
            let other = diagnostic
                .run(|| f.index.identify(&f.samples, f.mode, jobs, |_, _| {}))
                .unwrap();
            assert_eq!(other.plays, answer.plays);
            assert_eq!(other.settings, answer.settings);
            assert_eq!(other.sample_ranges, answer.sample_ranges);
            assert_eq!(other.stretches, answer.stretches);
            (answer, diagnostic.evidence().unwrap())
        };
        #[cfg(feature = "measured")]
        let (answer, captured) = answer;
        let evidence = check(case, &f, jobs, &answer, progress.into_inner().unwrap());
        #[cfg(feature = "measured")]
        assert_eq!(format!("{captured:?}"), format!("{evidence:?}"));
        println!("detections {evidence:?}");
    }
}
