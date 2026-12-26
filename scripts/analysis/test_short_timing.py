"""Fabricated PCM, reports and fits for 1260. No calibration data."""

from array import array
from collections import Counter
from pathlib import Path
import unittest
from unittest.mock import patch

import short_fits as fits
import short_score as score
import short_timing as study
from shared_signals import HZ, wav
from test_period import fit


def measured(period, hits, origin=0):
    f = fit(period, origin, hits)
    f.end = 33*HZ
    f.chain = []
    # Give three qualifying windows a known number of hits on each grid.
    f.first = f.second = {period+i: set(range(i, hits, 3)) for i in range(3)}
    return f


def paired(a, b, early=True, late=False):
    x, y = [fits.File(1, 1, [f], [f]) for f in (a, b)]
    return fits.compare(x, y, True, early, late, 16000)


class ShortTiming(unittest.TestCase):
    def test_inventory(self):
        self.assertEqual(len(study.BATCHES), 10)
        keys = {(q['key'], p, d) for batch in study.BATCHES for q, p, d in batch}
        self.assertEqual(len(keys), 180)
        self.assertEqual(sum(p is None for k, p, d in keys), 60)
        for q in study.SHORT:
            for p in (0, 64):
                for d in (0, 1):
                    self.assertIn((q['key'], p, d), keys)

    def test_reference_offsets(self):
        for q in study.SHORT:
            if q['kind'] in ('before', 'after'):
                expected = [(64, 96, 64), (0, 32, 0)]
                if q['kind'] == 'after':
                    expected.reverse()
                self.assertEqual([study.residues(q, p) for p in (0, 64)], expected)

    def test_preserve_last_sample(self):
        q = study.SHORT[-1]
        samples = array('h', [0]) * (23*HZ)
        n = q['onset']
        samples[n] = -1
        samples[n+15*HZ-1] = 2
        for (_, p, d), raw in study.placements(wav(samples), q):
            self.assertEqual(study.digest(raw), score.placed_digest(wav(samples), p, d))
            self.assertNotEqual(study.digest(raw), score.placed_digest(wav(samples), 64-p, d))
            self.assertNotEqual(study.digest(raw), score.placed_digest(wav(samples), p, 1-d))
            start = 2*(n+p+d*80000)
            self.assertEqual(study.pcm(raw, 33), bytes(start) + b'\xff\xff' + bytes(239996)
                             + b'\x02\0' + bytes(288000-start))
        samples[-1] = 1
        with self.assertRaisesRegex(ValueError, 'padding'):
            list(study.placements(wav(samples), q))

    def test_swap(self):
        c = score.transition(set('ab'), set('ac'), 'before')
        self.assertEqual((c['added'], c['dropped'], c['swap'], c['changed']), (1, 1, 1, 1))
        self.assertEqual((c['new'], c['cleared'], c['loss'], c['gain']), (0, 0, 0, 0))
        self.assertEqual(c['sets/ab/ac'], 1)

    def test_source_replaced_by_copies(self):
        c = score.transition({'a'}, set('bc'), 'after')
        self.assertEqual((c['loss'], c['mixed'], c['new'], c['added']), (1, 1, 1, 2))
        self.assertFalse(c['new_blank'])
        self.assertTrue(score.transition({'a'}, set(), 'before')['new_blank'])
        self.assertTrue(score.transition(set(), {'b'}, 'after')['filled'])

    def test_compatible_transitions(self):
        c = score.transition({'a'}, set('bc'), 'identical')
        self.assertEqual((c['early/compatible'], c['late/compatible']), (1, 2))
        self.assertEqual((c['compatible_added'], c['compatible_dropped']), (2, 1))
        self.assertEqual(c['sets/a/bc'], 1)
        self.assertFalse({'loss', 'added', 'early/source', 'late/affected'} & c.keys())

    def test_compatible_and_unrelated(self):
        files = {'b': [dict(confidence='confident')]}
        self.assertEqual(score.names(files, 'identical'), {'b'})
        for kind in ('private', 'negative'):
            with self.assertRaisesRegex(ValueError, 'unrelated'):
                score.names(files, kind)

    def test_shortfall_per_passing_grid(self):
        a, b = measured(0, 240), measured(1, 239)
        b.second = {0: set(range(240))}
        self.assertEqual(fits.shortfall(b, a, False), 'hits')
        self.assertEqual(fits.shortfall(b, a, True), 'hits+windows')
        b.second = {}
        self.assertEqual(fits.shortfall(b, a, True), 'both+hits')

    def test_phase_and_winner_recovery(self):
        a, b = measured(0, 240), measured(1, 239, 7)
        a.control, b.control = measured(0, 240), measured(1, 240)
        self.assertTrue(paired(a, b)['changed_restored'])
        b.control.codes[0] = (5, 6, 7, 8)
        self.assertFalse(paired(a, b)['changed_restored'])
        b.control = measured(1, 240)
        b.control.first[1], b.control.first[2] = b.control.first[2], b.control.first[1]
        # All entries in this fixture coincide. Give one a distinct hash.
        for f in (a, a.control, b.control):
            f.codes[0] = (9, 8, 7, 6)
        self.assertFalse(paired(a, b)['changed_restored'])

    def test_changed_fit_or_short_margin(self):
        a, b = measured(0, 240), measured(1, 239, 7)
        a.control, b.control = measured(0, 240), measured(1, 240)
        b.reference += .001
        self.assertFalse(paired(a, b)['changed_restored'])
        b.reference = a.reference
        b.end = 27*HZ
        self.assertFalse(paired(a, b)['changed_restored'])

    def test_absence_suppression_and_floor(self):
        a, b = measured(0, 240), measured(1, 239, 7)
        a.control, b.control = measured(0, 240), measured(1, 240)
        left = fits.File(1, 1, [a], [a])
        for stage, right in [('no_chain', fits.File()), ('first_suppression', fits.File(1)),
                             ('below_refinement', fits.File(1, 1)),
                             ('suppressed', fits.File(1, 1, [b], suppressed=1)),
                             ('below_floor', fits.File(1, 1, [b], weak=1))]:
            c = fits.compare(left, right, True, True, False, 16000)
            self.assertTrue(c['changed/reported/' + stage])
            self.assertFalse(c['changed_restored'])
            self.assertFalse(c['loss/hits'])
            if right.fits:
                self.assertTrue(c[f'local/changed/reported/{stage}/loss/hits'])
        left.reported.clear()
        left.suppressed = 1
        c = fits.compare(left, right, True, False, False, 16000)
        self.assertTrue(c['local_only'])
        self.assertTrue(c['local/unchanged/suppressed/below_floor/loss/hits'])
        self.assertFalse(c['changed'])

    def test_duration_cap(self):
        chain = [fits.trace.Line('x', 1, 'Turntable', 1, 0, 11, 626, 1600)]
        args = [128, 33*HZ, 1, 626, 626, 0, 'Turntable', 128]
        events = [('@points', [128, 0, 0, 0, 0]), ('@measured', [])]
        stream = [('@fit', args)] + events + [('@control', args[:2])] + events
        self.assertEqual(fits.measure(iter(stream), chain, False, 33).end, 33*HZ)
        with self.assertRaisesRegex(ValueError, 'margins'):
            fits.measure(iter(stream), chain, False, 32)

    def test_first_grid_and_historical_check(self):
        q = study.SHORT[0]
        meta = dict(names=[f'{i}.wav' for i in range(4)], revision='r',
                    stats=dict(assets=4, audio_seconds=336, index=dict(postings=1)))
        saved = {'present': meta['stats'], ('present', 'default', q['key']): {},
                 ('present', 'shifted', q['key']): {}}
        hashes = {'1.json': '', '1-default/00.json': '', '1-shifted/00.json': ''}
        def replay():
            return list(score.reports(Path('/unused'), hashes, [(q, None, None)], saved, {}))
        with (patch.object(score, 'ARMS', {'present': 'abcd'}),
              patch.object(score, 'checked', return_value=meta),
              patch.object(score.length, 'decode', return_value={})):
            self.assertEqual(len(replay()), 2)
            saved['present', 'default', q['key']] = {'a': []}
            with self.assertRaisesRegex(ValueError, '1150 segment'):
                replay()

    def test_family_counts(self):
        counts = {}
        for arm in study.ARMS:
            for rule in study.RULES:
                for phase in study.PHASES:
                    key = f'partial/{arm}/{rule}/{phase}/all'
                    counts[key] = Counter(n=12, added=3, dropped=1)
                    counts[key+'/b'] = Counter(changed=4)
        counts['partial/present/shifted/aligned/0'] = Counter(loss=1)
        result = score.summarize([({}, counts)]*24)
        self.assertEqual(result['tables']['partial/present/default/0/all']['added_families'], 24)
        self.assertEqual(result['tests'], dict(source_change=False, origin=False, alignment=True))
