import copy
import math
import unittest

from accept import accept_trial
import check as c


def cell(ids=("m", "n")):
    keys = list(ids)
    i = keys.index("m")
    rows = [[i, 1., 31., 3., 33., 1., "Turntable", 4, 240, "Fitted", "Confident"],
            [i, 40., 51., 3., 14., 1., "Turntable", 2, 60, "Fitted", "Possible"],
            [i, 55., 66., 3., 14., 1., "Turntable", 2, 9, "Ladder", "Weak"]]
    return dict(keys=keys, skipped=[1], result=dict(raw=rows, groups=c.watcher.groups(rows)),
                lines=[[i, w, 1., 2., 3., 1., "Turntable", n] for w,n in enumerate([5,5,4])],
                chains=[[0, 1], [0, 1], [1, 2]])


class Check(unittest.TestCase):
    def test_exact_fields(self):
        for i in range(1, 11):
            other = cell()
            r = other["result"]["raw"][0]
            r[i] = math.nextafter(r[i], math.inf) if isinstance(r[i], float) else (r[i]+1 if isinstance(r[i], int) else "changed")
            diff = c.changes(cell(), other, "mn")
            self.assertEqual(diff["fields"], [c.FIELDS[i-1]])
            self.assertEqual(diff["files"], ["m"])

    def test_order_and_empty(self):
        a, b = cell(), cell("nm")
        self.assertTrue(c.changes(a, b, "mn")["ordered"])
        b["result"]["raw"].reverse()
        self.assertFalse(c.changes(a, b, "mn")["ordered"])
        b["result"]["raw"].clear()
        self.assertEqual(c.changes(a, b, "mn")["confident"], ["m"])

    def test_hidden_weak(self):
        a, b = cell(), cell()
        b["result"]["raw"].pop()
        self.assertEqual(a["result"]["groups"], b["result"]["groups"])
        self.assertEqual(c.changes(a, b, "mn")["files"], ["m"])

    def test_validation(self):
        a = cell()
        c.check_cell(a, list("mn"), {1}, 70)
        for key, fault in (("keys", list("nm")), ("skipped", []),
                           ("chains", [[0, 0]]*3), ("chains", [])):
            with self.assertRaises(ValueError):
                c.check_cell(dict(a, **{key: fault}), list("mn"), {1}, 70)
        for idx, value in ((0, -1), (8, 239), (9, "Ladder"), (10, "Weak")):
            b = copy.deepcopy(a)
            b["result"]["raw"][0][idx] = value
            with self.assertRaises(ValueError):
                c.check_cell(b, list("mn"), {1}, 70)

    def test_copy_and_one_bit(self):
        a = cell()["result"]["raw"][0]
        b = [1] + a[1:]
        self.assertEqual(len(c.watcher.groups([a,b])), 1)
        b[4] = math.nextafter(b[4], -math.inf)
        self.assertEqual(len(c.watcher.groups([a,b])), 2)

    def test_boundary_and_new_hash(self):
        # 150 old lists, rank two. Both sides keep a tie across the cut.
        lists = [[0, 5, 5, 1], [1, 3, 3, 2], [2, 3, 3, 1], [3, 3, 3, 1]]
        lists.extend([i, 1, 1, 2] for i in range(4, 150))
        lists.append([150, 0, 7, 0])
        p, stats, _, _ = c.plans(lists, "mn", None)
        self.assertEqual(p["old"], {0})
        self.assertTrue(stats["old"][-1])
        self.assertEqual(p["reverse"], {0, 150})
        self.assertEqual(p["open"], {0})
        self.assertEqual(stats["affected"], [])

    def test_changed_untouched_and_absent(self):
        lists = [[i, 1, 1, 2] for i in range(200)]
        lists[0] = [0, 1, 65, 1]
        p, stats, _, _ = c.plans(lists, "mn", None)
        self.assertEqual(p["forward"], {0})
        self.assertEqual(stats["affected"], ["m"])
        self.assertTrue(stats["full"][-1])
        self.assertEqual(stats["crossed64"], 1)
        for mask in (0, 3, 4):
            lists[0][-1] = mask
            with self.assertRaises(ValueError):
                c.plans(lists, "mn", None)

    def test_zero_span_and_pass(self):
        a = cell()
        a["result"]["raw"][-1][1:5] = [60., 60., 4., 4.]
        a["result"]["raw"][-1][9] = "Fitted"
        a["chains"][-1] = [0,1]
        c.check_cell(a, list("mn"), {1}, 70)
        a["result"]["raw"][-1][9] = "Ladder"
        with self.assertRaisesRegex(ValueError, "chain pass"):
            c.check_cell(a, list("mn"), {1}, 70)
        a["chains"][-1] = [1,2]
        a["result"]["raw"][-1][8] = 8
        with self.assertRaisesRegex(ValueError, "unrefined"):
            c.check_cell(a, list("mn"), {1}, 70)

    def test_swapped_ids_and_equal_strength(self):
        a = cell()
        raw = a["result"]["raw"]
        raw.insert(1, [1, 2., 32., *raw[0][3:]])
        a["result"]["groups"] = c.watcher.groups(raw)
        a["lines"].extend([[1, *l[1:]] for l in a["lines"][:2]])
        a["chains"].insert(1, [3,4])
        c.check_cell(a, list("mn"), {1}, 70)
        b = copy.deepcopy(a)
        b["result"]["raw"][0][0], b["result"]["raw"][1][0] = 1, 0
        b["result"]["groups"] = c.watcher.groups(b["result"]["raw"])
        with self.assertRaisesRegex(ValueError, "chain ID"):
            c.check_cell(b, list("mn"), {1}, 70)
        b = copy.deepcopy(a)
        for items in (b["result"]["raw"], b["chains"]):
            items[:2] = reversed(items[:2])
        c.check_cell(b, list("mn"), {1}, 70)
        diff = c.changes(a,b,"mn")
        self.assertFalse(diff["ordered"])
        self.assertEqual(diff["files"], [])

    def test_retention_even_when_groups_agree(self):
        a, b = cell(), cell()
        b["result"]["raw"].pop()
        self.assertEqual(c.retention(a,b,"mn",["n"])["violations"], ["m"])
        self.assertTrue(c.retention(a,b,"mn","mn")["vacuous"])

    def test_reject_valid_but_different_weak_endpoint(self):
        left, right = cell(), cell()
        same = c.changes(left, right, "mn")
        comparisons = dict.fromkeys(("forward", "reverse", "open", "new", "novel_old"), same)
        row = dict(seed=22551, case="shorter", comparisons=comparisons,
                   retention=dict(violations=[]), groups=dict(updated=dict(exact=True), hybrid=True))
        accept_trial(row)
        weak = right["result"]["raw"][-1]
        weak[4] = math.nextafter(weak[4], math.inf)
        c.check_cell(right, list("mn"), {1}, 70)
        self.assertEqual(left["result"]["groups"], right["result"]["groups"])
        comparisons["forward"] = c.changes(left, right, "mn")
        with self.assertRaisesRegex(ValueError, "forward detections"):
            accept_trial(row)

    def test_reject_failed_controls(self):
        same = c.changes(cell(), cell(), "mn")
        row = dict(seed=22501, case="isolated",
                   comparisons=dict.fromkeys(("forward", "reverse", "open", "new", "novel_old"), same),
                   retention=dict(violations=[], discriminates=True),
                   groups=dict(updated=dict(exact=True), hybrid=True))
        accept_trial(row)
        for key, bad in (("retention", dict(violations=["n"], discriminates=True)),
                         ("retention", dict(violations=[], discriminates=False)),
                         ("groups", dict(updated=dict(exact=False), hybrid=True)),
                         ("groups", dict(updated=dict(exact=True), hybrid=False))):
            with self.assertRaises(ValueError):
                accept_trial(dict(row, **{key: bad}))

    def test_missing_case(self):
        with self.assertRaises(ValueError):
            c.score([], [])


if __name__ == "__main__":
    unittest.main()
