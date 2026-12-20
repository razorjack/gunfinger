//! The matcher the harness searches with, and opt-in changes to matching
//! under evaluation. They apply to every search the harness runs, and the
//! reports of anything but the default go to `reports/variant-<name>/`, so
//! that calibrate and regress read one matcher at a time.

use std::fmt;
use std::path::Path;

use gunfinger_core::confidence::{Pass, Rule, WindowRule};
use gunfinger_core::index::Index;
use gunfinger_core::profile::Profile;
use gunfinger_core::search::{
    Detection, Grid, Matcher, Options, SAME_SPEED_SHARE, SKIPPED_SHARE, SecondOverlap,
    SecondPassFit, Trace, search_signal_with, search_with, trace_with,
};
use gunfinger_core::spectrogram::Signal;
use gunfinger_core::speed::Rung;

use crate::fullest;
use crate::gap_search::{self, GapSearch};
use crate::set_aside;
use crate::stereo::{FrontEnd, QueryAudio};
use gunfinger_core::gap_search::GapJoin;

#[derive(clap::Args, Clone, Copy, PartialEq)]
pub struct Matching {
    /// Search with the single-pass matcher, the default before session 6:
    /// every posting list, one pass over the ladder, 200 hits in 3 windows.
    #[arg(long, global = true)]
    pub single_pass: bool,
    /// Empty this share of the fullest posting lists (0.01 is the fullest
    /// 1%), to measure what common hashes cost and contribute. With the
    /// default matcher the lists are emptied instead of set aside.
    #[arg(long, global = true, default_value_t = 0.0)]
    pub drop_fullest: f64,
    /// Set aside this share of the fullest posting lists from the first
    /// pass instead of the default 1% (0.01), so that only the cut moves:
    /// lists cross it as a change of the library makes them (ADR 0014,
    /// experiment 0242). Session 81's perturbation. Not used with
    /// `--set-aside-like` or `--rank-fullest-by`, which choose the lists
    /// themselves.
    #[arg(long, global = true, value_name = "SHARE", conflicts_with_all = ["single_pass", "drop_fullest"])]
    pub set_aside_share: Option<f64>,
    /// Set aside every list longer than this many postings (`set_aside`,
    /// brief 88), filled in from `--set-aside-from`.
    #[arg(skip)]
    pub set_aside_above: Option<u32>,
    /// The second pass measures each stretch of a few windows again at its
    /// own speed when it drifts from the fitted one.
    #[arg(long, global = true, conflicts_with = "single_pass")]
    pub speed_per_stretch: bool,
    /// Detections' boundaries leave out weak windows at either end.
    #[arg(long, global = true)]
    pub trim_ends: bool,
    /// After the second pass, a detection that overlaps a stronger one of
    /// the same asset is dropped whatever their speeds: the default before
    /// ADR 0021, which drops one side of a pitch ride (experiment 0175).
    #[arg(long, global = true, conflicts_with = "single_pass")]
    pub overlap_by_spans: bool,
    /// After the second pass, detections of one asset overlap only where
    /// their first-pass chains do, so that both sides of a pitch ride are
    /// kept (experiment 0178).
    #[arg(long, global = true, conflicts_with_all = ["single_pass", "overlap_by_spans"])]
    pub overlap_by_chains: bool,
    /// After the second pass, detections of one asset whose fitted speeds
    /// differ by more than this share do not overlap. The default is 0.006
    /// (0.6%, ADR 0021); this measures another.
    #[arg(long, global = true, value_name = "SHARE", conflicts_with_all = ["single_pass", "overlap_by_spans", "overlap_by_chains"])]
    pub apart_in_speed: Option<f64>,
    /// How audio is analysed (`stereo::FrontEnd`): the downmix, or both
    /// channels' powers added, for queries alone or for queries and
    /// records (a store built by `variant-store`). `robust`, `scan`,
    /// `mixes`, `recall`, `shared` and `variant-store` take it.
    #[arg(long, global = true, value_enum, default_value_t = FrontEnd::Downmix)]
    pub front_end: FrontEnd,
    /// The alignment the second pass measures each candidate of 80 hits or
    /// more at (`SecondPassFit`): the chain's speed (the default), the best
    /// of a grid within 0.4% (`grid`), the grid chosen on alternate windows
    /// and counted on the others (`cross`), or a fit iterated on the hits
    /// (`iterated`), or that fit only where the chain's speed is the mean
    /// of its rungs (`iterated-short`). Experiments 0251-0253 and
    /// session 81's.
    #[arg(long, global = true, value_enum, default_value_t = Fit::ChainSpeed, conflicts_with_all = ["single_pass", "speed_per_stretch"])]
    pub second_pass_fit: Fit,
    /// After the search, search the stretches without a confident match
    /// again on the K rungs past either end of each ladder searched (the
    /// rungs `--extra-rungs K` would add) and no other, padded by a window
    /// either side (`gap_search`, brief 84).
    #[arg(long, global = true, value_name = "K", default_value_t = 0)]
    pub gap_rungs: u32,
    /// With `--ladder turntable`: after the search, search the stretches
    /// without a confident match again on the key-locked rungs at the
    /// ladder's tempos (`gap_search`, brief 84).
    #[arg(long, global = true)]
    pub gap_key_lock: bool,
    /// The default matcher without its second pass: the first pass's
    /// detections, set-aside lists and links as the default's, judged on
    /// the first pass's scale (`Pass::Ladder`, 200 hits in 3 windows), an
    /// arm of session 146's ablation.
    #[arg(long, global = true, conflicts_with_all = ["single_pass", "speed_per_stretch", "trim_ends", "overlap_by_spans", "overlap_by_chains", "apart_in_speed", "second_pass_fit"])]
    pub first_pass_only: bool,
    /// With `--gap-rungs` or `--gap-key-lock`: how the detections over the
    /// gaps join the first search's (`GapJoin`): `hits`, strongest first
    /// by hits (session 84's join), or `confident-first`, confident
    /// detections first (the join of `identify --playback gaps`, ADR 0029).
    #[arg(long, global = true, value_enum, default_value_t = Join::Hits)]
    pub gap_join: Join,
    /// The second pass also counts each candidate's hits in the windows
    /// starting 5 s later, and a detection is levelled by a rule of one
    /// search (ADR 0028, brief 148): V3 at 200 or 242 distinct hits in 3
    /// windows of both grids, the shifted decision at 240 (L2r) or 240 hits
    /// in 2 windows (W2). Only with the default matcher's measurement.
    /// `identify --window-rule` offers `shifted` (L2r) only; the other
    /// values stay for the experiments that measured them (0900-0941).
    #[arg(long, global = true, value_enum, conflicts_with_all = ["single_pass", "speed_per_stretch", "first_pass_only"])]
    pub window_rule: Option<WindowRuleChoice>,
}

