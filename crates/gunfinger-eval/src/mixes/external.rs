//! Mixes made elsewhere, with their truth (brief 97): audio the harness
//! did not render, such as a public dataset's generated mixes, searched
//! with an index of every library file and scored as generated mixes are
//! (`mixes::score`). The truth file names each mix's audio and gives its
//! plays as a `PlannedMix`; `scripts/analysis/unmixdb_truth.py` writes one from
//! UnmixDB's labels.

use std::collections::BTreeSet;
use std::path::{Path, PathBuf};

use gunfinger_core::confidence::Confidence;
use gunfinger_core::indexing::load_records;
use gunfinger_core::library::Library;
use gunfinger_core::parallel::map_in_order;
use gunfinger_core::speed::Rung;
use gunfinger_core::store::PeakStore;
use serde::{Deserialize, Serialize};

use super::{MixResult, PlannedMix, Searcher, search_rendered};
use crate::clusters::Clusters;
use crate::files::read_json;
use crate::invariant::in_place::{Records, searched_with};
use crate::invariant::variant::{Made, Panel};
use crate::matching::Matching;
use crate::padding::Padding;
use crate::scoring::Level;
use crate::titles::SameTitles;

/// The truth file: each mix's audio and plays.
#[derive(Deserialize)]
pub struct Truth {
    pub mixes: Vec<GivenMix>,
}

#[derive(Deserialize)]
pub struct GivenMix {
    pub audio: PathBuf,
    pub mix: PlannedMix,
}

#[derive(Serialize, Deserialize)]
pub struct ExternalMixesReport {
    /// The truth file's name.
    pub truth: String,
    pub ladder: String,
    /// Under `--engine invariant`, how the report was made
    /// (`variant::Made`, brief 112).
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub invariant: Option<Made>,
    pub indexed_assets: usize,
    pub mixes: Vec<MixResult>,
}

pub struct Options<'a> {
    /// The files credited to another recording's title (ADR 0022).
    pub same_titles: &'a SameTitles,
    pub ladder_name: &'a str,
    pub ladder: &'a [Rung],
    pub matching: &'a Matching,
    /// The index as `scan` builds it: no padding is given to this command.
    pub padding: &'a Padding,
    /// Under `--engine invariant`, the invariant engine's records: it
    /// searches in place of the ladder (`invariant::in_place`).
    pub invariant: Option<&'a Records>,
    pub jobs: usize,
}

/// Searches every mix of the truth file with the index of the whole
/// library, one mix per worker, and scores each against its truth.
pub fn run(
    library: &Library,
    store: &PeakStore,
    clusters: &Clusters,
    truth_file: &Path,
    options: &Options,
) -> Result<ExternalMixesReport, String> {
    let truth: Truth = read_json(truth_file)?;
    let profile = options.matching.profile();
    let (records, problems) = load_records(library, store, &profile, &BTreeSet::new());
    if let Some(problem) = problems.first() {
        return Err(format!(
            "every library file needs a current peak record, so that the index is the whole library ({problem}; {} in all); run `gunfinger index` on the library",
            problems.len()
        ));
    }
    let index = options.matching.index(options.padding.index(
        &records,
        &profile,
        &BTreeSet::new(),
    )?);
    drop(records);
    if index.assets().len() != library.assets.len() {
        return Err(format!(
            "the index holds {} of the library's {} files; this command searches the whole library, so give it no option that leaves files out",
            index.assets().len(),
            library.assets.len()
        ));
    }
    let indexed: BTreeSet<&str> = index
        .assets()
        .iter()
        .map(|asset| asset.path.as_str())
        .collect();
    let unindexed: BTreeSet<&str> = truth
        .mixes
        .iter()
        .flat_map(|given| &given.mix.plays)
        .map(|play| play.asset.as_str())
        .filter(|asset| !indexed.contains(asset))
        .collect();
    if let Some(first) = unindexed.first() {
        return Err(format!(
            "the truth names files the library lacks (`{first}`, {} in all): every play must be of an indexed file, or it could never be found",
            unindexed.len()
        ));
    }
    let in_place = options
        .invariant
        .map(|records| records.in_place(&index))
        .transpose()?;
    let invariant = match options.invariant {
        Some(_) => Some(Made::of_run(
            "the truth file's mixes as recorded",
            Panel::file(truth_file)?,
        )),
        None => None,
    };
    let searcher = Searcher {
        index: &index,
        ladder: options.ladder,
        matching: options.matching,
        in_place: in_place.as_ref(),
        verifier: None,
        fault: None,
    };
    let mixes = map_in_order(&truth.mixes, options.jobs, |given| {
        search_rendered(
            &given.mix,
            &given.audio,
            clusters,
            options.same_titles,
            &searcher,
        )
    })
    .into_iter()
    .collect::<Result<_, _>>()?;
    Ok(ExternalMixesReport {
        truth: truth_file
            .file_name()
            .map(|name| name.to_string_lossy().into_owned())
            .unwrap_or_default(),
        ladder: options.ladder_name.to_owned(),
        invariant,
        indexed_assets: index.assets().len(),
        mixes,
    })
}

pub fn print_summary(report: &ExternalMixesReport) {
    let plays = report.mixes.iter().flat_map(|mix| &mix.score.plays);
    let at = |level: Level| plays.clone().filter(|play| play.level == level).count();
    let wrong = |level: Confidence| {
        report
            .mixes
            .iter()
            .map(|mix| match level {
                Confidence::Confident => mix.score.wrong_confident.len(),
                _ => mix.score.wrong_possible.len(),
            })
            .sum::<usize>()
    };
    println!(
        "{} mixes of {}, {} plays, {} indexed files, searched with {}:",
        report.mixes.len(),
        report.truth,
        plays.clone().count(),
        report.indexed_assets,
        searched_with(&report.ladder)
    );
    println!(
        "  plays found confidently {}, possibly {}, weakly {}, not at all {}",
        at(Level::Confident),
        at(Level::Possible),
        at(Level::Weak),
        at(Level::None)
    );
    println!(
        "  wrong entries: {} confident, {} possible",
        wrong(Confidence::Confident),
        wrong(Confidence::Possible)
    );
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_truth_file_gives_each_mix_its_audio_and_plays_and_passes_over_other_fields() {
        let text = r#"{"mixes": [{"audio": "/data/set222mix3-none-none-06.mp3", "mix": {
            "name": "set222mix3-none-none-06", "seconds": 104.3, "plays": [{
                "asset": "set222/one.excerpt40.mp3", "held_out": false,
                "source_start_seconds": 2.36, "speed": 1.0834,
                "start_seconds": 0.0, "end_seconds": 38.99,
                "fade_in_seconds": 7.38, "fade_out_seconds": 7.38,
                "bass_cut_until": null, "bass_cut_from": null,
                "labelled_end_seconds": 38.99}]}}]}"#;

        let truth: Truth = serde_json::from_str(text).unwrap();

        let given = &truth.mixes[0];
        assert_eq!(
            given.audio,
            PathBuf::from("/data/set222mix3-none-none-06.mp3")
        );
        assert_eq!(given.mix.plays[0].asset, "set222/one.excerpt40.mp3");
        assert_eq!(given.mix.plays[0].speed, 1.0834);
        assert_eq!(given.mix.plays[0].end_seconds, 38.99);
    }
}
