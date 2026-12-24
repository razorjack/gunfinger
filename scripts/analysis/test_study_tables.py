"""Synthetic study projections. No archives, audio or saved runs."""

import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import study_tables as st
from test_unmixdb_window import candidate, record


def identify(kind, value):
    return hashlib.sha256(st.encode([kind, value])).hexdigest()[:32]


class Study(unittest.TestCase):
    def setUp(self):
        self.queries, self.figure, self.shares = [], [], []
        for i in range(117):
            for length, join in sorted(st.CELLS):
                q = dict(name=f'private-{len(self.queries)}', target=f'source-{i}.mp3',
                         length_seconds=length, join=join, phase_seconds=0.25, start_sample=452025)
                self.queries.append(q)
                row = dict(name=q['name'], target=q['target'], phase=0.25)
                self.figure.append(dict(row, length=length, join=join, found=dict.fromkeys(st.FLAGS, 0)))
                self.shares.append(dict(row, one=0.125, either=0.25))

    def project(self):
        return st.observations(self.queries, dict(figure=self.figure, continuous=dict(plays_each=self.shares)),
                               identify)

    def test_swapped_groups_with_complete_conditions(self):
        material, _ = self.project()
        for row in material[:6]:
            row['start_sample'] += 1
        st.check_onsets(material)
        a, b = [m for m in material if m['length_seconds'] == 25 and m['join'] == 'cut'][:2]
        a['target'], b['target'] = b['target'], a['target']
        with self.assertRaisesRegex(ValueError, 'target onset'):
            st.check_onsets(material)

    def test_order_and_fields(self):
        m, p = self.project()
        expected = st.files(m, p, [])
        self.queries.reverse()
        self.shares.reverse()
        self.assertEqual(st.files(*self.project(), []), expected)
        self.assertEqual(set(m[0]), {'query', 'target', 'length_seconds', 'join', 'start_sample'})
        self.assertEqual(set(p[0]), {'query', 'phase_seconds', 'found', st.ONE, st.EITHER})
        self.assertNotRegex(b''.join(expected.values()).decode(), 'private-|source-|mp3')

    def test_lost_duplicate_or_wrong_group(self):
        self.shares[0]['target'] = 'another'
        with self.assertRaisesRegex(ValueError, 'mismatched'):
            self.project()
        self.shares.pop(0)
        with self.assertRaisesRegex(ValueError, 'unmatched'):
            self.project()
        self.shares.append(self.shares[0])
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            self.project()

    def test_repeated_condition(self):
        self.queries[0]['join'] = self.figure[0]['join'] = 'fade'
        with self.assertRaisesRegex(ValueError, 'conditions'):
            self.project()

    def test_boundaries(self):
        rows = [dict(length_seconds=n, phase_seconds=s, found=dict.fromkeys(st.PLOT, 1))
                for n in (15, 20) for s in [*range(10), 0.999999, 9.999999]]
        self.assertEqual([b['plays'] for b in st.phase_bins(rows)['bins']], [2] + [1]*8 + [2] +
                         [2] + [1]*8 + [2])

    def test_recount_and_query_local_ids(self):
        fit = candidate('source.mp3', [(10, 35)], 15)
        search = record('private', [fit], [fit])
        def project(q):
            return st.opportunities(q, 'source.mp3', 'indexed', search, identify)
        runs = project('a')
        self.assertNotEqual(runs[0]['candidates'][0]['file'], project('b')[0]['candidates'][0]['file'])
        self.assertNotRegex(st.encode(runs).decode(), 'private|mp3|hit_frames|deviations|reference')
        runs += st.opportunities('a', 'source.mp3', 'omitted', record('private', []), identify)
        m = [dict(query='a', length_seconds=25, start_sample=441000)]
        p = [dict(query='a', found=dict.fromkeys(st.FLAGS, 1))]
        result = st.recount(m, p, runs)
        self.assertTrue(result['a']['V3@240']['event'])
        for broken in [runs[:-1], runs + runs[:1]]:
            with self.assertRaises(ValueError):
                st.recount(m, p, broken)
        p[0]['found']['L@240'] = 0
        with self.assertRaisesRegex(ValueError, 'outcome differs'):
            st.recount(m, p, runs)

    def test_extra_or_corrupt_file(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            expected = st.files([], [], [])
            for k, v in expected.items():
                (root / k).write_bytes(v)
            st.verify(root, expected)
            (root / 'key').touch()
            with self.assertRaises(ValueError):
                st.verify(root, expected)
            (root / 'key').unlink()
            (root / 'study-material.jsonl').write_bytes(b'changed')
            with self.assertRaises(ValueError):
                st.verify(root, expected)

    def test_local_inventory_is_pinned(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / 'digests.txt'
            path.write_text('0  decoded/set044/example.mp3\n')
            with patch.object(st.kit, 'S141_DIGESTS', st.sc.sha256_file(path)):
                self.assertEqual(st.kit.unmixdb_inventory(path), {'set044/example.mp3'})
                path.write_text('0  decoded/set044/substitute.mp3\n')
                with self.assertRaises(SystemExit):
                    st.kit.unmixdb_inventory(path)
