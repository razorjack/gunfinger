use crate::hash::{FAN_OUT, PairHash, pair_hash, targets};
use std::collections::BTreeMap;

pub type Row = (u32, u32, bool, f64, f64, u32, f64, f64);
type Refined = (usize, f64, f64, f64, u32, u32, Option<[u32; 2]>);
pub type Stages = (Vec<Row>, Vec<Vec<usize>>, Vec<Vec<usize>>, Vec<Refined>);

pub(super) fn encoded(l: &Line) -> Row {
    (
        l.asset.0,
        l.window,
        l.playback == Playback::KeyLocked,
        l.speed,
        l.offset,
        l.hits,
        l.first,
        l.last,
    )
}

type Moved = (usize, f64, u32, u32, u32, Vec<u32>);
type Pair = (usize, PairHash, u32, u32);

#[derive(Default, Debug, PartialEq)]
pub struct Trial {
    counts: [[usize; 5]; 2],
    moved: Vec<Moved>,
    base: Vec<Line>,
    direct: Vec<Line>,
    #[cfg(test)]
    assignments: Vec<(f64, u32, u32, u32)>,
}

impl Trial {
    pub fn report(&self) -> ([[usize; 5]; 2], &[Moved], Vec<Row>, Vec<Row>) {
        (
            self.counts,
            &self.moved,
            self.base.iter().map(encoded).collect(),
            self.direct.iter().map(encoded).collect(),
        )
    }
}

// Re-enumerate targets independently of the callback, checking order,
// multiplicity and destination. The reference does not track a cursor.
fn reference(points: &[Point], speed: f64, shift: f64, width: f64, pairs: &[Pair]) {
    let mut next = pairs.iter();
    for (i, p) in points.iter().enumerate() {
        let own = ((p.frame / speed + shift) / width).floor() as u32;
        for t in targets(points, i).take(FAN_OUT) {
            let &(anchor, hash, _, window) = next.next().unwrap();
            assert_eq!((anchor, hash, window), (i, pair_hash(*p, points[t]), own));
        }
    }
    assert!(next.next().is_none());
}

fn audit<'i>(
    index: &'i Index,
    points: &[Point],
    rung: Rung,
    windows: Range<u32>,
    shift: f64,
    width: f64,
    pairs: Vec<Pair>,
    base: Vec<Line>,
    hits: &mut WindowHits<'i>,
) -> Trial {
    reference(points, rung.speed().0, shift, width, &pairs);
    let mut trial = Trial {
        base,
        ..Trial::default()
    };
    let mut buckets = BTreeMap::<u32, Vec<usize>>::new();
    let mut last = None;
    let mut posted = false;
    let mut running = 0;
    for (id, &(anchor, hash, actual, own)) in pairs.iter().enumerate() {
        running = running.max(own);
        assert_eq!(actual, running);
        #[cfg(test)]
        if windows.contains(&actual) {
            trial
                .assignments
                .push((points[anchor].frame, hash.0, actual, own));
        }
        if !windows.contains(&own) {
            continue;
        }
        buckets.entry(own).or_default().push(id);
        let list = index.scanned_postings(hash);
        if last != Some(anchor) {
            posted = false;
        }
        let mut count = |row: usize| {
            let c = &mut trial.counts[row];
            c[0] += usize::from(last != Some(anchor));
            c[1] += 1;
            c[2] += usize::from(!list.is_empty());
            c[3] += list.len();
            c[4] += usize::from(!posted && !list.is_empty());
        };
        count(0);
        if actual != own {
            assert_eq!(actual, own + 1);
            count(1);
            trial.moved.push((
                anchor,
                points[anchor].frame,
                hash.0,
                actual,
                own,
                list.iter().map(|p| p.asset().0).collect(),
            ));
        }
        posted |= !list.is_empty();
        last = Some(anchor);
    }
    let mut seen = vec![false; pairs.len()];
    for (window, ids) in buckets {
        assert!(ids.windows(2).all(|p| p[0] < p[1]));
        for id in ids {
            let (anchor, hash, _, own) = pairs[id];
            assert_eq!(own, window);
            assert!(!mem::replace(&mut seen[id], true));
            hits.find(index.scanned_postings(hash), anchor as u32);
        }
        trial.direct.extend(hits.lines(window, rung, points));
    }
    assert!(
        pairs
            .iter()
            .zip(seen)
            .all(|(p, done)| done == windows.contains(&p.3))
    );
    trial
}

pub(super) fn raw(trials: &[Trial], direct: bool) -> Vec<Line> {
    trials
        .iter()
        .flat_map(|t| if direct { &t.direct } else { &t.base })
        .cloned()
        .collect()
}

pub(super) fn winners(raw: &[Line]) -> Vec<Line> {
    let mut lines = distinct(raw.to_vec());
    lines.sort_by_key(|l| (l.asset, l.window));
    lines
}

pub fn trials(index: &Index, audio: &[f32], ladder: &[Rung]) -> Vec<Trial> {
    let profile = Profile::CURRENT;
    let query = Query::Samples(crate::spectrogram::Signal::Mono(audio));
    assert!(query.frames(&profile) < f64::from(BLOCK_WINDOWS) * profile.frames(WINDOW_SECONDS));
    let mut hits = WindowHits::new(index.assets().len());
    let mut cached = KeyLockPeaks::default();
    ladder
        .iter()
        .map(|&rung| {
            paired_windows(
                index,
                query,
                &profile,
                rung,
                0..u32::MAX,
                0.0,
                &mut hits,
                &mut cached,
            )
        })
        .collect()
}
