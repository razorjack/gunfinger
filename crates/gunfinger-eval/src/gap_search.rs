//! A second-chance search over the gaps (brief 84), a harness variant:
//! after the search of the ladder, the stretches of the query that no
//! segment of a confident play covers (`gap_search::stretches` of the core,
//! ADR 0023) are searched again on other rungs only, and the detections of
//! both searches are joined (`GapJoin`: by hits through the search's last
//! suppression, session 84's join, or confident detections first, the join
//! of `identify --playback gaps`, ADR 0029). Every detection keeps its own
//! evidence and so meets the same confidence rule.

use gunfinger_core::gap_search::{GapJoin, over_gaps};
use gunfinger_core::index::Index;
use gunfinger_core::profile::Profile;
use gunfinger_core::search::{Detection, Options, search_signal_with};
use gunfinger_core::spectrogram::Signal;
use gunfinger_core::speed::{
    Playback, Rung, key_lock_ladder, key_lock_ladder_with_extra_rungs, ladder,
    ladder_with_extra_rungs,
};

/// What is searched over the gaps.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub struct GapSearch {
    /// The rungs past either end of each ladder searched that
    /// `--extra-rungs` would add.
    pub extra_rungs: u32,
    /// The key-locked rungs at the tempos of the turntable ladder searched.
    pub key_lock: bool,
    /// How the detections over the gaps join the first search's.
    pub join: GapJoin,
}

impl GapSearch {
    pub fn is_off(self) -> bool {
        self.extra_rungs == 0 && !self.key_lock
    }

    /// The rungs searched over the gaps of a search of `ladder`, none of
    /// them in it.
    pub fn rungs(self, ladder: &[Rung]) -> Vec<Rung> {
        let mut rungs = Vec::new();
        if self.extra_rungs > 0 {
            rungs.extend(beyond(ladder, Playback::Turntable, self.extra_rungs));
            rungs.extend(beyond(ladder, Playback::KeyLocked, self.extra_rungs));
        }
        if self.key_lock {
            rungs.extend(
                ladder
                    .iter()
                    .filter(|rung| rung.playback() == Playback::Turntable)
                    .map(|rung| Rung::KeyLocked(rung.speed())),
            );
        }
        rungs.retain(|rung| !ladder.contains(rung));
        rungs
    }
}

/// The `count` rungs of `playback` past either end of its rungs in
/// `ladder`, which are today's ladder with as many extra rungs past either
/// end: the rungs `--extra-rungs` would add, at the same speeds. None when
/// `ladder` has no rung of `playback`.
fn beyond(ladder: &[Rung], playback: Playback, count: u32) -> Vec<Rung> {
    let (standard, wider): (usize, fn(u32) -> Vec<Rung>) = match playback {
        Playback::Turntable => (self::ladder().len(), ladder_with_extra_rungs),
        Playback::KeyLocked => (key_lock_ladder().len(), key_lock_ladder_with_extra_rungs),
    };
    let present = ladder
        .iter()
        .filter(|rung| rung.playback() == playback)
        .count();
    if present == 0 {
        return Vec::new();
    }
    let extra = present.saturating_sub(standard) / 2;
    wider(extra as u32 + count)
        .into_iter()
        .filter(|rung| !ladder.contains(rung))
        .collect()
}

/// One search of a query: what the search over its gaps repeats.
pub struct Search<'a> {
    pub index: &'a Index,
    pub profile: &'a Profile,
    pub ladder: &'a [Rung],
    pub jobs: usize,
    pub options: Options,
}

impl GapSearch {
    /// `first`, the detections of `search` over `signal`, joined with those
    /// of the stretches without a confident match searched on `rungs`
    /// (`over_gaps`); with the search off, `first` as it is.
    pub fn search(self, search: &Search, signal: Signal, first: Vec<Detection>) -> Vec<Detection> {
        if self.is_off() {
            return first;
        }
        let rungs = self.rungs(search.ladder);
        over_gaps(
            first,
            signal.len(),
            search.profile.sample_rate,
            self.join,
            search.options,
            |range| {
                search_signal_with(
                    search.index,
                    signal.slice(range),
                    search.profile,
                    &rungs,
                    search.jobs,
                    search.options,
                )
            },
        )
        .detections
    }
}

#[cfg(test)]
mod tests {
    use gunfinger_core::search::Matcher;

    use super::*;

    #[test]
    fn extra_rungs_over_the_gaps_are_those_the_wider_ladder_adds() {
        let both: Vec<Rung> = ladder().into_iter().chain(key_lock_ladder()).collect();
        let gap = GapSearch {
            extra_rungs: 2,
            ..GapSearch::default()
        };

        let rungs = gap.rungs(&both);

        let wider: Vec<Rung> = ladder_with_extra_rungs(2)
            .into_iter()
            .chain(key_lock_ladder_with_extra_rungs(2))
            .filter(|rung| !both.contains(rung))
            .collect();
        assert_eq!(rungs, wider);
        assert_eq!(rungs.len(), 8);
        // From a ladder already one rung wider, the next two out.
        let wide = ladder_with_extra_rungs(1);
        assert_eq!(
            gap.rungs(&wide),
            ladder_with_extra_rungs(3)
                .into_iter()
                .filter(|rung| !wide.contains(rung))
                .collect::<Vec<_>>()
        );
    }

