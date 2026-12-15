import unittest

from window_rule import (
    SWEEP_LABEL, derive, det_of, eval_mixes, mix_queries, parse_same_titles, passes, robust_queries, statistic,
    sweep_lines,
)
from rule_candidates import Clusters


def det(lines, span=29.0):
    return dict(hits=sum(lines), windows=len(lines), lines=lines, span=span)


class Statistics(unittest.TestCase):
    def test_each_statistic_on_scaled_hits(self):
        d = det([40, 6, 20])
        self.assertEqual(statistic('A58', d, 20), 66)
        self.assertEqual(statistic('W3', d, 20), 6)
        self.assertEqual(statistic('T3', d, 20), 66)
        self.assertEqual(statistic('W2', d, 20), 20)
        # quota 40 halves every window: the third holds 3 scaled hits, under 5
        self.assertEqual(statistic('W3', d, 40), 3)
        self.assertEqual(statistic('T3', d, 40), 0)

    def test_two_windows_count_only_under_w2_and_only_over_15_s(self):
        d = det([60, 50], span=16.0)
        for cand in ('A58', 'W3', 'T3'):
            self.assertEqual(statistic(cand, d, 20), 0)
        self.assertEqual(statistic('W2', d, 20), 50)
        self.assertEqual(statistic('W2', det([60, 50], span=14.9), 20), 0)

    def test_a_window_under_the_floor_does_not_count_toward_t3(self):
        self.assertEqual(statistic('T3', det([30, 30, 4, 20]), 20), 80)
        self.assertEqual(statistic('T3', det([30, 30, 4]), 20), 0)

    def test_passing_and_the_union(self):
        d = det([30, 30, 30])
        self.assertTrue(passes('B', None, d, 20, 50))
        self.assertFalse(passes('B', None, d, 20, 100))
        self.assertTrue(passes('W3', 30, d, 20, 50))
        self.assertFalse(passes('W3', 31, d, 20, 50))
        brief = det([40, 40], span=18.0)
        self.assertTrue(passes('U', dict(T3=200, W2=40), brief, 20, 50))
        self.assertFalse(passes('U', dict(T3=200, W2=41), brief, 20, 50))
        # a statistic of 0 never passes, whatever the setting
        self.assertFalse(passes('W3', 0, det([60, 50]), 20, 50))


class Union(unittest.TestCase):
    def test_the_harness_unit_cases(self):
        # The cases of the harness's own tests (confidence.rs): 57 and 58
        # scaled hits on the total, 43 and 44 on the counted windows, at
        # quota 20 and 40; two counted windows never pass T3.
        self.assertFalse(passes('AT', 44, det([27, 27, 3]), 20, 50))
        self.assertTrue(passes('AT', 44, det([27, 28, 3]), 20, 50))
        self.assertFalse(passes('AT', 44, det([54, 54, 7]), 40, 100))
        self.assertTrue(passes('AT', 44, det([54, 55, 7]), 40, 100))
        self.assertFalse(passes('AT', 44, det([15, 14, 14, 3]), 20, 50))
        self.assertTrue(passes('AT', 44, det([15, 15, 14, 3]), 20, 50))
        self.assertFalse(passes('AT', 44, det([30, 29, 28, 9]), 40, 100))
        self.assertTrue(passes('AT', 44, det([30, 29, 29, 9]), 40, 100))
        self.assertFalse(passes('AT', 44, det([26, 30, 1]), 20, 50))
        # a window at exactly a quarter of the quota counts; one hit fewer does not
        self.assertTrue(passes('T3', 44, det([5, 20, 19]), 20, 50))
        self.assertFalse(passes('T3', 24, det([4, 20, 19]), 20, 50))

    def test_exact_arithmetic_where_floats_drift(self):
        # A58 reached exactly over a long chain at a quota whose scaled
        # hits are no binary fractions (brief 112's review): 20 x 3,000,000
        # = 58 x 1,034,482.75..., so quota 1,034,482 passes, 1,034,483 not.
        lines = [3] * 1_000_000
        self.assertTrue(passes('A58', 58, det(lines), 1_034_482, 50))
        self.assertFalse(passes('A58', 58, det(lines), 1_034_483, 50))

    def test_a58_or_t3(self):
        # A58 alone: 60 scaled hits over 3 windows, one of them under T3's floor
        a58 = det([30, 26, 4])
        self.assertTrue(passes('AT', 70, a58, 20, 50))
        self.assertEqual(statistic('T3', a58, 20), 0)
        # T3 alone: 3 counted windows summing to 44, under A58's 58
        t3 = det([15, 15, 14])
        self.assertFalse(passes('A58', 58, t3, 20, 50))
        self.assertTrue(passes('AT', 44, t3, 20, 50))
        self.assertFalse(passes('AT', 45, t3, 20, 50))
        # quota 40 halves the scaled hits: 88 hits in windows of 10 or more reach 44
        self.assertTrue(passes('AT', 44, det([30, 30, 28]), 40, 100))
        # a window of 9 hits (4.5 scaled) is not counted: 45 over the other three, 34.5 without the fourth
        self.assertTrue(passes('AT', 44, det([30, 30, 9, 30]), 40, 100))
        self.assertFalse(passes('AT', 44, det([30, 30, 9]), 40, 100))
        # never fewer than A58: whatever the setting, A58's detections pass
        for lines in ([20, 20, 18], [50, 4, 4], [1, 1, 56]):
            self.assertTrue(passes('AT', 1000, det(lines), 20, 50))
        self.assertFalse(passes('AT', 44, det([60, 50]), 20, 50))


