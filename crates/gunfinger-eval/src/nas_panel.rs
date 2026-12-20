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
//! reads the panel file's own fields beside these. A panel may play each
//! excerpt at several lengths (brief 127): every play is cut from the
//! middle of the longest, so that a longer play holds a shorter one's
//! audio.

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
    BASS_CUT_250, BASS_KILL, BROADCAST, BroadcastPart, HIGH_PASS_1K, LOW_PASS_2K, RAMP,
    SKIP_SECONDS, beatmatched_partner_over, clipped, mixed, ramp, resampled_over, skip, with_noise,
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
    /// The lengths each excerpt is played at, in whole seconds (brief
    /// 127); without them, one play of `EXCERPT_SECONDS`. An excerpt's
    /// `start_seconds` is then where its longest play starts.
    #[serde(default)]
    pub lengths_seconds: Option<Vec<f64>>,
    /// The lengths of the left-out arms' plays, where they differ.
    #[serde(default)]
    pub left_out_lengths_seconds: Option<Vec<f64>>,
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
    /// Where the drawn breaks of `skip2s-drawn` and `cue-drawn` fall in
    /// this excerpt (brief 124), drawn with the panel.
    #[serde(default)]
    pub breaks: Option<DrawnBreaks>,
}

/// An excerpt's own breaks, each at `at` seconds of output into it.
#[derive(Debug, Clone, Copy, PartialEq, Deserialize)]
pub struct DrawnBreaks {
    pub skip: DrawnSkip,
    pub cue: DrawnCue,
}

/// A needle skip of `seconds` of output forward, or back when negative.
#[derive(Debug, Clone, Copy, PartialEq, Deserialize)]
pub struct DrawnSkip {
    pub at: f64,
    pub seconds: f64,
}

/// A cue jump of `beats` beats of `BEAT_SECONDS`.
#[derive(Debug, Clone, Copy, PartialEq, Deserialize)]
pub struct DrawnCue {
    pub at: f64,
    pub beats: i32,
}

impl DrawnBreaks {
    /// Both jumps land inside the excerpt's render, with output on both
    /// sides of each.
    fn check(&self) -> bool {
        let inside = |at: f64, jump: f64| {
            at.is_finite()
                && jump.is_finite()
                && at > 0.0
                && at < EXCERPT_SECONDS
                && at + jump >= 0.0
        };
        inside(self.skip.at, self.skip.seconds)
            && self.skip.seconds != 0.0
            && inside(self.cue.at, f64::from(self.cue.beats) * BEAT_SECONDS)
            && self.cue.beats != 0
    }

    /// The stretches of `condition`, a drawn break, as `Condition::spliced`
    /// gives them.
    fn spliced(&self, condition: Condition) -> Option<Vec<(f64, f64)>> {
        match condition {
            Condition::DrawnSkip => Some(jumped(self.skip.seconds, self.skip.at)),
            Condition::DrawnCue => Some(jumped(
                f64::from(self.cue.beats) * BEAT_SECONDS,
                self.cue.at,
            )),
            _ => None,
        }
    }
}

/// The stretches of a jump of `jump` seconds of output at `at`: back past
/// the render's start, the jump lands at its start.
fn jumped(jump: f64, at: f64) -> Vec<(f64, f64)> {
    vec![(0.0, at), ((at + jump).max(0.0), EXCERPT_SECONDS - at)]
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
    /// Brief 117's filters and the broadcast processing, `robust`'s
    /// recipes (the bass kill is brief 117's own).
    BassCut,
    BassKill,
    LowPass2k,
    Broadcast,
    /// A stage of the broadcast processing alone, or the chain without its
    /// fast compressor (brief 128).
    BroadcastPart(BroadcastPart),
    Blend {
        partner_db: i32,
    },
    /// The partner at the excerpt's tempo, its beats on the excerpt's.
    Beatmatched {
        partner_db: i32,
    },
    /// The speed rises by `RAMP` over the excerpt from the panel's speed.
    /// In a longer play the rise falls on its middle `EXCERPT_SECONDS`,
    /// the speed held before and after it (brief 127).
    PitchRide,
    /// In a longer play, the same rise at the same rate over the whole
    /// play, so that its middle `EXCERPT_SECONDS` rise as `PitchRide`'s
    /// do (brief 127). Only a panel with lengths plays it.
    PitchRideThroughout,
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
    /// The needle jumps `seconds` of output forward (or back, when
    /// negative) at `at` seconds into the excerpt (brief 116).
    Skip {
        seconds: i32,
        at: u32,
    },
    /// A cue jump of `beats` beats of `BEAT_SECONDS` forward or back at
    /// `at` seconds.
    Cue {
        beats: i32,
        at: u32,
    },
    /// The `beats` beats before `at` seconds played `times` times in all,
    /// then the play goes on from `at`.
    Loop {
        beats: u32,
        times: u32,
        at: u32,
    },
    /// A play of `seconds` seconds placed in silence of the excerpt's
    /// length, at an offset under one window drawn from the panel's seed
    /// and the excerpt (`brief_offset`).
    Brief {
        seconds: u32,
    },
    /// The excerpt up to `at` seconds, then the partner from its start
    /// at the same speed, unmatched: a cut to another record.
    Cut {
        at: u32,
    },
    /// A play of `tenths` tenths of a second between two stretches of the
    /// partner, a recording the index leaves out (brief 129; tenths from
    /// brief 137): the partner from its start for `AMID_LEAD_SECONDS` plus
    /// an offset under one window (`brief_offset`), the play, then the
    /// partner from `AMID_TAIL_FROM_SECONDS` after its start for
    /// `AMID_TAIL_SECONDS`. Joined as `join` says.
    Amid {
        tenths: u32,
        join: Join,
    },
    /// A needle skip at the place and in the direction the excerpt's own
    /// `breaks` give (brief 124).
    DrawnSkip,
    /// A cue jump of the length and at the place the excerpt's own
    /// `breaks` give.
    DrawnCue,
}

/// How a play between stretches of another recording meets them.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Join {
    Cut,
    /// Linear crossfades of `AMID_FADE_SECONDS` over the play's first and
    /// last seconds.
    Fade,
}

impl Join {
    fn name(self) -> &'static str {
        match self {
            Join::Cut => "cut",
            Join::Fade => "fade",
        }
    }

    fn overlap_seconds(self) -> f64 {
        match self {
            Join::Cut => 0.0,
            Join::Fade => AMID_FADE_SECONDS,
        }
    }
}

