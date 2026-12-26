"""Fabricated 1250 samples and traces. No access to calibration records."""

from collections import Counter
from pathlib import Path
import unittest
from unittest.mock import patch

import period_hits as trace
import period_run as study
import period_score as score


def fit(periods=0, origin=0, count=3):
    f = trace.Fit(origin, 288000, 1, 200 + periods*625, 200, 0, 'Turntable', 128)
    f.codes = []
    f.points = [128, 2, 64*128*(200 + periods*625), 23, 42]
    for i in range(count):
        anchor = 200 + periods*625
        f.add(i, 0, 1, anchor, anchor + 5, 5, 200, anchor + origin/128, -origin/128, periods)
        f.codes.append((11, 12, 5, 200))
    f.first = f.select(0)
    f.second = f.select(1)
    return f


class Period(unittest.TestCase):
    def test_report_replay(self):
        def report(path, pin):
            if path.parent.name in ('new', 'old'):
                return {'stats': {}}
            return dict(library=str(path.parent.parent / '1'),
                        query=dict(path=str(path.parent.parent / 'queries/00.wav'),
                                   source=dict(modified_nanos=0)),
                        search=dict(library_revision=123), plays=[])
        hashes = {'1.json': 'x', '1-default/00.json': 'y'}
        with (patch.object(score, 'ARMS', ['present']),
              patch.object(score.prior, 'RULES', ['default']),
              patch.object(score.prior, 'catalogue', return_value=123),
              patch.object(score.prior, 'read_pair', return_value={}),
              patch.object(score.cue, 'queries', return_value=[('before', 'cut', (36, 62))]),
              patch.object(score, 'checked', side_effect=report)):
            rows = list(score.replay(Path('new'), hashes, Path('old'), hashes, 'before', 4, {}))
        self.assertEqual(rows, [(('before', 'cut', (36, 62), 'present'), {})])

    def test_aligned_origins_need_not_translate(self):
        a, b = fit(), fit(1)
        self.assertFalse(score.different_phase(a, b))
        a.hop = b.hop = 127
        self.assertTrue(score.different_phase(a, b))
        b.start = 80000
        self.assertFalse(score.different_phase(a, b))

    def test_build_pin(self):
        with patch.object(study, 'data', return_value=(
                b'a  /x/target/release/gunfinger\nb  /x/src/probe.diff\n')):
            study.check_build(Path('/x'), 'a', 'b')
            with self.assertRaises(ValueError):
                study.check_build(Path('/x'), 'stale', 'b')

    def test_padding_at_both_ends(self):
        zeros = bytes(2*study.SHIFT)
        clip = bytes(15872) + b'xx'*192000 + bytes(16128)
        study.translated(clip + zeros, zeros + clip)
        for a, b in [(clip + zeros, b'z' + zeros[1:] + clip),
                     (clip + zeros[:-1] + b'z', zeros + clip),
                     (clip + zeros, zeros + bytes(len(clip)))]:
            with self.assertRaises(ValueError):
                study.translated(a, b)

    def test_normalize_both_grids_and_preserve_multiplicity(self):
        for grid in range(2):
            c = trace.compare(fit(), fit(1), grid)
            self.assertEqual(c['common'], 3)
            for k in ('peaks', 'pairs', 'near', 'winners', 'counts', 'lines', 'tied'):
                self.assertFalse(c[k], k)
            c = trace.compare(fit(), fit(1, count=4), grid)
            self.assertEqual((c['common'], c['delta']), (3, 1))
            self.assertTrue(c['counts'] and c['hits'] and not c['windows'])

    def test_equal_counts_can_hide_different_pairs(self):
        late = fit(1)
        late.codes[1] = (11, 13, 5, 200)
        c = trace.compare(fit(), late, 0)
        self.assertEqual(c['common'], 2)
        self.assertTrue(c['equal_changed'])
        self.assertFalse(c['counts'])

    def test_phase_and_fit(self):
        a, b = fit(), fit(1, origin=5)
        self.assertTrue(trace.aligned(a, b))
        self.assertTrue(trace.compare(a, b, 0)['peaks'])
        b.pivot += 5
        b.reference += 5
        self.assertTrue(trace.aligned(a, b))
        b.speed += 1e-5
        self.assertFalse(trace.aligned(a, b))

    def test_missing_and_multiple(self):
        self.assertTrue(score.differences([fit()], [], range(1))['counts'])
        left = [fit(), fit(count=6)]
        self.assertFalse(score.differences(left, left[::-1], range(2))['counts'])
        right = [fit(), fit(count=6)]
        right[0].second, right[1].second = right[1].second, right[0].second
        self.assertTrue(score.differences(left, right, range(2))['counts'])
        self.assertFalse(score.differences(left, right, range(1))['counts'])

    def test_tied_residual_runs(self):
        f = fit(count=6)
        for i in range(3):
            h = f.hits[i]
            f.hits[i] = trace.edge.Hit(h.anchor, h.target, h.frame, 3)
        self.assertTrue(trace.tied(f, 0))
        self.assertEqual(f.select(0), {0: {3, 4, 5}})

    def test_suppression_and_control(self):
        name = '0.wav'
        events = []
        for p in trace.edge.PLAYBACK:
            for i in range(41):
                speed = .92 + i*.004
                events += [('@rung', [p, speed]),
                           ('@points', [round(128/speed), 2, 0, 1, 2]), ('@bins', [0, 1, 0, 0])]
        events += [('@proposed', [0, 1]), ('@proposed', [2, 3])]
        for j in range(4):
            t = (j%2)*625 + 200
            events.append(('@candidate', [name, j%2, 'Turntable', 1, 0, 5, t, t]))
        events += [('@selected', [0, 1]), ('@chain', [name, [0, 1]]),
                   ('@fit', [0, 185600, 1, 200, 200, 0, 'Turntable', 128])]
        measurement = [('@points', [128, 2, 0, 1, 2])]
        for i in range(3):
            measurement += [('@bins2', [11, 12]),
                            ('@hit', [i, 0, 1, 200, 205, 5, 200, 200, 0, 0])]
        measurement += [('@measured', [[0, 3]])]
        events += measurement + [('@control', [0, 185600])] + measurement + [('@end', [])]
        stats = Counter()
        trace.query(iter(events), False, [], stats)
        self.assertEqual((stats['first_suppressed'], stats['suppressed']), (1, 1))
        events[-2] = ('@measured', [[0, 4]])
        with self.assertRaisesRegex(ValueError, 'measurement'):
            trace.query(iter(events), False, [], Counter())
