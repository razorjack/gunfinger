//! A search of the invariant engine limited to stretches of each query,
//! and what each search reads (brief 113).
//!
//! With `--stretches PATH`, every invariant search looks up only the
//! fingerprints whose anchor lies in a window of query time that the
//! query's stretches reach. The event points and fingerprints are still
//! those of the whole query, and the windows are the query's own grid of
//! `WINDOW_SECONDS`, so a searched window's hits and lines are exactly the
//! full search's lines of that window. Between two searched windows, a run
//! of at most `MAX_GAP_WINDOWS` windows is searched as well: the chains
//! link lines that far apart (`search::chains`), so with the run searched
//! no chain links lines across windows the search leaves out.
//!
//! With `--search-work PATH`, every invariant search writes one JSON line
//! of what it read: its windows, the audio seconds they hold, its
//! fingerprints, the postings its lookups read, and the measured seconds
//! of its analysis and of its search.
//!
//! A query is named by the label that `chain_windows::labelled` sets
//! around its search (the audio file the command searches). A query that
//! the stretches file does not name is searched with no fingerprints, and
//! the command then fails, naming it (`finish`), so that a mistyped path
//! never passes for a full search.

use std::borrow::Cow;
use std::collections::{BTreeMap, BTreeSet};
use std::fs::File;
use std::io::Write;
use std::path::Path;
use std::sync::{Mutex, OnceLock};
use std::time::Instant;

use gunfinger_core::invariant::{self, ChainWindow, Fingerprint, Index, Profile};
use gunfinger_core::search::{Detection, WINDOW_SECONDS};
use serde::{Deserialize, Serialize};

/// The most windows without a line between two lines of one chain
/// (`search::chains`'s `MAX_GAP_WINDOWS`, which the core keeps private).
const MAX_GAP_WINDOWS: u32 = 2;

static STRETCHES: OnceLock<Stretches> = OnceLock::new();
/// The labels of searches the stretches file does not name.
static UNNAMED: Mutex<BTreeSet<String>> = Mutex::new(BTreeSet::new());
static WORK: OnceLock<Mutex<Sink>> = OnceLock::new();

/// The stretches of each query, by its label.
#[derive(Debug, PartialEq)]
pub struct Stretches {
    spans: BTreeMap<String, Vec<(f64, f64)>>,
}

/// The file `--stretches` reads: each query's spans of query time, in
/// seconds.
#[derive(Deserialize)]
struct StretchesFile {
    queries: Vec<QueryStretches>,
}

#[derive(Deserialize)]
struct QueryStretches {
    query: String,
    spans: Vec<(f64, f64)>,
}

impl Stretches {
    /// Parses a stretches file, refusing a query named twice and a span
    /// that is not a stretch of query time (`0 <= start < end`).
    fn parse(text: &str) -> Result<Stretches, String> {
        let file: StretchesFile = serde_json::from_str(text).map_err(|error| error.to_string())?;
        let mut spans = BTreeMap::new();
        for query in file.queries {
            if let Some(&(start, end)) = query.spans.iter().find(|&&(start, end)| {
                !(start.is_finite() && end.is_finite() && 0.0 <= start && start < end)
            }) {
                return Err(format!(
                    "{}: the span ({start}, {end}) is not a stretch of query time",
                    query.query
                ));
            }
            if spans.insert(query.query.clone(), query.spans).is_some() {
                return Err(format!("{} is named twice", query.query));
            }
        }
        Ok(Stretches { spans })
    }
}

