#!/usr/bin/env python3
"""Tests of window_rules.py: the replay of the second pass's count, each
rule on synthetic hits, the continuous start and the play's onset."""

import os
import sys
import unittest

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import window_rules as wr  # noqa: E402

FPS = 62.5
W = 625.0


def record():
    return {'window_frames': W, 'frames_per_second': FPS, 'reach_frames': 24.0}


def candidate(times, devs=None):
    """A candidate whose hits lie at `times` (seconds), on the line unless
    `devs` says otherwise."""
    frames = [t * FPS for t in times]
    d = {'measured': {'hit_frames': frames, 'hit_deviations': devs or [0.0] * len(frames)}}
    return wr.Candidate(d, record())


def even(start, end, per_second):
    n = int(round((end - start) * per_second))
    return [start + (k + 0.5) / per_second for k in range(n)]


class Replay(unittest.TestCase):
    def test_the_densest_run_is_the_first_longest_within_two_frames(self):
        self.assertEqual(wr.densest([0.0, 0.5, 1.9, 2.1, 3.0, 3.5]), (2, 6))
        # Of two runs of equal length the first is kept.
        self.assertEqual(wr.densest([0.0, 0.5, 1.0, 5.0, 5.5, 6.0]), (0, 3))
        self.assertEqual(wr.densest([0.0, 3.0, 3.5, 4.0, 4.5]), (1, 5))
        self.assertEqual(wr.densest([]), (0, 0))

    def test_a_window_counts_its_densest_run_of_three_or_more(self):
        frames = [10.0, 20.0, 30.0, 40.0, 700.0, 710.0]
        devs = [0.0, 0.5, 1.0, 9.0, 0.0, 0.1]
        windows = wr.measure(frames, devs, 0.0, W, 24.0)
        self.assertEqual([(w, len(m)) for w, m in windows], [(0, 3)])

    def test_hits_beyond_the_reach_are_left_out(self):
        frames = [10.0, 20.0, 30.0]
        self.assertEqual(wr.measure(frames, [24.5, 24.5, 24.5], 0.0, W, 24.0), [])
        self.assertEqual(len(wr.measure(frames, [24.0, 24.0, 24.0], 0.0, W, 24.0)), 1)

    def test_a_start_moves_the_window_edges(self):
        self.assertEqual(wr.shift_of(0, W), 0.0)
        self.assertEqual(wr.shift_of(5, W), W / 2)
        self.assertEqual(wr.shift_of(3, W), W * 0.7)
        # Hits from 4 to 6 s: one window from 0 s, two from 5 s.
        c = candidate(even(4.0, 6.0, 10))
        self.assertEqual(len(c.at(0)), 1)
        self.assertEqual(len(c.at(5)), 2)


class Rules(unittest.TestCase):
    def test_a_15_s_play_has_three_windows_only_where_the_grid_falls_well(self):
        # 20 hits per second from 8 to 23 s: windows 0, 1, 2 from 0 s
        # (8-10, 10-20, 20-23); from 5 s: 5-15 and 15-25 only.
        c = candidate(even(8.0, 23.0, 20))
        s = c.strengths()
        self.assertEqual(s['L@0'], 300)
        self.assertEqual(s['L@5'], 0)
        self.assertEqual(s['L2r'], 300)
        self.assertEqual(s['W2'], 300)

    def test_overlapping_windows_count_each_hit_once(self):
        c = candidate(even(8.0, 23.0, 20))
        s = c.strengths()
        # 3 windows from 0 s and 2 from 5 s: 5 windows, 300 distinct hits.
        self.assertEqual(s['V3'], 300)
        self.assertEqual(s['V4'], 300)

    def test_span_and_supported_time_differ_on_a_gap(self):
        # 15.5 s from the first to the last hit, but only 10 seconds hold
        # a hit: the span rule passes, supported time does not.
        times = even(0.0, 5.0, 40) + even(10.5, 15.5, 40) + [15.4]
        c = candidate(times)
        s = c.strengths()
        self.assertGreater(s['A15'], 0)
        self.assertEqual(s['S15'], 0)
        # 14.9 s of hits at 20 per second: 15 supported seconds, span under 15.
        c = candidate(even(0.0, 14.9, 20))
        s = c.strengths()
        self.assertEqual(s['A15'], 0)
        self.assertEqual(s['S15'], 298)

    def test_the_stretch_counts_aligned_hits_in_any_20_s(self):
        times = even(0.0, 30.0, 10)
        devs = [0.0] * len(times)
        # A second line 10 frames off is not aligned.
        times += even(0.0, 30.0, 5)
        devs += [10.0] * (len(times) - len(devs))
        c = candidate(times, devs)
        self.assertEqual(c.stretch(), 200)

    def test_the_continuous_start_agrees_with_fine_steps(self):
        c = candidate(even(8.0, 22.0, 20))
        exact = wr.found_shares([c])
        stepped = wr.found_shares([c], steps=1000)
        self.assertAlmostEqual(exact[0], stepped[0], places=2)
        self.assertAlmostEqual(exact[1], stepped[1], places=2)
        # 14 s of hits get 3 windows only when an edge falls within the
        # first 4 s of the play or so; either grid more often.
        self.assertGreater(exact[1], exact[0])
        self.assertLess(exact[0], 0.5)


    def test_the_second_decision_has_its_own_cuts(self):
        # 80 aligned hits at each of 1, 7 and 13 s: three windows when an
        # edge falls in (1, 7) and another in (7, 13) only, for 20% of
        # starts; either grid 40% (the reviewer's case).
        times = [1.0] * 80 + [7.0] * 80 + [13.0] * 80
        c = candidate(times, [0.01 * (k % 80) for k in range(240)])
        one, either = wr.found_shares([c])
        self.assertAlmostEqual(one, 0.2, places=3)
        self.assertAlmostEqual(either, 0.4, places=3)

    def test_two_candidates_pass_on_the_union_of_their_starts(self):
        a = candidate([1.0] * 80 + [7.0] * 80 + [13.0] * 80, [0.01 * (k % 80) for k in range(240)])
        b = candidate([6.0] * 80 + [12.0] * 80 + [18.0] * 80, [0.01 * (k % 80) for k in range(240)])
        one, _ = wr.found_shares([a, b])
        self.assertAlmostEqual(one, 0.4, places=3)


class Offsets(unittest.TestCase):
    def test_the_play_offset_follows_the_harness_rng(self):
        # Seed 0: splitmix64's first output for 0xb21ef000, as the review
        # computed it independently of this code.
        self.assertEqual(wr.brief_offset(0), 8.057)
        self.assertEqual(round(wr.brief_offset(7) * 1000) / 1000, wr.brief_offset(7))

    def test_names_of_plays_parse(self):
        self.assertEqual(wr.AMID.match('amid22.1s-fade').group(1), '22.1')
        self.assertEqual(wr.AMID.match('amid15s-cut').group(2), 'cut')
        self.assertIsNone(wr.AMID.match('amid15s-blend'))


if __name__ == '__main__':
    unittest.main()
