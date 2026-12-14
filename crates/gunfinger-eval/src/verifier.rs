//! A peak verifier after Qfp's (Sonnleitner & Widmer 2016, §VI-C), as a
//! harness diagnostic. For a detection, the asset's reference peaks within
//! the aligned span are mapped to their expected places in the query at
//! the detection's speed, playback and alignment, and looked for among the
//! query's peaks within a small tolerance in time and frequency. Each 10 s
//! window of the span is aligned on its own, by the densest run of the
//! asset's hash hits, as the second pass follows a wandering speed; the
//! verifier itself searches no offset.
//!
//! It counts reference peaks found in the query, never query peaks
//! matched: a blend adds query peaks, which must not count for either
//! record. Peaks can survive where their pair hashes do not (a neighbour
//! that changed, a peak half a bin away; Six 2021, §2), so the count is
//! evidence the second pass does not see. The same count with the
//! reference shifted a few seconds away from the alignment, either way,
//! measures the chance level, including what the track's own repetition
//! gives.
//!
//! On the same alignment it also counts the query's pair hashes against
//! the record's own pairs in the passage, exact and one quantisation step
//! away (`pairs`, session 30).

pub(crate) mod pairs;

use std::borrow::Cow;
use std::collections::HashMap;
use std::ops::{Range, RangeInclusive};

use gunfinger_core::hash::{FAN_OUT, Point, for_each_pair};
use gunfinger_core::index::Index;
use gunfinger_core::peaks::Peak;
use gunfinger_core::profile::Profile;
use gunfinger_core::search::Detection;
use gunfinger_core::speed::{Playback, Rung};
use gunfinger_core::store::PeakRecord;
use serde::{Deserialize, Serialize};

use crate::padding::OtherLibrary;
use pairs::{Pair, Pairs, QUERY_FAN_OUTS};

/// How far from its expected place a query peak may lie and still find a
/// reference peak: half-widths in bins and in frames.
#[derive(Clone, Copy, Debug)]
pub struct Tolerance {
    pub bins: f32,
    pub frames: f64,
}

/// Chosen from three settings (1×1, 3×2 and Qfp's box, about 6×2 here) on
/// the development scan and sweep 2026: the best separation at equal hits
/// and the lowest chance level (experiment 0054).
pub const TOLERANCE: Tolerance = Tolerance {
    bins: 1.0,
    frames: 1.0,
};

/// Shifts of the reference away from the alignment that measure chance, in
/// reference seconds. None is a whole number of bars between 160 and 180
/// beats per minute, so a drum loop repeating every bar does not line up
/// again.
pub const CHANCE_SHIFTS_SECONDS: [f64; 4] = [-6.2, -5.0, 5.0, 6.2];

/// Query time analysed beyond the detection's span, so that peaks at its
/// edges keep their neighbourhoods.
const MARGIN_SECONDS: f64 = 1.0;
/// Each window of the span this long is aligned on its own...
const WINDOW_SECONDS: f64 = 10.0;
/// ...by the asset's hash hits within this many frames of the line through
/// the detection's ends (the second pass keeps hits within 24 frames of its
/// fitted line, which can lie 24 frames from that line at either end)...
const SEARCH_FRAMES: f64 = 48.0;
/// ...at the mean of their densest run this wide (`LINE_SPAN_FRAMES` in the
/// search), when it has this many hits.
const RUN_FRAMES: f64 = 2.0;
const MIN_RUN_HITS: usize = 3;
/// Support over time counts slices of the span this long.
const SLICE_SECONDS: f64 = 1.0;

/// One detection measured.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct Verification {
    /// `<bins>x<frames>`, the tolerance's half-widths.
    pub tolerance: String,
    pub aligned: Count,
    /// At each of `CHANCE_SHIFTS_SECONDS`, in order.
    pub shifted: Vec<Count>,
}

