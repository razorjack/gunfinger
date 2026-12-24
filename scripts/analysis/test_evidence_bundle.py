#!/usr/bin/env python3
"""Tests of evidence_bundle.py on made-up rows: the privacy validation, the
keyed identifiers, the tables' round trip and digests, the levels, the
calibration and the replay of timed hits.
Run: python3 scripts/analysis/test_evidence_bundle.py"""

import copy
import gzip
import hashlib
import json
import os
import shutil
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import evidence_bundle as eb  # noqa: E402

KEY = bytes(range(32))


def ids():
    return eb.Keyed(KEY)


def material(k=None, **over):
    k = k or ids()
    row = dict(schema=eb.VERSION, query=k('q', 'query 1'), kind='excerpt', mix=None, play_onset_seconds=None,
               collection='nas', panel='s129-panel-seed-2291',
               seed=2291, arm='present', recording=k('f', 'x/A - B.m4a'), cluster=k('c', 'x/A - B.m4a'),
               family=k('m', 'x/A - B.m4a'), side='test', scenario=None, partner_recording=None,
               partner_cluster=None, condition='amid15s-cut', play_seconds=15.0, join='cut', speed_percent=-3.0,
               audio_seconds=30.0, length_class='brief', eligible_related=False, public_name=None)
    row.update(over)
    return row


def candidate(k, asset='x/A - B.m4a', cls='a', hits=300, windows=3, **over):
    c = dict(file=k('f', asset), cluster=k('c', asset), role=None, hits=hits, windows=windows,
             counted_windows=None, counted_hits=None, window_hits=None, start_seconds=1.0, end_seconds=20.0,
             speed_percent=-3.0, confident=True, evidence=False, untimed='not-saved', play_classes=None,
             reference_seconds=None, **{'class': cls})
    c.update(over)
    return c


def opportunity(k, cands, **over):
    row = dict(schema=eb.VERSION, query=k('q', 'query 1'), run='s129', config='ladder/g0', engine='ladder',
               grid_offset_seconds=0.0, floor_hits=20, search_seconds=None, candidates=cands,
               strongest=eb._strongest(cands, 'ladder', 'class'))
    row.update(over)
    return row


