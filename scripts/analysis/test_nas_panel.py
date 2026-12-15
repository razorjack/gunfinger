"""Tests of nas_panel.py on synthetic data: the draw's eligibility and
arms, the groups, the rules and the bars."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nas_panel as np_  # noqa: E402

P = np_.PREFIX


def det(asset, lines, confident=None):
    hits = sum(lines)
    return dict(asset=asset, hits=hits, windows=len(lines), lines=lines,
                confident=confident if confident is not None else (hits >= 50 and len(lines) >= 3))


class Eligibility(unittest.TestCase):
    def test_the_draw_skips_short_long_mixed_root_and_radio_files(self):
        files = {P + 'long/set.mp3'}
        folders = {P + 'mixed cd/'}
        self.assertTrue(np_.eligible(P + 'a/b.mp3', 300, files, folders))
        self.assertFalse(np_.eligible(P + 'a/b.mp3', 59.9, files, folders))
        self.assertFalse(np_.eligible(P + 'long/set.mp3', 300, files, folders))
        self.assertFalse(np_.eligible(P + 'mixed cd/01.mp3', 300, files, folders))
        self.assertFalse(np_.eligible(P + 'root.mp3', 300, files, folders))
        self.assertFalse(np_.eligible(P + 'sety/show.mp3', 300, files, folders))
        self.assertFalse(np_.eligible('corpus.mp3', 300, files, folders))

    def test_a_start_stays_clear_of_intro_and_outro(self):
        import random
        rng = random.Random(1)
        for _ in range(100):
            s = np_.start_of(200.0, rng)
            self.assertGreaterEqual(s, 30.0)
            self.assertLessEqual(s + 30.0, 170.0 + 1e-9)

    def test_ineligible_paths_take_long_files_and_mixed_folders(self):
        files, folders = np_.ineligible_paths({
            'too_long': [{'path': 'x/set.mp3'}],
            'folder_edges': [{'folder': 'cd', 'share_joined': 0.9},
                             {'folder': 'ep', 'share_joined': 0.1},
                             {'folder': '', 'share_joined': 0.9}]})
        self.assertEqual(files, {P + 'x/set.mp3'})
        self.assertEqual(folders, {P + 'cd/'})


class Draw(unittest.TestCase):
    def setUp(self):
        # Clusters: k1 = {a1, a2}; singletons b..j; r1 related to r2 by a
        # verdict; e1 exposed.
        self.lengths = {P + f'f/{n}.mp3': 300.0 for n in
                        ['a1', 'a2', 'b', 'c', 'd', 'e', 'g', 'h', 'i', 'j', 'r1', 'r2', 'r3', 'r4', 'e1']}
        self.of = {P + 'f/a1.mp3': P + 'f/a1.mp3', P + 'f/a2.mp3': P + 'f/a1.mp3'}
        self.members = {P + 'f/a1.mp3': [P + 'f/a1.mp3', P + 'f/a2.mp3']}
        self.exposed = {P + 'f/e1.mp3': {'sweep panel'}}
        self.related = np_.relations([('different', P + 'f/r1.mp3', P + 'f/r2.mp3', 1),
                                      ('different', P + 'f/r3.mp3', P + 'f/r4.mp3', 2)], [], self.of)

    def drawn(self, sizes):
        return np_.draw(2100, sizes, self.lengths, self.of, self.members, self.exposed,
                        self.related, (set(), set()), set(self.lengths))

    def test_arms_leave_out_whole_clusters_and_keep_relatives(self):
        excerpts, excluded = self.drawn({'present': 3, 'absent': 4, 'relatives': 2})
        arms = [e['arm'] for e in excerpts]
        self.assertEqual(arms.count('relatives'), 2)
        self.assertEqual(arms.count('present'), 3)
        self.assertEqual(arms.count('absent'), 4)
        drawn = {e['cluster'] for e in excerpts}
        self.assertNotIn(P + 'f/e1.mp3', drawn)
        self.assertEqual(len(drawn), len(excerpts))
        for relative in (e for e in excerpts if e['arm'] == 'relatives'):
            kept = set(relative['relations'])
            self.assertTrue(kept)
            self.assertFalse(kept & set(excluded))
        for e in excerpts:
            inside = all(m in excluded for m in e['cluster_members'])
            self.assertEqual(inside, e['arm'] != 'present', e)
            self.assertEqual(e['partner']['cluster'] != e['cluster'], True)
            partner = next(x for x in excerpts if x['cluster'] == e['partner']['cluster'])
            self.assertEqual(partner['arm'], e['arm'])
        self.assertEqual([e['number'] for e in excerpts], list(range(len(excerpts))))

    def test_an_underfilled_arm_stops_the_draw(self):
        with self.assertRaises(SystemExit):
            self.drawn({'present': 3, 'absent': 40, 'relatives': 2})

    def test_a_relative_seen_before_may_be_kept(self):
        self.exposed[P + 'f/r2.mp3'] = {'sweep panel'}
        self.exposed[P + 'f/r4.mp3'] = {'sweep panel'}
        excerpts, excluded = self.drawn({'present': 3, 'absent': 4, 'relatives': 2})
        played = {e['cluster'] for e in excerpts if e['arm'] == 'relatives'}
        self.assertEqual(played, {P + 'f/r1.mp3', P + 'f/r3.mp3'})
        self.assertNotIn(P + 'f/r2.mp3', excluded)

    def test_the_draw_is_repeatable(self):
        sizes = {'present': 3, 'absent': 4, 'relatives': 2}
        self.assertEqual(self.drawn(sizes), self.drawn(sizes))

    def test_a_cluster_with_a_corpus_file_is_never_left_out(self):
        self.of[P + 'f/b.mp3'] = 'b.mp3'
        self.members['b.mp3'] = ['b.mp3', P + 'f/b.mp3']
        for seed in range(20):
            excerpts, excluded = np_.draw(seed, {'present': 2, 'absent': 8, 'relatives': 0},
                                          self.lengths, self.of, self.members, self.exposed,
                                          self.related, (set(), set()), set(self.lengths))
            self.assertNotIn(P + 'f/b.mp3', excluded)

    def test_a_pilot_draws_only_exposed_clusters_without_a_corpus_file(self):
        self.exposed = {P + 'f/b.mp3': {'recall panel'}, P + 'f/c.mp3': {'shared panel'},
                        P + 'f/d.mp3': {'recall panel'}, P + 'f/g.mp3': {'sweep panel'},
                        P + 'f/h.mp3': {'corpus'}}
        excerpts, _ = np_.draw(1, {'present': 2, 'absent': 2, 'relatives': 0}, self.lengths,
                               self.of, self.members, self.exposed, self.related,
                               (set(), set()), set(self.lengths), pilot=True)
        self.assertEqual({e['cluster'] for e in excerpts}, set(self.exposed) - {P + 'f/h.mp3'})


class Groups(unittest.TestCase):
    def setUp(self):
        self.of = {}
        self.excerpt = {'cluster': P + 'own', 'partner': {'cluster': P + 'mate'}}
        self.titles = np_.cluster_links([(P + 'own', P + 'title')], self.of)
        self.documented = np_.cluster_links([(P + 'own', P + 'vip'), (P + 'mate', P + 'mate-vip')], self.of)

    def group(self, asset, blend=False):
        return np_.group_of(asset, self.excerpt, blend, self.of, self.titles, self.documented)

    def test_each_detection_falls_in_one_group(self):
        self.assertEqual(self.group(P + 'own'), ('a', False))
        self.assertEqual(self.group(P + 'title'), ('b', False))
        self.assertEqual(self.group(P + 'vip'), ('c', False))
        self.assertEqual(self.group(P + 'other'), ('d', False))
        self.assertEqual(self.group(P + 'mate'), ('d', False))
        self.assertEqual(self.group(P + 'mate', blend=True), ('partner', False))
        self.assertEqual(self.group(P + 'mate-vip', blend=True), ('c', True))


class Rules(unittest.TestCase):
    def test_the_three_rules_at_their_edges(self):
        self.assertTrue(np_.passes('R50', det('x', [20, 20, 10])))
        self.assertFalse(np_.passes('R50', det('x', [30, 19])))
        self.assertFalse(np_.passes('A58', det('x', [20, 20, 17])))
        self.assertTrue(np_.passes('A58', det('x', [20, 20, 18])))
        self.assertTrue(np_.passes('U', det('x', [20, 20, 4])) is False)
        self.assertTrue(np_.passes('U', det('x', [20, 19, 5])))
        self.assertFalse(np_.passes('U', det('x', [20, 18, 5])))
        self.assertTrue(np_.passes('U', det('x', [20, 20, 18])))

    def test_clause_distances(self):
        d = np_.clause_distances(det('x', [20, 19, 4, 10]))
        self.assertEqual((d['R50'], d['A58'], d['T3_windows'], d['T3']), (3, -5, 3, 5))


def query(number, arm, condition, dets, speed=-5.0):
    return dict(number=number, arm=arm, condition=condition, speed_percent=speed,
                render=f'r/{condition}/{number:04}-{speed:+.1f}.mp3', dets=dets)


class Scoring(unittest.TestCase):
    def setUp(self):
        self.panel = {'excerpts': [
            {'number': 0, 'arm': 'present', 'cluster': P + 'p0', 'asset': P + 'p0',
             'partner': {'cluster': P + 'p1'}},
            {'number': 1, 'arm': 'present', 'cluster': P + 'p1', 'asset': P + 'p1',
             'partner': {'cluster': P + 'p0'}},
            {'number': 2, 'arm': 'absent', 'cluster': P + 'a0', 'asset': P + 'a0',
             'partner': {'cluster': P + 'a1'}},
            {'number': 3, 'arm': 'absent', 'cluster': P + 'a1', 'asset': P + 'a1',
             'partner': {'cluster': P + 'a0'}},
        ]}
        self.queries = [
            query(0, 'present', 'control', [det(P + 'p0', [30, 30, 30])]),
            query(0, 'present', 'clipping-12db', [det(P + 'p0', [20, 19, 5])]),
            query(1, 'present', 'high-pass-1khz', [det(P + 'p1', [20, 20, 12])]),
            query(1, 'present', 'blend--6db', [det(P + 'p0', [40, 40, 40]), det(P + 'p1', [20, 20, 20])]),
            query(2, 'absent', 'control', [det(P + 'x', [10, 10, 10])]),
            query(3, 'absent', 'clipping-12db', [det(P + 'vip', [20, 20, 10])]),
        ]
        self.documented = np_.cluster_links([(P + 'a1', P + 'vip')], {})
        rules = {r: (lambda d, r=r: np_.passes(r, d)) for r in np_.RULES}
        self.result = np_.score(self.panel, self.queries, {}, {}, self.documented, {}, rules)

    def test_counts_by_arm_rule_and_group(self):
        present = self.result['present']['rules']
        self.assertEqual(present['R50']['counts']['right'], 3)
        self.assertEqual(present['A58']['counts']['right'], 2)
        self.assertEqual(present['U']['counts']['right'], 4)
        self.assertEqual(present['R50']['counts']['detections_partner'], 1)
        self.assertEqual(present['U']['counts']['damaged_queries'], 3)
        absent = self.result['absent']['rules']
        self.assertEqual(absent['R50']['counts']['detections_c'], 1)
        self.assertEqual(absent['A58']['counts']['detections_c'], 0)
        self.assertEqual(absent['R50']['counts']['detections_d'], 0)
        self.assertEqual(absent['R50']['counts']['queries_wrong'], 1)
        self.assertEqual(self.result['absent']['clusters'], 2)

    def test_paired_gains_and_bars(self):
        gains, losses = np_.paired(self.result['present'], 'A58', 'U', damaged_only=True)
        self.assertEqual([g['number'] for g in gains], [0, 1])
        self.assertEqual(losses, [])
        bars = np_.bars(self.result)
        self.assertAlmostEqual(bars['P1_points_over_A58']['value'], 200 / 3)
        self.assertFalse(bars['P2_gain_clusters']['holds'])
        self.assertTrue(bars['P3_clean_lost_against_A58']['holds'])
        self.assertEqual(bars['P4_net_against_R50']['value'], 1)
        self.assertTrue(bars['A1_unresolved_confident']['holds'])
        self.assertTrue(bars['A2_documented_new_under_U']['holds'])

    def test_an_unresolved_confident_detection_fails_the_null(self):
        self.queries[4]['dets'] = [det(P + 'x', [20, 20, 20])]
        rules = {r: (lambda d, r=r: np_.passes(r, d)) for r in np_.RULES}
        result = np_.score(self.panel, self.queries, {}, {}, self.documented, {}, rules)
        self.assertFalse(np_.bars(result)['A1_unresolved_confident']['holds'])

    def test_a_documented_relative_only_the_union_makes_fails_a2(self):
        self.queries[5]['dets'] = [det(P + 'vip', [20, 19, 5])]
        rules = {r: (lambda d, r=r: np_.passes(r, d)) for r in np_.RULES}
        result = np_.score(self.panel, self.queries, {}, {}, self.documented, {}, rules)
        self.assertFalse(np_.bars(result)['A2_documented_new_under_U']['holds'])

    def test_the_strongest_unresolved_detection_per_arm(self):
        s = np_.strongest_unresolved(self.queries, self.panel, {}, {}, self.documented)
        self.assertEqual(s['absent']['asset'], P + 'x')
        self.assertEqual(s['absent']['distances']['A58'], -28)
        self.assertNotIn('present', s)


class Checks(unittest.TestCase):
    def setUp(self):
        self.panel = {'name': 'p', 'conditions': ['control'], 'speeds_percent': [-5.0],
                      'excerpts': [{'number': 0, 'arm': 'absent', 'asset': P + 'a', 'cluster': P + 'a',
                                    'partner': {'cluster': P + 'b'}}]}
        self.report = {'panel': 'p', 'panel_sha256': 'x', 'engine': 'invariant',
                       'configuration': np_.PRIMARY_CONFIGURATION,
                       'rule': 'confident: 50 hits in 3 windows; possible: 45 hits',
                       'queries': [{'number': 0, 'arm': 'absent', 'asset': P + 'a',
                                    'condition': 'control', 'speed_percent': -5.0}]}

    def test_a_report_of_another_panel_engine_or_configuration_is_refused(self):
        np_.check_report(self.report, self.panel, 'x', 'invariant')
        with self.assertRaises(SystemExit):
            np_.check_report(self.report, self.panel, 'y', 'invariant')
        with self.assertRaises(SystemExit):
            np_.check_report(self.report, self.panel, 'x', 'ladder')
        wider = np_.PRIMARY_CONFIGURATION.replace(
            'slopes=ladder=0.92..1.08/0.004;',
            'slopes=ladder=0.92..1.08/0.004 speeds=0.8..1.3/0.004 fit=admitted;')
        quota_40 = np_.PRIMARY_CONFIGURATION.replace('quota=20/s', 'quota=40/s')
        for text in (wider, quota_40, 'neighbours-band+' + np_.PRIMARY_CONFIGURATION):
            self.report['configuration'] = text
            with self.assertRaises(SystemExit):
                np_.check_report(self.report, self.panel, 'x', 'invariant')
        try:
            np_.CONFIG.update(speeds='0.80..1.30')
            self.report['configuration'] = wider
            np_.check_report(self.report, self.panel, 'x', 'invariant')
            np_.CONFIG.update(speeds=None, quota=40, own=128)
            self.report['configuration'] = quota_40
            with self.assertRaises(SystemExit):
                np_.check_report(self.report, self.panel, 'x', 'invariant')
            self.report['rule'] = 'confident: 128 hits in 3 windows; possible: 115 hits'
            np_.check_report(self.report, self.panel, 'x', 'invariant')
            self.assertEqual(np_.rule_label('R50'), 'R128')
        finally:
            np_.CONFIG.clear()
            np_.CONFIG.update(np_.PRIMARY)

    def test_a_report_missing_a_query_is_refused(self):
        self.report['queries'][0]['asset'] = P + 'other'
        with self.assertRaises(SystemExit):
            np_.check_report(self.report, self.panel, 'x', 'invariant')

    def test_any_detection_of_a_left_out_recording_or_partner_stops(self):
        q = query(0, 'absent', 'control', [det(P + 'c', [3, 3])])
        np_.check_removal(self.panel, [q], {}, 'invariant')
        for gone in (P + 'a', P + 'b'):
            q = query(0, 'absent', 'control', [det(gone, [3, 3])])
            with self.assertRaises(SystemExit):
                np_.check_removal(self.panel, [q], {}, 'invariant')

    def test_session_96_classes_beside_the_groups(self):
        self.assertEqual(np_.session_96_class('c', None), 'ii')
        self.assertEqual(np_.session_96_class('d', 60), 'ii')
        self.assertEqual(np_.session_96_class('d', 59), 'iii')
        self.assertIsNone(np_.session_96_class('a', 300))
        self.assertEqual(np_.klass_of('c', None, None, False), 'ii')
        self.assertIsNone(np_.klass_of('d', None, None, False))
        self.assertEqual(np_.klass_of('d', None, {}, False), 'iii')
        self.assertIsNone(np_.klass_of('d', 300, {}, True))

    def test_the_bound_is_given_only_without_an_error(self):
        absent = {'clusters': 400, 'rules': {'R50': {'counts': {'clusters_wrong': 0}},
                                              'U': {'counts': {'clusters_wrong': 1}}}}
        b = np_.bound(absent, None)
        self.assertAlmostEqual(b['R50']['bound_if_none'], 0.00746, places=5)
        self.assertIsNone(b['U']['bound_if_none'])


class Typical(unittest.TestCase):
    def test_strengths_and_quantiles(self):
        dets = [det('a', [30, 30, 30]), det('b', [10, 10]), det('c', [5, 6])]
        self.assertEqual(np_.query_strengths(dets, lambda d: d['asset'] == 'a',
                                             lambda d: d['asset'] != 'a'), (90, 20))
        self.assertEqual(np_.query_strengths([], lambda d: True, lambda d: True), (0, 0))
        q = np_.quantiles([5, 1, 3, 2, 4])
        self.assertEqual((q['n'], q['min'], q['median'], q['max']), (5, 1, 3, 5))
        q = np_.quantiles(list(range(1, 21)))
        self.assertEqual((q['p05'], q['p25'], q['median']), (1, 5, 10.5))
        q = np_.quantiles(list(range(1, 22)))
        self.assertEqual((q['p05'], q['p25'], q['median']), (2, 6, 11))
        self.assertIsNone(np_.quantiles([]))


if __name__ == '__main__':
    unittest.main()
