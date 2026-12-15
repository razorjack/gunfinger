"""Tests of joint_rule.py: clause B's thresholds, the joins that refuse to
guess, and UnmixDB's speed bands."""
import json
import os
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import joint_rule  # noqa: E402


class Same:
    """Relations where every file is its own cluster and nothing is related."""

    def key(self, asset):
        return asset


def count(exact, windows):
    return {'exact': exact, 'windows': [{'exact': w} for w in windows]}


def detection(asset, hits, correct=True, confident=True):
    return {'asset': asset, 'hits': hits, 'correct': correct, 'confident': confident}


def query(asset, dets, held_out=False, start=12.0, speed=4.0):
    return {'asset': asset, 'start_seconds': start, 'speed_percent': speed, 'held_out': held_out,
            'detections': dets}


class ClauseB(unittest.TestCase):
    def test_every_threshold_at_its_edge(self):
        d = {'hits': 10}
        self.assertTrue(joint_rule.clause_b(d, count(576, [20, 20, 20])))
        self.assertFalse(joint_rule.clause_b(d, count(575, [20, 20, 20])))
        self.assertFalse(joint_rule.clause_b(d, count(576, [20, 20, 19])))
        self.assertFalse(joint_rule.clause_b({'hits': 9}, count(576, [20, 20, 20])))
        self.assertFalse(joint_rule.clause_b(d, None))


class Joins(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()

    def tearDown(self):
        self.dir.cleanup()

    def write(self, name, value):
        path = os.path.join(self.dir.name, name)
        with open(path, 'w') as f:
            json.dump(value, f)
        return path

    def invariant(self, queries, counts):
        return self.write('inv.json', {'queries': queries, 'ladder_counts': counts, 'mean_search_seconds': 1,
                                       'mean_ladder_count_seconds': 1, 'mean_analysis_seconds': 1})

    def test_the_pair_finds_what_clause_b_finds(self):
        q = query('a.mp3', [detection('a.mp3', 12, confident=False)])
        inv = self.invariant([q], [[count(600, [30, 30, 30])]])
        lad = self.write('lad.json', {'queries': [query('a.mp3', [detection('a.mp3', 5, confident=False)])]})
        out = joint_rule.sweep('t', inv, lad, Same())['counts']
        self.assertEqual((out['indexed'], out['ladder right'], out['pair right'], out['B only']), (1, 0, 1, 1))

    def test_a_ladder_query_twice_is_refused(self):
        q = query('a.mp3', [])
        inv = self.invariant([q], [[]])
        lad = self.write('lad.json', {'queries': [q, q]})
        with self.assertRaises(SystemExit):
            joint_rule.sweep('t', inv, lad, Same())

    def test_a_missing_ladder_query_is_refused(self):
        inv = self.invariant([query('a.mp3', [])], [[]])
        lad = self.write('lad.json', {'queries': [query('b.mp3', [])]})
        with self.assertRaises(SystemExit):
            joint_rule.sweep('t', inv, lad, Same())

    def test_counts_that_do_not_list_every_detection_are_refused(self):
        q = query('a.mp3', [detection('a.mp3', 12), detection('b.mp3', 11, correct=False)])
        inv = self.invariant([q], [[count(600, [30, 30, 30])]])
        lad = self.write('lad.json', {'queries': [query('a.mp3', [])]})
        with self.assertRaises(SystemExit):
            joint_rule.sweep('t', inv, lad, Same())

    def test_an_extra_ladder_query_or_another_seed_is_refused(self):
        inv = self.invariant([query('a.mp3', [])], [[]])
        lad = self.write('lad.json', {'queries': [query('a.mp3', []), query('b.mp3', [])]})
        with self.assertRaises(SystemExit):
            joint_rule.sweep('t', inv, lad, Same())
        lad = self.write('lad.json', {'seed': 7, 'queries': [query('a.mp3', [])]})
        with self.assertRaises(SystemExit):
            joint_rule.sweep('t', inv, lad, Same())

    def test_a_robust_query_without_its_ladder_count_is_refused(self):
        q = {'condition': 'noise', 'speed': 1.0, 'number': 1, 'asset': 'a.mp3', 'held_out': False,
             'confident': True, 'wrong_confident': 0, 'verified': [{'role': 'own', 'hits': 12, 'asset': 'a.mp3'}]}
        inv = self.write('inv.json', {'queries': [q]})
        lad = self.write('lad.json', {'queries': [q]})
        with self.assertRaises(SystemExit):
            joint_rule.robust('t', inv, lad, Same())

    def test_a_robust_query_twice_is_refused(self):
        q = {'condition': 'noise', 'speed': 1.0, 'number': 1, 'asset': 'a.mp3', 'held_out': False,
             'confident': True, 'wrong_confident': 0, 'verified': []}
        inv = self.write('inv.json', {'queries': [q, q]})
        lad = self.write('lad.json', {'queries': [q]})
        with self.assertRaises(SystemExit):
            joint_rule.robust('t', inv, lad, Same())


class Bands(unittest.TestCase):
    def test_the_fitted_range_is_counted_directly_not_by_distance_from_1(self):
        self.assertEqual(joint_rule.band(1.0, 0.08), '1 native')
        self.assertEqual(joint_rule.band(0.92, 0.08), '2 within 8%, not native')
        self.assertEqual(joint_rule.band(0.80, 0.08), '3 past 8%, within 0.80-1.30')
        self.assertEqual(joint_rule.band(1.30, 0.08), '3 past 8%, within 0.80-1.30')
        self.assertEqual(joint_rule.band(0.75, 0.08), '4 outside 0.80-1.30')
        self.assertEqual(joint_rule.band(1.25, 0.08), '3 past 8%, within 0.80-1.30')
        self.assertEqual(joint_rule.band(1.08, 0.08), '2 within 8%, not native')


if __name__ == '__main__':
    unittest.main()