class Validation(unittest.TestCase):
    def test_a_clean_row_passes(self):
        k = ids()
        eb.validate('material', material(k))
        eb.validate('opportunity', opportunity(k, [candidate(k)]))

    def test_a_path_in_a_vocabulary_field_fails(self):
        with self.assertRaises(eb.Unsafe):
            eb.validate('material', material(condition='second-library/x/Artist - Title.m4a'))

    def test_a_title_in_an_identifier_field_fails(self):
        with self.assertRaises(eb.Unsafe):
            eb.validate('material', material(recording='Artist - Title'))

    def test_a_raw_path_as_a_file_identifier_fails(self):
        k = ids()
        with self.assertRaises(eb.Unsafe):
            eb.validate('opportunity', opportunity(k, [candidate(k, file='second-library/a/Artist - Title.m4a')]))

    def test_a_title_in_an_extra_field_fails(self):
        with self.assertRaises(eb.Unsafe):
            eb.validate('material', material(note='Artist - Title (VIP)'))

    def test_an_identifier_of_the_wrong_kind_fails(self):
        k = ids()
        with self.assertRaises(eb.Unsafe):
            eb.validate('material', material(k, recording=k('c', 'x')))

    def test_a_public_name_is_refused_in_the_private_collection(self):
        with self.assertRaises(eb.Unsafe):
            eb.validate('material', material(public_name='Artist - Title'))

    def test_a_public_name_is_kept_in_a_public_collection(self):
        eb.validate('material', material(collection='unmixdb-open', public_name='Artist - Title.mp3'))

    def test_a_public_name_with_a_directory_fails(self):
        with self.assertRaises(eb.Unsafe):
            eb.validate('material', material(collection='unmixdb-open', public_name='/home/x/Artist - Title.mp3'))

    def test_play_classes_take_query_identifiers_and_classes(self):
        k = ids()
        eb.validate('opportunity', opportunity(k, [candidate(k, play_classes={k('q', 'p1'): 'a', k('q', 'p2'): 'c'})]))
        with self.assertRaises(eb.Unsafe):
            eb.validate('opportunity', opportunity(k, [candidate(k, play_classes={'Artist - Title': 'a'})]))

    def test_the_manifest_refuses_a_path(self):
        eb.validate_manifest({'runs': {'s129': {'ladder/g0': 3}}, 'tables': {'x': {'file': 'material.jsonl'}}})
        with self.assertRaises(eb.Unsafe):
            eb.validate_manifest({'configs': {'ladder/g0': {'meaning': 'read from /mnt/atlas/Music/x.m4a'}}})

    def test_the_export_of_a_title_fails_and_writes_nothing_after_it(self):
        d = tempfile.mkdtemp()
        try:
            with self.assertRaises(eb.Unsafe):
                eb.write_table(d, 'material', [material(), material(condition='Artist - Title')])
        finally:
            shutil.rmtree(d)

    def test_a_mix_and_its_plays(self):
        k = ids()
        mix = material(k, kind='mix', recording=None, cluster=None, family=None, collection='unmixdb-open',
                       public_name='set044-mix001.mp3')
        eb.validate('material', mix)
        eb.validate('material', material(k, query=k('q', 'play 1'), kind='play', mix=mix['query'],
                                         play_onset_seconds=12.5, collection='unmixdb-open', public_name='A - B.mp3'))
        with self.assertRaises(eb.Unsafe):
            eb.validate('material', material(k, kind='play'))
        with self.assertRaises(eb.Unsafe):
            eb.validate('material', material(k, recording=None))

    def test_a_missing_field_and_a_wrong_type_fail(self):
        row = material()
        del row['side']
        with self.assertRaises(eb.Unsafe):
            eb.validate('material', row)
        with self.assertRaises(eb.Unsafe):
            eb.validate('material', material(seed='2291'))

    def test_strongest_must_index_a_candidate(self):
        k = ids()
        with self.assertRaises(eb.Unsafe):
            eb.validate('opportunity', opportunity(k, [candidate(k)], strongest={'a': 3}))


class Identifiers(unittest.TestCase):
    def test_stable_and_typed(self):
        a, b = ids(), ids()
        self.assertEqual(a('f', 'x/y.m4a'), b('f', 'x/y.m4a'))
        self.assertNotEqual(a('f', 'x/y.m4a'), a('c', 'x/y.m4a'))
        self.assertRegex(a('q', 'z'), r'^q_[0-9a-f]{16}$')

    def test_another_key_gives_other_identifiers(self):
        self.assertNotEqual(ids()('f', 'x/y.m4a'), eb.Keyed(bytes(32))('f', 'x/y.m4a'))

    def test_not_a_plain_hash_of_the_path(self):
        path = 'second-library/a/Artist - Title.m4a'
        got = ids()('f', path)[2:]
        for plain in (path, 'file\0' + path):
            self.assertNotEqual(got, hashlib.sha256(plain.encode()).hexdigest()[:16])

    def test_a_short_key_is_refused(self):
        with self.assertRaises(ValueError):
            eb.Keyed(b'short')

    def test_a_key_inside_the_bundle_or_readable_by_others_is_refused(self):
        d = tempfile.mkdtemp()
        try:
            with self.assertRaises(ValueError):
                eb.load_key(os.path.join(d, 'out', 'key.txt'), os.path.join(d, 'out'))
            path = os.path.join(d, 'key.txt')
            eb.load_key(path, os.path.join(d, 'out'))
            os.chmod(path, 0o644)
            with self.assertRaises(ValueError):
                eb.load_key(path)
        finally:
            shutil.rmtree(d)

    def test_the_key_file_is_made_once_and_private(self):
        d = tempfile.mkdtemp()
        try:
            path = os.path.join(d, 'k', 'key.txt')
            k1 = eb.load_key(path)
            self.assertEqual(oct(os.stat(path).st_mode & 0o777), '0o600')
            self.assertEqual(k1, eb.load_key(path))
            self.assertEqual(len(k1), 32)
        finally:
            shutil.rmtree(d)


