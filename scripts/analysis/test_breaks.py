"""Tests of breaks.py's pooled rule on lines made by hand."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import breaks as b  # noqa: E402

QUOTA = 20
V = 0.97
# The adviser's settings, which these hand-made lines are sized for.
RULE = dict(b.RULE, jump_max=4.0, total=58)


def line(window, hits, r0, first, last, speed=V):
    """A line of the play reference = r0 + speed t."""
    return b.Line((window, hits, speed, r0, first, last))


def skip(jump, at=15.0, hits=20, r0=100.0):
    """Lines of a 30 s play with a jump of `jump` reference seconds at
    `at`: before it r0 + V t, after it r0 + jump + V t."""
    out = []
    for w in range(3):
        lo, hi = 10.0 * w + 0.5, 10.0 * w + 9.5
        if lo < at:
            out.append(line(w, hits, r0, lo, min(hi, at - 0.3)))
        if hi > at:
            out.append(line(w, hits, r0 + jump, max(lo, at + 0.3), hi))
    return out


class PooledRule(unittest.TestCase):
    def test_a_skip_at_the_middle_passes_with_three_windows_counted_once(self):
        stage, info = b.pooled(skip(2.0), QUOTA, RULE)
        self.assertEqual(stage, 'pass')
        self.assertEqual(info['windows'], 3)
        # Windows 0 and 2 hold one side each, window 1 both: 20 + 20 + 20.
        self.assertAlmostEqual(info['total'], 60 * 20 / QUOTA)
        self.assertAlmostEqual(info['jump'], 2.0)

    def test_without_the_jump_the_lines_chain_and_no_pair_is_made(self):
        stage, _ = b.pooled(skip(0.0), QUOTA, RULE)
        self.assertEqual(stage, 'jump small')

    def test_a_jump_beyond_the_bound_is_refused(self):
        stage, info = b.pooled(skip(6.0), QUOTA, RULE)
        self.assertEqual(stage, 'jump')
        stage, _ = b.pooled(skip(6.0), QUOTA, dict(RULE, jump_max=8.0))
        self.assertEqual(stage, 'pass')

    def test_slopes_must_agree(self):
        lines = skip(2.0)
        lines = [b.Line((l.window, l.hits, l.speed + (0.01 if l.offset > 100 else 0), l.offset,
                         l.first, l.last)) for l in lines]
        stage, _ = b.pooled(lines, QUOTA, RULE)
        self.assertNotEqual(stage, 'pass')

    def test_sides_overlapping_in_the_query_are_never_paired(self):
        # Two copies of the file at once: both mappings over the whole query.
        lines = [line(w, 12, r0, 10.0 * w + 0.5, 10.0 * w + 9.5)
                 for w in range(3) for r0 in (100.0, 102.0)]
        stage, _ = b.pooled(lines, QUOTA, RULE)
        self.assertEqual(stage, 'no pair')

    def test_a_gap_over_five_seconds_is_refused(self):
        lines = [line(0, 12, 100.0, 0.5, 9.5), line(1, 12, 100.0, 10.5, 12.0),
                 line(2, 12, 102.0, 20.5, 29.5), line(3, 12, 102.0, 30.5, 39.5)]
        stage, _ = b.pooled(lines, QUOTA, RULE)
        self.assertEqual(stage, 'gap')

    def test_a_jump_back_does_not_count_the_same_reference_twice(self):
        # Back 2 s at 15: the second side replays the reference of the
        # first's last 2 s, about 2 / 9.2 of its span in window 1 is reused.
        stage, info = b.pooled(skip(-2.0, hits=20), QUOTA, RULE)
        self.assertEqual(stage, 'pass')
        self.assertLess(info['side2'], 40 * 20 / QUOTA)
        forward = b.pooled(skip(2.0, hits=20), QUOTA, RULE)[1]
        self.assertAlmostEqual(forward['side2'], 40 * 20 / QUOTA)

    def test_a_confident_detection_over_the_span_leaves_the_file_out(self):
        stage, _ = b.pooled(skip(2.0), QUOTA, RULE, confident_spans=[(0.5, 29.5)])
        self.assertEqual(stage, 'no pair')

    def test_weak_sides_and_totals_fail_in_order(self):
        self.assertEqual(b.pooled(skip(2.0, hits=6), QUOTA, RULE)[0], 'side')
        self.assertEqual(b.pooled(skip(2.0), QUOTA, dict(RULE, total=61))[0], 'total')

    def test_the_recipes_mappings(self):
        stretches, v = b.mappings('skip-2s-at18s', 50.0, -3.0)
        self.assertAlmostEqual(v, 0.97)
        self.assertEqual(stretches[0], (0.0, 18.0, 50.0))
        self.assertAlmostEqual(stretches[1][2], 50.0 - 2 * 0.97)
        stretches, _ = b.mappings('loop8bx2-at15s', 50.0, -3.0)
        self.assertEqual(len(stretches), 3)
        self.assertAlmostEqual(stretches[2][2], 50.0 - 0.97 * 8 * b.BEAT)
        self.assertEqual(b.mappings('control', 50.0, -3.0)[0], [(0.0, 30.0, 50.0)])
        self.assertTrue(b.is_break('cue+64b-at15s'))
        self.assertFalse(b.is_break('cut-at15s'))


if __name__ == '__main__':
    unittest.main()
