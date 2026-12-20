//! The ladder's evidence at the invariant engine's alignments (brief 107;
//! the design note's candidate 8, in the form with the ladder's pair
//! hashes). The invariant engine names a recording, a speed and an
//! alignment with one lookup per hash; this counts the ladder's exact
//! pair hashes on exactly that alignment, from the ladder's own peaks of
//! the query and of the recording (its store), as the ladder's second
//! pass counts hits at a fitted speed. A diagnostic of the harness behind
//! `--ladder-count`: no search, rule or report of either engine changes,
//! and no store is written.
//!
//! The line runs through the detection's first and last aligned hits, in
//! seconds of query and reference time, so the two front ends' steps
//! enter only through the seconds each engine reports. The query around
//! the detection is analysed at the detection's speed and playback by the
//! ladder's own `Rung::points`, which resamples the query to the
//! reference's speed, so any speed of the invariant engine's range works.
//! Windows are the invariant engine's: 10 s of query time from the
//! query's start. Each window is placed by the densest run of the
//! deviations of exact matches from the line within `SEARCH_FRAMES`, and
//! the same search is made at each decoy shift, so that the decoys
//! measure chance with what the search gives it (brief 107, D2 and D3).

use std::collections::{BTreeMap, HashMap};
use std::sync::OnceLock;

use gunfinger_core::hash::{FAN_OUT, MAX_DELTA_FRAMES, PairHash, Point};
use gunfinger_core::library::{Asset, Library};
use gunfinger_core::peaks::Peak;
use gunfinger_core::profile::Profile;
use gunfinger_core::search::Detection;
use gunfinger_core::spectrogram::Signal;
use gunfinger_core::speed::{Playback, Rung};
use gunfinger_core::store::PeakStore;
use serde::{Deserialize, Serialize};

use crate::verifier::pairs::{self, Pair, Status};
use crate::verifier::{CHANCE_SHIFTS_SECONDS, densest_run};

/// Detections with fewer hits than this are not counted: below it the
/// invariant engine's chance detections are too many to read a record
/// for each at the NAS collection's size, and none comes near a rule.
pub const MIN_HITS: u32 = 10;

/// How far from the line, in the ladder's frames (16 ms), a window's
/// exact matches are looked for when the window is placed: the invariant
/// engine keeps a line's hits within 4 steps (32 ms) and links windows
/// within 4 frames and 0.4% of their distance (D2).
pub const SEARCH_FRAMES: f64 = 12.0;

/// A reference pair's anchor and the place the query's pair expects it
/// may lie this many frames apart, as in the verifier (experiment 0054).
const MATCH_FRAMES: f64 = 1.0;

/// The invariant engine's window of query time.
const WINDOW_SECONDS: f64 = 10.0;

/// The ladder's exact pair hashes at one detection's alignment and at the
/// decoys.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct LadderCount {
    /// The query's pairs whose anchor lies in the detection's span.
    pub query_pairs: u32,
    /// The record's pairs whose anchor lies in the passage the line maps
    /// the span to, before each window's offset: a nominal size of the
    /// passage, not the set the matches are drawn from.
    pub reference_pairs: u32,
    /// Reference pairs matched one to one with the same hash, at the
    /// alignment: in total and in each window.
    pub exact: u32,
    /// Among the pairs left, matched with each quantised component at most
    /// one step away (`pairs`, experiment 0149); written beside, read by no
    /// rule (D1).
    pub near: u32,
    /// Every window the detection's span touches, in order, those without
    /// a query pair among them.
    pub windows: Vec<WindowCount>,
    /// The same at each of `CHANCE_SHIFTS_SECONDS`, in order.
    pub decoys: Vec<Decoy>,
}

/// One window of the detection's span.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct WindowCount {
    /// The window of query time, counted from the query's start.
    pub window: u32,
    pub exact: u32,
    /// The window's exact count at each decoy, in the decoys' order;
    /// `None` where the moved passage leaves the recording, so that no
    /// match was possible.
    pub decoys: Vec<Option<u32>>,
    /// The median of the decoys that lie inside the recording: the
    /// window's chance level; `None` when none does.
    pub chance: Option<f64>,
}

/// The count with the reference moved `shift_seconds` from the alignment,
/// over the windows whose moved passage lies inside the recording.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct Decoy {
    pub shift_seconds: f64,
    pub windows: u32,
    pub exact: u32,
    pub near: u32,
}