/// Reference peaks in a span and those found in the query.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct Count {
    pub shift_seconds: f64,
    pub reference_peaks: u32,
    pub found: u32,
    /// `found` over `reference_peaks`.
    pub share: f64,
    /// The share of 1 s slices of the detection's span (query time) with a
    /// found peak.
    pub support: f64,
    /// The pair hashes on the same alignment and shift (`verify` only).
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub pairs: Option<Pairs>,
}

/// The reference peaks of indexed assets: the library's records, kept in
/// memory, and the second library's, read from its store when needed.
pub struct Verifier<'a> {
    library: HashMap<String, Vec<Peak>>,
    second: Option<&'a OtherLibrary>,
}

impl<'a> Verifier<'a> {
    pub fn new(records: &[PeakRecord], second: Option<&'a OtherLibrary>) -> Verifier<'a> {
        Verifier {
            library: records
                .iter()
                .map(|record| (record.header.source.path.clone(), record.peaks.clone()))
                .collect(),
            second,
        }
    }

    /// The reference peaks of `path`: the library's, or the second
    /// library's read from its store; `None` when they are not at hand (a
    /// synthetic copy, or a record that cannot be read, said on stderr).
    pub fn peaks(&self, path: &str) -> Option<Cow<'_, [Peak]>> {
        if let Some(peaks) = self.library.get(path) {
            return Some(Cow::Borrowed(peaks));
        }
        match self.second.and_then(|second| second.record(path))? {
            Ok(record) => Some(Cow::Owned(record.peaks)),
            Err(error) => {
                eprintln!("verifier: {error}");
                None
            }
        }
    }

    /// `detection` measured; `None` when its asset's peaks are not at hand
    /// (a synthetic copy) or its span is empty.
    pub fn verify(
        &self,
        index: &Index,
        detection: &Detection,
        samples: &[f32],
        profile: &Profile,
    ) -> Option<Verification> {
        let reference = self.peaks(&index.asset(detection.asset).path)?;
        let reference: &[Peak] = &reference;
        let line = Line::of(detection, profile)?;
        let analysed = Analysed::of(detection, samples, profile, &line);
        let offsets = line.window_offsets(index, detection, &analysed, profile);
        let query = analysed.placed(&line);
        let aligned = Aligned {
            line,
            offsets,
            window_frames: profile.frames(WINDOW_SECONDS),
        };
        let query_pairs = analysed.pairs(&aligned, 0..FAN_OUT);
        let extra_pairs: Vec<(usize, Vec<Pair>)> = QUERY_FAN_OUTS
            .iter()
            .map(|&fan_out| (fan_out, analysed.pairs(&aligned, FAN_OUT..fan_out)))
            .collect();
        let record_pairs = pairs::of_record(reference);
        let counted = |shift_seconds: f64| {
            let shift = profile.frames(shift_seconds);
            let matched = pairs::count(
                &query_pairs,
                &extra_pairs,
                &record_pairs,
                aligned.passage(shift),
                shift,
                TOLERANCE.frames,
            );
            // The split follows reference pairs to their peaks at the
            // alignment only.
            let split = (shift_seconds == 0.0).then(|| {
                pairs::split(&matched, &analysed.points, |peak| {
                    let peak = &reference[peak];
                    finding(&query, &aligned, peak.frame, peak.bin, 0.0, TOLERANCE)
                        .map(|placed| placed.point)
                        .collect()
                })
            });
            Count {
                pairs: Some(Pairs {
                    split,
                    ..matched.pairs
                }),
                ..count(
                    reference,
                    &query,
                    &aligned,
                    TOLERANCE,
                    shift_seconds,
                    profile,
                )
            }
        };
        Some(Verification {
            tolerance: format!("{}x{}", TOLERANCE.bins, TOLERANCE.frames),
            aligned: counted(0.0),
            shifted: CHANCE_SHIFTS_SECONDS
                .iter()
                .map(|&shift| counted(shift))
                .collect(),
        })
    }
}

/// Which side of a detection `Verifier::beyond` looks at.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "lowercase")]
pub enum Side {
    /// The file's material after the detection's end.
    After,
    /// The file's material before the detection's start.
    Before,
}

