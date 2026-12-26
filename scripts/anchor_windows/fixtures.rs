#[cfg(test)]
mod assignment_tests {
    use super::*;
    use crate::peaks::Peak;
    use crate::search::{Matcher, observed, search_with, test_audio};
    use crate::spectrogram::Signal;
    use crate::speed::SpeedRatio;

    const P: Profile = Profile::CURRENT;
    const UNIT: Rung = Rung::Turntable(SpeedRatio(1.0));

    fn peaks(t: f64) -> Vec<Peak> {
        [
            (0.125, 100.),
            (-0.125, 130.),
            (-0.125, 150.),
            (22., 115.),
            (22., 140.),
        ]
        .into_iter()
        .map(|(dt, bin)| Peak {
            frame: t + dt,
            bin,
            magnitude: 0.,
        })
        .collect()
    }

    fn catalogue(peaks: &[Peak]) -> Index {
        let mut r = test_audio::record("fixture", &[0.; 1024]);
        r.header.duration_seconds = 160.;
        r.peaks = peaks.to_vec();
        Index::build(&[r]).unwrap()
    }

    fn examine(index: &Index, query: Query, rung: Rung, range: Range<u32>, shift: f64) -> Trial {
        let mut hits = WindowHits::new(1);
        let mut cached = KeyLockPeaks::default();
        let actual = in_windows(
            index,
            query,
            &P,
            rung,
            range.clone(),
            shift,
            &mut hits,
            &mut cached,
        );
        let trial = paired_windows(index, query, &P, rung, range, shift, &mut hits, &mut cached);
        assert_eq!(trial.base, actual);
        trial
    }

    #[test]
    fn gaussian_pulses_straddle_an_audio_boundary() {
        let mut samples = vec![0f32; 17 * 8000];
        for (frame, bin, offset) in [(625, 100, 16), (625, 130, -16), (647, 115, 0)] {
            let at = (frame * 128 + 512 + offset) as usize;
            for (i, s) in samples[at - 512..at + 512].iter_mut().enumerate() {
                let x = i as f64 - 512.;
                let phase = std::f64::consts::TAU * f64::from(bin) * x / 1024.;
                *s += (0.4 * phase.cos() * (-0.5 * (x / 110.).powi(2)).exp()) as f32;
            }
        }
        let p = crate::peaks::extract_peaks(&samples, &P);
        assert!(p.windows(2).any(|x| x[0].frame > 625. && x[1].frame < 625.));
        let index = catalogue(&p);
        let t = examine(
            &index,
            Query::Samples(Signal::Mono(&samples)),
            UNIT,
            0..2,
            0.,
        );
        assert!(t.counts[1][2] > 0);
    }

    #[test]
    fn three_points_from_1253() {
        let mut p = peaks(625.);
        p.remove(2);
        p.pop();
        let t = examine(&catalogue(&p), Query::Peaks(&p), UNIT, 0..2, 0.);
        assert_eq!(t.assignments.len(), 2);
        assert_eq!(t.assignments[0].0, 625.125);
        assert_eq!(t.assignments[1].0, 624.875);
        assert_eq!(t.counts, [[2, 2, 2, 2, 2], [1, 1, 1, 1, 1]]);
    }

    #[test]
    fn empty_list_advances_and_repeated_pairs_move_a_line() {
        let p = peaks(625.);
        let index = catalogue(&p[1..]);
        let t = examine(&index, Query::Peaks(&p), UNIT, 0..2, 0.);
        assert_eq!(t.counts, [[3, 6, 4, 4, 2], [2, 4, 4, 4, 2]]);
        assert_eq!(
            (t.base[0].hits, t.base[0].window, t.direct[0].window),
            (4, 1, 0)
        );
        let mut expected = t.base;
        expected[0].window = 0;
        assert_eq!(expected, t.direct);
    }

    #[test]
    fn ties_exact_edges_and_no_crossing() {
        for t in [0., 624., 625., 625.25] {
            let mut p = peaks(t);
            for peak in &mut p[..3] {
                peak.frame = t;
            }
            let r = examine(&catalogue(&p), Query::Peaks(&p), UNIT, 0..2, 0.);
            assert_eq!(r.counts[1], [0; 5]);
            assert_eq!(r.base, r.direct);
            assert_eq!(r.base[0].window, u32::from(t >= 625.));
        }
    }

    #[test]
    fn clipped_blocks_preserve_stream_and_lines() {
        let p: Vec<_> = (1..=13).flat_map(|w| peaks(625. * f64::from(w))).collect();
        let index = catalogue(&p);
        let query = Query::Peaks(&p);
        for shift in [0., 312.5] {
            for rung in [
                UNIT,
                Rung::KeyLocked(SpeedRatio(1.004)),
                Rung::Turntable(SpeedRatio(0.996)),
            ] {
                let whole = examine(&index, query, rung, 0..u32::MAX, shift);
                assert_eq!(whole.counts[1][0], if shift == 0. { 26 } else { 0 });
                for size in [1, 2, 12] {
                    let mut joined = Trial::default();
                    for first in (0..14).step_by(size) {
                        let t = examine(&index, query, rung, first..first + size as u32, shift);
                        joined.base.extend(t.base);
                        joined.direct.extend(t.direct);
                        joined.assignments.extend(t.assignments);
                        for (a, b) in joined
                            .counts
                            .iter_mut()
                            .flatten()
                            .zip(t.counts.iter().flatten())
                        {
                            *a += b;
                        }
                    }
                    assert_eq!(joined.base, whole.base);
                    assert_eq!(joined.direct, whole.direct);
                    assert_eq!(joined.assignments, whole.assignments);
                    assert_eq!(joined.counts, whole.counts);
                    for jobs in [1, 3] {
                        assert_eq!(
                            in_blocks(
                                &index,
                                query,
                                &P,
                                &[rung],
                                jobs,
                                size as u32,
                                shift,
                                |_, _| {}
                            ),
                            winners(&whole.base)
                        );
                    }
                }
            }
        }
    }

    #[test]
    fn audio_grid_and_workers() {
        let samples = test_audio::track(36., P.sample_rate);
        let index = Matcher::Fitted
            .index(Index::build(&[test_audio::record("fixture", &samples)]).unwrap());
        let mut ladder = crate::speed::ladder();
        ladder.extend(crate::speed::key_lock_ladder());
        let query = Query::Samples(Signal::Mono(&samples));
        let t = trials(&index, &samples, &ladder);
        assert_eq!(
            t,
            crate::parallel::map_in_order(&ladder, 3, |&rung| examine(
                &index,
                query,
                rung,
                0..u32::MAX,
                0.
            ))
        );
        for &rung in &ladder {
            let whole = examine(&index, query, rung, 0..u32::MAX, 312.5);
            let clipped: Vec<_> = (0..5)
                .flat_map(|i| examine(&index, query, rung, i..i + 1, 312.5).direct)
                .collect();
            assert_eq!(clipped, whole.direct);
        }
        let mut options = Matcher::Fitted.options();
        options.window_rule = Some(crate::confidence::WindowRule::Shifted);
        let actual: Vec<_> = observed(&index, &samples, &ladder, &t, false, &mut Stages::default())
            .unwrap()
            .into_iter()
            .map(|c| c.1)
            .collect();
        assert!(!actual.is_empty());
        for jobs in [1, 3] {
            assert_eq!(
                search_with(&index, &samples, &P, &ladder, jobs, options),
                actual
            );
        }
    }
}