class Derivation(unittest.TestCase):
    def test_twice_the_strongest_rounded_up(self):
        self.assertEqual(derive('W3', 10.5, 30), (21, ''))
        self.assertEqual(derive('T3', 41, 100), (85, ''))

    def test_a_collision_takes_the_geometric_mean(self):
        t, note = derive('T3', 41, 43)
        self.assertEqual(t, 42)
        self.assertTrue(note.startswith('collision'))


class Joins(unittest.TestCase):
    def test_a_chain_must_hold_the_reported_evidence(self):
        line = dict(lines=[[0, 10, 0.1, 9.0], [1, 12, 10.2, 19.0]], start_seconds=0.1, end_seconds=19.0)
        d = det_of(dict(asset='a', hits=22, windows=2), line)
        self.assertEqual(d['lines'], [10, 12])
        self.assertAlmostEqual(d['span'], 18.9)
        with self.assertRaises(SystemExit):
            det_of(dict(asset='a', hits=23, windows=2), line)

    def test_windows_must_increase(self):
        line = dict(lines=[[0, 10, 0.1, 9.0], [0, 12, 0.2, 9.5]], start_seconds=0.1, end_seconds=9.5)
        with self.assertRaises(SystemExit):
            det_of(dict(asset='a', hits=22, windows=2), line)

    def test_robust_refuses_two_lines_for_one_query(self):
        report = dict(seed=2026, queries=[])
        line = dict(label='w/robust/seed-2026/control/000-0.950.mp3', detections=[])
        with self.assertRaises(SystemExit):
            robust_queries(report, [line, line], Clusters([]), 50)

    def test_robust_keeps_every_own_detection(self):
        def found(asset, lines):
            rows = [[i, h, 10.0 * i, 10.0 * i + 9] for i, h in enumerate(lines)]
            return dict(asset=asset, hits=sum(lines), windows=len(lines), start_seconds=0.0,
                        end_seconds=rows[-1][3], speed=0.95, lines=rows)
        report = dict(seed=2026, queries=[dict(condition='control', speed=0.95, number=0, asset='a.mp3',
                                               held_out=False, best_hits=100, best_windows=2, confident=False,
                                               strongest_wrong_hits=0)])
        line = dict(label='w/robust/seed-2026/control/000-0.950.mp3',
                    detections=[found('a.mp3', [95, 5]), found('a.mp3', [25, 25, 25])])
        q = robust_queries(report, [line], Clusters([]), 100, pairs=[])[0]
        self.assertEqual([d['lines'] for d in q['dets']], [[95, 5], [25, 25, 25]])
        self.assertTrue(passes('W3', 20, q['dets'][1], 20, 50))

    def test_sweep_queries_join_by_draw_and_speed(self):
        self.assertEqual(SWEEP_LABEL.search('w/sweep/seed-2026/012-+8.mp3').groups(), ('012', '+8'))
        found = dict(asset='x', hits=5, windows=2, start_seconds=0.0, end_seconds=12.0, speed=1.0, lines=[])
        report = dict(queries=[
            dict(asset='a', start_seconds=1.0, speed_percent=-8.0, detections=[]),
            dict(asset='a', start_seconds=1.0, speed_percent=8.0, detections=[dict(asset='x', hits=5, windows=2)]),
            dict(asset='b', start_seconds=2.0, speed_percent=-8.0, detections=[]),
        ])
        lines = [
            dict(label='s/001--8.mp3', detections=[]),
            dict(label='s/000-+8.mp3', detections=[found]),
            dict(label='s/000--8.mp3', detections=[]),
        ]
        joined = sweep_lines(report, lines)
        self.assertEqual([j['label'] for j in joined], ['s/000--8.mp3', 's/000-+8.mp3', 's/001--8.mp3'])