/// The file's own material on one side of a detection, looked for in the
/// query on the detection's line extended.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct Beyond {
    pub side: Side,
    pub count: Count,
}

impl Verifier<'_> {
    /// For each side of `detection` where the file holds `seconds` of its
    /// own material beyond the detection and the query holds the time they
    /// map to: the share of the file's peaks there found in the query, on
    /// the verifier's line through the detection's ends, extended at its
    /// speed and moved by the offset of the window nearest that side
    /// (session 21's candidate (b): where a related file's alignment stops
    /// while the music plays on, its own material finds nothing). Empty
    /// when no side has room or the peaks are not at hand.
    pub fn beyond(
        &self,
        index: &Index,
        detection: &Detection,
        samples: &[f32],
        profile: &Profile,
        seconds: f64,
    ) -> Vec<Beyond> {
        let asset = index.asset(detection.asset);
        let (Some(reference), Some(line)) = (self.peaks(&asset.path), Line::of(detection, profile))
        else {
            return Vec::new();
        };
        let analysed = Analysed::of(detection, samples, profile, &line);
        let offsets = line.window_offsets(index, detection, &analysed, profile);
        let room = Room {
            reference_frames: profile.frames(asset.duration_seconds),
            query_frames: samples.len() as f64 / profile.hop as f64,
        };
        [Side::After, Side::Before]
            .into_iter()
            .filter_map(|side| {
                let aligned = aligned_beyond(
                    &line,
                    side,
                    profile.frames(seconds),
                    &room,
                    &offsets,
                    profile,
                )?;
                let query =
                    Analysed::of(detection, samples, profile, &aligned.line).placed(&aligned.line);
                Some(Beyond {
                    side,
                    count: count(&reference, &query, &aligned, TOLERANCE, 0.0, profile),
                })
            })
            .collect()
    }
}

/// The line extended `frames` past one end of the detection, at the
/// offset of the detection's window on that side.
fn aligned_beyond(
    line: &Line,
    side: Side,
    frames: f64,
    room: &Room,
    offsets: &[f64],
    profile: &Profile,
) -> Option<Aligned> {
    let offset = match side {
        Side::After => offsets.last(),
        Side::Before => offsets.first(),
    };
    Some(Aligned {
        line: line.beyond(side, frames, room)?,
        offsets: vec![offset.copied().unwrap_or(0.0)],
        window_frames: profile.frames(WINDOW_SECONDS),
    })
}

/// How far the file and the query reach, in frames.
struct Room {
    reference_frames: f64,
    query_frames: f64,
}

/// The straight line through the detection's first and last aligned hits:
/// reference frame = `reference` + `slope` × (query frame − `first`), in
/// frames of the profile's hop. The second pass places both on its fitted
/// alignment, each moved by its window's deviation.
struct Line {
    reference: f64,
    slope: f64,
    /// The span in query frames.
    first: f64,
    last: f64,
}

impl Line {
    fn of(detection: &Detection, profile: &Profile) -> Option<Line> {
        let first = profile.frames(detection.start_seconds);
        let last = profile.frames(detection.end_seconds);
        let reference = profile.frames(detection.track_start_seconds);
        let slope = (profile.frames(detection.track_end_seconds) - reference) / (last - first);
        (last > first && slope.is_finite() && slope > 0.0).then_some(Line {
            reference,
            slope,
            first,
            last,
        })
    }

    fn reference_at(&self, query_frame: f64) -> f64 {
        self.reference + self.slope * (query_frame - self.first)
    }

    /// The same line over `frames` of the file just beyond its span on
    /// `side`, when the file and the query both reach that far.
    fn beyond(&self, side: Side, frames: f64, room: &Room) -> Option<Line> {
        let (from, to) = match side {
            Side::After => {
                let from = self.reference_at(self.last);
                (from, from + frames)
            }
            Side::Before => {
                let to = self.reference_at(self.first);
                (to - frames, to)
            }
        };
        let (first, last) = (self.query_at(from), self.query_at(to));
        let fits = from >= 0.0 && to <= room.reference_frames && first >= 0.0;
        (fits && last <= room.query_frames).then_some(Line {
            reference: from,
            slope: self.slope,
            first,
            last,
        })
    }