/// `--gap-join`'s values, one per `GapJoin`.
#[derive(clap::ValueEnum, Clone, Copy, Debug, PartialEq, Eq)]
pub enum Join {
    Hits,
    ConfidentFirst,
}

impl Join {
    fn gap_join(self) -> GapJoin {
        match self {
            Join::Hits => GapJoin::Hits,
            Join::ConfidentFirst => GapJoin::ConfidentFirst,
        }
    }
}

/// `--window-rule`'s values.
#[derive(clap::ValueEnum, Clone, Copy, Debug, PartialEq, Eq)]
pub enum WindowRuleChoice {
    #[value(name = "overlapping-200")]
    Overlapping200,
    #[value(name = "overlapping-242")]
    Overlapping242,
    #[value(name = "shifted-240")]
    Shifted240,
    #[value(name = "two-windows-240")]
    TwoWindows240,
}

impl WindowRuleChoice {
    pub fn rule(self) -> WindowRule {
        match self {
            WindowRuleChoice::Overlapping200 => WindowRule::OVERLAPPING_MATCHED,
            WindowRuleChoice::Overlapping242 => WindowRule::OVERLAPPING_ABOVE_STRANGERS,
            WindowRuleChoice::Shifted240 => WindowRule::Shifted,
            WindowRuleChoice::TwoWindows240 => WindowRule::TwoWindows,
        }
    }

