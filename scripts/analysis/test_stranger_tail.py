#!/usr/bin/env python3
"""Tests of stranger_tail.py's levels, bounds, name rule, draw blocks and
tail counts on made-up detections. Run: python3 scripts/analysis/test_stranger_tail.py"""

import os
import sys
import unittest

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import composed as cp  # noqa: E402
import stranger_tail as st  # noqa: E402


class Levels(unittest.TestCase):
    def test_ladder_level_needs_three_windows(self):
        self.assertEqual(st.ladder_level(dict(hits=155, windows=3)), 155)
        self.assertIsNone(st.ladder_level(dict(hits=900, windows=2)))

    def test_r_level_is_72_plus_the_reach(self):
        self.assertEqual(st.r_level([30, 30, 20]), 80)       # T: 80 counted, k 8 (A: k 0)
        self.assertEqual(st.r_level([40, 31, 9]), 72)        # A: 80 hits, k 0; T counts 2 windows
        self.assertEqual(st.r_level([30, 30, 12]), 72)       # T: 72 counted, k 0
        self.assertEqual(st.r_level([40, 30, 9]), 71)        # A 79; T counts 2 windows
        self.assertEqual(st.r_level([20, 20, 20, 9]), 61)    # A 69 -> k -11; T 60 -> k -12
        self.assertIsNone(st.r_level([100, 100]))

    def test_r_level_agrees_with_the_rule(self):
        for hits in ([30, 30, 20], [30, 30, 12], [40, 30, 9], [10, 10, 10], [5, 30, 30, 15],
                     [9, 9, 9, 9, 9, 9, 9, 9, 9], [11, 11, 50]):
            level = st.r_level(hits)
            self.assertEqual(level is not None and level >= 72, cp.confident('A40T36', hits, 40), hits)


class Bounds(unittest.TestCase):
    def test_zero_events(self):
        self.assertAlmostEqual(st.upper_bound(0, 3000), 1 - 0.05 ** (1 / 3000))
        self.assertLess(st.upper_bound(0, 3000), 0.001)

    def test_exact_bound_meets_the_tail(self):
        for k, n in ((1, 100), (3, 3000), (10, 500)):
            p = st.upper_bound(k, n)
            self.assertAlmostEqual(st.binomial_cdf(k, n, p), 0.05, places=6)
            self.assertGreater(p, k / n)

    def test_no_recordings(self):
        self.assertIsNone(st.upper_bound(0, 0))


class Names(unittest.TestCase):
    def test_artist_and_title_split(self):
        self.assertEqual(st.artist_title('a/b/Genotype - Code Reds.m4a'), ('genotype', 'code reds'))
        self.assertEqual(st.artist_title('x/c1-ray_keith-dark_soldier_(vip_mix)-sour.mp3'),
                         ('ray keith', 'dark soldier'))
        self.assertEqual(st.artist_title('x/01-artist-title.mp3'), ('artist', 'title'))
        self.assertEqual(st.artist_title('x/03 Artist - Title.mp3'), ('artist', 'title'))
        self.assertEqual(st.artist_title('x/06 - DJ Trax \u2013 Navigating The Nile By Night [Lacerba \u2013 CERBAD18] 1999.m4a'),
                         ('dj trax', 'navigating the nile by night 1999'))
        self.assertEqual(st.artist_title('x/Artist - Title (Some Remix).mp3'), ('artist', 'title'))

    def test_names_inside_brackets_link_by_neither(self):
        name = 'x/ADICTIVE BEHAVIOUR [ ABREC16, THE RESISTANCE EP \uff1a MINOR RAIN \uff1a - Hydra - ] drum and bass.opus'
        self.assertEqual(st.artists(name), set())
        self.assertIsNone(st.name_link('y/Minor Rain - Hydra.mp3', [name]))
        self.assertIsNone(st.name_link('y/The Resistance - Other.mp3', [name]))

    def test_versions_of_a_title_link(self):
        self.assertEqual(st.name_link('a/Gremlinz - Frankie Gunns VIP.m4a', ['b/Other - Frankie Gunns.m4a']),
                         'title')
        self.assertEqual(st.name_link('a/X - Twist And Crawl (Full Mix).m4a', ['b/Y - Twist And Crawl (Edit).m4a']),
                         'title')

    def test_shared_artist_links(self):
        self.assertEqual(st.name_link('a/Gamet & Gabriel - Black Hole.m4a',
                                      ['b/Gabriel & Gamet - Something.m4a']), 'artist')
        self.assertEqual(st.name_link('a/Rampage - Countdown.m4a', ['b/Rampage - Red Alert.m4a']), 'artist')

    def test_unrelated_names_do_not_link(self):
        self.assertIsNone(st.name_link('a/Just Jungle - Bassline.m4a', ['b/Genotype - Code Reds.m4a']))
        self.assertIsNone(st.name_link('a/Various - Intro.mp3', ['b/Various Artists - Intro.mp3']))

    def test_any_played_member_links(self):
        self.assertEqual(st.name_link('a/Krust - Freak Show.mp3',
                                      ['b/01-unknown.mp3', 'c/Krust - Freak Show (LP).mp3']), 'artist')


def excerpts(n):
    return [dict(number=i, arm='absent', cluster=f'c{i}', cluster_members=[f'c{i}'], asset=f'c{i}',
                 duration_seconds=300.0, start_seconds=60.0, relations={}) for i in range(n)]


