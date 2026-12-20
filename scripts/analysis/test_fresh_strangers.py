"""Tests of fresh_strangers.py (session 151). Standard library only."""

import os
import sys
import unittest

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fresh_strangers as fs  # noqa: E402


def v(L=0, LS=0, L2r=0, W2=0, V3=0, group='d2', clamped=False, clamped_hits=0):
    return {'L': L, 'L+S': LS, 'L2r': L2r, 'W2': W2, 'V3': V3, 'group': group, 'link': None,
            'clamped': clamped, 'clamped_hits': clamped_hits}


def row(label, cluster, files, condition='control'):
    return {'label': label, 'cluster': cluster, 'asset': cluster + '.mp3', 'condition': condition,
            'files': files}


class Rules(unittest.TestCase):
    def test_each_rule_reads_its_own_strength_and_threshold(self):
        x = v(L=239, LS=240, L2r=239, W2=240, V3=241)
        self.assertFalse(fs.named('today', x))
        self.assertTrue(fs.named('second-grid', x))
        self.assertFalse(fs.named('shifted-240', x))
        self.assertTrue(fs.named('two-windows-240', x))
        self.assertTrue(fs.named('overlapping-200', x))
        self.assertFalse(fs.named('overlapping-242', x))

    def test_overlapping_242_also_accepts_todays_rule(self):
        self.assertTrue(fs.named('overlapping-242', v(L=240, V3=241)))
        self.assertEqual(fs.margin('overlapping-242', v(L=200, V3=230)), 12)
        self.assertEqual(fs.margin('overlapping-242', v(L=235, V3=230)), 5)


class Settle(unittest.TestCase):
    def test_the_first_grids_counts_settle_what_they_decide(self):
        strengths = {'a': v(L=0), 'b': v(L=250), 'c': v(L=0)}
        fs.settle(strengths, [{'asset': 'a', 'hits': 250, 'windows': 2},
                              {'asset': 'b', 'hits': 250, 'windows': 3},
                              {'asset': 'c', 'hits': 30, 'windows': 1}])
        self.assertEqual((strengths['a']['W2'], strengths['a']['L2r'], strengths['a']['V3']), (250, 0, 0))
        self.assertEqual((strengths['b']['W2'], strengths['b']['L2r'], strengths['b']['V3']), (250, 250, 250))
        self.assertEqual(strengths['c']['W2'], 0)
        self.assertTrue(fs.named('two-windows-240', strengths['a']))
        self.assertTrue(fs.named('shifted-240', strengths['b']))

    def test_clamped_files_from_40_hits_are_listed_as_unsettled(self):
        rows = [row('p#0', 'r0', {'a': v(L=0, clamped=True, clamped_hits=40),
                                  'b': v(clamped=True, clamped_hits=39), 'c': v(L=300)})]
        self.assertEqual([u['file'] for u in fs.unsettled(rows)], ['a'])


class Counts(unittest.TestCase):
    def rows(self):
        return [
            row('p#0', 'r0', {'a': v(L=250, LS=250, L2r=250, W2=250, V3=260, group='d1')}),
            row('p#1', 'r1', {'b': v(L=200, LS=241, L2r=200, W2=200, V3=210)}),
            row('p#2', 'r2', {'c': v(L=10, V3=0), 'e': v(L=100, L2r=100, V3=120, group='c')}),
            row('p#3', 'r3', {}),
        ]

    def test_recordings_named_and_named_beyond_today(self):
        rows = self.rows()
        today = fs.rule_counts(rows, 'today')
        self.assertEqual((today['named'], today['beyond_today']), (1, 0))
        self.assertEqual(today['named_by_group'], {'c': 0, 'd1': 1, 'd2': 0})
        grid = fs.rule_counts(rows, 'second-grid')
        self.assertEqual((grid['named'], grid['beyond_today']), (2, 1))
        self.assertEqual(grid['beyond_today_by_group'], {'c': 0, 'd1': 0, 'd2': 1})
        v3 = fs.rule_counts(rows, 'overlapping-200')
        self.assertEqual((v3['named'], v3['beyond_today'], v3['recording_file_pairs']), (2, 1, 2))
        self.assertEqual(v3['recordings'], 4)

    def test_the_strongest_beyond_today_skips_files_today_names(self):
        rows = self.rows()
        c = fs.rule_counts(rows, 'shifted-240')
        self.assertEqual(c['strongest']['d1']['margin'], -10)
        self.assertIsNone(c['strongest_beyond_today']['d1'])
        self.assertEqual(c['strongest_beyond_today']['d2']['margin'], 40)
        self.assertEqual(c['strongest_beyond_today']['c']['file'], 'e')

    def test_a_zero_carries_its_upper_bound(self):
        c = fs.rule_counts(self.rows(), 'shifted-240')
        self.assertEqual(c['beyond_today'], 0)
        self.assertAlmostEqual(c['beyond_today_upper_95'], 1 - 0.05 ** (1 / 4))

    def test_the_readings(self):
        by = {k: fs.rule_counts(self.rows(), k) for k in fs.RULES}
        out = {r['rule']: r for r in fs.readings(by)}
        self.assertTrue(out['shifted-240']['holds'])
        self.assertEqual(out['shifted-240']['only_against'], ['r1'])
        self.assertEqual(out['overlapping-200']['only_rule'], [])
        # Overlapping at 200 names one recording beyond today, as the second grid does.
        self.assertFalse(out['overlapping-200']['holds'])


