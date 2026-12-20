#!/usr/bin/env python3
"""Tests of shifted_safety.py's counts on made-up results and lines.
Run: python3 scripts/analysis/test_shifted_safety.py"""

import os
import sys
import unittest

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shifted_safety as ss  # noqa: E402


def det(asset, hits, windows, role=None, start=0.0, end=10.0):
    d = dict(asset=asset, hits=hits, windows=windows, start_seconds=start, end_seconds=end)
    if role is not None:
        d["role"] = role
        d["level"] = "confident" if hits >= 240 and windows >= 3 else "possible"
    else:
        d["confident"] = hits >= 240 and windows >= 3
    return d


def row(scenario, length, index, offset, wrong_l, wrong_ls, right_l=False, right_ls=False,
        roles=None, played="p.mp3"):
    files = set(wrong_ls)
    return dict(query=f"{scenario}-silence-{offset}s-alone-{length}s", index=index,
                scenario=scenario, played=played, offset=offset, length=length,
                wrong_l=sorted(wrong_l), wrong_ls=sorted(wrong_ls), right_l=right_l,
                right_ls=right_ls, roles=roles or {f: "related" for f in files},
                added=[det(f, 300, 3) for f in set(wrong_ls) - set(wrong_l)])


class Rule(unittest.TestCase):
    def test_confident_needs_240_hits_in_3_windows(self):
        self.assertTrue(ss.confident(dict(hits=240, windows=3)))
        self.assertFalse(ss.confident(dict(hits=239, windows=3)))
        self.assertFalse(ss.confident(dict(hits=900, windows=2)))

    def test_names(self):
        m = ss.NAME.match("fire-2-silence-7s-alone-20s")
        self.assertEqual((m["scenario"], m["offset"], m["length"]), ("fire-2", "7", "20"))
        self.assertIsNone(ss.NAME.match("fire-2-alone-20s"))
        g = ss.GRID_NAME.match("03-15s-9")
        self.assertEqual((g["brief"], g["seconds"], g["offset"]), ("03", "15", "9"))


class Shared(unittest.TestCase):
    def rows(self):
        out = []
        for o in range(10):
            # Wrong at offsets 1-9 under L; the shifted grid adds offset 0.
            out.append(row("fire-2", 20, "played left out", o,
                           ["vip.mp3"] if o else [], ["vip.mp3"]))
            # Never wrong under L; L+S names an unrelated file at offset 3.
            out.append(row("dozer-1", 10, "played left out", o, [],
                           ["x.mp3"] if o == 3 else [], roles={"x.mp3": "other"}))
            # The played recording found: L at even offsets, L+S at all.
            out.append(row("dozer-1", 20, "everything", o, [], [],
                           right_l=o % 2 == 0, right_ls=True))
        return out

    def test_counts_in_every_unit_and_both_directions(self):
        out = ss.count_shared(self.rows())
        self.assertEqual(out["results"], 30)
        self.assertEqual(out["passages"], 3)
        self.assertEqual(out["l"]["wrong_result_file"], 9)
        self.assertEqual(out["ls"]["wrong_result_file"], 11)
        self.assertEqual(out["l"]["wrong_by_offset"][0], 0)
        self.assertEqual(out["ls"]["wrong_by_offset"][0], 1)
        self.assertEqual(len(out["added_result_file"]), 2)
        self.assertEqual(out["dropped_result_file"], [])
        self.assertEqual(len(out["l"]["passage_file"]), 1)
        self.assertEqual(len(out["ls"]["passage_file"]), 2)
        self.assertEqual(out["new_recording_file"], [["p.mp3", "x.mp3"]])
        self.assertEqual(out["new_passages"], [["dozer-1", 10, "played left out"]])

    def test_the_registered_reading(self):
        out = ss.count_shared(self.rows())
        self.assertFalse(out["reading"]["N1 no passage newly wrong"])
        self.assertFalse(out["reading"]["N2 no unrelated file newly named"])
        # 2 added of 30 results is over 2%.
        self.assertFalse(out["reading"]["N3 added wrong pairs within 2% of results"])
        self.assertFalse(out["reading"]["no worse"])
        # 1 added pair in 100 results is within 2%.
        fire = [r for r in self.rows() if r["scenario"] == "fire-2"]
        quiet = [row("quiet", 10, "everything", o % 10, [], []) for o in range(90)]
        out = ss.count_shared(fire + quiet)
        self.assertTrue(out["reading"]["N1 no passage newly wrong"])
        self.assertTrue(out["reading"]["N3 added wrong pairs within 2% of results"])

    def test_right_is_read_where_the_index_holds_the_played_recording(self):
        out = ss.count_shared(self.rows())
        self.assertEqual(out["l"]["right_of"], 10)
        self.assertEqual(out["l"]["right"], 5)
        self.assertEqual(out["ls"]["right"], 10)
        self.assertEqual(len(out["right_gained"]), 5)
        self.assertEqual(out["right_lost"], [])

    def test_the_advisers_arithmetic_pairs_offsets_5_s_apart(self):
        rows = [row("a", 20, "everything", o, ["v"] if o in (1, 5) else [], []) for o in range(10)]
        # {1, 5} or their partners {6, 0}: four offsets.
        self.assertEqual(ss.adviser_rows(rows), 4)


