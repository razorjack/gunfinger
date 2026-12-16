//! A panel of excerpts of the larger collection's own files, searched at
//! the collection's scale (brief 109): `invariant-nas panel`. The NAS
//! sweep draws its queries from the corpus recordings; this panel names
//! files of the collection, each excerpt with an arm, and the files the
//! index leaves out. Three arms: `present` (the recording stays in the
//! index), `absent` (its whole cluster is left out) and `relatives` (its
//! cluster is left out and its related versions stay). Every excerpt is
//! played under each of the panel's conditions at each of its speeds, or
//! at the condition's own speed where it sets one (brief 114). The
//! report lists every detection with its hits and windows; scoring by
//! clusters, titles and relations is left to the analysis script, which
//! reads the panel file's own fields beside these.

use std::collections::BTreeSet;
use std::fs;
use std::path::{Path, PathBuf};

use gunfinger_core::confidence::Confidence;
use gunfinger_core::search::Detection;
use serde::{Deserialize, Serialize};

use crate::files::read_json;
use crate::padding::OTHER_LIBRARY_PREFIX;
use crate::render::{self, Encoding, Playback, Recipe, encode, limited, render_samples};
use crate::rng::Rng;
use crate::robust::{
    HIGH_PASS_1K, RAMP, SKIP_SECONDS, beatmatched_partner, clipped, mixed, ramp, skip, with_noise,
};
use crate::sweep::EXCERPT_SECONDS;

/// The panel file, as the draw wrote it. Fields the harness does not read
/// (clusters, relations, the draw's record) are kept for the scoring.
#[derive(Deserialize)]
pub struct Panel {
    pub name: String,
    /// The draw's seed; it also seeds the noise of a noise condition.
    #[serde(default)]
    pub seed: Option<u64>,
    pub conditions: Vec<String>,
    pub speeds_percent: Vec<f64>,
    /// Index paths (`second-library/<path>`) left out of the index.
    pub excluded: BTreeSet<String>,
    pub excerpts: Vec<PanelExcerpt>,
}

#[derive(Deserialize)]
pub struct PanelExcerpt {
    pub number: usize,
    pub arm: Arm,
    /// The index path of the file the excerpt is decoded from.
    pub asset: String,
    pub start_seconds: f64,
    /// Blended under the excerpt by a blend condition.
    pub partner: Option<Partner>,
    /// The excerpt's recording cluster, by index paths: in a left-out arm,
    /// every member the collection indexes must be left out, and no
    /// member may lie outside the collection.
    #[serde(default)]
    pub cluster_members: Vec<String>,
}

#[derive(Deserialize)]
pub struct Partner {
    pub asset: String,
    pub start_seconds: f64,
    /// The partner's own arm when it differs from the excerpt's (brief
    /// 120: a blend with one of its two records left out), with its
    /// cluster, checked as an excerpt's is.
    #[serde(default)]
    pub arm: Option<Arm>,
    #[serde(default)]
    pub cluster_members: Vec<String>,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "lowercase")]
pub enum Arm {
    Present,
    Absent,
    Relatives,
}

impl Arm {
    /// Whether the arm's recordings are left out of the index.
    fn left_out(self) -> bool {
        self != Arm::Present
    }
}

/// A condition the excerpt is played under: one of `robust`'s recipes,
/// under its name, rendered the same way. The key-locked and turntable
/// plays set their own speed (in percent) and are rendered at it alone;
/// every other condition is rendered at each of the panel's speeds.
#[derive(Debug, Clone, Copy, PartialEq)]
pub enum Condition {
    Control,
    Clipping,
    HighPass,
    Blend {
        partner_db: i32,
    },
    /// The partner at the excerpt's tempo, its beats on the excerpt's.
    Beatmatched {
        partner_db: i32,
    },
    /// The speed rises by `RAMP` over the excerpt from the panel's speed.
    PitchRide,
    /// Pink noise this far below the excerpt's RMS level.
    PinkNoise {
        snr_db: i32,
    },
    NeedleSkip,
    KeyLock {
        percent: i32,
    },
    Turntable {
        percent: i32,
    },
}