    /// The reports' name.
    pub fn name(self) -> &'static str {
        match self {
            WindowRuleChoice::Overlapping200 => "overlapping-200",
            WindowRuleChoice::Overlapping242 => "overlapping-242",
            WindowRuleChoice::Shifted240 => "shifted-240",
            WindowRuleChoice::TwoWindows240 => "two-windows-240",
        }
    }
}

/// `--second-pass-fit`'s values, one per `SecondPassFit`.
#[derive(clap::ValueEnum, Clone, Copy, Debug, PartialEq, Eq)]
pub enum Fit {
    ChainSpeed,
    Grid,
    Cross,
    Iterated,
    IteratedShort,
}

impl Fit {
    fn second_pass_fit(self) -> SecondPassFit {
        match self {
            Fit::ChainSpeed => SecondPassFit::ChainSpeed,
            Fit::Grid => SecondPassFit::BestOfGrid,
            Fit::Cross => SecondPassFit::CrossFitted,
            Fit::Iterated => SecondPassFit::Iterated,
            Fit::IteratedShort => SecondPassFit::IteratedShortChains,
        }
    }

    /// The reports directory's part; `None` for the default.
    fn name(self) -> Option<&'static str> {
        match self {
            Fit::ChainSpeed => None,
            Fit::Grid => Some("fit-grid"),
            Fit::Cross => Some("fit-cross"),
            Fit::Iterated => Some("fit-iterated"),
            Fit::IteratedShort => Some("fit-iterated-short"),
        }
    }
}

/// Baselines' provenance records this (`provenance.json`, "matching"):
/// the derived form, with `set_aside_share` and the search over the gaps
/// only when they are given, so that baselines written before they existed
/// still compare.
impl fmt::Debug for Matching {
    fn fmt(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
        // Destructured, so that a field added later must be written here.
        let Matching {
            single_pass,
            drop_fullest,
            set_aside_share,
            set_aside_above,
            speed_per_stretch,
            trim_ends,
            overlap_by_spans,
            overlap_by_chains,
            apart_in_speed,
            front_end,
            second_pass_fit,
            gap_rungs,
            gap_key_lock,
            gap_join,
            window_rule,
            first_pass_only,
        } = self;
        let mut fields = formatter.debug_struct("Matching");
        fields
            .field("single_pass", single_pass)
            .field("drop_fullest", drop_fullest);
        if let Some(share) = set_aside_share {
            fields.field("set_aside_share", share);
        }
        if let Some(postings) = set_aside_above {
            fields.field("set_aside_above", postings);
        }
        fields
            .field("speed_per_stretch", speed_per_stretch)
            .field("trim_ends", trim_ends)
            .field("overlap_by_spans", overlap_by_spans)
            .field("overlap_by_chains", overlap_by_chains)
            .field("apart_in_speed", apart_in_speed)
            .field("front_end", front_end)
            .field("second_pass_fit", second_pass_fit);
        if *gap_rungs > 0 {
            fields.field("gap_rungs", gap_rungs);
        }
        if *gap_key_lock {
            fields.field("gap_key_lock", gap_key_lock);
        }
        if *gap_join != Join::Hits {
            fields.field("gap_join", gap_join);
        }
        if let Some(rule) = window_rule {
            fields.field("window_rule", rule);
        }
        if *first_pass_only {
            fields.field("first_pass_only", first_pass_only);
        }
        fields.finish()
    }
}

