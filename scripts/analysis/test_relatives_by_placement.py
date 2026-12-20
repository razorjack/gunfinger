"""Tests of relatives_by_placement.py (session 153). Standard library only."""

import os
import sys
import unittest

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import relatives_by_placement as rp  # noqa: E402


def v(group, L=0, LS=0, L2r=0, W2=0, V3=0, hits=0):
    return {'L': L, 'L+S': LS, 'L2r': L2r, 'W2': W2, 'V3': V3, 'group': group, 'hits': hits,
            'clamped_hits': 0}


def row(cluster, files, condition='amid10s-cut', n=0):
    return {'label': f'{cluster}#{condition}', 'cluster': cluster, 'condition': condition, 'number': n,
            'files': files}


class Ctx:
    def __init__(self):
        self.of = {}
        self.members = {}
        self.titles = {'P': {'T'}}
        self.documented = {'P': {'C'}}


class Names(unittest.TestCase):
    def test_version_words_ignore_format_noise_and_keep_trailing_version_words(self):
        self.assertEqual(rp.version_words('Kemal - Let It Move You (Dubplate Version).opus'),
                         frozenset({'dubplate', 'version'}))
        self.assertEqual(rp.version_words('1. Kemal - Let It Move You.mp3'), frozenset())
        self.assertEqual(rp.version_words('Andy Skopes - Jah Jah Man VIP.m4a'), frozenset({'vip'}))
        self.assertEqual(rp.version_words('X - Y (Official Audio) [HD].m4a'), frozenset())

    def test_same_version_words_make_a_same_name_relative(self):
        members = {'a': ['Origin - Valley.mp3'], 'b': ['Origin - Valley (Official Video).m4a'],
                   'c': ['Origin - Valley (Mantis Remix).m4a']}
        by_key = {}
        for c, ps in members.items():
            for p in ps:
                for k in rp.name_keys(p):
                    by_key.setdefault(k, []).append(p)
        of = {p: c for c, ps in members.items() for p in ps}
        rel = rp.name_relatives('a', lambda c: members[c], by_key, of)
        self.assertEqual(rel, {'b': 'same-name', 'c': 'version'})

    def test_a_generic_label_word_alone_is_not_another_version(self):
        self.assertEqual(rp.specific_words('The Eliminators - Raw Hide (Remix - Switch).mp3'),
                         rp.specific_words('The Eliminators - Raw Hide (Switch).mp3'))
        self.assertNotEqual(rp.specific_words('Mode - The Abyss.m4a'),
                            rp.specific_words("Mode - The Abyss (Sam KDC's Acid Dub Re-Think).m4a"))


class Groups(unittest.TestCase):
    def test_order_of_groups(self):
        ctx = Ctx()
        ctx.of = {'p.mp3': 'P', 't.mp3': 'T', 'c.mp3': 'C', 'r.mp3': 'R', 's.mp3': 'S'}
        e = {'cluster': 'P', 'relatives': {'R': 'version', 'S': 'same-name', 'C': 'version'}}
        self.assertEqual(rp.group_of('p.mp3', e, ctx), 'a')
        self.assertEqual(rp.group_of('t.mp3', e, ctx), 'b')
        self.assertEqual(rp.group_of('c.mp3', e, ctx), 'c')
        self.assertEqual(rp.group_of('r.mp3', e, ctx), 'r-version')
        self.assertEqual(rp.group_of('s.mp3', e, ctx), 'r-same-name')