impl Condition {
    pub fn parse(name: &str) -> Result<Condition, String> {
        let level = |prefix: &str, suffix: &str| -> Option<i32> {
            name.strip_prefix(prefix)
                .and_then(|rest| rest.strip_suffix(suffix))
                .and_then(|level| level.parse().ok())
        };
        let percent = |prefix: &str| -> Option<i32> {
            name.strip_prefix(prefix)
                .and_then(|rest| rest.strip_suffix("pct"))
                .filter(|number| number.starts_with(['+', '-']))
                .and_then(|number| number.parse().ok())
                .filter(|&percent: &i32| percent != 0)
        };
        let parsed = match name {
            "control" => Some(Condition::Control),
            "clipping-12db" => Some(Condition::Clipping),
            "high-pass-1khz" => Some(Condition::HighPass),
            "pitch-ride-2pct" => Some(Condition::PitchRide),
            "needle-skip-2s" => Some(Condition::NeedleSkip),
            _ => level("blend-", "db")
                .filter(|&partner_db| partner_db <= 0)
                .map(|partner_db| Condition::Blend { partner_db })
                .or_else(|| {
                    level("beatmatched-", "db")
                        .filter(|&partner_db| partner_db <= 0)
                        .map(|partner_db| Condition::Beatmatched { partner_db })
                })
                .or_else(|| {
                    level("pink-noise-snr-", "db").map(|snr_db| Condition::PinkNoise { snr_db })
                })
                .or_else(|| percent("key-lock").map(|percent| Condition::KeyLock { percent }))
                .or_else(|| percent("speed").map(|percent| Condition::Turntable { percent })),
        };
        parsed.ok_or_else(|| {
            format!(
                "no condition {name}: the panel plays control, clipping-12db, high-pass-1khz, blend-<level>db and beatmatched-<level>db (the partner's level relative to the excerpt's at most 0), pitch-ride-2pct, pink-noise-snr-<level>db, needle-skip-2s, and key-lock<+-n>pct and speed<+-n>pct at their own speed (`robust`'s names)"
            )
        })
    }

    pub fn name(self) -> String {
        match self {
            Condition::Control => String::from("control"),
            Condition::Clipping => String::from("clipping-12db"),
            Condition::HighPass => String::from("high-pass-1khz"),
            Condition::Blend { partner_db } => format!("blend-{partner_db}db"),
            Condition::Beatmatched { partner_db } => format!("beatmatched-{partner_db}db"),
            Condition::PitchRide => String::from("pitch-ride-2pct"),
            Condition::PinkNoise { snr_db } => format!("pink-noise-snr-{snr_db}db"),
            Condition::NeedleSkip => String::from("needle-skip-2s"),
            Condition::KeyLock { percent } => format!("key-lock{percent:+}pct"),
            Condition::Turntable { percent } => format!("speed{percent:+}pct"),
        }
    }

    /// The speed a key-locked or turntable play sets for itself, in
    /// percent; the others take the panel's speeds.
    pub fn own_speed_percent(self) -> Option<f64> {
        match self {
            Condition::KeyLock { percent } | Condition::Turntable { percent } => {
                Some(f64::from(percent))
            }
            _ => None,
        }
    }

    fn has_partner(self) -> bool {
        matches!(
            self,
            Condition::Blend { .. } | Condition::Beatmatched { .. }
        )
    }

    fn playback(self, speed_percent: f64) -> Playback {
        let ratio = 1.0 + speed_percent / 100.0;
        match self {
            Condition::KeyLock { .. } => Playback::KeyLocked(ratio),
            _ => Playback::Turntable(ratio),
        }
    }
}

/// The panel's speeds lie inside the ladder's range.
const MOST_SPEED_PERCENT: f64 = 8.0;
/// A condition's own speed lies inside the widest range searched,
/// 0.80..1.30.
const OWN_SPEED_PERCENT: (f64, f64) = (-20.0, 30.0);

impl Panel {
    pub fn load(path: &Path) -> Result<Panel, String> {
        read_json(path)
    }

    /// The panel's conditions, each under its own name as `name` writes
    /// it, so that `--conditions` and the renders agree on names.
    pub fn conditions(&self) -> Result<Vec<Condition>, String> {
        self.conditions
            .iter()
            .map(|name| {
                let condition = Condition::parse(name)?;
                if condition.name() == *name {
                    Ok(condition)
                } else {
                    Err(format!(
                        "the panel names {name}; write it as {}",
                        condition.name()
                    ))
                }
            })
            .collect()
    }

