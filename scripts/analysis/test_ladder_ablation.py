"""Tests of ladder_ablation.py on synthetic data: the blocks, the hits-alone
rule, the calibration's match, the paired difference and its reading, the
wrong names and the report checks."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ladder_ablation as la  # noqa: E402


class Candidate:
    """A stand-in for `window_rules.Candidate`: hits at query frames with
    deviations, windows of 100 frames."""

    def __init__(self, frames, devs=None, window=100, reach=24):
        self.frames = frames
        self.devs = devs if devs is not None else [0.0] * len(frames)
        self.window = window
        self.reach = reach
        self.fps = 10.0

    def at(self, start):
        return la.wr.measure(self.frames, self.devs, la.wr.shift_of(start, self.window),
                             self.window, self.reach)


class Blocks(unittest.TestCase):
    def test_each_block_takes_its_share_of_every_arm_in_draw_order(self):
        ex = ([{'arm': 'present', 'n': i} for i in range(4)]
              + [{'arm': 'absent', 'n': i} for i in range(2)]
              + [{'arm': 'relatives', 'n': i} for i in range(3)])
        b1, b2 = la.blocks_of(ex, 2)
        self.assertEqual([(e['arm'], e['n']) for e in b1],
                         [('present', 0), ('present', 1), ('absent', 0), ('relatives', 0), ('relatives', 1)])
        self.assertEqual([(e['arm'], e['n']) for e in b2],
                         [('present', 2), ('present', 3), ('absent', 1), ('relatives', 2)])

    def test_a_panel_file_renumbers_and_counts_its_excerpts(self):
        p = la.panel_file('x', 1, [{'arm': 'absent', 'number': 7}, {'arm': 'relatives', 'number': 9}],
                          ['f'], ['control'], 'ledger')
        self.assertEqual([e['number'] for e in p['excerpts']], [0, 1])
        self.assertEqual(p['sizes'], {'present': 0, 'absent': 1, 'relatives': 1})
        self.assertEqual(p['speeds_percent'], [la.BASE_SPEED])

    def test_the_conditions_are_the_registered_ones(self):
        self.assertEqual(len(la.PRESENT_CONDITIONS), 14)
        self.assertTrue(set(la.LEFT_OUT_CONDITIONS) <= set(la.PRESENT_CONDITIONS))
        self.assertEqual(la.condition_key({'condition': 'control'}, {'speeds_percent': [0.0]}), 'control@0')
        self.assertEqual(la.condition_key({'condition': 'control'}, {'speeds_percent': [-3.0]}), 'control')
        self.assertEqual(la.condition_key({'condition': 'speed+2pct'}, {'speeds_percent': [0.0]}),
                         'speed+2pct')
        for g in la.GROUPS.values():
            self.assertTrue(set(g) <= set(la.PRESENT_CONDITIONS))


class HitsAlone(unittest.TestCase):
    def test_hits_in_one_window_count_without_the_window_condition(self):
        c = Candidate([10, 11, 12, 13, 14])
        self.assertEqual(la.t1_strength(c), 5)
        hits, windows, _, _ = la.wr.summary(c.at(0), c.frames)
        self.assertEqual((hits, windows), (5, 1))

    def test_runs_below_three_hits_do_not_count(self):
        self.assertEqual(la.t1_strength(Candidate([10, 11])), 0)
        self.assertEqual(la.t1_strength(Candidate([10, 11, 12], devs=[0.0, 5.0, 10.0])), 0)

    def test_hits_across_windows_add_up(self):
        c = Candidate([10, 11, 12, 110, 111, 112, 113])
        self.assertEqual(la.t1_strength(c), 7)


def q(family, related_strengths, other=0):
    files = {f'r{i}': {'role': 'related', 'L': s, 'T1': s, 'P': s} for i, s in enumerate(related_strengths)}
    if other:
        files['o'] = {'role': 'other', 'L': other, 'T1': other, 'P': other}
    return {'family': family, 'files': files}


class Calibration(unittest.TestCase):
    def test_the_match_is_the_lowest_threshold_at_or_below_the_target(self):
        qs = [q('a', [300]), q('a', [250]), q('b', [150]), q('b', [90])]
        target = {None: 2, 'a': 0, 'b': 2}
        m = la.matched_to(qs, 'T1', lambda without: target[without], ['a', 'b'], grid=range(60, 401))
        # All families: 2 named at 151 (300 and 250). Leaving out a: none of
        # b's may pass, so 151; leaving out b: a's two pass at 60.
        self.assertEqual(m['full'], 151)
        self.assertEqual(m['families_left_out'], {'a': 151, 'b': 60})
        self.assertEqual(m['spread'], [60, 151])
        self.assertEqual(m['cost'], 2)

    def test_no_threshold_on_the_grid_is_no_match(self):
        qs = [q('a', [1000])]
        m = la.matched_to(qs, 'T1', lambda without: 0, ['a'], grid=range(60, 401))
        self.assertEqual(m, {'full': None})

    def test_thresholds_fill_in_the_calibrated_arms(self):
        rules = la.thresholds({'hits-alone': {'full': 310}, 'first-pass': {'full': 180}})
        self.assertEqual(rules['hits-alone'], ('T1', 310))
        self.assertEqual(rules['first-pass'], ('L', 180))
        self.assertEqual(rules['default'], ('L', 240))
        self.assertEqual(rules['windows-5s'], ('V3', 200))
        with self.assertRaises(SystemExit):
            la.thresholds({'hits-alone': {'full': None}, 'first-pass': {'full': 180}})


def row(rec, cond, default, arm, arm_name='original', qarm='present'):
    groups = {'right': 'a', 'rel': 'c', 'odd': 'd'}
    return {'arm': qarm, 'recording': rec, 'condition': cond, 'render': f'{rec}-{cond}',
            'groups': groups,
            'arms': {'default': {'right': default}, arm_name: {'right': arm}}}


class Paired(unittest.TestCase):
    RULES = {'default': ('L', 240), 'original': ('L', 240)}

    def test_only_a_and_only_b_with_the_difference_in_points(self):
        rows = [row('x', 'control', 300, 0), row('x', 'speed-5pct', 300, 300),
                row('y', 'control', 0, 300), row('y', 'speed-5pct', 300, 0)]
        p = la.paired(rows, 'default', 'original', self.RULES, ['control', 'speed-5pct'], boot=200)
        self.assertEqual((p['only_a'], p['only_b'], p['queries'], p['recordings']), (2, 1, 4, 2))
        self.assertEqual(p['difference'], -25.0)
        self.assertEqual((p['recordings_only_a'], p['recordings_only_b']), (2, 1))
        lo, hi = p['interval']
        self.assertLessEqual(lo, hi)

    def test_other_arms_and_conditions_are_left_out(self):
        rows = [row('x', 'control', 300, 0), row('x', 'amid15s-cut', 300, 0),
                row('z', 'control', 300, 0, qarm='absent')]
        p = la.paired(rows, 'default', 'original', self.RULES, ['control'], boot=50)
        self.assertEqual(p['queries'], 1)
        self.assertIsNone(la.paired(rows, 'default', 'original', self.RULES, ['pink-noise-snr-0db']))

    def test_the_interval_resamples_recordings_not_queries(self):
        # One recording loses all ten of its plays, nine others lose none:
        # every draw's difference is a multiple of 10 recordings' plays.
        rows = [row('x', f'c{i}', 300, 0) for i in range(10)]
        rows += [row(f'y{j}', f'c{i}', 300, 300) for j in range(9) for i in range(10)]
        conds = [f'c{i}' for i in range(10)]
        p = la.paired(rows, 'default', 'original', self.RULES, conds, boot=500)
        self.assertEqual(p['difference'], -10.0)
        self.assertLess(p['interval'][0], -10.0)
        self.assertEqual(p['interval'][1], 0.0)

    def test_the_reading(self):
        self.assertEqual(la.reading({'interval': [-9.0, -2.0], 'recordings': 60}), 'loses')
        self.assertEqual(la.reading({'interval': [1.0, 4.0], 'recordings': 60}), 'gains')
        self.assertEqual(la.reading({'interval': [-2.5, 1.0], 'recordings': 120}), 'no measurable difference')
        self.assertEqual(la.reading({'interval': [-4.0, 1.0], 'recordings': 120}), 'undecided')
        # No play differs, but 60 recordings cannot exclude 3 points.
        self.assertEqual(la.reading({'interval': [0.0, 0.0], 'recordings': 60}), 'undecided')
        self.assertEqual(la.reading(None), 'no queries')


class Errors(unittest.TestCase):
    def test_wrong_names_count_recording_file_and_query_file_pairs(self):
        r1 = {'arm': 'present', 'recording': 'x', 'render': 'x1', 'condition': 'control',
              'groups': {'rel': 'c', 'odd': 'd', 'right': 'a'}, 'related': ['rel'],
              'arms': {'default': {'rel': 250, 'odd': 100, 'right': 900}}}
        r2 = dict(r1, render='x2')
        r3 = {'arm': 'absent', 'recording': 'z', 'render': 'z1', 'condition': 'amid15s-cut',
              'groups': {'odd': 'd'}, 'related': ['odd'], 'arms': {'default': {'odd': 245}}}
        e = la.errors([r1, r2, r3], {'default': ('L', 240)})['default']
        self.assertEqual(e['present c'], {'recording_file': 1, 'query_file': 2, 'pairs': [('x', 'rel')]})
        self.assertEqual(e['present d']['recording_file'], 0)
        self.assertEqual(e['absent d']['recording_file'], 1)
        self.assertEqual((e['related named'], e['unresolved named']), (1, 1))
        # The draw's relatives include a file the verdicts leave in (d).
        self.assertEqual(e['relatives by the draw named']['pairs'], [('x', 'rel'), ('z', 'odd')])
        self.assertEqual(e['by condition group']['turntable'], {'c': 1, 'd': 0})
        self.assertEqual(e['by condition group']['short plays'], {'c': 0, 'd': 1})


class Reports(unittest.TestCase):
    PANEL = {'name': 'p', 'conditions': ['control', 'speed-5pct'], 'speeds_percent': [-3.0],
             'excerpts': [{'number': 0, 'arm': 'present', 'asset': 'a.mp3'}]}

    def report(self, **change):
        r = {'panel': 'p', 'panel_sha256': 'd', 'engine': 'ladder', 'configuration': 'default',
             'rule': 'confident: 240 hits in 3 windows; possible: 60 hits',
             'queries': [{'number': 0, 'arm': 'present', 'asset': 'a.mp3', 'condition': 'control',
                          'speed_percent': -3.0},
                         {'number': 0, 'arm': 'present', 'asset': 'a.mp3', 'condition': 'speed-5pct',
                          'speed_percent': -5.0}]}
        r.update(change)
        return r

    def test_the_default_report_passes_and_others_are_refused(self):
        la.check_run(self.report(), self.PANEL, 'd', 'default')
        for bad in (dict(panel_sha256='e'), dict(configuration='single-pass'),
                    dict(rule='confident: 240 hits in 2 windows; possible: 60 hits'),
                    dict(rungs='turntable 1 rungs 1.000..1.000; key lock 0 rungs'),
                    dict(conditions_searched=['control']), dict(queries=[])):
            with self.assertRaises(SystemExit, msg=str(bad)):
                la.check_run(self.report(**bad), self.PANEL, 'd', 'default')

    def test_each_arm_needs_its_own_rungs_configuration_and_rule(self):
        la.check_run(self.report(rungs='ladder=x; extra-rungs=0 (past either end); turntable 1 rungs '
                                       '1.000..1.000; key lock 0 rungs'), self.PANEL, 'd', 'original')
        with self.assertRaises(SystemExit):
            la.check_run(self.report(), self.PANEL, 'd', 'original')
        la.check_run(self.report(configuration='first-pass-only',
                                 rule='confident: 200 hits in 3 windows; possible: 60 hits'),
                     self.PANEL, 'd', 'first-pass')
        with self.assertRaises(SystemExit):
            la.check_run(self.report(configuration='first-pass-only'), self.PANEL, 'd', 'first-pass')


class Cost(unittest.TestCase):
    def test_cpu_seconds_are_user_plus_system_of_a_finished_run(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, 'x.log')
            with open(path, 'w') as f:
                f.write('\tUser time (seconds): 10.5\n\tSystem time (seconds): 0.5\nexit 0\n')
            self.assertEqual(la.time_log(path), 11.0)
            with open(path, 'a') as f:
                f.write('exit 1\n')
            with self.assertRaises(SystemExit):
                la.time_log(path)

    def test_the_speed_search_is_read_against_the_turntable_arm(self):
        parts = {p[0]: p for p in la.PARTS}
        self.assertEqual(parts['speed search'][1:3], ('turntable', 'original'))
        self.assertEqual(parts['key lock'][1:3], ('default', 'turntable'))


class Renders(unittest.TestCase):
    def test_a_render_is_keyed_by_its_path_below_nas_panel(self):
        a = la.render_key('work/s146/runs/default/nas-panel/p/control/0000--3.00.mp3')
        b = la.render_key('work/s146/runs/first_pass/nas-panel/p/control/0000--3.00.mp3')
        self.assertEqual(a, b)
        self.assertEqual(a, 'p/control/0000--3.00.mp3')
        with self.assertRaises(SystemExit):
            la.render_key('elsewhere/p/control/0000--3.00.mp3')

    def test_each_run_reads_its_own_work_directory(self):
        self.assertEqual(la.report_path('R', 'first-pass', 'p'),
                         'R/first_pass/reports/library-nas-dnb-peaks/panel-p.json')
        self.assertEqual(sorted(la.RUN_DIRS), sorted(la.RUNS))


if __name__ == '__main__':
    unittest.main()