/// The windows of a query of `query_seconds` that `spans` select: every
/// window that shares time with a span within the query, and every run of
/// at most `MAX_GAP_WINDOWS` windows between two of those. A span is cut
/// to the query first, so that a span past its end never makes the
/// windows before it a gap to fill.
fn windows_of(spans: &[(f64, f64)], query_seconds: f64) -> BTreeSet<u32> {
    let mut chosen = BTreeSet::new();
    for &(start, end) in spans {
        let end = end.min(query_seconds);
        if end <= start {
            continue;
        }
        // Window `w` holds [w, w + 1) windows of time; it shares time with
        // the span when `w < end / WINDOW_SECONDS` and
        // `start / WINDOW_SECONDS < w + 1`. An end so small that the
        // division gives 0 still lies in window 0.
        let first = (start / WINDOW_SECONDS).floor() as u32;
        let last = ((end / WINDOW_SECONDS).ceil() as u32).max(1) - 1;
        chosen.extend(first..=last);
    }
    let gaps: Vec<u32> = chosen
        .iter()
        .zip(chosen.iter().skip(1))
        .filter(|&(&earlier, &later)| later - earlier - 1 <= MAX_GAP_WINDOWS)
        .flat_map(|(&earlier, &later)| earlier + 1..later)
        .collect();
    chosen.extend(gaps);
    chosen
}

/// The window of query time that holds `fingerprint`'s anchor, as the
/// core's search groups fingerprints (`invariant::search_traced`).
fn window_of(fingerprint: &Fingerprint, profile: &Profile) -> u32 {
    (f64::from(fingerprint.step) / profile.steps(WINDOW_SECONDS)) as u32
}

/// The fingerprints whose anchor lies in one of `windows`, in their order.
fn within(
    fingerprints: &[Fingerprint],
    windows: &BTreeSet<u32>,
    profile: &Profile,
) -> Vec<Fingerprint> {
    fingerprints
        .iter()
        .filter(|fingerprint| windows.contains(&window_of(fingerprint, profile)))
        .copied()
        .collect()
}

/// The seconds of a query of `query_seconds` that `windows` hold.
fn audio_seconds(windows: &BTreeSet<u32>, query_seconds: f64) -> f64 {
    windows
        .iter()
        .map(|&window| {
            let start = f64::from(window) * WINDOW_SECONDS;
            (query_seconds.min(start + WINDOW_SECONDS) - start).max(0.0)
        })
        // A float sum of nothing is -0.0, which the work lines would print.
        .fold(0.0, |total, seconds| total + seconds)
}

/// The distinct windows `fingerprints` lie in.
fn windows_holding(fingerprints: &[Fingerprint], profile: &Profile) -> usize {
    fingerprints
        .iter()
        .map(|fingerprint| window_of(fingerprint, profile))
        .collect::<BTreeSet<u32>>()
        .len()
}

/// The postings the near-exact lookups of `fingerprints` read, leaving out
/// the buckets `options` sets aside, as the search does.
fn postings_read(index: &Index, fingerprints: &[Fingerprint], options: &invariant::Options) -> u64 {
    fingerprints
        .iter()
        .filter(|fingerprint| {
            options
                .bucket_limit
                .is_none_or(|limit| index.bucket_size(fingerprint.hash) <= limit)
        })
        .map(|fingerprint| index.near(fingerprint.hash).len() as u64)
        .sum()
}

/// Starts limiting every invariant search to the stretches the file at
/// `path` gives its query.
/// Whether `--stretches` or `--search-work` changes the search.
pub fn in_use() -> bool {
    STRETCHES.get().is_some() || WORK.get().is_some()
}

pub fn open_stretches(path: &Path) -> Result<(), String> {
    let text = std::fs::read_to_string(path)
        .map_err(|error| format!("--stretches {}: {error}", path.display()))?;
    let stretches = Stretches::parse(&text)
        .map_err(|error| format!("--stretches {}: {error}", path.display()))?;
    STRETCHES
        .set(stretches)
        .map_err(|_| String::from("--stretches is open already"))
}