    /// Refuses a panel the run would search other than its file says:
    /// excerpts numbered out of order, an excerpt or partner of a left-out
    /// arm that the index keeps, an excerpt of the present arm or its
    /// partner that the index leaves out or does not hold, a left-out path
    /// the collection does not index (a misspelt name would be left in),
    /// a blend without a partner, or a speed outside the ladder's range.
    /// `indexed` holds the collection's indexed files by their index paths.
    pub fn check(&self, indexed: &BTreeSet<String>) -> Result<(), String> {
        if self.name.is_empty()
            || !self
                .name
                .chars()
                .all(|c| c.is_ascii_alphanumeric() || c == '-' || c == '_')
        {
            return Err(format!(
                "the panel's name `{}` must be letters, digits, - and _",
                self.name
            ));
        }
        let conditions = self.conditions()?;
        if conditions.is_empty() || self.speeds_percent.is_empty() {
            return Err(String::from("the panel names no condition or no speed"));
        }
        let names: BTreeSet<String> = conditions.iter().map(|c| c.name()).collect();
        if names.len() != conditions.len() {
            return Err(String::from("the panel names a condition twice"));
        }
        if let Some(condition) = conditions.iter().find(|condition| {
            condition
                .own_speed_percent()
                .is_some_and(|speed| speed < OWN_SPEED_PERCENT.0 || speed > OWN_SPEED_PERCENT.1)
        }) {
            return Err(format!(
                "the condition {} lies outside {:+}% to {:+}%",
                condition.name(),
                OWN_SPEED_PERCENT.0,
                OWN_SPEED_PERCENT.1
            ));
        }
        if self.seed.is_none()
            && conditions
                .iter()
                .any(|condition| matches!(condition, Condition::PinkNoise { .. }))
        {
            return Err(String::from(
                "the panel's noise condition needs the panel's seed",
            ));
        }
        if let Some(speed) = self
            .speeds_percent
            .iter()
            .find(|speed| speed.is_nan() || speed.abs() > MOST_SPEED_PERCENT)
        {
            return Err(format!(
                "the panel's speed {speed}% lies outside +-{MOST_SPEED_PERCENT}%"
            ));
        }
        let names: BTreeSet<String> = self
            .speeds_percent
            .iter()
            .map(|speed| speed_name(*speed))
            .collect();
        if names.len() != self.speeds_percent.len() {
            return Err(String::from(
                "two of the panel's speeds give one render name (to a hundredth of a percent)",
            ));
        }
        if let Some(path) = self.excluded.iter().find(|path| !indexed.contains(*path)) {
            return Err(format!(
                "the panel leaves out {path}, which the collection does not index"
            ));
        }
        let blends = conditions.iter().any(|condition| condition.has_partner());
        for (position, excerpt) in self.excerpts.iter().enumerate() {
            if excerpt.number != position {
                return Err(format!(
                    "excerpt {} is listed at position {position}",
                    excerpt.number
                ));
            }
            // Each file played, its arm, and the cluster checked with it: the
            // excerpt's, and a partner's of its own arm.
            let mut files = vec![(
                excerpt.asset.as_str(),
                excerpt.arm,
                Some(excerpt.cluster_members.as_slice()),
            )];
            match &excerpt.partner {
                Some(partner) => files.push(match partner.arm {
                    Some(arm) => (
                        partner.asset.as_str(),
                        arm,
                        Some(partner.cluster_members.as_slice()),
                    ),
                    None => (partner.asset.as_str(), excerpt.arm, None),
                }),
                None if blends => {
                    return Err(format!("excerpt {position} has no partner for the blend"));
                }
                None => {}
            }
            for (file, arm, cluster) in files {
                if let (true, Some(members)) = (arm.left_out(), cluster) {
                    self.check_left_out(position, arm, file, members, indexed)?;
                }
                let left_out = self.excluded.contains(file);
                if arm.left_out() != left_out {
                    return Err(format!(
                        "excerpt {position} ({arm:?}) plays {file}, which the index {}",
                        if left_out { "leaves out" } else { "keeps" }
                    ));
                }
                if !left_out && !indexed.contains(file) {
                    return Err(format!(
                        "excerpt {position} plays {file}, which the collection does not index"
                    ));
                }
            }
        }
        Ok(())
    }

    /// Refuses a left-out cluster (`members`, holding `file`) that keeps a
    /// file in the index.
    fn check_left_out(
        &self,
        position: usize,
        arm: Arm,
        file: &str,
        members: &[String],
        indexed: &BTreeSet<String>,
    ) -> Result<(), String> {
        if !members.iter().any(|member| member == file) {
            return Err(format!(
                "excerpt {position} ({arm:?}) lists no cluster holding {file}"
            ));
        }
        for member in members {
            if !member.starts_with(OTHER_LIBRARY_PREFIX) {
                return Err(format!(
                    "excerpt {position} ({arm:?}) is of a cluster holding {member}, which is not the collection's and stays in the index"
                ));
            }
            if indexed.contains(member) && !self.excluded.contains(member) {
                return Err(format!(
                    "excerpt {position} ({arm:?}) is of a cluster whose file {member} the index keeps"
                ));
            }
        }
        Ok(())
    }

    /// Every render: each excerpt under each condition at each speed (a
    /// condition's own speed alone where it sets one), in that order, at
    /// `dir/<condition>/<number>-<speed>.mp3`.
    pub fn renders(&self, dir: &Path) -> Result<Vec<Render>, String> {
        let conditions = self.conditions()?;
        let mut renders = Vec::new();
        for excerpt in 0..self.excerpts.len() {
            for &condition in &conditions {
                let speeds = match condition.own_speed_percent() {
                    Some(speed) => vec![speed],
                    None => self.speeds_percent.clone(),
                };
                for speed_percent in speeds {
                    renders.push(Render {
                        excerpt,
                        condition,
                        speed_percent,
                        path: dir
                            .join(condition.name())
                            .join(format!("{excerpt:04}-{}.mp3", speed_name(speed_percent))),
                    });
                }
            }
        }
        Ok(renders)
    }
}