impl Matching {
    pub fn check(&self) -> Result<(), String> {
        if !(0.0..1.0).contains(&self.drop_fullest) {
            return Err(String::from("--drop-fullest is a share below 1"));
        }
        if self
            .apart_in_speed
            .is_some_and(|share| !(share > 0.0 && share < 1.0))
        {
            return Err(String::from("--apart-in-speed is a share between 0 and 1"));
        }
        if self
            .set_aside_share
            .is_some_and(|share| !(share > 0.0 && share < 1.0))
        {
            return Err(String::from("--set-aside-share is a share between 0 and 1"));
        }
        if self.set_aside_share == Some(SKIPPED_SHARE) {
            return Err(format!(
                "--set-aside-share {SKIPPED_SHARE} is the default; leave the option out"
            ));
        }
        if self.gap_join != Join::Hits && self.gap_search().is_off() {
            return Err(String::from(
                "--gap-join chooses how a search over the gaps joins: give --gap-rungs or --gap-key-lock",
            ));
        }
        if self.window_rule.is_some()
            && (self.single_pass
                || self.speed_per_stretch
                || self.second_pass_fit != Fit::ChainSpeed)
        {
            return Err(String::from(
                "--window-rule counts the default matcher's measurement only: no --single-pass, --speed-per-stretch or --second-pass-fit",
            ));
        }
        if self.apart_in_speed == Some(SAME_SPEED_SHARE) {
            return Err(format!(
                "--apart-in-speed {SAME_SPEED_SHARE} is the default; leave the option out"
            ));
        }
        Ok(())
    }

    pub fn matcher(&self) -> Matcher {
        if self.single_pass {
            Matcher::SinglePass
        } else {
            Matcher::Fitted
        }
    }

    /// The reports directory's name; `None` for the default matcher.
    pub fn name(&self) -> Option<String> {
        let mut parts = Vec::new();
        if self.single_pass {
            parts.push(String::from("single-pass"));
        }
        if self.drop_fullest > 0.0 {
            parts.push(format!("drop-{}", self.drop_fullest));
        }
        if let Some(share) = self.set_aside_share {
            parts.push(format!("set-aside-{share}"));
        }
        if let Some(postings) = self.set_aside_above {
            parts.push(format!("set-aside-above-{postings}"));
        }
        if self.speed_per_stretch {
            parts.push(String::from("stretch"));
        }
        if self.trim_ends {
            parts.push(String::from("trim"));
        }
        if self.overlap_by_spans {
            parts.push(String::from("spans"));
        }
        if self.overlap_by_chains {
            parts.push(String::from("chains"));
        }
        if let Some(share) = self.apart_in_speed {
            parts.push(format!("apart-{share}"));
        }
        if self.front_end != FrontEnd::Downmix {
            parts.push(self.front_end.name().to_owned());
        }
        if let Some(fit) = self.second_pass_fit.name() {
            parts.push(fit.to_owned());
        }
        if self.gap_rungs > 0 {
            parts.push(format!("gap-rungs-{}", self.gap_rungs));
        }
        if self.gap_key_lock {
            parts.push(String::from("gap-key-lock"));
        }
        if self.gap_join != Join::Hits {
            parts.push(self.gap_join.gap_join().name().to_owned());
        }
        if let Some(rule) = self.window_rule {
            parts.push(rule.name().to_owned());
        }
        if self.first_pass_only {
            parts.push(String::from("first-pass-only"));
        }
        (!parts.is_empty()).then(|| parts.join("-"))
    }

    /// How `--set-aside-like` chooses the lists it compares.
    pub fn cut(&self) -> fullest::Cut {
        self.set_aside_above
            .map_or(fullest::Cut::Share(SKIPPED_SHARE), fullest::Cut::Above)
    }

    pub fn options(&self) -> Options {
        let matcher = self.matcher().options();
        Options {
            second_pass: matcher.second_pass && !self.first_pass_only,
            speed_per_stretch: self.speed_per_stretch,
            trim_weak_ends: self.trim_ends,
            second_overlap: self.second_overlap().unwrap_or(matcher.second_overlap),
            second_pass_fit: self.second_pass_fit.second_pass_fit(),
            window_rule: self.window_rule.map(WindowRuleChoice::rule),
            ..matcher
        }
    }

    /// The opt-in second suppression, if one is chosen.
    fn second_overlap(&self) -> Option<SecondOverlap> {
        if self.overlap_by_spans {
            Some(SecondOverlap::Spans)
        } else if self.overlap_by_chains {
            Some(SecondOverlap::Chains)
        } else {
            self.apart_in_speed.map(SecondOverlap::SpansAtSpeed)
        }
    }

    pub fn index(&self, index: Index) -> Index {
        if self.drop_fullest > 0.0 {
            index.without_fullest(self.drop_fullest)
        } else if let Some(share) = self.set_aside_share {
            index.skipping_fullest(share)
        } else if let Some(postings) = self.set_aside_above {
            set_aside::skipping_above(index, postings)
        } else {
            self.matcher().index(index)
        }
    }

