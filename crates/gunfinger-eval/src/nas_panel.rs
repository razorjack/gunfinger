//! A panel of excerpts of the larger collection's own files, searched at
//! the collection's scale (brief 109): `invariant-nas panel`. The NAS
//! sweep draws its queries from the corpus recordings; this panel names
//! files of the collection, each excerpt with an arm, and the files the
//! index leaves out. Three arms: `present` (the recording stays in the
//! index), `absent` (its whole cluster is left out) and `relatives` (its
//! cluster is left out and its related versions stay). Every excerpt is
//! played under each of the panel's conditions at each of its speeds. The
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
use crate::robust::{HIGH_PASS_1K, clipped, mixed};
use crate::sweep::EXCERPT_SECONDS;

/// The panel file, as the draw wrote it. Fields the harness does not read
/// (clusters, relations, the draw's record) are kept for the scoring.
#[derive(Deserialize)]
pub struct Panel {
    pub name: String,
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

/// A condition the excerpt is played under, after the speed change: the
/// nearest of `robust`'s recipes, rendered the same way.
#[derive(Debug, Clone, Copy, PartialEq)]
pub enum Condition {
    Control,
    Clipping,
    HighPass,
    Blend { partner_db: i32 },
}

impl Condition {
    pub fn parse(name: &str) -> Result<Condition, String> {
        match name {
            "control" => Ok(Condition::Control),
            "clipping-12db" => Ok(Condition::Clipping),
            "high-pass-1khz" => Ok(Condition::HighPass),
            _ => name
                .strip_prefix("blend-")
                .and_then(|rest| rest.strip_suffix("db"))
                .and_then(|level| level.parse().ok())
                .filter(|&partner_db: &i32| partner_db <= 0)
                .map(|partner_db| Condition::Blend { partner_db })
                .ok_or_else(|| {
                    format!(
                        "no condition {name}: the panel plays control, clipping-12db, high-pass-1khz and blend-<level>db, the partner's level relative to the excerpt's at most 0 (`robust`'s names: blend--6db, blend-0db)"
                    )
                }),
        }
    }

    pub fn name(self) -> String {
        match self {
            Condition::Control => String::from("control"),
            Condition::Clipping => String::from("clipping-12db"),
            Condition::HighPass => String::from("high-pass-1khz"),
            Condition::Blend { partner_db } => format!("blend-{partner_db}db"),
        }
    }
}

/// The panel's renders lie inside the ladder's range.
const MOST_SPEED_PERCENT: f64 = 8.0;

impl Panel {
    pub fn load(path: &Path) -> Result<Panel, String> {
        read_json(path)
    }

    pub fn conditions(&self) -> Result<Vec<Condition>, String> {
        self.conditions
            .iter()
            .map(|name| Condition::parse(name))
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
        let blends = conditions
            .iter()
            .any(|condition| matches!(condition, Condition::Blend { .. }));
        for (position, excerpt) in self.excerpts.iter().enumerate() {
            if excerpt.number != position {
                return Err(format!(
                    "excerpt {} is listed at position {position}",
                    excerpt.number
                ));
            }
            if excerpt.arm.left_out() {
                if !excerpt.cluster_members.contains(&excerpt.asset) {
                    return Err(format!(
                        "excerpt {position} ({:?}) lists no cluster holding its file",
                        excerpt.arm
                    ));
                }
                for member in &excerpt.cluster_members {
                    if !member.starts_with(OTHER_LIBRARY_PREFIX) {
                        return Err(format!(
                            "excerpt {position} ({:?}) is of a cluster holding {member}, which is not the collection's and stays in the index",
                            excerpt.arm
                        ));
                    }
                    if indexed.contains(member) && !self.excluded.contains(member) {
                        return Err(format!(
                            "excerpt {position} ({:?}) is of a cluster whose file {member} the index keeps",
                            excerpt.arm
                        ));
                    }
                }
            }
            let mut files = vec![excerpt.asset.as_str()];
            match &excerpt.partner {
                Some(partner) => files.push(&partner.asset),
                None if blends => {
                    return Err(format!("excerpt {position} has no partner for the blend"));
                }
                None => {}
            }
            for file in files {
                let left_out = self.excluded.contains(file);
                if excerpt.arm.left_out() != left_out {
                    return Err(format!(
                        "excerpt {position} ({:?}) plays {file}, which the index {}",
                        excerpt.arm,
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

    /// Every render: each excerpt under each condition at each speed, in
    /// that order, at `dir/<condition>/<number>-<speed>.mp3`.
    pub fn renders(&self, dir: &Path) -> Result<Vec<Render>, String> {
        let conditions = self.conditions()?;
        let mut renders = Vec::new();
        for excerpt in 0..self.excerpts.len() {
            for &condition in &conditions {
                for &speed_percent in &self.speeds_percent {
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
    let partner = match (&excerpt.partner, render.condition) {
        (Some(partner), Condition::Blend { .. }) => {
            Some((source(root, &partner.asset)?, partner.start_seconds))
        }
        _ => None,
    };
    let mut sources = vec![main.as_path()];
    if let Some((path, _)) = &partner {
        sources.push(path);
    }
    let steps = format!(
        "nas panel {:?} at speed {:?} %, from {:?} s, partner from {:?} s",
        render.condition,
        render.speed_percent,
        excerpt.start_seconds,
        partner.as_ref().map(|(_, start)| *start)
    );
    let recipe = Recipe::new(&sources, steps)?;
    render::once(&render.path, &recipe, || {
        if let Some(dir) = render.path.parent() {
            fs::create_dir_all(dir).map_err(|error| error.to_string())?;
        }
        let playback = Playback::Turntable(1.0 + render.speed_percent / 100.0);
        let filter = (render.condition == Condition::HighPass).then_some(HIGH_PASS_1K);
        let samples = render_samples(
            &main,
            excerpt.start_seconds,
            EXCERPT_SECONDS,
            playback,
            filter,
        )?;
        let samples = match (render.condition, &partner) {
            (Condition::Clipping, _) => clipped(&samples),
            (Condition::Blend { partner_db }, Some((path, start))) => {
                let partner = render_samples(path, *start, EXCERPT_SECONDS, playback, None)?;
                mixed(&samples, &partner, f64::from(partner_db))
            }
            (Condition::Blend { .. }, None) => {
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
    /// Every detection, strongest first, as the search returns them.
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
    pub fn of(panel: &Panel, render: &Render, detections: Vec<PanelDetection>) -> PanelQuery {
        let excerpt = &panel.excerpts[render.excerpt];
        PanelQuery {
            number: excerpt.number,
            arm: excerpt.arm,
            asset: excerpt.asset.clone(),
            condition: render.condition.name(),
            speed_percent: render.speed_percent,
            render: render.path.display().to_string(),
            detections,
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn panel(excluded: &[&str], excerpts: Vec<PanelExcerpt>) -> Panel {
        Panel {
            name: String::from("test-panel"),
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
