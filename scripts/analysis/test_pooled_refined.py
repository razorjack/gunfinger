"""Tests of pooled_refined.py's rules, pairs, bars and file-name matching."""

import os
import random
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pooled_refined as p  # noqa: E402


def row(cluster, right, other=(), arm='present', condition='control'):
    return dict(arm=arm, cluster=cluster, condition=condition, speed=-3.31, right=right,
                other=[dict(asset=a, group=g, stranger=s) for a, g, s in other], seconds=1.0)


class Rules(unittest.TestCase):
    def test_r_is_a40_or_t3_36_in_hits(self):
        self.assertTrue(p.passes(p.R_RULE, dict(lines=[30, 30, 20])))
        self.assertFalse(p.passes(p.R_RULE, dict(lines=[35, 36, 8])))
        self.assertTrue(p.passes(p.R_RULE, dict(lines=[20, 20, 32])))
        self.assertFalse(p.passes(p.R_RULE, dict(lines=[9, 30, 40])))
        self.assertFalse(p.passes(p.R_RULE, dict(lines=[60, 60])))

    def test_raising_moves_both_thresholds_and_keeps_the_floor(self):
        self.assertEqual(p.raised(7), (87, 79))
        self.assertFalse(p.passes(p.raised(1), dict(lines=[5, 40, 35])))
        self.assertTrue(p.passes(p.raised(1), dict(lines=[5, 40, 36])))
        self.assertFalse(p.passes(p.raised(1), dict(lines=[10, 30, 32])))
        self.assertTrue(p.passes(p.raised(1), dict(lines=[10, 30, 33])))
        # A window of 9 hits never counts in T3, whatever k.
        self.assertFalse(p.passes(p.raised(0), dict(lines=[9, 33, 33])))

    def test_derive_takes_the_smallest_k_naming_no_more(self):
        rel = lambda hits, fam: dict(family=fam, dets=[dict(role='related', lines=hits)])  # noqa: E731
        base = [rel([30, 30, 20], 'a'), rel([10, 10, 10], 'b')]
        # Windows under 10 hits leave only the A clause: 90 and 82 hits.
        cand = [rel([5, 40, 45], 'a'), rel([5, 40, 37], 'b')]
        d = p.derive(base, cand)
        self.assertEqual((d['k'], d['cost'], d['related']), (3, 1, 1))
        # Without family b, R names one and so may the candidate.
        self.assertEqual(p.derive(base, cand, without='b')['k'], 0)


class Panel(unittest.TestCase):
    def test_pairs_are_counted_per_recording_and_file(self):
        base = {(0, 'control', -3.31): row('A', False, [('x', 'd', True)], arm='absent'),
                (0, 'broadcast', -3.31): row('A', False, [('x', 'd', True)], arm='absent')}
        cand = {(0, 'control', -3.31): row('A', False, arm='absent'),
                (0, 'broadcast', -3.31): row('A', False, [('x', 'd', True), ('y', 'd', False)], arm='absent')}
        e = p.errors(base, cand, sorted(base), 'd')
        self.assertEqual((e['base'], e['candidate']), (1, 2))
        self.assertEqual(e['added'], [('A', 'y')])
        self.assertEqual(e['dropped'], [])
        self.assertEqual(e['query_file']['added'], [[[0, 'broadcast', -3.31], 'y']])
        self.assertEqual(e['query_file']['dropped'], [[[0, 'control', -3.31], 'x']])
        s = p.errors(base, cand, sorted(base), 'd', stranger=True)
        self.assertEqual(s['added'], [])

    def test_a_better_system_passes_the_two_sided_bars(self):
        keys = [(n, c, -3.31) for n in range(4) for c in ('control', 'high-pass-1khz', 'broadcast')]
        base = {k: row(f'C{k[0]}', k[1] == 'control', condition=k[1]) for k in keys}
        cand = {k: row(f'C{k[0]}', True, condition=k[1]) for k in keys}
        neg = (9, 'control', -3.31)
        base[neg] = row('N', False, [('z', 'd', False)], arm='absent')
        cand[neg] = row('N', False, arm='absent')
        b = p.bars(base, cand, p.parts(base))
        self.assertTrue(all(v['holds'] for v in b.values()), b)
        self.assertEqual(b['B4_unresolved_pairs']['value']['dropped'], [('N', 'z')])

    def test_the_interval_is_paired_over_clusters(self):
        self.assertEqual(p.interval({'a': 1, 'b': 1}, ['a', 'b']), [2, 2])
        lo, hi = p.interval({'a': 2, 'b': -1, 'c': 0}, ['a', 'b', 'c'])
        self.assertLessEqual(lo, 1)
        self.assertGreaterEqual(hi, 1)
        # Nearest rank of 2,000 draws: the 50th and the 1,950th sums.
        net = {f'u{i}': 1 for i in range(5)} | {'d': -1}
        clusters = sorted(net) + [f'z{i}' for i in range(11)]
        rng = random.Random(p.BOOTSTRAP_SEED)
        sums = sorted(sum(net.get(rng.choice(clusters), 0) for _ in clusters) for _ in range(p.DRAWS))
        self.assertEqual(p.interval(net, clusters), [sums[49], sums[1949]])


class Names(unittest.TestCase):
    def test_artists_and_titles(self):
        self.assertEqual(p.artist_title('x/Ed Rush & Optical - Dozer (VIP).mp3'), ({'ed rush', 'optical'}, 'dozer'))
        self.assertEqual(p.artist_title('x/a2-bad_company-4_days-sour.mp3'), ({'bad company'}, '4 days'))
        self.assertEqual(p.artist_title('x/a2-ed_rush-dozer.mp3')[0], {'ed rush'})
        self.assertEqual(p.artist_title('x/02. Bad Company - China Cup.mp3'), ({'bad company'}, 'china cup'))


if __name__ == '__main__':
    unittest.main()