/// A recording's ladder peaks and its length in the ladder's frames.
pub struct Reference {
    pub peaks: Vec<Peak>,
    pub frames: f64,
}

/// The ladder's records of the files the invariant engine may name: the
/// library's, and those of the collection's ladder store under their
/// prefixed names, each read when first asked for.
pub struct LadderPeaks {
    sources: Vec<(PeakStore, BTreeMap<String, Asset>)>,
}

impl LadderPeaks {
    /// The records of `library`'s files in its ladder store.
    pub fn of(library: &Library, store: PeakStore) -> LadderPeaks {
        LadderPeaks {
            sources: vec![(store, by_path(&library.assets, ""))],
        }
    }

    /// With the records of another ladder store's `files`, named in the
    /// invariant engine's index with `prefix` before their paths.
    pub fn with(mut self, store: PeakStore, files: &[Asset], prefix: &str) -> LadderPeaks {
        self.sources.push((store, by_path(files, prefix)));
        self
    }

    /// The ladder's record of the file the index names `name`. A file of
    /// the index without a current ladder record fails the run: a missing
    /// count would read like a detection below `MIN_HITS`.
    pub fn reference(&self, name: &str) -> Result<Reference, String> {
        let (store, asset) = self
            .sources
            .iter()
            .find_map(|(store, assets)| assets.get(name).map(|asset| (store, asset)))
            .ok_or_else(|| format!("the ladder's stores hold no record of {name}; --ladder-count needs one for every indexed file"))?;
        let record = store
            .load(asset, &Profile::CURRENT)
            .map_err(|error| format!("--ladder-count: {name}: {error}"))?;
        Ok(Reference {
            frames: Profile::CURRENT.frames(record.header.duration_seconds),
            peaks: record.peaks,
        })
    }
}

fn by_path(assets: &[Asset], prefix: &str) -> BTreeMap<String, Asset> {
    assets
        .iter()
        .map(|asset| (format!("{prefix}{}", asset.path), asset.clone()))
        .collect()
}

static CHOSEN: OnceLock<LadderPeaks> = OnceLock::new();

/// Makes this process count the ladder's pairs at each invariant
/// detection, reading the ladder's records from `peaks`.
pub fn choose(peaks: LadderPeaks) -> Result<(), String> {
    CHOSEN
        .set(peaks)
        .map_err(|_| String::from("the ladder's records were chosen already"))
}

/// The ladder's records when `--ladder-count` asked for the count.
pub fn chosen() -> Option<&'static LadderPeaks> {
    CHOSEN.get()
}

/// The count of each detection of `detections`, in order: `None` for
/// those under `MIN_HITS` or with an empty span; `name` gives the index's
/// name of an asset.
pub fn counts<'n>(
    peaks: &LadderPeaks,
    detections: &[Detection],
    samples: &[f32],
    name: impl Fn(&Detection) -> &'n str,
) -> Result<Vec<Option<LadderCount>>, String> {
    detections
        .iter()
        .map(|detection| {
            if detection.evidence.hits < MIN_HITS {
                return Ok(None);
            }
            Ok(count(
                detection,
                samples,
                &peaks.reference(name(detection))?,
            ))
        })
        .collect()
}

