"""Tests of composed.py's rules and its pooled additions."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import breaks as b  # noqa: E402
import composed as c  # noqa: E402

QUOTA = 40


class Rules(unittest.TestCase):
    def test_the_union_and_session_122s_rule_at_quota_40(self):
        # 116 hits in 3 windows are A58 at quota 40; 80 are A40.
        self.assertTrue(c.confident('U', [40, 40, 36], QUOTA))
        self.assertFalse(c.confident('U', [60, 50, 5], QUOTA))
        self.assertTrue(c.confident('A40T36', [60, 50, 5], QUOTA))
        self.assertTrue(c.confident('A40T36', [30, 30, 20], QUOTA))
        self.assertFalse(c.confident('A40T36', [35, 36, 8], QUOTA))
        # T3-36: three windows of at least 10 hits summing to 72.
        self.assertTrue(c.confident('A40T36', [20, 20, 32], QUOTA))
        self.assertFalse(c.confident('A40T36', [9, 30, 40], QUOTA))
        self.assertFalse(c.confident('A40T36', [9, 9, 9], QUOTA))
        self.assertFalse(c.confident('A40T36', [60, 60], QUOTA))
        # Every detection the union accepts, A40T36 accepts.
        for hits in ([40, 40, 36], [10, 10, 10, 60], [11, 11, 66]):
            if c.confident('U', hits, QUOTA):
                self.assertTrue(c.confident('A40T36', hits, QUOTA))


def line(window, hits, r0, first, last, speed=0.97):
    return b.Line((window, hits, speed, r0, first, last))


def midpoint_skip(hits=60, jump=2.0):
    out = []
    for w in range(3):
        lo, hi = 10.0 * w + 0.5, 10.0 * w + 9.5
        if lo < 15.0:
            out.append(line(w, hits, 100.0, lo, min(hi, 14.7)))
        if hi > 15.0:
            out.append(line(w, hits, 100.0 + jump, max(lo, 15.3), hi))
    return out


class Pooling(unittest.TestCase):
    def query(self, confident):
        return {'dets': [{'asset': 'x', 'confident': confident, 'span': (0.5, 29.5)}],
                'lines': {'x': midpoint_skip()}}

    def test_a_pooled_play_is_added_only_where_no_confident_detection_covers_it(self):
        self.assertEqual(c.files_of(self.query(False), QUOTA, True), {'x': 'pool'})
        self.assertEqual(c.files_of(self.query(True), QUOTA, True), {'x': 'rule'})
        self.assertEqual(c.files_of(self.query(False), QUOTA, False), {})


if __name__ == '__main__':
    unittest.main()
