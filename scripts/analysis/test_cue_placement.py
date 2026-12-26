"""1210. Isolated checks with arrays and fabricated evidence only."""

from array import array
from copy import deepcopy
from itertools import product
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import cue_placement as study
import cue_placement_score as score
from shared_signals import HZ, digest
from test_shared_length import row, segment


class Placement(unittest.TestCase):
    def test_padding_and_waveform(self):
        clip = array('h', range(24000))*8
        for phase in study.PHASES:
            length, hop = phase
            raw = study.place(clip, phase)
            self.assertEqual(len(raw), 44 + 2*HZ*length)
            start = hop * 128
            self.assertEqual(raw[44:], bytes(2*start) + study.synth.wav(clip)[44:]
                             + bytes(2*(length*HZ - start - len(clip))))
        with self.assertRaises(ValueError):
            study.place(clip[:-1], (32, 125))
        with self.assertRaises(ValueError):
            study.place(clip, (32, 562))

    def test_population(self):
        self.assertEqual(study.SEEDS, range(192000, 192024))
        self.assertEqual(len(set(study.PHASES)), 14)
        for side in study.SIDES:
            cases = [q for i in range(len(study.GROUPS)) for q in study.queries(side, i)]
            self.assertEqual(len(cases), 126)
            self.assertEqual(set(cases), set(product((side, 'private', 'negative'),
                                                     ('cut', 'fade', 'blend'), study.PHASES)))
            for seed in study.SEEDS:
                key = study.old_key(seed, side)
                self.assertEqual(key, f"{seed}/{'1' if side == 'before' else '5'}")

    def test_strict_boundaries(self):
        for side, phase in product(study.SIDES, study.PHASES):
            a = phase[1]*128 + (96000 if side == 'before' else 0)
            expected = tuple(sum(a < t < a + 96000 for t in range(s, 36*HZ, 80000))
                             for s in (0, 40000))
            self.assertEqual(score.opportunity(side, phase), expected)
        self.assertEqual(score.opportunity('before', (36, 375)), (1, 1))  # [18,30)
        for a, b in ((125, 250), (187, 188)):
            self.assertEqual(score.opportunity('before', (36, a)), (1, 2))
            self.assertEqual(score.opportunity('after', (36, a)), (1, 1))
            self.assertEqual(score.opportunity('before', (36, b)), (1, 1))
            self.assertEqual(score.opportunity('after', (36, b)), (1, 2))
        self.assertEqual(score.opportunity('before', (36, 437)), (2, 1))
        self.assertEqual(score.opportunity('after', (36, 562)), (2, 1))