    fn query_at(&self, reference_frame: f64) -> f64 {
        self.first + (reference_frame - self.reference) / self.slope
    }

    fn windows(&self, window_frames: f64) -> usize {
        ((self.last - self.first) / window_frames).ceil().max(1.0) as usize
    }

    /// Each window's offset from the line, as the second pass measures it:
    /// the mean of the densest run of the asset's hash hits within
    /// `RUN_FRAMES`, when it has `MIN_RUN_HITS`. A window without one takes
    /// the nearest window's offset; with none at all, the line itself.
    fn window_offsets(
        &self,
        index: &Index,
        detection: &Detection,
        analysed: &Analysed,
        profile: &Profile,
    ) -> Vec<f64> {
        let window_frames = profile.frames(WINDOW_SECONDS);
        let windows = self.windows(window_frames);
        let mut deviations: Vec<Vec<f64>> = vec![Vec::new(); windows];
        for_each_pair(&analysed.points, |hash, anchor| {
            let query_frame = analysed.query_frame(&analysed.points[anchor]);
            let from_start = query_frame - self.first;
            if from_start < 0.0 || query_frame > self.last {
                return;
            }
            let window = ((from_start / window_frames) as usize).min(windows - 1);
            let expected = self.reference_at(query_frame);
            for posting in index.postings(hash) {
                let deviation = f64::from(posting.frame()) - expected;
                if posting.asset() == detection.asset && deviation.abs() <= SEARCH_FRAMES {
                    deviations[window].push(deviation);
                }
            }
        });
        let measured: Vec<Option<f64>> = deviations.into_iter().map(densest_run).collect();
        (0..windows)
            .map(|window| {
                (0..windows)
                    .filter_map(|other| {
                        measured[other].map(|offset| (window.abs_diff(other), offset))
                    })
                    .min_by_key(|(distance, _)| *distance)
                    .map_or(0.0, |(_, offset)| offset)
            })
            .collect()
    }
}

/// The mean of the densest run of `deviations` within `RUN_FRAMES`, when
/// it holds `MIN_RUN_HITS`.
pub(crate) fn densest_run(mut deviations: Vec<f64>) -> Option<f64> {
    deviations.sort_by(f64::total_cmp);
    let mut best = 0..0;
    let mut end = 0;
    for start in 0..deviations.len() {
        end = end.max(start);
        while end < deviations.len() && deviations[end] - deviations[start] <= RUN_FRAMES {
            end += 1;
        }
        if end - start > best.len() {
            best = start..end;
        }
    }
    let run = &deviations[best];
    (run.len() >= MIN_RUN_HITS).then(|| run.iter().sum::<f64>() / run.len() as f64)
}

/// The query around the span analysed at the detection's speed (pitch and
/// tempo for a turntable, tempo alone with key lock): points in reference
/// bins whose frames count from `from_frame` in query frames times the
/// speed, as the second pass hashes them.
struct Analysed {
    points: Vec<Point>,
    from_frame: f64,
    speed: f64,
}

impl Analysed {
    fn of(detection: &Detection, samples: &[f32], profile: &Profile, line: &Line) -> Analysed {
        let rate = f64::from(profile.sample_rate);
        let from = ((profile.seconds(line.first) - MARGIN_SECONDS).max(0.0) * rate) as usize;
        let to =
            (((profile.seconds(line.last) + MARGIN_SECONDS) * rate) as usize).min(samples.len());
        let rung = match detection.playback {
            Playback::Turntable => Rung::Turntable(detection.speed),
            Playback::KeyLocked => Rung::KeyLocked(detection.speed),
        };
        Analysed {
            points: if from < to {
                rung.points(&samples[from..to], profile)
            } else {
                Vec::new()
            },
            from_frame: from as f64 / profile.hop as f64,
            speed: detection.speed.0,
        }
    }