/// A speed in a render's name, to a hundredth of a percent.
fn speed_name(speed_percent: f64) -> String {
    format!("{speed_percent:+.2}")
}

/// One query of the panel.
pub struct Render {
    /// The excerpt's position in the panel.
    pub excerpt: usize,
    pub condition: Condition,
    pub speed_percent: f64,
    pub path: PathBuf,
}

/// The file a collection's index path names, below `root`.
pub fn source(root: &Path, asset: &str) -> Result<PathBuf, String> {
    asset
        .strip_prefix(OTHER_LIBRARY_PREFIX)
        .map(|path| root.join(path))
        .ok_or_else(|| {
            format!("{asset} is not a file of the collection (`{OTHER_LIBRARY_PREFIX}<path>`)")
        })
}

/// Makes `render` from the panel's files below `root`, unless an earlier
/// run made it from the same recipe.
pub fn render_once(panel: &Panel, render: &Render, root: &Path) -> Result<(), String> {
    let excerpt = &panel.excerpts[render.excerpt];
    let main = source(root, &excerpt.asset)?;
    let partner = match &excerpt.partner {
        Some(partner) if render.condition.has_partner() => {
            Some((source(root, &partner.asset)?, partner.start_seconds))
        }
        _ => None,
    };
    let mut sources = vec![main.as_path()];
    if let Some((path, _)) = &partner {
        sources.push(path);
    }
    let noise_seed = match render.condition {
        Condition::PinkNoise { .. } => panel.seed.map(|seed| seed ^ ((render.excerpt as u64) << 8)),
        _ => None,
    };
    let mut steps = format!(
        "nas panel {:?} at speed {:?} %, from {:?} s, partner from {:?} s",
        render.condition,
        render.speed_percent,
        excerpt.start_seconds,
        partner.as_ref().map(|(_, start)| *start)
    );
    if let Some(seed) = noise_seed {
        steps.push_str(&format!(", noise seed {seed}"));
    }
    let recipe = Recipe::new(&sources, steps)?;
    render::once(&render.path, &recipe, || {
        if let Some(dir) = render.path.parent() {
            fs::create_dir_all(dir).map_err(|error| error.to_string())?;
        }
        let speed = 1.0 + render.speed_percent / 100.0;
        let playback = render.condition.playback(render.speed_percent);
        let start = excerpt.start_seconds;
        // As `robust` renders its `Ramp` and `Skip`: the ride resamples
        // native-speed audio, the skip drops seconds of a longer render.
        let samples = match render.condition {
            Condition::PitchRide => {
                let needed = EXCERPT_SECONDS * (speed + RAMP / 2.0) + 1.0;
                let native = render_samples(&main, start, needed, Playback::Turntable(1.0), None)?;
                ramp(&native, speed, speed + RAMP)
            }
            Condition::NeedleSkip => {
                let longer =
                    render_samples(&main, start, EXCERPT_SECONDS + SKIP_SECONDS, playback, None)?;
                let seconds = longer.len() as f64 / f64::from(render::RENDER_RATE);
                if seconds < EXCERPT_SECONDS / 2.0 + SKIP_SECONDS {
                    return Err(format!(
                        "excerpt {} decodes to {seconds:.1} s, too short for the needle skip",
                        render.excerpt
                    ));
                }
                skip(&longer)
            }
            condition => {
                let filter = (condition == Condition::HighPass).then_some(HIGH_PASS_1K);
                render_samples(&main, start, EXCERPT_SECONDS, playback, filter)?
            }
        };
        let label = format!("{} {:04}", render.condition.name(), render.excerpt);
        let samples = match (render.condition, &partner) {
            (Condition::Clipping, _) => clipped(&samples),
            (Condition::PinkNoise { snr_db }, _) => {
                let seed = noise_seed.ok_or("the noise condition needs the panel's seed")?;
                with_noise(&samples, f64::from(snr_db), &mut Rng::new(seed))
            }
            (Condition::Blend { partner_db }, Some((path, start))) => {
                let partner = render_samples(path, *start, EXCERPT_SECONDS, playback, None)?;
                mixed(&samples, &partner, f64::from(partner_db))
            }
            (Condition::Beatmatched { partner_db }, Some((path, start))) => {
                let partner = beatmatched_partner(&samples, (path, *start), speed, &label)?;
                mixed(&samples, &partner, f64::from(partner_db))
            }
            (Condition::Blend { .. } | Condition::Beatmatched { .. }, None) => {
                return Err(format!(
                    "excerpt {} has no partner for the blend",
                    render.excerpt
                ));
            }
            _ => samples,
        };
        encode(&limited(samples), None, Encoding::Mp3(128), &render.path)
    })
}

