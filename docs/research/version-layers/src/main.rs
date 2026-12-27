mod layers;

use gunfinger_core::{
    confidence::Pass,
    decode::{Excerpt, decode},
    index::Index,
    library::{Asset, Timestamp},
    profile::Profile,
    search::{self, Matcher},
    speed,
    store::PeakStore,
};
use layers::{RATE, measure, patch};
use serde::Deserialize;
use serde_json::{Value, json};
use std::path::{Path, PathBuf};

#[derive(Deserialize)]
struct Input {
    source: PathBuf,
    reference: PathBuf,
    scratch_store: PathBuf,
    key: String,
    size: u64,
    seconds: i64,
    nanos: u32,
    start: f64,
    cases: Vec<Case>,
}

#[derive(Deserialize)]
struct Case {
    audio: PathBuf,
    percent: i32,
}

fn audio(path: &Path) -> Result<Vec<f32>, String> {
    let x = decode(path, RATE as u32, Excerpt::default())
        .map_err(|_| "decode failed")?
        .samples;
    if x.is_empty() || x.iter().any(|v| !v.is_finite()) {
        return Err("empty or invalid audio".into());
    }
    Ok(x)
}

// Linear interpolation at the diagnostic rate. The self comparison
// includes both interpolation error and the actual lossy query path.
fn sample(y: &[f32], start: f64, speed: f64, n: usize) -> Option<Vec<f32>> {
    if start < 0. || !start.is_finite() || !(0.8..1.2).contains(&speed) {
        return None;
    }
    (0..n)
        .map(|i| {
            let t = start * RATE as f64 + i as f64 * speed;
            let j = t.floor() as usize;
            let a = *y.get(j)?;
            Some(a + (*y.get(j + 1)? - a) * t.fract() as f32)
        })
        .collect()
}

fn compare(x: &[f32], y: &[f32], refine: bool) -> Result<Value, String> {
    if x.len() != y.len() || !x.len().is_multiple_of(RATE) {
        return Err("unequal or partial blocks".into());
    }
    let patches = x
        .as_chunks::<RATE>()
        .0
        .iter()
        .zip(y.as_chunks::<RATE>().0.iter())
        .map(|(a, b)| patch(a, b, refine))
        .collect::<Result<Vec<_>, _>>()?;
    Ok(json!(measure(&patches)?))
}

fn controls(x: &[f32]) -> Result<Value, String> {
    let gain: Vec<_> = x.iter().map(|v| v * 0.25).collect();
    let mut eq = x.to_vec();
    for i in 1..x.len() {
        eq[i] = 0.6 * x[i] + 0.4 * x[i - 1];
    }
    let mut layer = x.to_vec();
    for i in 0..x.len() {
        if (10..20).contains(&(i / RATE)) {
            layer[i] += 0.5 * x[i - 3 * RATE / 8];
        }
    }
    let mut shifted = x.to_vec();
    shifted.rotate_left(RATE / 2);
    Ok(json!({
        "gain":compare(x,&gain,true)?,
        "eq":compare(x,&eq,true)?,
        "added":compare(x,&layer,true)?,
        "masked":compare(&layer,x,true)?,
        "shift":compare(x,&shifted,true)?
    }))
}

fn outside(
    source: &[f32],
    reference: &[f32],
    start: f64,
    intercept: f64,
    speed: f64,
) -> Result<Vec<Value>, String> {
    let mut out = vec![];
    for (i, x) in source.as_chunks::<{ 10 * RATE }>().0.iter().enumerate() {
        let t = (i * 10) as f64;
        if t + 10. > start && t < start + 30. * 1.03 {
            continue;
        }
        let Some(y) = sample(reference, intercept + (t - start) * speed, speed, x.len()) else {
            continue;
        };
        out.push(json!({"start":t,"data":compare(x,&y,true)?}));
    }
    Ok(out)
}

fn overlap(second: u32, start: f64, end: f64) -> f64 {
    let t = f64::from(second);
    (end.min(t + 1.) - start.max(t)).max(0.)
}

