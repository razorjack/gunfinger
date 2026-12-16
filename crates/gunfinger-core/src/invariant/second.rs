//! The second record under a blend (brief 120): once a record is found
//! in a query with its place and speed, its own event points, mapped into
//! the query, mark the query's points it explains. Taken out, they no
//! longer take the partner slots of a quieter record's anchors, and the
//! triplets formed again from what remains are searched by themselves.
//!
//! No audio is analysed again and nothing is stored: the first record's
//! points come from its record in the store.

use std::collections::{BTreeMap, BTreeSet};

use super::hash::{self, BOX_STEPS, EventPoint, Triplet};
use super::profile::Profile;
use super::{ChainWindow, Fingerprint, Index, Options, search_traced};
use crate::index::AssetId;
use crate::search::{Detection, WINDOW_SECONDS};
use crate::speed::Playback;

/// A query point coincides with a mapped point of the first record this
/// close, in query steps and bins: the tolerance within which a reference
/// point counts as found again in a query (`event-survival`).
pub const COINCIDE_STEPS: f64 = 2.0;
pub const COINCIDE_BINS: f64 = 1.0;

/// Where a point of the first record lies in the query, in query steps
/// and bins (fractional).
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Place {
    pub step: f64,
    pub bin: f64,
}

/// Which of `points` (ordered by step, then bin) lie within the
/// tolerances of one of `places`.
pub fn coinciding(points: &[EventPoint], places: &[Place]) -> Vec<bool> {
    let mut marked = vec![false; points.len()];
    for place in places {
        let from =
            points.partition_point(|point| f64::from(point.step) < place.step - COINCIDE_STEPS);
        for (offset, point) in points[from..].iter().enumerate() {
            if f64::from(point.step) > place.step + COINCIDE_STEPS {
                break;
            }
            if (f64::from(point.bin) - place.bin).abs() <= COINCIDE_BINS {
                marked[from + offset] = true;
            }
        }
    }
    marked
}

/// How the marked points leave the triplets.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Removal {
    /// Marked points are neither anchors nor partners.
    Altogether,
    /// Marked points stay anchors, with partners chosen among the
    /// unmarked points; no anchor takes a marked point as a partner.
    FromPartners,
}

/// The triplets a query forms of `points` (ordered by step, then bin)
/// without the `marked` ones, as `hash::triplets` forms them.
/// `Removal::FromPartners` adds, for each marked anchor, every triplet it
/// forms with the unmarked points, as a query without a quota does; it is
/// a measurement of the bound (brief 120, step 1), and only for designs
/// without a query quota (`blend_bound` refuses the others).
pub fn triplets_without(
    points: &[EventPoint],
    marked: &[bool],
    removal: Removal,
    profile: &Profile,
) -> Vec<Triplet> {
    let remaining: Vec<EventPoint> = points
        .iter()
        .zip(marked)
        .filter(|(_, marked)| !**marked)
        .map(|(point, _)| *point)
        .collect();
    let mut triplets = hash::triplets(&remaining, profile);
    if removal == Removal::FromPartners {
        for (point, _) in points.iter().zip(marked).filter(|(_, marked)| **marked) {
            let mut boxed = vec![*point];
            boxed.extend(
                remaining
                    .iter()
                    .skip_while(|other| other.step <= point.step)
                    .take_while(|other| other.step - point.step <= BOX_STEPS),
            );
            triplets.extend(
                hash::candidates(&boxed)
                    .into_iter()
                    .filter(|triplet| triplet.0[0] == *point),
            );
        }
        triplets.sort_by_key(|triplet| (triplet.0[0].step, triplet.0[0].bin));
    }
    triplets
}

/// A confident detection of the first pass, whose record the second
/// pass takes out: its asset, its record's event points (ordered by step,
/// then bin, as stored) and its chain's lines in window order.
pub struct First<'a> {
    pub asset: AssetId,
    pub points: &'a [EventPoint],
    pub windows: &'a [ChainWindow],
}

/// Which of the query's points (ordered by step, then bin) `first`'s
/// points mark, window by window from its chain's first window to its
/// last. In each window, the query's points are compared only with the
/// points mapped through that window's own line, so that a speed that
/// drifts along the chain is followed (`window_places`).
pub fn marked(query: &[EventPoint], first: &First, profile: &Profile) -> Vec<bool> {
    let mut marked = vec![false; query.len()];
    let (Some(earliest), Some(latest)) = (first.windows.first(), first.windows.last()) else {
        return marked;
    };
    let window_steps = profile.steps(WINDOW_SECONDS);
    for window in earliest.window..=latest.window {
        let query_from = f64::from(window) * window_steps;
        let from = query.partition_point(|point| f64::from(point.step) < query_from);
        let to = query.partition_point(|point| f64::from(point.step) < query_from + window_steps);
        let places = window_places(first, window, profile);
        for (offset, marks) in coinciding(&query[from..to], &places)
            .into_iter()
            .enumerate()
        {
            marked[from + offset] |= marks;
        }
    }
    marked
}

