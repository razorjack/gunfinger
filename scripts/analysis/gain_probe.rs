//! 1140. Compare refinement on the same first pass, then measure endpoints offline.
#![forbid(unsafe_code)]
use gunfinger_core::confidence::{Pass, WindowRule};
use gunfinger_core::decode::{Excerpt, decode};
use gunfinger_core::hash::{FAN_OUT, Point, pair_hash, targets};
use gunfinger_core::index::Index;
use gunfinger_core::library::Library;
use gunfinger_core::parallel::map_in_order;
use gunfinger_core::peaks::extract_peaks;
use gunfinger_core::profile::Profile;
use gunfinger_core::search::{Attempt, Detection, Grid, Matcher, replay};
use gunfinger_core::speed::{Playback, key_lock_ladder, ladder};
use gunfinger_core::store::{PeakRecord, RecordHeader};
use serde::Deserialize;
use serde_json::{Value, json};
use std::collections::BTreeMap;
use std::error::Error;
use std::path::{Path, PathBuf};

type Result<T> = std::result::Result<T, Box<dyn Error + Send + Sync>>;
const P: Profile = Profile::CURRENT;

#[derive(Deserialize)]
struct Play {
    name: String,
    path: PathBuf,
    target: String,
    speed: f64,
    start_seconds: f64,
    end_seconds: f64,
    reference_start_seconds: f64,
}

fn amplify(audio: &[f32]) -> Vec<f32> {
    let factor = 10_f64.powf(6.0 / 20.0) as f32;
    audio.iter().map(|x| x * factor).collect()
}

// The generated time map is used only here, after both searches. Recover
// query time from the actual crop and fitted hop coordinates first.
fn match_points(
    reference: &[Point],
    points: &[Point],
    inside: &[bool],
    time: impl Fn(f64) -> f64,
) -> Vec<Option<usize>> {
    let frames: Vec<_> = points.iter().map(|p| time(p.frame)).collect();
    let mut order: Vec<_> = (0..points.len()).collect();
    order.sort_by(|&a, &b| frames[a].total_cmp(&frames[b]));
    let mut used = vec![false; points.len()];
    let mut matches = vec![None; reference.len()];
    for (i, p) in reference.iter().enumerate().filter(|(i, _)| inside[*i]) {
        let start = order.partition_point(|&j| frames[j] < p.frame - 1.0);
        let distance =
            |j: usize| (frames[j] - p.frame).powi(2) + f64::from(points[j].bin - p.bin).powi(2);
        let best = order[start..]
            .iter()
            .copied()
            .take_while(|&j| frames[j] <= p.frame + 1.0)
            .filter(|&j| !used[j] && (points[j].bin - p.bin).abs() <= 1.0)
            .min_by(|&a, &b| distance(a).total_cmp(&distance(b)).then(a.cmp(&b)));
        if let Some(j) = best {
            used[j] = true;
            matches[i] = Some(j);
        }
    }
    matches
}

fn survival(play: &Play, reference: &[Point], attempt: &Attempt, audio: [&[f32]; 2]) -> Value {
    let start = P.frames(play.reference_start_seconds);
    let end = start + P.frames(play.end_seconds - play.start_seconds) * play.speed;
    let inside: Vec<_> = reference
        .iter()
        .map(|p| (start..end).contains(&p.frame))
        .collect();
    let origin = P.frames(attempt.span.start as f64 / f64::from(P.sample_rate));
    let time = |frame| {
        start
            + (origin + frame / attempt.rung.speed().0 - P.frames(play.start_seconds)) * play.speed
    };
    let points = audio.map(|a| attempt.rung.points(&a[attempt.span.clone()], &P));
    let matched = points
        .each_ref()
        .map(|p| match_points(reference, p, &inside, time));
    correspondences(reference, &inside, &points, &matched)
}