/// What the run found the index to hold against the panel's file.
#[derive(Debug, Serialize)]
pub struct Audit {
    /// Files the panel leaves out.
    pub left_out: usize,
    /// The collection's indexed files the index should hold once those
    /// are left out, and how many of them it holds.
    pub collection_expected: usize,
    pub collection_loaded: usize,
    /// Files of the corpus library in the index.
    pub corpus_loaded: usize,
}

/// Checks `assets`, the index paths of the searched index, against the
/// panel: no left-out file is there, every other indexed file of the
/// collection is, and nothing else of the collection is.
pub fn audit(panel: &Panel, indexed: &BTreeSet<String>, assets: &[&str]) -> Result<Audit, String> {
    let held: BTreeSet<&str> = assets.iter().copied().collect();
    if held.len() != assets.len() {
        return Err(String::from("the index names a file twice"));
    }
    if let Some(path) = panel
        .excluded
        .iter()
        .find(|path| held.contains(path.as_str()))
    {
        return Err(format!(
            "the index holds {path}, which the panel leaves out"
        ));
    }
    let expected: BTreeSet<&str> = indexed
        .iter()
        .map(String::as_str)
        .filter(|path| !panel.excluded.contains(*path))
        .collect();
    let collection: BTreeSet<&str> = held
        .iter()
        .copied()
        .filter(|path| path.starts_with(OTHER_LIBRARY_PREFIX))
        .collect();
    let lacking: Vec<&&str> = expected.difference(&collection).collect();
    if let Some(first) = lacking.first() {
        return Err(format!(
            "the index lacks {} of the collection's files it should hold, such as {first}",
            lacking.len()
        ));
    }
    if let Some(extra) = collection.difference(&expected).next() {
        return Err(format!(
            "the index holds {extra}, which is not among the collection's indexed files"
        ));
    }
    Ok(Audit {
        left_out: panel.excluded.len(),
        collection_expected: expected.len(),
        collection_loaded: collection.len(),
        corpus_loaded: held.len() - collection.len(),
    })
}

/// The panel's report: every query with its detections.
#[derive(Serialize)]
pub struct PanelReport {
    pub panel: String,
    /// The SHA-256 of the panel file searched.
    pub panel_sha256: String,
    /// `invariant` or `ladder`.
    pub engine: &'static str,
    /// The invariant engine's design, profile and rule, or the ladder's
    /// matcher.
    pub configuration: String,
    pub rule: String,
    /// The ladder's rungs, when `--extra-rungs` extends them.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub rungs: Option<String>,
    /// The conditions searched, when `--conditions` names a part of the
    /// panel's.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub conditions_searched: Option<Vec<String>>,
    pub indexed_assets: usize,
    pub index_build_seconds: f64,
    pub audit: Audit,
    pub mean_search_seconds: f64,
    pub queries: Vec<PanelQuery>,
}

#[derive(Serialize)]
pub struct PanelQuery {
    pub number: usize,
    pub arm: Arm,
    pub asset: String,
    pub condition: String,
    pub speed_percent: f64,
    /// The render searched, which names the query in `--chain-windows`'s
    /// lines.
    pub render: String,
    /// The query's analysis and search, decoding left out.
    pub search_seconds: f64,
    /// Every detection, strongest first, as the search returns them.
    pub detections: Vec<PanelDetection>,
    /// With `--second-record` (brief 120), one second pass for each
    /// confident detection, scored by itself; `search_seconds` includes
    /// them, and `second_record_seconds` gives their share.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub second_passes: Vec<SecondPass>,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub second_record_seconds: Option<f64>,
}

/// The search of a query's event points less those of a confident
/// detection's record (`invariant::second::search`).
#[derive(Serialize)]
pub struct SecondPass {
    /// The confident detection whose record was taken out.
    pub first: String,
    /// Query points it marked, of all the query's points.
    pub marked_points: usize,
    pub query_points: usize,
    /// Fingerprints searched in the windows concerned, and the windows.
    pub fingerprints: usize,
    pub windows: usize,
    /// Every detection of the pass, strongest first, under the rule.
    pub detections: Vec<PanelDetection>,
}

#[derive(Serialize)]
pub struct PanelDetection {
    pub asset: String,
    pub confident: bool,
    pub possible: bool,
    pub hits: u32,
    pub windows: u32,
    pub speed_percent: f64,
    /// Under the union, the invariant engine's counted windows
    /// (`scoring::counted_record`, brief 112).
    #[serde(skip_serializing_if = "Option::is_none")]
    pub counted: Option<crate::scoring::CountedWindows>,
}