/// The ladder's exact pairs of `samples` (the whole query, at the ladder's
/// sample rate) against `reference` on `detection`'s alignment and at the
/// decoys; `None` when its span is empty.
pub fn count(detection: &Detection, samples: &[f32], reference: &Reference) -> Option<LadderCount> {
    let profile = Profile::CURRENT;
    let line = Line::of(detection, &profile)?;
    let query = query_pairs(detection, samples, &line, &profile);
    let record = pairs::of_record(&reference.peaks);
    let by_hash = pairs::by_hash(&record);
    let passage = line.reference_at(line.first)..=line.reference_at(line.last);
    let reference_pairs = record
        .iter()
        .filter(|pair| passage.contains(&pair.frame))
        .count() as u32;
    let at = |shift_seconds: f64| {
        let shift = profile.frames(shift_seconds);
        let inside: Vec<bool> = query
            .iter()
            .map(|window| {
                let (from, to) = window.passage;
                from + shift >= 0.0 && to + shift <= reference.frames
            })
            .collect();
        (counted(&query, &record, &by_hash, shift, &inside), inside)
    };
    let aligned = counted(&query, &record, &by_hash, 0.0, &vec![true; query.len()]);
    let decoys: Vec<(Counted, Vec<bool>)> = CHANCE_SHIFTS_SECONDS
        .iter()
        .map(|&shift| at(shift))
        .collect();
    let windows: Vec<WindowCount> = query
        .iter()
        .enumerate()
        .map(|(at, window)| {
            let decoys: Vec<Option<u32>> = decoys
                .iter()
                .map(|(decoy, inside)| inside[at].then_some(decoy.exact[at]))
                .collect();
            WindowCount {
                window: window.window,
                exact: aligned.exact[at],
                chance: median(
                    decoys
                        .iter()
                        .flatten()
                        .map(|&exact| f64::from(exact))
                        .collect(),
                ),
                decoys,
            }
        })
        .collect();
    Some(LadderCount {
        query_pairs: query.iter().map(|window| window.pairs.len()).sum::<usize>() as u32,
        reference_pairs,
        exact: aligned.exact.iter().sum(),
        near: aligned.near,
        windows,
        decoys: CHANCE_SHIFTS_SECONDS
            .iter()
            .zip(&decoys)
            .map(|(&shift_seconds, (decoy, inside))| Decoy {
                shift_seconds,
                windows: inside.iter().filter(|&&inside| inside).count() as u32,
                exact: decoy
                    .exact
                    .iter()
                    .zip(inside)
                    .filter(|(_, inside)| **inside)
                    .map(|(exact, _)| exact)
                    .sum(),
                near: decoy.near,
            })
            .collect(),
    })
}

fn median(mut values: Vec<f64>) -> Option<f64> {
    values.sort_by(f64::total_cmp);
    let half = values.len() / 2;
    match values.len() {
        0 => None,
        n if n % 2 == 1 => Some(values[half]),
        _ => Some((values[half - 1] + values[half]) / 2.0),
    }
}

/// The line through the detection's first and last aligned hits:
/// reference frame = `reference` + `slope` × (query frame − `first`), in
/// the ladder's frames.
#[derive(Clone, Copy, Debug)]
struct Line {
    reference: f64,
    slope: f64,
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
}

/// The query's pairs of one window, each at the reference frame the line
/// expects its anchor at, and the reference frames the line maps the
/// window's part of the span to.
struct WindowPairs {
    window: u32,
    pairs: Vec<Pair>,
    passage: (f64, f64),
}

/// The query analysed at the detection's speed and playback, and the
/// pairs the index forms (each anchor's first `FAN_OUT` targets) whose
/// anchor lies in the detection's span, by window: every window the span
/// touches. The rung's analysis runs on the whole query's grid, as the
/// ladder's search runs it, over the frames from the span's start to a
/// target zone past its end (`points_in` adds each peak's neighbourhood),
/// so the span's peaks are those of the whole query's analysis.
fn query_pairs(
    detection: &Detection,
    samples: &[f32],
    line: &Line,
    profile: &Profile,
) -> Vec<WindowPairs> {
    let speed = detection.speed;
    let rung = match detection.playback {
        Playback::Turntable => Rung::Turntable(speed),
        Playback::KeyLocked => Rung::KeyLocked(speed),
    };
    // Query frames to the rung's own STFT frames: its hop is the
    // profile's divided by the speed.
    let rung_frames = profile.hop as f64 / rung.hop(profile) as f64;
    let reach = MAX_DELTA_FRAMES / speed.0 + 1.0;
    let from = ((line.first - 1.0).max(0.0) * rung_frames) as usize;
    let to = ((line.last + reach) * rung_frames).ceil() as usize;
    let points: Vec<Point> = rung.points_in(Signal::Mono(samples), profile, from..to);
    // The rung's frames count reference time; the query's own frame divides
    // by the speed.
    let query_frame = |point: &Point| point.frame / speed.0;
    let window_frames = profile.frames(WINDOW_SECONDS);
    let window_of = |frame: f64| (frame / window_frames) as u32;
    let mut windows: BTreeMap<u32, Vec<Pair>> = (window_of(line.first)..=window_of(line.last))
        .map(|window| (window, Vec::new()))
        .collect();
    for pair in pairs::with_targets(&points, 0..FAN_OUT, |anchor| {
        let frame = query_frame(&points[anchor]);
        (line.first..=line.last).contains(&frame).then_some(frame)
    }) {
        if let Some(window) = windows.get_mut(&window_of(pair.frame)) {
            window.push(Pair {
                frame: line.reference_at(pair.frame),
                ..pair
            });
        }
    }
    windows
        .into_iter()
        .map(|(window, pairs)| {
            let first = (f64::from(window) * window_frames).max(line.first);
            let last = (f64::from(window + 1) * window_frames).min(line.last);
            WindowPairs {
                window,
                pairs,
                passage: (line.reference_at(first), line.reference_at(last)),
            }
        })
        .collect()
}