class Protection(unittest.TestCase):
    def test_paths(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(
                study.subprocess, 'check_output', return_value=tmp + '/.git'):
            root = Path(tmp) / 'work/s198'
            root.mkdir(parents=True)
            run = root / 'run'
            self.assertEqual(study.scope(run), root.parent)
            with self.assertRaises(ValueError):
                study.scope(root.parent / 'run')
            with self.assertRaises(ValueError):
                study.scope(run, output=root.parent / 'test.json')
            with self.assertRaises(ValueError):
                study.scope(run, output=root / 'REGISTERED')
            run.symlink_to(root)
            with self.assertRaises(ValueError):
                study.scope(run)

    def test_changed_and_missing(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root / 'record'
            path.write_bytes(b'{}')
            pin = digest(b'{}')
            self.assertEqual(study.checked(path, pin), {})
            path.write_bytes(b'[]')
            with self.assertRaises(ValueError):
                study.checked(path, pin)
            path.unlink()
            with self.assertRaises(ValueError):
                study.checked(path, pin)

    def test_replay_checks_segments_before_counting(self):
        prior = row('ab')
        current = deepcopy(prior)
        current['files']['b'][0]['hits'] += 1
        with patch.object(score, 'historical', return_value={('before', 'cut', (32, 125)): prior}), \
             patch.object(score, 'catalogue', return_value='rev'), \
             patch.object(score, 'read_pair', return_value=current):
            with self.assertRaisesRegex(ValueError, 'historical files'):
                next(score.block(None, Path('/synthetic'), {'192000/0/0': {}},
                                 {}, 192000, 'before', 'present', {}))


class Pairs(unittest.TestCase):
    def test_complete_join(self):
        keys = [(s, side, kind, join, phase, arm)
                for s, side, join, phase, arm in product(
                    study.SEEDS, study.SIDES, study.synth.JOINS, study.PHASES, study.ARMS)
                for kind in (side, 'private', 'negative')]
        records = [(k, {}) for k in keys]
        self.assertEqual(len(score.index_rows(records)), 12096)
        for bad in (records[1:], records + records[:1], records + [('extra', {})]):
            with self.assertRaises(ValueError):
                score.index_rows(bad)

    def test_opposing_changes_across_joins(self):
        rows = {}
        for join, left, right in [('cut', 'ab', 'a'), ('fade', 'a', 'ac'), ('blend', 'ab', 'ac')]:
            for phase, roles in zip(score.CONTRASTS['primary'], (left, right)):
                r = row(roles)
                r['original'] = r['files']
                r['groups'] = {'default': [], 'shifted': []}
                rows[192000, 'before', 'before', join, phase, 'present'] = r
        result = score.summarize(rows)
        delta = result['present/before/all/primary/shifted']
        self.assertEqual([delta[k] for k in ('affected_loss', 'affected_gain', 'swap',
                                             'add', 'drop', 'drop_families')], [1, 1, 1, 2, 2, 1])
        self.assertEqual(result['present/before/fade/primary/shifted']['add_c'], 1)
        self.assertEqual(result['present/before/all/primary/joint']['10/10'], 1)

    def test_opportunity_and_measured_support(self):
        r = row('ab')
        r['groups'] = {'default': [], 'shifted': []}
        r['files']['c'] = [segment(239, 3, (260, 2))]
        m = score.diagnose(r, 'before', (32, 125), 'shifted')
        self.assertEqual(m['eligible'], 2)
        self.assertEqual(m['eligible_named'], 1)
        self.assertEqual(m['unexpected_grid'], 1)
        self.assertEqual(m['grid1_in_windows'], 1)
        self.assertEqual(m['grid1_in_both'], 1)
        self.assertEqual(m['grid0_out_hits'], 1)
        self.assertEqual(m['eligible_windows'], 1)
        r['files']['b'].append(segment(240, 2, (240, 3)))
        m = score.diagnose(r, 'before', (32, 125), 'shifted')
        self.assertEqual(m['unexpected_grid'], 0)
        self.assertEqual(m['unexpected_segment'], 1)
        self.assertEqual(m['both_separate_segments'], 1)
        self.assertEqual(m['eligible_named'], 1)
        r['original'] = {'b': [segment()]}
        m = score.diagnose(r, 'before', (32, 125), 'default')
        self.assertEqual(m['outside_unreported'], 1)
        self.assertEqual(m['outside_named'], 1)

    def test_grouped_plays_count_names_without_assigning_grid_support(self):
        r = row('bc')
        report = dict(plays=[dict(asset='b.wav', same_audio=['c.wav'], segments=[segment()])])
        r['groups'] = {'shifted': score.groups(report)}
        m = score.diagnose(r, 'before', (32, 125), 'shifted')
        self.assertEqual(m['eligible_named'], 2)
        self.assertEqual(m['eligible_grouped'], 2)
        self.assertEqual(m['confident_segments'], 0)
        self.assertEqual(m['unexpected_grid'], 0)

    def test_translation_preserves_relative_positions_and_counts(self):
        a, b = score.CONTRASTS['cycle']
        files = row('ab')['files']
        moved = deepcopy(files)
        for segments in moved.values():
            segments[0]['start_seconds'] += 10
            segments[0]['end_seconds'] += 10
        original = score.signatures(files, a, 'shifted')
        self.assertEqual(original, score.signatures(moved, b, 'shifted'))
        moved['b'][0]['overlapping']['shifted_hits'] += 1
        positions, counts = score.signatures(moved, b, 'shifted')
        self.assertEqual(original[0], positions)
        self.assertNotEqual(original[1], counts)

    def test_default_report_has_no_second_grid(self):
        r = row('ab')
        r['groups'] = {'default': []}
        r['original'] = deepcopy(r['files'])
        for segments in r['original'].values():
            del segments[0]['overlapping']
        m = score.diagnose(r, 'before', (36, 437), 'default')
        self.assertEqual(m['grid0_in_pass'], 1)
        self.assertEqual(m['grid0_in_unreported'], 1)
        self.assertNotIn('grid1_out_pass', m)
