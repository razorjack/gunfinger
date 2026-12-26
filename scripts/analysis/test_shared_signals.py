"""Synthetic checks of 1150, with no benchmark seeds, searches or saved inputs."""

import io
import unittest
import wave
from array import array
from pathlib import Path
from tempfile import TemporaryDirectory

import shared_score as score
import shared_signals as signals


def segment(hits=300, windows=3, shifted=None):
    confident = hits >= 240 and windows >= 3
    data = dict(hits=hits, windows=windows)
    if shifted:
        data['overlapping'] = dict(shifted_hits=shifted[0], shifted_windows=shifted[1])
        confident |= shifted[0] >= 240 and shifted[1] >= 3
    return dict(data, confidence='confident' if confident else 'possible')


def play(file, *segments, copies=()):
    strong = any(s['confidence'] == 'confident' for s in segments)
    return dict(asset=file + '.wav', same_audio=[m + '.wav' for m in copies],
                segments=segments, confidence='confident' if strong else 'possible')


def named(*roles):
    return {role: [segment()] for role in roles}


class Generation(unittest.TestCase):
    def test_schedule(self):
        rows = list(signals.design())
        self.assertEqual(len(rows), 60)
        self.assertEqual(len({q['key'] for q in rows}), 60)
        for q in rows:
            length = q['length']
            partial = 12 if length == 15 else 18
            span = dict(before=partial, after=partial, identical=length, private=0, negative=0)
            self.assertEqual(q['shared_samples'], span[q['kind']] * signals.HZ)
            if q['kind'] == 'before':
                self.assertEqual(q['shared_start'], q['onset'] + (length - partial) * signals.HZ)
            if q['kind'] == 'after':
                self.assertEqual(q['shared_start'], q['onset'])

    def test_split(self):
        a, b = signals.SPLITS.values()
        self.assertFalse(set(a) & set(b))
        for seeds in (a, b):
            self.assertEqual([sum(s % 3 == k for s in seeds) for k in range(3)], [8] * 3)

    def test_seed_and_role(self):
        a = signals.signal(0, 'a', 1)
        self.assertEqual(a, signals.signal(0, 'a', 1))
        self.assertNotEqual(a, signals.signal(3, 'a', 1))
        self.assertNotEqual(a, signals.signal(0, 'b', 1))
        self.assertLess(max(map(abs, a)), 21000)

    def test_wav_is_little_endian(self):
        with wave.open(io.BytesIO(signals.wav(array('h', [1, -3])))) as wav:
            self.assertEqual((wav.getframerate(), wav.getnchannels()), (8000, 1))
            self.assertEqual(wav.readframes(2), bytes([1, 0, 253, 255]))

    def test_real_waveforms(self):
        data = dict(signals.fixtures(0))
        self.assertEqual(len(set(data.values())), 64)
        for role in 'bcd':
            self.assertEqual(data[f'present/{role}.wav'], data[f'missing/{role}.wav'])
        for q in signals.design():
            with wave.open(io.BytesIO(data[f"queries/{q['key']}.wav"])) as wav:
                self.assertEqual(wav.getnframes(), (q['length'] + 8) * signals.HZ)
                self.assertEqual(wav.readframes(q['onset']), bytes(2 * q['onset']))
                wav.setpos(q['onset'] + q['length'] * signals.HZ)
                self.assertEqual(wav.readframes(8 * signals.HZ), bytes(2 * (64000 - q['onset'])))

    def test_ramps(self):
        a = array('h', [500]) * 64000
        b = array('h', [-500]) * 64000
        for join, expected in [('cut', [500] * 4), ('fade', [0, 250, 500, 0]),
                               ('blend', [-500, 0, 500, -500])]:
            samples = signals.render(a, b, join)
            self.assertEqual([samples[i] for i in (0, 12000, 32000, -1)], expected)