fn run(input: Input) -> Result<Value, String> {
    let asset = Asset {
        path: input.key,
        size: input.size,
        modified: Timestamp {
            seconds: input.seconds,
            nanos: input.nanos,
        },
    };
    if !asset.matches_file(&input.reference) {
        return Err("reference changed".into());
    }
    let profile = Profile::CURRENT;
    let store = PeakStore::open(&input.scratch_store).map_err(|_| "scratch store unavailable")?;
    let record = store
        .load(&asset, &profile)
        .map_err(|_| "reference record mismatch")?;
    let matcher = Matcher::Fitted;
    let index = matcher.index(Index::build(&[record]).map_err(|_| "cannot build transient index")?);
    let source = audio(&input.source)?;
    let reference = audio(&input.reference)?;
    let mut results = vec![];
    for case in input.cases {
        let x = audio(&case.audio)?;
        if x.len() != 30 * RATE {
            return Err("expected exactly 30 s".into());
        }
        let trace = search::trace_with(
            &index,
            &x,
            &profile,
            &speed::ladder(),
            1,
            matcher.options(),
            |_, _| {},
        );
        let mut row =
            json!({"percent":case.percent,"samples":x.len(),"detections":trace.detections.len()});
        let original = sample(
            &source,
            input.start,
            1. + f64::from(case.percent) / 100.,
            x.len(),
        );
        if let Some(y) = &original {
            row["self"] = compare(&x, y, true)?;
        } else {
            row["source_projection_failed"] = json!(true);
        }
        if case.percent == 0 {
            row["controls"] = controls(&x)?;
        }
        let Some((i, d)) = trace
            .detections
            .iter()
            .enumerate()
            .filter(|(_, d)| d.evidence.pass == Pass::Fitted)
            .max_by_key(|(i, d)| (d.evidence.hits, std::cmp::Reverse(*i)))
        else {
            row["missing_fit"] = json!(true);
            results.push(row);
            continue;
        };
        let speed = d.speed.0;
        let intercept = d.track_start_seconds - speed * d.start_seconds;
        let first: Vec<_> = trace.chains[i]
            .iter()
            .map(|&j| [trace.lines[j].window, trace.lines[j].hits])
            .collect();
        row["trace"] = json!({"hits":d.evidence.hits,"windows":d.evidence.windows,"confident":d.evidence.is_confident(),
            "fitted":d.evidence.pass==Pass::Fitted,"speed":speed,"query":[d.start_seconds,d.end_seconds],
            "reference":[d.track_start_seconds,d.track_end_seconds],"first":first});
        let coverage: Vec<_> = (0..30)
            .map(|t| overlap(t, d.start_seconds, d.end_seconds))
            .collect();
        row["overlap_seconds"] = json!(coverage);
        if case.percent == 0 {
            row["outside"] = json!(outside(&source, &reference, input.start, intercept, speed)?);
        }
        if let Some(y) = sample(&reference, intercept, speed, x.len()) {
            row["pair"] = compare(&x, &y, true)?;
            if case.percent == 0 {
                row["fixed"] = compare(&x, &y, false)?;
                if let Some(native) = original {
                    row["native"] = compare(&native, &y, true)?;
                }
            }
        } else {
            row["reference_projection_failed"] = json!(true);
        }
        results.push(row);
    }
    Ok(json!(results))
}

fn main() -> Result<(), String> {
    let input = serde_json::from_reader(std::io::stdin()).map_err(|_| "invalid input")?;
    serde_json::to_writer(std::io::stdout(), &run(input)?).map_err(|_| "cannot write result".into())
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn measured_and_extrapolated_blocks() {
        assert_eq!(overlap(0, 1.25, 4.), 0.);
        assert_eq!(overlap(1, 1.25, 4.), 0.75);
        assert_eq!(overlap(3, 1.25, 4.), 1.);
        assert_eq!(overlap(4, 1.25, 4.), 0.);
    }
    #[test]
    fn projection_uses_speed_and_checks_both_ends() {
        let a = [0., 1., 2., 3., 4.];
        assert_eq!(
            sample(&a, 0.5 / RATE as f64, 1.125, 3),
            Some(vec![0.5, 1.625, 2.75])
        );
        assert_eq!(sample(&a, -0.01, 1., 1), None);
        assert_eq!(sample(&a, 0., 1., 5), None);
    }
    #[test]
    fn exclude_union_of_all_rendered_material() {
        let x = vec![0.; 61 * RATE];
        let rows = outside(&x, &x, 10., 10., 1.).unwrap();
        assert_eq!(
            rows.iter().map(|r| r["start"].clone()).collect::<Vec<_>>(),
            [json!(0.), json!(50.)]
        );
    }
    #[test]
    fn outside_blocks_can_fit_when_the_query_starts_before_the_reference() {
        let x = vec![0.; 61 * RATE];
        assert!(sample(&x, -1., 1., 30 * RATE).is_none());
        let rows = outside(&x, &x, 10., -1., 1.).unwrap();
        assert_eq!(rows.len(), 1);
        assert_eq!(rows[0]["start"], 50.);
    }
    #[test]
    fn reversed_layer_reverses_direction() {
        let x: Vec<_> = (0..30 * RATE)
            .map(|i| {
                if i % RATE < 1800 {
                    (i as f32 * 0.17).sin()
                } else {
                    0.
                }
            })
            .collect();
        let c = controls(&x).unwrap();
        let n = c["added"][1][12]["adjusted"]["reference"].as_u64().unwrap();
        assert!(n > 0);
        assert_eq!(c["masked"][1][12]["adjusted"]["query"], n);
        assert_eq!(c["added"][1][2]["adjusted"]["reference"], 0);
    }
}