    pub fn search(
        &self,
        index: &Index,
        samples: &[f32],
        profile: &Profile,
        ladder: &[Rung],
        jobs: usize,
    ) -> Vec<Detection> {
        let first = search_with(index, samples, profile, ladder, jobs, self.options());
        self.over_gaps(index, Signal::Mono(samples), profile, ladder, jobs, first)
    }

    /// Like `search`, with the windows of the second grid (`Grid::Second`,
    /// the removed `identify --shifted-windows`, ADR 0027): the same peaks,
    /// the windows shifted by half a window.
    pub fn search_on_second_grid(
        &self,
        index: &Index,
        samples: &[f32],
        profile: &Profile,
        ladder: &[Rung],
        jobs: usize,
    ) -> Vec<Detection> {
        let options = Options {
            grid: Grid::Second,
            ..self.options()
        };
        let first = search_with(index, samples, profile, ladder, jobs, options);
        self.over_gaps(index, Signal::Mono(samples), profile, ladder, jobs, first)
    }

    /// The profile of the records searched and of the search's analysis.
    pub fn profile(&self) -> Profile {
        self.front_end.profile()
    }

    /// The file at `path` as the front end searches it.
    pub fn decode_query(&self, path: &Path) -> Result<QueryAudio, String> {
        self.front_end
            .decode_query(path, self.profile().sample_rate)
    }

    /// Like `search`, for audio of the front end's.
    pub fn search_audio(
        &self,
        index: &Index,
        audio: &QueryAudio,
        ladder: &[Rung],
        jobs: usize,
    ) -> Vec<Detection> {
        let profile = self.profile();
        let first = search_signal_with(
            index,
            audio.signal(),
            &profile,
            ladder,
            jobs,
            self.options(),
        );
        self.over_gaps(index, audio.signal(), &profile, ladder, jobs, first)
    }

    /// What is searched over the gaps (`--gap-rungs`, `--gap-key-lock`).
    pub fn gap_search(&self) -> GapSearch {
        GapSearch {
            extra_rungs: self.gap_rungs,
            key_lock: self.gap_key_lock,
            join: self.gap_join.gap_join(),
        }
    }

    /// `first`, the search's detections, joined with those of the search
    /// over its gaps, if one is chosen.
    fn over_gaps(
        &self,
        index: &Index,
        signal: Signal,
        profile: &Profile,
        ladder: &[Rung],
        jobs: usize,
        first: Vec<Detection>,
    ) -> Vec<Detection> {
        let search = gap_search::Search {
            index,
            profile,
            ladder,
            jobs,
            options: self.options(),
        };
        self.gap_search().search(&search, signal, first)
    }

    /// The first pass alone: the detections the second pass would measure
    /// again, with their first-pass evidence and each one's chain of lines.
    pub fn first_pass(
        &self,
        index: &Index,
        samples: &[f32],
        profile: &Profile,
        ladder: &[Rung],
        jobs: usize,
    ) -> Trace {
        let options = Options {
            second_pass: false,
            ..self.options()
        };
        trace_with(index, samples, profile, ladder, jobs, options, |_, _| {})
    }

    /// The thresholds its confident detections meet on the first grid's
    /// windows. With `--window-rule` the evidence carries its own counts
    /// and is levelled by that rule (`report_rule`); this is then the rule
    /// without the option.
    pub fn rule(&self) -> Rule {
        self.pass().rule()
    }

    /// The rule the NAS panel's and pieces' reports record: the window
    /// rule's, or the rule of the pass that judges the detections (the
    /// first pass's under `--first-pass-only`, session 146).
    pub fn report_rule(&self) -> String {
        match self.window_rule {
            Some(rule) => rule.rule().text(),
            None => self.rule().to_string(),
        }
    }

    pub fn pass(&self) -> Pass {
        if self.first_pass_only {
            Pass::Ladder
        } else {
            self.matcher().pass()
        }
    }
}