    fn query_frame(&self, point: &Point) -> f64 {
        self.from_frame + point.frame / self.speed
    }

    /// The pairs with each anchor's targets of the given ranks (0 is the
    /// first; `0..FAN_OUT` are the pairs the index forms) whose anchor lies
    /// in the line's span, each at the reference frame where its window's
    /// alignment expects the reference anchor: on the line, moved by the
    /// window's offset.
    fn pairs(&self, aligned: &Aligned, ranks: Range<usize>) -> Vec<Pair> {
        let line = &aligned.line;
        let windows = aligned.offsets.len();
        pairs::with_targets(&self.points, ranks, |anchor| {
            let query_frame = self.query_frame(&self.points[anchor]);
            let from_start = query_frame - line.first;
            if from_start < 0.0 || query_frame > line.last {
                return None;
            }
            let window = ((from_start / aligned.window_frames) as usize).min(windows - 1);
            Some(line.reference_at(query_frame) + aligned.offsets[window])
        })
    }

    /// The points placed on the line, sorted by frame: where reference
    /// peaks are expected, before each window's offset.
    fn placed(&self, line: &Line) -> Vec<Placed> {
        let mut placed: Vec<Placed> = self
            .points
            .iter()
            .enumerate()
            .map(|(at, point)| Placed {
                reference_frame: line.reference_at(self.query_frame(point)),
                bin: point.bin,
                point: at,
            })
            .collect();
        placed.sort_by(|a, b| a.reference_frame.total_cmp(&b.reference_frame));
        placed
    }
}

/// A query peak on the line: the reference frame it aligns with, its bin
/// and its index in `Analysed::points`.
struct Placed {
    reference_frame: f64,
    bin: f32,
    point: usize,
}

/// The line and each window's offset from it.
struct Aligned {
    line: Line,
    offsets: Vec<f64>,
    window_frames: f64,
}

impl Aligned {
    /// The reference frames the line's span maps to, moved `shift`.
    fn passage(&self, shift: f64) -> RangeInclusive<f64> {
        let line = &self.line;
        line.reference_at(line.first) + shift..=line.reference_at(line.last) + shift
    }
}

/// The query peaks that find a reference peak at `frame` and `bin`,
/// `shift` reference frames away from the alignment: within `tolerance` of
/// its expected place, on the line moved by its window's offset.
fn finding<'q>(
    query: &'q [Placed],
    aligned: &Aligned,
    frame: f64,
    bin: f32,
    shift: f64,
    tolerance: Tolerance,
) -> impl Iterator<Item = &'q Placed> {
    let line = &aligned.line;
    let on_line = frame - shift;
    let from_start = line.query_at(on_line) - line.first;
    let window = ((from_start / aligned.window_frames) as usize).min(aligned.offsets.len() - 1);
    // A window's hits lie `offset` reference frames from the line
    // (reference minus line), so its query peaks lie as far before the
    // reference peaks they find.
    let expected = on_line - aligned.offsets[window];
    let first = query.partition_point(|point| point.reference_frame < expected - tolerance.frames);
    query[first..]
        .iter()
        .take_while(move |point| point.reference_frame <= expected + tolerance.frames)
        .filter(move |point| (point.bin - bin).abs() <= tolerance.bins)
}