impl PanelDetection {
    pub fn of(asset: &str, detection: &Detection) -> PanelDetection {
        let level = detection.evidence.confidence();
        PanelDetection {
            asset: asset.to_owned(),
            confident: level == Confidence::Confident,
            possible: level == Confidence::Possible,
            hits: detection.evidence.hits,
            windows: detection.evidence.windows,
            speed_percent: (detection.speed.0 - 1.0) * 100.0,
            counted: crate::scoring::counted_record(&detection.evidence),
        }
    }
}

impl PanelQuery {
    pub fn of(
        panel: &Panel,
        render: &Render,
        search_seconds: f64,
        detections: Vec<PanelDetection>,
    ) -> PanelQuery {
        let excerpt = &panel.excerpts[render.excerpt];
        PanelQuery {
            number: excerpt.number,
            arm: excerpt.arm,
            asset: excerpt.asset.clone(),
            condition: render.condition.name(),
            speed_percent: render.speed_percent,
            render: render.path.display().to_string(),
            search_seconds,
            detections,
            second_passes: Vec::new(),
            second_record_seconds: None,
        }
    }
}

/// The renders of the conditions `only` names (all when it is empty),
/// refusing a name the panel does not play.
pub fn of_conditions<'a>(
    panel: &Panel,
    renders: &'a [Render],
    only: &[String],
) -> Result<Vec<&'a Render>, String> {
    if let Some(name) = only.iter().find(|name| !panel.conditions.contains(name)) {
        return Err(format!("the panel plays no condition {name}"));
    }
    Ok(renders
        .iter()
        .filter(|render| only.is_empty() || only.contains(&render.condition.name()))
        .collect())
}

#[cfg(test)]
mod tests {
    use super::*;

    fn panel(excluded: &[&str], excerpts: Vec<PanelExcerpt>) -> Panel {
        Panel {
            name: String::from("test-panel"),
            seed: None,
            conditions: vec![String::from("control"), String::from("blend--6db")],
            speeds_percent: vec![-5.0, 4.0],
            excluded: excluded.iter().map(ToString::to_string).collect(),
            excerpts,
        }
    }

    fn excerpt(number: usize, arm: Arm, asset: &str, partner: &str) -> PanelExcerpt {
        PanelExcerpt {
            number,
            arm,
            asset: asset.to_owned(),
            start_seconds: 30.0,
            partner: Some(Partner {
                asset: partner.to_owned(),
                start_seconds: 40.0,
                arm: None,
                cluster_members: Vec::new(),
            }),
            cluster_members: vec![asset.to_owned()],
        }
    }

    fn indexed(paths: &[&str]) -> BTreeSet<String> {
        paths.iter().map(ToString::to_string).collect()
    }

    const A: &str = "second-library/a.mp3";
    const B: &str = "second-library/b.mp3";
    const C: &str = "second-library/c.mp3";
    const D: &str = "second-library/d.mp3";

    #[test]
    fn conditions_read_back_their_names() {
        for name in [
            "control",
            "clipping-12db",
            "high-pass-1khz",
            "blend--6db",
            "blend-0db",
        ] {
            assert_eq!(Condition::parse(name).unwrap().name(), name);
        }
        assert_eq!(
            Condition::parse("blend--6db"),
            Ok(Condition::Blend { partner_db: -6 })
        );
        assert!(Condition::parse("blend-6db").is_err());
        assert!(Condition::parse("echo").is_err());
        for name in [
            "beatmatched-0db",
            "beatmatched--6db",
            "pitch-ride-2pct",
            "pink-noise-snr-0db",
            "pink-noise-snr-10db",
            "needle-skip-2s",
            "key-lock-5pct",
            "key-lock+5pct",
            "key-lock-15pct",
            "speed+10pct",
            "speed-15pct",
        ] {
            assert_eq!(Condition::parse(name).unwrap().name(), name);
        }
        assert_eq!(
            Condition::parse("key-lock-15pct"),
            Ok(Condition::KeyLock { percent: -15 })
        );
        assert_eq!(
            Condition::parse("speed+10pct").unwrap().own_speed_percent(),
            Some(10.0)
        );
        assert_eq!(
            Condition::parse("pitch-ride-2pct")
                .unwrap()
                .own_speed_percent(),
            None
        );
        assert!(matches!(
            Condition::parse("key-lock-5pct").unwrap().playback(-5.0),
            Playback::KeyLocked(tempo) if (tempo - 0.95).abs() < 1e-12
        ));
        assert!(matches!(
            Condition::parse("speed+15pct").unwrap().playback(15.0),
            Playback::Turntable(speed) if (speed - 1.15).abs() < 1e-12
        ));
        for name in [
            "beatmatched-6db",
            "key-lock5pct",
            "speed+0pct",
            "speed+2.5pct",
            "key-lock-x",
        ] {
            assert!(Condition::parse(name).is_err(), "{name}");
        }
        let mut padded = panel(&[], vec![]);
        padded.conditions = vec![String::from("speed+010pct")];
        assert!(
            padded
                .check(&indexed(&[]))
                .unwrap_err()
                .contains("write it as speed+10pct")
        );
    }

