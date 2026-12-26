"""Fabricated 1280 selection and scoring checks."""

import unittest

from compatible_evidence import model, read_raw, recover
from compatible_score import Tables, cohort, compare, timing, work


def line(window, speed, hits, role='x'):
    centre = window*625+300
    return model.Line(role, window, 'Turntable', speed, (1.04-speed)*centre, hits,
                      centre-100, centre+100)


def pair(before, after):
    return dict(base=dict(names=before), pair=dict(names=after))


class Compatible(unittest.TestCase):
    def test_tied_pairs(self):
        raw = [line(0, 1.032, 12), line(1, 1.048, 12),
               line(0, 1.048, 11), line(1, 1.032, 11)]
        kept = model.distinct(raw)[0]
        self.assertEqual(kept, raw[:2])
        result, ties = recover(raw, kept)
        self.assertEqual(result, [*kept, raw[-1]])
        self.assertEqual(ties['x'], 1)

    def test_two_alternatives_and_separate_assets(self):
        raw = [line(1, 1.052, 17), line(0, 1.028, 16),
               line(1, 1.04, 15), line(0, 1.04, 14), line(0, 1.04, 20, 'y')]
        kept = model.distinct(raw)[0]
        result, _ = recover(raw, kept)
        self.assertEqual(result, [raw[i] for i in [1, 3, 0, 2, 4]])
        self.assertEqual(model.discover(result).selected, [(1, 3)])

    def test_missing_raw(self):
        with self.assertRaisesRegex(ValueError, 'raw count'):
            read_raw([b'@rung ["Turntable",1.04]', b'@bins [0,0,0,1]'], 3)

    def test_controls(self):
        self.assertEqual(compare('', 'abc', 'negative')['wrong_added'], 3)
        self.assertEqual(compare('', 'ab', 'private')['wrong_added'], 1)
        same = compare('b', 'ac', 'identical')
        self.assertNotIn('wrong_added', same)
        self.assertNotIn('gain', same)
        self.assertEqual((same['added'], same['dropped'], same['incompatible']), (2, 1, 0))

    def test_wrong_file_on_already_affected_query(self):
        row = compare('b', 'ac', 'partial')
        self.assertEqual((row['gain'], row['clean_gain'], row['new']), (1, 0, 0))
        self.assertEqual((row['wrong_added'], row['wrong_dropped'], row['swap']), (1, 1, 1))
        self.assertEqual((row['base/substitute'], row['pair/beside']), (1, 1))

    def test_identical_swap(self):
        row = compare('a', 'b', 'identical')
        self.assertNotIn('loss', row)
        self.assertNotIn('clean_loss', row)
        self.assertEqual((row['dropped/a'], row['added/b'], row['incompatible']), (1, 1, 0))

    def test_cohort_requires_lost_links(self):
        hit, miss = pair('a', 'a'), pair('', '')
        hit['base']['roles'] = {'a': dict(fits=1)}
        for raw, distinct in [(0, 0), (1, 1)]:
            miss['base']['roles'] = {'a': dict(proposed=0, raw_links=raw, distinct_links=distinct)}
            with self.assertRaisesRegex(ValueError, 'cohort link loss'):
                cohort(Tables(), 1, 'partial', hit, miss)

    def test_loss_of_clean_answer(self):
        row = compare('a', 'abc', 'partial')
        self.assertEqual((row['clean_loss'], row['loss'], row['new']), (1, 0, 1))
        self.assertEqual((row['wrong_added'], row['wrong_more']), (2, 1))

    def test_timing(self):
        row = timing(pair('a', 'ab'), pair('', 'ac'))
        self.assertTrue(row['source/recovered'])
        self.assertTrue(row['clean/lost'])
        self.assertTrue(row['sets_after'])
        self.assertTrue(timing(pair('a', ''), pair('', ''))['source/lost'])
        self.assertTrue(timing(pair('', ''), pair('', 'a'))['source/newly_split'])

    def test_repeated_families(self):
        t = Tables()
        for seed in [1, 1, 2]:
            t.add('partial', seed, compare('', 'bc', 'partial'))
        self.assertEqual(t.totals()['partial']['wrong_added'], [6, 2])
        self.assertEqual(t.totals()['partial']['new'], [3, 2])

    def test_interference(self):
        state = lambda n: dict(roles={'a': dict(lines=n, proposed=1, fits=1)})
        with self.assertRaisesRegex(ValueError, 'interference'):
            work(dict(base=state(2), pair=state(3)), 'a')
