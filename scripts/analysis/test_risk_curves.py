#!/usr/bin/env python3
"""Tests of risk_curves.py's levels, classes, split, calibration, readings
and pack sampling on made-up data. Run: python3 scripts/analysis/test_risk_curves.py"""

import os
import random
import sys
import unittest

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import risk_curves as rk  # noqa: E402


class FakeCtx:
    def __init__(self, titles=None, documented=None, related=None, members=None):
        self.of = {}
        self.titles = titles or {}
        self.documented = documented or {}
        self.related = related or {}
        self.members = members or {}

    def members_of(self, cid):
        return self.members.get(cid, [cid])


def row(family, side='development', seconds=30.0, arm='present', length='30', condition='control',
        L=None, R=None, eligible=False, cluster=None):
    return dict(family=family, side=side, seconds=seconds, arm=arm, length=length, condition=condition,
                cluster=cluster or family, asset=family, material='m', eligible=eligible,
                L=dict(levels=L or {}, wrong=[]), R=dict(levels=R or {}, wrong=[]))


class Levels(unittest.TestCase):
    def test_ladder_level_needs_three_windows(self):
        self.assertEqual(rk.ladder_level(dict(hits=155, windows=3)), 155)
        self.assertIsNone(rk.ladder_level(dict(hits=900, windows=2)))

    def test_r_level_is_72_plus_the_reach(self):
        self.assertEqual(rk.r_level(dict(lines=[30, 30, 20])), 80)
        self.assertEqual(rk.r_level(dict(lines=[30, 30, 12])), 72)
        self.assertIsNone(rk.r_level(dict(lines=[100, 100])))

    def test_r_level_passes_exactly_at_the_raised_rule(self):
        for lines in ([30, 30, 20], [40, 30, 9], [10, 10, 10], [5, 30, 30, 15], [11, 11, 50]):
            d = dict(lines=lines)
            lv = rk.r_level(d)
            k = lv - rk.R_OWN
            self.assertTrue(rk.ec.r_passes(rk.ec.raised(k), d))
            self.assertFalse(rk.ec.r_passes(rk.ec.raised(k + 1), d))


class Names(unittest.TestCase):
    def test_invisible_marks_are_removed_before_the_name_rule(self):
        played = ['x/Mode-M - Black Hole.m4a']
        found = "x/(Drum'n'Bass) Mode-M \u200e\u2013 Harm.m4a"
        self.assertEqual(rk.name_link(found, played), 'artist')

    def test_unlinked_names(self):
        self.assertIsNone(rk.name_link('x/Genotype - Code Reds.opus', ['x/Just Jungle - Bassline.m4a']))


class Classes(unittest.TestCase):
    def setUp(self):
        self.e = {'cluster': 'A', 'asset': 'x/Artist - Song.mp3'}

    def ctx(self, **kw):
        return FakeCtx(**kw)

    def test_exact_title_verified_measured_and_names(self):
        ctx = self.ctx(titles={'A': {'B'}}, documented={'A': {'C'}},
                       related={'A': {'C': ['verdict'], 'D': ['measured']}},
                       members={'A': ['x/Artist - Song.mp3']})
        self.assertEqual(rk.classify('A', self.e, False, ctx), 'a')
        self.assertEqual(rk.classify('B', self.e, False, ctx), 'b')
        self.assertEqual(rk.classify('C', self.e, False, ctx), 'c')
        self.assertEqual(rk.classify('D', self.e, False, ctx), 'f')
        self.assertEqual(rk.classify('x/Artist - Other.mp3', self.e, False, ctx), 'd1')
        self.assertEqual(rk.classify('x/Someone - Else.mp3', self.e, False, ctx), 'd2')

    def test_partner_is_neutral_and_its_measured_relative_is_family(self):
        e = dict(self.e, partner={'cluster': 'P'})
        ctx = self.ctx(related={'P': {'Q': ['measured']}})
        self.assertEqual(rk.classify('P', e, True, ctx), 'partner')
        self.assertEqual(rk.classify('Q', e, True, ctx), 'f')

    def test_eligibility_needs_an_indexed_relative(self):
        ctx = self.ctx(related={'A': {'C': ['verdict']}, 'P': {'Q': ['measured']}}, members={'C': ['c1', 'c2']})
        self.assertTrue(rk.eligible_related(self.e, False, {'c2'}, ctx))
        self.assertFalse(rk.eligible_related(self.e, False, {'x'}, ctx))
        self.assertFalse(rk.eligible_related({'cluster': 'Z'}, False, {'c1', 'c2'}, ctx))
        e = {'cluster': 'Z', 'partner': {'cluster': 'P'}}
        self.assertTrue(rk.eligible_related(e, True, {'Q'}, ctx))
        self.assertFalse(rk.eligible_related(e, False, {'Q'}, ctx))

    def test_partnered_conditions(self):
        for c in ('blend-6db', 'beatmatched-0db', 'amid15s-cut', 'amid20s-fade'):
            self.assertTrue(rk.has_partner(c))
        for c in ('control', 'broadcast', 'pink-noise-snr-0db'):
            self.assertFalse(rk.has_partner(c))


