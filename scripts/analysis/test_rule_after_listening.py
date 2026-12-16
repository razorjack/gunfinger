import itertools
import unittest

import rule_after_listening as ral
import window_rule as wr


def det(lines=None, counted=None, hits=None, windows=None, **extra):
    d = dict(lines=lines, counted=counted, measured=False, shared86=0.0, ladder=None, group='d')
    d['hits'] = sum(lines) if lines is not None else hits
    d['windows'] = len(lines) if lines is not None else windows
    return d | extra


class Rules(unittest.TestCase):
    def test_the_union_from_chains_equals_window_rule_at(self):
        _, u = ral.parse_rule('U:A=58,T=44')
        for quota in (20, 40):
            for lines in itertools.product((0, 4, 5, 9, 10, 11, 20, 29, 30), repeat=3):
                d = det(list(lines))
                self.assertEqual(ral.passes(u, d, quota), wr.passes('AT', 44, d, quota, None), (lines, quota))
                self.assertEqual(wr.general(u, d, quota), wr.passes('AT', 44, d, quota, None), (lines, quota))

    def test_counted_windows_alone_decide_as_the_chain_does(self):
        _, rule = ral.parse_rule('R:A=40,T=36')
        for lines in itertools.product((3, 9, 10, 25, 40), repeat=3):
            full = det(list(lines))
            kept = [h for h in lines if 4 * h >= 40]
            short = det(None, counted=dict(windows=len(kept), hits=sum(kept)), hits=sum(lines), windows=3)
            self.assertEqual(ral.passes(rule, full, 40), ral.passes(rule, short, 40), lines)

    def test_exact_thresholds_at_quota_40(self):
        _, rule = ral.parse_rule('R:A=40,T=36')
        self.assertTrue(ral.passes(rule, det([30, 30, 20]), 40))   # 80 hits = 40 scaled
        self.assertFalse(ral.passes(rule, det([35, 35, 9]), 40))   # 79 hits; only 2 windows of 10 hits
        self.assertTrue(ral.passes(rule, det([35, 35, 10]), 40))   # 80 hits
        self.assertTrue(ral.passes(rule, det([30, 30, 12]), 40))   # T3: 72 hits = 36 scaled
        self.assertFalse(ral.passes(rule, det([30, 31, 9]), 40))   # third window under 10 hits; A 70 < 80
        self.assertFalse(ral.passes(rule, det([40, 40]), 40))      # two windows never pass

    def test_a_clause_off_with_t_zero(self):
        _, rule = ral.parse_rule('A30:A=30,T=0')
        self.assertFalse(ral.passes(rule, det([10, 10, 9]), 20))
        self.assertTrue(ral.passes(rule, det([10, 10, 10]), 20))


class Labels(unittest.TestCase):
    def test_record_of_shared_audio(self):
        self.assertFalse(ral.recorded(det([1])))
        self.assertTrue(ral.recorded(det([1], measured=True)))
        self.assertTrue(ral.recorded(det([1], shared86=0.12)))
        self.assertTrue(ral.recorded(det([1], ladder=60)))
        self.assertFalse(ral.recorded(det([1], ladder=59)))

    def test_present_clusters_follow_the_cluster_files(self):
        of = {'a.m4a': 'x.mp3', 'x.mp3': 'x.mp3', 'p.m4a': 'q.mp3'}
        e = {'asset': 'a.m4a', 'cluster': 'a.m4a', 'partner': {'asset': 'p.m4a', 'cluster': 'p.m4a'}}
        got = ral.present_clusters(e, of)
        self.assertEqual(got['cluster'], 'x.mp3')
        self.assertEqual(got['partner']['cluster'], 'q.mp3')
        self.assertEqual(e['cluster'], 'a.m4a')

    def test_removal_check_follows_the_partners_own_arm(self):
        panel = {'excerpts': [
            {'arm': 'absent', 'cluster_members': ['gone.m4a'],
             'partner': {'asset': 'kept.m4a', 'arm': 'present', 'cluster_members': ['kept.m4a']}},
            {'arm': 'absent', 'cluster_members': ['gone2.m4a'],
             'partner': {'asset': 'p2.m4a', 'cluster_members': ['p2.m4a']}},
        ]}
        ok = [{'number': 0, 'render': 'r0', 'dets': [{'asset': 'kept.m4a'}]}]
        ral.check_removal(panel, ok, 'test')
        for q in ([{'number': 0, 'render': 'r0', 'dets': [{'asset': 'gone.m4a'}]}],
                  [{'number': 1, 'render': 'r1', 'dets': [{'asset': 'p2.m4a'}]}]):
            with self.assertRaises(SystemExit):
                ral.check_removal(panel, q, 'test')


if __name__ == '__main__':
    unittest.main()
