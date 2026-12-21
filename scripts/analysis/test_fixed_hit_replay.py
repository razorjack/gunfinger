"""Synthetic checks of 1030."""

import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fixed_hit_replay as fh
from test_unmixdb_window import record


def bank(*groups):
    hits = [(t * 62.5, d) for t, n, d in groups for _ in range(n)]
    m = dict(hit_frames=[q for q, _ in hits], hit_deviations=[d for _, d in hits])
    return fh.wr.Candidate(dict(measured=m), record('test', []))


class FixedHits(unittest.TestCase):
    def test_duplicates_keep_multiplicity_but_one_id_cannot_be_reused(self):
        c = bank((4, 80, 0), (5, 80, 0), (15, 80, 0))
        fit = fh.replay(c, (4, 15))
        self.assertTrue(fh.passes(fit, 'C'))
        self.assertEqual(len(fit['frozen']), 240)
        self.assertFalse(fh.select(c, [0] * 240, fh.grid(c, 0)).passes())
        self.assertEqual(fh.grid(c, 5)[::80], [0, 1, 2])
        self.assertEqual(fh.grid(c, 10)[::80], [1, 1, 2])

    def test_inclusive_label_reach_and_band_with_lower_tie(self):
        c = bank((4, 3, 24), (4, 2, -24), (5, 1, -22), (6, 6, 24.01))
        self.assertEqual(fh.replay(c, (4, 5))['zero'].ids, {3, 4, 5})
        self.assertEqual(fh.inside(c, (4, 5)), set(range(6)))
        self.assertEqual(fh.inside(c, (5, 5)), {5})

    def test_reselection_with_no_window_gain(self):
        groups = [(3, 3, 0), (6, 60, 0), (11, 60, 0), (16, 60, 6), (21, 60, 6)]
        for order in (groups, groups[::-1]):
            f = fh.replay(bank(*order), (0, 25))
            self.assertEqual((len(f['zero'].ids), len(f['A'].ids)), (183, 243))
            self.assertEqual(f['zero'].windows, f['A'].windows)
            self.assertTrue(fh.passes(f, 'B'))
            self.assertFalse(fh.passes(f, 'C'))

    def test_no_lost_ids_even_if_remaining_count_passes(self):
        f = fh.replay(bank((4, 80, 0), (6, 80, 0), (12, 4, 4), (16, 80, 4)), (0, 20))
        self.assertTrue(f['C'].passes())
        self.assertEqual(len(f['frozen'] - f['C'].ids), 4)
        self.assertFalse(fh.passes(f, 'C'))

    def test_edge_window_below_three_loses_ids(self):
        f = fh.replay(bank((4, 2, 0), (6, 120, 0), (16, 120, 0)), (0, 20))
        self.assertEqual(len(f['frozen']), 242)
        self.assertEqual(len(f['C'].ids), 240)
        self.assertFalse(fh.passes(f, 'C'))

    def test_same_fit_required_and_order_irrelevant(self):
        label = (5, 25)
        a = fh.replay(bank((4, 80, 0), (6, 80, 0), (16, 80, 0)), label)
        b = fh.replay(bank((6, 80, 0), (16, 80, 0), (25, 80, 0)), label)
        self.assertTrue(fh.passes(b, 'zero'))
        for fits in ([a, b], [b, a]):
            flags = fh.witnesses(fits, label, 'any')
            self.assertIn('A', flags)
            self.assertIn('B_credited', flags)
            self.assertNotIn('B', flags)
            self.assertNotIn('C', flags)
        self.assertFalse(fh.witnesses([], label, 'any'))

    def test_call_can_fail_event_scoring(self):
        label = (4, 50)
        f = fh.replay(bank((4, 80, 0), (6, 80, 0), (15, 80, 0)), label)
        self.assertIn('C', fh.witnesses([f], label, 'any'))
        flags = fh.witnesses([f], label, 'event')
        self.assertIn('A_count', flags)
        self.assertIn('A_emitted', flags)
        self.assertNotIn('A', flags)
        self.assertTrue(fh.credited((0, 3), (0, 10), 'event'))
        self.assertFalse(fh.credited((0, 3), (3, 10), 'any'))

    def test_continuous_union_and_clipping(self):
        a = bank((1, 80, 0), (7, 80, 0), (13, 80, 0))
        b = bank((6, 80, 0), (12, 80, 0), (18, 80, 0))
        self.assertEqual(fh.placement([a, b, a], (2, 20), False)[0], .4)
        self.assertEqual(fh.placement([b, a], (2, 20), True)[0], .2)
        self.assertEqual(fh.placement([], (2, 20), True), (0, set()))

    def test_period_addition_can_round_up_at_an_edge(self):
        c = bank((1, 120, 0), (11, 120, 0))
        c.frames[0] = math.nextafter(625.0, 0.0)
        self.assertEqual(fh.grid(c, 0)[0], 0)
        self.assertEqual(fh.grid(c, 10)[0], 2)
        self.assertEqual(fh.replay(c, (0, 20))['period_moves'], 1)
        c.frames[1:3] = [c.frames[0]] * 2
        # The three hits qualify together only if they form a separate bin.
        c.frames[3:] = [0.0] * 237
        with self.assertRaisesRegex(ValueError, '625 frames'):
            fh.replay(c, (0, 20))

    def test_small_interval_can_round_to_zero(self):
        c = bank((1, 80, 0), (6, 80, 0), (11.0000016, 80, 0))
        self.assertAlmostEqual(fh.placement([c], (0, 15), True)[0], 1.6e-7, places=12)
        self.assertEqual(fh.wr.found_shares([c])[0], 0.0)

    def test_report_span_check(self):
        d = dict(start_seconds=1, end_seconds=10)
        report = dict(mixes=[dict(mix=dict(name='q'), detections=[d])])
        fh.check_native_spans(report, {'q': record('q', [d])})
        with self.assertRaisesRegex(ValueError, 'report span'):
            fh.check_native_spans(report, {'q': record('q', [dict(d, end_seconds=11)])})

    def test_shifted_and_merged_iou_can_differ(self):
        label = (4, 17)
        a = fh.replay(bank((4, 80, 0), (6, 80, 0), (15, 80, 0)), label)
        b = fh.replay(bank((15, 80, 0), (22, 80, 0), (70, 80, 0)), label)
        self.assertIn('A_credited', fh.witnesses([a, b], label, 'event'))
        merged, = fh.events([a, b], ('zero', 'A'))
        self.assertFalse(fh.credited(merged, label, 'event'))

    def test_empty_draws_and_whole_target_ratios(self):
        self.assertEqual(fh.limits([(0, 0)], 5), dict(draws=5, empty=5, intervals=None))
        self.assertIsNone(fh.limits([(0, 0), (1, 1)], 100)['intervals'])
        self.assertEqual(fh.limits([(3, 2), (6, 4)], 10)['intervals'], [[2/3, 2/3]])


if __name__ == '__main__':
    unittest.main()