class SameTitles(unittest.TestCase):
    def test_judgments_are_read_as_the_harness_reads_them(self):
        text = '# a comment\n\n same-title\ta.mp3\tb.mp3\nsame-title\tc.mp3\td.mp3\r\n'
        self.assertEqual(parse_same_titles(text, 't'), [('a.mp3', 'b.mp3'), ('c.mp3', 'd.mp3')])
        for wrong in ['same-title\ta.mp3\n', 'other\ta.mp3\tb.mp3\n', 'same-title\ta.mp3\ta.mp3\n',
                      'same-title\ta.mp3\tb.mp3\nsame-title\tb.mp3\ta.mp3\n']:
            with self.assertRaises(SystemExit):
                parse_same_titles(wrong, 't')


class Mixes(unittest.TestCase):
    def mix(self, detections):
        truth = lambda asset, start, end: dict(truth=dict(asset=asset, held_out=False, start_seconds=start,
                                                          end_seconds=end))
        report = dict(mixes=[dict(mix=dict(name='mix-00'), detections=detections,
                                  score=dict(plays=[truth('a.mp3', 0, 60), truth('b.mp3', 60, 120)],
                                             false_candidates=[]))])
        lines = [dict(label='w/mixes/seed-1/mix-00.mp3', detections=[
            dict(asset=d['asset'], hits=d['hits'], windows=d['windows'], start_seconds=d['start_seconds'],
                 end_seconds=d['end_seconds'], speed=1.0, lines=[[i, h, 0.0, 9.0] for i, h in enumerate(d['h'])])
            for d in detections])]
        return report, lines

    def found(self, asset, start, end, h):
        return dict(asset=asset, hits=sum(h), windows=len(h), start_seconds=start, end_seconds=end, h=h)

    def test_a_file_judged_to_carry_the_plays_title_is_right_as_the_harness_credits_it(self):
        report, lines = self.mix([self.found('a-other-title.mp3', 5, 50, [30, 30, 30])])
        clusters = Clusters([])
        credited = mix_queries(report, lines, clusters, pairs=[('a.mp3', 'a-other-title.mp3')])
        plain = mix_queries(report, lines, clusters, pairs=[])
        self.assertEqual(eval_mixes('AT', 44, credited, 20, 50)['right'], 1)
        self.assertEqual(eval_mixes('AT', 44, credited, 20, 50)['wrong'], 0)
        self.assertEqual(eval_mixes('AT', 44, plain, 20, 50)['right'], 0)
        self.assertEqual(eval_mixes('AT', 44, plain, 20, 50)['wrong'], 1)

    def test_a_lower_chain_that_passes_beside_a_higher_that_fails(self):
        # 110 hits in 2 windows fail both clauses; 44 hits in 3 counted
        # windows pass T3: the play is right.
        report, lines = self.mix([self.found('b.mp3', 61, 80, [60, 50]),
                                  self.found('b.mp3', 81, 115, [15, 15, 14])])
        queries = mix_queries(report, lines, Clusters([]), pairs=[])
        self.assertEqual(eval_mixes('AT', 44, queries, 20, 50)['right'], 1)
        self.assertEqual(eval_mixes('A58', 58, queries, 20, 50)['right'], 0)


if __name__ == '__main__':
    unittest.main()
