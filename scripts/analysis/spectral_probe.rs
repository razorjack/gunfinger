//! 1170. Blind fitted search and fixed-map spectral measurements.
#![forbid(unsafe_code)]
use gunfinger_core::confidence::{Evidence, Pass};
use gunfinger_core::decode::{Excerpt, decode};
use gunfinger_core::index::{AssetId, Index};
use gunfinger_core::library::Library;
use gunfinger_core::parallel::map_in_order;
use gunfinger_core::peaks::{Peak, extract_peaks};
use gunfinger_core::profile::Profile;
use gunfinger_core::search::{Fit, Matcher, observed};
use gunfinger_core::spectrogram::{Signal, for_each_power_frame};
use gunfinger_core::speed::{Playback, key_lock_ladder, ladder};
use gunfinger_core::store::{PeakRecord, RecordHeader};
use serde_json::{Value, json};
use std::collections::BTreeMap;
use std::error::Error;
use std::path::Path;

type Result<T> = std::result::Result<T, Box<dyn Error + Send + Sync>>;
const P: Profile = Profile::CURRENT;

fn block(x: f64) -> Option<usize> {
    if (-6.75..-5.25).contains(&x) {
        Some(0)
    } else if (5.25..6.75).contains(&x) {
        Some(1)
    } else if (-3.0..3.0).contains(&x) {
        Some((x.floor() as i32 + 5) as usize)
    } else {
        None
    }
}

fn patch(power: &[Vec<f32>], t: usize, j: usize) -> f32 {
    power[t - 2..=t + 2]
        .iter()
        .flat_map(|row| &row[j - 1..=j + 1])
        .copied()
        .fold(0.0, f32::max)
}

fn contrast(power: &[Vec<f32>], t: usize, j: usize) -> bool {
    let m = patch(power, t, j);
    let guard = [(t - 9, j), (t + 9, j), (t, j - 8), (t, j + 8)]
        .into_iter()
        .map(|(a, b)| patch(power, a, b))
        .fold(0.0, f32::max);
    m >= 0.1 && f64::from(m) >= 10_f64.powf(0.3) * f64::from(guard)
}

fn strict_centres(peaks: &[Peak], power: &[Vec<f32>]) -> Vec<(usize, usize)> {
    peaks
        .iter()
        .map(|p| {
            // Time offsets stop at 31/64. A bin offset can quantise to exactly half.
            let t = p.frame.round() as usize;
            let lo = p.bin.floor() as usize;
            let hi = p.bin.ceil() as usize;
            (t, if power[t][lo] > power[t][hi] { lo } else { hi })
        })
        .collect()
}

fn projected(audio: &[f32], reference: &[Peak], fit: &Fit, centre: f64) -> Result<Value> {
    let r = fit.rung.speed().0;
    let locked = fit.rung.playback() == Playback::KeyLocked;
    let n = if locked {
        P.fft_size
    } else {
        (P.fft_size as f64 / r).round() as usize
    };
    let hop = fit.rung.hop(&P);
    let profile = Profile {
        fft_size: n,
        hop,
        max_bin: P.max_bin.min(n / 2),
        ..P
    };
    let slice = &audio[fit.span.clone()];
    let mut power = Vec::new();
    for_each_power_frame(Signal::Mono(slice), &profile, |row| {
        power.push(row.to_vec())
    });
    let peaks = extract_peaks(slice, &profile);
    let points = fit.rung.points(slice, &P);
    let scale = hop as f64 * r / 128.;
    let bin_scale = if locked { 1. } else { 1024. / (n as f64 * r) };
    if peaks.len() != points.len()
        || peaks.iter().zip(points).any(|(p, a)| {
            p.frame * scale != a.frame || (f64::from(p.bin) * bin_scale) as f32 != a.bin
        })
    {
        return Err("wrong analysis lattice".into());
    }
    let strict = strict_centres(&peaks, &power);
    let mut groups = vec![Vec::new(); 32];
    for (i, p) in reference.iter().enumerate() {
        let q = fit.pivot[0] + (p.frame - fit.pivot[1]) / r;
        let Some(b) = block(P.seconds(q) - centre) else {
            continue;
        };
        let t = ((128. * q - fit.span.start as f64) / hop as f64).round() as usize;
        let j = if locked {
            f64::from(p.bin)
        } else {
            f64::from(p.bin) * n as f64 * r / 1024.
        };
        let j = j.round() as usize;
        if t >= 11 && t + 11 < power.len() && j >= 9 && j + 9 <= n / 2 {
            let band = (p.bin / 125.).floor().min(3.) as usize;
            groups[4 * b + band].push((i, t, j));
        }
    }
    let mut counts = [[0_u32; 4]; 8];
    let mut probes = Vec::new();
    for (g, group) in groups.iter_mut().enumerate() {
        let b = g / 4;
        group.sort_by(|&(a, _, _), &(z, _, _)| {
            let (x, y) = (&reference[a], &reference[z]);
            y.magnitude
                .total_cmp(&x.magnitude)
                .then(x.frame.total_cmp(&y.frame))
                .then(x.bin.total_cmp(&y.bin))
                .then(a.cmp(&z))
        });
        for &(i, t, j) in group.iter().take(if b < 2 { 12 } else { 8 }) {
            let positive = contrast(&power, t, j);
            let peak = strict
                .iter()
                .any(|&(u, k)| u.abs_diff(t) <= 2 && k.abs_diff(j) <= 1);
            let c = &mut counts[b];
            c[0] += 1;
            c[1] += u32::from(positive);
            c[2] += u32::from(peak);
            c[3] += u32::from(positive && peak);
            probes.push((g, i, t, j, positive, peak));
        }
    }
    Ok(json!({"fft":n,"hop":hop,"counts":counts,"probes":probes}))
}