#[cfg(test)]
mod tests {
    use gunfinger_core::library::{Asset, Timestamp};
    use gunfinger_core::peaks::Peak;
    use gunfinger_core::store::{PeakRecord, RecordHeader};

    use super::*;

    #[test]
    fn each_window_rule_parses_by_its_report_name() {
        use clap::ValueEnum;
        for choice in WindowRuleChoice::value_variants() {
            assert_eq!(
                WindowRuleChoice::from_str(choice.name(), false),
                Ok(*choice)
            );
        }
    }
    use crate::fullest::set_aside_hashes;

    const DEFAULT: Matching = Matching {
        single_pass: false,
        drop_fullest: 0.0,
        set_aside_share: None,
        set_aside_above: None,
        speed_per_stretch: false,
        trim_ends: false,
        overlap_by_spans: false,
        overlap_by_chains: false,
        apart_in_speed: None,
        front_end: FrontEnd::Downmix,
        second_pass_fit: Fit::ChainSpeed,
        gap_rungs: 0,
        gap_key_lock: false,
        gap_join: Join::Hits,
        window_rule: None,
        first_pass_only: false,
    };

    #[test]
    fn first_pass_only_keeps_the_default_index_and_links_without_the_second_pass() {
        let first = Matching {
            first_pass_only: true,
            ..DEFAULT
        };

        assert_eq!(
            first.options(),
            Options {
                second_pass: false,
                ..DEFAULT.options()
            }
        );
        assert!(first.options().links.nearby_rungs);
        assert_eq!(first.matcher(), Matcher::Fitted);
        assert_eq!(first.pass(), Pass::Ladder);
        assert_eq!(first.rule(), Pass::Ladder.rule());
        assert_eq!(first.name().as_deref(), Some("first-pass-only"));
        assert!(format!("{first:?}").contains("first_pass_only: true"));
        assert!(!format!("{DEFAULT:?}").contains("first_pass"));
    }

    #[test]
    fn the_search_over_the_gaps_writes_its_own_reports_and_records_its_settings() {
        let rungs = Matching {
            gap_rungs: 2,
            ..DEFAULT
        };
        let key_lock = Matching {
            gap_key_lock: true,
            ..DEFAULT
        };

        assert!(DEFAULT.gap_search().is_off());
        assert_eq!(rungs.name().as_deref(), Some("gap-rungs-2"));
        assert_eq!(key_lock.name().as_deref(), Some("gap-key-lock"));
        assert_eq!(rungs.options(), DEFAULT.options());
        // Baselines written before the option still compare.
        assert!(!format!("{DEFAULT:?}").contains("gap"));
        assert!(format!("{rungs:?}").contains("gap_rungs: 2"));
        assert!(format!("{key_lock:?}").contains("gap_key_lock: true"));
        assert!(!format!("{key_lock:?}").contains("gap_join"));
    }

    #[test]
    fn the_join_of_identify_writes_its_own_reports_and_needs_a_search_over_the_gaps() {
        let product = Matching {
            gap_key_lock: true,
            gap_join: Join::ConfidentFirst,
            ..DEFAULT
        };
        let alone = Matching {
            gap_join: Join::ConfidentFirst,
            ..DEFAULT
        };

        assert_eq!(product.gap_search().join, GapJoin::ConfidentFirst);
        assert_eq!(
            product.name().as_deref(),
            Some("gap-key-lock-confident-first")
        );
        assert!(format!("{product:?}").contains("gap_join: ConfidentFirst"));
        assert!(product.check().is_ok());
        assert!(alone.check().is_err());
    }

    #[test]
    fn the_default_judges_overlap_at_one_speed_and_writes_the_default_reports() {
        assert_eq!(DEFAULT.options(), Matcher::Fitted.options());
        assert_eq!(
            DEFAULT.options().second_overlap,
            SecondOverlap::SpansAtSpeed(0.006)
        );
        assert_eq!(DEFAULT.name(), None);
    }

    #[test]
    fn overlap_by_spans_measures_the_rule_before_adr_0021_in_its_own_reports() {
        let spans = Matching {
            overlap_by_spans: true,
            ..DEFAULT
        };

        assert_eq!(spans.check(), Ok(()));
        assert_eq!(spans.options().second_overlap, SecondOverlap::Spans);
        assert_eq!(spans.name().as_deref(), Some("spans"));
    }

