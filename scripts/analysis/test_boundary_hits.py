"""Fabricated 1220 vectors. No study material or saved inputs."""

from collections import Counter
import json
import unittest

import boundary_score as score
from boundary_hits import Fit, Hit, Point, bind, entries, events, passes, query, totals


def fit():
    return Fit(0, 288000, 1, 0, 0, 0, 'Turntable', 128)


def hit(frame, deviation=0, index=0):
    start = round(frame)*128
    anchor = Point(index, frame*128, start, start + 1024)
    return Hit(anchor, Point(index + 1, start + 1280, start + 1280, start + 2304),
               frame, deviation)


class Boundaries(unittest.TestCase):
    def test_strict_support(self):
        point = Point(0, 102, 100, 1124)
        self.assertFalse(point.crosses(100))
        self.assertTrue(point.crosses(101))
        self.assertTrue(point.crosses(1123))
        self.assertFalse(point.crosses(1124))

    def test_fit_with_nonzero_origin_and_rounded_hop(self):
        for playback, size in [('KeyLocked', 1024), ('Turntable', 985)]:
            f = Fit(19, 10000, 1.04, 0, 0, 0, playback, 123)
            a = (10 - 31/64) * (123 * 1.04 / 128)
            point = f.point(5, a)
            self.assertEqual(point, Point(5, 19 + (10 - 31/64)*123, 1249, 1249 + size))
            with self.assertRaises(ValueError):
                f.point(5, 10.5 * (123 * 1.04 / 128))

    def test_repeated_posting_and_fit_checks(self):
        f = fit()
        for i in range(3):
            f.add(i, 0, 1, 100, 105, 5, 124, 100, 24, 0)
        self.assertEqual(f.select(1), {0: {0, 1, 2}})
        for values in [(4, 124, 100, 24, 0), (3, 125, 100, 25, 0),
                       (3, 124, 101, 24, 0), (3, 124, 100, 24, 1)]:
            i, *rest = values
            with self.assertRaises(ValueError):
                f.add(i, 0, 1, 100, 105, 5, *rest)

    def test_tied_runs_take_first_in_deviation_order(self):
        f = fit()
        f.hits = [hit(312, d) for d in (4, 1, 3, 0, 2)]
        self.assertEqual(f.select(1), {0: {1, 3, 4}})
        f.lines = {(0, 0): {1, 3, 4}, (1, 0): {0, 2, 4}}
        with self.assertRaisesRegex(ValueError, 'winning IDs'):
            f.verify([[0, 3]], True)

    def test_exact_grid_edges_and_short_line(self):
        f = fit()
        f.hits = [hit(x) for x in (0, 312.5, 625, 937.5, 2200) for _ in range(3)]
        f.hits += [hit(1700)]*2
        self.assertEqual(totals(f.select(0)), (3, 15))
        self.assertEqual(totals(f.select(1)), (4, 15))
        self.assertEqual(f.select(1)[2], {9, 10, 11})
        self.assertEqual(f.select(0)[1], {6, 7, 8, 9, 10, 11})
        self.assertEqual(entries(f.select(0)), entries(f.select(1)))

    def test_reselect_on_the_full_fit(self):
        f = fit()
        f.hits = [hit(936)]*4 + [hit(920, 5)]*3 + [hit(1200)]*117 + [hit(1650)]*120
        f.first, f.second = f.select(0), f.select(1)
        self.assertTrue(passes(f.second))
        result = score.describe(f, 'before', 188)
        self.assertEqual((result['crossing'], result['anchors']), (4, 1))
        self.assertEqual(result['lines'], {1: 4, 2: 117, 3: 120})
        self.assertEqual(result['reduced_lines'], {1: 3, 2: 117, 3: 120})
        self.assertEqual(result['reduced'], [3, 240])
        self.assertTrue(result['reduced_pass'])
        f.hits.pop(4)
        self.assertFalse(passes(f.select(1, exclude=120064)))

    def test_original_only_pass_does_not_count_as_additional(self):
        seg = dict(hits=300, windows=3, overlapping=dict(shifted_hits=299, shifted_windows=2))
        row = dict(files={'b': [seg]}, shifted=dict(related=['b']))
        self.assertEqual(score.additional(row), set())
        seg['overlapping']['shifted_windows'] = 3
        self.assertEqual(score.additional(row), {'b'})

    def test_grouped_reports_require_individual_survivors(self):
        group = [dict(asset='a', same_audio=['b'], segments=[dict(start_seconds=10)])]
        a, b = fit(), fit()
        kept = [('a', dict(start_seconds=10), a), ('b', dict(start_seconds=10), b)]
        self.assertIs(bind(kept, group)['b'][0], b)
        with self.assertRaises(ValueError):
            bind(kept[:1], group)
        with self.assertRaises(ValueError):
            bind(kept, [])

    def test_chain_identity_survives_suppression_with_equal_counts(self):
        lines = [('query', ['q', True])]
        for chain in ([3], [1]):
            lines.extend([('chain', ['0.wav', chain]), ('fit', [0, 288000, 1, 0, 0, 0,
                                                                'KeyLocked', 128])])
            lines.extend(('hit', [i, 0, 1, 100, 105, 5, 100, 100, 0, 0]) for i in range(60))
            lines.extend(('line', [g, 0, list(range(60))]) for g in range(2))
            lines.append(('measured', [[0, 60]]))
        lines.extend([('keep', ['0.wav', [3], 1.6, 1.6, 1.6, 1.6, 1, 1, 60]), ('end', [])])
        stream = events(''.join(f'@{t} {json.dumps(v)}\n' for t, v in lines).encode())
        seg = dict(start_seconds=1.6, end_seconds=1.6, track_start_seconds=1.6,
                   track_end_seconds=1.6, speed=1, playback='key-locked', windows=1, hits=60,
                   confidence='possible', overlapping=dict(windows=2, hits=60,
                                                          shifted_windows=1, shifted_hits=60))
        stats = Counter()
        query(stream, 'q', True, [dict(asset='0.wav', same_audio=[], segments=[seg])], stats)
        self.assertEqual((stats['suppressed'], stats['reported']), (1, 1))

    def test_no_reported_alignment(self):
        stream = events(b'@query ["q",false]\n@end []\n')
        self.assertEqual(query(stream, 'q', False, [], Counter()), {})


if __name__ == '__main__':
    unittest.main()