fn correspondences(
    reference: &[Point],
    inside: &[bool],
    points: &[Vec<Point>; 2],
    matched: &[Vec<Option<usize>>; 2],
) -> Value {
    // Four cells for neither, ordinary only, gained only and both.
    let mut used = vec![false; reference.len()];
    let mut endpoints = [0; 4];
    let mut peaks = [0; 4];
    let mut ends = [0; 4];
    let mut paired = [0; 4];
    let mut exact = [0; 4];
    let cell = |v: [bool; 2]| usize::from(v[0]) + 2 * usize::from(v[1]);
    for (i, p) in reference.iter().enumerate().filter(|(i, _)| inside[*i]) {
        peaks[cell(matched.each_ref().map(|m| m[i].is_some()))] += 1;
        for j in targets(reference, i).take(FAN_OUT).filter(|&j| inside[j]) {
            for k in [i, j] {
                if !used[k] {
                    endpoints[cell(matched.each_ref().map(|m| m[k].is_some()))] += 1;
                    used[k] = true;
                }
            }
            let both = matched.each_ref().map(|m| m[i].zip(m[j]));
            let chosen = [0, 1].map(|k| {
                both[k].filter(|&(a, b)| targets(&points[k], a).take(FAN_OUT).any(|x| x == b))
            });
            ends[cell(both.map(|p| p.is_some()))] += 1;
            paired[cell(chosen.map(|p| p.is_some()))] += 1;
            exact[cell([0, 1].map(|k| {
                chosen[k].is_some_and(|(a, b)| {
                    pair_hash(points[k][a], points[k][b]) == pair_hash(*p, reference[j])
                })
            }))] += 1;
        }
    }
    json!({"endpoints":endpoints,"peaks":peaks,"ends":ends,"paired":paired,"exact":exact,"points":points.each_ref().map(Vec::len)})
}

fn detections(index: &Index, found: &[Detection]) -> Value {
    Value::Array(
        found
            .iter()
            .map(|d| {
                let e = d.evidence;
                let native = gunfinger_core::confidence::Evidence {
                    overlapping: None,
                    ..e
                };
                json!({"asset":index.asset(d.asset).path,"hits":e.hits,"windows":e.windows,
            "key_locked":d.playback==Playback::KeyLocked,"speed":d.speed.0,
            "start_seconds":d.start_seconds,"end_seconds":d.end_seconds,
            "track_start":d.track_start_seconds,"track_end":d.track_end_seconds,
            "fitted":e.pass==Pass::Fitted,"confident":native.is_confident(),
            "shift":e.overlapping.map(|o|[o.shifted_hits,o.shifted_windows]),
            "either":e.is_confident()})
            })
            .collect(),
    )
}

struct Catalog {
    reference: BTreeMap<String, Vec<Point>>,
    present: Index,
    held: BTreeMap<usize, Index>,
    folds: BTreeMap<String, usize>,
}

impl Catalog {
    fn build(root: &Path, folds: BTreeMap<String, usize>) -> Result<Self> {
        let library = Library::scan(root)?;
        let mut records = Vec::new();
        let mut reference = BTreeMap::new();
        for asset in &library.assets {
            let audio = decode(
                &library.absolute_path(asset),
                P.sample_rate,
                Excerpt::default(),
            )?;
            let peaks = extract_peaks(&audio.samples, &P);
            reference.insert(asset.path.clone(), peaks.iter().map(Point::from).collect());
            records.push(PeakRecord {
                header: RecordHeader {
                    profile: P.id(),
                    source: asset.clone(),
                    duration_seconds: audio.duration().as_secs_f64(),
                },
                peaks,
            });
        }
        if !reference.keys().eq(folds.keys()) || records.len() != folds.len() {
            return Err("reference membership differs".into());
        }
        let present = Matcher::Fitted.index(Index::build(&records)?);
        let mut held = BTreeMap::new();
        for &fold in folds.values() {
            if held.contains_key(&fold) {
                continue;
            }
            let keep: Vec<_> = records
                .iter()
                .filter(|r| folds[&r.header.source.path] != fold)
                .cloned()
                .collect();
            held.insert(fold, Matcher::Fitted.index(Index::build(&keep)?));
        }
        Ok(Self {
            reference,
            present,
            held,
            folds,
        })
    }

