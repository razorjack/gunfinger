//! Pieces of real mixes searched one at a time at the collection's scale
//! (brief 130): each mix of a plan is decoded once, every piece is cut
//! from those samples, and each piece is searched as a query of its own
//! by one engine. Both engines therefore search the same samples; each
//! piece's digest in the report lets the scorer check that.

use std::collections::BTreeSet;
use std::path::{Path, PathBuf};
use std::time::Instant;

use gunfinger_core::decode::{Excerpt, decode};
use gunfinger_core::index::saved;
use gunfinger_core::indexing::load_records;
use gunfinger_core::invariant::{self, FrontEnd};
use gunfinger_core::parallel::map_in_order;
use gunfinger_core::profile::Profile as LadderProfile;
use gunfinger_core::search::Detection;
use serde::{Deserialize, Serialize};

use crate::harness::Harness;
use crate::invariant::scale;
use crate::invariant::{self as engine, PROFILE, variant};
use crate::library_map::LibraryMap;
use crate::nas_panel::PanelDetection;
use crate::padding::{OtherLibrary, Padding, Replay};

/// The plan of pieces, as `scripts/analysis/mix_pieces.py plan` writes it.
#[derive(Deserialize)]
pub struct Plan {
    pub name: String,
    pub mixes: Vec<PlanMix>,
}

#[derive(Deserialize)]
pub struct PlanMix {
    pub set: String,
    /// The mix's audio file.
    pub audio: PathBuf,
    pub pieces: Vec<PlanPiece>,
}

#[derive(Deserialize)]
pub struct PlanPiece {
    pub id: String,
    /// Mix time of the piece's first sample, in seconds.
    pub start: f64,
    pub seconds: f64,
}

/// The decoded mixes and the sample ranges of their pieces.
pub struct Cut {
    mixes: Vec<Vec<f32>>,
    pub audio: Vec<MixAudio>,
    pieces: Vec<Clip>,
}

#[derive(Serialize)]
pub struct MixAudio {
    pub set: String,
    pub audio: String,
    pub sample_rate: u32,
    pub seconds: f64,
    /// SHA-256 of the decoded samples (32-bit floats, little-endian).
    pub samples_sha256: String,
}

struct Clip {
    mix: usize,
    set: String,
    id: String,
    start: f64,
    seconds: f64,
    from: usize,
    to: usize,
}

#[derive(Serialize)]
pub struct PiecesReport {
    pub plan: String,
    pub plan_sha256: String,
    /// `invariant` or `ladder`.
    pub engine: &'static str,
    pub configuration: String,
    pub rule: String,
    pub indexed_assets: usize,
    pub index_build_seconds: f64,
    /// The collection's indexed files without an invariant record.
    pub missing: Vec<String>,
    pub audio: Vec<MixAudio>,
    pub mean_search_seconds: f64,
    pub pieces: Vec<PieceResult>,
}

#[derive(Serialize)]
pub struct PieceResult {
    pub set: String,
    pub id: String,
    pub start: f64,
    pub seconds: f64,
    /// SHA-256 of the piece's samples as searched.
    pub samples_sha256: String,
    /// The piece's analysis and search, decoding left out.
    pub search_seconds: f64,
    /// Every detection, strongest first, as the search returns them.
    pub detections: Vec<PieceDetection>,
}

#[derive(Serialize)]
pub struct PieceDetection {
    #[serde(flatten)]
    pub detection: PanelDetection,
    /// Piece time of the first and last aligned hits, in seconds.
    pub query_start_seconds: f64,
    pub query_end_seconds: f64,
    /// File time of the same hits, in seconds.
    pub file_start_seconds: f64,
    pub file_end_seconds: f64,
}

impl PieceDetection {
    fn of(asset: &str, detection: &Detection) -> PieceDetection {
        PieceDetection {
            detection: PanelDetection::of(asset, detection),
            query_start_seconds: detection.start_seconds,
            query_end_seconds: detection.end_seconds,
            file_start_seconds: detection.track_start_seconds,
            file_end_seconds: detection.track_end_seconds,
        }
    }
}