/// Where `first`'s points lie in the query in `window`, mapped through
/// that window's line, or, for a window of the chain's span without a
/// line of its own, the nearest window's, the earlier of two. Points up to
/// the coincidence tolerance beyond the window are mapped too, so that a
/// query point at its edge meets them. A line's speed moves time; on a
/// turntable it also raises every bin by the speed's shift, under key
/// lock it leaves the bins alone.
fn window_places(first: &First, window: u32, profile: &Profile) -> Vec<Place> {
    let line = nearest_line(first.windows, window);
    let offset = profile.steps(line.offset_seconds);
    let shift = match line.playback {
        Playback::Turntable => profile.bins_shifted(line.speed),
        Playback::KeyLocked => 0.0,
    };
    let window_steps = profile.steps(WINDOW_SECONDS);
    let query_from = f64::from(window) * window_steps - COINCIDE_STEPS;
    let query_to = query_from + window_steps + 2.0 * COINCIDE_STEPS;
    let reference_from = offset + line.speed * query_from;
    let reference_to = offset + line.speed * query_to;
    let from = first
        .points
        .partition_point(|point| f64::from(point.step) < reference_from);
    first.points[from..]
        .iter()
        .take_while(|point| f64::from(point.step) <= reference_to)
        .map(|point| Place {
            step: (f64::from(point.step) - offset) / line.speed,
            bin: f64::from(point.bin) + shift,
        })
        .collect()
}

/// The line of `window` in `windows` (in window order, not empty), or the
/// nearest window's, the earlier of two equally near.
fn nearest_line(windows: &[ChainWindow], window: u32) -> &ChainWindow {
    windows
        .iter()
        .min_by_key(|line| (line.window.abs_diff(window), line.window))
        .unwrap_or(&windows[0])
}

/// What a second pass searched and found.
pub struct Searched {
    /// The detections, strongest first, each with its chain's lines.
    pub detections: Vec<(Detection, Vec<ChainWindow>)>,
    /// Query points the first record's points marked.
    pub marked_points: usize,
    /// Fingerprints searched, and the windows they lie in (a changed
    /// window whose triplets were all removed is not searched).
    pub fingerprints: usize,
    pub windows: usize,
    /// The postings their lookups read.
    pub postings: usize,
}

/// The second pass for `first`: the query's event points (ordered by step,
/// then bin) that `first`'s mapped points mark are taken out
/// (`Removal::Altogether`), and the triplets formed again from the rest
/// are searched in the windows whose triplets changed, as `search_traced`
/// searches a query. The detections stand by themselves: none of the
/// first pass's hits is added to them, and `first`'s own asset is left
/// out of them, being the record taken out.
pub fn search(
    index: &Index,
    query: &[EventPoint],
    first: &First,
    profile: &Profile,
    options: &Options,
    jobs: usize,
) -> Searched {
    let marked = marked(query, first, profile);
    let again = triplets_without(query, &marked, Removal::Altogether, profile);
    let changed = windows_changed(&hash::triplets(query, profile), &again, profile);
    let fingerprints: Vec<Fingerprint> = again
        .iter()
        .filter(|triplet| changed.contains(&window_of(triplet, profile)))
        .map(|triplet| Fingerprint {
            hash: triplet.hash(profile),
            step: triplet.0[0].step,
            bin: triplet.0[0].bin,
            span: triplet.span(),
        })
        .collect();
    let searched: BTreeSet<u32> = again
        .iter()
        .map(|triplet| window_of(triplet, profile))
        .filter(|window| changed.contains(window))
        .collect();
    let detections = search_traced(index, &fingerprints, profile, options, jobs)
        .into_iter()
        .filter(|(detection, _)| detection.asset != first.asset)
        .collect();
    Searched {
        detections,
        marked_points: marked.iter().filter(|marked| **marked).count(),
        fingerprints: fingerprints.len(),
        windows: searched.len(),
        postings: postings_read(index, &fingerprints),
    }
}

/// The postings the lookups of `fingerprints` read.
pub fn postings_read(index: &Index, fingerprints: &[Fingerprint]) -> usize {
    fingerprints
        .iter()
        .map(|fingerprint| index.near(fingerprint.hash).len())
        .sum()
}

/// The window of query time a triplet's anchor lies in, as the search
/// groups fingerprints.
fn window_of(triplet: &Triplet, profile: &Profile) -> u32 {
    (f64::from(triplet.0[0].step) / profile.steps(WINDOW_SECONDS)) as u32
}

/// The windows whose triplets differ between `before` and `after` (both
/// in anchor order): only those are searched again, so that a window the
/// removal left unchanged cannot lend the second pass a window of the
/// first pass's evidence.
fn windows_changed(before: &[Triplet], after: &[Triplet], profile: &Profile) -> BTreeSet<u32> {
    let by_window = |triplets: &[Triplet]| {
        let mut windows: BTreeMap<u32, Vec<[(u32, u16); 3]>> = BTreeMap::new();
        for triplet in triplets {
            windows
                .entry(window_of(triplet, profile))
                .or_default()
                .push(triplet.0.map(|point| (point.step, point.bin)));
        }
        for keys in windows.values_mut() {
            keys.sort_unstable();
        }
        windows
    };
    let (before, after) = (by_window(before), by_window(after));
    before
        .keys()
        .chain(after.keys())
        .copied()
        .filter(|window| before.get(window) != after.get(window))
        .collect()
}

