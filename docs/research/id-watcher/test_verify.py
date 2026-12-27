import copy
import unittest
from itertools import product

import verify as v


def detection(i=0, hits=240):
    return [i, 1., 31., 3., 33., 1., "Turntable", 3, hits, "Confident"]


def matrix():
    return [dict(seed=seed, case=case, index=dict(old_moved=1, added_moved=1),
                 gaps=[] if case == "covered" else [[0, 60], [110, 160]],
                 arms={name: dict(correct="a", copies=["ab"], changed="") for name in v.ARMS})
            for seed, case in product(v.SEEDS, v.ADDED)]


class Check(unittest.TestCase):
    def test_missing_and_duplicate(self):
        rows = matrix()
        v.matrix(rows)
        for incomplete in (rows[1:], rows[:-1] + [rows[0]], []):
            with self.assertRaisesRegex(ValueError, "trial"):
                v.matrix(incomplete)

    def test_vacuous(self):
        rows = matrix()
        for row in rows:
            row["arms"]["control"]["correct"] = ""
        with self.assertRaisesRegex(ValueError, "uninformative"):
            v.matrix(rows)

    def test_changed_evidence(self):
        rows = matrix()
        rows[0]["arms"]["control"]["changed"] = "a"
        with self.assertRaisesRegex(ValueError, "controlled"):
            v.matrix(rows)

    def test_remap_order_and_evidence(self):
        ref = v.by_file([detection(1), detection(1, 260), detection(0, 300)], "ma")
        original = [detection(), detection(0, 260)]
        self.assertEqual(v.changed(ref, v.by_file(original, "a"), "a"), "")
        for bad in (original[::-1], original[:1], [detection(0, 241), original[1]]):
            self.assertEqual(v.changed(ref, v.by_file(bad, "a"), "a"), "a")

    def test_wrong_id_and_grade(self):
        with self.assertRaisesRegex(ValueError, "unknown"):
            v.validate([detection(-1)], "a", 40)
        with self.assertRaisesRegex(ValueError, "grade"):
            v.validate([detection(0, 239)], "a", 40)

    def test_id_swap_and_missing_copy(self):
        rows = [detection(), detection(1)]
        cell = dict(calls=[dict(range=[0, 320000], actual=v.groups(rows), local=rows)],
                    result=dict(raw=rows, groups=v.groups(rows)))
        v.check_cell(cell, "ab", [[0, 320000]])
        for ids in ([1, 0], [0]):
            changed = copy.deepcopy(cell)
            changed["calls"][0]["actual"][0][0] = ids
            with self.assertRaisesRegex(ValueError, "shared"):
                v.check_cell(changed, "ab", [[0, 320000]])

    def test_offsets(self):
        rows = [detection()]
        restored = [detection()]
        restored[0][1:3] = [11., 41.]
        cell = dict(calls=[dict(range=[80000, 400000], actual=v.groups(rows), local=rows)],
                    result=dict(raw=restored, groups=v.groups(restored)))
        v.check_cell(cell, "a", [[80000, 400000]])
        restored[0][3] += 10
        with self.assertRaisesRegex(ValueError, "restore"):
            v.check_cell(cell, "a", [[80000, 400000]])

    def test_context_and_wrong_version(self):
        truth = {"a": [(0, 60, 2)]}
        result = v.score([detection(), detection(1)], "ac", truth)
        self.assertEqual((result["correct"], result["wrong"], result["complete"]), ("a", "c", 0))
        self.assertFalse(v.aligned(detection(), (1, 31, 5)))
        self.assertFalse(v.aligned(detection(), (50, 80, 52)))

    def test_alias_is_not_an_unplayed_file(self):
        alias = detection()
        alias[3:5] = [4.2, 34.2]
        result = v.score([alias, detection(1), detection(2)], "abc",
                         {"a": [(0, 64, 0)], "b": [(0, 64, 0)]}, loop=True)
        self.assertEqual((result["wrong"], result["timing"], result["aliases"]), ("c", "ab", "a"))
        self.assertEqual(result["correct"], "")

    def test_overlap_and_grade(self):
        result = v.occurrences([detection()], "a", {"a": [(1, 31, 3), (36, 66, 3)]},
                               [[0, 31*v.RATE]])
        self.assertEqual(result, {"a0": [30*v.RATE, "Confident"], "a1": [0, "None"]})

    def test_coverage_is_distinct_from_no_listed_gap(self):
        old = v.groups([detection()])
        self.assertFalse(v.condition("blend", old, []))
        self.assertTrue(v.condition("edges", old, [[45, 98]]))
        self.assertFalse(v.condition("edges", old, [[0, 98]]))

    def test_cutoff_and_postings(self):
        lists = {i: 1 for i in range(150)}
        lists.update({1: 5, 2: 3, 3: 3})
        self.assertEqual(v.cutoff(lists), (3, 2, {1}))
        names = v.keys("single")
        data = {k: dict(keys=list(ids), lists=[[1, 2 if k == "full" else 1]], skipped=[])
                for k, ids in names.items()}
        v.audit(data, names)
        data["control"]["lists"][0][1] = 2
        with self.assertRaisesRegex(ValueError, "postings"):
            v.audit(data, names)
        data["full"]["keys"].reverse()
        with self.assertRaisesRegex(ValueError, "ID order"):
            v.audit(data, names)

    def test_possible_in_confident_play(self):
        possible = detection(0, 80)
        possible[1:3] = [60., 80.]
        possible[-1] = "Possible"
        self.assertEqual(v.gaps(v.groups([detection(), possible]), 125), [[80., 125]])
        self.assertEqual(v.gaps(v.groups([possible]), 125), [[0, 125]])

    def test_pad_clip_merge(self):
        self.assertEqual(v.ranges("added_pad", [[3, 54], [84, 150]], 160*v.RATE),
                         [[0, 160*v.RATE]])
        self.assertEqual(v.ranges("added_gap", [], 160*v.RATE), [])


if __name__ == "__main__":
    unittest.main()
