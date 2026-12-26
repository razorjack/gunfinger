"""Generated fixtures for the 1170 development screen."""
from array import array
from fractions import Fraction
import json
import os
from pathlib import Path
import random
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import spectral_study as study
import spectral_score as score


class Spectral(unittest.TestCase):
    def test_equal_density_uses_first_run_and_all_repeated_times(self):
        raw = [(i, 0) for i in [3, 3, 2]] + [(i, 3) for i in [10, 11, 12]]
        self.assertEqual(score.replay(raw, 0), ([3, 1], [2, 3]))
        self.assertEqual(score.replay([(312, 0), (313, 1), (315, 2)], 312.5), ([0, 0], []))

    def test_matching_locks_baseline_and_charges_extras(self):
        q = dict(file=0, copy=1, onset=10, ambiguous=False)
        calls = [[0, 10, 15], [1, 10, 24]]
        a = score.evaluate(calls, [[0, 15, 25]], q)
        self.assertEqual([a[k] for k in ('raw', 'clean', 'co', 'wrong', 'timing', 'unsafe')], [1, 0, 1, 2, 1, 1])
        self.assertEqual(score.evaluate([], calls[:1], dict(q, ambiguous=True))['unsafe'], 1)
        self.assertEqual(score.evaluate([], calls[1:], dict(q, file=None))['substitution'], 1)
        self.assertEqual(score.evaluate([], [], q)['blank'], 1)
        self.assertEqual(score.match([[0, 10, 14.5]], 0, 10), 0)

    def test_union_is_derived_from_both_searches(self):
        d = dict(hits=240, windows=3, asset='a', confident=True, start_seconds=6, end_seconds=18)
        q = dict(file=3, target='a', start_seconds=5)
        for saved in (([d], []), ([], [d]), ([d], [d])):
            self.assertTrue(score.historical_union(dict(q, saved=saved)))
        self.assertFalse(score.historical_union(dict(q, saved=([], []))))
        with self.assertRaises(ValueError):
            score.historical_union(dict(q, saved=([], [dict(d, asset='b')])))

    def test_merging_does_not_close_gaps(self):
        rows = [dict(file=0, B=True, span=s) for s in [(1, 3), (2, 4), (4, 6)]]
        self.assertEqual(score.events(rows, 'B'), [[0, 1, 4], [0, 4, 6]])

    def test_fixed_denominators_and_outer_ablation(self):
        probes = [[4*b, 1, 2, 3, True, b != 0] for b in range(5)]
        counts = [[1, 1, 0, 0]] + [[1]*4 for _ in range(4)] + [[0]*4 for _ in range(3)]
        d = dict(projection=dict(probes=probes, counts=counts), native=[70, 2], shift=[120, 1])
        self.assertEqual(score.scores(d), dict(T=Fraction(1, 24), strict=0, hits=120, joint=0, outer=0))

    def test_omissions(self):
        for arm in study.ARMS:
            files = [study.catalogue(arm, slot, 40) for slot in range(57)]
            self.assertEqual(len(set(files)), 57)
            self.assertEqual('t41.wav' in files, arm in ['source', 'both8', 'both10', 'both12', 'both15'])
            self.assertEqual(files[21].startswith('c41-'), arm not in ('source', 'absent'))

    def test_full_matrix_counts_zero_and_unsafe_maxima(self):
        def fixture(folder):
            for arm in study.ARMS:
                for i in range(240):
                    q = dict(query=str(i), arm=arm, block=i//4, file=0, copy=1,
                             ambiguous=arm.endswith('15'), onset=5, join='long', speed=100,
                             target=i//4, bed=i//4, donor=i//4, pos=0, reuse=0, bed_reuse=0,
                             placement={})
                    props = []
                    if arm == 'only8' and i == 0:
                        q['file'] = None
                        props.append(([1, 5, 20], 1, dict(T=Fraction(1, 4), strict=0, hits=80,
                                                           joint=0, outer=0)))
                    yield q, dict(L=[], B=[]), props, {}

        with tempfile.TemporaryDirectory() as tmp, patch.object(score, 'diagnostic', fixture):
            result = score.pilot(Path(tmp))
            study.write(Path(tmp) / 'result.json', result)
            self.assertEqual(result['cuts'], dict(T='1/4', strict='0', hits='80'))
            self.assertEqual(result['maxima']['source']['T'], '0')
            self.assertTrue(result['conditions']['exposed'])
            self.assertEqual(result['results']['only8']['T']['blank'], 240)
            self.assertFalse(result['passed'])

    def test_both_off_grid_copies_reproduce_every_sample(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'queries').mkdir()
            files = {k: root / f'{k}.wav' for k in ('a', 'b', 'c')}
            rng = random.Random(194)
            for path in files.values():
                samples = array('f')
                samples.extend(rng.uniform(-.5, .5) for _ in range(study.HZ * 40))
                study.save(path, samples)
            for i, speed in enumerate((97, 103)):
                rows = study.render((files, {'a': []}, ['b'], 'a', 'c', i, speed, 357, root))
                self.assertEqual(len(rows), 4)
                self.assertEqual(rows[0]['reuse'], 0)

    @unittest.skipUnless(os.environ.get('SPECTRAL_PROBE'), 'set SPECTRAL_PROBE')
    def test_search_projection_and_blind_replay(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            lib, queries = root / 'lib', root / 'queries'
            lib.mkdir()
            queries.mkdir()
            rng = random.Random(19411)
            audio = array('f', (rng.uniform(-.8, .8) for _ in range(35 * study.HZ)))
            study.save(lib / '000.wav', audio)
            silence = array('f', [0]) * len(audio)
            for i, width in enumerate((6, 8, 10, 15)):
                query = silence[:]
                a = 12 * study.HZ
                b = a + width * study.HZ
                query[a:b] = audio[a:b]
                study.save(queries / f'{i}.wav', query)
            cmd = [os.environ['SPECTRAL_PROBE'], lib, queries, 'pilot', '2']
            data = subprocess.check_output(cmd)
            study.write(root / 'truth.json', [{'file': 99, 'onset': 0}])
            self.assertEqual(data, subprocess.check_output(cmd))
            header, *results = map(json.loads, data.splitlines())
            self.assertEqual(len(results), 4)
            measured = []
            for item in results:
                for d in item['rows']:
                    score.check(d, header['files'][0][1])
                    if d['reason'] == 'probe':
                        measured.append(score.scores(d))
            self.assertTrue(measured)
