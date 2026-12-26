"""1200. Fabricated reports, arrays and directories only."""

from array import array
from copy import deepcopy
from pathlib import Path
from unittest.mock import patch
import struct
import tempfile
import unittest

import shared_length as study
import shared_length_score as score
from shared_signals import HZ, START, digest
from shared_score import outcome


def segment(hits=240, windows=3, shifted=(230, 2)):
    strong = hits >= 240 and windows >= 3 or shifted[0] >= 240 and shifted[1] >= 3
    return dict(hits=hits, windows=windows, confidence='confident' if strong else 'possible',
                start_seconds=1, end_seconds=20, track_start_seconds=11, track_end_seconds=30,
                speed=1., playback='turntable', overlapping=dict(
                    shifted_hits=shifted[0], shifted_windows=shifted[1], hits=300, windows=5))


def row(roles, arm='present'):
    q = study.cues('before')[0]
    files = {m: [segment()] for m in roles}
    result = outcome(q, arm, files)
    return dict(q, arm=arm, seed=192000, side='before', seconds=18,
                files=files, default=result, shifted=result)


class Design(unittest.TestCase):
    def test_population(self):
        partial = []
        for side in study.SIDES:
            group = study.cues(side)
            self.assertEqual(len(group), 18)
            for kind in (side, 'private', 'negative'):
                self.assertEqual({(q['join'], q['onset']) for q in group if q['kind'] == kind},
                                 {(j, t) for j in ('cut', 'fade', 'blend') for t in (16000, 55936)})
            partial.extend(q['key'] for q in group if q['kind'] == side)
        self.assertEqual(len(set(partial)) * len(study.SEEDS), 288)
        self.assertEqual(study.SEEDS, range(192000, 192024))
        with self.assertRaises(ValueError):
            next(study.material(1, {}))

    def test_support(self):
        source = array('h', [500]) * (24 * HZ)
        bed = array('h', [-300]) * len(source)
        for role, value in [('b', 42), ('c', -17)]:
            own = array('h', [value]) * (84 * HZ)
            old = own[:]
            pos = START[role]
            old[pos:pos + 30*HZ] = array('h', [500]) * (30*HZ)
            for side in study.SIDES:
                previous = old
                for length in (18, 15, 12, 9):
                    ref = study.shorten(old, own, role, side, length)
                    for q in study.cues(side)[:6]:
                        study.verify(ref, old, own, role, source, q, length, bed)
                    self.assertEqual(ref.count(500), (12 + length) * HZ)
                    self.assertEqual(previous.count(500) - ref.count(500), (0 if length == 18 else 3*HZ))
                    start = pos - 6*HZ if side == 'before' else pos + 12*HZ
                    unique = array('h', [value]) * ((24-length)*HZ)
                    shared = source[:length*HZ]
                    actual = ref[start:start+24*HZ]
                    self.assertEqual(actual, unique + shared if side == 'before' else shared + unique)
                    previous = ref
                for index in (0, start, start + 24*HZ - 1, start + 24*HZ):
                    changed = previous[:]
                    changed[index] += 1
                    with self.assertRaises(ValueError):
                        study.verify(changed, old, own, role, source, q, 9, bed)

    def test_unknown_condition(self):
        for args in [('left', 18), ('after', 11)]:
            with self.assertRaises(ValueError):
                study.bounds(*args)


