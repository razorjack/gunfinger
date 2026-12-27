"""Run invented cases alone, or add mutations of the article with --article."""

import json
import sys
import unittest
from fractions import Fraction as F

import check_engines as check


class Arithmetic(unittest.TestCase):
    def test_digest_before_parsing(self):
        with self.assertRaisesRegex(ValueError, "checksum"):
            check.load(b"{")

    def test_counts_and_direction(self):
        row = dict(queries=3, L=66.67, R=33.33, only_L=1, only_R=0, R_minus_L=-33.33)
        self.assertEqual(check.gap(check.answers(row)), F(-100, 3))
        for change in (dict(queries=4), dict(L=66.66), dict(only_R=1),
                       dict(only_L=3, only_R=2), dict(R_minus_L=33.33)):
            with self.assertRaises(ValueError):
                check.answers(row | change)

    def test_ambiguous_rounding(self):
        with self.assertRaises(ValueError):
            check.answers(dict(queries=25000, L=50, R=50, only_L=0, only_R=0))
        with self.assertRaises(ValueError):
            check.rate_text(1, (F("1.99"), F("2.01")), 3)

    def test_hours(self):
        side = dict(hours=10, queries=42, by_arm=dict(present=40, absent=1, relatives=1))
        hours = check.exposure(side, [0.1000, 0.5000, 0])
        self.assertEqual(check.events(0.5, hours), 5)
        with self.assertRaises(ValueError):
            check.exposure(side | dict(queries=40), [0.5])
        with self.assertRaises(ValueError):
            check.exposure(side, [0.4998, 0.5002])

    def test_tolerances_include_equality(self):
        hours = (F(10), F(10))
        self.assertTrue(check.tolerance(15, 10, hours, 1))
        self.assertFalse(check.tolerance(16, 16, hours, 1))
        self.assertFalse(check.tolerance(9, 3, hours, 1))
        with self.assertRaises(ValueError):
            check.tolerance(15, 11, (F("9.99"), F("10.01")), 1)

    def test_sampled_curve(self):
        def sample(t, rate):
            return dict(threshold=t, development=dict(all=dict(other=rate)))
        curves = dict(L=[sample(20, 1.2), sample(25, 1)])
        args = dict(other=1), dict(other=1), (F(10), F(10))
        self.assertEqual(check.calibration(curves, "L", 23, *args), 21)
        self.assertEqual(check.calibration(curves, "L", 25, dict(other=1, wrong=2), *args[1:]), 21)
        with self.assertRaises(ValueError):
            check.calibration(curves, "L", 25, dict(other=0.9, wrong=2), *args[1:])
        for t in (20, 26):
            with self.assertRaises(ValueError):
                check.calibration(curves, "L", t, *args)

    def test_endpoints_lost_precision(self):
        result = ("-2.1", [-3.15, 2.71])
        for low in ("-3.1", "-3.2"):
            check.difference(f"-2.1 [{low}, +2.7]", result)
        for wrong in ("+2.1 [-3.1, +2.7]", "-2.1 [-3.0, +2.7]", "-2.1 [-3.1, +2.8]"):
            with self.assertRaises(ValueError):
                check.difference(wrong, result)


class Article(unittest.TestCase):
    def test_mutations(self):
        data = check.load((check.DOCS / "experiments/data/0803-risk-curves.json").read_bytes())
        figure = json.loads((check.HERE / "figures/engine-weights.json").read_text())
        text = (check.HERE / "engines.md").read_text()
        check.audit(data, text, figure)
        for old, new in [
            ("pair search found 621", "pair search found 739"),
            ("181 / 181", "105 / 105"), ("| 131 | 0 | 2,809", "| 240 | 0 | 2,809"),
            ("3,542 audible", "1,080 audible"), ("1,080 private", "2,200 private"),
            ("triplet minus pair", "pair minus triplet"), ("75 / −55", "58 / −55"),
            ("0.255 / 0.490", "0.490 / 0.255"), ("1.68 / 1.80", "1.68 / 1.79"),
            ("−9.5 [−12.7", "+9.5 [−12.7"), ("−0.2 [−2.8", "−0.2 [−3.8"),
            ("queries per hour", "files per hour"), ("including queries", "excluding queries"),
            ("97.90 hours", "97.89 hours"), ("30 s difference | 60 s", "60 s difference | 30 s"),
            ("at 30 s, pairs found", "at 60 s, pairs found"),
            ("per hour selected H = 58", "per hour selected H = 75"),
            ("offset *k* to 80 and 72", "offset *k* to 80 and 93"),
            ("only queries with the target present", "all queries"),
            ("The 30 s difference was", "The 60 s difference was"),
            ("1,000 draws", "10,000 draws"), ("Pairs alone found 326", "Pairs alone found 116"),
            ("At 0.05 and 0.2", "At 0.05 and 0.1"), ("+39.1 points", "+35.0 points"),
            ("at the primary joint ceilings.", "at the strictest ceilings."),
            ("enough for a lead by our five-point rule", "too little for a lead by our five-point rule"),
            ("a lead of at least five points", "a lead of at least ten points"),
            ("238/536", "238/1664"), ("67/1835", "67/1836"),
            ("observed share −9.55", "observed share −9.54"), ("536 of 2,062", "536 of 2,200"),
            ("28 “other” query-file pairs", "25 “other” query-file pairs"),
        ]:
            with self.subTest(old=old):
                self.assertIn(old, text)
                with self.assertRaises(ValueError):
                    check.audit(data, text.replace(old, new), figure)


if __name__ == "__main__":
    if "--article" in sys.argv:
        sys.argv.remove("--article")
        unittest.main()
    else:
        unittest.main(defaultTest="Arithmetic")
