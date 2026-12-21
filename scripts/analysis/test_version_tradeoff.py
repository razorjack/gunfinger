import unittest
from collections import defaultdict

from version_tradeoff import calibrate, equal_cost, observations, outside, spans, strength

RECORDINGS = {"a": "a", "copy": "a", "b": "b", "c": "c"}


def line(asset, support):
    return dict(asset=asset, track_start_seconds=7, speed=1, hits=250, support=support)


def count(arm, truth, detections):
    row = dict(arm=arm, truth=truth, relative="b", detections=detections)
    return observations(row, RECORDINGS, .6, defaultdict(list), {frozenset("ab"): "related"})[0]


class TestTradeoff(unittest.TestCase):
    def test_require_five_patches_on_one_detection(self):
        self.assertEqual(strength(line("b", [1] * 4)), 0)
        c = count("present", ["a"], [line("a", [1] * 4), line("copy", [1] * 4)])
        self.assertEqual((c["true"], c["true_held"], c["true_files_held"]), (1, 1, 2))

    def test_keep_any_supported_copy_and_count_other_errors(self):
        c = count("present", ["a"], [line("a", [0] * 6), line("copy", [.6] * 5),
                                     line("b", [.5] * 9), line("c", [1] * 5)])
        self.assertEqual((c["true_held"], c["true_files_held"]), (0, 1))
        self.assertEqual((c["related_held"], c["other"], c["avoided_queries"]), (1, 1, 1))

    def test_absence_does_not_remove_second_deck(self):
        c = count("absent", ["a", "b"], [line("b", [1] * 5)])
        self.assertEqual((c["eligible"], c["true"], c["related"]), (1, 1, 0))
        c = count("absent", ["a"], [])
        self.assertEqual((c["eligible"], c["unresolved"], c["empty"]), (0, 0, 1))

    def test_pilot_uses_rip_positives_only(self):
        rows = [dict(arm=arm, truth=["a"], detections=[line(asset, [s] * 5)])
                for arm, asset, s in [("present", "a", .3), ("rip", "copy", .7), ("rip", "b", .4)]]
        self.assertEqual(calibrate(rows, RECORDINGS)["threshold"], .7)

    def test_oracle_considers_multiple_offsets_and_copies(self):
        result = dict(mix=dict(name="b"), detections=[
            dict(asset=a, start_seconds=i, end_seconds=i+1, hits=60)
            for a, i in [("a", 7), ("copy", 10)]])
        intervals = spans([result], RECORDINGS)["b", "a"]
        self.assertEqual(list(outside(line("b", [1] * 6), intervals, .6)), [8.9, 11.9])

    def test_oracle_accounts_for_lag(self):
        intervals = [(7.3, 7.95)]
        self.assertEqual(list(outside(line("a", [1, 1]), intervals, .6)), [])

    def test_budget_prefers_recall_at_equal_cost(self):
        names = [("true", 350), ("related", 300), ("related", 500)]
        self.assertEqual(equal_cost(names, 1), [dict(min_hits=301, true=1, related=1)])

    def test_equal_cost_brackets_ties(self):
        names = [("true", 251), ("true", 250)] + [("related", 250)] * 2
        self.assertEqual(equal_cost(names, 1), [dict(min_hits=251, true=1),
                                               dict(min_hits=250, true=2, related=2)])
