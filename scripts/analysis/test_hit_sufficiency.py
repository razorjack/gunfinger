"""Synthetic selection, containment and paired scoring for 1070."""

import sys
import unittest
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hit_sufficiency as hs
from test_fixed_hit_replay import bank
from test_unmixdb_window import candidate, record


class Sufficiency(unittest.TestCase):
    def test_loss_in_shared_middle_bin_with_tied_winners(self):
        c = bank((0, 119, 0), (5, 3, 0), (10, 3, 4), (15, 118, 4))
        label = (0, 15)
        f = hs.fh.replay(c, label)
        self.assertFalse(hs.fh.passes(f, 'C'))
        self.assertEqual(f['C'].ids, f['frozen'] - {122, 123, 124})
        stats = hs.diagnostic(c, label)
        for k in ('ties', 'lost 3', 'loss bin 2/3', 'adjacent wide', 'full zero fail',
                  'frozen zero fail', 'numerical', 'emitted', 'merged',
                  'any first pass', 'event first pass'):
            self.assertEqual(stats[k], 1, k)
        self.assertEqual(stats['repeated'], 239)

    def test_extra_entries_can_change_the_middle_winner(self):
        c = bank((0, 120, 0), (5, 3, 0), (10, 3, 4), (15, 120, 4), (6, 1, 4))
        result = hs.diagnostic(c, (0, 15))
        for k in ('A', 'B'):
            self.assertTrue(result[k + ' restores lost'])
            self.assertFalse(result[k + ' includes survivors'])
            self.assertFalse(result[k + ' equals survivors'])

    def test_edge_fragments_and_inclusive_end(self):
        c = bank((0, 80, -24), (5, 80, -22), (15, 80, 24), (15.1, 1, 24))
        self.assertEqual(hs.diagnostic(c, (0, 15))['event first pass'], 1)
        self.assertEqual(hs.diagnostic(c, (0, 14.99))['any first windows'], 1)

    def test_losses_can_cost_credit(self):
        c = bank((0, 80, 0), (5, 79, 0), (10, 4, 4), (15, 80, 4))
        result = hs.diagnostic(c, (0, 15))
        self.assertEqual(result['event first hits'], 1)
        self.assertFalse(result['emitted'])

    def test_sharp_common_threshold(self):
        groups = [(0, 2, 0), (5, 2, 0), (20, 2, 0), (25, 2, 0)]
        a = bank(*groups).strengths()
        self.assertEqual((a['W2'], a['V3']), (8, 0))
        b = bank(*groups, (0, 1, 2)).strengths()
        self.assertEqual((b['W2'], b['V3']), (9, 9))

    def test_union_counts_ids_once_even_in_partial_bins(self):
        a = bank((4.99, 120, 0), (5, 120, 0)).strengths()
        self.assertEqual((a['V3'], a['W2'], a['L2r']), (240, 0, 0))
        b = bank((0, 120, 0), (10, 67, 0)).strengths()
        self.assertEqual((b['W2'], b['V3']), (187, 187))
        c = bank((0, 80, 0), (5, 80, 0), (15, 80, 0)).strengths()
        self.assertEqual((c['L@0'], c['L2r'], c['V3']), (0, 240, 240))

    def test_no_pooling_across_fits_or_searches(self):
        d = candidate('a', [(0, 12)], 10)
        other = candidate('a', [(0, 30)], 10)
        accepted = hs.inclusion(record('q', [d, d], [other]), Counter())
        self.assertFalse(any(accepted.values()))

    def test_pooled_span_can_lose_iou(self):
        c = bank((0, 120, 0), (10, 120, 0), (59, 2, 0), (60, 2, 0))
        events = hs.sc.candidate_events(c)
        for rule, matched in [('W2', True), ('V3', False)]:
            (strength, span), = events[rule]
            self.assertGreaterEqual(strength, 240)
            score = hs.sc.score_play({'a': [span]}, 'a', (0, 15))
            self.assertTrue(score['any'])
            self.assertEqual(score['event'], matched)

    def test_targets_can_disagree_in_both_directions(self):
        data = {(1, 15, 'cut'): {'W187'}, (1, 15, 'fade'): {'V200'},
                (2, 15, 'cut'): {'W187', 'V200'}}
        a = hs.paired(data)['W187/V200']['all']
        self.assertEqual(a['W'], [1, 1])
        self.assertEqual(a['V'], [1, 1])
        self.assertEqual(a['both'], [1, 1])
        self.assertEqual(a['W187'], [2, 2])