impl Plan {
    pub fn load(path: &Path) -> Result<Plan, String> {
        let text = std::fs::read_to_string(path)
            .map_err(|error| format!("cannot read {}: {error}", path.display()))?;
        let plan: Plan =
            serde_json::from_str(&text).map_err(|error| format!("{}: {error}", path.display()))?;
        // The name names the report file.
        if plan.name.is_empty() || plan.name.starts_with('.') || plan.name.contains(['/', '\\']) {
            return Err(format!(
                "{}: the plan's name must be one file name component",
                path.display()
            ));
        }
        let mut ids = BTreeSet::new();
        for mix in &plan.mixes {
            for piece in &mix.pieces {
                if !ids.insert(piece.id.as_str()) {
                    return Err(format!(
                        "{}: piece {} is listed twice",
                        path.display(),
                        piece.id
                    ));
                }
                if !(piece.start >= 0.0 && piece.seconds > 0.0) {
                    return Err(format!(
                        "{}: piece {} needs a start of 0 or more and a length above 0",
                        path.display(),
                        piece.id
                    ));
                }
            }
        }
        Ok(plan)
    }

    /// Decodes each mix once at the engines' common sample rate and cuts
    /// the pieces from it; a piece that runs past its mix's end is refused.
    pub fn cut(&self, jobs: usize) -> Result<Cut, String> {
        let rate = PROFILE.sample_rate;
        if LadderProfile::CURRENT.sample_rate != rate {
            return Err(format!(
                "the ladder decodes at {} Hz and the invariant engine at {rate} Hz; the pieces need one rate",
                LadderProfile::CURRENT.sample_rate
            ));
        }
        let decoded: Vec<Result<Vec<f32>, String>> = map_in_order(&self.mixes, jobs, |mix| {
            decode(&mix.audio, rate, Excerpt::default())
                .map(|audio| audio.samples)
                .map_err(|error| format!("{}: {error}", mix.audio.display()))
        });
        let mixes = decoded.into_iter().collect::<Result<Vec<_>, _>>()?;
        let mut audio = Vec::new();
        let mut pieces = Vec::new();
        for (number, (mix, samples)) in self.mixes.iter().zip(&mixes).enumerate() {
            audio.push(MixAudio {
                set: mix.set.clone(),
                audio: mix.audio.display().to_string(),
                sample_rate: rate,
                seconds: samples.len() as f64 / f64::from(rate),
                samples_sha256: crate::digest::of_bytes(&bytes_of(samples)),
            });
            for piece in &mix.pieces {
                let from = (piece.start * f64::from(rate)).round() as usize;
                let to = from + (piece.seconds * f64::from(rate)).round() as usize;
                if to > samples.len() {
                    return Err(format!(
                        "piece {} ends at {:.2} s, past the end of {} ({:.2} s)",
                        piece.id,
                        piece.start + piece.seconds,
                        mix.audio.display(),
                        samples.len() as f64 / f64::from(rate)
                    ));
                }
                pieces.push(Clip {
                    mix: number,
                    set: mix.set.clone(),
                    id: piece.id.clone(),
                    start: piece.start,
                    seconds: piece.seconds,
                    from,
                    to,
                });
            }
        }
        Ok(Cut {
            mixes,
            audio,
            pieces,
        })
    }
}

impl Cut {
    pub fn len(&self) -> usize {
        self.pieces.len()
    }

    /// Searches every piece with `search`, on `jobs` threads, one piece
    /// per thread; returns the results in the plan's order and the mean
    /// search seconds.
    fn searched(
        &self,
        jobs: usize,
        search: impl Fn(&Clip, &[f32]) -> Vec<PieceDetection> + Sync,
    ) -> (Vec<PieceResult>, f64) {
        let results: Vec<PieceResult> = map_in_order(&self.pieces, jobs, |clip| {
            let samples = &self.mixes[clip.mix][clip.from..clip.to];
            let started = Instant::now();
            let detections = search(clip, samples);
            PieceResult {
                set: clip.set.clone(),
                id: clip.id.clone(),
                start: clip.start,
                seconds: clip.seconds,
                samples_sha256: crate::digest::of_bytes(&bytes_of(samples)),
                search_seconds: started.elapsed().as_secs_f64(),
                detections,
            }
        });
        let mean = match results.len() {
            0 => 0.0,
            count => {
                results
                    .iter()
                    .map(|piece| piece.search_seconds)
                    .sum::<f64>()
                    / count as f64
            }
        };
        (results, mean)
    }
}

