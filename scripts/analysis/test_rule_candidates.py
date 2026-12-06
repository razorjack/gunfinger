import json
import os
import tempfile
import unittest

from rule_candidates import Clusters, derive, eval_mixes, mix_queries, passes, runner_up, statistic


def det(hits, windows=3, R=0):
    return dict(hits=hits, windows=windows, R=R)


class Statistics(unittest.TestCase):
    def test_quota_scaling_and_the_runner_up_floor(self):
        self.assertEqual(statistic('A', 100, 0, 40), 50)
        self.assertEqual(statistic('A', 50, 0, 20), 50)
        # the floor is 10 hits at quota 20 and 20 at quota 40
        self.assertEqual(statistic('D', 100, 4, 20), 10)
        self.assertEqual(statistic('D', 100, 4, 40), 5)
        self.assertEqual(statistic('D', 100, 50, 40), 2)

    def test_the_window_condition_holds_for_every_candidate(self):
        for cand in ('B', 'B1', 'A', 'D', 'DA'):
            self.assertFalse(passes(cand, 1, det(1000, windows=2), 20, 50))

    def test_the_own_rule_and_the_floor(self):
        self.assertTrue(passes('B', None, det(50), 20, 50))
        self.assertFalse(passes('B', None, det(49), 20, 50))
        # DA: ratio 5 passes 2.0, but 48 hits at quota 40 scale to 24 < 25
        self.assertFalse(passes('DA', 2.0, det(48, R=9), 40, 100))
        self.assertTrue(passes('DA', 2.0, det(50, R=9), 40, 100))


class Derive(unittest.TestCase):
    def test_twice_the_strongest_rounded_up(self):
        self.assertEqual(derive('A', 25, 58), (50, ''))
        self.assertEqual(derive('B1', 21, 90), (45, ''))
        self.assertEqual(derive('D', 1.23, 9.0), (2.5, ''))
        self.assertEqual(derive('D', 1.2, 9.0), (2.4, ''))

    def test_a_collision_takes_the_geometric_mean(self):
        t, note = derive('A', 77, 58)
        self.assertEqual(t, 67)
        self.assertIn('geometric', note)
        t, _ = derive('D', 2.0, 3.0)
        self.assertEqual(t, 2.45)


class RunnerUp(unittest.TestCase):
    def test_other_clusters_only_and_spans_where_asked(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, 'c.json')
            with open(p, 'w') as f:
                json.dump({'duplicates': [['a1', 'a2']]}, f)
            c = Clusters([p])
            me = dict(asset='a1', hits=90, start_seconds=10, end_seconds=20)
            pool = [me, dict(asset='a2', hits=80, start_seconds=10, end_seconds=20),
                    dict(asset='b', hits=30, start_seconds=30, end_seconds=40),
                    dict(asset='c', hits=12, start_seconds=15, end_seconds=25)]
            self.assertEqual(runner_up(me, pool, c, False), 30)
            self.assertEqual(runner_up(me, pool, c, True), 12)

    def test_clusters_join_across_files(self):
        with tempfile.TemporaryDirectory() as d:
            p, q = os.path.join(d, 'p.json'), os.path.join(d, 'q.json')
            with open(p, 'w') as f:
                json.dump({'duplicates': [['a', 'b']]}, f)
            with open(q, 'w') as f:
                json.dump({'duplicates': [['b', 'c'], ['x', 'y']]}, f)
            c = Clusters([p, q])
            self.assertEqual(c.key('a'), c.key('c'))
            self.assertNotEqual(c.key('a'), c.key('x'))
            self.assertEqual(c.key('z'), 'z')


class Mixes(unittest.TestCase):
    def test_plays_by_cluster_and_overlap_and_wrong_entries(self):
        def d(asset, start, end, hits, windows=3):
            return dict(asset=asset, start_seconds=start, end_seconds=end, hits=hits, windows=windows)
        report = {'mixes': [{
            'mix': {'name': 'm'},
            'detections': [d('a', 0, 40, 120), d('a', 100, 120, 90), d('b', 30, 70, 30)],
            'score': {'plays': [{'truth': dict(asset='a', start_seconds=0, end_seconds=50, held_out=False)},
                                {'truth': dict(asset='c', start_seconds=45, end_seconds=90, held_out=False)}],
                      'false_candidates': [d('b', 30, 70, 30)]}}]}
        queries = mix_queries(report, Clusters([]))
        self.assertEqual([len(q['dets']) for q in queries], [1, 0, 2])
        # at 58 (quota 20): play a found, play c not; a's second detection, outside its play, is wrong
        r = eval_mixes('A', 58, queries, 20, 50)
        self.assertEqual((r['right'], r['wrong']), (1, 1))
        self.assertEqual(queries[0]['dets'][0]['R'], 30)


if __name__ == '__main__':
    unittest.main()
