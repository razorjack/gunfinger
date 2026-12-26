//! 1110. Read-only searches and measurements with a supplied time map.
#![forbid(unsafe_code)]

use gunfinger_core::confidence::{Pass, WindowRule};
use gunfinger_core::decode::{Excerpt, decode};
use gunfinger_core::hash::{FAN_OUT, Point, for_each_pair, pair_hash, targets};
use gunfinger_core::index::{AssetId, Index};
use gunfinger_core::library::Library;
use gunfinger_core::parallel::map_in_order;
use gunfinger_core::peaks::extract_peaks;
use gunfinger_core::profile::Profile;
use gunfinger_core::search::{Grid, Matcher, WindowLine, trace_with};
use gunfinger_core::speed::{Playback, Rung, SpeedRatio, key_lock_ladder, ladder};
use gunfinger_core::store::{PeakRecord, RecordHeader};
use serde::Deserialize;
use serde_json::{Value, json};
use std::collections::{BTreeMap, BTreeSet};
use std::error::Error;
use std::path::{Path, PathBuf};

const P: Profile = Profile::CURRENT;
type Result<T> = std::result::Result<T, Box<dyn Error + Send + Sync>>;

#[derive(Deserialize)]
struct Play {
    name: String,
    path: PathBuf,
    target: String,
    speed: f64,
    start_seconds: f64,
    end_seconds: f64,
    reference_start_seconds: f64,
    seconds: f64,
    deep: bool,
    mixture: bool,
}

impl Play {
    fn reference(&self, query: f64) -> f64 {
        self.reference_start_seconds + self.speed * (query - self.start_seconds)
    }

    fn compatible(&self, line: &WindowLine) -> bool {
        let centre = (line.start_seconds + line.end_seconds) / 2.0;
        let reference = line.track_seconds + line.speed.0 * (centre - line.start_seconds);
        (self.start_seconds..self.end_seconds).contains(&centre)
            && line.track_seconds > 0.0
            && P.frames(reference - self.reference(centre)).abs() <= 4.0
    }

    fn rung(&self) -> Rung {
        Rung::Turntable(SpeedRatio(self.speed))
    }
}

fn references(root: &Path) -> Result<Vec<PeakRecord>> {
    let library = Library::scan(root)?;
    library
        .assets
        .iter()
        .map(|asset| {
            let audio = decode(
                &library.absolute_path(asset),
                P.sample_rate,
                Excerpt::default(),
            )?;
            Ok(PeakRecord {
                header: RecordHeader {
                    profile: P.id(),
                    source: asset.clone(),
                    duration_seconds: audio.duration().as_secs_f64(),
                },
                peaks: extract_peaks(&audio.samples, &P),
            })
        })
        .collect()
}

// Greedy correspondence in reference order, with no reuse. A nearby peak
// need not generate the same hash, or even choose the same second point.
fn survival(play: &Play, reference: &[Point], points: &[Point]) -> Value {
    let mut matched = vec![None; reference.len()];
    let mut taken = vec![false; points.len()];
    // Refined times within one STFT frame can be out of order. Keep the
    // original indices for pair selection, which depends on extraction order.
    let mut time_order: Vec<_> = (0..points.len()).collect();
    time_order.sort_by(|&a, &b| points[a].frame.total_cmp(&points[b].frame));
    let mut peaks = 0;
    let offset = P.frames(play.reference(0.0));
    let inside = |r: &Point| {
        let frame = r.frame - offset;
        (P.frames(play.start_seconds) * play.speed..P.frames(play.end_seconds) * play.speed)
            .contains(&frame)
    };
    for (i, r) in reference.iter().enumerate().filter(|(_, r)| inside(r)) {
        peaks += 1;
        let expected = r.frame - offset;
        let first = time_order.partition_point(|&j| points[j].frame < expected - 1.0);
        let near = time_order[first..]
            .iter()
            .copied()
            .take_while(|&j| points[j].frame <= expected + 1.0)
            .filter(|&j| !taken[j] && (points[j].bin - r.bin).abs() <= 1.0);
        let distance = |j: usize| {
            (points[j].frame - expected).powi(2) + f64::from(points[j].bin - r.bin).powi(2)
        };
        if let Some(j) = near.min_by(|&a, &b| distance(a).total_cmp(&distance(b)).then(a.cmp(&b))) {
            matched[i] = Some(j);
            taken[j] = true;
        }
    }
    let (mut pairs, mut both, mut chosen, mut exact) = (0, 0, 0, 0);
    for (i, r) in reference.iter().enumerate().filter(|(_, r)| inside(r)) {
        for j in targets(reference, i)
            .take(FAN_OUT)
            .filter(|&j| inside(&reference[j]))
        {
            pairs += 1;
            if let (Some(a), Some(b)) = (matched[i], matched[j]) {
                both += 1;
                if targets(points, a).take(FAN_OUT).any(|k| k == b) {
                    chosen += 1;
                    if pair_hash(points[a], points[b]) == pair_hash(*r, reference[j]) {
                        exact += 1;
                    }
                }
            }
        }
    }
    json!({"peaks":peaks, "matched":matched.iter().flatten().count(),
        "pairs":pairs, "both":both, "chosen":chosen, "exact":exact})
}