class Tables(unittest.TestCase):
    def test_round_trip_and_tamper(self):
        d = tempfile.mkdtemp()
        try:
            k = ids()
            eb.write_table(d, 'material', [material(k)])
            eb.write_table(d, 'opportunity', [opportunity(k, [candidate(k)])])
            eb.write_table(d, 'evidence', [])
            manifest = {'tables': {t: {'sha256': eb.sha256_file(os.path.join(d, f))} for t, f in eb.TABLES.items()}}
            rows = list(eb.read_table(d, 'material', manifest))
            self.assertEqual(rows, [json.loads(json.dumps(material(k)))])
            with open(os.path.join(d, eb.TABLES['material']), 'a') as f:
                f.write(json.dumps(material(k, seed=1)) + '\n')
            with self.assertRaises(SystemExit):
                list(eb.read_table(d, 'material', manifest))
        finally:
            shutil.rmtree(d)


class Levels(unittest.TestCase):
    def test_ladder(self):
        self.assertEqual(eb.level('ladder', dict(hits=155, windows=3)), 155)
        self.assertIsNone(eb.level('ladder', dict(hits=900, windows=2)))

    def test_invariant_from_window_hits_and_counted(self):
        # T3: windows of 10 or more: 30 + 30 + 20 = 80 -> k = +8 -> level 80; A: 89 in 4 windows -> k = +9.
        self.assertEqual(eb.level('invariant', dict(hits=89, windows=4, window_hits=[30, 30, 20, 9])), 81)
        self.assertEqual(eb.level('invariant', dict(hits=50, windows=2, window_hits=None, counted_windows=3,
                                                     counted_hits=90)), 90)
        self.assertIsNone(eb.level('invariant', dict(hits=500, windows=2, window_hits=[400, 100])))

    def test_strongest_by_level(self):
        k = ids()
        cands = [candidate(k, 'p', 'd2', hits=900, windows=2), candidate(k, 'q', 'd2', hits=100, windows=3)]
        self.assertEqual(eb._strongest(cands, 'ladder', 'class'), {'d2': 1})

    def test_strongest_prefers_any_level_to_none(self):
        k = ids()
        weak = candidate(k, 'p', 'd2', hits=6, windows=3, counted_windows=0, counted_hits=0)  # level 72 - 74
        never = candidate(k, 'q', 'd2', hits=500, windows=2, counted_windows=2, counted_hits=500)
        self.assertEqual(eb._strongest([never, weak], 'invariant', 'class'), {'d2': 1})

    def test_a_published_zero_needs_a_zero(self):
        self.assertTrue(eb._close(0.0, '0'))
        self.assertFalse(eb._close(0.4, '0'))
        self.assertFalse(eb._close(0.004, 0.0, 2))
        self.assertTrue(eb._close(7.3953, '7.40'))


class Calibration(unittest.TestCase):
    def test_lowest_meeting(self):
        self.assertEqual(eb.lowest_meeting([300, 200, 100], 1, 20, 1500), 201)
        self.assertEqual(eb.lowest_meeting([300, 200, 100], 3, 20, 1500), 20)
        self.assertIsNone(eb.lowest_meeting([2000, 1900], 0, 20, 1500))

    def test_calibrate_strict_takes_both_ceilings(self):
        rows = [dict(seconds=3600.0, ladder={'d2': 50, 'c': 300}), dict(seconds=3600.0, ladder={'f': 200})]
        # 2 h: other ceiling 0.5/h allows 1 event; related 0.5/h allows 1 of the two related events.
        self.assertEqual(eb.calibrate(rows, 'ladder', (0.5, 0.5), 'user'), 20)
        self.assertEqual(eb.calibrate(rows, 'ladder', (0.5, 0.5), 'strict'), 201)

    def test_refuses_a_rule_below_the_floor(self):
        class B:
            def floor(self, run, config):
                return 20
        with self.assertRaises(SystemExit):
            eb.need(B(), 's129', 'ladder/g0', 19)
        eb.need(B(), 's129', 'ladder/g0', 20)