#[cfg(test)]
mod tests {
    use super::*;

    fn point(step: u32, bin: u16, level: f32) -> EventPoint {
        EventPoint { step, bin, level }
    }

    #[test]
    fn a_point_coincides_within_two_steps_and_one_bin() {
        let points = [
            point(98, 100, -20.0),
            point(100, 101, -20.0),
            point(102, 99, -20.0),
            point(103, 100, -20.0),
            point(100, 102, -20.0),
        ];
        let marked = coinciding(
            &points,
            &[Place {
                step: 100.0,
                bin: 100.0,
            }],
        );

        assert_eq!(marked, [true, true, true, false, false]);
    }

    /// An anchor whose two loudest partners are another record's: taken
    /// out, the anchor forms its triplet with the quieter points of its
    /// own record.
    #[test]
    fn removed_points_free_the_partner_slots() {
        let profile = Profile::VERSION_1;
        let anchor = point(0, 100, -30.0);
        let ours = [point(40, 110, -35.0), point(80, 90, -36.0)];
        let louder = [point(30, 105, -10.0), point(60, 95, -11.0)];
        let mut points = vec![anchor, louder[0], ours[0], louder[1], ours[1]];
        points.sort_by_key(|point| (point.step, point.bin));
        let marked: Vec<bool> = points.iter().map(|point| louder.contains(point)).collect();

        let before = hash::triplets(&points, &profile);
        let after = triplets_without(&points, &marked, Removal::Altogether, &profile);

        let ours_triplet = Triplet([anchor, ours[0], ours[1]]);
        assert!(!before.contains(&ours_triplet));
        assert!(after.contains(&ours_triplet));
        assert!(
            after
                .iter()
                .all(|triplet| triplet.0.iter().all(|p| !louder.contains(p)))
        );
    }

    #[test]
    fn a_marked_anchor_keeps_its_triplets_with_unmarked_partners() {
        let profile = Profile::VERSION_1;
        let points = [
            point(0, 100, -10.0),
            point(30, 104, -30.0),
            point(60, 96, -31.0),
        ];
        let marked = [true, false, false];

        let altogether = triplets_without(&points, &marked, Removal::Altogether, &profile);
        let from_partners = triplets_without(&points, &marked, Removal::FromPartners, &profile);

        assert!(altogether.is_empty());
        assert_eq!(from_partners, vec![Triplet(points)]);
    }

    fn line(window: u32, speed: f64, offset_seconds: f64, playback: Playback) -> ChainWindow {
        ChainWindow {
            window,
            hits: 10,
            start_seconds: f64::from(window) * WINDOW_SECONDS,
            end_seconds: f64::from(window + 1) * WINDOW_SECONDS,
            speed,
            offset_seconds,
            playback,
        }
    }

    /// A point of each window, mapped through that window's line: the
    /// reference step `offset + speed × query step`, read backwards.
    #[test]
    fn each_window_maps_its_points_through_its_own_line() {
        let profile = Profile::VERSION_1;
        let window_steps = profile.steps(WINDOW_SECONDS);
        let offset = profile.steps(20.0);
        // One point in window 0 and one in window 1 by the first line.
        let points = [
            point((offset + 1.04 * 0.5 * window_steps) as u32, 100, -20.0),
            point((offset + 1.04 * 1.5 * window_steps) as u32, 100, -20.0),
        ];
        let windows = [
            line(0, 1.04, 20.0, Playback::Turntable),
            line(1, 1.0, 20.0 + 0.04 * WINDOW_SECONDS, Playback::KeyLocked),
        ];
        let first = First {
            asset: AssetId(0),
            points: &points,
            windows: &windows,
        };

        let mut places = window_places(&first, 0, &profile);
        places.extend(window_places(&first, 1, &profile));

        assert_eq!(places.len(), 2);
        let turntable = (f64::from(points[0].step) - offset) / 1.04;
        assert!((places[0].step - turntable).abs() < 1e-9);
        assert!((places[0].bin - (100.0 + profile.bins_shifted(1.04))).abs() < 1e-9);
        // Key-locked: the bins stay where they are.
        let key_locked = f64::from(points[1].step) - profile.steps(20.0 + 0.04 * WINDOW_SECONDS);
        assert!((places[1].step - key_locked).abs() < 1e-9);
        assert_eq!(places[1].bin, 100.0);
    }

    #[test]
    fn a_window_without_a_line_takes_the_nearest_earlier_first() {
        let windows = [
            line(2, 1.0, 0.0, Playback::Turntable),
            line(4, 1.0, 1.0, Playback::Turntable),
            line(7, 1.0, 2.0, Playback::Turntable),
        ];

        assert_eq!(nearest_line(&windows, 3).window, 2);
        assert_eq!(nearest_line(&windows, 5).window, 4);
        assert_eq!(nearest_line(&windows, 6).window, 7);
    }
}