/// Starts writing every invariant search's work to `path`, a new file: an
/// existing one, which may be a report or an input, is refused.
pub fn open_work(path: &Path) -> Result<(), String> {
    let file = File::options()
        .write(true)
        .create_new(true)
        .open(path)
        .map_err(|error| format!("--search-work {}: {error}", path.display()))?;
    WORK.set(Mutex::new(Sink { file, failed: None }))
        .map_err(|_| String::from("--search-work is open already"))
}

/// Fails when a search's query had no stretches, or when a line of work
/// could not be written.
pub fn finish() -> Result<(), String> {
    let unnamed = lock(&UNNAMED);
    if let Some(first) = unnamed.first() {
        return Err(format!(
            "--stretches names no stretches for {first} ({} queries in all), which were searched with no fingerprints: this run's reports are incomplete",
            unnamed.len()
        ));
    }
    match WORK.get().and_then(|sink| lock(sink).failed.clone()) {
        Some(error) => Err(format!("--search-work: {error}")),
        None => Ok(()),
    }
}

/// A lock whose holder panicked still holds whole entries.
fn lock<T>(mutex: &Mutex<T>) -> std::sync::MutexGuard<'_, T> {
    mutex
        .lock()
        .unwrap_or_else(std::sync::PoisonError::into_inner)
}

/// The file of work lines, and the first write that failed, after which
/// nothing more is written and the command fails (`finish`).
struct Sink {
    file: File,
    failed: Option<String>,
}

/// What a caller knows of a query before its search.
#[derive(Clone, Copy)]
pub struct Query {
    /// The query's length.
    pub seconds: f64,
    /// The measured seconds of its event points and fingerprints.
    pub analysis_seconds: f64,
}

/// One search's work, as `--search-work` writes it.
#[derive(Serialize)]
struct Work {
    label: Option<String>,
    query_seconds: f64,
    /// The windows holding any fingerprint, and of those the searched ones.
    windows: usize,
    windows_searched: usize,
    /// The seconds of the query the searched windows hold.
    audio_seconds_searched: f64,
    fingerprints: usize,
    /// The fingerprints of the searched windows, with those whose bucket a
    /// limit sets aside (version 1 sets none aside).
    fingerprints_searched: usize,
    postings_read: u64,
    analysis_seconds: f64,
    search_seconds: f64,
}

/// `invariant::search_traced` over the fingerprints of the windows the
/// labelled query's stretches select, or over all of them without
/// `--stretches`, with its work written under `--search-work`. Without
/// either option, the same search.
pub fn search_traced(
    index: &Index,
    fingerprints: &[Fingerprint],
    profile: &Profile,
    options: &invariant::Options,
    jobs: usize,
    query: Query,
) -> Vec<(Detection, Vec<ChainWindow>)> {
    if STRETCHES.get().is_none() && WORK.get().is_none() {
        return invariant::search_traced(index, fingerprints, profile, options, jobs);
    }
    let label = crate::chain_windows::label();
    let chosen = STRETCHES
        .get()
        .map(|stretches| chosen_windows(stretches, label.as_deref(), query.seconds));
    let searched: Cow<[Fingerprint]> = match &chosen {
        Some(windows) => Cow::Owned(within(fingerprints, windows, profile)),
        None => Cow::Borrowed(fingerprints),
    };
    let started = Instant::now();
    let traced = invariant::search_traced(index, &searched, profile, options, jobs);
    let search_seconds = started.elapsed().as_secs_f64();
    if let Some(sink) = WORK.get() {
        let work = Work {
            windows: windows_holding(fingerprints, profile),
            windows_searched: windows_holding(&searched, profile),
            audio_seconds_searched: chosen.as_ref().map_or(query.seconds, |windows| {
                audio_seconds(windows, query.seconds)
            }),
            fingerprints: fingerprints.len(),
            fingerprints_searched: searched.len(),
            postings_read: postings_read(index, &searched, options),
            label,
            query_seconds: query.seconds,
            analysis_seconds: query.analysis_seconds,
            search_seconds,
        };
        write_line(sink, &work);
    }
    traced
}