class Split(unittest.TestCase):
    def test_families_join_through_clusters_not_played(self):
        n = rk.ql.NAS_PREFIX
        a, b, c, x = n + 'a', n + 'b', n + 'c', n + 'x'
        ctx = FakeCtx(related={a: {x: ['measured']}, x: {a: ['measured'], b: ['verdict']},
                               b: {x: ['verdict']}},
                      members={x: [x, 'corpus-file.wav']})
        fam = rk.families([b, a, c], ctx)
        self.assertEqual(fam[a], (a, True))
        self.assertEqual(fam[b], (a, True))
        self.assertEqual(fam[c], (c, False))
        # The key is the smallest cluster of the whole set, played or not.
        ctx.related[a][n + '0'] = ['measured']
        self.assertEqual(rk.families([b, a], ctx)[b], (n + '0', True))

    def test_a_query_with_its_partner_on_the_other_side_is_excluded(self):
        n = rk.ql.NAS_PREFIX
        names = [n + f'r{i}' for i in range(40)]
        dev = [x for x in names if rk.side_of(x) == 'development']
        test = [x for x in names if rk.side_of(x) == 'test']
        rows = [dict(cluster=dev[0], partner=test[0]), dict(cluster=dev[0], partner=dev[1]),
                dict(cluster=test[1], partner=None)]
        rk.assign(rows, FakeCtx())
        self.assertEqual([r['side'] for r in rows], [rk.EXCLUDED_SIDE, 'development', 'test'])

    def test_side_is_a_fixed_hash(self):
        self.assertEqual(rk.side_of('second-library/x.mp3'), rk.side_of('second-library/x.mp3'))
        sides = [rk.side_of(f'f{i}') for i in range(2000)]
        self.assertTrue(900 < sides.count('test') < 1100)


class Calibration(unittest.TestCase):
    def test_lowest_meeting(self):
        ev = [(300, 0), (200, 1), (200, 2), (100, 0)]
        w = [1, 1, 1]
        self.assertEqual(rk.lowest_meeting(ev, w, 0, 20, 1500), 301)
        self.assertEqual(rk.lowest_meeting(ev, w, 1, 20, 1500), 201)
        self.assertEqual(rk.lowest_meeting(ev, w, 2, 20, 1500), 201)
        self.assertEqual(rk.lowest_meeting(ev, w, 3, 20, 1500), 101)
        self.assertEqual(rk.lowest_meeting(ev, w, 4, 20, 1500), 20)
        self.assertIsNone(rk.lowest_meeting(ev, w, 0, 20, 250))
        self.assertEqual(rk.lowest_meeting(ev, [0, 1, 1], 1, 20, 1500), 201)
        self.assertEqual(rk.lowest_meeting(ev, [0, 1, 0], 1, 20, 1500), 20)

    def test_calibrate_strict_and_user(self):
        # 10 families of one 360 s query each: 1 hour in all.
        rows = [row(f'f{i}', seconds=360.0) for i in range(10)]
        rows[0]['L']['levels'] = {'d2': 300}
        rows[1]['L']['levels'] = {'d1': 500}
        rows[2]['L']['levels'] = {'c': 400, 'd2': 100}
        side = rk.Side(rows)
        w = side.weights()
        self.assertEqual(rk.calibrate(side, 'L', (0.5, 0.5), 'user', w), 301)
        self.assertEqual(rk.calibrate(side, 'L', (0.5, 0.5), 'strict', w), 501)
        self.assertEqual(rk.calibrate(side, 'L', (1.0, 1.0), 'strict', w), 401)
        self.assertEqual(rk.calibrate(side, 'L', (2.0, 2.0), 'strict', w), 20)
        self.assertEqual(rk.calibrate(side, 'L', (2.0, 2.0), 'user', w), 20)
        self.assertAlmostEqual(side.risk('L', 'related', 401, w), 1.0)
        self.assertAlmostEqual(side.risk('L', 'wrong', 20, w), 3.0)
        self.assertAlmostEqual(side.risk('L', 'unresolved', 20, w), 3.0)
        self.assertAlmostEqual(side.risk('L', 'verified', 20, w), 1.0)

    def test_exact_durations(self):
        # 120 queries of 30 s in one family: exactly one hour, one event allowed at 1 per hour.
        rows = [row('f0', seconds=30.0) for _ in range(120)] + [row('f1', seconds=0.1)]
        rows[0]['L']['levels'] = {'d2': 300}
        side = rk.Side(rows[:120])
        self.assertEqual(rk.calibrate(side, 'L', (9, 1.0), 'user', side.weights()), 20)

    def test_weights_resample_families(self):
        side = rk.Side([row(f'f{i}') for i in range(50)])
        w = side.weights(random.Random(1))
        self.assertEqual(sum(w), 50)
        self.assertEqual(len(w), 50)


