"""Tests of window_vote.py (session 148). Standard library only."""

import os
import sys
import unittest

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import window_vote as wv  # noqa: E402


def det(hits, windows, overlapping, confident=None):
    d = {'asset': 'a.mp3', 'hits': hits, 'windows': windows}
    if overlapping is not None:
        d['overlapping'] = {'windows': overlapping[0], 'hits': overlapping[1]}
    if confident is not None:
        d['confident'] = confident
    return d


class Strengths(unittest.TestCase):
    def test_the_product_reads_200_distinct_hits_in_3_overlapping_windows(self):
        self.assertEqual(wv.p_strength(det(150, 2, (3, 200))), 200)
        self.assertEqual(wv.p_strength(det(150, 2, (2, 400))), 0)
        self.assertEqual(wv.l_strength(det(250, 2, (3, 260))), 0)
        self.assertEqual(wv.l_strength(det(250, 3, (5, 260))), 250)

    def test_an_unmeasured_detection_has_no_count_and_a_measured_one_must(self):
        self.assertEqual(wv.p_strength(det(9, 1, None)), 0)
        with self.assertRaises(SystemExit):
            wv.p_strength(det(10, 1, None))

    def test_the_reports_level_must_be_the_products(self):
        wv.check_detection(det(150, 2, (3, 200), True), 'q')
        wv.check_detection(det(150, 2, (3, 199), False), 'q')
        with self.assertRaises(SystemExit):
            wv.check_detection(det(150, 2, (3, 199), True), 'q')
        # Today's rule passing without the count passing is a defect.
        with self.assertRaises(SystemExit):
            wv.check_detection(det(240, 3, (2, 240), False), 'q')
        # A count below the first grid's is a defect.
        with self.assertRaises(SystemExit):
            wv.check_detection(det(300, 3, (3, 299), True), 'q')


class Rules(unittest.TestCase):
    def counts(self, hits, windows, both, shifted):
        d = det(hits, windows, both)
        d['overlapping'].update(shifted_windows=shifted[0], shifted_hits=shifted[1])
        return d

    def test_each_rule_reads_its_own_counts(self):
        d = self.counts(250, 2, (5, 280), (3, 241))
        self.assertFalse(wv.confident_under(d, 'today'))
        self.assertTrue(wv.confident_under(d, 'overlapping-200'))
        self.assertTrue(wv.confident_under(d, 'overlapping-242'))
        self.assertTrue(wv.confident_under(d, 'shifted-240'))
        self.assertTrue(wv.confident_under(d, 'two-windows-240'))
        d = self.counts(239, 2, (5, 241), (3, 239))
        self.assertFalse(wv.confident_under(d, 'overlapping-242'))
        self.assertFalse(wv.confident_under(d, 'shifted-240'))
        self.assertFalse(wv.confident_under(d, 'two-windows-240'))
        # A report of the first build records no second-grid counts.
        with self.assertRaises(SystemExit):
            wv.confident_under(det(240, 3, (3, 240)), 'shifted-240')

    def test_an_unmeasured_detection_passes_no_rule(self):
        for rule in wv.RULES:
            self.assertFalse(wv.confident_under(det(9, 2, None), rule))


class Selection(unittest.TestCase):
    def rows(self):
        return [{'label': f'p#{i}', 'best': {'c': 0, 'd1': 0, 'd2': h}}
                for i, h in enumerate([10, 150, 149, 300, 0, 5])]

    def test_queries_at_150_hits_or_more_are_all_kept_and_the_rest_drawn(self):
        over, drawn = wv.chosen(self.rows(), 7, 2)
        self.assertEqual(over, ['p#1', 'p#3'])
        self.assertEqual(len(drawn), 2)
        self.assertFalse(set(drawn) & set(over))
        self.assertEqual(wv.chosen(self.rows(), 7, 2), (over, drawn))
        self.assertEqual(len(wv.chosen(self.rows(), 7, 10)[1]), 4)


class Plays(unittest.TestCase):
    def test_plays_found_at_a_threshold_read_the_strongest_right_file(self):
        out = {'right_strengths': {'0 a': [190, 210], '1 a': [], '2 a': [199]}}
        self.assertEqual(wv.plays_found_at(out, 200), 1)
        self.assertEqual(wv.plays_found_at(out, 190), 2)


if __name__ == '__main__':
    unittest.main()