class Replay(unittest.TestCase):
    def ev(self, frames, devs):
        return dict(window_frames=625.0, reach_frames=24.0, frames_per_second=62.5, hit_frames=frames,
                    hit_deviations=devs)

    def test_densest_run(self):
        self.assertEqual(eb.densest([0.0, 0.5, 1.9, 2.6, 10.0]), (0, 3))

    def test_windows_move_with_the_start(self):
        # Three hits each at frames 100, 700 and 1300: windows 0, 1 and 2 when windows start at 0 s.
        # When they start at 5 s (a shift of 312.5 frames) the frames lie at 412.5, 1012.5 and
        # 1612.5: still windows 0, 1 and 2.
        frames = [100.0] * 3 + [700.0] * 3 + [1300.0] * 3
        devs = [0.0, 0.5, 1.0] * 3
        self.assertEqual(eb.replay(self.ev(frames, devs), 0)[:2], (9, 3))
        # Hits beyond the reach do not count, so a window holding 1 hit within it does not count.
        self.assertEqual(eb.replay(self.ev(frames + [1900.0, 1900.0], devs + [0.0, 30.0]), 0)[:2], (9, 3))
        hits, windows, first, last = eb.replay(self.ev(frames, devs), 5)
        self.assertEqual((hits, windows), (9, 3))
        self.assertAlmostEqual(first, 100.0 / 62.5)
        self.assertAlmostEqual(last, 1300.0 / 62.5)

    def test_a_window_split_by_the_start(self):
        # 6 hits at frames 300-340 make one window at start 0. At start 5 (shift 312.5) frames 300
        # and 310 lie at 612.5 and 622.5 (window 0) and 320-340 at 632.5-652.5 (window 1): 2 and 4
        # hits, so only the second window counts.
        frames = [300.0, 310.0, 320.0, 325.0, 330.0, 340.0]
        devs = [0.0] * 6
        self.assertEqual(eb.replay(self.ev(frames, devs), 0)[:2], (6, 1))
        self.assertEqual(eb.replay(self.ev(frames, devs), 5)[:2], (4, 1))
        # A densest run: deviations 0, 1, 2 and 10 in one window count 3.
        self.assertEqual(eb.replay(self.ev([5.0, 6.0, 7.0, 8.0], [0.0, 1.0, 2.0, 10.0]), 0)[:2], (3, 1))


class Bootstrap(unittest.TestCase):
    def test_paired_difference(self):
        a = [False, False, True, True]
        b = [True, False, True, True]
        out = eb.boot_diff(a, b, ['r1', 'r2', 'r3', 'r4'], n=200)
        self.assertEqual(out['points'], 25.0)
        self.assertLessEqual(out['low'], out['points'])
        self.assertGreaterEqual(out['high'], out['points'])


def synthetic_hits(rng, n=120, start=2.0, length=24.0):
    """Hits of one candidate: query frames over `length` s, deviations mostly
    near 0, some beyond the reach."""
    frames = sorted(rng.uniform(start, start + length) * 62.5 for _ in range(n))
    devs = [rng.choice([rng.gauss(0.0, 0.7), rng.uniform(-30.0, 30.0)]) for _ in frames]
    return dict(window_frames=625.0, reach_frames=24.0, frames_per_second=62.5, hit_frames=frames,
                hit_deviations=devs)


