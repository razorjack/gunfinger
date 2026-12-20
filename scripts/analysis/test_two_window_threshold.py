"""Tests of two_window_threshold.py (session 155). Standard library only."""

import os
import sys
import unittest

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import two_window_threshold as tw  # noqa: E402


def det(hits, windows, shifted=(0, 0)):
    return {'asset': 'a.mp3', 'hits': hits, 'windows': windows,
            'overlapping': {'windows': max(windows, shifted[0]), 'hits': max(hits, shifted[1]),
                            'shifted_windows': shifted[0], 'shifted_hits': shifted[1]}}


class Rules(unittest.TestCase):
    def test_two_windows_count_only_from_h(self):
        self.assertFalse(tw.confident_under(det(300, 2), 'today-or-2w-320'))
        self.assertTrue(tw.confident_under(det(320, 2), 'today-or-2w-320'))
        self.assertFalse(tw.confident_under(det(900, 1), 'today-or-2w-320'))

    def test_today_and_shifted_still_name_at_240(self):
        self.assertTrue(tw.confident_under(det(240, 3), 'today-or-2w-600'))
        self.assertFalse(tw.confident_under(det(239, 3), 'today-or-2w-600'))
        self.assertFalse(tw.confident_under(det(200, 2, (3, 250)), 'today-or-2w-600'))
        self.assertTrue(tw.confident_under(det(200, 2, (3, 250)), 'shifted-or-2w-600'))

    def test_other_rules_pass_through(self):
        self.assertTrue(tw.confident_under(det(240, 2), 'two-windows-240'))
        self.assertFalse(tw.confident_under(det(240, 2), 'today'))

    def test_terms_agree_with_the_detection_rule(self):
        v = {'L': 0, 'L2r': 250, 'W2': 330}
        self.assertTrue(tw.named(v, 'shifted', 600))
        self.assertFalse(tw.named(v, 'today', 340))
        self.assertTrue(tw.named(v, 'today', 320))
        self.assertEqual(tw.terms('today', 300), (('L', 240), ('W2', 300)))


class Quantiles(unittest.TestCase):
    def test_quantiles_are_order_statistics(self):
        q = tw.quantiles(list(range(1, 101)))
        self.assertEqual((q['q5'], q['q50'], q['q95'], q['n'], q['max'], q['at_least_240']), (6, 51, 96, 100, 100, 0))
        self.assertEqual(tw.quantiles([]), {'n': 0})


if __name__ == '__main__':
    unittest.main()
