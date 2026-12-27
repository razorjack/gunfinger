"""Invented fixtures. No historical inputs."""

import csv
import io
import unittest
from fractions import Fraction as F

import check_engine_weights as audit
import engine_weights as ew


def row(n, a, b):
    return {"queries": n, "L": round(100.0 * a / n, 2), "R": round(100.0 * b / n, 2),
            "only_L": max(0, a - b), "only_R": max(0, b - a),
            "R_minus_L": round(100.0 * b / n - 100.0 * a / n, 2)}


def table():
    sizes = [80] * 4 + [108] * 2 + [100] * 11 + [564]
    entries = {ew.PREFIX + key: row(n, n // 2, n // 2) for key, n in zip(ew.ALL, sizes)}
    entries[ew.TOTAL] = row(2200, 1100, 1100)
    return entries


def budget(reading, limits, valid=True):
    return {
        "reading": reading, "budget": limits, "rule": {"L": 200, "R": 73}, "k": 1,
        "met": True, "recall": table(),
        "achieved_test": {"L": {"other": 0, "related": 0},
                          "R": {"other": 0 if valid else 1, "related": 0}},
        "tolerance": {"other": {"within": valid}, "related": {"within": True},
                      "all_within": valid},
    }


class Integers(unittest.TestCase):
    def test_rounding(self):
        self.assertEqual(ew.recover(3, 33.33), 1)
        self.assertEqual(ew.recover(32, 3.12), 1)
        self.assertEqual(ew.recover(5, 0), 0)
        self.assertEqual(ew.recover(5, 100), 5)

    def test_no_guessing(self):
        for inputs in [(0, 0), (20001, 50), (3, 33.34), (32, 3.13)]:
            with self.assertRaises(ValueError):
                ew.recover(*inputs)

    def test_pairing(self):
        self.assertEqual(ew.counts(row(3, 1, 2)).gap, F(1, 3))
        for change in ({"only_L": 1}, {"only_L": 2, "only_R": 3}, {"R_minus_L": 33.34}):
            with self.assertRaises(ValueError):
                ew.counts(row(3, 1, 2) | change)

    def test_partition(self):
        self.assertEqual(ew.pool(ew.read_cells(table()), ew.BREAKS).n, 536)
        for key in (ew.FIXED[0], ew.DRAWN[1], ew.REST[-1]):
            data = table()
            del data[ew.PREFIX + key]
            with self.assertRaises(ValueError):
                ew.read_cells(data)
        with self.assertRaises(ValueError):
            ew.read_cells(table() | {ew.TOTAL: row(2200, 1100, 1101)})
        with self.assertRaises(ValueError):
            ew.read_cells(table() | {ew.PREFIX + "unknown": row(2, 1, 1)})


class Mixtures(unittest.TestCase):
    def test_edges(self):
        self.assertIsNone(ew.crossing(1, 2))
        self.assertIsNone(ew.crossing(-1, -1))
        self.assertEqual(ew.crossing(0, 0), "all")
        self.assertEqual(ew.crossing(0, -1), 0)
        self.assertEqual(ew.crossing(1, 0), 1)
        with self.assertRaises(ValueError):
            ew.mix(1, -1, F(11, 10))

    def test_attainable_signs(self):
        for x in (0, F(7, 10), 1):
            low, high = ew.mix(-1, -2, x), ew.mix(1, 3, x)
            self.assertEqual(ew.possible_signs(low, high), {-1, 0, 1})
        for bounds, signs in [((-1, 0), {-1, 0}), ((0, 0), {0}), ((0, 1), {0, 1}),
                              ((1, 2), {1}), ((-2, -1), {-1})]:
            self.assertEqual(ew.possible_signs(*bounds), signs)

    def test_deletion_bound(self):
        cells = {"control": row(8, 8, 8) | {"families": 6},
                 "change": row(4, 0, 4) | {"families": 4},
                 "noise": row(5, 1, 3) | {"families": 5}}
        self.assertEqual(audit.deletion_bound(6, cells), F(4, 14))
        with self.assertRaises(ValueError):
            audit.deletion_bound(7, cells)
        cells["noise"]["families"] = 4
        with self.assertRaises(ValueError):
            audit.deletion_bound(6, cells)

    def test_article_check(self):
        row = {"setting": "B4-joint", "scenario": "observed",
               "at_536_of_2200": "-19/200", "rest_gap": "17/1000"}
        audit.article([row])
        for rows in ([], [row | {"rest_gap": "0"}], [row | {"at_536_of_2200": "0"}]):
            with self.assertRaises(ValueError):
                audit.article(rows)

    def test_levels_and_signs(self):
        for a, b in [(1, -3), (-3, 1)]:
            for level in [F(-1, 20), 0, F(1, 20)]:
                x = ew.crossing(a, b, level)
                self.assertEqual(ew.mix(a, b, x), level)
                self.assertLess((ew.mix(a, b, x / 2) - level)
                                * (ew.mix(a, b, (1 + x) / 2) - level), 0)

    def test_subgroups_and_extrema(self):
        cells = ew.read_cells(table())
        cells[ew.REST[0]] = ew.counts(row(100, 25, 75))
        cells[ew.FIXED[0]] = ew.counts(row(80, 80, 0))
        scenarios = {label: (a, b) for label, a, b in ew.scenarios(cells)}
        self.assertEqual(scenarios["observed"], (F(50, 1664), F(-80, 536)))
        self.assertEqual(scenarios["fixed only"][1], F(-1, 4))
        self.assertEqual(scenarios["drawn only"][1], 0)
        self.assertEqual(scenarios["omit " + ew.REST[0]][0], 0)
        self.assertEqual(scenarios["equal within groups"], (F(1, 24), F(-1, 6)))
        for x in [0, F(1, 10), 1]:
            corners = [ew.mix(cells[i].gap, cells[j].gap, x)
                       for i in ew.REST for j in ew.BREAKS]
            self.assertEqual(min(corners), ew.mix(*scenarios["min both"], x))
            self.assertEqual(max(corners), ew.mix(*scenarios["max both"], x))


class Risks(unittest.TestCase):
    def test_constraints(self):
        entry = budget("user", ew.BUDGETS[0])
        entry["achieved_test"]["L"]["related"] = 2
        self.assertTrue(ew.passes(entry))
        entry["reading"] = "strict"
        entry["tolerance"] = {"other": {"within": True}, "related": {"within": False},
                              "all_within": False}
        self.assertFalse(ew.passes(entry))

    def test_ambiguous_or_inconsistent(self):
        for x in (0.025, 0.03):
            entry = budget("user", ew.BUDGETS[0])
            entry["achieved_test"]["L"]["other"] = x
            with self.assertRaises(ValueError):
                ew.passes(entry)
        with self.assertRaises(ValueError):
            ew.passes(budget("strict", ew.BUDGETS[0]) | {"met": False})

    def test_independent_check(self):
        data = {"own_rules": {"recall_test": table()},
                "budgets": [budget(r, b, r == "strict")
                            for b in ew.BUDGETS for r in ("strict", "user")]}
        data["own_rules"]["recall_test"].update({
            ew.PREFIX + ew.FIXED[0]: row(80, 60, 40),
            ew.PREFIX + ew.REST[0]: row(100, 50, 60),
            ew.TOTAL: row(2200, 1120, 1110) | {"only_L": 20, "only_R": 10},
        })
        tables = []
        for write in (ew.analyse, ew.report):
            output = io.StringIO()
            write(data, output)
            tables.append(list(csv.DictReader(io.StringIO(output.getvalue()))))
        counts, scenarios = tables
        audit.verify(data, counts, scenarios)
        for record, field in [(counts[0], "pair"), (scenarios[0], "tie"),
                              (scenarios[1], "after_deletion"), (scenarios[-1], "rest_gap")]:
            original = record[field]
            record[field] = "99"
            with self.assertRaises(ValueError):
                audit.verify(data, counts, scenarios)
            record[field] = original

    def test_no_failed_comparisons(self):
        data = {"own_rules": {"recall_test": table()},
                "budgets": [budget(r, b, r == "strict")
                            for b in ew.BUDGETS for r in ("strict", "user")]}
        for write, expected in [(ew.analyse, 9), (ew.report, 5)]:
            output = io.StringIO()
            write(data, output)
            rows = list(csv.DictReader(io.StringIO(output.getvalue())))
            self.assertEqual(len({r["setting"] for r in rows}), expected)
            if write is ew.report:
                self.assertTrue(all(r["tie"] == "all" for r in rows))
        data["budgets"].pop()
        with self.assertRaises(ValueError):
            list(ew.settings(data))


if __name__ == "__main__":
    unittest.main()