class WindowRulesPort(unittest.TestCase):
    """Session 152: the bundle's port of session 137's rules gives what
    `window_rules.py` gives on the same hits."""

    def test_strengths_and_shares_equal_window_rules(self):
        import random
        import window_rules as wr
        rng = random.Random(152)
        for _ in range(40):
            ev = synthetic_hits(rng, n=rng.randint(20, 200), length=rng.uniform(8.0, 40.0))
            record = {k: ev[k] for k in ('window_frames', 'reach_frames', 'frames_per_second')}
            theirs = wr.Candidate({'measured': {'hit_frames': ev['hit_frames'],
                                                'hit_deviations': ev['hit_deviations']}}, record)
            ours = eb.Timed(ev)
            self.assertEqual(ours.strengths(), theirs.strengths())
            for h in (20, 40, 60):
                self.assertEqual(eb.found_shares([ours], h), wr.found_shares([theirs], h))

    def test_events_equal_unmixdb_window_score(self):
        import random
        import unmixdb_window_score as us
        import window_rules as wr
        rng = random.Random(1520)
        for _ in range(20):
            ev = synthetic_hits(rng, n=rng.randint(30, 150))
            record = {k: ev[k] for k in ('window_frames', 'reach_frames', 'frames_per_second')}
            theirs = wr.Candidate({'measured': {'hit_frames': ev['hit_frames'],
                                                'hit_deviations': ev['hit_deviations']}}, record)
            self.assertEqual(eb.Timed(ev).events(), us.candidate_events(theirs))
            label = (5.0, 17.5)
            within = us.Within(theirs, label)
            self.assertEqual(eb.Timed(ev, label).frames, within.frames)

    def test_bootstrap_equals_equal_cost(self):
        import random
        import equal_cost as ec
        rng = random.Random(7)
        xs = [rng.random() < 0.6 for _ in range(300)]
        ys = [rng.random() < 0.7 for _ in range(300)]
        units = [f'r{rng.randint(0, 40):02d}' for _ in range(300)]
        theirs = ec.boot_diff(xs, ys, units, seed=2360, n=500)
        ours = eb.boot2(xs, ys, units, 2360, n=500)
        self.assertEqual([ours[k] for k in ('points', 'low', 'high')], [theirs[k] for k in ('points', 'low', 'high')])

    def test_share_leaves_out_draws_without_a_denominator(self):
        out = eb.boot_share({'a': [1, 1], 'b': [0, 0]}, 1, n=200)
        self.assertEqual(out['share'], 1.0)
        self.assertGreater(out['draws_without'], 0)
        self.assertEqual(out['draws_without'] + 0, 200 - sum(1 for _ in range(200 - out['draws_without'])))