// The generator fixes expected reference time even on a nearby rung.
// Keep posting multiplicity, including repeated anchor coordinates.
fn collect(index: &Index, id: AssetId, play: &Play, points: &[Point], speed: f64) -> Value {
    let mut hits = Vec::new();
    let mut scanned = 0;
    let mut competitors = vec![0; index.assets().len()];
    for_each_pair(points, |hash, i| {
        let frame = points[i].frame / speed;
        if !(P.frames(play.start_seconds)..P.frames(play.end_seconds)).contains(&frame) {
            return;
        }
        let expected = P.frames(play.reference(P.seconds(frame)));
        let kept = !index.scanned_postings(hash).is_empty();
        for post in index.postings(hash) {
            let deviation = f64::from(post.frame()) - expected;
            if deviation.abs() <= 24.0 {
                if post.asset() == id {
                    hits.push([frame, deviation]);
                    scanned += usize::from(kept);
                } else {
                    competitors[post.asset().0 as usize] += 1;
                }
            }
        }
    });
    json!({"hits":hits, "scanned":scanned, "other_bound":competitors.into_iter().max()})
}

fn search(
    index: &Index,
    play: &Play,
    audio: &[f32],
    rungs: &[Rung],
    first_pass: bool,
) -> Vec<Value> {
    let mut out = Vec::new();
    for grid in [Grid::First, Grid::Second] {
        let mut options = Matcher::Fitted.options();
        options.grid = grid;
        options.second_pass = !first_pass;
        options.window_rule = Some(WindowRule::Shifted);
        let trace = trace_with(index, audio, &P, rungs, 1, options, |_, _| {});
        let target = |id| index.asset(id).path == play.target;
        let mut windows = BTreeSet::new();
        let mut lines = 0;
        for line in trace.lines.iter().filter(|l| target(l.asset)) {
            lines += 1;
            if play.compatible(line) {
                windows.insert(line.window);
            }
        }
        let mut found = Vec::new();
        for (d, chain) in trace.detections.iter().zip(&trace.chains) {
            let e = &d.evidence;
            let good = chain
                .iter()
                .filter(|&&i| play.compatible(&trace.lines[i]))
                .count();
            let error = P.frames(d.track_start_seconds - play.reference(d.start_seconds));
            found.push(
                json!({"asset":index.asset(d.asset).path, "hits":e.hits, "windows":e.windows,
                "start_seconds":d.start_seconds, "end_seconds":d.end_seconds, "speed":d.speed.0,
                "key_locked":d.playback == Playback::KeyLocked, "aligned_lines":good,
                "fitted":e.pass == Pass::Fitted, "error":error,
                "shift":e.overlapping.map(|o| [o.shifted_hits, o.shifted_windows])}),
            );
        }
        out.push(json!({"lines":lines,"aligned_windows":windows.len(),"found":found}));
    }
    out
}

struct Catalog {
    records: Vec<PeakRecord>,
    filtered: Index,
    full: Index,
    omitted: BTreeMap<usize, (Index, Index)>,
    folds: BTreeMap<String, usize>,
}