    fn run(&self, q: &Play, control: bool) -> Result<Value> {
        let audio = decode(&q.path, P.sample_rate, Excerpt::default())?.samples;
        let start = std::time::Instant::now();
        let raised = if control { None } else { Some(amplify(&audio)) };
        let amplify_seconds = start.elapsed().as_secs_f64();
        if audio.len() != 35 * P.sample_rate as usize
            || !audio.iter().all(|x| x.is_finite())
            || raised.iter().flatten().any(|x| !x.is_finite())
        {
            return Err("wrong duration or nonfinite samples".into());
        }
        let mut rungs = ladder();
        rungs.extend(key_lock_ladder());
        let mut row = json!({"name":q.name,"amplify_seconds":amplify_seconds,"maximum":raised.iter().flatten().map(|x|x.abs()).fold(0.0_f32,f32::max)});
        let fold = self.folds.get(&q.target).ok_or("unknown target")?;
        for (arm, index) in [("present", &self.present), ("held", &self.held[fold])] {
            let mut grids = Vec::new();
            for grid in [Grid::First, Grid::Second] {
                let mut options = Matcher::Fitted.options();
                options.grid = grid;
                if grid == Grid::First {
                    options.window_rule = Some(WindowRule::Shifted);
                }
                let (attempts, base, gain) =
                    replay(index, &audio, &rungs, options, raised.as_deref())?;
                let mut fits = Vec::new();
                for a in attempts {
                    let asset = &index.asset(a.asset).path;
                    let mut fit = json!({"asset":asset,"begin":a.span.start,"end":a.span.end,
                        "speed":a.rung.speed().0,"key_locked":a.rung.playback()==Playback::KeyLocked,"pivot":a.pivot});
                    if asset == &q.target
                        && let Some(loud) = &raised
                    {
                        fit["survival"] = survival(q, &self.reference[asset], &a, [&audio, loud]);
                    }
                    fits.push(fit);
                }
                let before = |results: &[Detection]| {
                    results
                        .iter()
                        .filter(|d| {
                            index.asset(d.asset).path != q.target && d.evidence.windows >= 3
                        })
                        .map(|d| d.evidence.hits)
                        .max()
                        .unwrap_or(0)
                };
                grids.push(json!({"fits":fits,"base":detections(index,&base.kept),"gain":detections(index,&gain.kept),
                    "before":[before(&base.fits),before(&gain.fits)],
                    "elapsed":[base.elapsed.as_secs_f64(),gain.elapsed.as_secs_f64()]}));
            }
            row[arm] = json!(grids);
        }
        Ok(row)
    }
}

fn main() -> Result<()> {
    let args: Vec<_> = std::env::args().skip(1).collect();
    let [root, folds, plan, jobs, mode] = args.as_slice() else {
        return Err("expected LIBRARY FOLDS PLAN JOBS control|paired".into());
    };
    let jobs: usize = jobs.parse()?;
    if !(1..=8).contains(&jobs) || !matches!(mode.as_str(), "control" | "paired") {
        return Err("invalid workers or mode".into());
    }
    let catalog = Catalog::build(
        Path::new(root),
        serde_json::from_slice(&std::fs::read(folds)?)?,
    )?;
    let plays: Vec<Play> = serde_json::from_slice(&std::fs::read(plan)?)?;
    for chunk in plays.chunks(32) {
        for row in map_in_order(chunk, jobs, |q| catalog.run(q, mode == "control")) {
            println!("{}", row?);
        }
    }
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn only_distinct_in_play_pair_endpoints_count() {
        let r = [1., 2., 3., 100., 101.].map(|frame| Point { frame, bin: 9. });
        let points = [r.to_vec(), r.to_vec()];
        let matched = [
            vec![Some(0), Some(1), None, None, None],
            vec![None, Some(1), None, Some(3), None],
        ];
        let t = correspondences(&r, &[true, true, true, true, false], &points, &matched);
        assert_eq!(t["endpoints"], json!([1, 1, 0, 1]));
        assert_eq!(t["peaks"], json!([1, 1, 1, 1]));
        assert_eq!(t["ends"], json!([2, 1, 0, 0]));
    }

    #[test]
    fn six_db_without_saturation() {
        let y = amplify(&[0., 0.5, -1., 1.5]);
        for (actual, expected) in y.into_iter().zip([0., 0.99763116, -1.9952623, 2.9928935]) {
            assert!((actual - expected).abs() < 3e-7);
        }
    }
    #[test]
    fn cropped_frames_out_of_order_and_no_reuse() {
        let point = |frame| Point { frame, bin: 9. };
        let r = [point(22.), point(22.), point(23.), point(28.)];
        let q = [point(1.4), point(1.), point(4.)];
        assert_eq!(
            match_points(&r, &q, &[true, true, true, false], |f| 20. + 2. * f),
            [Some(1), Some(0), None, None]
        );
    }
}
