#!/usr/bin/env python3
"""Tests of grid_cost.py's systems, matched rules, roles and reading on
made-up detections. Run: python3 scripts/analysis/test_grid_cost.py"""

import json
import os
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import grid_cost as gc  # noqa: E402


def lad(grid, hits, windows, role='related', start=0.0, end=10.0):
    return dict(grid=grid, hits=hits, windows=windows, role=role, start_seconds=start, end_seconds=end)


def inv(grid, lines, role='related'):
    return dict(grid=grid, lines=lines, hits=sum(lines), windows=len(lines), role=role)


related = lambda d: d['role'] == 'related'


class Systems(unittest.TestCase):
    def test_the_plain_ladder_reads_the_first_grid_only(self):
        dets = [lad(2, 300, 3)]
        self.assertFalse(gc.passes('L', 240, dets, related))
        self.assertTrue(gc.passes('L+2', 240, dets, related))

    def test_the_two_grids_hits_are_never_added(self):
        dets = [lad(1, 200, 3), lad(2, 200, 3)]
        self.assertFalse(gc.passes('L+2', 240, dets, related))
        self.assertTrue(gc.passes('L+2', 200, dets, related))

    def test_three_windows_on_one_grid(self):
        dets = [lad(1, 400, 2), lad(2, 400, 2)]
        self.assertFalse(gc.passes('L+2', 240, dets, related))

    def test_b15_is_240_hits_over_15_s_on_the_first_grid_in_any_windows(self):
        self.assertTrue(gc.passes('B15', 240, [lad(1, 240, 2, end=15.0)], related))
        self.assertFalse(gc.passes('B15', 240, [lad(1, 240, 2, end=14.9)], related))
        self.assertFalse(gc.passes('L+2|B15', 240, [lad(2, 240, 2, end=20.0)], related))
        self.assertTrue(gc.passes('L+2|B15', 240, [lad(1, 240, 2, end=20.0)], related))

    def test_r_plus_2_takes_either_grid_under_the_same_rule(self):
        dets = [inv(2, [30, 30, 20])]
        self.assertFalse(gc.passes('R', 0, dets, related))
        self.assertTrue(gc.passes('R+2', 0, dets, related))
        self.assertFalse(gc.passes('R+2', 9, dets, related))

    def test_the_role_test_applies(self):
        self.assertFalse(gc.passes('L', 240, [lad(1, 500, 5, role='other')], related))


class Matched(unittest.TestCase):
    def queries(self):
        # Family a: two queries the grid adds at 240; family b: one query
        # named by the first grid at 200.
        return [dict(family='a', dets=[lad(2, 250, 3)]),
                dict(family='a', dets=[lad(2, 260, 3), lad(1, 190, 3)]),
                dict(family='b', dets=[lad(1, 200, 3)]),
                dict(family='b', dets=[lad(1, 100, 3)])]

    def test_the_lowered_ladder_is_the_first_rule_naming_no_more(self):
        qs = self.queries()
        self.assertEqual(gc.cost_of(qs, 'L+2', 240), 2)
        m = gc.matched(qs, 'L+2', 240, 'L', range(60, 401), ['a', 'b'])
        # L names 3 at 100, 2 at 101-190, 1 at 191-200.
        self.assertEqual(m['full'], 101)
        self.assertEqual(m['cost'], 2)
        self.assertEqual(m['families_left_out'], {'a': 201, 'b': 60})

    def test_the_raised_grid_matches_the_plain_ladders_cost(self):
        qs = self.queries()
        self.assertEqual(gc.cost_of(qs, 'L', 240), 0)
        m = gc.matched(qs, 'L', 240, 'L+2', range(60, 401), ['a', 'b'])
        self.assertEqual(m['full'], 261)

    def test_added_names_the_second_grids_detection(self):
        rows = gc.added([dict(panel='p', query='q', family='a', dets=[lad(2, 250, 3) | dict(asset='x')])],
                        'L', 'L+2', 240)
        self.assertEqual([(r['query'], r['grid'], r['asset']) for r in rows], [('q', 2, 'x')])


class Reading(unittest.TestCase):
    def test_the_registered_reading(self):
        self.assertEqual(gc.reading(dict(points=6.0, low=1.0, high=11.0)), 'favours the grid')
        self.assertEqual(gc.reading(dict(points=-6.0, low=-11.0, high=-1.0)), 'favours the lower threshold')
        self.assertEqual(gc.reading(dict(points=0.5, low=-4.0, high=4.9)), 'no difference')
        self.assertEqual(gc.reading(dict(points=4.0, low=-1.0, high=9.0)), 'inconclusive')


class Roles(unittest.TestCase):
    def test_roles_follow_clusters_listed_files_and_the_partner(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, 'c.json')
            with open(path, 'w') as f:
                json.dump({'duplicates': [['p.mp3', 'p2.mp3'], ['r.mp3', 'r2.mp3'], ['b.mp3', 'b2.mp3']]}, f)
            roles = gc.Roles([path])
        s = dict(played='p.mp3', related='r.mp3', played_recording=['p3.mp3'], related_recording=['r3.mp3'])
        partner = dict(file='b.mp3')
        self.assertEqual(roles.of(s, 'p2.mp3', partner), 'played')
        self.assertEqual(roles.of(s, 'p3.mp3', partner), 'played')
        self.assertEqual(roles.of(s, 'r2.mp3', partner), 'related')
        self.assertEqual(roles.of(s, 'r3.mp3', partner), 'related')
        self.assertEqual(roles.of(s, 'b2.mp3', partner), 'partner')
        self.assertEqual(roles.of(s, 'b2.mp3'), 'other')
        self.assertEqual(roles.of(s, 'x.mp3', partner), 'other')


if __name__ == '__main__':
    unittest.main()
