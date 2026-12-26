"""Synthetic checks of 1110. Set BLEND_PROBE for the release integration test."""

from array import array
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
import blend_diagnosis as bd
import blend_tables as bt
from blend_diagnosis import mc


class Diagnosis(unittest.TestCase):
    def test_components_and_dominance(self):
        with patch.object(mc, 'HZ', 4), patch.object(mc, 'FLANK', 20):
            play = array('f', [1]) * 60
            bed = array('f', [-1]) * 100
            target, other = bd.components(play, bed, 28, .5, .5)
            self.assertEqual(len(target), 100)
            self.assertEqual(target[20], 0)
            self.assertEqual(target[48:52], array('f', [.5]) * 4)
            self.assertEqual(other[48:52], array('f', [0]) * 4)
            self.assertEqual(target[34], .25)
            self.assertAlmostEqual(target[79], .5 / 28)
            self.assertEqual(bd.dominant_seconds(target, other), 7.75)
            _, zero = bd.components(play, bed, 0, .5, .5)
            self.assertEqual(zero[20:80], array('f', [0]) * 60)

    def test_reconstruct_both_phases(self):
        files = {'target': 1, 'a': 2, 'b': 3}
        design = dict(targets=['target'], surroundings=['a', 'b'], fold_of={'target': 0})
        plan = (0, 7, 0, mc.SPEEDS)
        with tempfile.TemporaryDirectory() as tmp, patch.object(mc, 'HZ', 8), patch.object(mc, 'FLANK', 40), \
                patch.object(mc, 'decode', lambda p, s: array('f', [p * s / 1000]) * 400):
            root = Path(tmp)
            (root / 'queries').mkdir()
            rows = mc.render((root, design, files, plan))
            probes = bd.render((files, root, ['target'], plan, rows, root))
            by = {q['name']: q for q in probes}
            self.assertEqual(len(by), 100)
            self.assertEqual(sum(p['deep'] for p in probes), 32)
            for q in rows:
                probe = by[q['name']]
                self.assertEqual(probe['sha256'], q['sha256'])
                if bd.heavy(q):
                    mix, outside, ramp = [Path(p['path']).read_bytes()[58:] for p in
                                          (probe, by[probe['flank']], by[probe['ramp']])]
                    a = q['start_sample'] * 4
                    b = a + 15 * 8 * 4
                    self.assertEqual(outside, mix[:a] + ramp[a:b] + mix[b:])
                    tapered = Path(by[probe['taper']]['path']).read_bytes()[58:]
                    self.assertEqual(tapered[a:b], ramp[a:b])
                    self.assertEqual(tapered[a-4:a] + tapered[b:b+4], bytes(8))
            rows[0]['sha256'] = 'bad'
            with self.assertRaisesRegex(ValueError, 'reconstruction'):
                bd.render((files, root, ['target'], plan, rows, root))

    def test_geometry_excludes_right_edge(self):
        self.assertEqual(bt.opportunity(5, 20), [False, False])
        self.assertEqual(bt.opportunity(5.001, 20.001), [True, False])
        self.assertEqual(bt.opportunity(10.01, 25.01), [False, True])

    def test_windows_and_hits_must_coincide(self):
        self.assertFalse(any(map(bt.passes, [(240, 2), (239, 3)])))
        frames = [k * bt.FPS for k in (3, 10, 14)] * 80
        self.assertTrue(bt.any_phase(frames, [0] * 240))
        self.assertFalse(bt.any_phase(frames[:-1], [0] * 239))
        self.assertFalse(bt.any_phase([0, 625] * 120, [0] * 240))
        info = dict(hits=list(zip(frames, [0] * 240)), scanned=200, other_bound=1)
        result = bt.oracle(info, True)
        self.assertTrue(result['any_phase'])
        self.assertFalse(result['ok'])

    def test_no_pooling_and_other_file(self):
        d = dict(asset='x', hits=120, windows=3, start_seconds=1, end_seconds=15, shift=[230,2])
        trace = [dict(found=[d, dict(d, asset='y', shift=[240,3])]), dict(found=[d])]
        result = bt.outcome(trace, dict(target='x', start_seconds=3, end_seconds=18))
        self.assertEqual(result['wrong'], 1)
        self.assertFalse(result['union'])
        d['shift'] = [240, 3]
        result = bt.outcome(trace, dict(target='x', start_seconds=3, end_seconds=18))
        self.assertTrue(result['shifted'])
        self.assertFalse(result['search'])

    def test_unknown_and_short_chain(self):
        q = dict(target='x', baseline=dict(neither=True), saved=[[], []])
        grid = dict(found=[], lines=0, aligned_windows=0)
        row = dict(initial=[grid,grid], base=[grid,grid])
        self.assertEqual(bt.stage(q,row)['stop'], 'line')
        row['initial'] = [dict(grid, lines=2, found=[dict(asset='x', hits=9)]), grid]
        self.assertEqual(bt.stage(q,row)['stop'], 'attempted')

    def test_incompatible_fit_cannot_supply_counts(self):
        q = dict(target='x', baseline=dict(neither=True), saved=[[], []], start_seconds=1, end_seconds=16)
        d = dict(asset='x', start_seconds=2, end_seconds=15, error=0, fitted=True,
                 aligned_lines=2, speed=1, hits=80, windows=2, shift=[90, 2])
        q['speed'] = 1
        grid = dict(found=[d, dict(d, error=100, hits=300, windows=3)], lines=2, aligned_windows=2)
        row = dict(initial=[grid,grid], base=[grid,grid])
        stage = bt.stage(q, row)
        self.assertEqual(stage['stop'], 'both_short')
        self.assertTrue(stage['flags']['target_numeric'])
        self.assertFalse(stage['flags']['numeric'])

    def test_bootstrap_keeps_pairs(self):
        rows = [dict(target=t, value=s) for t in range(10) for s in (-1, 1)]
        self.assertEqual(bt.paired(rows, dict(diff=lambda q: q['value']), 100)['diff']['ci'], [0,0])

    @unittest.skipUnless(os.environ.get('BLEND_PROBE'), 'set BLEND_PROBE')
    def test_release_trace(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            library = root / 'library'
            library.mkdir()
            rng = random.Random(18802)
            for file in ('x.wav', 'y.wav'):
                samples = array('f', (rng.uniform(-.7,.7) for _ in range(30 * mc.HZ)))
                (library / file).write_bytes(mc.gp.wav_bytes(samples))
            q = dict(name='fixture', target='y.wav', speed=1, seconds=30, deep=True,
                     start_seconds=0, end_seconds=30, reference_start_seconds=0,
                     path=str(library / 'y.wav'), mixture=True)
            plan = [q]
            for speed in (97, 103):
                audio = mc.decode(library / 'y.wav', speed)
                start = 2 * mc.HZ + 173
                reference = 20 * 97 * 103
                offset = reference * 100 // speed
                full = array('f', [0]) * (30 * mc.HZ)
                n = 20 * mc.HZ
                full[start:start + n] = audio[offset:offset + n]
                path = root / f'{speed}.wav'
                path.write_bytes(mc.gp.wav_bytes(full))
                item = dict(q, speed=speed / 100, reference_start_seconds=reference / mc.HZ,
                            path=str(path), start_seconds=start / mc.HZ,
                            end_seconds=(start + n) / mc.HZ, deep=False)
                plan.extend([item, dict(item, reference_start_seconds=0)])
            bd.write(root / 'plan', plan)
            bd.write(root / 'folds', {'x.wav':0, 'y.wav':1})
            output = subprocess.check_output([os.environ['BLEND_PROBE'], library,
                                              root / 'folds', root / 'plan', '1'])
            row, slow, slow_wrong, fast, fast_wrong = map(json.loads, output.splitlines())
            for aligned, shifted in ((slow, slow_wrong), (fast, fast_wrong)):
                self.assertGreater(bt.oracle(aligned['oracle'])['tight'], 240)
                self.assertLess(bt.oracle(shifted['oracle'])['raw'], 40)
            self.assertEqual(row['survival']['exact'], row['survival']['pairs'])
            self.assertTrue(bt.oracle(row['oracle'])['ok'])
            self.assertEqual(row['near'], [row['oracle']])
            self.assertEqual(row['base'], row['added'])
            self.assertTrue(bt.outcome(row['base'], q)['search'])
            self.assertFalse(bt.outcome(row['added_held'], q)['union'])


if __name__ == '__main__':
    unittest.main()
