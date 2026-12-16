"""Tests of refined_panel.py (session 115)."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nas_panel as np_  # noqa: E402
import refined_panel as rp  # noqa: E402


def row(cluster, condition, speed, rules, arm='present'):
    """A scored query: `rules` maps a rule to (right, [(asset, group)])."""
    return {'arm': arm, 'cluster': cluster, 'asset': cluster, 'condition': condition,
            'speed_percent': speed, 'seconds': 1.0, 'strongest': {'right': 0, 'other': 0},
            'rules': {r: {'right': right, 'other': [dict(asset=a, group=g, via_partner=False,
                                                         hits=1, windows=3, lines=[1])
                                                    for a, g in other]}
                      for r, (right, other) in rules.items()}}


def every(right, other=()):
    return {r: (right, list(other)) for r in rp.RULES}


class Design(unittest.TestCase):
    def test_twenty_queries_per_recording(self):
        plan = np_.query_plan(rp.CONDITIONS, rp.SPEEDS)
        self.assertEqual(len(plan), 20)
        self.assertEqual(plan[:2], [('control', -3.31), ('control', 3.0)])
        self.assertEqual(plan[-2:], [('key-lock-5pct', -5.0), ('key-lock+5pct', 5.0)])

    def test_the_half_bin_speed_shifts_by_three_and_a_half_bins(self):
        import math
        self.assertAlmostEqual(72 * math.log2(1 + rp.HALF_BIN_SPEED / 100), -3.5, places=2)
        self.assertAlmostEqual(72 * math.log2(1 + rp.SPEEDS[1] / 100), 3.07, places=2)

    def test_configurations_name_the_refinement_in_the_profile_only(self):
        whole = rp.configuration(40, False)
        refined = rp.configuration(40, True)
        self.assertIn('quota=40/s', whole.split('; ')[0])
        self.assertNotIn('refine', whole)
        self.assertEqual(refined.split('; ')[0], whole.split('; ')[0])
        self.assertIn('blur=3x3 refine=parabola triplets-v0', refined.split('; ')[1])


class Paired(unittest.TestCase):
    def test_the_sign_test_is_exact_and_one_sided(self):
        self.assertEqual(rp.sign_test(0, 0), 1.0)
        self.assertAlmostEqual(rp.sign_test(5, 0), 1 / 32)
        self.assertAlmostEqual(rp.sign_test(4, 1), 6 / 32)
        self.assertAlmostEqual(rp.sign_test(0, 3), 1.0)

    def test_gains_and_losses_net_per_cluster(self):
        base = {(0, 'clipping-12db', 3.0): row('x', 'clipping-12db', 3.0, every(False)),
                (0, 'broadcast', 3.0): row('x', 'broadcast', 3.0, every(True)),
                (1, 'clipping-12db', 3.0): row('y', 'clipping-12db', 3.0, every(False))}
        cand = {(0, 'clipping-12db', 3.0): row('x', 'clipping-12db', 3.0, every(True)),
                (0, 'broadcast', 3.0): row('x', 'broadcast', 3.0, every(False)),
                (1, 'clipping-12db', 3.0): row('y', 'clipping-12db', 3.0, every(True))}
        c = rp.compare(base, cand, sorted(base), 'U')
        self.assertEqual((c['gains'], c['losses']), (2, 1))
        self.assertEqual((c['base_right'], c['candidate_right']), (1, 2))
        # Cluster x nets 0, so only y moves.
        self.assertEqual((c['clusters_up'], c['clusters_down'], c['clusters']), (1, 0, 2))


class Bars(unittest.TestCase):
    def test_a_new_unresolved_pair_fails_and_related_pairs_have_an_allowance(self):
        keys = [(0, 'control', 3.0), (0, 'clipping-12db', 3.0), (1, 'control', 3.0)]
        base = {keys[0]: row('x', 'control', 3.0, every(True)),
                keys[1]: row('x', 'clipping-12db', 3.0, every(False, [('r', 'c')])),
                keys[2]: row('a', 'control', 3.0, every(False), arm='absent')}
        cand = {keys[0]: row('x', 'control', 3.0, every(True, [('r', 'c'), ('s', 'c')])),
                keys[1]: row('x', 'clipping-12db', 3.0, every(True, [('r', 'c'), ('t', 'c')])),
                keys[2]: row('a', 'control', 3.0, every(False, [('u', 'd')]), arm='absent')}
        b = rp.bars(base, cand, rp.keys_by_part(base))
        self.assertFalse(b['A1_new_unresolved_pairs']['holds'])
        self.assertEqual(b['A1_new_unresolved_pairs']['named'], [(keys[2], 'u')])
        # 4 related pairs against 1: net 3, over the allowance of 2.
        self.assertEqual(b['A2_related_pairs_net']['value'], 3)
        self.assertFalse(b['A2_related_pairs_net']['holds'])
        self.assertTrue(b['P2_clean_net']['holds'])
        # One gained damaged query of one: net 1 meets the 1% need of 1,
        # but one cluster up cannot reach p <= 0.05.
        p1 = b['P1_damaged_net_and_clusters']
        self.assertEqual(p1['value']['net'], 1)
        self.assertFalse(p1['holds'])
        self.assertEqual(rp.c_allowance(0), 2)
        self.assertEqual(rp.c_allowance(45), 5)


class Shared(unittest.TestCase):
    def test_a_shared_query_joins_its_own_render_and_index(self):
        det = {'asset': 'x.mp3', 'hits': 6, 'windows': 2, 'start_seconds': 1.0, 'end_seconds': 9.0}

        def line(label, hits):
            return {'label': f'work/shared/p/{label}.mp3',
                    'detections': [dict(det, speed=1.0, lines=[[0, hits[0], 1.0, 4.0], [1, hits[1], 5.0, 9.0]])]}

        # Two renders hold the same detection with other windows; the
        # first render's two lines (two indexes) are equal.
        lines = [line('a-alone-20s', (2, 4)), line('a-alone-30s', (3, 3)), line('a-alone-20s', (2, 4))]
        found = rp.shared_line({'query': 'a-alone-30s', 'detections': [det]}, lines)
        self.assertEqual(found['detections'][0]['lines'][0][1], 3)
        with self.assertRaises(SystemExit):
            np_.wr.content_line([det], lines)


if __name__ == '__main__':
    unittest.main()