    #[test]
    fn key_lock_over_the_gaps_takes_the_turntable_ladders_tempos() {
        let gap = GapSearch {
            key_lock: true,
            ..GapSearch::default()
        };

        assert_eq!(gap.rungs(&ladder()), key_lock_ladder());
        let both: Vec<Rung> = ladder().into_iter().chain(key_lock_ladder()).collect();
        assert!(gap.rungs(&both).is_empty());
    }

    /// Tone bursts at pseudo-random frequencies, a new pair every 50 ms.
    fn track(seconds: f64, rate: u32) -> Vec<f32> {
        let mut state: u64 = 84;
        let mut next = move || {
            state = state
                .wrapping_mul(6_364_136_223_846_793_005)
                .wrapping_add(1);
            (state >> 33) as f64 / f64::from(1_u32 << 31)
        };
        let burst = (0.05 * f64::from(rate)) as usize;
        let mut samples = vec![0.0_f32; (seconds * f64::from(rate)) as usize];
        for chunk in samples.chunks_mut(burst) {
            let tones = [200.0 + 3300.0 * next(), 200.0 + 3300.0 * next()];
            for (i, sample) in chunk.iter_mut().enumerate() {
                let t = i as f64 / f64::from(rate);
                let envelope = (std::f64::consts::PI * i as f64 / burst as f64).sin();
                let value: f64 = tones
                    .iter()
                    .map(|hz| (2.0 * std::f64::consts::PI * hz * t).sin())
                    .sum();
                *sample = (0.3 * envelope * value) as f32;
            }
        }
        samples
    }

    /// `samples` played at `speed` from its start, for `seconds`.
    fn played(samples: &[f32], speed: f64, seconds: f64, rate: u32) -> Vec<f32> {
        (0..(seconds * f64::from(rate)) as usize)
            .map(|i| {
                let at = i as f64 * speed;
                let (whole, fraction) = (at.floor() as usize, at.fract() as f32);
                samples[whole] * (1.0 - fraction) + samples[whole + 1] * fraction
            })
            .collect()
    }

    fn record(path: &str, samples: &[f32]) -> gunfinger_core::store::PeakRecord {
        use gunfinger_core::library::{Asset, Timestamp};
        use gunfinger_core::store::{PeakRecord, RecordHeader};
        let profile = Profile::CURRENT;
        PeakRecord {
            header: RecordHeader {
                profile: profile.id(),
                source: Asset {
                    path: path.to_owned(),
                    size: 0,
                    modified: Timestamp {
                        seconds: 0,
                        nanos: 0,
                    },
                },
                duration_seconds: samples.len() as f64 / f64::from(profile.sample_rate),
            },
            peaks: gunfinger_core::peaks::extract_peaks(samples, &profile),
        }
    }

    #[test]
    fn a_play_past_the_ladders_end_is_found_only_over_the_gap() {
        let profile = Profile::CURRENT;
        let rate = profile.sample_rate;
        let original = track(150.0, rate);
        let index = Matcher::Fitted
            .index(Index::build(&[record("original.wav", &original)]).expect("an index"));
        // 30 s of silence, then the record 9.2% fast: past the ladder's
        // 8%, one rung pair beyond it.
        let mut query = vec![0.0_f32; 30 * rate as usize];
        query.extend(played(&original, 1.092, 90.0, rate));
        let turntable = ladder();
        let search = Search {
            index: &index,
            profile: &profile,
            ladder: &turntable,
            jobs: 1,
            options: Matcher::Fitted.options(),
        };
        let first = search_signal_with(
            &index,
            Signal::Mono(&query),
            &profile,
            &turntable,
            1,
            search.options,
        );
        assert!(
            !first
                .iter()
                .any(|detection| detection.evidence.is_confident())
        );

        let off = GapSearch::default().search(&search, Signal::Mono(&query), first.clone());
        let on = GapSearch {
            extra_rungs: 3,
            ..GapSearch::default()
        }
        .search(&search, Signal::Mono(&query), first.clone());

        assert_eq!(off, first);
        let best = &on[0];
        assert!(best.evidence.is_confident(), "{best:?}");
        assert!((best.speed.0 - 1.092).abs() < 0.004, "{:?}", best.speed);
        // Query times are the whole query's, not the stretch's.
        assert!(
            (best.start_seconds - 30.0).abs() < 2.0,
            "{}",
            best.start_seconds
        );
    }
}