class Grid(unittest.TestCase):
    def test_a_play_answered_by_a_wrong_file_instead_is_an_identity_change(self):
        q = lambda conf: dict(name="00-10s-0", l=conf, ls=conf, apart_l=[], apart_ls=[],
                              right={"p.mp3"}, hits={})
        before = {(0, 10.0, o): q({"p.mp3"}) for o in range(10)}
        after = dict(before)
        after[(0, 10.0, 3)] = q({"w.mp3"})
        a, b = ss.flip_counts(before, after, sorted(before), "ls")
        self.assertEqual((a["queries_flipped"], a["right_lost"], a["identity_changes"]), (1, 1, 1))
        after[(0, 10.0, 3)] = q({"p.mp3", "w.mp3"})
        a, _ = ss.flip_counts(before, after, sorted(before), "ls")
        self.assertEqual((a["queries_flipped"], a["identity_changes"]), (1, 0))


class Lines(unittest.TestCase):
    def test_a_line_must_be_the_products_shifted_grid_and_one_per_render(self):
        line = dict(label="dir/a-silence-0s-alone-10s.mp3", lead_seconds=0, shifted=True,
                    first=[], second=[])
        self.assertIn("a-silence-0s-alone-10s", ss.lines_by_stem([line], "t"))
        with self.assertRaises(SystemExit):
            ss.lines_by_stem([dict(line, shifted=False, lead_seconds=5.0)], "t")
        with self.assertRaises(SystemExit):
            ss.lines_by_stem([line, line], "t")

    def test_the_first_grid_must_equal_the_reports(self):
        line = dict(first=[det("a", 300, 3)])
        ss.first_matches(line, [det("a", 300, 3, role="played")], "t")
        with self.assertRaises(SystemExit):
            ss.first_matches(line, [det("a", 299, 3, role="played")], "t")


class Roles(unittest.TestCase):
    def test_the_harness_role_from_the_runs_clusters(self):
        roles = ss.Roles.__new__(ss.Roles)
        roles.run_cluster_of = lambda f: {"p.mp3": {"p.mp3", "p2.mp3"}}.get(f, {f})
        roles.partner = {"z.mp3"}
        scenario = dict(played="p.mp3", related="r.mp3", related_recording=["r2.mp3"])
        self.assertEqual(roles.harness(scenario, "p2.mp3"), "played")
        self.assertEqual(roles.harness(scenario, "r2.mp3"), "related")
        self.assertEqual(roles.harness(scenario, "z.mp3"), "partner")
        self.assertEqual(roles.harness(scenario, "q.mp3"), "other")


if __name__ == "__main__":
    unittest.main()