#[derive(Clone, Copy)]
struct Span(f64, f64);
impl Span {
    fn intersects(self, other: Self) -> bool {
        if self.0 == self.1 {
            return other.0 <= self.0 && self.0 < other.1;
        }
        if other.0 == other.1 {
            return self.0 <= other.0 && other.0 < self.1;
        }
        self.0 < other.1 && other.0 < self.1
    }
    fn conflicts(self, other: Self) -> bool {
        self.intersects(other)
            && 2. * (self.1.min(other.1) - self.0.max(other.0))
                >= (self.1 - self.0).min(other.1 - other.0)
    }
}

struct Row {
    id: usize,
    asset: AssetId,
    span: Span,
    hits: u32,
    shifted: u32,
    base: bool,
    fit: Option<Fit>,
    distinct: usize,
    centre: f64,
    reason: &'static str,
    data: Value,
}

impl Row {
    fn interval(&self) -> Span {
        Span(self.centre - 6.75, self.centre + 6.75)
    }
    fn check(&self, duration: f64, length: usize) -> &'static str {
        if self.base {
            return "B";
        }
        let Some(f) = &self.fit else { return "first" };
        if !(60..=4096).contains(&self.hits) {
            return "hits";
        }
        if self.distinct < 30 || self.span.1 - self.span.0 < 2. {
            return "support";
        }
        let r = f.rung.speed().0;
        if !(0.92..=1.08).contains(&r) {
            return "speed";
        }
        let outside = |a: usize, b: usize| {
            self.centre - 7.1 < a as f64 / 8000. || self.centre + 7.1 > b as f64 / 8000.
        };
        if outside(0, length) {
            return "query";
        }
        if outside(f.span.start, f.span.end) {
            return "slice";
        }
        let at = |s| P.seconds(f.pivot[1] + r * (P.frames(s) - f.pivot[0]));
        if at(self.interval().0) < 0. || at(self.interval().1) > duration {
            return "reference";
        }
        "possible"
    }
}

fn select(rows: &mut [Row]) {
    let pool: Vec<_> = (0..rows.len())
        .filter(|&i| rows[i].reason == "possible")
        .collect();
    let mut ranked = Vec::new();
    for &i in &pool {
        let a = &rows[i];
        let event = a.interval();
        rows[i].reason = if rows
            .iter()
            .any(|b| b.asset == a.asset && b.base && event.intersects(b.span))
        {
            "same"
        } else if rows.iter().any(|b| {
            b.asset != a.asset && (b.base || b.hits.max(b.shifted) >= 60) && event.conflicts(b.span)
        }) {
            "rival"
        } else if pool
            .iter()
            .any(|&j| rows[j].asset != a.asset && event.conflicts(rows[j].interval()))
        {
            "mutual"
        } else {
            ranked.push(i);
            "ranked"
        };
    }
    ranked.sort_by(|&i, &j| {
        let (a, b) = (&rows[i], &rows[j]);
        b.hits
            .cmp(&a.hits)
            .then(b.distinct.cmp(&a.distinct))
            .then(a.centre.total_cmp(&b.centre))
            .then(a.asset.0.cmp(&b.asset.0))
            .then(a.id.cmp(&b.id))
    });
    let mut kept: Vec<usize> = Vec::new();
    let mut tiles = BTreeMap::new();
    for (rank, i) in ranked.into_iter().enumerate() {
        let a = &rows[i];
        let count = tiles.entry((a.centre / 30.) as usize).or_insert(0);
        rows[i].reason = if kept
            .iter()
            .any(|&j| rows[j].asset == a.asset && a.interval().intersects(rows[j].interval()))
        {
            "overlap"
        } else {
            kept.push(i);
            *count += 1;
            if *count > 2 { "cap" } else { "probe" }
        };
        rows[i].data["rank"] = json!(rank);
    }
}

