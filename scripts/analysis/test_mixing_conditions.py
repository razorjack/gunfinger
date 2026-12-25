"""Synthetic generation and decision checks for 1080."""

from array import array
from collections import Counter
import json
import math
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mixing_conditions as mc
import mixing_score as ms
from test_fixed_hit_replay import bank
from test_unmixdb_window import record, candidate


class Mixing(unittest.TestCase):
    def test_schedule_balances_each_duration_and_reference_sample(self):
        plan = list(mc.schedule())
        self.assertEqual(len(plan), 117)
        for t in range(3):
            self.assertEqual(Counter(p[3][t] for p in plan), {s: 39 for s in mc.SPEEDS})
        for i, pad, sample, speeds in plan:
            self.assertIn(pad, range(mc.FLANK))
            self.assertEqual(sorted(speeds), list(mc.SPEEDS))
            for s in speeds:
                self.assertEqual(sample * 100 % s, 0)
        self.assertEqual(plan, list(mc.schedule()))

    def test_identical_audio_across_phase_halves_and_fixed_query_length(self):
        with patch.object(mc, 'FLANK', 5):
            for pad in (0, 4):
                clip = array('f', range(1, 21))
                (a, x), (b, y) = mc.phases(clip, pad)
                self.assertEqual((a % 10, b % 10), (pad + 5, pad))
                self.assertEqual(x[:-5], y[5:])
                self.assertEqual(len(x), len(y))
                self.assertEqual(len(x), 30)

    def test_context_must_cover_both_joins_and_flanks(self):
        with patch.object(mc, 'HZ', 1):
            audio = [1] * 35
            self.assertTrue(mc.context_ok(audio))
            audio[22:25] = [0] * 3
            self.assertFalse(mc.context_ok(audio))

    def test_levels_and_boundaries(self):
        with patch.object(mc, 'HZ', 10):
            play = array('f', [1]) * 150
            bed = array('f', [-2]) * 250
            data = {k: (clip, stats) for k, clip, stats in mc.mix_block(play, bed, 50)}
            self.assertEqual(set(data), set(mc.JOINS))
            cut = data['cut'][0]
            self.assertAlmostEqual(cut[49], -cut[50])
            self.assertEqual(cut[50], cut[199])
            self.assertEqual(cut[49], cut[200])
            self.assertAlmostEqual(data['fade'][0][65], 0)
            self.assertAlmostEqual(data['long'][0][85], 0)
            self.assertAlmostEqual(20 * math.log10(data['loud'][0][0] / cut[0]), 6, places=5)
            rows = [dict(join=k, **stats) for k, (_, stats) in data.items()]
            edges = ms.edge_levels(rows)
            for side in ('in', 'out'):
                self.assertAlmostEqual(edges['loud'][side]['median_db']
                                       - edges['long'][side]['median_db'], 6, places=5)
            for clip, stats in data.values():
                self.assertEqual(clip[125], cut[125])
                self.assertLess(stats['peak'], 1)
            with self.assertRaises(ValueError):
                list(mc.mix_block(play, bed[1:], 50))
            with self.assertRaises(ValueError):
                list(mc.mix_block(play, array('f', [0]) * 250, 50))

    def test_full_batch_on_small_arrays(self):
        names = [str(i) for i in range(117)]
        design = dict(targets=names, surroundings=['a', 'b'], fold_of={t: 0 for t in names})
        files = {t: t for t in names + design['surroundings']}
        def audio(name, speed):
            return array('f', [.2] * 40) if name in design['surroundings'] else array('f', [.1] * 220)
        def plan():
            return [(i, i % 5, 0, mc.SPEEDS) for i in range(39)]
        with tempfile.TemporaryDirectory() as tmp, patch.object(mc, 'decode', audio), \
                patch.object(mc, 'schedule', plan), patch.object(mc, 'HZ', 1), patch.object(mc, 'FLANK', 5):
            out = Path(tmp)
            (out / 'queries').mkdir()
            rows = [r for p in plan() for r in mc.render((out, design, files, p))]
            (out / 'plays.json').write_text(json.dumps(rows))
            self.assertEqual(ms.check_design(out, design, 0), rows)
            rows[0]['start_sample'] += 1
            (out / 'plays.json').write_text(json.dumps(rows))
            with self.assertRaises(ValueError):
                ms.check_design(out, design, 0)

    def test_truth_changes_speed_and_omits_entire_fold(self):
        row = dict(name='a', target='t', fold=1, reference_start_seconds=7, seconds=35,
                   start_seconds=7, end_seconds=22, speed=1.03, fade_seconds=7)
        def arm(k):
            return mc.truth(Path('/fixture'), [row], k)['mixes']
        self.assertEqual(arm('present')[0]['mix']['plays'][0]['speed'], 1.03)
        self.assertEqual(arm('fold-1')[0]['mix']['plays'], [])
        self.assertFalse(arm('fold-2'))
        del row['speed']
        self.assertEqual(arm('present')[0]['mix']['plays'][0]['speed'], .97)


