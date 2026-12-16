"""Tests of rung_schedule.py: the rungs a detection names, the windows
restricted and their rungs, and the proposals."""

import unittest

import rung_schedule


def detection(asset, speed, windows, hits=40):
    return {"asset": asset, "speed": speed, "lines": [[w, hits, 10.0 * w, 10.0 * w + 9.9] for w in windows]}


class Rungs(unittest.TestCase):
    def test_a_speed_names_its_nearest_rung_and_the_margin_on_both_ladders(self):
        self.assertEqual(rung_schedule.rungs_of(1.0, 1), [19, 20, 21, 60, 61, 62])
        self.assertEqual(rung_schedule.rungs_of(0.9205, 2), [0, 1, 2, 41, 42, 43])
        self.assertEqual(rung_schedule.rungs_of(1.20, 3), [])

    def test_the_ladder_is_82_rungs_turntable_first(self):
        ladder = rung_schedule.ladder()
        self.assertEqual(len(ladder), 82)
        self.assertEqual(ladder[20], {"speed": 1.0, "playback": "turntable"})
        self.assertEqual(ladder[81], {"speed": 1.08, "playback": "key-locked"})


class Union(unittest.TestCase):
    def test_a58_or_t3_44_at_quota_40(self):
        lines = lambda hits: [[w, h] for w, h in enumerate(hits)]
        # A58: 116 hits in 3 windows at quota 40.
        self.assertTrue(rung_schedule.union_confident(lines([50, 50, 16]), 40))
        self.assertFalse(rung_schedule.union_confident(lines([50, 65]), 40))
        # T3-44: 88 hits in 3 windows of 10 hits or more.
        self.assertTrue(rung_schedule.union_confident(lines([30, 30, 28]), 40))
        self.assertFalse(rung_schedule.union_confident(lines([40, 40, 9]), 40))


class Windows(unittest.TestCase):
    def test_counted_windows_inside_a_run_are_restricted_and_edges_take_every_rung(self):
        confident = [detection("a", 1.0, range(2, 8))]
        listed, proposals = rung_schedule.schedule_of(100.0, confident, 0, 40, 0)
        self.assertEqual(len(listed), 11)
        self.assertEqual([w for w, rungs in enumerate(listed) if rungs is not None], [3, 4, 5, 6])
        self.assertEqual(listed[4], [20, 61])
        self.assertEqual(proposals, [{"file": "a", "windows": [2, 3, 4, 5, 6, 7]}])

    def test_a_window_below_a_quarter_of_the_quota_is_not_counted(self):
        weak = detection("a", 1.0, range(0, 6))
        weak["lines"][3][1] = 9
        listed, proposals = rung_schedule.schedule_of(60.0, [weak], 0, 40, 0)
        self.assertEqual([w for w, rungs in enumerate(listed) if rungs is not None], [1])
        self.assertEqual(proposals[0]["windows"], [0, 1, 2, 4, 5])

    def test_the_spread_gives_a_transition_both_records_rungs(self):
        outgoing = detection("a", 1.0, range(0, 10))
        incoming = detection("b", 1.04, range(10, 20))
        listed, _ = rung_schedule.schedule_of(200.0, [outgoing, incoming], 0, 40, 2)
        self.assertEqual(listed[7], [20, 61])
        self.assertEqual(listed[8], [20, 30, 61, 71])
        self.assertEqual(listed[11], [20, 30, 61, 71])
        self.assertEqual(listed[12], [30, 71])

    def test_a_detection_outside_the_ladder_counts_no_window_and_proposes_nothing(self):
        listed, proposals = rung_schedule.schedule_of(100.0, [detection("a", 1.2, range(0, 9))], 3, 40, 3)
        self.assertTrue(all(rungs is None for rungs in listed))
        self.assertEqual(proposals, [])


class Compare(unittest.TestCase):
    def test_seconds_covered_are_those_of_the_union_under_the_other_union(self):
        self.assertEqual(rung_schedule.union_seconds([(0, 10), (5, 20), (30, 40)]), 30)
        self.assertEqual(rung_schedule.covered_seconds([(0, 20), (30, 40)], [(10, 35), (15, 25)]), 15)

    def test_a_scheduled_play_keeps_one_full_play_at_most(self):
        self.assertEqual(rung_schedule.matched_plays([(0, 10), (20, 30), (50, 60)], [(5, 25)]), [True, False, False])
        self.assertEqual(rung_schedule.uncovered([(0, 20), (30, 40)], [(5, 10), (35, 50)]), [(0, 5), (10, 20), (30, 35)])

    def test_the_ladders_rule_without_a_flag(self):
        self.assertTrue(rung_schedule.ladder_confident({"windows": 3, "hits": 240, "fitted": True}))
        self.assertFalse(rung_schedule.ladder_confident({"windows": 3, "hits": 239, "fitted": True}))
        self.assertTrue(rung_schedule.ladder_confident({"windows": 3, "hits": 200}))
        self.assertFalse(rung_schedule.ladder_confident({"windows": 2, "hits": 900}))
        self.assertFalse(rung_schedule.ladder_confident({"windows": 9, "hits": 900, "confident": False}))


if __name__ == "__main__":
    unittest.main()