/// A beat at 174 beats per minute, a drum & bass tempo, in seconds of
/// output: cue jumps and loops are counted in it.
pub const BEAT_SECONDS: f64 = 60.0 / 174.0;

/// The longest brief play: one that fits whole after an offset of up to a
/// window (`brief_offset`).
const MOST_BRIEF_SECONDS: u32 = 20;

/// A play between stretches of another recording (`Condition::Amid`):
/// the longest play, the lead before the offset, the tail and where it
/// starts in the partner, and the crossfade.
/// The longest play between recordings, in tenths of a second.
const MOST_AMID_TENTHS: u32 = 450;
pub const AMID_LEAD_SECONDS: f64 = 5.0;
pub const AMID_TAIL_SECONDS: f64 = 5.0;
pub const AMID_TAIL_FROM_SECONDS: f64 = 20.0;
pub const AMID_FADE_SECONDS: f64 = 3.0;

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
        let at = |rest: &str, unit: &str| -> Option<(i32, u32)> {
            let (amount, at) = rest.split_once(unit)?;
            let at = at.strip_prefix("-at")?.strip_suffix('s')?.parse().ok()?;
            let amount = amount
                .starts_with(['+', '-'])
                .then(|| amount.parse().ok())??;
            (amount != 0 && at > 0 && f64::from(at) < EXCERPT_SECONDS).then_some((amount, at))
        };
        let looped = |rest: &str| -> Option<Condition> {
            let (beats, rest) = rest.split_once("bx")?;
            let (times, at) = rest.split_once("-at")?;
            let condition = Condition::Loop {
                beats: beats.parse().ok()?,
                times: times.parse().ok()?,
                at: at.strip_suffix('s')?.parse().ok()?,
            };
            let Condition::Loop { beats, times, at } = condition else {
                return None;
            };
            let length = f64::from(beats) * BEAT_SECONDS;
            (beats > 0
                && times > 1
                && length <= f64::from(at)
                && f64::from(at) + f64::from(times - 1) * length < EXCERPT_SECONDS)
                .then_some(condition)
        };
        let part = BroadcastPart::ALL
            .into_iter()
            .find(|part| part.name() == name);
        let parsed = match name {
            "control" => Some(Condition::Control),
            "clipping-12db" => Some(Condition::Clipping),
            "high-pass-1khz" => Some(Condition::HighPass),
            "bass-cut-250hz" => Some(Condition::BassCut),
            "bass-kill-26db" => Some(Condition::BassKill),
            "low-pass-2khz" => Some(Condition::LowPass2k),
            "broadcast" => Some(Condition::Broadcast),
            _ if part.is_some() => part.map(Condition::BroadcastPart),
            "pitch-ride-2pct" => Some(Condition::PitchRide),
            "pitch-ride-2pct-throughout" => Some(Condition::PitchRideThroughout),
            "needle-skip-2s" => Some(Condition::NeedleSkip),
            "skip2s-drawn" => Some(Condition::DrawnSkip),
            "cue-drawn" => Some(Condition::DrawnCue),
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
                .or_else(|| percent("speed").map(|percent| Condition::Turntable { percent }))
                // A jump back lands inside the excerpt's render.
                .or_else(|| {
                    name.strip_prefix("skip")
                        .and_then(|rest| at(rest, "s"))
                        .filter(|&(seconds, at)| -seconds <= at as i32)
                        .map(|(seconds, at)| Condition::Skip { seconds, at })
                })
                .or_else(|| {
                    name.strip_prefix("cue")
                        .and_then(|rest| at(rest, "b"))
                        .filter(|&(beats, at)| -f64::from(beats) * BEAT_SECONDS <= f64::from(at))
                        .map(|(beats, at)| Condition::Cue { beats, at })
                })
                .or_else(|| name.strip_prefix("loop").and_then(looped))
                .or_else(|| {
                    name.strip_prefix("cut-at")
                        .and_then(|rest| rest.strip_suffix('s'))
                        .and_then(|at| at.parse().ok())
                        .filter(|&at: &u32| at > 0 && f64::from(at) < EXCERPT_SECONDS)
                        .map(|at| Condition::Cut { at })
                })
                .or_else(|| {
                    let (seconds, join) = name.strip_prefix("amid")?.split_once("s-")?;
                    let join = [Join::Cut, Join::Fade]
                        .into_iter()
                        .find(|candidate| candidate.name() == join)?;
                    amid_tenths(seconds)
                        // A faded play holds both crossfades and a second
                        // at full level.
                        .filter(|&tenths| {
                            let least = 10 * (2 * join.overlap_seconds() as u32 + 1);
                            (least..=MOST_AMID_TENTHS).contains(&tenths)
                        })
                        .map(|tenths| Condition::Amid { tenths, join })
                })
                .or_else(|| {
                    name.strip_prefix("brief")
                        .and_then(|rest| rest.strip_suffix('s'))
                        .and_then(|seconds| seconds.parse().ok())
                        .filter(|&seconds: &u32| (1..=MOST_BRIEF_SECONDS).contains(&seconds))
                        .map(|seconds| Condition::Brief { seconds })
                }),
        };
        parsed.ok_or_else(|| {
            format!(
                "no condition {name}: the panel plays control, clipping-12db, high-pass-1khz, bass-cut-250hz, bass-kill-26db, low-pass-2khz, broadcast, blend-<level>db and beatmatched-<level>db (the partner's level relative to the excerpt's at most 0), pitch-ride-2pct, pitch-ride-2pct-throughout (in a panel with lengths), pink-noise-snr-<level>db, needle-skip-2s, and key-lock<+-n>pct and speed<+-n>pct at their own speed (`robust`'s names); skip<+-n>s-at<t>s, cue<+-n>b-at<t>s, loop<n>bx<k>-at<t>s, brief<n>s and cut-at<t>s (brief 116); skip2s-drawn and cue-drawn (brief 124); broadcast-slow-compressor, broadcast-fast-compressor, broadcast-limiter and broadcast-without-fast (brief 128); amid<n>s-cut (1-45 s) and amid<n>s-fade (7-45 s), n whole seconds or with one decimal (briefs 129 and 137)"
            )
        })
    }

    pub fn name(self) -> String {
        match self {
            Condition::Control => String::from("control"),
            Condition::Clipping => String::from("clipping-12db"),
            Condition::HighPass => String::from("high-pass-1khz"),
            Condition::BassCut => String::from("bass-cut-250hz"),
            Condition::BassKill => String::from("bass-kill-26db"),
            Condition::LowPass2k => String::from("low-pass-2khz"),
            Condition::Broadcast => String::from("broadcast"),
            Condition::BroadcastPart(part) => part.name().to_owned(),
            Condition::Blend { partner_db } => format!("blend-{partner_db}db"),
            Condition::Beatmatched { partner_db } => format!("beatmatched-{partner_db}db"),
            Condition::PitchRide => String::from("pitch-ride-2pct"),
            Condition::PitchRideThroughout => String::from("pitch-ride-2pct-throughout"),
            Condition::PinkNoise { snr_db } => format!("pink-noise-snr-{snr_db}db"),
            Condition::NeedleSkip => String::from("needle-skip-2s"),
            Condition::KeyLock { percent } => format!("key-lock{percent:+}pct"),
            Condition::Turntable { percent } => format!("speed{percent:+}pct"),
            Condition::Skip { seconds, at } => format!("skip{seconds:+}s-at{at}s"),
            Condition::Cue { beats, at } => format!("cue{beats:+}b-at{at}s"),
            Condition::Loop { beats, times, at } => format!("loop{beats}bx{times}-at{at}s"),
            Condition::Brief { seconds } => format!("brief{seconds}s"),
            Condition::Cut { at } => format!("cut-at{at}s"),
            Condition::Amid { tenths, join } => match tenths % 10 {
                0 => format!("amid{}s-{}", tenths / 10, join.name()),
                tenth => format!("amid{}.{tenth}s-{}", tenths / 10, join.name()),
            },
            Condition::DrawnSkip => String::from("skip2s-drawn"),
            Condition::DrawnCue => String::from("cue-drawn"),
        }
    }

    /// For the conditions that cut and join the record (brief 116): the
    /// stretches of a longer render, each its start and length in seconds
    /// of output, that make the excerpt one after another.
    fn spliced(self) -> Option<Vec<(f64, f64)>> {
        let jump = |jump: f64, at: u32| jumped(jump, f64::from(at));
        match self {
            Condition::Skip { seconds, at } => Some(jump(f64::from(seconds), at)),
            Condition::Cue { beats, at } => Some(jump(f64::from(beats) * BEAT_SECONDS, at)),
            Condition::Loop { beats, times, at } => {
                let (at, length) = (f64::from(at), f64::from(beats) * BEAT_SECONDS);
                let mut stretches = vec![(0.0, at)];
                stretches.extend((1..times).map(|_| (at - length, length)));
                let looped = f64::from(times - 1) * length;
                stretches.push((at, EXCERPT_SECONDS - at - looped));
                Some(stretches)
            }
            _ => None,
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

    /// The FFmpeg filter of a filtered condition.
    fn filter(self) -> Option<&'static str> {
        match self {
            Condition::HighPass => Some(HIGH_PASS_1K),
            Condition::BassCut => Some(BASS_CUT_250),
            Condition::BassKill => Some(BASS_KILL),
            Condition::LowPass2k => Some(LOW_PASS_2K),
            Condition::Broadcast => Some(BROADCAST),
            Condition::BroadcastPart(part) => Some(part.filter()),
            _ => None,
        }
    }

    /// Whether the condition lasts the whole play, so that a longer play
    /// can hold it: not the breaks, brief plays and cuts, which are placed
    /// in 30 s.
    fn plays_longer(self) -> bool {
        !matches!(
            self,
            Condition::NeedleSkip
                | Condition::Skip { .. }
                | Condition::Cue { .. }
                | Condition::Loop { .. }
                | Condition::Brief { .. }
                | Condition::Amid { .. }
                | Condition::Cut { .. }
                | Condition::DrawnSkip
                | Condition::DrawnCue
        )
    }

    fn has_partner(self) -> bool {
        matches!(
            self,
            Condition::Blend { .. }
                | Condition::Beatmatched { .. }
                | Condition::Cut { .. }
                | Condition::Amid { .. }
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
/// The longest play a panel with lengths may hold.
const MOST_PLAY_SECONDS: f64 = 180.0;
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
        self.check_lengths(&conditions)?;
        if let Some(path) = self.excluded.iter().find(|path| !indexed.contains(*path)) {
            return Err(format!(
                "the panel leaves out {path}, which the collection does not index"
            ));
        }
        let blends = conditions.iter().any(|condition| condition.has_partner());
        let drawn = conditions
            .iter()
            .any(|condition| matches!(condition, Condition::DrawnSkip | Condition::DrawnCue));
        if let Some(excerpt) = self
            .excerpts
            .iter()
            .find(|excerpt| drawn && !excerpt.breaks.is_some_and(|breaks| breaks.check()))
        {
            return Err(format!(
                "excerpt {} has no drawn breaks inside its render",
                excerpt.number
            ));
        }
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

    /// Refuses lengths that are not whole seconds from `EXCERPT_SECONDS`
    /// to `MOST_PLAY_SECONDS` in rising order, a condition placed in 30 s
    /// in a panel with lengths, and a ride throughout the play that leaves
    /// the ladder's range or plays without lengths.
    fn check_lengths(&self, conditions: &[Condition]) -> Result<(), String> {
        let throughout = conditions.contains(&Condition::PitchRideThroughout);
        let Some(lengths) = &self.lengths_seconds else {
            if self.left_out_lengths_seconds.is_some() {
                return Err(String::from(
                    "the panel sets the left-out arms' lengths without its own",
                ));
            }
            if throughout {
                return Err(String::from(
                    "pitch-ride-2pct-throughout differs from pitch-ride-2pct only in a panel with lengths",
                ));
            }
            return Ok(());
        };
        for lengths in std::iter::once(lengths).chain(&self.left_out_lengths_seconds) {
            let whole = lengths.iter().all(|&seconds| {
                seconds.fract() == 0.0 && (EXCERPT_SECONDS..=MOST_PLAY_SECONDS).contains(&seconds)
            });
            if lengths.is_empty() || !whole || lengths.windows(2).any(|pair| pair[0] >= pair[1]) {
                return Err(format!(
                    "the panel's lengths {lengths:?} must be whole seconds from {EXCERPT_SECONDS} to {MOST_PLAY_SECONDS}, rising"
                ));
            }
        }
        if let Some(condition) = conditions
            .iter()
            .find(|condition| !condition.plays_longer())
        {
            return Err(format!(
                "the condition {} is placed in 30 s and cannot be played at the panel's lengths",
                condition.name()
            ));
        }
        let longest = self.longest_play_seconds();
        let rise = RAMP * 100.0 / EXCERPT_SECONDS;
        let lead = (longest - EXCERPT_SECONDS) / 2.0;
        if let Some(speed) = self.speeds_percent.iter().find(|&&speed| {
            throughout
                && ((speed - rise * lead).abs() > MOST_SPEED_PERCENT
                    || (speed + rise * (longest - lead)).abs() > MOST_SPEED_PERCENT)
        }) {
            return Err(format!(
                "a ride throughout {longest} s from the panel's speed {speed}% leaves +-{MOST_SPEED_PERCENT}%"
            ));
        }
        Ok(())
    }

    /// The lengths an excerpt of `arm` is played at.
    fn lengths_of(&self, arm: Arm) -> Vec<f64> {
        match (&self.lengths_seconds, &self.left_out_lengths_seconds) {
            (Some(_), Some(left_out)) if arm.left_out() => left_out.clone(),
            (Some(lengths), _) => lengths.clone(),
            (None, _) => vec![EXCERPT_SECONDS],
        }
    }

    /// The longest play of the panel, which every play of an excerpt is
    /// cut from.
    fn longest_play_seconds(&self) -> f64 {
        self.lengths_seconds
            .iter()
            .chain(&self.left_out_lengths_seconds)
            .flatten()
            .copied()
            .fold(EXCERPT_SECONDS, f64::max)
    }

    /// Where `render` lies in its excerpt's longest play, in a panel with
    /// lengths.
    fn longer_play(&self, render: &Render) -> Option<LongerPlay> {
        self.lengths_seconds.as_ref().map(|_| LongerPlay {
            seconds: render.seconds,
            longest: self.longest_play_seconds(),
        })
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
    /// condition's own speed alone where it sets one) and each of its
    /// arm's lengths, in that order, at
    /// `dir/<condition>/<number>-<speed>.mp3`, or
    /// `dir/<condition>/<number>-<speed>-<length>s.mp3` in a panel with
    /// lengths.
    pub fn renders(&self, dir: &Path) -> Result<Vec<Render>, String> {
        let conditions = self.conditions()?;
        let mut renders = Vec::new();
        for (excerpt, played) in self.excerpts.iter().enumerate() {
            for &condition in &conditions {
                let speeds = match condition.own_speed_percent() {
                    Some(speed) => vec![speed],
                    None => self.speeds_percent.clone(),
                };
                for speed_percent in speeds {
                    for seconds in self.lengths_of(played.arm) {
                        let speed = speed_name(speed_percent);
                        let file = match self.lengths_seconds {
                            None => format!("{excerpt:04}-{speed}.mp3"),
                            Some(_) => format!("{excerpt:04}-{speed}-{seconds:.0}s.mp3"),
                        };
                        renders.push(Render {
                            excerpt,
                            condition,
                            speed_percent,
                            seconds,
                            path: dir.join(condition.name()).join(file),
                        });
                    }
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
    /// The play's length.
    pub seconds: f64,
    pub path: PathBuf,
}

/// A play of `seconds` cut from the middle of the excerpt's longest play
/// (brief 127).
#[derive(Debug, Clone, Copy, PartialEq)]
struct LongerPlay {
    seconds: f64,
    longest: f64,
}

impl LongerPlay {
    /// Where the middle `EXCERPT_SECONDS` of the longest play begin, which
    /// every shorter play holds.
    fn lead(self) -> f64 {
        (self.longest - EXCERPT_SECONDS) / 2.0
    }

    /// The play cut from `longest`, the longest play's samples; `None`
    /// when they end more than 0.5 s before it does.
    fn cut(self, longest: &[f32]) -> Option<Vec<f32>> {
        let rate = f64::from(render::RENDER_RATE);
        let index = |seconds: f64| (seconds * rate).round() as usize;
        let from = index((self.longest - self.seconds) / 2.0);
        let to = from + index(self.seconds);
        if to > longest.len() + index(0.5) {
            return None;
        }
        Some(longest[from.min(longest.len())..to.min(longest.len())].to_vec())
    }
}

/// The source time at output time `t` of a ride in a play whose middle
/// `EXCERPT_SECONDS` begin `lead` seconds in (brief 127): the speed is
/// `from` there and rises by `RAMP` over those seconds. `PitchRide` holds
/// the speed before and after them; `PitchRideThroughout` rises at the
/// same rate over the whole play, from `from - RAMP * lead / 30` (its
/// source time starts above 0 so that both rides reach the middle at the
/// same source time, `from * lead`). Source time is the speed integrated
/// over output time.
fn ride_source_time(condition: Condition, from: f64, lead: f64, t: f64) -> f64 {
    let rate = RAMP / EXCERPT_SECONDS;
    let since = t - lead;
    match condition {
        Condition::PitchRideThroughout => from * t + rate * since * since / 2.0,
        _ => {
            let rising = since.clamp(0.0, EXCERPT_SECONDS);
            let after = (since - EXCERPT_SECONDS).max(0.0);
            from * t + rate * rising * rising / 2.0 + RAMP * after
        }
    }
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
        Condition::PinkNoise { .. } | Condition::Brief { .. } | Condition::Amid { .. } => {
            panel.seed.map(|seed| seed ^ ((render.excerpt as u64) << 8))
        }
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
    if matches!(
        render.condition,
        Condition::Brief { .. } | Condition::Amid { .. }
    ) {
        let offset = noise_seed.map(brief_offset);
        steps.push_str(&format!(", placed at {offset:?} s"));
    }
    let drawn = excerpt
        .breaks
        .and_then(|breaks| breaks.spliced(render.condition));
    if matches!(render.condition, Condition::DrawnSkip | Condition::DrawnCue) {
        steps.push_str(&format!(", breaks {:?}", excerpt.breaks));
    }
    let longer = panel.longer_play(render);
    if let Some(play) = longer {
        steps.push_str(&format!(
            ", {} s from the middle of {} s",
            play.seconds, play.longest
        ));
    }
    // The longest play, which a shorter one is cut from.
    let seconds = longer.map_or(EXCERPT_SECONDS, |play| play.longest);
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
        let samples = match (render.condition, longer) {
            (Condition::PitchRide | Condition::PitchRideThroughout, Some(play)) => {
                let source_time = |t| ride_source_time(render.condition, speed, play.lead(), t);
                let needed = source_time(play.longest) + 1.0;
                let native = render_samples(&main, start, needed, Playback::Turntable(1.0), None)?;
                resampled_over(&native, play.longest, source_time)
            }
            (Condition::PitchRide, None) => {
                let needed = EXCERPT_SECONDS * (speed + RAMP / 2.0) + 1.0;
                let native = render_samples(&main, start, needed, Playback::Turntable(1.0), None)?;
                ramp(&native, speed, speed + RAMP)
            }
            (Condition::Brief { seconds }, _) => {
                let seed = noise_seed.ok_or("a brief play needs the panel's seed")?;
                let play = render_samples(&main, start, f64::from(seconds), playback, None)?;
                placed(&play, brief_offset(seed))
            }
            (Condition::Amid { tenths, join }, _) => {
                let seconds = f64::from(tenths) / 10.0;
                let seed = noise_seed.ok_or("a play between recordings needs the panel's seed")?;
                let (path, from) = partner
                    .as_ref()
                    .ok_or_else(|| format!("excerpt {} has no partner", render.excerpt))?;
                let at = AMID_LEAD_SECONDS + brief_offset(seed);
                let overlap = join.overlap_seconds();
                let play = render_samples(&main, start, seconds, playback, None)?;
                let lead = render_samples(path, *from, at + overlap, playback, None)?;
                let tail = render_samples(
                    path,
                    from + AMID_TAIL_FROM_SECONDS,
                    AMID_TAIL_SECONDS + overlap,
                    playback,
                    None,
                )?;
                amid(&lead, &play, &tail, at, overlap, seconds).ok_or_else(|| {
                    format!(
                        "excerpt {} or its partner decodes too short for {}",
                        render.excerpt,
                        render.condition.name()
                    )
                })?
            }
            (Condition::DrawnSkip | Condition::DrawnCue, _) => {
                let stretches = drawn
                    .ok_or_else(|| format!("excerpt {} has no drawn breaks", render.excerpt))?;
                spliced_render(&main, start, &stretches, playback, render)?
            }
            (condition, _) if condition.spliced().is_some() => {
                let stretches = condition.spliced().unwrap_or_default();
                spliced_render(&main, start, &stretches, playback, render)?
            }
            (Condition::NeedleSkip, _) => {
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
            (condition, _) => render_samples(&main, start, seconds, playback, condition.filter())?,
        };
        let label = format!("{} {:04}", render.condition.name(), render.excerpt);
        let samples = match (render.condition, &partner) {
            (Condition::Clipping, _) => clipped(&samples),
            (Condition::PinkNoise { snr_db }, _) => {
                let seed = noise_seed.ok_or("the noise condition needs the panel's seed")?;
                with_noise(&samples, f64::from(snr_db), &mut Rng::new(seed))
            }
            (Condition::Blend { partner_db }, Some((path, start))) => {
                let partner = render_samples(path, *start, seconds, playback, None)?;
                let partner = under_longer_play(partner, &samples, longer, &label)?;
                mixed(&samples, &partner, f64::from(partner_db))
            }
            (Condition::Beatmatched { partner_db }, Some((path, start))) => {
                let partner =
                    beatmatched_partner_over(&samples, (path, *start), speed, seconds, &label)?;
                let partner = under_longer_play(partner, &samples, longer, &label)?;
                mixed(&samples, &partner, f64::from(partner_db))
            }
            (Condition::Cut { at }, Some((path, start))) => {
                let at = f64::from(at);
                let partner = render_samples(path, *start, EXCERPT_SECONDS - at, playback, None)?;
                let rate = f64::from(render::RENDER_RATE);
                let cut = ((at * rate).round() as usize).min(samples.len());
                let mut samples = samples[..cut].to_vec();
                samples.extend_from_slice(&partner);
                samples
            }
            (
                Condition::Blend { .. } | Condition::Beatmatched { .. } | Condition::Cut { .. },
                None,
            ) => {
                return Err(format!(
                    "excerpt {} has no partner for the blend",
                    render.excerpt
                ));
            }
            _ => samples,
        };
        let samples = limited(samples);
        let samples = match longer {
            None => samples,
            Some(play) => play.cut(&samples).ok_or_else(|| {
                format!(
                    "excerpt {} decodes too short for a play of {} s",
                    render.excerpt, play.longest
                )
            })?,
        };
        encode(&samples, None, Encoding::Mp3(128), &render.path)
    })
}

/// A blend's partner in a longer play (brief 127): cut to the play's
/// length, so that its level is set from the audio mixed, and refused when
/// it ends more than 0.5 s early. A 30 s panel's partner is kept as it
/// always was.
fn under_longer_play(
    partner: Vec<f32>,
    play: &[f32],
    longer: Option<LongerPlay>,
    label: &str,
) -> Result<Vec<f32>, String> {
    if longer.is_none() {
        return Ok(partner);
    }
    let short = play.len().saturating_sub(partner.len());
    if short as f64 > 0.5 * f64::from(render::RENDER_RATE) {
        return Err(format!(
            "{label}: the partner decodes {:.1} s short of the play",
            short as f64 / f64::from(render::RENDER_RATE)
        ));
    }
    Ok(partner.into_iter().take(play.len()).collect())
}

/// Where a brief play starts in its excerpt, from the seed its render
/// takes (the panel's seed and the excerpt): uniform under one window, to
/// the millisecond.
pub fn brief_offset(seed: u64) -> f64 {
    let mut rng = Rng::new(seed ^ 0xb21e_f000);
    (rng.unit() * 10_000.0).floor() / 1000.0
}

fn spliced_render(
    main: &Path,
    start: f64,
    stretches: &[(f64, f64)],
    playback: Playback,
    render: &Render,
) -> Result<Vec<f32>, String> {
    let needed = stretches
        .iter()
        .map(|&(from, length)| from + length)
        .fold(0.0, f64::max);
    let longer = render_samples(main, start, needed, playback, None)?;
    joined(&longer, stretches).ok_or_else(|| {
        format!(
            "excerpt {} decodes too short for {}",
            render.excerpt,
            render.condition.name()
        )
    })
}

/// `play` placed `offset` seconds into silence of the excerpt's length,
/// cut at its end.
fn placed(play: &[f32], offset: f64) -> Vec<f32> {
    let rate = f64::from(render::RENDER_RATE);
    let length = (EXCERPT_SECONDS * rate).round() as usize;
    let from = ((offset * rate).round() as usize).min(length);
    let mut samples = vec![0.0; length];
    let fits = play.len().min(length - from);
    samples[from..from + fits].copy_from_slice(&play[..fits]);
    samples
}

/// The length of a play between recordings in tenths of a second, from
/// its name's whole seconds with at most one decimal (`22.1`); `None` for
/// any other form, so that each length has one name.
fn amid_tenths(seconds: &str) -> Option<u32> {
    let (whole, tenth) = match seconds.split_once('.') {
        Some((whole, tenth)) if tenth.len() == 1 && tenth != "0" => (whole, tenth),
        Some(_) => return None,
        None => (seconds, "0"),
    };
    let digits = |text: &str| !text.is_empty() && text.bytes().all(|byte| byte.is_ascii_digit());
    if !digits(whole) || !digits(tenth) || (whole.len() > 1 && whole.starts_with('0')) {
        return None;
    }
    whole
        .parse::<u32>()
        .ok()?
        .checked_mul(10)?
        .checked_add(tenth.parse::<u32>().ok()?)
}

/// `play` placed at `at` seconds between `lead` and `tail`, which it
/// meets by linear crossfades of `overlap` seconds inside its first and
/// last seconds (cuts when 0): the lead runs to `at + overlap`, the tail
/// starts `overlap` before the play ends. `None` when a piece is more than
/// 0.5 s shorter than it should be (the play `seconds` long).
fn amid(
    lead: &[f32],
    play: &[f32],
    tail: &[f32],
    at: f64,
    overlap: f64,
    seconds: f64,
) -> Option<Vec<f32>> {
    let rate = f64::from(render::RENDER_RATE);
    let index = |seconds: f64| (seconds * rate).round() as usize;
    let (from, fade) = (index(at), index(overlap));
    let short = |piece: &[f32], seconds: f64| piece.len() + index(0.5) < index(seconds);
    if short(lead, at + overlap)
        || short(play, seconds)
        || short(tail, AMID_TAIL_SECONDS + overlap)
        || play.len() < 2 * fade
    {
        return None;
    }
    let tail_from = from + play.len() - fade;
    let mut samples = vec![0.0_f32; tail_from + tail.len()];
    let rising = |i: usize| {
        if fade == 0 {
            1.0
        } else {
            i as f32 / fade as f32
        }
    };
    for (i, &sample) in lead.iter().enumerate().take(from + fade) {
        let gain = if i < from {
            1.0
        } else {
            1.0 - rising(i - from)
        };
        samples[i] += gain * sample;
    }
    for (i, &sample) in play.iter().enumerate() {
        let gain = rising(i.min(fade)).min(rising((play.len() - i).min(fade)));
        samples[from + i] += gain * sample;
    }
    for (i, &sample) in tail.iter().enumerate() {
        samples[tail_from + i] += rising(i.min(fade)) * sample;
    }
    Some(samples)
}

/// The `stretches` of `longer` (start and length in seconds) one after
/// another; `None` when `longer` ends more than 0.5 s before a stretch
/// does.
fn joined(longer: &[f32], stretches: &[(f64, f64)]) -> Option<Vec<f32>> {
    let rate = f64::from(render::RENDER_RATE);
    let index = |seconds: f64| (seconds * rate).round() as usize;
    let mut samples = Vec::new();
    for &(from, length) in stretches {
        let (start, end) = (index(from), index(from + length));
        if end > longer.len() + index(0.5) {
            return None;
        }
        samples.extend_from_slice(&longer[start.min(longer.len())..end.min(longer.len())]);
    }
    Some(samples)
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
    /// The lengths searched, when `--lengths` names a part of the panel's.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub lengths_searched: Option<Vec<f64>>,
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
    /// The play's length, in a panel with lengths (brief 127).
    #[serde(skip_serializing_if = "Option::is_none")]
    pub play_seconds: Option<f64>,
    /// The render searched, which names the query in `--chain-windows`'s
    /// lines.
    pub render: String,
    /// The query's analysis and search, decoding left out.
    pub search_seconds: f64,
    /// Every detection, strongest first, as the search returns them.
    pub detections: Vec<PanelDetection>,
    /// With `--pool-breaks`: the pooled plays (`pool_breaks.rs`).
    #[serde(skip_serializing_if = "Option::is_none")]
    pub pooled: Option<Vec<crate::pool_breaks::Pooled>>,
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
    /// With `--overlapping-windows`, the windows starting every 5 s that
    /// level the evidence (ADR 0028).
    #[serde(skip_serializing_if = "Option::is_none")]
    pub overlapping: Option<crate::scoring::OverlappingWindows>,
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
            overlapping: crate::scoring::overlapping_record(&detection.evidence),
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
            play_seconds: panel.lengths_seconds.is_some().then_some(render.seconds),
            render: render.path.display().to_string(),
            search_seconds,
            detections,
            pooled: None,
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

/// The renders of `renders` whose play lasts one of the lengths `only`
/// names (all when it is empty), refusing a length the panel does not
/// play.
pub fn of_lengths<'a>(
    panel: &Panel,
    renders: Vec<&'a Render>,
    only: &[f64],
) -> Result<Vec<&'a Render>, String> {
    let played: Vec<f64> = panel
        .lengths_seconds
        .iter()
        .chain(&panel.left_out_lengths_seconds)
        .flatten()
        .copied()
        .collect();
    if let Some(seconds) = only.iter().find(|seconds| !played.contains(seconds)) {
        return Err(format!("the panel plays no length of {seconds} s"));
    }
    Ok(renders
        .into_iter()
        .filter(|render| only.is_empty() || only.contains(&render.seconds))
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
            lengths_seconds: None,
            left_out_lengths_seconds: None,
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
            breaks: None,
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
    fn the_conditions_of_brief_116_read_back_their_names() {
        for name in [
            "skip+2s-at9s",
            "skip-2s-at18s",
            "cue+16b-at12s",
            "cue-32b-at18s",
            "loop8bx2-at15s",
            "loop4bx4-at15s",
            "brief12s",
            "cut-at15s",
        ] {
            assert_eq!(Condition::parse(name).unwrap().name(), name);
        }
        for name in [
            "skip2s-at9s",
            "skip+0s-at9s",
            "skip+2s-at30s",
            "skip+2s-at0s",
            "cue+16b",
            "loop8bx1-at15s",
            "loop64bx2-at15s",
            "brief0s",
            "brief21s",
            "skip-20s-at12s",
            "cue-64b-at15s",
            "cut-at30s",
        ] {
            assert!(Condition::parse(name).is_err(), "{name}");
        }
    }

    #[test]
    fn a_splice_joins_its_stretches_into_the_excerpt() {
        let stretches = |name| Condition::parse(name).unwrap().spliced().unwrap();
        let total = |stretches: &[(f64, f64)]| stretches.iter().map(|s| s.1).sum::<f64>();

        assert_eq!(stretches("skip+2s-at9s"), vec![(0.0, 9.0), (11.0, 21.0)]);
        assert_eq!(stretches("skip-2s-at18s"), vec![(0.0, 18.0), (16.0, 12.0)]);
        let cue = stretches("cue-32b-at15s");
        assert!((cue[1].0 - (15.0 - 32.0 * BEAT_SECONDS)).abs() < 1e-9);
        let looped = stretches("loop8bx2-at15s");
        assert_eq!(looped.len(), 3);
        assert!((looped[1].0 - (15.0 - 8.0 * BEAT_SECONDS)).abs() < 1e-9);
        assert_eq!(looped[2].0, 15.0);
        for name in [
            "skip+2s-at9s",
            "cue-32b-at15s",
            "loop8bx2-at15s",
            "loop4bx4-at15s",
        ] {
            assert!(
                (total(&stretches(name)) - EXCERPT_SECONDS).abs() < 1e-9,
                "{name}"
            );
        }
        assert!(Condition::Control.spliced().is_none());
        assert!(Condition::NeedleSkip.spliced().is_none());
    }

    #[test]
    fn the_broadcast_parts_read_back_their_names_and_filter_their_stage() {
        for part in BroadcastPart::ALL {
            let condition = Condition::parse(part.name()).unwrap();
            assert_eq!(condition, Condition::BroadcastPart(part));
            assert_eq!(condition.name(), part.name());
            assert_eq!(condition.filter(), Some(part.filter()));
        }
        assert_eq!(Condition::Broadcast.filter(), Some(BROADCAST));
        assert!(Condition::parse("broadcast-codec").is_err());
    }

    #[test]
    fn drawn_breaks_splice_at_the_excerpts_own_place() {
        for name in ["skip2s-drawn", "cue-drawn"] {
            assert_eq!(Condition::parse(name).unwrap().name(), name);
        }
        let breaks = DrawnBreaks {
            skip: DrawnSkip {
                at: 7.25,
                seconds: -2.0,
            },
            cue: DrawnCue {
                at: 20.5,
                beats: 29,
            },
        };
        assert!(breaks.check());
        assert_eq!(
            breaks.spliced(Condition::DrawnSkip).unwrap(),
            vec![(0.0, 7.25), (5.25, 22.75)]
        );
        let cue = breaks.spliced(Condition::DrawnCue).unwrap();
        assert_eq!(cue[0], (0.0, 20.5));
        assert!((cue[1].0 - (20.5 + 29.0 * BEAT_SECONDS)).abs() < 1e-9);
        assert_eq!(cue[1].1, 9.5);
        assert!(breaks.spliced(Condition::Control).is_none());
        // A jump back past the excerpt's start, or a break at its end, is
        // refused.
        let mut back = breaks;
        back.cue.beats = -60;
        assert!(!back.check());
        let mut end = breaks;
        end.skip.at = EXCERPT_SECONDS;
        assert!(!end.check());
    }

    #[test]
    fn joined_stretches_take_their_samples_in_order() {
        let rate = render::RENDER_RATE as usize;
        let longer: Vec<f32> = (0..4 * rate).map(|i| (i / rate) as f32).collect();

        let joined = joined(&longer, &[(0.0, 1.0), (2.0, 1.0), (1.0, 1.0)]).unwrap();

        assert_eq!(joined.len(), 3 * rate);
        assert_eq!((joined[0], joined[rate], joined[2 * rate]), (0.0, 2.0, 1.0));
        assert!(super::joined(&longer, &[(3.0, 2.0)]).is_none());
    }

    #[test]
    fn a_play_between_recordings_reads_back_its_name() {
        for name in [
            "amid15s-cut",
            "amid25s-fade",
            "amid30s-cut",
            "amid22.1s-fade",
            "amid44.1s-cut",
            "amid45s-fade",
            "amid7s-fade",
        ] {
            assert_eq!(Condition::parse(name).unwrap().name(), name);
        }
        for name in [
            "amid0s-cut",
            "amid45.1s-fade",
            "amid6.9s-fade",
            "amid6s-fade",
            "amid20.0s-cut",
            "amid20.15s-cut",
            "amid020s-cut",
            "amid.5s-cut",
            "amid429496729.6s-cut",
            "amid20s-blend",
            "amid20s",
        ] {
            assert!(Condition::parse(name).is_err(), "{name}");
        }
        assert!(Condition::parse("amid20s-fade").unwrap().has_partner());
    }

    #[test]
    fn a_play_between_recordings_is_cut_or_faded_into_them() {
        let rate = render::RENDER_RATE as usize;
        let piece = |seconds: usize, value: f32| vec![value; seconds * rate];
        let cut = amid(
            &piece(7, 1.0),
            &piece(15, 2.0),
            &piece(5, 3.0),
            7.0,
            0.0,
            15.0,
        )
        .unwrap();
        assert_eq!(cut.len(), 27 * rate);
        assert_eq!(
            (
                cut[7 * rate - 1],
                cut[7 * rate],
                cut[22 * rate - 1],
                cut[22 * rate]
            ),
            (1.0, 2.0, 2.0, 3.0)
        );

        let faded = amid(
            &piece(10, 1.0),
            &piece(15, 1.0),
            &piece(8, 1.0),
            7.0,
            3.0,
            15.0,
        )
        .unwrap();
        assert_eq!(faded.len(), 27 * rate);
        // Equal pieces sum to the same level through both crossfades.
        assert!(faded.iter().all(|&sample| (sample - 1.0).abs() < 1e-4));
        let play_only = amid(
            &piece(10, 0.0),
            &piece(15, 1.0),
            &piece(8, 0.0),
            7.0,
            3.0,
            15.0,
        )
        .unwrap();
        assert_eq!(play_only[7 * rate], 0.0);
        assert!((play_only[8 * rate + rate / 2] - 0.5).abs() < 1e-3);
        assert_eq!(play_only[12 * rate], 1.0);
        assert!(
            amid(
                &piece(9, 1.0),
                &piece(15, 1.0),
                &piece(8, 1.0),
                7.0,
                3.0,
                15.0
            )
            .is_none()
        );
    }

    #[test]
    fn a_brief_play_sits_in_silence_at_its_offset() {
        let rate = f64::from(render::RENDER_RATE);
        let play = vec![1.0_f32; (12.0 * rate) as usize];
        let offset = brief_offset(2160);

        let samples = placed(&play, offset);

        assert!((0.0..10.0).contains(&offset));
        assert_eq!(samples.len(), (EXCERPT_SECONDS * rate) as usize);
        let first = samples.iter().position(|&s| s != 0.0).unwrap();
        assert_eq!(first, (offset * rate).round() as usize);
        assert_eq!(samples.iter().filter(|&&s| s != 0.0).count(), play.len());
        assert_ne!(brief_offset(2160), brief_offset(2161));
    }

    #[test]
    fn conditions_read_back_their_names() {
        for name in [
            "control",
            "clipping-12db",
            "high-pass-1khz",
            "bass-cut-250hz",
            "bass-kill-26db",
            "low-pass-2khz",
            "broadcast",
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

    fn with_lengths(mut panel: Panel, lengths: &[f64], left_out: Option<&[f64]>) -> Panel {
        panel.lengths_seconds = Some(lengths.to_vec());
        panel.left_out_lengths_seconds = left_out.map(<[f64]>::to_vec);
        panel
    }

    #[test]
    fn a_panel_with_lengths_plays_each_arm_at_its_own() {
        let panel = with_lengths(
            panel(
                &[B],
                vec![
                    excerpt(0, Arm::Present, A, C),
                    excerpt(1, Arm::Absent, B, D),
                ],
            ),
            &[30.0, 60.0, 90.0],
            Some(&[90.0]),
        );
        let renders = panel.renders(Path::new("/r")).unwrap();
        // Two conditions and two speeds: three lengths, then one.
        assert_eq!(renders.len(), 2 * 2 * 3 + 2 * 2);
        assert_eq!(renders[0].path, Path::new("/r/control/0000--5.00-30s.mp3"));
        assert_eq!(renders[2].path, Path::new("/r/control/0000--5.00-90s.mp3"));
        assert_eq!(renders[12].path, Path::new("/r/control/0001--5.00-90s.mp3"));
        assert_eq!(renders[12].seconds, 90.0);
        assert_eq!(panel.longest_play_seconds(), 90.0);

        let sixty = of_lengths(&panel, renders.iter().collect(), &[60.0]).unwrap();
        assert_eq!(sixty.len(), 4);
        assert!(sixty.iter().all(|render| render.seconds == 60.0));
        assert!(of_lengths(&panel, renders.iter().collect(), &[45.0]).is_err());
    }

    #[test]
    fn a_shorter_play_is_the_middle_of_a_longer_one() {
        let rate = f64::from(render::RENDER_RATE);
        let longest: Vec<f32> = (0..(90.0 * rate) as usize).map(|i| i as f32).collect();
        let play = |seconds| LongerPlay {
            seconds,
            longest: 90.0,
        };
        let thirty = play(30.0).cut(&longest).unwrap();
        let sixty = play(60.0).cut(&longest).unwrap();
        assert_eq!(thirty.len(), (30.0 * rate) as usize);
        assert_eq!(thirty[0], longest[(30.0 * rate) as usize]);
        assert_eq!(
            &sixty[(15.0 * rate) as usize..(45.0 * rate) as usize],
            &thirty[..]
        );
        assert_eq!(play(90.0).cut(&longest).unwrap(), longest);
        assert!(play(90.0).cut(&longest[..(89.0 * rate) as usize]).is_none());
    }

    #[test]
    fn both_rides_rise_alike_over_the_middle_of_the_play() {
        let (from, lead) = (0.97, 30.0);
        let held = |t| ride_source_time(Condition::PitchRide, from, lead, t);
        let throughout = |t| ride_source_time(Condition::PitchRideThroughout, from, lead, t);
        let speed = |f: &dyn Fn(f64) -> f64, t: f64| (f(t + 1e-4) - f(t - 1e-4)) / 2e-4;
        // The same source time and speeds over the middle 30 s.
        for t in [30.0, 40.0, 50.0, 60.0] {
            assert!((held(t) - throughout(t)).abs() < 1e-9, "{t}");
        }
        assert!((held(30.0) - from * 30.0).abs() < 1e-9);
        assert!((speed(&held, 45.0) - (from + RAMP / 2.0)).abs() < 1e-6);
        // Held before and after; rising at the same rate throughout.
        assert!((speed(&held, 10.0) - from).abs() < 1e-6);
        assert!((speed(&held, 80.0) - (from + RAMP)).abs() < 1e-6);
        assert!((speed(&throughout, 0.0) - (from - RAMP)).abs() < 1e-6);
        assert!((speed(&throughout, 90.0) - (from + 2.0 * RAMP)).abs() < 1e-6);
        assert!(throughout(0.0) > 0.0);
        // In a play of 30 s both are the 30 s panel's ride.
        let ramp = |t: f64| from * t + RAMP * t * t / (2.0 * EXCERPT_SECONDS);
        for t in [0.0, 12.5, 29.9] {
            assert!((ride_source_time(Condition::PitchRide, from, 0.0, t) - ramp(t)).abs() < 1e-9);
            assert!(
                (ride_source_time(Condition::PitchRideThroughout, from, 0.0, t) - ramp(t)).abs()
                    < 1e-9
            );
        }
    }

    #[test]
    fn lengths_are_checked_with_the_conditions_they_can_hold() {
        let all = indexed(&[A, B]);
        let two = || {
            panel(
                &[],
                vec![
                    excerpt(0, Arm::Present, A, B),
                    excerpt(1, Arm::Present, B, A),
                ],
            )
        };
        assert_eq!(with_lengths(two(), &[30.0, 60.0], None).check(&all), Ok(()));
        for lengths in [
            &[60.0, 30.0][..],
            &[30.0, 45.5],
            &[20.0],
            &[30.0, 200.0],
            &[],
        ] {
            assert!(
                with_lengths(two(), lengths, None)
                    .check(&all)
                    .unwrap_err()
                    .contains("whole seconds"),
                "{lengths:?}"
            );
        }
        let mut left_out_alone = two();
        left_out_alone.left_out_lengths_seconds = Some(vec![90.0]);
        assert!(left_out_alone.check(&all).is_err());

        let mut throughout = two();
        throughout.conditions = vec![String::from("pitch-ride-2pct-throughout")];
        assert!(
            throughout
                .check(&all)
                .unwrap_err()
                .contains("only in a panel with lengths")
        );
        let mut throughout = with_lengths(throughout, &[30.0, 60.0, 90.0], None);
        throughout.speeds_percent = vec![-3.0];
        assert_eq!(throughout.check(&all), Ok(()));
        // From -7%, the ride over 90 s would start at -9%.
        throughout.speeds_percent = vec![-7.0];
        assert!(throughout.check(&all).unwrap_err().contains("leaves"));

        let mut skip = with_lengths(two(), &[30.0, 60.0], None);
        skip.conditions = vec![String::from("needle-skip-2s")];
        assert!(skip.check(&all).unwrap_err().contains("placed in 30 s"));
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
