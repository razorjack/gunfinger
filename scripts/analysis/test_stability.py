"""Synthetic checks for experiment 1090. Integration needs the two local binaries."""

from array import array
import math
import os
from pathlib import Path
import random
import tempfile
import unittest

import stability as study
import stability_score as score


def row(hits, windows=3, later=(0, 0), file='x.mp3'):
    first = hits >= 240 and windows >= 3
    return {'found': [dict(file=file, hits=hits, windows=windows, later=later,
                           default=first, shifted=first or later[0] >= 240 and later[1] >= 3,
                           speed=1, mode='Turntable')]}


class Stability(unittest.TestCase):
    def test_require_the_hits_and_windows_on_one_grid(self):
        for h, w, later, status in [(240, 2, (239, 3), 'windows'), (239, 3, (239, 3), 'hits'),
                                    (239, 2, (240, 3), 'pass'), (240, 3, (0, 0), 'pass')]:
            found = row(h, w, later)
            score.validate(found, {'x.mp3'})
            self.assertEqual(score.cause(found, 'x', 'shifted'), status)
        self.assertEqual(score.cause({'found': []}, 'x', 'shifted'), 'no_fit')

    def test_select_the_deciding_count_and_break_ties_by_name(self):
        high = row(240)
        high['found'].extend(row(400)['found'])
        cases = {'a': high, 'b': row(240, 2), 'd': row(210), 'c': row(270)}
        self.assertEqual(score.choose(cases, 'x', 'default'), 'c')
        self.assertIsNone(score.choose({'a': row(209), 'b': row(271)}, 'x', 'shifted'))

    def test_shifted_rescue_and_wrong_replacement(self):
        first, second = row(239, 3, (240, 3)), row(600, file='other.mp3')
        r = score.pair(first, second, 'x', 'shifted', False)
        self.assertTrue(r['replacement'] and r['lost'] and r['wrong_added'])
        self.assertFalse(score.pair(first, second, 'x', 'default', False)['lost'])
        self.assertEqual(score.pair(first, second, 'x', 'default', True)['wrong_after'], 1)

    def test_files_are_separate_from_recordings(self):
        before, after = row(240), row(240)
        after['found'] += row(240, file='x.1.mp3')['found']
        r = score.pair(before, after, 'x', 'default', False)
        self.assertTrue(r['copies_only'])
        self.assertFalse(r['flip'] or r['wrong_after'])
        r = score.pair(before, after, 'x', 'default', True)
        self.assertEqual((r['wrong_after'], r['wrong_files']), (1, 2))

    def test_paired_difference_and_redraw(self):
        rows = [('x', row(241), row(239, 3, (240, 3))), ('x2', row(0), row(0))]
        r = score.compare(rows, False)
        self.assertEqual(r['flip_difference_pp'][0], -50)
        self.assertEqual(r['default']['net_pp'][0], -50)
        self.assertEqual(score.regression(rows, 'default')['above']['median'], -2)

    def test_recomputed_mask_against_fixed_on_the_same_files(self):
        items = {'x': 'q', 'y': 'p'}
        results = {}
        for arm in ('base', *score.ARMS):
            results['present', arm] = {'q': row(240 if arm == 'add' else 239),
                                       'p': row(240 if arm == 'add_fixed' else 239, file='y.mp3')}
            results['absent', arm] = {'q': {'found': []}, 'p': {'found': []}}
        data = score.summary({'long': items}, results)['long']
        self.assertEqual(data['present']['add']['default']['flip'], 1)
        self.assertEqual(data['present']['add_fixed']['default']['flip'], 1)
        self.assertEqual(data['present_mask']['add']['default']['flip'], 2)
        self.assertEqual(data['eligibility']['shifted']['below'], 2)

    def test_corruption(self):
        wrong = row(240)
        wrong['found'][0]['default'] = False
        with self.assertRaises(ValueError):
            score.validate(wrong, {'x.mp3'})
        with self.assertRaises(ValueError):
            score.validate(row(42), {'y.mp3'})

    def test_membership(self):
        targets = {f'r{i:03}': i % 5 for i in range(117)}
        libs = study.libraries(targets)
        self.assertEqual([len(libs[k]) for k in ('remove', 'base', 'add', 'copies')],
                         [117, 129, 141, 207])
        for lib in libs.values():
            self.assertTrue(set(targets) <= set(map(score.recording, lib)))
            self.assertEqual(len(lib), len(set(lib)))

    @unittest.skipUnless(os.getenv('STABILITY_HELPER'), 'set STABILITY_HELPER and STABILITY_CLI')
    def test_release_search(self):
        helper = Path(os.environ['STABILITY_HELPER'])
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'queries').mkdir()
            (root / 'library').mkdir()
            (root / 'empty.toml').touch()
            for i in range(2):
                rng = random.Random(i)
                samples = array('f')
                for _ in range(260):
                    tones = [rng.randrange(100, 3700) for _ in range(5)]
                    samples.extend(.1 * sum(math.sin(2 * math.pi * t * f / 8000) for f in tones)
                                   for t in range(800))
                path = root / 'library' / f'r{i:03}.mp3'
                study.audio(study.plays.le_bytes(samples),
                            ['-f', 'f32le', '-ar', '8000', '-ac', '1', '-i', '-',
                             '-c:a', 'libmp3lame', '-b:a', '32k', str(path)])
            original = root / 'library/r000.mp3'
            study.shutil.copyfile(original, root / 'library/r000.1.mp3')
            study.run([os.environ['STABILITY_CLI'], '--config', root / 'empty.toml', 'index',
                       root / 'library', '--peaks-dir', root / 'peaks', '--jobs', '1'], cwd=root)
            digest = study.plays.sha256(study.plays.le_bytes(study.plays.decode(original)))
            job = (root, 'r000', original, 0, digest)
            hashes = study.render((*job, None))
            name = 'r000-long-00'
            hashes.update(study.render((*job, {name})))
            score.dump(root / 'base.json', ['r000.mp3', 'r001.mp3'])
            score.dump(root / 'copies.json', ['r000.mp3', 'r001.mp3', 'r000.1.mp3'])
            score.dump(root / 'remove.json', ['r001.mp3'])
            def check(arm):
                return study.search(root, helper, 1, root, arm, [name], hashes, True)
            base, found = check('base')
            self.assertEqual(score.names(found[name], 'default'), {'r000.mp3'})
            self.assertEqual(score.names(check('copies_fixed')[1][name], 'shifted'),
                             {'r000.mp3', 'r000.1.mp3'})
            self.assertFalse(score.names(check('remove')[1][name], 'shifted'))
            more = check('more')[0]
            self.assertEqual(more['moved'], more['skipped'] - base['skipped'])
            for arm in study.VARIANTS:
                check(arm)
            self.assertEqual(check('base'), (base, found))
            (root / 'base.jsonl').write_text('{}\n')
            with self.assertRaises((KeyError, ValueError)):
                check('base')
            hashes[name] = 'corrupt'
            with self.assertRaisesRegex(ValueError, 'query changed'):
                check('less')