class Flags(unittest.TestCase):
    def test_wrong_needs_the_played_recording_unnamed_and_same_name_is_never_wrong(self):
        r = row('P', {'r': v('r-version', L=250, LS=250, L2r=250, W2=250, V3=250)})
        f = rp.play_flags(r, 'today')
        self.assertTrue(f['wrong'])
        r['files']['p'] = v('a', L=300, LS=300, L2r=300, W2=300, V3=300)
        f = rp.play_flags(r, 'today')
        self.assertFalse(f['wrong'])
        self.assertTrue(f['beside'])
        s = row('P', {'s': v('r-same-name', L=250, LS=250, L2r=250, W2=250, V3=250)})
        self.assertFalse(rp.play_flags(s, 'today')['wrong'])
        self.assertTrue(rp.play_flags(s, 'today')['same_name'])

    def test_added_counts_plays_newly_wrong_over_today(self):
        rows = [row('P', {'r': v('r-version', L=200, LS=200, L2r=200, W2=250, V3=250)}),
                row('Q', {'r': v('r-version', L=250, LS=250, L2r=250, W2=250, V3=250)}),
                row('Q', {'r': v('d2', W2=300, V3=300)}, condition='amid15s-cut')]
        tables, flags = rp.arm_table(rows)
        self.assertEqual(tables['two-windows-240']['added_wrong']['plays'], 1)
        self.assertEqual(tables['two-windows-240']['wrong']['plays'], 2)
        self.assertEqual(tables['two-windows-240']['d2']['plays'], 1)
        self.assertEqual(tables['today']['added_wrong']['plays'], 0)
        self.assertEqual(tables['second-grid']['added_wrong']['plays'], 0)


class Boot(unittest.TestCase):
    def test_plays_of_one_recording_move_together(self):
        rows = [row('P', {}, n=0), row('P', {}, 'amid15s-cut', 0), row('Q', {}, n=1)]
        lo, hi = rp.boot(rows, lambda idx: len(idx), n=200)
        self.assertIn(lo, (2, 3, 4))
        self.assertIn(hi, (2, 3, 4))
        self.assertTrue(all(x in (2, 3, 4) for x in (lo, hi)))


class Readings(unittest.TestCase):
    def test_a_reading_is_tested_only_when_its_two_rules_add_on_enough_recordings(self):
        strong = v('r-version', W2=250, V3=250, hits=250)
        rows = {'present': [row(c, {'r': dict(strong)}) for c in 'ABCD'], 'absent': []}
        tables, flags = {}, {}
        for arm in rows:
            tables[arm], flags[arm] = rp.arm_table(rows[arm])
        reads = rp.readings(tables, flags, rows)
        r2 = [r for r in reads if r['reading'].startswith('2')][0]
        self.assertFalse(r2['tested'])
        rows['present'].append(row('E', {'r': dict(strong)}))
        tables['present'], flags['present'] = rp.arm_table(rows['present'])
        reads = rp.readings(tables, flags, rows)
        r2 = [r for r in reads if r['reading'].startswith('2')][0]
        self.assertTrue(r2['tested'])
        self.assertEqual(r2['outcome'], 'holds')
        self.assertEqual(rp.verdict(reads), {'present': 'repeats', 'absent': 'untested', 'overall': 'repeats'})

    def test_overlapping_alone_does_not_make_a_reading_tested(self):
        rows = {'present': [row(c, {'r': v('r-version', V3=250, hits=250)}) for c in 'ABCDEF'], 'absent': []}
        tables, flags = {}, {}
        for arm in rows:
            tables[arm], flags[arm] = rp.arm_table(rows[arm])
        self.assertFalse(any(r['tested'] for r in rp.readings(tables, flags, rows)))

    def test_mixed_verdict(self):
        reads = [{'rule': 'two-windows-240', 'arm': 'present', 'tested': True, 'outcome': 'holds'},
                 {'rule': 'two-windows-240', 'arm': 'absent', 'tested': True, 'outcome': 'fails'}]
        self.assertEqual(rp.verdict(reads)['overall'], 'mixed')


class Bite(unittest.TestCase):
    def test_bite_counts_plays_with_a_strong_relative(self):
        rows = [row(c, {'r': v('r-version', L=250, LS=250, L2r=250, W2=250, V3=250, hits=250)})
                for c in 'ABCDE']
        b = rp.bite(rows, [])
        self.assertEqual(b['plays_relative_60_present'], 5)
        self.assertEqual(b['recordings_relative_60_present'], 5)


if __name__ == '__main__':
    unittest.main()
