"""Synthetic checks of experiment 1010."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import public_rescues as pr
from test_unmixdb_window import candidate, record


def scored(first, second, label=(10, 30)):
    rec = pr.sc.Record(record('q', first, second))
    return {'target': 't', 'present': {
        rule + '@240': pr.sc.score_play(rec.events(rule, 240), 't', label)
        for rule in ('L', 'L+S', 'L2r', 'L@5')}}


class RescueTests(unittest.TestCase):
    def test_same_margins_different_intersections(self):
        first = candidate('t', [(10, 30)], 12)
        second = candidate('t', [(10, 30)], 12, grid=5)
        weak = candidate('t', [(10, 30)], 11)
        pairs = []
        for a, b, expected in [(first, second, 'both'), (weak, weak, 'neither'),
                               (first, weak, 'shifted_only'), (weak, second, 'second_only')]:
            row = scored([a], [b])
            self.assertEqual(pr.group(row, 'any'), expected)
            pairs.append((row, expected))
        same, different = pr.table(pairs[:2]), pr.table(pairs[2:])
        self.assertEqual(same['L+S'], different['L+S'])
        self.assertEqual(same['L2r'], different['L2r'])
        self.assertNotEqual(same['both'], different['both'])
        self.assertEqual(different['misses'], dict(plays=2, recordings=1))

    def test_target_overlap_and_full_evidence(self):
        other = candidate('x', [(10, 30)], 12, grid=5)
        first = candidate('t', [(10, 30)], 12)
        row = scored([first], [other], label=(29, 44))
        self.assertEqual(pr.group(row, 'any'), 'shifted_only')
        self.assertEqual(pr.group(row, 'event'), 'neither')
        self.assertEqual(pr.group(scored([first], [other], (30, 45)), 'any'), 'neither')

    def test_shifted_rescue_needs_five_second_replay(self):
        row = scored([candidate('t', [(10, 30)], 12)], [])
        row['present']['L@5@240']['any'] = False
        with self.assertRaises(ValueError):
            pr.group(row, 'any')

    def test_unmeasured_disagreement(self):
        first = candidate('t', [(10, 30)], 1)
        del first['measured']
        first['clamped'] = True
        second = candidate('t', [(10, 30)], 12, grid=5)
        row = scored([first], [second])
        row.update(phase=0, name='q', length=20, join='cut')
        result = pr.diagnostics([(row, pr.group(row, 'any'))],
                                {'q': record('q', [first], [second])})
        metrics = result['second_only 20 s cut']
        self.assertEqual(metrics['first_clamped']['low'], 1)
        self.assertEqual(metrics['first_max_native_hits']['high'], 20)
        self.assertNotIn('abs_speed_change', metrics)

    def test_default_must_survive(self):
        row = scored([candidate('t', [(7, 22)], 20)], [])
        self.assertEqual(pr.group(row, 'any'), 'default')
        row['present']['L2r@240']['any'] = False
        with self.assertRaises(ValueError):
            pr.group(row, 'any')

    def test_ratio_of_sums_and_complete_recordings(self):
        misses = [('a', 'both')] * 3 + [('b', 'second_only'), ('c', 'shifted_only')]
        u = pr.uncertainty(misses, 500)
        self.assertEqual(u['share'], 0.75)
        self.assertEqual(u['complete_share'], 0.5)
        self.assertEqual(u['recordings_resampled'], 3)
        self.assertGreater(u['empty'], 0)
        self.assertEqual(u, pr.uncertainty(reversed(misses), 500))

    def test_boundary_and_undefined(self):
        for outcome, bound in [('both', 1), ('second_only', 0)]:
            u = pr.uncertainty([('a', outcome)], 10)
            self.assertTrue(u['degenerate'])
            self.assertEqual(u['percentile95'], [bound, bound])
            self.assertLess(*u['wilson95'])
            self.assertEqual(u['wilson95'][bound], bound)
        for misses in ([], [('a', 'neither')]):
            u = pr.uncertainty(misses, 10)
            self.assertEqual(u['empty'], 10)
            for key in ('share', 'percentile95', 'complete_share', 'wilson95'):
                self.assertIsNone(u[key])

    def test_report_join(self):
        queries = [dict(name='q', target='t', start_seconds=10, end_seconds=30)]
        play = dict(asset='t', start_seconds=10, end_seconds=30, held_out=False)
        item = dict(mix=dict(name='q', plays=[play]))
        pr.check_labels(queries, dict(mixes=[item]))
        for mixes in ([], [item, item]):
            with self.assertRaises(ValueError):
                pr.check_labels(queries, dict(mixes=mixes))
        play['asset'] = 'x'
        with self.assertRaises(ValueError):
            pr.check_labels(queries, dict(mixes=[item]))


if __name__ == '__main__':
    unittest.main()