    #[test]
    fn own_speeds_render_once_and_must_lie_in_the_widest_range() {
        let all = indexed(&[A, B]);
        let mut wide = panel(
            &[],
            vec![
                excerpt(0, Arm::Present, A, B),
                excerpt(1, Arm::Present, B, A),
            ],
        );
        wide.conditions = vec![
            String::from("control"),
            String::from("key-lock+5pct"),
            String::from("speed-15pct"),
            String::from("beatmatched--6db"),
        ];
        assert_eq!(wide.check(&all), Ok(()));
        let renders = wide.renders(Path::new("/r")).unwrap();
        assert_eq!(renders.len(), 2 * (2 + 1 + 1 + 2));
        assert_eq!(
            renders[2].path,
            Path::new("/r/key-lock+5pct/0000-+5.00.mp3")
        );
        assert_eq!(renders[3].path, Path::new("/r/speed-15pct/0000--15.00.mp3"));
        assert_eq!(renders[3].speed_percent, -15.0);
        assert_eq!(
            renders[5].path,
            Path::new("/r/beatmatched--6db/0000-+4.00.mp3")
        );

        let mut too_slow = panel(&[], vec![]);
        too_slow.conditions = vec![String::from("speed-25pct")];
        assert!(too_slow.check(&all).unwrap_err().contains("outside"));

        let mut twice = panel(&[], vec![]);
        twice.conditions = vec![String::from("control"), String::from("control")];
        assert!(twice.check(&all).unwrap_err().contains("twice"));

        let mut noise = panel(&[], vec![]);
        noise.conditions = vec![String::from("pink-noise-snr-0db")];
        assert!(noise.check(&all).unwrap_err().contains("seed"));
        noise.seed = Some(2140);
        assert_eq!(noise.check(&all), Ok(()));

        let mut beatmatched_alone = panel(&[], vec![excerpt(0, Arm::Present, A, B)]);
        beatmatched_alone.conditions = vec![String::from("beatmatched-0db")];
        beatmatched_alone.excerpts[0].partner = None;
        assert!(
            beatmatched_alone
                .check(&all)
                .unwrap_err()
                .contains("no partner")
        );
    }

    #[test]
    fn a_part_of_the_conditions_is_searched_by_name() {
        let mut both = panel(&[], vec![excerpt(0, Arm::Present, A, B)]);
        both.conditions = vec![String::from("control"), String::from("speed+10pct")];
        let renders = both.renders(Path::new("/r")).unwrap();
        assert_eq!(of_conditions(&both, &renders, &[]).unwrap().len(), 3);
        let fast = of_conditions(&both, &renders, &[String::from("speed+10pct")]).unwrap();
        assert_eq!(fast.len(), 1);
        assert_eq!(fast[0].speed_percent, 10.0);
        assert!(matches!(
            of_conditions(&both, &renders, &[String::from("echo")]),
            Err(error) if error.contains("no condition echo")
        ));
    }

    #[test]
    fn a_panel_plays_left_out_files_only_in_left_out_arms() {
        let all = indexed(&[A, B, C, D]);
        let good = panel(
            &[C, D],
            vec![
                excerpt(0, Arm::Present, A, B),
                excerpt(1, Arm::Present, B, A),
                excerpt(2, Arm::Absent, C, D),
                excerpt(3, Arm::Relatives, D, C),
            ],
        );
        assert_eq!(good.check(&all), Ok(()));

        let kept_absent = panel(&[D], vec![excerpt(0, Arm::Absent, C, D)]);
        assert!(
            kept_absent
                .check(&all)
                .unwrap_err()
                .contains("the index keeps")
        );

        let absent_partner_kept = panel(&[C], vec![excerpt(0, Arm::Absent, C, A)]);
        assert!(absent_partner_kept.check(&all).unwrap_err().contains(A));

        let present_left_out = panel(&[B], vec![excerpt(0, Arm::Present, A, B)]);
        assert!(
            present_left_out
                .check(&all)
                .unwrap_err()
                .contains("leaves out")
        );

        let misspelt = panel(&["second-library/x.mp3"], vec![]);
        assert!(misspelt.check(&all).unwrap_err().contains("does not index"));

        let unindexed = panel(
            &[],
            vec![excerpt(0, Arm::Present, A, "second-library/y.mp3")],
        );
        assert!(
            unindexed
                .check(&all)
                .unwrap_err()
                .contains("does not index")
        );

        let out_of_order = panel(&[], vec![excerpt(1, Arm::Present, A, B)]);
        assert!(out_of_order.check(&all).is_err());

        let mut no_partner = panel(&[], vec![excerpt(0, Arm::Present, A, B)]);
        no_partner.excerpts[0].partner = None;
        assert!(no_partner.check(&all).unwrap_err().contains("no partner"));

        let mut too_fast = panel(&[], vec![]);
        too_fast.speeds_percent = vec![9.0];
        assert!(too_fast.check(&all).is_err());

        let mut one_name = panel(&[], vec![]);
        one_name.speeds_percent = vec![4.001, 4.004];
        assert!(
            one_name
                .check(&all)
                .unwrap_err()
                .contains("one render name")
        );

        let mut member_kept = panel(
            &[C, D],
            vec![excerpt(0, Arm::Absent, C, D), excerpt(1, Arm::Absent, D, C)],
        );
        member_kept.excerpts[0].cluster_members.push(A.to_owned());
        assert!(
            member_kept
                .check(&all)
                .unwrap_err()
                .contains("the index keeps")
        );

        let mut corpus_member = panel(
            &[C, D],
            vec![excerpt(0, Arm::Absent, C, D), excerpt(1, Arm::Absent, D, C)],
        );
        corpus_member.excerpts[1]
            .cluster_members
            .push(String::from("corpus.mp3"));
        assert!(
            corpus_member
                .check(&all)
                .unwrap_err()
                .contains("not the collection's")
        );

        let mut no_cluster = panel(
            &[C, D],
            vec![excerpt(0, Arm::Absent, C, D), excerpt(1, Arm::Absent, D, C)],
        );
        no_cluster.excerpts[0].cluster_members.clear();
        assert!(
            no_cluster
                .check(&all)
                .unwrap_err()
                .contains("lists no cluster")
        );
    }