/// The reference peaks of the span, `shift_seconds` away from the
/// alignment, and those with a query peak within `tolerance` of their
/// expected place: on the line, moved by their window's offset.
fn count(
    reference: &[Peak],
    query: &[Placed],
    aligned: &Aligned,
    tolerance: Tolerance,
    shift_seconds: f64,
    profile: &Profile,
) -> Count {
    let line = &aligned.line;
    let shift = profile.frames(shift_seconds);
    let span = aligned.passage(shift);
    let slice_frames = profile.frames(SLICE_SECONDS);
    let slices = ((line.last - line.first) / slice_frames).ceil().max(1.0) as usize;
    let mut supported = vec![false; slices];
    let mut reference_peaks = 0;
    let mut found = 0;
    for peak in reference.iter().filter(|peak| span.contains(&peak.frame)) {
        reference_peaks += 1;
        let is_found = finding(query, aligned, peak.frame, peak.bin, shift, tolerance)
            .next()
            .is_some();
        if is_found {
            found += 1;
            let from_start = line.query_at(peak.frame - shift) - line.first;
            supported[((from_start / slice_frames) as usize).min(slices - 1)] = true;
        }
    }
    Count {
        shift_seconds,
        reference_peaks,
        found,
        share: if reference_peaks == 0 {
            0.0
        } else {
            f64::from(found) / f64::from(reference_peaks)
        },
        support: supported.iter().filter(|&&slice| slice).count() as f64 / slices as f64,
        pairs: None,
    }
}

#[cfg(test)]
mod tests {
    use gunfinger_core::confidence::Evidence;
    use gunfinger_core::hash::pair_hash;
    use gunfinger_core::index::AssetId;
    use gunfinger_core::speed::SpeedRatio;

    use super::*;

    fn peak(frame: f64, bin: f32) -> Peak {
        Peak {
            frame,
            bin,
            magnitude: 0.0,
        }
    }

    fn placed(reference_frame: f64, bin: f32) -> Placed {
        Placed {
            reference_frame,
            bin,
            point: 0,
        }
    }

    /// Reference frames from `reference` align with query frames from
    /// `first` to `last`, each window moved by its offset.
    fn aligned(first: f64, last: f64, reference: f64, offsets: Vec<f64>) -> Aligned {
        Aligned {
            line: Line {
                reference,
                slope: 1.0,
                first,
                last,
            },
            offsets,
            window_frames: Profile::CURRENT.frames(WINDOW_SECONDS),
        }
    }

    #[test]
    fn reference_peaks_found_near_their_place_count_once_each() {
        let profile = Profile::CURRENT;
        let line = aligned(0.0, 100.0, 1000.0, vec![0.0]);
        let reference = [
            peak(1010.0, 100.0),
            peak(1050.0, 200.0),
            peak(1090.0, 300.0),
            peak(2000.0, 100.0), // outside the span
        ];
        let query = [
            placed(1010.5, 100.5),
            // Two query peaks near one reference peak: it is found once.
            placed(1049.5, 199.5),
            placed(1050.5, 200.5),
            // A blended record's peak, far from any reference peak.
            placed(1070.0, 50.0),
            // Too far in frequency.
            placed(1090.0, 305.0),
        ];

        let counted = count(&reference, &query, &line, TOLERANCE, 0.0, &profile);

        assert_eq!(counted.reference_peaks, 3);
        assert_eq!(counted.found, 2);
        assert!((counted.share - 2.0 / 3.0).abs() < 1e-9);
        // 100 frames is 1.6 s, two slices; both found peaks lie in the
        // first.
        assert!((counted.support - 0.5).abs() < 1e-9);
    }

    #[test]
    fn the_query_points_finding_a_reference_peak_are_those_near_its_place() {
        let profile = Profile::CURRENT;
        let window = profile.frames(WINDOW_SECONDS);
        // The second window's hits lie 5 frames before the line.
        let line = aligned(0.0, 2.0 * window, 1000.0, vec![0.0, -5.0]);
        let query = [
            Placed {
                reference_frame: 1009.5,
                bin: 100.5,
                point: 7,
            },
            Placed {
                reference_frame: 1010.5,
                bin: 99.5,
                point: 8,
            },
            Placed {
                reference_frame: 1012.0, // too late
                bin: 100.0,
                point: 9,
            },
            Placed {
                reference_frame: 1000.0 + window + 25.0,
                bin: 100.0,
                point: 10,
            },
        ];
        let found = |frame: f64| -> Vec<usize> {
            finding(&query, &line, frame, 100.0, 0.0, TOLERANCE)
                .map(|placed| placed.point)
                .collect()
        };

        assert_eq!(found(1010.0), [7, 8]);
        assert_eq!(found(1000.0 + window + 20.0), [10]);
        assert_eq!(found(1000.0 + window + 25.0), Vec::<usize>::new());
    }