    #[test]
    fn apart_in_speed_judges_overlap_at_another_share_in_its_own_reports() {
        let apart = Matching {
            apart_in_speed: Some(0.004),
            ..DEFAULT
        };

        assert_eq!(apart.check(), Ok(()));
        assert_eq!(
            apart.options().second_overlap,
            SecondOverlap::SpansAtSpeed(0.004)
        );
        assert_eq!(apart.name().as_deref(), Some("apart-0.004"));
    }

    #[test]
    fn apart_in_speed_is_a_share_between_0_and_1_other_than_the_default() {
        for share in [0.0, 1.0, -0.006, 6.0, 0.006] {
            let apart = Matching {
                apart_in_speed: Some(share),
                ..DEFAULT
            };
            assert!(apart.check().is_err(), "{share}");
        }
    }

    #[test]
    fn the_power_sum_front_ends_write_their_own_reports_and_records() {
        let queries = Matching {
            front_end: FrontEnd::PowerSumQueries,
            ..DEFAULT
        };
        let both = Matching {
            front_end: FrontEnd::PowerSum,
            ..DEFAULT
        };

        assert_eq!(DEFAULT.profile(), Profile::CURRENT);
        assert_eq!(queries.name().as_deref(), Some("power-sum-queries"));
        assert_eq!(queries.profile(), Profile::CURRENT);
        assert_eq!(both.name().as_deref(), Some("power-sum"));
        assert_eq!(both.profile(), Profile::POWER_SUM);
        assert_eq!(both.options(), DEFAULT.options());
    }

    #[test]
    fn each_second_pass_fit_writes_its_own_reports_and_the_default_measures_at_the_chains_speed() {
        assert_eq!(DEFAULT.options().second_pass_fit, SecondPassFit::ChainSpeed);
        let fits = [
            (Fit::Grid, SecondPassFit::BestOfGrid, "fit-grid"),
            (Fit::Cross, SecondPassFit::CrossFitted, "fit-cross"),
            (Fit::Iterated, SecondPassFit::Iterated, "fit-iterated"),
            (
                Fit::IteratedShort,
                SecondPassFit::IteratedShortChains,
                "fit-iterated-short",
            ),
        ];
        for (fit, second_pass_fit, name) in fits {
            let variant = Matching {
                second_pass_fit: fit,
                ..DEFAULT
            };
            assert_eq!(variant.check(), Ok(()));
            assert_eq!(variant.options().second_pass_fit, second_pass_fit);
            assert_eq!(variant.name().as_deref(), Some(name));
            assert_eq!(
                Options {
                    second_pass_fit: SecondPassFit::ChainSpeed,
                    ..variant.options()
                },
                DEFAULT.options()
            );
        }
    }

    fn record(path: &str, bins: &[f32]) -> PeakRecord {
        PeakRecord {
            header: RecordHeader {
                profile: Profile::CURRENT.id(),
                source: Asset {
                    path: path.to_string(),
                    size: 1,
                    modified: Timestamp {
                        seconds: 0,
                        nanos: 0,
                    },
                },
                duration_seconds: 10.0,
            },
            peaks: bins
                .iter()
                .enumerate()
                .map(|(frame, &bin)| Peak {
                    frame: 10.0 * frame as f64,
                    bin,
                    magnitude: 10.0,
                })
                .collect(),
        }
    }