fn run(index: &Index, records: &[PeakRecord], path: &Path, score: bool) -> Result<Value> {
    let audio = decode(path, P.sample_rate, Excerpt::default())?.samples;
    if audio.len() != 280000 || !audio.iter().all(|v| v.is_finite()) {
        return Err("invalid query".into());
    }
    let mut rungs = ladder();
    rungs.extend(key_lock_ladder());
    if rungs.len() != 82 {
        return Err("ladder changed".into());
    }
    let mut rows = Vec::new();
    for (id, d, fit) in observed(index, &audio, &rungs)? {
        let e = d.evidence;
        let l = Evidence {
            overlapping: None,
            ..e
        }
        .is_confident();
        let base = e.is_confident();
        let [shifted, w] = e
            .overlapping
            .map_or([0, 0], |o| [o.shifted_hits, o.shifted_windows]);
        if (e.pass == Pass::Fitted) != fit.is_some()
            || l != (e.hits >= 240 && e.windows >= 3)
            || base != (l || (shifted >= 240 && w >= 3))
        {
            return Err("rule differs".into());
        }
        let mut row = Row {
            id,
            asset: d.asset,
            span: Span(d.start_seconds, d.end_seconds),
            hits: e.hits,
            shifted,
            base,
            fit,
            distinct: 0,
            centre: 0.,
            reason: "",
            data: json!({"id":id,"file":d.asset.0,
            "span":[d.start_seconds,d.end_seconds],"speed":d.speed.0,"locked":d.playback==Playback::KeyLocked,
            "native":[e.hits,e.windows],"shift":[shifted,w],"L":l,"B":base}),
        };
        if let Some(f) = &row.fit {
            let mut times = f.winners.clone();
            times.sort_by(f64::total_cmp);
            if times.len() != e.hits as usize
                || times.first().map(|&x| P.seconds(x)) != Some(d.start_seconds)
                || times.last().map(|&x| P.seconds(x)) != Some(d.end_seconds)
            {
                return Err("native span differs".into());
            }
            times.dedup();
            row.distinct = times.len();
            row.centre = P.seconds(times[(times.len() - 1) / 2]);
            row.data["fit"] = json!({"slice":[f.span.start,f.span.end],"pivot":f.pivot,"raw":f.raw,
                "times":times,"centre":row.centre,"hop":f.rung.hop(&P)});
        }
        row.reason = row.check(index.asset(d.asset).duration_seconds, audio.len());
        rows.push(row);
    }
    select(&mut rows);
    let mut output = Vec::new();
    for row in rows {
        let mut data = row.data;
        data["reason"] = json!(row.reason);
        if score && row.reason == "probe" {
            data["projection"] = projected(
                &audio,
                &records[row.asset.0 as usize].peaks,
                row.fit.as_ref().ok_or("missing fit")?,
                row.centre,
            )?;
        }
        output.push(data);
    }
    Ok(json!(output))
}

fn main() -> Result<()> {
    let args: Vec<_> = std::env::args().skip(1).collect();
    let [root, queries, mode, jobs] = args.as_slice() else {
        return Err("expected library queries reach|pilot jobs".into());
    };
    let jobs = jobs.parse()?;
    if !(1..=16).contains(&jobs) || !matches!(mode.as_str(), "reach" | "pilot") {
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
            run(&index, &records, &batch.absolute_path(a), mode == "pilot")
        })) {
            println!("{}", json!({"query":q.path,"rows":result?}));
        }
    }
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;
    fn row(id: usize, file: u32, c: f64) -> Row {
        Row {
            id,
            asset: AssetId(file),
            span: Span(c - 2., c + 2.),
            hits: 70,
            shifted: 60,
            base: false,
            fit: None,
            distinct: 30,
            centre: c,
            reason: "possible",
            data: json!({}),
        }
    }

    #[test]
    fn pre_cap_rivals_and_points() {
        let mut rows = [row(0, 0, 10.), row(1, 1, 16.75), row(2, 2, 25.)];
        rows[1].span = Span(16.75, 16.75);
        rows[2].span = Span(18., 18.);
        rows[2].reason = "slice";
        select(&mut rows);
        assert_eq!(rows[0].reason, "mutual");
        assert_eq!(rows[1].reason, "rival");
        assert!(!Span(1., 2.).conflicts(Span(2., 2.)));
        assert!(Span(1., 2.).conflicts(Span(1., 1.)));
    }

    #[test]
    fn stable_identity_and_cap() {
        let mut rows = [row(3, 0, 1.), row(2, 0, 1.), row(1, 0, 15.), row(0, 0, 29.)];
        select(&mut rows);
        assert_eq!(rows.map(|r| r.reason), ["overlap", "probe", "probe", "cap"]);
    }

    #[test]
    fn half_open_blocks_and_guards() {
        assert_eq!(
            [-6.75, -5.25, -3., -0.01, 0., 3., 5.25, 6.75].map(block),
            [
                Some(0),
                None,
                Some(2),
                Some(4),
                Some(5),
                None,
                Some(1),
                None
            ]
        );
        let mut p = vec![vec![0.; 19]; 23];
        p[11][9] = 0.1;
        assert!(contrast(&p, 11, 9));
        p[0][10] = 0.051;
        assert!(!contrast(&p, 11, 9));
        p[0][10] = 0.;
        p[12][18] = 0.051;
        assert!(!contrast(&p, 11, 9));
        let peaks = [Peak {
            frame: 11.,
            bin: 9.5,
            magnitude: 1.,
        }];
        assert_eq!(strict_centres(&peaks, &p), [(11, 9)]);
    }
}
