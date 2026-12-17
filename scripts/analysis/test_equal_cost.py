#!/usr/bin/env python3
"""Tests of equal_cost.py's rules, matched points and counts on made-up
detections. Run: python3 scripts/analysis/test_equal_cost.py"""

import os
import sys
import unittest

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import equal_cost as ec  # noqa: E402


def inv(lines):
    return dict(lines=lines, hits=sum(lines), windows=len(lines))


class Rules(unittest.TestCase):
    def test_ladder_needs_three_windows(self):
        self.assertTrue(ec.ladder_passes(240, dict(hits=240, windows=3)))
        self.assertFalse(ec.ladder_passes(240, dict(hits=239, windows=3)))
        self.assertFalse(ec.ladder_passes(60, dict(hits=900, windows=2)))

    def test_r_rule_from_lines(self):
        self.assertTrue(ec.r_passes(ec.R_RULE, inv([30, 30, 20])))       # A: 80 in 3 windows
        self.assertFalse(ec.r_passes(ec.R_RULE, inv([30, 30, 9])))       # A 69; T counts 2 windows
        self.assertFalse(ec.r_passes(ec.R_RULE, inv([20, 20, 20, 9])))   # A 69; T 60
        self.assertTrue(ec.r_passes(ec.R_RULE, inv([5, 30, 30, 15])))    # A 80
        self.assertTrue(ec.r_passes(ec.R_RULE, inv([30, 30, 12])))       # T: 72 over 3 counted windows

    def test_floor_drops_weak_windows_from_t(self):
        # 3 windows but one under 10 hits: T counts 2 windows, A needs 80.
        self.assertFalse(ec.r_passes(ec.R_RULE, inv([40, 30, 9])))
        self.assertTrue(ec.r_passes(ec.R_RULE, inv([40, 31, 9])))        # A 80

    def test_r_rule_from_a_report_record(self):
        det = dict(hits=75, windows=3, counted=dict(windows=3, hits=75))
        self.assertTrue(ec.r_passes(ec.R_RULE, det))
        self.assertFalse(ec.r_passes(ec.raised(4), det))
        self.assertEqual(ec.r_reach(det), 3)

    def test_reach_is_the_last_passing_k(self):
        for lines in ([30, 30, 20], [12, 12, 12, 40], [50, 50], [9, 9, 9, 9, 50]):
            det = inv(lines)
            reach = ec.r_reach(det)
            if reach is None:
                self.assertFalse(any(ec.r_passes(ec.raised(k), det) for k in range(-80, 200)))
            else:
                self.assertTrue(ec.r_passes(ec.raised(reach), det))
                self.assertFalse(ec.r_passes(ec.raised(reach + 1), det))


def query(family, hits):
    return dict(family=family, dets=[dict(role='related', hits=h, windows=3) for h in hits]
                + [dict(role='other', hits=999, windows=3)])


class Matched(unittest.TestCase):
    def test_lowest_rule_naming_no_more(self):
        fixed = [query('a', [100]), query('b', [100]), query('b', [100])]        # cost 3 at 50
        moving = [query('a', [120]), query('b', [90]), query('b', [70]), query('b', [60])]
        count_fixed = lambda qs, f: ec.related(qs, lambda d: ec.ladder_passes(50, d), f)
        count_moving = lambda qs, h, f: ec.related(qs, lambda d: ec.ladder_passes(h, d), f)
        m = ec.matched(fixed, moving, ['a', 'b'], range(50, 200), count_fixed, count_moving)
        self.assertEqual(m['full'], 61)                    # 120, 90, 70 pass: 3
        # Family a left out: cost 2, moving b names 90 and 70 from 61.
        # Family b left out: cost 1, moving a names 120 at any rule: 50.
        self.assertEqual(m['families_left_out'], {'a': 61, 'b': 50})
        self.assertEqual(m['spread'], [50, 61])

    def test_other_roles_cost_nothing(self):
        self.assertEqual(ec.related([query('a', [])], lambda d: True), 0)


class Counts(unittest.TestCase):
    def test_boot_diff_point_and_units(self):
        out = ec.boot_diff([True, False, False, True], [True, True, False, True], ['x', 'x', 'y', 'z'], n=200)
        self.assertEqual(out['points'], 25.0)
        self.assertEqual(out['units'], 3)
        self.assertLessEqual(out['low'], out['points'])
        self.assertGreaterEqual(out['high'], out['points'])

    def test_others_counts_pairs_once(self):
        d = lambda asset, group, hits: dict(asset=asset, group=group, hits=hits, windows=3, measured=False)
        rows = [dict(key=(1,), cluster='p', asset='p', condition='control', seconds=30,
                     dets=[d('x', 'd', 300), d('x', 'd', 250), d('y', 'c', 300), d('z', 'd', 100)]),
                dict(key=(2,), cluster='p', asset='p', condition='clipping', seconds=30,
                     dets=[d('x', 'd', 300)])]
        o = ec.others(rows, lambda det: ec.ladder_passes(240, det))
        self.assertEqual((o['d_recording_file'], o['d_query_file']), (1, 2))
        self.assertEqual((o['c_recording_file'], o['c_query_file']), (1, 1))
        self.assertEqual(o['d_recording_file_stranger'], 1)


if __name__ == '__main__':
    unittest.main()