/// The exact count of each window and the near count over the windows of
/// `near_from`, with the reference moved `shift` frames.
struct Counted {
    exact: Vec<u32>,
    near: u32,
}

/// Each window placed by its own offset (`offset`), then its pairs
/// matched one to one with the record's, the windows in order and each
/// reference pair matched at most once over all of them. Near matches are
/// then looked for among the pairs left in the windows `near_from` marks:
/// a decoy's near count, like its exact count, leaves out the windows
/// whose moved passage leaves the recording.
fn counted(
    query: &[WindowPairs],
    record: &[Pair],
    by_hash: &HashMap<PairHash, Vec<usize>>,
    shift: f64,
    near_from: &[bool],
) -> Counted {
    let mut status = vec![Status::Unmatched; record.len()];
    let mut exact = Vec::with_capacity(query.len());
    let mut unmatched: Vec<Pair> = Vec::new();
    for (window, &near_from) in query.iter().zip(near_from) {
        let offset = offset(&window.pairs, record, by_hash, shift).unwrap_or(0.0);
        let placed: Vec<Pair> = window
            .pairs
            .iter()
            .map(|pair| Pair {
                frame: pair.frame + shift + offset,
                ..*pair
            })
            .collect();
        let left = pairs::take(&placed, by_hash, record, &mut status, MATCH_FRAMES);
        exact.push((placed.len() - left.len()) as u32);
        if near_from {
            unmatched.extend(left.into_iter().copied());
        }
    }
    let unmatched: Vec<&Pair> = unmatched.iter().collect();
    pairs::take_near(&unmatched, by_hash, record, &mut status, MATCH_FRAMES);
    Counted {
        exact,
        near: status.iter().filter(|&&s| s == Status::Near).count() as u32,
    }
}

/// A window's offset from the line moved `shift`: the mean of the densest
/// run of the deviations of its exact matches within `SEARCH_FRAMES`,
/// when the run holds enough of them (`densest_run`). The run counts raw
/// coincidences of hash and place, not one-to-one matches; only the count
/// at the chosen offset is one to one.
fn offset(
    window: &[Pair],
    record: &[Pair],
    by_hash: &HashMap<PairHash, Vec<usize>>,
    shift: f64,
) -> Option<f64> {
    let mut deviations = Vec::new();
    for pair in window {
        let expected = pair.frame + shift;
        for &at in by_hash.get(&pair.hash).into_iter().flatten() {
            let deviation = record[at].frame - expected;
            if deviation.abs() <= SEARCH_FRAMES {
                deviations.push(deviation);
            }
        }
    }
    densest_run(deviations)
}

#[cfg(test)]
mod tests {
    use std::f64::consts::PI;

    use gunfinger_core::confidence::{Evidence, Pass};
    use gunfinger_core::hash::pair_hash;
    use gunfinger_core::index::AssetId;
    use gunfinger_core::peaks::extract_peaks;
    use gunfinger_core::speed::SpeedRatio;

    use super::*;

    const RATE: f64 = 8000.0;