class Draw(unittest.TestCase):
    def test_chunks_of_whole_blocks_with_a_third_blended(self):
        files = st.chunk_files(7, excerpts(1100), ['x'], {}, '/tmp/ledger.json', False)
        names = [n for n, _ in files]
        self.assertEqual(names, ['s135-panel-seed-7-c1-control', 's135-panel-seed-7-c1-blend',
                                 's135-panel-seed-7-c2-control', 's135-panel-seed-7-c2-blend',
                                 's135-panel-seed-7-c3-control', 's135-panel-seed-7-c3-blend'])
        control = [p for n, p in files if n.endswith('control')]
        self.assertEqual([len(p['excerpts']) for p in control], [500, 500, 100])
        self.assertEqual([e['draw_number'] for e in control[1]['excerpts']][:2], [500, 501])
        blend = [p for n, p in files if n.endswith('blend')]
        self.assertEqual([len(p['excerpts']) for p in blend], [166, 166, 33])
        for p in blend:
            ex = p['excerpts']
            self.assertEqual([e['number'] for e in ex], list(range(len(ex))))
            for i, e in enumerate(ex):
                self.assertEqual(e['partner']['cluster'], ex[(i + 1) % len(ex)]['cluster'])
        for p in control:
            self.assertTrue(all('partner' not in e for e in p['excerpts']))
            self.assertEqual(p['conditions'], ['control'])
            self.assertEqual(p['speeds_percent'], [0.0])

    def test_blend_third_is_fixed_by_seed_and_block(self):
        b = excerpts(250)
        self.assertEqual(st.blend_third(1, 0, b), st.blend_third(1, 0, b))
        self.assertNotEqual(st.blend_third(1, 0, b), st.blend_third(1, 1, b))
        # A block's blend excerpts do not depend on later blocks.
        a = st.chunk_files(3, excerpts(500), [], {}, '/tmp/l', False)
        c = st.chunk_files(3, excerpts(1000), [], {}, '/tmp/l', False)
        self.assertEqual(a[1][1]['excerpts'], c[1][1]['excerpts'])

    def test_check_chunks_wants_whole_chunks_in_order(self):
        files = [p for _, p in st.chunk_files(7, excerpts(1100), ['x'], {}, '/tmp/l', False)]
        st.check_chunks(files[:4])
        with self.assertRaises(SystemExit):
            st.check_chunks(files[:3])
        with self.assertRaises(SystemExit):
            st.check_chunks(files[2:4])


def row(cluster, found, condition='control', render=None):
    return dict(cluster=cluster, asset=cluster, start=60.0, partner=None, condition=condition,
                render=render or f'r/{cluster}', found=found)


def det(engine, grid, level, group='d2', asset='x'):
    return dict(engine=engine, grid=grid, level=level, hits=level, windows=3, asset=asset, span=(1.0, 29.0),
                group=group, link=None)


class Tail(unittest.TestCase):
    def test_counts_recordings_not_queries(self):
        rows = [row('a', [det('L', 1, 160), det('L', 1, 140, asset='y')]),
                row('a', [det('L', 1, 130)], render='r/a2'),
                row('b', [det('L', 2, 210)]),
                row('c', [det('L', 1, 90, group='d1')])]
        t = st.tail(rows, 3, 'L', 'd2')
        self.assertEqual(t['levels']['131']['recordings'], 1)
        self.assertEqual(t['levels']['131']['recording_file_pairs'], 2)
        self.assertEqual(t['levels']['131']['query_file_pairs'], 2)
        self.assertEqual(t['levels']['120']['query_file_pairs'], 3)
        t2 = st.tail(rows, 3, 'L+2', 'd2')
        self.assertEqual(t2['levels']['200']['recordings'], 1)
        self.assertEqual(t2['strongest'][0]['level'], 210)
        self.assertEqual(st.tail(rows, 3, 'L', 'd1')['levels']['60']['recordings'], 1)

    def test_both_grids_on_one_file_are_one_query_file_pair(self):
        rows = [row('a', [det('L', 1, 150), det('L', 2, 160)])]
        t = st.tail(rows, 1, 'L+2', 'd2')
        self.assertEqual(t['levels']['131']['query_file_pairs'], 1)
        self.assertEqual(t['strongest'][0]['level'], 160)

    def test_r_grid_gains_counted_from_the_observable_level(self):
        rows = [row('a', [det('R', 1, 20), det('R', 2, 39)]), row('b', [det('R', 1, 30), det('R', 2, 45)])]
        e = st.second_grid_effect(rows, 'R', 'd2')
        self.assertEqual(e['recordings_raised'], 1)
        self.assertEqual(st.tail(rows, 2, 'R+2', 'd2')['complete_from_level'], 40)

    def test_r_systems_read_r_detections_only(self):
        rows = [row('a', [det('L', 1, 300), det('R', 2, 75)])]
        self.assertEqual(st.tail(rows, 1, 'R', 'd2')['levels']['72']['recordings'], 0)
        self.assertEqual(st.tail(rows, 1, 'R+2', 'd2')['levels']['72']['recordings'], 1)

    def test_second_grid_effect_is_paired(self):
        rows = [row('a', [det('L', 1, 100), det('L', 2, 150)]), row('b', [det('L', 1, 100)])]
        e = st.second_grid_effect(rows, 'L', 'd2')
        self.assertEqual(e['recordings_raised'], 1)
        self.assertEqual(e['largest'][0], dict(cluster='a', without=100, with_grid=150))


if __name__ == '__main__':
    unittest.main()