class Scoring(unittest.TestCase):
    def test_count_files_once_even_when_grouped(self):
        plays = [play('a', segment(), copies='b'), play('b', segment()), play('c', segment())]
        files = score.evidence(dict(plays=plays), 'default', 'abcd')
        row = score.outcome(dict(source='a'), 'present', files)
        self.assertTrue(row['credit'] and row['beside'])
        self.assertEqual(row['related'], ['b', 'c'])
        self.assertFalse(row['relative_without_source'])

    def test_omission_is_not_a_miss(self):
        for arm in ('present', 'missing'):
            row = score.outcome(dict(source='a'), arm, named('c'))
            self.assertEqual(row['relative_without_source'], arm == 'present')
            self.assertEqual(row['miss'], arm == 'present')
            self.assertEqual(row['related'], ['c'])
            self.assertFalse(row['beside'])

    def test_negative_has_no_relatives(self):
        row = score.outcome(dict(source='n'), 'present', named('a', 'b', 'd'))
        self.assertFalse(row['eligible'])
        self.assertEqual(row['other'], ['a', 'b', 'd'])

    def test_no_pooling(self):
        p = play('a', segment(230, 3, (260, 2)), segment(270, 2, (210, 3)))
        files = score.evidence(dict(plays=[p]), 'shifted', 'abcd')
        self.assertTrue(score.outcome(dict(source='a'), 'present', files)['blank'])
        p['confidence'] = 'confident'
        with self.assertRaisesRegex(ValueError, 'play level'):
            score.evidence(dict(plays=[p]), 'shifted', 'abcd')

    def test_strongest_named_segment(self):
        files = dict(b=[segment(499, 2, (460, 2)), segment(250, 2, (240, 3))])
        rows = [dict(files=files)]
        self.assertIsNone(score.hits(rows, 'bc', 'default')['maximum'])
        self.assertEqual(score.hits(rows, 'bc', 'shifted')['maximum'], 250)
        self.assertEqual(score.hits(rows, 'bc')['maximum'], 499)

    def test_bad_arm_or_level(self):
        p = play('a', segment())
        with self.assertRaisesRegex(ValueError, 'unexpected file'):
            score.evidence(dict(plays=[p]), 'default', 'bcd')
        p['segments'][0]['windows'] = 1
        with self.assertRaisesRegex(ValueError, 'segment level'):
            score.evidence(dict(plays=[p]), 'default', 'abcd')

    def test_new_file_not_new_query(self):
        def answer(roles):
            return score.outcome(dict(source='a'), 'present', named(*roles))
        rows = [dict(seed=0, old=answer('b'), new=answer('abc')),
                dict(seed=0, old=answer('a'), new=answer('bc'))]
        self.assertEqual(score.changes(rows, 'old', 'new'),
                         dict(gained=1, lost=1, added=3, dropped=0, newly_affected=1,
                              added_families=1))

    def test_paired_addition(self):
        rows = [dict(seed=7, arm='present', length=15, kind='before', join=join,
                     onset=16000, default=score.outcome(dict(source='a'), 'present', named(*roles)))
                for join, roles in [('cut', 'a'), ('fade', 'bc')]]
        change = score.paired_changes(rows, 'present', 'default', 'join', 'cut', 'fade')
        self.assertEqual((change['added_families'], change['added'], change['lost']), (1, 2, 1))

    def test_compatible_names_are_counted_separately(self):
        q = dict(source='a', kind='identical', seed=0)
        rows = [dict(**q, default=score.outcome(q, 'present', named(*roles)))
                for roles in ('abc', 'b', '')]
        totals = score.counts(rows, 'default')
        self.assertEqual(totals['compatible_files'], 4)
        self.assertEqual(totals['compatible_queries'], 2)
        self.assertEqual(totals['credit'], 1)
        self.assertEqual(totals['blank'], 1)

    def test_shifted_witness(self):
        q = next(signals.design())
        seg = dict(segment(235, 2, (245, 3)), start_seconds=5, end_seconds=16,
                   track_start_seconds=40.5)
        row = dict(**q, files=dict(b=[seg]), seed=0, arm='missing', default=dict(related=[]))
        self.assertIsNone(score.strongest([row], 'default'))
        found = score.strongest([row], 'added')
        self.assertEqual(found['start_error'], 0)
        self.assertEqual(found['start_from_shared'], 0)
        self.assertEqual(found['segment']['overlapping']['shifted_hits'], 245)

    def test_controls_stop(self):
        result = score.summarize([])
        self.assertFalse(result['controls']['default_positive'])
        self.assertNotIn('partial', result['present'])

    def test_digest_check(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / 'record'
            path.write_bytes(b'{}')
            with self.assertRaisesRegex(ValueError, 'digest mismatch'):
                score.read(path, signals.digest(b'[]'))


if __name__ == '__main__':
    unittest.main()