    /// Brief 120: a blend with one record left out names the partner's own
    /// arm and cluster, which is checked as an excerpt's.
    #[test]
    fn a_partner_of_its_own_arm_is_checked_with_its_cluster() {
        let all = indexed(&[A, B, C]);
        let with_partner = |arm: Arm, members: &[&str]| {
            let mut louder = excerpt(0, Arm::Present, A, B);
            if let Some(partner) = louder.partner.as_mut() {
                partner.arm = Some(arm);
                partner.cluster_members = members.iter().map(ToString::to_string).collect();
            }
            louder
        };
        let good = panel(&[B, C], vec![with_partner(Arm::Absent, &[B, C])]);
        assert_eq!(good.check(&all), Ok(()));
        let kept = panel(&[B], vec![with_partner(Arm::Absent, &[B, C])]);
        assert!(matches!(kept.check(&all), Err(error) if error.contains("the index keeps")));
        let unlisted = panel(&[B], vec![with_partner(Arm::Absent, &[])]);
        assert!(matches!(unlisted.check(&all), Err(error) if error.contains("lists no cluster")));
        let present = panel(&[B], vec![with_partner(Arm::Present, &[B])]);
        assert!(matches!(present.check(&all), Err(error) if error.contains("leaves out")));
    }

    #[test]
    fn renders_cover_every_excerpt_condition_and_speed() {
        let panel = panel(
            &[],
            vec![
                excerpt(0, Arm::Present, A, B),
                excerpt(1, Arm::Present, B, A),
            ],
        );
        let renders = panel.renders(Path::new("/r")).unwrap();
        assert_eq!(renders.len(), 2 * 2 * 2);
        assert_eq!(renders[0].path, Path::new("/r/control/0000--5.00.mp3"));
        assert_eq!(renders[3].path, Path::new("/r/blend--6db/0000-+4.00.mp3"));
        assert_eq!(renders[7].path, Path::new("/r/blend--6db/0001-+4.00.mp3"));
        assert_eq!(renders[7].condition, Condition::Blend { partner_db: -6 });
    }

    #[test]
    fn the_audit_refuses_a_left_out_file_in_the_index_and_a_missing_one() {
        let all = indexed(&[A, B, C]);
        let panel = panel(&[C], vec![]);
        let audit = audit(&panel, &all, &["corpus.mp3", A, B]).unwrap();
        assert_eq!(
            (
                audit.left_out,
                audit.collection_expected,
                audit.collection_loaded,
                audit.corpus_loaded
            ),
            (1, 2, 2, 1)
        );
        assert!(
            super::audit(&panel, &all, &[A, B, C])
                .unwrap_err()
                .contains("which the panel leaves out")
        );
        assert!(
            super::audit(&panel, &all, &[A])
                .unwrap_err()
                .contains("lacks 1")
        );
        assert!(
            super::audit(&panel, &all, &[A, B, D])
                .unwrap_err()
                .contains("not among")
        );
    }

    #[test]
    fn a_source_is_found_below_the_collections_root() {
        assert_eq!(
            source(Path::new("/nas"), "second-library/x/y.mp3"),
            Ok(PathBuf::from("/nas/x/y.mp3"))
        );
        assert!(source(Path::new("/nas"), "corpus.mp3").is_err());
    }
}