/// The windows `stretches` select for the query `label`; none, recorded
/// for `finish`, when it names no such query.
fn chosen_windows(stretches: &Stretches, label: Option<&str>, query_seconds: f64) -> BTreeSet<u32> {
    match label.and_then(|label| stretches.spans.get(label)) {
        Some(spans) => windows_of(spans, query_seconds),
        None => {
            lock(&UNNAMED).insert(label.unwrap_or("a search without a label").to_owned());
            BTreeSet::new()
        }
    }
}

fn write_line(sink: &Mutex<Sink>, work: &Work) {
    let mut sink = lock(sink);
    if sink.failed.is_some() {
        return;
    }
    let written = serde_json::to_string(work)
        .map_err(|error| error.to_string())
        .and_then(|mut text| {
            text.push('\n');
            sink.file
                .write_all(text.as_bytes())
                .map_err(|error| error.to_string())
        });
    sink.failed = written.err();
}

#[cfg(test)]
mod tests {
    use gunfinger_core::library::{Asset, Timestamp};
    use gunfinger_core::peaks::Peak;
    use gunfinger_core::store::{PeakRecord, RecordHeader};

    use super::*;
    use crate::rng::Rng;

    fn windows(list: &[u32]) -> BTreeSet<u32> {
        list.iter().copied().collect()
    }

    #[test]
    fn a_span_selects_every_window_it_shares_time_with_and_no_other() {
        assert_eq!(windows_of(&[(12.0, 25.0)], 100.0), windows(&[1, 2]));
        assert_eq!(windows_of(&[(0.0, 10.0)], 100.0), windows(&[0]));
        assert_eq!(windows_of(&[(10.0, 20.0)], 100.0), windows(&[1]));
        assert_eq!(windows_of(&[(9.5, 10.5)], 100.0), windows(&[0, 1]));
    }

    #[test]
    fn windows_reached_by_two_spans_are_selected_once() {
        assert_eq!(
            windows_of(&[(0.0, 25.0), (15.0, 35.0)], 100.0),
            windows(&[0, 1, 2, 3])
        );
    }

    #[test]
    fn runs_of_two_windows_between_selected_ones_are_searched_and_longer_runs_are_not() {
        // Windows 0 and 3: the chains could link them across 1 and 2.
        assert_eq!(
            windows_of(&[(0.0, 5.0), (31.0, 35.0)], 100.0),
            windows(&[0, 1, 2, 3])
        );
        // Windows 0 and 4: three windows apart, no chain links them.
        assert_eq!(
            windows_of(&[(0.0, 5.0), (41.0, 45.0)], 100.0),
            windows(&[0, 4])
        );
    }

    #[test]
    fn a_span_is_cut_to_the_query_before_any_gap_is_filled() {
        // Past a 30 s query's end, window 3 would make 1 and 2 a gap.
        assert_eq!(windows_of(&[(0.0, 1.0), (31.0, 32.0)], 30.0), windows(&[0]));
        assert_eq!(windows_of(&[(25.0, 40.0)], 30.0), windows(&[2]));
        assert_eq!(windows_of(&[(0.0, 2e-323)], 30.0), windows(&[0]));
    }

    #[test]
    fn the_audio_of_the_searched_windows_ends_with_the_query() {
        assert_eq!(audio_seconds(&windows(&[0, 1, 2]), 25.0), 25.0);
        assert_eq!(audio_seconds(&windows(&[2, 7]), 25.0), 5.0);
        assert_eq!(audio_seconds(&windows(&[0, 1]), 100.0), 20.0);
        assert!(audio_seconds(&windows(&[]), 100.0).is_sign_positive());
    }