class Readings(unittest.TestCase):
    def test_table(self):
        self.assertEqual(rk.reading_of(6.0, 1.0, 11.0), 'R leads')
        self.assertEqual(rk.reading_of(-6.0, -9.0, -1.0), 'the ladder leads')
        self.assertEqual(rk.reading_of(1.0, -3.0, 4.0), 'no difference')
        self.assertEqual(rk.reading_of(2.0, -1.0, 7.0), 'inconclusive')
        self.assertEqual(rk.reading_of(6.0, -1.0, 12.0), 'inconclusive')

    def test_tolerance(self):
        a = {'other': 0.05, 'related': 1.0}
        b = {'other': 0.07, 'related': 3.0}
        t = rk.tolerance_check(a, b, (2.0, 0.05), 'user')
        self.assertTrue(t['all_within'])
        t = rk.tolerance_check(a, b, (2.0, 0.05), 'strict')
        self.assertFalse(t['all_within'])
        self.assertFalse(t['related']['within'])
        t = rk.tolerance_check({'other': 0.08, 'related': 0}, {'other': 0.0, 'related': 0}, (1, 0.1), 'user')
        self.assertFalse(t['all_within'])  # gap 0.08 > 0.05

    def test_recall_share_and_pairs(self):
        rows = [row('f0', side='test', L={'a': 300}, R={'a': 50}),
                row('f0', side='test', L={'b': 100}, R={'a': 90}),
                row('f1', side='test', L={}, R={'a': 80}),
                row('f1', side='test', arm='absent', L={'a': 999}, R={})]
        side = rk.Side(rows)
        rec = rk.Recall(side, lambda r: r['arm'] == 'present')
        w = side.weights()
        self.assertEqual(rec.queries(w), 3)
        self.assertAlmostEqual(rec.share('L', 240, w), 100 / 3)
        self.assertAlmostEqual(rec.share('L', 100, w), 200 / 3)
        self.assertAlmostEqual(rec.share('R', 72, w), 200 / 3)
        self.assertEqual(rec.paired(240, 72), {'only_L': 1, 'only_R': 2})
        self.assertAlmostEqual(rec.family_mean('R', 72), 75.0)
        only_a = rk.Recall(side, lambda r: r['arm'] == 'present', credit=('a',))
        self.assertAlmostEqual(only_a.share('L', 100, w), 100 / 3)
        self.assertAlmostEqual(rec.share('L', 100, [2, 0]), 100.0)