impl Catalog {
    fn build(root: &Path, folds: BTreeMap<String, usize>) -> Result<Self> {
        let records = references(root)?;
        if records.len() != folds.len()
            || records
                .iter()
                .any(|r| !folds.contains_key(&r.header.source.path))
        {
            return Err("wrong reference membership".into());
        }
        let full = Index::build(&records)?;
        let filtered = Matcher::Fitted.index(Index::build(&records)?);
        let mut omitted = BTreeMap::new();
        for &fold in folds.values() {
            if omitted.contains_key(&fold) {
                continue;
            }
            let keep: Vec<_> = records
                .iter()
                .filter(|r| folds[&r.header.source.path] != fold)
                .cloned()
                .collect();
            omitted.insert(
                fold,
                (
                    Matcher::Fitted.index(Index::build(&keep)?),
                    Index::build(&keep)?,
                ),
            );
        }
        Ok(Self {
            records,
            filtered,
            full,
            omitted,
            folds,
        })
    }

    fn run(&self, play: &Play) -> Result<Value> {
        let i = self
            .records
            .iter()
            .position(|r| r.header.source.path == play.target)
            .ok_or("missing target")?;
        let reference = &self.records[i];
        let audio = decode(&play.path, P.sample_rate, Excerpt::default())?.samples;
        if audio.len() != (play.seconds * f64::from(P.sample_rate)) as usize
            || !audio.iter().all(|x| x.is_finite())
            || play.reference(play.end_seconds) > reference.header.duration_seconds
        {
            return Err("bad audio length or samples".into());
        }
        let id = AssetId(i as u32);
        let refs: Vec<_> = reference.peaks.iter().map(Point::from).collect();
        let points = play.rung().points(&audio, &P);
        let mut row = json!({"name":play.name,"survival":survival(play,&refs,&points),
            "oracle":collect(&self.filtered,id,play,&points,play.speed)});
        if !play.deep {
            return Ok(row);
        }
        let mut rungs = ladder();
        rungs.extend(key_lock_ladder());
        let (held, all_held) = &self.omitted[&self.folds[&play.target]];
        row["base"] = json!(search(&self.filtered, play, &audio, &rungs, false));
        if !play.mixture {
            row["held"] = json!(search(held, play, &audio, &rungs, false));
            return Ok(row);
        }
        row["initial"] = json!(search(&self.filtered, play, &audio, &rungs, true));
        row["full"] = json!(search(&self.full, play, &audio, &rungs, false));
        row["full_held"] = json!(search(all_held, play, &audio, &rungs, false));
        let near: Vec<_> = ladder()
            .into_iter()
            .filter(|r| (r.speed().0 - play.speed).abs() <= 0.002000001)
            .map(|r| collect(&self.filtered, id, play, &r.points(&audio, &P), r.speed().0))
            .collect();
        row["near"] = json!(near);
        if play.speed != 1.0 {
            rungs.insert(
                rungs.partition_point(|r| {
                    r.playback() == Playback::Turntable && r.speed().0 < play.speed
                }),
                play.rung(),
            );
        }
        row["added"] = json!(search(&self.filtered, play, &audio, &rungs, false));
        row["added_held"] = json!(search(held, play, &audio, &rungs, false));
        Ok(row)
    }
}

fn main() -> Result<()> {
    let args: Vec<_> = std::env::args().skip(1).collect();
    let [root, folds, plan, jobs] = args.as_slice() else {
        return Err("expected LIBRARY FOLDS PLAN JOBS".into());
    };
    let jobs: usize = jobs.parse()?;
    if !(1..=8).contains(&jobs) {
        return Err("use 1 to 8 workers".into());
    }
    let catalog = Catalog::build(
        Path::new(root),
        serde_json::from_slice(&std::fs::read(folds)?)?,
    )?;
    let plays: Vec<Play> = serde_json::from_slice(&std::fs::read(plan)?)?;
    for chunk in plays.chunks(48) {
        for row in map_in_order(chunk, jobs, |p| catalog.run(p)) {
            println!("{}", row?);
        }
    }
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn refined_time_can_decrease_within_a_frame() {
        let play = Play {
            name: String::new(),
            path: PathBuf::new(),
            target: String::new(),
            speed: 1.0,
            start_seconds: 0.0,
            end_seconds: 2.0,
            reference_start_seconds: 0.0,
            seconds: 2.0,
            deep: false,
            mixture: false,
        };
        let reference = [Point {
            frame: 1.0,
            bin: 40.0,
        }];
        let points = [
            Point {
                frame: 2.25,
                bin: 10.0,
            },
            Point {
                frame: 1.75,
                bin: 40.0,
            },
        ];
        assert_eq!(survival(&play, &reference, &points)["matched"], 1);
    }
}