    /// Music-like audio as played at `speed` (pitch scaled too unless
    /// `key_locked`): every 100 ms of the native recording, three tones
    /// drawn from a fixed sequence.
    fn played(native_seconds: f64, speed: f64, key_locked: bool) -> Vec<f32> {
        let segment = 0.1;
        let mut state: u64 = 2107;
        let mut draw = || {
            state = state
                .wrapping_mul(6_364_136_223_846_793_005)
                .wrapping_add(1_442_695_040_888_963_407);
            200.0 + (state >> 33) as f64 % 2600.0
        };
        let segments: Vec<[f64; 3]> = (0..(native_seconds / segment) as usize)
            .map(|_| [draw(), draw(), draw()])
            .collect();
        let pitch = if key_locked { 1.0 } else { speed };
        let samples = (native_seconds / speed * RATE) as usize;
        let mut phases = [0.0f64; 3];
        (0..samples)
            .map(|n| {
                let native = n as f64 / RATE * speed;
                let tones = segments[((native / segment) as usize).min(segments.len() - 1)];
                let mut value = 0.0;
                for (phase, hz) in phases.iter_mut().zip(tones) {
                    *phase += 2.0 * PI * hz * pitch / RATE;
                    value += 0.2 * phase.sin();
                }
                value as f32
            })
            .collect()
    }

    /// A detection from query second `start` to `end` of a recording
    /// played at `speed` from its second `track_start`.
    fn detection(
        start: f64,
        end: f64,
        track_start: f64,
        speed: f64,
        playback: Playback,
    ) -> Detection {
        Detection {
            asset: AssetId(0),
            start_seconds: start,
            end_seconds: end,
            track_start_seconds: track_start,
            track_end_seconds: track_start + speed * (end - start),
            speed: SpeedRatio(speed),
            playback,
            evidence: Evidence {
                windows: 2,
                hits: 40,
                pass: Pass::Invariant,
                counted: None,
                overlapping: None,
            },
        }
    }

    fn reference_of(samples: &[f32]) -> Reference {
        Reference {
            peaks: extract_peaks(samples, &Profile::CURRENT),
            frames: Profile::CURRENT.frames(samples.len() as f64 / RATE),
        }
    }

    #[test]
    fn the_recording_counts_at_its_alignment_and_not_at_the_decoys() {
        let reference = reference_of(&played(40.0, 1.0, false));
        // The query is the recording from its 12th second.
        let recording = played(40.0, 1.0, false);
        let query = &recording[(12.0 * RATE) as usize..];

        let counted = count(
            &detection(1.0, 21.0, 13.0, 1.0, Playback::Turntable),
            query,
            &reference,
        )
        .unwrap();

        assert!(
            counted.exact * 10 >= counted.reference_pairs * 7,
            "{counted:?}"
        );
        assert_eq!(counted.windows.len(), 3);
        assert_eq!(
            counted
                .windows
                .iter()
                .map(|window| window.window)
                .collect::<Vec<_>>(),
            [0, 1, 2]
        );
        assert_eq!(
            counted
                .windows
                .iter()
                .map(|window| window.exact)
                .sum::<u32>(),
            counted.exact
        );
        assert_eq!(counted.decoys.len(), CHANCE_SHIFTS_SECONDS.len());
        for decoy in &counted.decoys {
            assert_eq!(decoy.windows, 3);
            assert!(decoy.exact * 20 < counted.exact, "{decoy:?}");
        }
        assert!(counted.windows.iter().all(|window| window.chance.is_some()));
    }

    #[test]
    fn a_play_past_the_ladder_counts_at_the_speed_the_invariant_engine_fitted() {
        let reference = reference_of(&played(40.0, 1.0, false));
        let native = count(
            &detection(1.0, 21.0, 1.0, 1.0, Playback::Turntable),
            &played(40.0, 1.0, false),
            &reference,
        )
        .unwrap();
        for (speed, playback) in [(1.25, Playback::Turntable), (0.82, Playback::KeyLocked)] {
            let query = played(40.0, speed, playback == Playback::KeyLocked);

            let counted = count(
                &detection(1.0, 21.0, speed, speed, playback),
                &query,
                &reference,
            )
            .unwrap();
            // The same query at the ladder's speed of 1.0 finds nothing.
            let unscaled = count(
                &detection(1.0, 21.0, speed, 1.0, playback),
                &query,
                &reference,
            )
            .unwrap();

            assert!(counted.exact * 4 >= native.exact, "{speed}: {counted:?}");
            assert!(unscaled.exact * 10 < counted.exact, "{speed}: {unscaled:?}");
        }
    }

    /// Pairs of hashes `hashes` with their anchors `step` frames apart from
    /// `first`.
    fn pairs_at(hashes: &[PairHash], first: f64, step: f64) -> Vec<Pair> {
        hashes
            .iter()
            .enumerate()
            .map(|(at, &hash)| Pair {
                hash,
                frame: first + step * at as f64,
                anchor: at,
                target: at,
            })
            .collect()
    }