    #[test]
    fn a_stretches_file_names_each_query_once_with_stretches_of_query_time() {
        let parsed = Stretches::parse(
            r#"{"queries": [{"query": "m/a.mp3", "spans": [[0.0, 12.0]]},
                            {"query": "m/b.mp3", "spans": []}]}"#,
        )
        .unwrap();
        assert_eq!(parsed.spans["m/a.mp3"], [(0.0, 12.0)]);
        assert_eq!(parsed.spans["m/b.mp3"], []);

        let twice = r#"{"queries": [{"query": "a", "spans": []}, {"query": "a", "spans": []}]}"#;
        assert!(Stretches::parse(twice).is_err());
        for span in ["[5.0, 5.0]", "[-1.0, 5.0]", "[8.0, 2.0]"] {
            let text = format!(r#"{{"queries": [{{"query": "a", "spans": [{span}]}}]}}"#);
            assert!(Stretches::parse(&text).is_err(), "{span}");
        }
    }

    #[test]
    fn a_query_without_stretches_is_searched_with_nothing_and_remembered() {
        let stretches = Stretches::parse(r#"{"queries": []}"#).unwrap();

        let chosen = chosen_windows(&stretches, Some("missing-query.mp3"), 60.0);

        assert!(chosen.is_empty());
        assert!(lock(&UNNAMED).contains("missing-query.mp3"));
        lock(&UNNAMED).remove("missing-query.mp3");
    }

    /// Event points of a minute of made-up audio: about 40 a second, at
    /// random bins.
    fn events(profile: &Profile, seed: u64) -> Vec<Peak> {
        let mut rng = Rng::new(seed);
        let steps = profile.steps(60.0) as usize;
        let mut events = Vec::new();
        for step in 0..steps {
            if rng.unit() < 40.0 / profile.steps_per_second() {
                events.push(Peak {
                    frame: step as f64,
                    bin: rng.below(profile.bins) as f32,
                    magnitude: 40.0 + 20.0 * rng.unit() as f32,
                });
            }
        }
        events.sort_by(|a, b| a.frame.total_cmp(&b.frame).then(a.bin.total_cmp(&b.bin)));
        events
    }

    fn index_of(events: Vec<Peak>, profile: &Profile) -> Index {
        let record = PeakRecord {
            header: RecordHeader {
                profile: profile.id(),
                source: Asset {
                    path: String::from("a.mp3"),
                    size: 0,
                    modified: Timestamp {
                        seconds: 0,
                        nanos: 0,
                    },
                },
                duration_seconds: 60.0,
            },
            peaks: events,
        };
        Index::build(&[record], profile).unwrap()
    }

    /// Each chain's windows with the hits its line holds in each.
    fn lines_of(traced: &[(Detection, Vec<ChainWindow>)]) -> Vec<Vec<(u32, u32)>> {
        traced
            .iter()
            .map(|(_, windows)| {
                windows
                    .iter()
                    .map(|window| (window.window, window.hits))
                    .collect()
            })
            .collect()
    }

    #[test]
    fn a_restricted_search_finds_the_full_searchs_lines_in_the_windows_it_searches() {
        let profile = Profile::VERSION_1;
        let options = invariant::Options::default();
        let events = events(&profile, 113);
        let fingerprints = invariant::fingerprints(&events, &profile);
        let index = index_of(events, &profile);
        let full = invariant::search_traced(&index, &fingerprints, &profile, &options, 1);
        let full_lines = lines_of(&full);
        assert_eq!(full_lines.len(), 1);
        assert_eq!(
            full_lines[0].len(),
            6,
            "one line in each of the minute's windows"
        );

        let everything = within(&fingerprints, &windows_of(&[(0.0, 60.0)], 100.0), &profile);
        let first_half = within(&fingerprints, &windows_of(&[(0.0, 30.0)], 100.0), &profile);

        let all = invariant::search_traced(&index, &everything, &profile, &options, 1);
        let half = invariant::search_traced(&index, &first_half, &profile, &options, 1);
        assert_eq!(all, full);
        assert_eq!(lines_of(&half), vec![full_lines[0][..3].to_vec()]);
    }
}
