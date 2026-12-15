import json
import os
import tempfile
import unittest

from query_ledger import (
    compact,
    build_ledger, cluster_of, collect, dedupe_rows, freshness, load_clusters,
    members_of, near_starts, near_starts_sequential, panel_exposures, summarise,
    verdict_lines, zero_event_bound,
)


class Temp(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def put(self, rel, content):
        p = os.path.join(self.dir, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, 'w') as f:
            f.write(content if isinstance(content, str) else json.dumps(content))
        return p


class ClusterMap(Temp):
    def test_union_across_three_files_and_singletons(self):
        a = self.put('a.json', dict(duplicates=[['c/x.mp3', 'c/y.mp3']]))
        b = self.put('b.json', dict(duplicates=[['c/y.mp3', 'second-library/n1.mp3'],
                                                ['second-library/m1.mp3', 'second-library/m2.mp3']]))
        c = self.put('c.json', dict(duplicates=[['second-library/n1.mp3', 'second-library/n2.opus'],
                                                ['second-library/z.mp3', 'second-library/a.mp3']]))
        of, members = load_clusters([a, b, c])
        # x and n2 join through y and n1, which two different files hold
        self.assertEqual(cluster_of(of, 'second-library/n2.opus'), 'c/x.mp3')
        self.assertEqual(members['c/x.mp3'], ['c/x.mp3', 'c/y.mp3', 'second-library/n1.mp3',
                                              'second-library/n2.opus'])
        self.assertEqual(cluster_of(of, 'second-library/m2.mp3'), 'second-library/m1.mp3')
        # the identifier is the smallest member, whatever the list's order
        self.assertEqual(cluster_of(of, 'second-library/z.mp3'), 'second-library/a.mp3')
        self.assertEqual(len(members), 3)
        # a file in no list is its own cluster of one member
        self.assertEqual(cluster_of(of, 'second-library/alone.mp3'), 'second-library/alone.mp3')
        self.assertEqual(members_of(members, 'second-library/alone.mp3'),
                         ['second-library/alone.mp3'])


class Panels(unittest.TestCase):
    def test_sweep_panel_roles(self):
        panel = dict(seed=2074, held_out=['a.mp3', 'b.mp3'],
                     draws=[dict(asset='a.mp3', held_out=True, start_seconds=10.0),
                            dict(asset='c.mp3', held_out=False, start_seconds=20.0)])
        got = sorted(panel_exposures(panel, 'sweep panel', 2074))
        self.assertEqual(got, [('a.mp3', 'held-out draw', 'draws'),
                               ('b.mp3', 'held out (not drawn)', 'held_out'),
                               ('c.mp3', 'indexed draw', 'draws')])

    def test_recursive_panel_collects_every_audio_path(self):
        panel = dict(seed=2026, blend_partner=dict(file='d.mp3', start_seconds=60.0),
                     families=[dict(name='f', recordings=['a.mp3', 'second-library/x/b.OPUS'],
                                    pairs=[dict(files=['a.mp3', 'c.m4a'], why='line 3')],
                                    in_development_mixes=['set: 4. Not a file'])])
        got = sorted(panel_exposures(panel, 'shared panel', 2026))
        self.assertEqual(got, [('a.mp3', 'family member', 'families.pairs.files'),
                               ('a.mp3', 'family member', 'families.recordings'),
                               ('c.m4a', 'family member', 'families.pairs.files'),
                               ('d.mp3', 'family member', 'blend_partner.file'),
                               ('second-library/x/b.OPUS', 'family member', 'families.recordings')])

    def test_recall_panel_sources_keep_their_draw_role(self):
        panel = dict(seed=2026, development=dict(families=1, sources=[
            dict(asset='second-library/r.mp3', held_out=True, start_seconds=1.0)]),
            validation=dict(families=1, sources=[
                dict(asset='second-library/s.mp3', held_out=False, start_seconds=2.0)]))
        got = sorted(panel_exposures(panel, 'recall panel', 2026))
        self.assertEqual(got, [('second-library/r.mp3', 'held-out draw', 'development.sources'),
                               ('second-library/s.mp3', 'indexed draw', 'validation.sources')])


class Ledger(Temp):
    def test_collect_from_every_source(self):
        root, repo = os.path.join(self.dir, 'root'), os.path.join(self.dir, 'repo')
        self.put('root/corpus/library/a.mp3', '')
        self.put('root/corpus/library/extra/a2.mp3', '')
        self.put('root/corpus/library/cover.jpg', '')
        clusters = self.put('root/c.json', dict(duplicates=[['a.mp3', 'extra/a2.mp3',
                                                             'second-library/a3.mp3']]))
        sweep = dict(seed=2074, held_out=['a.mp3'],
                     draws=[dict(asset='a.mp3', held_out=True, start_seconds=5.0)])
        p1 = self.put('repo/docs/panels/sweep-seed-2074.json', sweep)
        p2 = self.put('root/work/s1/panels/sweep-seed-2074.json', sweep)
        p3 = self.put('root/work/s1/panels/shared-mixes-x.json', dict(
            played=[dict(file='second-library/p.mp3')],
            queries=[dict(audio='some-set/mix.mp3')]))
        manifest = self.put('root/set.toml',
                            '[[track]]\nposition = 1\nreference = ["second-library/t.mp3"]\n')
        verdicts = self.put('repo/docs/pair-verdicts.txt',
                            '# comment\n\nsame\tsecond-library/v1.mp3\tsecond-library/v2.mp3\n')
        of, members = load_clusters([clusters])
        records, info = collect(root, repo, of, panels=[p1, p2, p3], manifests=[manifest],
                                verdicts=[(verdicts, 'verdict')])
        ledger = build_ledger(records, members)
        self.assertEqual(sorted(ledger), ['a.mp3', 'second-library/p.mp3', 'second-library/t.mp3',
                                          'second-library/v1.mp3', 'second-library/v2.mp3'])
        self.assertEqual(ledger['a.mp3']['members'], 3)
        kinds = sorted((e['kind'], e['role']) for e in ledger['a.mp3']['exposures'])
        # the identical copy is read once; held_out lists the drawn file only once
        self.assertEqual(kinds, [('corpus', 'corpus file'), ('corpus', 'corpus file'),
                                 ('sweep panel', 'held-out draw')])
        sweep = [e for e in ledger['a.mp3']['exposures'] if e['kind'] == 'sweep panel'][0]
        self.assertIn('0486 union A58 or T3-44 (fresh)', sweep['decisions'])
        self.assertEqual(info['panel_copies'], {'docs/panels/sweep-seed-2074.json':
                                                ['work/s1/panels/sweep-seed-2074.json']})
        self.assertEqual(info['not_library'], ['some-set/mix.mp3'])
        s = summarise(ledger)
        self.assertEqual(s['exposed_clusters'], 5)
        self.assertEqual(s['by_kind'], {'corpus': 1, 'dev manifest': 1, 'shared-mixes panel': 1,
                                        'sweep panel': 1, 'verdict': 2})
        self.assertEqual(s['exposed_files'], 7)

    def test_verdict_parsing(self):
        p = self.put('v.txt', '# a\tcomment\n\nsame\ta.mp3\tb.mp3\n'
                              'different\tc.mp3\tsecond-library/d e.mp3\n')
        self.assertEqual(verdict_lines(p), [('same', 'a.mp3', 'b.mp3', 3),
                                            ('different', 'c.mp3', 'second-library/d e.mp3', 4)])
        bad = self.put('bad.txt', 'same\ta.mp3\n')
        with self.assertRaises(SystemExit):
            verdict_lines(bad)


def row(asset, start, held_out=False, speed=0.0):
    return dict(asset=asset, start_seconds=start, held_out=held_out, speed_percent=speed)


class Freshness(unittest.TestCase):
    def test_dedupe_by_file_and_start(self):
        rows = [row('a', 10.0, speed=-8.0), row('a', 10.0, speed=8.0), row('a', 11.0),
                row('b', 10.0)]
        self.assertEqual([(r['asset'], r['start_seconds']) for r in dedupe_rows(rows)],
                         [('a', 10.0), ('a', 11.0), ('b', 10.0)])

    def test_near_starts(self):
        earlier = [row('a', 100.0), row('b', 50.0)]
        new = [row('a', 120.0), row('a', 129.9), row('a', 130.0), row('b', 64.9), row('c', 100.0)]
        self.assertEqual(near_starts(new, earlier, 30.0), 3)
        self.assertEqual(near_starts(new, earlier, 15.0), 1)
        # each new draw also against the new draws before it: 130.0 lies 0.1 s from 129.9
        self.assertEqual(near_starts_sequential(new, earlier, 30.0), 4)

    def test_counts_by_cluster(self):
        of = {'a': 'a', 'a2': 'a'}
        earlier = [row('a', 10.0), row('b', 10.0)]
        new = [row('a2', 50.0, held_out=True), row('c', 5.0, held_out=True), row('b', 200.0)]
        f = freshness(earlier, new, of)
        self.assertEqual((f['earlier_draws'], f['earlier_files'], f['earlier_clusters']), (2, 2, 2))
        self.assertEqual((f['new_draws'], f['new_files'], f['new_clusters']), (3, 3, 3))
        self.assertEqual((f['recurring_files'], f['recurring_clusters']), (1, 2))
        self.assertEqual((f['held_out_draws'], f['held_out_clusters'],
                          f['held_out_recurring_clusters']), (2, 2, 1))
        self.assertEqual(f['starts_within_30s'], 0)


class NasPanel(unittest.TestCase):
    def test_a_collection_panel_is_read_by_arm_with_kept_relatives(self):
        import query_ledger as ql
        data = {'conditions': ['control'], 'excluded': [], 'excerpts': [
            {'asset': 'second-library/a.mp3', 'arm': 'present',
             'relations': {'second-library/w.mp3': ['measured']}},
            {'asset': 'second-library/r.mp3', 'arm': 'relatives',
             'relations': {'second-library/v.mp3': ['verdict']}}]}
        self.assertEqual(ql.panel_kind('pilot.json', data), 'nas panel')
        self.assertEqual(ql.panel_kind('pilot.json', {'draws': []}), 'other panel')
        got = [(f, role) for f, role, _ in ql.panel_exposures(data, 'nas panel', None)]
        self.assertEqual(got, [('second-library/a.mp3', 'present excerpt'),
                               ('second-library/w.mp3', 'relation of a present excerpt'),
                               ('second-library/r.mp3', 'relatives excerpt'),
                               ('second-library/v.mp3', 'relative kept')])


class Bound(unittest.TestCase):
    def test_zero_event_bound(self):
        self.assertAlmostEqual(zero_event_bound(39), 0.0739, places=4)
        self.assertAlmostEqual(zero_event_bound(131), 0.0226, places=4)
        self.assertAlmostEqual(zero_event_bound(299), 0.00997, places=4)
        self.assertAlmostEqual(zero_event_bound(10, confidence=0.5), 1 - 0.5 ** 0.1)


class Compact(unittest.TestCase):
    def test_groups_by_kind_and_drops_duplicates(self):
        ledger = {'a.mp3': dict(members=2, exposures=[
            dict(file='a.mp3', source='corpus/library', kind='corpus', role='corpus file'),
            dict(file='x/a.mp3', source='corpus/library', kind='corpus', role='corpus file'),
            dict(file='a.mp3', source='work/s50/panels/p.json', kind='sweep',
                 role='query', decisions=['d1', 'd2']),
            dict(file='x/a.mp3', source='work/s50/panels/p.json', kind='sweep',
                 role='query', decisions=['d1', 'd2']),
        ])}
        out = compact(ledger)['clusters']['a.mp3']
        self.assertEqual(out, {'members': 2, 'corpus': ['corpus/library: corpus file'],
                               'sweep': ['work/s50/panels/p.json: query (d1,d2)']})


if __name__ == '__main__':
    unittest.main()
