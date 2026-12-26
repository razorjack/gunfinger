"""1140. Synthetic fixtures only. Set GAIN_PROBE for the release search."""
from array import array
from collections import Counter
import json
import os
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_gain
import gain_score as gs
from gain_score import rg
from refinement_gain import mc


def detection(asset, hits=240, windows=3, start=6, end=20, shift=None):
    passes = hits >= 240 and windows >= 3
    return dict(asset=asset, hits=hits, windows=windows, start_seconds=start, end_seconds=end,
                key_locked=False, speed=1, fitted=True, confident=passes, shift=shift,
                either=passes or bool(shift and shift[0] >= 240 and shift[1] >= 3))


class Gain(unittest.TestCase):
    def test_within_draw_leaves_self_out_and_counts_union(self):
        def draw(name, start):
            return dict(context=name, context_sample=start)
        draws = {0: draw('x', 0), 1: draw('x', 0), 2: draw('x', rg.WIDTH // 2), 3: draw('y', 0)}
        self.assertEqual(gs.within_draw(draws), dict(n=4, mean=.625, median=.75, full=2, none=1))

    def test_schedule_balance(self):
        plan = list(rg.schedule())
        self.assertEqual(Counter(speed for _, _, speed in plan), {97: 39, 100: 39, 103: 39})
        self.assertEqual(sorted(p * 117 // mc.FLANK for _, p, _ in plan), list(range(117)))
        self.assertEqual(plan, list(rg.schedule()))

    def test_reuse_uses_union_and_generated_rate(self):
        self.assertEqual(rg.reuse(2, 10, [(0, 5), (1, 6), (9, 20)]), 7)
        for speed in mc.SPEEDS:
            a = rg.fresh_start(random.Random(5), 50 * rg.HZ, speed, [(0, 27 * rg.HZ)])
            self.assertEqual(a[1], 0)
            self.assertGreaterEqual(a[0] * speed / 100, 27 * rg.HZ)
            b = rg.fresh_start(random.Random(5), 50 * rg.HZ, speed, [(0, 80 * rg.HZ)])
            self.assertAlmostEqual(b[1], 1)

    def test_generation_excludes_previous_context_and_retains_pairs(self):
        names = ['a', 'b', 'c']
        files = dict(t=1, a=2, b=3, c=4)
        design = dict(targets=['t'], surroundings=names)
        with tempfile.TemporaryDirectory() as tmp, patch.multiple(rg, HZ=16, LENGTH=240, WIDTH=400), \
                patch.multiple(mc, HZ=16, FLANK=80, decode=lambda p, s: array('f', [p / 10]) * 800):
            args = files, design, dict(t=[(8, 320)]), dict(t={'a'}), Path(tmp), (0, 17, 103)
            rows = rg.render(args)
            rg.check_block(rows)
            self.assertEqual({r['context'] for r in rows}, {'b', 'c'})
            self.assertEqual(len({r['offset'] for r in rows}), 1)
            self.assertEqual({r['join'] for r in rows}, set(rg.JOINS))
            for slot in (0, 1):
                group = {r['join']: r for r in rows if r['slot'] == slot and not r['half']}
                self.assertAlmostEqual(group['loud']['context_gain'] / group['long']['context_gain'], 10**.3)
                self.assertEqual(len({r['target_gain'] for r in group.values()}), 1)
                ramp = Path(group['ramp']['path']).read_bytes()[58:]
                self.assertEqual(ramp[:4 * 98], bytes(4 * 98))
                self.assertNotEqual(ramp[4 * 98:4 * 99], bytes(4))
            rows[0]['sha256'] = 'bad'
            with self.assertRaisesRegex(ValueError, 'render changed'):
                rg.check_block(rows)

    def test_no_pooling_and_no_recount_as_native_credit(self):
        q = dict(target='t', start_seconds=5, end_seconds=20)
        first = [detection('t', 120, shift=[241, 3]), detection('x', 500, 2)]
        second = [detection('t', 120), detection('x', 239)]
        result = gs.scores(q, [dict(base=first), dict(base=second)], 'base', False)
        self.assertTrue(result['shifted'])
        self.assertFalse(result['credit'])
        self.assertEqual(result['native_max'], 239)
        self.assertEqual(result['max_any'], 500)
        self.assertEqual(result['native_wrong'], set())
        second.extend([detection('t', start=20, end=33), detection('x'), detection('x')])
        result = gs.scores(q, [dict(base=first), dict(base=second)], 'base', False)
        self.assertFalse(result['credit'])
        self.assertEqual(result['native_wrong'], {'x'})
        with self.assertRaisesRegex(ValueError, 'omission'):
            gs.scores(q, [dict(base=first), dict(base=second)], 'base', True)

    def test_paired_resampling_and_changes(self):
        rows = [dict(target=t, base=dict(credit=b), gain=dict(credit=not b), endpoints=[0, 1, 4, 6])
                for t in range(10) for b in (True, False)]
        self.assertEqual(gs.cells(rows, 'credit'), [0, 10, 10, 0])
        self.assertEqual(gs.paired(rows, 100), [[0, 0], [3, 3]])

    def test_cut_and_new_negative_veto_and_strict_lower_limit(self):
        scores = {k: dict(credit=[0, 0, 1, 0], endpoints=[0, 0, 10, 0], intervals=[[0, 1]],
                          **{arm: {g: dict(new=0) for g in ('first', 'second', 'native', 'shifted')}
                             for arm in gs.ARMS}) for k in ('mixed', *rg.JOINS)}
        self.assertIn('unresolved', gs.decision(scores))
        scores['mixed']['intervals'] = [[0.001, 1]]
        self.assertIn('positive', gs.decision(scores))
        scores['cut']['credit'][1] = 2
        self.assertIn('lower cut', gs.decision(scores))
        scores['ramp']['held']['second']['new'] = 1
        self.assertIn('wrong', gs.decision(scores))

    def test_instrument_only_once(self):
        with self.assertRaisesRegex(ValueError, 'not unique'):
            build_gain.once('aa', 'a', 'b')

    @unittest.skipUnless(os.environ.get('GAIN_PROBE'), 'set GAIN_PROBE')
    def test_native_replay_crop_and_omitted_duplicate(self):
        rng = random.Random(19107)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            lib = root / 'library'
            lib.mkdir()
            audio = array('f', (rng.uniform(-1, 1) for _ in range(35 * rg.HZ)))
            for name in ('target.wav', 'copy.wav'):
                (lib / name).write_bytes(mc.gp.wav_bytes(audio))
            folds = {'target.wav': 0, 'copy.wav': 1}
            rg.write(root / 'folds', folds)
            start = 13 * rg.HZ + 129
            query = array('f', [0]) * len(audio)
            query[start:start + rg.LENGTH] = audio[start:start + rg.LENGTH]
            path = root / 'clip.wav'
            path.write_bytes(mc.gp.wav_bytes(query))
            q = dict(name='fixture', target='target.wav', path=str(path), speed=1,
                     reference_start_seconds=start / rg.HZ, start_seconds=start / rg.HZ,
                     end_seconds=start / rg.HZ + 15, context='silence', join='cut')
            rg.write(root / 'plan', [q, dict(q, reference_start_seconds=0)])
            cmd = [os.environ['GAIN_PROBE'], lib, root / 'folds', root / 'plan', '1']
            a, b = map(json.loads, subprocess.check_output(cmd + ['paired']).splitlines())
            check, _ = map(json.loads, subprocess.check_output(cmd + ['control']).splitlines())
            for arm in gs.ARMS:
                for g, wrong, native in zip(a[arm], b[arm], check[arm], strict=True):
                    self.assertEqual(g['base'], native['base'])
                    for key in ('base', 'gain'):
                        self.assertEqual(g[key], wrong[key])
            row = gs.read_row(q, a, folds)
            self.assertGreater(row['peaks'][3], gs.read_row(q, b, folds)['peaks'][3])
            self.assertTrue(any(f['begin'] > 0 for g in a['present'] for f in g['fits']))
            self.assertGreater(row['maximum'], 1)
            self.assertTrue(row['base']['credit'])
            self.assertEqual(row['held_base']['native_wrong'], {'copy.wav'})


if __name__ == '__main__':
    unittest.main()