fn bytes_of(samples: &[f32]) -> Vec<u8> {
    samples
        .iter()
        .flat_map(|sample| sample.to_le_bytes())
        .collect()
}

/// The pieces searched by the invariant engine on `built`, the whole
/// index, each piece's chains written to `--chain-windows`'s lines under
/// `<set>/<piece id>`.
pub fn on_invariant(
    cut: &Cut,
    built: &scale::Built,
    search: &invariant::Options,
    jobs: usize,
) -> (Vec<PieceResult>, f64) {
    let index = &built.index;
    let profile = variant::profile();
    let front_end = FrontEnd::new(profile);
    cut.searched(jobs, |clip, samples| {
        let label = Path::new(&clip.set).join(&clip.id);
        let detections = crate::chain_windows::labelled(&label, || {
            let events = front_end.events(samples, 1);
            let fingerprints = invariant::fingerprints(&events, &profile);
            crate::chain_windows::record(
                index.assets(),
                profile.hash.quota,
                invariant::search_traced(index, &fingerprints, &profile, search, 1),
            )
        });
        detections
            .iter()
            .map(|detection| PieceDetection::of(&index.asset(detection.asset).path, detection))
            .collect()
    })
}

/// What the ladder's search of the pieces returns beside the pieces.
pub struct LadderRun {
    pub pieces: Vec<PieceResult>,
    pub mean_search_seconds: f64,
    pub indexed_assets: usize,
    pub index_build_seconds: f64,
    pub configuration: String,
}

/// The pieces searched by the ladder's matcher on its saved index of the
/// corpus and the collection, read as it is (`Replay`, brief 88) with no
/// file left out; no store or index is written.
pub fn on_ladder(
    harness: &Harness,
    ladder_peaks_dir: &Path,
    collection_name: &str,
    cut: &Cut,
    saved: &Path,
    jobs: usize,
) -> Result<LadderRun, String> {
    let work = &harness.paths.work;
    let map = LibraryMap::load(&scale::reports_of(work, collection_name).join("library-map.json"))?;
    let other =
        OtherLibrary::from_store(engine::existing_store(ladder_peaks_dir)?, &map.stood_for())?;
    let profile = LadderProfile::CURRENT;
    let library = harness.library()?;
    let (records, _) = load_records(
        &library,
        &engine::existing_store(&harness.paths.peaks_dir)?,
        &profile,
        &BTreeSet::new(),
    );
    let provenance = saved::provenance(saved)
        .map_err(|error| format!("cannot read {}: {error}", saved.display()))?;
    let expected: Vec<gunfinger_core::library::Asset> = records
        .iter()
        .map(|record| record.header.source.clone())
        .chain(other.prefixed_assets())
        .collect();
    if provenance.profile != profile.id()
        || provenance.hash_design != gunfinger_core::hash::design()
        || provenance.sources != expected
    {
        return Err(format!(
            "{} is not the index of today's corpus records and the collection's files under the current profile and hash",
            saved.display()
        ));
    }
    let padding = Padding {
        other: Some(other),
        replay: Some(Replay {
            index: Some(saved.to_owned()),
            left_out: BTreeSet::new(),
        }),
        ..Padding::default()
    };
    let started = Instant::now();
    let matching = &harness.search.matching;
    let index = matching.index(padding.index(&records, &profile, &BTreeSet::new())?);
    let index_build_seconds = started.elapsed().as_secs_f64();
    drop(records);
    let rungs = harness.rungs();
    let (pieces, mean_search_seconds) = cut.searched(jobs, |clip, samples| {
        let first = matching.search(&index, samples, &profile, &rungs, 1);
        crate::ladder_grid::record(matching, &index, samples, &profile, &rungs, &clip.id, first)
            .iter()
            .map(|detection| PieceDetection::of(&index.asset(detection.asset).path, detection))
            .collect()
    });
    Ok(LadderRun {
        pieces,
        mean_search_seconds,
        indexed_assets: index.assets().len(),
        index_build_seconds,
        configuration: matching.name().unwrap_or_else(|| String::from("default")),
    })
}