    #[test]
    fn a_shift_looks_for_other_reference_peaks_at_the_same_query_places() {
        let profile = Profile::CURRENT;
        let line = aligned(0.0, 100.0, 1000.0, vec![0.0]);
        let shift = profile.frames(5.0);
        let reference = [peak(1010.0, 100.0), peak(1010.0 + shift, 100.0)];
        let query = [placed(1010.0, 100.0)];

        let shifted = count(&reference, &query, &line, TOLERANCE, 5.0, &profile);

        assert_eq!(shifted.reference_peaks, 1);
        assert_eq!(shifted.found, 1);
    }

    #[test]
    fn each_window_is_looked_for_at_its_own_offset() {
        let profile = Profile::CURRENT;
        let second = profile.frames(1.0);
        let reference: Vec<Peak> = (0..25)
            .map(|at| peak(f64::from(at) * second + 5.0, 100.0))
            .collect();
        // The second window's query peaks lie 10 frames late on the line,
        // as when the speed wanders from it: its hits lie 10 frames before
        // the line.
        let late = profile.frames(10.0)..profile.frames(20.0);
        let query: Vec<Placed> = reference
            .iter()
            .map(|peak| {
                let offset = if late.contains(&peak.frame) {
                    10.0
                } else {
                    0.0
                };
                placed(peak.frame + offset, peak.bin)
            })
            .collect();
        let straight = aligned(0.0, profile.frames(25.0), 0.0, vec![0.0, 0.0, 0.0]);
        let followed = aligned(0.0, profile.frames(25.0), 0.0, vec![0.0, -10.0, 0.0]);

        let on_the_line = count(&reference, &query, &straight, TOLERANCE, 0.0, &profile);
        let per_window = count(&reference, &query, &followed, TOLERANCE, 0.0, &profile);

        assert_eq!(on_the_line.found, 15);
        assert_eq!(per_window.found, 25);
    }

    #[test]
    fn query_pairs_in_the_span_are_placed_at_their_windows_offset() {
        let profile = Profile::CURRENT;
        let window = profile.frames(WINDOW_SECONDS);
        let at = |frame: f64, bin: f32| Point { frame, bin };
        // Query frames are the points' own frames (from frame 0, speed 1).
        let analysed = Analysed {
            points: vec![
                at(5.0, 100.0), // anchors a pair before the span
                at(10.0, 100.0),
                at(15.0, 110.0),
                at(window + 10.0, 100.0),
                at(window + 15.0, 110.0),
                at(window + 100.0, 100.0), // after the span
            ],
            from_frame: 0.0,
            speed: 1.0,
        };
        let aligned = aligned(8.0, window + 50.0, 1000.0, vec![3.0, -4.0]);

        let pairs = analysed.pairs(&aligned, 0..FAN_OUT);

        assert_eq!(
            pairs,
            [
                Pair {
                    hash: pair_hash(at(10.0, 100.0), at(15.0, 110.0)),
                    frame: 1000.0 + 2.0 + 3.0,
                    anchor: 1,
                    target: 2,
                },
                Pair {
                    hash: pair_hash(at(window + 10.0, 100.0), at(window + 15.0, 110.0)),
                    frame: 1000.0 + window + 2.0 - 4.0,
                    anchor: 3,
                    target: 4,
                },
            ]
        );
    }

    #[test]
    fn a_windows_offset_is_its_densest_run_of_hits() {
        assert_eq!(densest_run(vec![9.0, -20.0, 10.0, 11.0, 40.0]), Some(10.0));
        assert_eq!(densest_run(vec![9.0, 10.0, 30.0]), None);
    }