class Protection(unittest.TestCase):
    def test_scope_before_access(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            work = root / 'work'
            old, scratch = work / 's192', work / 's197'
            run = scratch / 'run'
            binary = scratch / 'target/release/gunfinger'
            with patch.object(study.subprocess, 'check_output', return_value=str(root / '.git')):
                study.scope(old, run, binary=binary, output=scratch / 'score.json')
                for args in [(work, run, binary), (old, work / 'run', binary), (old, run, run)]:
                    with self.assertRaises(ValueError):
                        study.scope(*args[:2], binary=args[2])
                with self.assertRaises(ValueError):
                    study.scope(old, run, output=old / 'score.json')

    def test_paths_and_hashes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            p = root / 'file'
            p.write_bytes(b'{}')
            pin = digest(b'{}')
            self.assertEqual(study.checked(p, pin), {})
            (root / 'link').symlink_to(root)
            (root / 'alias').symlink_to(p)
            for path in (root / 'alias', root / 'link/file', root / 'missing',
                         root / 'dir/../file', Path('file')):
                with self.assertRaises(ValueError):
                    study.checked(path, pin)
            p.write_bytes(b'[]')
            with self.assertRaises(ValueError):
                study.checked(p, pin)

    def test_report_inventory(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            for slot in ('1', '2'):
                (root / (slot + '.json')).touch()
                for rule in study.RULES:
                    dest = root / f'{slot}-{rule}'
                    dest.mkdir()
                    for i in range(18):
                        (dest / f'{i:02}.json').touch()
            original = study.reports(root)
            self.assertEqual(len(original), 74)
            p = dest / '17.json'
            p.write_bytes(b'1')
            self.assertNotEqual(original, study.reports(root))
            p.unlink()
            with self.assertRaises(ValueError):
                study.reports(root)
            (dest / '18.json').touch()
            with self.assertRaises(ValueError):
                study.reports(root)

    def test_peak_header(self):
        header = b'GUNFPEAK' + struct.pack('<HH3sH5sQqIdI', 2, 3, b'dsp', 5,
                                             b'1.wav', 1344044, 0, 0, 84., 400)
        self.assertEqual(study.member(header), '1.wav')
        for bad in (header[1:], header[:-4] + bytes(4)):
            with self.assertRaises(ValueError):
                study.member(bad)

    def test_settings_and_omission_map(self):
        root = Path('/synthetic')
        q = study.cues('before')[0]
        report = dict(schema_version=3, library='/synthetic/2', query=dict(
            path='/synthetic/queries/00.wav', duration_seconds=32, start_seconds=0, playback='both'),
            search=dict(library_revision='test', confidence=(
                'confident: 240 hits in 3 windows starting at 0 s or at 5 s; possible: 60 hits; play=max-segment')),
            plays=[dict(asset='0.wav', same_audio=['1.wav'], confidence='confident',
                        segments=[segment()])])

        def decode():
            return score.decode(deepcopy(report), root, 'missing', q, 0, 'shifted', 'test', {})

        self.assertEqual(set(decode()), {'b', 'c'})
        report['search']['library_revision'] = 'other'
        with self.assertRaises(ValueError):
            decode()
        report['search']['library_revision'] = 'test'
        report['plays'][0]['segments'][0]['windows'] = 2
        with self.assertRaises(ValueError):
            decode()


class Paired(unittest.TestCase):
    def test_swap_and_credit_loss(self):
        a, b = row('ab'), row('c')
        delta = score.change(a, b, 'default', 'default')
        for k in ('drop', 'drop_b', 'add', 'add_c', 'source_loss', 'swap'):
            self.assertEqual(delta[k], 1)
        self.assertEqual(delta['affected_gain'] + delta['affected_loss'], 0)
        self.assertTrue(score.states(b['default'])['sub'])
        self.assertFalse(score.states(row('c', 'missing')['default'])['sub'])

    def test_gains_and_repeated_segments(self):
        a, b = row('abc'), row('a')
        a['files']['b'].append(segment())
        delta = score.change(a, b, 'shifted', 'shifted')
        self.assertEqual((delta['drop'], delta['affected_loss'], delta['clean_gain']), (2, 1, 1))
        self.assertEqual(score.support(a, 'shifted')['original_only'], 2)
        b['seconds'] = 12
        summary = score.summarize([a, b])
        self.assertEqual(summary['present/12/partial/shifted-change']['drop_families'], 1)
        with self.assertRaises(ValueError):
            score.summarize([a, a])

    def test_joint_rule_changes(self):
        a, b = row('ab'), row('a')
        b.update(seconds=12, shifted=a['shifted'])
        b['files']['b'] = [segment(260, 2, (260, 3))]
        table = score.summarize([a, b])
        self.assertEqual(table['present/12/partial/affected-transitions']['10/11'], 1)

    def test_same_or_separate_segment(self):
        r = row('ab')
        r['files']['b'].append(segment(280, 2, (260, 3)))
        self.assertEqual(score.support(r, 'shifted'), {'both_separate_segments': 1})
        r['files']['b'].append(segment(280, 3, (260, 3)))
        self.assertEqual(score.support(r, 'shifted'), {'both_same_segment': 1})

    def test_grid_shortfalls(self):
        for seg, expected in [(segment(240, 2), 'windows'), (segment(239, 3), 'hits'),
                              (segment(239, 2), 'both'), (segment(239, 3, (260, 2)), 'windows')]:
            self.assertEqual(score.shortfall({'c': [seg]}, 'c', 'shifted'), expected)
        self.assertEqual(score.shortfall({}, 'b', 'default'), 'unreported')
        crossing = segment(260, 2, (240, 3))
        self.assertEqual(score.shortfall({'b': [crossing]}, 'b', 'default'), 'windows')
        with self.assertRaises(ValueError):
            score.shortfall({'b': [crossing]}, 'b', 'shifted')

    def test_changed_evidence_even_with_same_credit(self):
        baseline = row('a')
        pair = {rule: deepcopy(baseline['files']) for rule in study.RULES}
        score.replay(baseline, pair, baseline)
        for field in ('hits', 'windows', 'shifted_windows', 'shifted_hits'):
            changed = deepcopy(pair)
            changed['shifted']['a'][0]['overlapping'][field] += 1
            with self.assertRaises(ValueError):
                score.replay(baseline, changed, baseline)
        with self.assertRaises(ValueError):
            score.replay(row('ab'), pair, baseline)


if __name__ == '__main__':
    unittest.main()
