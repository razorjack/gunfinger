"""Tests of longer_plays.py's paired comparison and registered answer."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import longer_plays as lp  # noqa: E402


def panel(n):
    return {'conditions': ['control'], 'speeds_percent': [-3.0], 'lengths_seconds': [30.0, 60.0],
            'left_out_lengths_seconds': [60.0],
            'excerpts': [{'number': i, 'arm': 'present' if i < n else 'absent'} for i in range(n + 1)]}


def scored(rights):
    """rights: {(number, seconds): (invariant right, ladder right)}"""
    return {(n, 'control', -3.0, s): {'invariant': (a, []), 'ladder': (b, [])}
            for (n, s), (a, b) in rights.items()}


class Expected(unittest.TestCase):
    def test_left_out_arms_play_their_own_lengths(self):
        keys = lp.expected_queries(panel(2))
        self.assertEqual(keys, {(0, 'control', -3.0, 30.0), (0, 'control', -3.0, 60.0),
                                (1, 'control', -3.0, 30.0), (1, 'control', -3.0, 60.0),
                                (2, 'control', -3.0, 60.0)})


class Paired(unittest.TestCase):
    def test_a_lead_counts_only_with_its_interval_above_zero(self):
        p = panel(20)
        # R right on all 20, the ladder on 14 at 60 s: +30 points, and a
        # resample without any of the 6 is rarer than 2.5%. With 3 of 20 it
        # is not ((17/20)^20 = 3.9%), so the lower end is 0.
        for missed, above in ((6, True), (3, False)):
            rights = {(i, 60.0): (True, i >= missed) for i in range(20)}
            rights.update({(i, 30.0): (True, True) for i in range(20)})
            s = scored(rights)
            sixty = [r for r in lp.table(p, sorted(s), s) if r['seconds'] == 60.0][0]
            self.assertEqual((sixty['invariant'], sixty['ladder']), (20, 20 - missed))
            self.assertAlmostEqual(sixty['difference_points'], 5.0 * missed)
            self.assertEqual(sixty['interval'][0] > 0.0, above)
            self.assertEqual(sixty['only_invariant_numbers'], list(range(missed)))

    def test_the_verdict_follows_the_count_of_conditions(self):
        def row(condition, diff, lo):
            return {'arm': 'present', 'seconds': 60.0, 'condition': condition,
                    'difference_points': diff, 'interval': [lo, 50.0]}
        rows = [row(lp.PRIMARY[0], 12.0, 2.0), row(lp.PRIMARY[1], 9.9, 1.0),
                row(lp.PRIMARY[2], 30.0, 0.0), row(lp.PRIMARY[3], 0.0, -5.0)]
        self.assertEqual(lp.primary(rows)['count'], 1)
        self.assertEqual(lp.primary(rows)['verdict'], 'one condition')
        rows[1] = row(lp.PRIMARY[1], 10.0, 0.5)
        self.assertEqual(lp.primary(rows)['verdict'], 'survives')
        self.assertIsNone(lp.primary(rows[:3]))

    def test_the_interval_is_the_mean_when_every_recording_agrees(self):
        self.assertEqual(lp.bootstrap([100.0] * 5, 'a cell'), (100.0, 100.0))

    def test_a_cells_interval_does_not_depend_on_the_other_cells(self):
        p = panel(20)
        rights = {(i, 60.0): (True, i >= 4) for i in range(20)}
        s = scored(rights)
        alone = lp.table(p, sorted(s), s)[0]['interval']
        rights.update({(i, 30.0): (i % 3 == 0, True) for i in range(20)})
        s = scored(rights)
        both = [r for r in lp.table(p, sorted(s), s) if r['seconds'] == 60.0][0]['interval']
        self.assertEqual(alone, both)


class Partner(unittest.TestCase):
    def test_the_partners_title_relative_is_never_the_played_recordings_answer(self):
        excerpt = {'cluster': 'p', 'partner': {'cluster': 'q'}}
        of = {}
        titles = {'p': {'q'}, 'q': {'p'}}
        self.assertEqual(lp.group_of('q', excerpt, True, of, titles, {})[0], 'partner')
        self.assertEqual(lp.group_of('p', excerpt, True, of, titles, {})[0], 'a')
        self.assertEqual(lp.group_of('q', excerpt, False, of, titles, {})[0], 'b')


class OverLength(unittest.TestCase):
    def test_gains_and_losses_pair_the_same_recording(self):
        p = panel(3)
        rights = {(0, 30.0): (False, False), (0, 60.0): (True, True),
                  (1, 30.0): (True, True), (1, 60.0): (False, True),
                  (2, 30.0): (True, False), (2, 60.0): (True, True)}
        s = scored(rights)
        out = {r['engine']: r for r in lp.over_length(p, sorted(s), s)}
        self.assertEqual((out['invariant']['gained'], out['invariant']['lost']), (1, 1))
        self.assertEqual((out['ladder']['gained'], out['ladder']['lost']), (2, 0))


class Windows(unittest.TestCase):
    def test_the_ladder_needs_240_hits_in_3_leading_windows(self):
        # (window, hits, ...): the strongest line per window counts.
        lines = [(0, 50), (0, 90), (1, 70), (2, 60), (3, 40), (5, 200)]
        self.assertEqual(lp.ladder_needed(lines, 6), 4)
        self.assertIsNone(lp.ladder_needed(lines, 3))
        self.assertEqual(lp.ladder_needed([(0, 300), (1, 300)], 6), None)

    def test_r_needs_its_rule_on_the_leading_windows(self):
        # A40 at quota 40: 80 hits in 3 windows.
        lines = [[0, 30, 0.0, 9.0], [1, 30, 10.0, 19.0], [2, 10, 20.0, 29.0], [3, 30, 30.0, 39.0]]
        self.assertEqual(lp.invariant_needed(lines, 6), 4)
        self.assertIsNone(lp.invariant_needed(lines[:3], 3))


if __name__ == '__main__':
    unittest.main()