    #[test]
    fn another_set_aside_share_moves_only_the_cut_in_its_own_reports() {
        // One pair of peaks in five files, the others in one each.
        let mut records = vec![
            record("a.mp3", &[100.0, 120.0, 0.0, 300.0, 340.0]),
            record("b.mp3", &[200.0, 230.0]),
        ];
        records.extend((0..4).map(|copy| record(&format!("common-{copy}.mp3"), &[100.0, 120.0])));
        let index = || Index::build(&records).unwrap();
        let lists = index()
            .posting_lists()
            .filter(|list| !list.is_empty())
            .count();
        let share = 1.0 / lists as f64;
        let moved = Matching {
            set_aside_share: Some(share),
            ..DEFAULT
        };

        assert_eq!(moved.check(), Ok(()));
        assert_eq!(moved.name(), Some(format!("set-aside-{share}")));
        assert_eq!(moved.options(), DEFAULT.options());
        assert_eq!(set_aside_hashes(&moved.index(index())).len(), 1);
        assert!(set_aside_hashes(&DEFAULT.index(index())).is_empty());
        for share in [0.0, 1.0, SKIPPED_SHARE] {
            let invalid = Matching {
                set_aside_share: Some(share),
                ..DEFAULT
            };
            assert!(invalid.check().is_err(), "{share}");
        }
    }

    #[test]
    fn a_threshold_of_postings_names_its_reports_and_sets_aside_what_it_says() {
        // One pair of peaks in five files, the others in one each.
        let mut records = vec![
            record("a.mp3", &[100.0, 120.0, 0.0, 300.0, 340.0]),
            record("b.mp3", &[200.0, 230.0]),
        ];
        records.extend((0..4).map(|copy| record(&format!("common-{copy}.mp3"), &[100.0, 120.0])));
        let index = || Index::build(&records).unwrap();
        let above = Matching {
            set_aside_above: Some(4),
            ..DEFAULT
        };
        assert_eq!(above.name().as_deref(), Some("set-aside-above-4"));
        let longer = index()
            .posting_lists()
            .filter(|list| list.len() > 4)
            .count();
        assert!(longer > 0);
        assert_eq!(set_aside_hashes(&above.index(index())).len(), longer);
        let provenance = format!("{above:?}");
        assert!(provenance.contains("set_aside_above: 4"), "{provenance}");
    }

    #[test]
    fn the_provenance_of_the_default_is_as_before_the_set_aside_share() {
        assert_eq!(
            format!("{DEFAULT:?}"),
            "Matching { single_pass: false, drop_fullest: 0.0, speed_per_stretch: false, \
             trim_ends: false, overlap_by_spans: false, overlap_by_chains: false, \
             apart_in_speed: None, front_end: Downmix, second_pass_fit: ChainSpeed }"
        );
        let moved = Matching {
            set_aside_share: Some(0.0101),
            ..DEFAULT
        };
        assert!(format!("{moved:?}").contains("drop_fullest: 0.0, set_aside_share: 0.0101, "));
    }

    #[test]
    fn a_window_rule_writes_its_own_reports_with_the_default_measurement_only() {
        let overlapping = Matching {
            window_rule: Some(WindowRuleChoice::Shifted240),
            ..DEFAULT
        };
        assert!(overlapping.check().is_ok());
        assert_eq!(overlapping.name().as_deref(), Some("shifted-240"));
        assert_eq!(overlapping.options().window_rule, Some(WindowRule::Shifted));
        assert_eq!(DEFAULT.options().window_rule, None);
        assert_eq!(
            Options {
                window_rule: None,
                ..overlapping.options()
            },
            DEFAULT.options()
        );
        assert_eq!(
            DEFAULT.report_rule(),
            "confident: 240 hits in 3 windows; possible: 60 hits"
        );
        assert!(
            overlapping
                .report_rule()
                .starts_with("confident: 240 hits in 3 windows starting at 0 s or at 5 s")
        );
        assert!(!format!("{DEFAULT:?}").contains("window_rule"));
        assert!(format!("{overlapping:?}").contains("window_rule: Shifted240"));
        for other in [
            Matching {
                speed_per_stretch: true,
                ..overlapping
            },
            Matching {
                second_pass_fit: Fit::Iterated,
                ..overlapping
            },
            Matching {
                single_pass: true,
                ..overlapping
            },
        ] {
            assert!(other.check().is_err());
        }
    }

    #[test]
    fn overlap_by_chains_skips_the_second_suppression() {
        let chains = Matching {
            overlap_by_chains: true,
            ..DEFAULT
        };

        assert_eq!(chains.options().second_overlap, SecondOverlap::Chains);
        assert_eq!(chains.name().as_deref(), Some("chains"));
    }
}