class Chunks(unittest.TestCase):
    def panel(self, name, excluded=('x',)):
        return {'name': name, 'excluded': list(excluded)}

    def test_whole_chunks_in_order_are_required(self):
        reg = {f's151-panel-seed-9-c{c}-{k}': 'h' for c in (1, 2) for k in ('control', 'blend')}
        fs.check_chunks([self.panel(f's151-panel-seed-9-c1-{k}') for k in ('control', 'blend')], reg)
        with self.assertRaises(SystemExit):
            fs.check_chunks([self.panel('s151-panel-seed-9-c1-control')], reg)
        with self.assertRaises(SystemExit):
            fs.check_chunks([self.panel(f's151-panel-seed-9-c2-{k}') for k in ('control', 'blend')], reg)
        with self.assertRaises(SystemExit):
            fs.check_chunks([self.panel('s151-panel-seed-9-c1-control'),
                             self.panel('s151-panel-seed-9-c1-blend', ('y',))], reg)
        with self.assertRaises(SystemExit):
            fs.check_chunks([self.panel('s135-panel-seed-9-c1-control')], reg)

    def test_the_registered_files_are_whole_chunks_of_one_draw(self):
        names = sorted(fs.REGISTERED)
        self.assertEqual(len(names), 12)
        self.assertTrue(all(fs.CHUNK_NAME.match(n) for n in names))


class Cutoff(unittest.TestCase):
    def test_k_is_the_last_whole_chunk_ended_by_the_cutoff_in_order(self):
        log = ['end ladder-c1-control exit 0 2026-12-20T07:00:00+01:00',
               'end ladder-c2-control exit 0 2026-12-20T07:01:00+01:00',
               'end ladder-c2-blend exit 0 2026-12-20T07:10:00+01:00',
               'end ladder-c1-blend exit 0 2026-12-20T07:20:00+01:00',
               'end ladder-c3-control exit 1 2026-12-20T07:30:00+01:00',
               'end ladder-c4-control exit 0 2026-12-20T07:40:00+01:00',
               'end ladder-c4-blend exit 0 2026-12-20T07:50:00+01:00',
               'end ladder-c3-control exit 0 2026-12-20T08:10:00+01:00',
               'end ladder-c3-blend exit 0 2026-12-20T08:16:00+01:00']
        self.assertEqual(fs.cutoff_k(log), 2)
        log[-1] = 'end ladder-c3-blend exit 0 2026-12-20T08:15:00+01:00'
        self.assertEqual(fs.cutoff_k(log), 4)
        self.assertEqual(fs.cutoff_k([]), 0)


class ProductCheck(unittest.TestCase):
    def test_differences_from_the_floor_up_and_clamped_files_exempt(self):
        mine = {'a': {'L': 250, 'L2r': 250, 'W2': 250, 'V3': 260},
                'b': {'L': 30, 'L2r': 30, 'W2': 30, 'V3': 0}}
        theirs = {'a': {'L': 250, 'L2r': 250, 'W2': 250, 'V3': 260},
                  'b': {'L': 30, 'L2r': 0, 'W2': 0, 'V3': 0}}
        diffs, named = fs.compare('q', mine, theirs, set())
        self.assertEqual(diffs, [])
        self.assertEqual(named['today'], [1, 1, 0])
        theirs['a'] = {'L': 250, 'L2r': 250, 'W2': 250, 'V3': 190}
        diffs, named = fs.compare('q', mine, theirs, {'a'})
        self.assertEqual(len(diffs), 1)
        self.assertTrue(diffs[0]['clamped'])
        self.assertEqual(named['overlapping-200'], [1, 0, 0])
        diffs, named = fs.compare('q', mine, theirs, set())
        self.assertEqual(named['overlapping-200'], [1, 0, 1])

    def test_the_sample_keeps_every_query_at_150_and_draws_the_rest(self):
        rows = [row(f'p#{i}', f'r{i}', {'a': v(L=h, L2r=h, W2=h, V3=h)}) for i, h in
                enumerate([10, 150, 149, 300, 0, 5])]
        over, drawn = fs.chosen(rows, 7, 2)
        self.assertEqual(over, ['p#1', 'p#3'])
        self.assertEqual(len(drawn), 2)
        self.assertFalse(set(drawn) & set(over))
        self.assertEqual(fs.chosen(rows, 7, 2), (over, drawn))


if __name__ == '__main__':
    unittest.main()