    #[test]
    fn the_line_runs_through_the_detections_ends() {
        let profile = Profile::CURRENT;
        let detection = Detection {
            asset: AssetId(0),
            start_seconds: 10.0,
            end_seconds: 20.0,
            track_start_seconds: 40.0,
            track_end_seconds: 50.5,
            speed: SpeedRatio(1.05),
            playback: Playback::Turntable,
            evidence: Evidence::new(3, 300),
        };

        let line = Line::of(&detection, &profile).unwrap();

        assert!((line.reference_at(profile.frames(10.0)) - profile.frames(40.0)).abs() < 1e-9);
        assert!((line.reference_at(profile.frames(20.0)) - profile.frames(50.5)).abs() < 1e-9);
        assert!((line.query_at(profile.frames(50.5)) - profile.frames(20.0)).abs() < 1e-9);
    }

    #[test]
    fn the_material_beyond_lies_on_the_line_extended() {
        let line = Line {
            reference: 100.0,
            slope: 1.05,
            first: 30.0,
            last: 70.0,
        };
        let room = Room {
            reference_frames: 1000.0,
            query_frames: 1000.0,
        };

        let after = line.beyond(Side::After, 21.0, &room).unwrap();
        let before = line.beyond(Side::Before, 21.0, &room).unwrap();

        assert!((after.reference - 142.0).abs() < 1e-9);
        assert!((after.first - 70.0).abs() < 1e-9 && (after.last - 90.0).abs() < 1e-9);
        assert!((before.reference - 79.0).abs() < 1e-9);
        assert!((before.first - 10.0).abs() < 1e-9 && (before.last - 30.0).abs() < 1e-9);
        assert!((after.reference_at(85.0) - line.reference_at(85.0)).abs() < 1e-9);
    }

    #[test]
    fn the_material_beyond_is_counted_at_its_sides_window_offset() {
        let profile = Profile::CURRENT;
        let line = Line {
            reference: 1000.0,
            slope: 1.0,
            first: 100.0,
            last: 200.0,
        };
        let room = Room {
            reference_frames: 5000.0,
            query_frames: 5000.0,
        };
        // The detection's last window runs 10 frames late, its first on
        // the line.
        let offsets = [0.0, 4.0, -10.0];
        let before: Vec<Peak> = (0..10)
            .map(|n| peak(955.0 + 4.0 * f64::from(n), 100.0))
            .collect();
        let after: Vec<Peak> = (0..10)
            .map(|n| peak(1105.0 + 4.0 * f64::from(n), 100.0))
            .collect();
        let reference: Vec<Peak> = before.iter().chain(&after).copied().collect();
        let query: Vec<Placed> = before
            .iter()
            .map(|peak| placed(peak.frame, peak.bin))
            .chain(after.iter().map(|peak| placed(peak.frame + 10.0, peak.bin)))
            .collect();
        let counted = |side| {
            let aligned = aligned_beyond(&line, side, 50.0, &room, &offsets, &profile).unwrap();
            let counted = count(&reference, &query, &aligned, TOLERANCE, 0.0, &profile);
            (counted.reference_peaks, counted.found)
        };

        assert_eq!(counted(Side::After), (10, 10));
        assert_eq!(counted(Side::Before), (10, 10));
    }

    #[test]
    fn the_material_beyond_needs_room_in_the_file_and_the_query() {
        let line = Line {
            reference: 100.0,
            slope: 1.0,
            first: 30.0,
            last: 70.0,
        };
        let room = |reference_frames, query_frames| Room {
            reference_frames,
            query_frames,
        };

        assert!(
            line.beyond(Side::After, 20.0, &room(150.0, 1000.0))
                .is_none()
        );
        assert!(line.beyond(Side::After, 20.0, &room(160.0, 89.0)).is_none());
        assert!(line.beyond(Side::After, 20.0, &room(160.0, 90.0)).is_some());
        assert!(
            line.beyond(Side::Before, 101.0, &room(1000.0, 1000.0))
                .is_none()
        );
        assert!(
            line.beyond(Side::Before, 40.0, &room(1000.0, 1000.0))
                .is_none()
        );
        assert!(
            line.beyond(Side::Before, 30.0, &room(1000.0, 1000.0))
                .is_some()
        );
    }
}
