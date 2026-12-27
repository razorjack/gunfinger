"""Invented fits only. No inputs or recording names required."""
from itertools import combinations_with_replacement
from pathlib import Path
import os
import unittest

os.environ.setdefault('S', str(Path.cwd().absolute() / 'unused'))
import contrast
import music
from archive import local
from windows import describe, grid, runs, summarize


def line(n, frames, w=0, exposure=1):
    return dict(w=w, exposure=exposure, ties=1, alternatives=[],
                **describe([(i % frames, i, i+1000, 7) for i in range(n)]))


def three(first, total=240):
    return [first, line(total-first['n']-5, 6, 1), line(5, 3, 2)]


def call(block, frames, n=3, total=240, name='b'):
    return dict(block=block, side='before', join='cut', onset=0, period=0, phase=0,
                file=name, **summarize([[three(line(n, frames), total)]], 1))


class Windows(unittest.TestCase):
    def test_all_maxima(self):
        for ds in combinations_with_replacement(range(7), 7):
            bands = [[i for i, d in enumerate(ds) if start <= d <= start+2]
                     for start in sorted(set(ds))]
            n = max(map(len, bands))
            self.assertEqual(runs([(d, i) for i, d in enumerate(ds)]),
                             [b for b in bands if len(b) == n >= 3])

    def test_plateau(self):
        self.assertEqual(runs([(0, 4), (0, 1), (2, 0), (3, 3), (3, 2)]), [[1, 4, 0], [0, 2, 3]])

    def test_one_frame_many_postings(self):
        points = [(1, 1, 4, 40)]*2 + [(1, 2, 4, 40), (1, 2, 5, 101)]
        w = describe(points)
        self.assertEqual([w[k] for k in ('frames', 'pairs', 'repeat', 'reuse', 'targets', 'anchors')],
                         [1, 3, 1, 1, 2, 2])
        self.assertEqual((w['levels'], w['low'], w['high'], w['level_share']), (2, 3, 1, .75))

    def test_weak_tied_winner(self):
        first = line(3, 1)
        first.update(ties=2, alternatives=[line(3, 2)])
        r = summarize([[three(first)]], 1)
        self.assertTrue(r['lost'] and r['tie_rescue'] and not r['tie_robust'])

    def test_other_grid(self):
        a, b = three(line(3, 1)), three(line(3, 2))
        r = summarize([[a, b]], 2)
        self.assertEqual((r['lost_grids'], r['lost'], r['removed']), (1, False, 3))
        self.assertFalse(any(w['decisive'] for w in r['windows']))
        self.assertTrue(summarize([[a, b]], 1)['lost'])

    def test_other_segment(self):
        r = summarize([[three(line(4, 1))], [three(line(5, 2))]], 1)
        self.assertEqual((r['segments'], r['dropped'], r['lost']), (2, 1, False))

    def test_four_windows(self):
        g = three(line(3, 1)) + [line(4, 3, 3)]
        rows = summarize([[g]], 1)['windows']
        self.assertEqual([w['decisive'] for w in rows], [False, True, True, False])

    def test_half_open_short(self):
        raw = [(312.5, 0)]*3 + [(312.4999, 0)]*2
        w, = grid(raw, [(1, 0, 1, 22)]*5, 1, (4, 5.25), {1: {0, 1, 2}})
        self.assertEqual(w['exposure'], .25)

    def test_bad_ids(self):
        with self.assertRaises(ValueError):
            grid([(1, 0)]*3, [(1, 0, 1, 22)]*3, 0, (0, 2), {0: {0, 1, 3}})

    def test_deletion(self):
        a, b = call(1, 1), call(2, 2)
        metric = contrast.compare([a, b], [call(1, 2, name='a')], 'matched')['frames']
        self.assertEqual(metric, dict(concordance=.75, minimum=1, maximum=1, empty=1))

    def test_balance(self):
        cases = [call(1, 1), call(1, 1, name='c'), call(2, 3)]
        ref = [call(3, 2, name='a')]
        self.assertEqual(contrast.compare(cases, ref, 'matched')['frames']['concordance'], .5)
        self.assertEqual(contrast.compare(cases, ref, 'within')['supported'], 0)

    def test_count_caliper(self):
        ref = call(2, 1)
        self.assertTrue(contrast.compatible(ref, call(3, 2, total=264), 'matched'))
        self.assertFalse(contrast.compatible(ref, call(3, 2, total=265), 'matched'))
        self.assertFalse(contrast.compatible(ref, call(3, 2, n=4), 'matched'))
        self.assertFalse(contrast.compatible(ref, call(3, 2, total=241), 'exact'))

    def test_parity(self):
        rows = dict(rows=dict(detections=[dict(id=1, fit=dict(raw=[], tags=[7]))]))
        self.assertEqual(music.parity(rows, dict(rows=dict(detections=[dict(id=1, fit=dict(raw=[]))]))),
                         {1: [7]})
        with self.assertRaises(ValueError):
            music.parity(rows, {})

    def test_traversal(self):
        for name in ('/elsewhere', '../elsewhere', 'nested/../elsewhere'):
            with self.assertRaises(ValueError):
                local(Path.cwd(), name)

    def test_matched_coverage(self):
        a, b = call(1, 1), call(2, 2)
        b['windows'][0]['exposure'] = 1.02
        self.assertTrue(contrast.compatible(a, b, 'counts'))
        self.assertFalse(contrast.compatible(a, b, 'matched'))
        b['windows'][0]['exposure'] = 1.005
        self.assertTrue(contrast.compatible(a, b, 'matched'))
        self.assertFalse(contrast.compatible(a, b, 'short'))

    def test_weakest_tie(self):
        r = call(1, 2, n=5)
        self.assertEqual(contrast.focus(r, True)['position'], 0)
        self.assertEqual(contrast.focus(call(1, 2, n=6), True)['position'], 2)

    def test_tied_concordance(self):
        a, b = call(1, 1), call(2, 2)
        a['windows'][0]['max_frames'] = 3
        self.assertEqual(contrast.compare([a], [b], 'matched')['tie_bounds'], [0, 1])

    def test_unavailable_contrast(self):
        self.assertEqual(contrast.compare([], [], 'matched')['eligible'], 0)
        self.assertNotIn('frames', contrast.compare([call(1, 1)], [], 'matched'))

    def test_whole_frame_deletion(self):
        g = three(line(3, 1), total=243) + [line(3, 1, 3)]
        r = summarize([[g]], 1)
        self.assertEqual((r['lost'], r['dropped'], r['removed']), (True, 2, 6))
        self.assertFalse(any(w['decisive'] for w in r['windows'] if w['frames'] == 1))

    def test_pair_gain_and_baseline(self):
        rows = [dict(call(i, 2), gain=gain, rule='shifted', duration=15)
                for i, gain in enumerate(('default', 'complete', 'reach', 'pair'))]
        t = contrast.tables([], rows)
        self.assertEqual(t['music/shifted/ordinary']['calls'], 3)
        self.assertEqual(t['music/shifted/complete/15']['calls'], 1)

    def test_correct_dropped_hits(self):
        from analyze import removed
        first = line(3, 1)
        support = summarize([[three(first, total=250) + [line(4, 2, 3)]]], 1)
        self.assertFalse(support['lost'])
        rows = [dict(support, side='before', file='a', phase=0, arm='present', rule='shifted')]
        self.assertEqual(removed(rows, 'shifted', 0, 'present'), 3)

    def test_match_all_three(self):
        a, b = call(1, 1), call(2, 1)
        b['windows'][2]['exposure'] = 2
        self.assertFalse(contrast.compatible(a, b, 'matched'))
        b['windows'][2]['exposure'] = 1
        b['windows'][2]['w'] += 1
        self.assertFalse(contrast.compatible(a, b, 'matched'))

    def test_combined_sensitivity(self):
        cases = [call(i, 1) for i in range(3)]
        controls = [call(i, 2, name='a') for i in range(3)]
        for row in cases[:2]:
            row['windows'][0]['max_frames'] = 2
        result = {k: contrast.compare(cases, controls, k) for k in contrast.MATCHES}
        self.assertGreater(result['matched']['tie_bounds'][0], .5)
        self.assertFalse(contrast.stable(result))

    def test_comparisons_and_query_pairs(self):
        for count in (0, 1):
            cell = contrast.compare([call(1, 1)], [call(2, 2)]*count, 'all')
            self.assertEqual(cell['comparisons'], count)
            if count:
                self.assertEqual(cell['pairs']['concordance'], .5)

    def test_exact_first_window_cohorts(self):
        import csv
        from io import StringIO
        from analyze import first_windows
        rows = [dict(call(1, 2, n=20, name='a'), rule='shifted', arm='present', added=False),
                dict(call(1, 1), rule='shifted', arm='present', added=True)]
        rows.extend([dict(rows[0], side='after'), dict(rows[0], added=True, block=2),
                     dict(rows[1], arm='missing')])
        stream = StringIO()
        first_windows(rows, stream)
        cells = {(r['errors'], r['role']): r for r in csv.DictReader(stream.getvalue().splitlines())}
        self.assertEqual(cells['prior', 'source']['assertions'], '1')
        self.assertEqual(cells['new', 'source']['assertions'], '2')
        self.assertEqual(cells['new', 'error']['assertions'], '1')
        self.assertEqual(cells['new', 'source']['median_n'], '20.0')

    def test_changed_observer_input(self):
        from unittest.mock import patch
        from archive import observer_inputs
        with patch('build.git', return_value=b'original'), patch('archive.ce.data', return_value=b'edit'):
            with self.assertRaisesRegex(ValueError, 'historical generator changed'):
                observer_inputs()