class Pack(unittest.TestCase):
    def test_frame_keeps_the_strongest_unresolved_and_leaves_out_on_purpose(self):
        c = [dict(played='p', named='n', cls='d2', strength=0.6, engine='L'),
             dict(played='n', named='p', cls='d2', strength=0.9, engine='R'),
             dict(played='q', named='m', cls='c', strength=2.0, engine='L'),
             dict(played='s', named='t', cls='d1', strength=1.2, engine='L')]
        frame = rk.pack_frame(c, {('s', 't')})
        self.assertEqual(list(frame), [('n', 'p')])
        self.assertEqual(frame[('n', 'p')]['strength'], 0.9)

    def test_bands_and_probabilities(self):
        self.assertEqual(rk.band_of(0.3), 0)
        self.assertEqual(rk.band_of(0.75), 2)
        self.assertEqual(rk.band_of(5.0), 3)
        self.assertIsNone(rk.band_of(0.1))
        frame = {(f'a{i}', f'b{i}'): dict(played=f'a{i}', named=f'b{i}', strength=0.3) for i in range(26)}
        frame |= {(f'c{i}', f'd{i}'): dict(played=f'c{i}', named=f'd{i}', strength=1.5) for i in range(5)}  # noqa
        s = rk.pack_sample(frame, seed=1, per_band=13)
        self.assertEqual(len(s), 18)
        self.assertEqual({x['probability'] for x in s if x['band'] == 0}, {0.5})
        self.assertEqual({x['probability'] for x in s if x['band'] == 3}, {1.0})
        self.assertEqual(s, rk.pack_sample(frame, seed=1, per_band=13))

    def test_question_ids_match_the_listening_tools(self):
        # The value of work/listening-2026-12-17b/qid.py for the same parts.
        self.assertEqual(rk.qid('relation', ['b', 'a']), 'relation-13e4219937fd8420')

    def test_a_question_says_nothing_of_the_engine(self):
        pair = dict(query='second-library/A - One.m4a', found='second-library/B - Two.m4a',
                    query_seconds=300.0, found_seconds=320.0,
                    searches=[dict(name='peaks, turntable ladder', alignments=[
                        dict(hits=120, query_start_seconds=10.0, query_end_seconds=30.0,
                             found_start_seconds=50.0, found_end_seconds=70.0, speed=1.01,
                             offset_seconds=40.0)])])
        q = rk.question(1, pair)
        text = str(q).lower()
        for word in ('ladder', 'invariant', 'sampled', 'band', 'probability', 'hits', 'level'):
            self.assertNotIn(word, text)
        self.assertEqual(q['lanes'][0]['pieces'][0]['file'], rk.NAS + '/A - One.m4a')
        self.assertIsNone(rk.question(1, dict(pair, searches=[dict(name='x', alignments=[])])))
        # An alignment that leaves no piece of B in the timeline makes no question.
        short = dict(pair, searches=[dict(name='x', alignments=[dict(
            hits=50, query_start_seconds=10.0, query_end_seconds=14.0, found_start_seconds=50.0,
            found_end_seconds=54.0, speed=1.0, offset_seconds=400.0)])])
        self.assertIsNone(rk.question(1, short))


class EndToEnd(unittest.TestCase):
    def rows(self):
        rng = random.Random(7)
        out = []
        for i in range(200):
            side = 'development' if i % 2 else 'test'
            for arm, length, cond in (('present', '30', 'control'), ('present', '60', 'control'),
                                      ('absent', '30', 'control'), ('present', '30', 'broadcast')):
                r = row(f'f{i}', side=side, arm=arm, length=length, condition=cond,
                        seconds=float(length), eligible=(i % 5 == 0))
                r.update(key=['m', i, cond, 0.0, None], start=10.0, dev_material=False, partner=None)
                for e, scale in (('L', 3.0), ('R', 1.0)):
                    lv = {}
                    if arm == 'present' and rng.random() < 0.8:
                        lv['a'] = int(rng.uniform(50, 900) / scale)
                    if rng.random() < 0.3:
                        lv['d1'] = int(rng.uniform(20, 300) / scale)
                        r[e]['wrong'].append([lv['d1'], 'd1', 'x/n1'])
                        r[e]['wrong'].append([lv['d1'] - 1, 'd1', 'x/n1'])
                    if rng.random() < 0.1:
                        lv['d2'] = int(rng.uniform(20, 300) / scale)
                        r[e]['wrong'].append([lv['d2'], 'd2', 'x/n2'])
                    r[e]['levels'] = lv
                out.append(r)
        return out

    def test_score_runs_and_keeps_its_promises(self):
        out = rk.score(self.rows(), boot=30, seed=1)
        self.assertEqual(len(out['budgets']), len(rk.BUDGETS) * len(rk.READINGS))
        for b in out['budgets']:
            if not b['met']:
                continue
            for s, x in b['recall'].items():
                if not b['tolerance']['all_within']:
                    self.assertEqual(x['claim'], rk.NO_CLAIM)
            # Repeated detections of one file in one query count once.
            q = b['pairs_test']['L']['query_file']
            self.assertLessEqual(q.get('d1', 0), sum(1 for r in self.rows() if r['side'] == 'test'))
        self.assertIn('strict', out['primary'])
        self.assertTrue(out['curves']['L'][0]['test']['absent'])

    def test_pairs_count_a_file_once_per_query(self):
        r = row('f0', side='test')
        r.update(key=['m', 0, 'control', 0.0, None])
        r['L']['wrong'] = [[300, 'd2', 'x/n'], [250, 'd2', 'x/n']]
        p = rk.pairs_at(rk.Side([r]), 'L', 100)
        self.assertEqual(p['query_file'], {'d2': 1})
        self.assertEqual(p['recording_file'], {'d2': 1})


if __name__ == '__main__':
    unittest.main()
