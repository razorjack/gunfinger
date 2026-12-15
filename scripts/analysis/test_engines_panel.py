"""Tests of engines_panel.py and the session 114 design of nas_panel.py."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import engines_panel as ep  # noqa: E402
import nas_panel as np_  # noqa: E402


class Design(unittest.TestCase):
    def test_own_speeds_are_read_from_the_names(self):
        self.assertEqual(np_.own_speed('key-lock-15pct'), -15.0)
        self.assertEqual(np_.own_speed('speed+10pct'), 10.0)
        self.assertIsNone(np_.own_speed('pitch-ride-2pct'))
        self.assertIsNone(np_.own_speed('control'))

    def test_the_design_plays_22_queries_per_excerpt(self):
        d = np_.DESIGNS['s114']
        plan = np_.query_plan(d['conditions'], d['speeds'])
        self.assertEqual(len(plan), 22)
        self.assertEqual(plan[:2], [('control', -5.0), ('control', 3.0)])
        self.assertIn(('key-lock+5pct', 5.0), plan)
        self.assertEqual(plan[-1], ('key-lock+15pct', 15.0))
        self.assertEqual(sum(1 for c, _ in plan if c in ep.BEYOND), 8)
        self.assertEqual(d['conditions'], ep.INSIDE + ep.BEYOND)

    def test_every_condition_has_one_family(self):
        d = np_.DESIGNS['s114']
        families = [ep.family_of(c) for c in d['conditions']]
        self.assertEqual(sorted(set(families)), sorted(ep.FAMILIES))
        self.assertEqual(set(ep.PREDICTIONS), set(ep.FAMILIES))


class Verdicts(unittest.TestCase):
    def test_directional_predictions_need_two_points(self):
        self.assertEqual(ep.verdict('invariant', 2.0), 'confirmed')
        self.assertTrue(ep.verdict('invariant', 1.9).startswith('not shown'))
        self.assertEqual(ep.verdict('invariant', -2.0), 'reversed')
        self.assertEqual(ep.verdict('ladder', -3.0), 'confirmed')
        self.assertEqual(ep.verdict('ladder', 2.5), 'reversed')

    def test_level_is_confirmed_under_the_margin_only(self):
        self.assertTrue(ep.verdict('level', 1.9).startswith('confirmed'))
        self.assertTrue(ep.verdict('level', -1.9).startswith('confirmed'))
        self.assertEqual(ep.verdict('level', 2.0), 'reversed (invariant ahead)')
        self.assertEqual(ep.verdict('level', -2.0), 'reversed (ladder ahead)')


class Paired(unittest.TestCase):
    def rows(self, rights):
        return {(n, 'control', -5.0): {'cluster': f'c{n // 2}', 'right': r}
                for n, r in enumerate(rights)}

    def test_gains_losses_points_and_clusters(self):
        a = self.rows([True, True, False, True])
        b = self.rows([True, False, True, False])
        c = ep.compare(a, b, list(a))
        self.assertEqual((c['gains'], c['losses']), (2, 1))
        self.assertAlmostEqual(c['points'], 25.0)
        self.assertEqual((c['gain_clusters'], c['loss_clusters']), (2, 1))
        self.assertEqual((c['clusters_ahead'], c['clusters_behind'], c['clusters_level']), (1, 0, 1))

    def test_a_system_that_did_not_search_the_family_is_not_compared(self):
        a = self.rows([True, False])
        self.assertIsNone(ep.compare(a, {}, list(a)))
        self.assertIsNone(ep.tally({}, list(a)))
        self.assertEqual(ep.tally(a, list(a))['right'], 1)

    def test_blends_include_the_beatmatched(self):
        self.assertTrue(ep.is_blend('beatmatched-0db'))
        self.assertTrue(ep.is_blend('blend--6db'))
        self.assertFalse(ep.is_blend('needle-skip-2s'))


if __name__ == '__main__':
    unittest.main()