class Decisions(unittest.TestCase):
    def test_both_with_loss_not_strict(self):
        c = bank((4, 80, 0), (6, 80, 0), (12, 4, 4), (16, 80, 4))
        label = (0, 20)
        fit = ms.fh.replay(c, label)
        row = ms.decide(False, True, True, [fit], label, 'any')
        self.assertTrue(row['both'] and row['B'] and row['frozen'])
        self.assertFalse(row['C'])

    def test_frozen_event_can_pass_when_merged_recount_fails_iou(self):
        label = (0, 20)
        a = bank((4, 80, 0), (6, 80, 0), (16, 80, 0))
        b = bank((15, 80, 0), (35, 80, 0), (70, 80, 0))
        fits = [ms.fh.replay(c, label) for c in (a, b)]
        merged, = ms.fh.events(fits, ('zero', 'A'))
        self.assertFalse(ms.fh.credited(merged, label, 'event'))
        row = ms.decide(False, True, False, fits, label, 'event')
        self.assertTrue(row['second'] and row['frozen'])
        self.assertFalse(row['both'])

    def test_second_only_without_candidate_stays_in_denominator(self):
        row = ms.decide(False, True, False, [], (1, 20), 'any')
        self.assertTrue(row['rescued'] and row['second'])
        self.assertFalse(row['measured'] or row['both'] or row['A'])

    def test_replay_and_wrong_names(self):
        q = dict(name='a', target='t', start_seconds=1, end_seconds=18,
                 surroundings='b', length_seconds=17, join='cut', phase_seconds=1)
        first = candidate('t', [(1, 18)], 20)
        second = candidate('t', [(1, 18)], 20, grid=5)
        other = candidate('x', [(1, 26)], 20)
        calls = ms.sc.Record(record('a', [first, other], [second]))
        held = ms.sc.Record(record('a', [other]))
        row = ms.paired(q, calls, held)
        self.assertTrue(row['any']['both'] and row['event']['B'])
        self.assertEqual(ms.cell([row], 'any')['margins']['held']['L'], 240 - other['hits'])
        for errors in row['errors'].values():
            self.assertEqual(errors, dict(other=1, omitted=1, false_events=1, omitted_events=1))

    def test_arm_join_validates_native_labels_and_omissions(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            q = dict(name='a', target='t', fold=0, reference_start_seconds=7, seconds=35,
                     start_seconds=1, end_seconds=18, speed=1.03, fade_seconds=7)
            first = candidate('t', [(1, 18)], 20)
            second = candidate('t', [(1, 18)], 20, grid=5)
            for d in [first, second]:
                t = d['measured']['hit_frames']
                d.update(start_seconds=t[0] / 62.5, end_seconds=t[-1] / 62.5,
                         confident=d['windows'] >= 3)
            for arm, members in [('present', {'t'}), ('fold-0', {'x'})]:
                truth = mc.truth(out, [q], arm)
                (out / f'truth-{arm}.json').write_text(json.dumps(truth))
                rec = record('a', [first], [second]) if arm == 'present' else record('a', [])
                path = out / 'R' / arm
                (path / 'reports').mkdir(parents=True)
                evidence = path / 'evidence.jsonl'
                evidence.write_text(json.dumps(rec))
                item = dict(mix=truth['mixes'][0]['mix'], detections=rec['first'],
                            score={'plays': [{'level': 'possible'}]})
                report = path / 'reports' / f'external-mixes-truth-{arm}.json'
                report.write_text(json.dumps(dict(indexed_assets=1, mixes=[item])))
                calls = ms.read_arm(out, out / 'R', [q], arm, members, Counter())
                self.assertEqual(list(calls), ['a'])
                evidence.write_text(json.dumps(dict(rec, label='b')))
                with self.assertRaises((KeyError, ValueError)):
                    ms.read_arm(out, out / 'R', [q], arm, members, Counter())

    def test_nonmember_and_bad_replay_stop(self):
        d = candidate('x', [(0, 25)], 20)
        d['confident'] = True
        item = dict(detections=[d])
        for members in (set(), {'x'}):
            with self.assertRaises(ValueError):
                ms.validate_record(record('a', [d]), item, members, Counter())

    def test_both_intervals_required_for_both_populations(self):
        def cell():
            return dict(targets={'rescued': 40}, errors={'L': dict(other=0, omitted=0)},
                        bootstrap=dict(retention=dict(ci=[.91, .99]), difference=dict(ci=[-1, 1])))
        data = dict(all=cell(), both_long=cell())
        self.assertEqual(ms.robustness(data), 'robust')
        data['both_long']['targets']['rescued'] = 5
        data['both_long']['bootstrap']['retention']['ci'] = [1, 1]
        self.assertEqual(ms.robustness(data), 'unresolved')
        data['both_long']['targets']['rescued'] = 40
        self.assertEqual(ms.robustness(data), 'robust')
        for ci in (None, [.9, .99], [.88, .92]):
            data['both_long']['bootstrap']['retention']['ci'] = ci
            self.assertEqual(ms.robustness(data), 'unresolved')
        for ci in ([-4, -2.01], [3, 5]):
            data['all']['bootstrap']['difference']['ci'] = ci
            self.assertEqual(ms.robustness(data), 'failed')
        data = dict(all=cell(), both_long=cell())
        data['all']['errors']['L']['omitted'] = 1
        self.assertEqual(ms.robustness(data), 'failed')

    def test_bootstrap_clusters_targets_and_counts_empty_draws(self):
        def row(t, search, recount):
            return dict(target=t, context=t, any=ms.decide(False, search, recount, [], (0, 15), 'any'))
        rows = [row('a', True, True)] * 5 + [row('b', True, False)] * 5
        result = ms.bootstrap(rows, 'any', 200)
        self.assertEqual(result['retention']['ci'], [0, 1])
        self.assertEqual(result['difference']['ci'], [-100, 0])
        self.assertEqual(ms.sensitivity(rows, 'any')['retention'], [0, 1])
        rows = [row('a', False, True), row('b', False, False)]
        self.assertEqual(ms.bootstrap(rows, 'any', 200)['retention'], dict(empty=200, ci=None))
        self.assertIsNone(ms.ratio(0, 0))


if __name__ == '__main__':
    unittest.main()
