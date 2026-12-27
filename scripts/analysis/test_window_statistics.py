"""Synthetic checks of 1100. No recordings or earlier outputs needed."""

from collections import Counter
import itertools
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import reproduce_mixing as runner
import window_statistics as ws
from test_fixed_hit_replay import bank


class Statistics(unittest.TestCase):
    def test_convolution_with_negative_gains_and_repeated_blocks(self):
        blocks = [(-1, 2), (1, 3), (1, 3), (0, 0)]
        ratios = []
        for sample in itertools.product(blocks, repeat=4):
            a, d = map(sum, zip(*sample))
            if d:
                ratios.append(ws.Fraction(a, d))
        ratios.sort()
        self.assertEqual(ws.empirical(blocks), dict(empty=1/256, perfect=0,
                         interval=[str(ratios[6]), str(ratios[-7])]))

    def test_zero_blocks_and_perfect_mass(self):
        self.assertIsNone(ws.empirical([(0, 0), (1, 2)])['interval'])
        self.assertEqual(ws.empirical([(0, 0)] * 4), dict(empty=1, interval=None, perfect=None))
        law = ws.empirical([(1, 1)] * 2 + [(1, 2)])
        self.assertAlmostEqual(law['perfect'], 8 / 27)
        self.assertEqual(ws.sensitivity([(0, 0), (1, 2)]), dict(range=[.5, .5], undefined=1))

    def test_negative_changes_are_preserved(self):
        rows = [dict(target=t, counts=Counter(delta=d)) for t, d in [(1, -2), (1, 1), (2, 0)]]
        self.assertEqual([x['delta'] for x in ws.blocks(rows, 'target')], [-1, 0])
        self.assertEqual(ws.histogram([(0, 0)] * 2 + [(1, 1)]), [[0, 0, 2], [1, 1, 1]])

    def test_design_change_pairs_whole_targets(self):
        rows = [dict(target=t, counts=Counter(both=b, rescued=1, delta=b-1))
                for t, b in [(1, 1), (2, 0)]]
        change = ws.design_change(rows, list(reversed(rows)) * 2, 100)
        self.assertEqual(change['retention']['ci'], [0, 0])
        self.assertEqual(change['difference']['ci'], [0, 0])
        with self.assertRaisesRegex(ValueError, 'roster'):
            ws.design_change(rows, rows[:1])


class Witnesses(unittest.TestCase):
    def test_lost_ids_and_unrestricted_replacement(self):
        c = bank((0, 120, 0), (5, 3, 0), (10, 3, 4), (15, 120, 4), (6, 1, 4))
        for score in ('any', 'event'):
            stats = ws.witness([c], (0, 15), score)
            self.assertTrue(stats['frozen'])
            self.assertTrue(stats['lost'])
            for k in ('A', 'B'):
                self.assertFalse(stats['loss ' + k + ' includes survivors'])
                self.assertTrue(stats['loss ' + k + ' restores lost'])
            self.assertFalse(stats['identical'])
            self.assertFalse(stats['C'])

    def test_enough_hits_but_too_few_windows(self):
        c = bank((4, 2, 0), (5, 120, 0), (15, 120, 0))
        result = ws.witness([c], (4, 15), 'event')
        self.assertTrue(result['enough hits'])
        self.assertFalse(result['enough windows'])
        self.assertFalse(result['frozen'])

    def test_equal_frozen_set_with_repeated_coordinates(self):
        c = bank((4, 80, 0), (5, 80, 0), (15, 80, 0))
        result = ws.witness([c], (4, 15), 'event')
        self.assertTrue(all(result[k] for k in ('A', 'B', 'C', 'frozen', 'identical', 'original')))

    def test_reselection_is_not_a_frozen_pass(self):
        c = bank((3, 3, 0), (6, 60, 0), (11, 60, 0), (16, 60, 6), (21, 60, 6))
        stats = ws.witness([c], (0, 25), 'any')
        self.assertTrue(stats['B'])
        self.assertFalse(stats['frozen'])

    def test_candidates_cannot_be_substituted(self):
        self.assertEqual(ws.witness([], (0, 20), 'any'), Counter(unavailable=1))
        c = bank((0, 80, 0), (10, 80, 0), (20, 80, 0))
        with self.assertRaisesRegex(ValueError, 'multiple'):
            ws.witness([c, c], (0, 20), 'any')
        with self.assertRaisesRegex(ValueError, 'zero'):
            ws.witness([c], (0, 20), 'any')

    def test_raw_count_need_not_yield_two_window_credit(self):
        class Calls:
            target_first = {'t': [bank((5, 240, 0))]}

            def events(self, rule, threshold):
                return {}

        q = dict(target='t', start_seconds=0, end_seconds=15)
        self.assertEqual(ws.placement(Calls(), q, False, 'any'), (0, 0, 1))