    #[test]
    fn each_window_is_placed_by_its_own_offset_and_a_pair_counts_once() {
        let point = |frame: f64, bin: f32| Point { frame, bin };
        let hashes: Vec<PairHash> = (0..12)
            .map(|at| {
                pair_hash(
                    point(0.0, 100.0 + at as f32),
                    point(10.0 + f64::from(at), 150.0),
                )
            })
            .collect();
        let record = pairs_at(&hashes, 1000.0, 20.0);
        let by_hash = pairs::by_hash(&record);
        // The first window's pairs lie 6 frames before the record's, the
        // second's 9 frames after: within the search, beyond the match.
        let query = vec![
            WindowPairs {
                window: 0,
                pairs: pairs_at(&hashes[..6], 994.0, 20.0),
                passage: (994.0, 1120.0),
            },
            WindowPairs {
                window: 1,
                pairs: pairs_at(&hashes[6..], 1129.0, 20.0)
                    .into_iter()
                    .chain(pairs_at(&hashes[6..7], 1129.0, 0.0))
                    .collect(),
                passage: (1120.0, 1250.0),
            },
        ];

        let aligned = counted(&query, &record, &by_hash, 0.0, &[true, true]);
        let shifted = counted(&query, &record, &by_hash, 300.0, &[true, true]);

        // The repeated pair of the second window finds its reference pair
        // taken.
        assert_eq!(aligned.exact, [6, 6]);
        assert_eq!(shifted.exact, [0, 0]);
    }

    #[test]
    fn near_matches_are_counted_only_in_the_windows_inside_the_recording() {
        let point = |frame: f64, bin: f32| Point { frame, bin };
        // Anchors 4 bins apart, so that no record hash neighbours another.
        let hash = |at: usize, delta_frames: f64| {
            pair_hash(
                point(0.0, 30.0 + 4.0 * at as f32),
                point(delta_frames, 25.0 + 4.0 * at as f32),
            )
        };
        let record_hashes: Vec<PairHash> = (0..6).map(|at| hash(at, 12.0)).collect();
        let near_hashes: Vec<PairHash> = (0..3).map(|at| hash(at, 13.0)).collect();
        let record = pairs_at(&record_hashes, 1000.0, 20.0);
        let by_hash = pairs::by_hash(&record);
        // The first window holds only hashes one step from the record's,
        // the second the record's own.
        let query = vec![
            WindowPairs {
                window: 0,
                pairs: pairs_at(&near_hashes, 1000.0, 20.0),
                passage: (1000.0, 1060.0),
            },
            WindowPairs {
                window: 1,
                pairs: pairs_at(&record_hashes[3..], 1060.0, 20.0),
                passage: (1060.0, 1120.0),
            },
        ];

        let both = counted(&query, &record, &by_hash, 0.0, &[true, true]);
        let second = counted(&query, &record, &by_hash, 0.0, &[false, true]);

        assert_eq!((both.exact.as_slice(), both.near), ([0, 3].as_slice(), 3));
        assert_eq!(
            (second.exact.as_slice(), second.near),
            ([0, 3].as_slice(), 0)
        );
    }

    #[test]
    fn a_decoy_whose_passage_leaves_the_recording_is_not_counted_as_chance() {
        let recording = played(30.0, 1.0, false);
        let reference = reference_of(&recording);

        // The detection starts 2 s into the recording, so the decoys moved
        // back by 5.0 and 6.2 s fall before its start in the first window.
        let counted = count(
            &detection(0.5, 20.5, 2.0, 1.0, Playback::Turntable),
            &recording[(1.5 * RATE) as usize..],
            &reference,
        )
        .unwrap();

        let first = &counted.windows[0];
        assert_eq!(first.decoys[0], None);
        assert_eq!(first.decoys[1], None);
        assert!(first.decoys[2].is_some() && first.decoys[3].is_some());
        assert_eq!(counted.decoys[0].windows, 2);
        // A window with no pair at all is still reported.
        let empty = count(
            &detection(0.5, 20.5, 2.0, 1.0, Playback::Turntable),
            &vec![0.0; (25.0 * RATE) as usize],
            &reference,
        )
        .unwrap();
        assert_eq!(empty.windows.len(), 3);
        assert_eq!(empty.exact, 0);
    }
}