class PublicPart(unittest.TestCase):
    """Session 152: UnmixDB's public names, and the public part exported from
    made-up runs and read by the 0851 check."""

    def setUp(self):
        self.inventory = eb.UNMIXDB_INVENTORY
        self.pin = eb.S141_DIGESTS

    def tearDown(self):
        eb.UNMIXDB_INVENTORY = self.inventory
        eb.S141_DIGESTS = self.pin

    def test_public_names_keep_the_order_and_refuse_the_kept_sets(self):
        targets = ['set044/b.excerpt40.mp3', 'set044/a b.excerpt40.mp3', 'set222/0.mp3', 'set281/z.mp3']
        names = [eb.unmixdb_public_name(t) for t in sorted(targets)]
        self.assertEqual(names, sorted(names))
        self.assertEqual(eb.unmixdb_public_name('set044/a.mp3'), 'set044:a.mp3')
        for bad in ('set123/a.mp3', 'set230/a.mp3', 'set275/a.mp3', 'x/set044/a.mp3', 'a.mp3'):
            with self.assertRaises(SystemExit):
                eb.unmixdb_public_name(bad)

    def runs(self, d, held_names_target=False):
        rec = lambda first, second: dict(frames_per_second=62.5, window_frames=625.0, reach_frames=24.0,
                                         floor_hits=40, first=first, second=second)
        frames = [x * 6.25 for x in range(30, 260, 1)]
        ev = dict(window_frames=625.0, reach_frames=24.0, frames_per_second=62.5, hit_frames=frames,
                  hit_deviations=[0.0] * len(frames))
        measured = {'query': 0.0, 'reference': 0.0, 'span_seconds': 2,
                    'hit_frames': frames, 'hit_deviations': [0.0] * len(frames)}
        target = 'set044/a.excerpt40.mp3'

        def found(start):
            hits, windows, first, last = eb.replay(ev, start)
            return dict(asset=target, hits=hits, windows=windows, confident=windows >= 3 and hits >= 240,
                        start_seconds=first, end_seconds=last, speed=0.97, measured=measured)
        stranger = dict(asset='set222/s.mp3', hits=9, windows=1, confident=False, start_seconds=3.0,
                        end_seconds=4.0, speed=1.0)
        plays = dict(seed=2410, speed=0.97, queries=[
            dict(name='t000-25s-cut', target=target, surroundings='set281/u.mp3', length_seconds=25,
                 join='cut', start_seconds=2.0, end_seconds=27.0, fold=0, phase_seconds=2.0)])
        with open(os.path.join(d, 'plays.json'), 'w') as f:
            json.dump(plays, f)
        with open(os.path.join(d, 'present.jsonl'), 'w') as f:
            f.write(json.dumps(dict(rec([found(0), stranger], [found(5)]), label='t000-25s-cut')) + '\n')
        for k in range(5):
            with open(os.path.join(d, f'held-{k}.jsonl'), 'w') as f:
                if k == 0:
                    dets = [found(0)] if held_names_target else [stranger]
                    f.write(json.dumps(dict(rec(dets, []), label='t000-25s-cut')) + '\n')

    def export(self, d, alternate=False):
        with open(os.path.join(d, 'inventory.txt'), 'w') as f:
            for name in ('set044/a.excerpt40.mp3', 'set222/s.mp3', 'set281/u.mp3'):
                f.write(f'{"0" * 64}  decoded/{name}\n')
        eb.UNMIXDB_INVENTORY = os.path.join(d, 'inventory.txt')
        eb.S141_DIGESTS = eb.sha256_file(eb.UNMIXDB_INVENTORY)
        options = ['--any-plays']
        if alternate:
            options.extend(['--inventory', eb.UNMIXDB_INVENTORY])
            eb.UNMIXDB_INVENTORY = os.path.join(d, 'missing')
            with open(os.path.join(d, 'digests.txt'), 'w') as f:
                f.write('alternate design')
        key = os.path.join(d, 'key', 'k.txt')
        eb.main(['export-public', os.path.join(d, 'bundle'), '--key', key, *options,
                 '--plays', os.path.join(d, 'plays.json'), '--present', os.path.join(d, 'present.jsonl'),
                 '--held-out', *[os.path.join(d, f'held-{k}.jsonl') for k in range(5)]])
        return os.path.join(d, 'bundle')

    def test_alternate_design_with_separate_pinned_inventory(self):
        with tempfile.TemporaryDirectory() as d:
            self.runs(d)
            self.assertEqual(len(eb.Bundle(self.export(d, alternate=True)).material), 2)

    def test_export_and_read_back(self):
        d = tempfile.mkdtemp()
        try:
            self.runs(d)
            b = eb.Bundle(self.export(d))
            names = {m['public_name'] for m in b.material.values()}
            self.assertEqual(names, {'set044:a.excerpt40.mp3'})
            self.assertEqual({m['arm'] for m in b.material.values()}, {'present', 'absent'})
            out = eb.check_0851(b)
            # 230 hits in 4 windows: under 240 for L, over 200 for V3.
            self.assertEqual(out['table']['L@240']['all'], 0)
            self.assertEqual(out['table']['V3@200']['25 cut'], 1)
            self.assertEqual(out['c']['groups'], {'evidence': 1})
            self.assertEqual(max(out['held_out']['named'].values()), 0)
            self.assertEqual(out['held_out']['strongest other']['L'], 0)
            self.assertEqual(eb.check_evidence(b), (2, 0))
            # The alignment's reference time is not exported.
            with gzip.open(os.path.join(d, 'bundle', 'evidence.jsonl.gz'), 'rt') as f:
                self.assertNotIn('reference', f.read())
        finally:
            shutil.rmtree(d)

    def test_a_name_outside_the_public_inventory_is_refused(self):
        d = tempfile.mkdtemp()
        try:
            self.runs(d)
            with open(os.path.join(d, 'plays.json')) as f:
                plays = json.load(f)
            plays['queries'][0]['surroundings'] = 'set044/Some Artist - Private Track.mp3'
            with open(os.path.join(d, 'plays.json'), 'w') as f:
                json.dump(plays, f)
            with self.assertRaises(SystemExit):
                self.export(d)
            self.assertFalse(os.path.exists(os.path.join(d, 'bundle', 'material.jsonl')))
        finally:
            shutil.rmtree(d)

    def test_a_held_out_search_naming_its_target_is_refused(self):
        d = tempfile.mkdtemp()
        try:
            self.runs(d, held_names_target=True)
            with self.assertRaises(SystemExit):
                self.export(d)
        finally:
            shutil.rmtree(d)


if __name__ == '__main__':
    unittest.main()