class Offline(unittest.TestCase):
    def test_stops_on_bad_digest(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / 'data'
            p.write_bytes(b'changed')
            with self.assertRaisesRegex(ValueError, 'SHA-256'):
                runner.verify(p, runner.RESULT)

    def test_stops_before_build_on_space_or_existing_output(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(runner.subprocess, 'run') as run:
            with patch.object(runner, 'require_space', side_effect=OSError), self.assertRaises(OSError):
                runner.repeat(Path(tmp), Path(tmp) / 'out', 2)
            with patch.object(runner, 'require_space'), self.assertRaises(FileExistsError):
                runner.repeat(Path(tmp), Path(tmp), 2)
            run.assert_not_called()

    def test_offline_control_failure_prevents_extension(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(runner, 'require_space'):
            failure = subprocess.CalledProcessError(1, 'control')
            with patch.object(runner.subprocess, 'run', side_effect=failure) as run:
                with self.assertRaises(subprocess.CalledProcessError):
                    runner.repeat(Path(tmp), Path(tmp) / 'run', 2)
                run.assert_called_once()
                self.assertIn('--archives-dir', run.call_args.args[0])
                self.assertEqual(run.call_args.kwargs['env']['CARGO_NET_OFFLINE'], 'true')

    def test_wrong_version_stops_before_extension(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(runner, 'require_space'), \
                patch.object(runner.recipe, 'matching', return_value=runner.recipe.ORIGINAL), \
                patch.object(runner.subprocess, 'run') as run:
            with self.assertRaisesRegex(ValueError, 'matcher'):
                runner.repeat(Path(tmp), Path(tmp) / 'run', 2)
            run.assert_called_once()

    @patch.object(runner.recipe, 'matching', return_value=runner.recipe.CURRENT)
    def test_bad_batch_prevents_scoring(self, matching):
        with tempfile.TemporaryDirectory() as tmp, patch.object(runner, 'require_space'):
            with patch.object(runner.subprocess, 'run') as run, patch.object(runner, 'verify') as verify:
                verify.side_effect = [None, None, ValueError('bad design')]
                with self.assertRaisesRegex(ValueError, 'bad design'):
                    runner.repeat(Path(tmp), Path(tmp) / 'run', 2)
                self.assertEqual(run.call_count, 3)
                self.assertEqual(run.call_args.args[0][2].name, 'mixing_conditions.py')

    def test_bad_statistics_prevent_success(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(runner, 'require_space'), \
                patch.object(runner.recipe, 'matching', return_value=runner.recipe.CURRENT), \
                patch.object(runner.subprocess, 'run'), patch.object(ws, 'audit', return_value={}), \
                patch.object(runner, 'verify', side_effect=[None] * 6 + [ValueError('bad statistics')]) as verify:
            root = Path(tmp) / 'run'
            with self.assertRaisesRegex(ValueError, 'bad statistics'):
                runner.repeat(Path(tmp), root, 2)
            verify.assert_called_with(root / 'statistics.json', runner.PINS[runner.recipe.CURRENT][2])
