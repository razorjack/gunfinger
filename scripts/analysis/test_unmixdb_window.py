#!/usr/bin/env python3
"""Tests of unmixdb_window_plays.py and unmixdb_window_score.py (session
141). Run: python3 -m unittest scripts/analysis/test_unmixdb_window.py"""

import json
import math
import os
import random
import struct
import sys
import tempfile
import unittest
from array import array

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unmixdb_window_plays as gp  # noqa: E402
import unmixdb_window_score as sc  # noqa: E402

FPS = 62.5
WINDOW = 625.0


def candidate(asset, seconds, per_second, deviation=0.0, hits=None, windows=None, grid=0):
    """A saved detection whose hits lie on the alignment, `per_second` hits
    in each second of query time listed in `seconds` (start, end); its
    search's hits and windows are the replay's at windows from `grid` s
    unless given."""
    frames = []
    for a, b in seconds:
        n = int(round((b - a) * per_second))
        frames += [(a + (k + 0.5) / per_second) * FPS for k in range(n)]
    counted = sc.wr.measure(frames, [deviation] * len(frames), sc.wr.shift_of(grid, WINDOW),
                            WINDOW, 24.0)
    d = {'asset': asset, 'hits': hits if hits is not None else sum(len(m) for _, m in counted),
         'windows': windows if windows is not None else len(counted),
         'confident': False, 'start_seconds': seconds[0][0], 'end_seconds': seconds[-1][1],
         'speed': 0.97, 'key_locked': False,
         'measured': {'query': 0.0, 'reference': 0.0, 'span_seconds': [0, 0],
                      'hit_frames': frames, 'hit_deviations': [deviation] * len(frames)}}
    return d


def record(label, first, second=()):
    return {'label': label, 'frames_per_second': FPS, 'window_frames': WINDOW,
            'reach_frames': 24.0, 'floor_hits': 40, 'first': list(first), 'second': list(second)}


class Generator(unittest.TestCase):
    def test_play_start_has_the_phase(self):
        for phase in (0.0, 0.001, 2.5, 4.999, 5.0, 7.3, 9.999):
            s = gp.play_start(phase)
            self.assertTrue(5.0 <= s < 15.0)
            self.assertAlmostEqual(math.fmod(s, 10.0), phase, places=9)

    def test_cut_is_concatenation(self):
        lead = array('f', [1.0] * 10)
        play = array('f', [2.0] * 6)
        tail = array('f', [3.0] * 4)
        out = gp.assemble(lead, play, tail, 5, 0)
        self.assertEqual(list(out), [1.0] * 5 + [2.0] * 6 + [3.0] * 4)

    def test_fade_lies_inside_the_play(self):
        lead = array('f', [1.0] * 10)
        play = array('f', [2.0] * 8)
        tail = array('f', [4.0] * 5)
        out = gp.assemble(lead, play, tail, 4, 2)
        # lead alone, then the rising play over the falling lead, the play
        # alone, then the falling play over the rising tail, the tail.
        self.assertEqual(len(out), 4 + 8 - 2 + 5)
        self.assertEqual(list(out[:4]), [1.0] * 4)
        self.assertEqual(out[4], 1.0)          # i = 0: lead 1, play 0
        self.assertEqual(out[5], 1.5)          # i = 1: lead 0.5, play 0.5
        self.assertEqual(list(out[6:10]), [2.0] * 4)
        self.assertEqual(out[10], 2.0)         # play 1, tail 0
        self.assertEqual(out[11], 3.0)         # play 0.5, tail 0.5
        self.assertEqual(list(out[12:]), [4.0] * 3)

    def test_wav_header(self):
        data = gp.wav_bytes(array('f', [0.5, -0.25, 0.0]))
        self.assertEqual(data[:4], b'RIFF')
        self.assertEqual(struct.unpack('<I', data[4:8])[0], len(data) - 8)
        fmt = struct.unpack('<HHIIHHH', data[20:38])
        self.assertEqual(fmt, (3, 1, 44100, 176400, 4, 32, 0))
        self.assertEqual(data[-20:-16], b'data')
        self.assertEqual(struct.unpack('<I', data[-16:-12])[0], 12)
        self.assertEqual(array('f', data[-12:]).tolist(), [0.5, -0.25, 0.0])

    def test_folds_and_draws_are_fixed(self):
        targets = [f'set044/t{i:03d}.mp3' for i in range(117)]
        a, b = gp.folds_of(targets, 2410), gp.folds_of(targets, 2410)
        self.assertEqual(a, b)
        sizes = sorted(list(a.values()).count(k) for k in range(5))
        self.assertEqual(sizes, [23, 23, 23, 24, 24])
        sur = [f'set281/s{i}.mp3' for i in range(24)]
        slowed = {t: 46 * 44100 for t in targets + sur}
        d1, d2 = gp.draw(targets, sur, slowed, 2410), gp.draw(targets, sur, slowed, 2410)
        self.assertEqual(d1, d2)
        for d in d1.values():
            self.assertTrue(0 <= d['phase_drawn'] < 10)
            self.assertLessEqual(d['play_from'] + 25 * 44100, 46 * 44100)
            self.assertLessEqual(d['tail_from'] + 8 * 44100, 46 * 44100)
            self.assertGreaterEqual(d['tail_from'] - d['lead_from'], 18 * 44100)

    def test_kept_sets_are_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = os.path.join(tmp, 'mixotic-set123-excerpts')
            os.mkdir(folder)
            from pathlib import Path
            with self.assertRaises(SystemExit):
                gp.excerpts([Path(folder)])


class Scorer(unittest.TestCase):
    def test_merge_and_iou(self):
        self.assertEqual(sc.merge([(5, 7), (1, 3), (2, 4)]), [(1, 4), (5, 7)])
        self.assertAlmostEqual(sc.iou((0, 10), (5, 15)), 5 / 15)
        self.assertEqual(sc.iou((0, 1), (2, 3)), 0.0)

    def test_score_play(self):
        label = (10.0, 25.0)
        s = sc.score_play({'t': [(12.0, 24.0)], 'x': [(1.0, 3.0)]}, 't', label)
        self.assertTrue(s['any'] and s['event'])
        self.assertEqual(s['false_events'], 1)
        self.assertAlmostEqual(s['right_seconds'], 12.0)
        self.assertAlmostEqual(s['wrong_seconds'], 2.0)
        s = sc.score_play({'t': [(24.0, 27.0)]}, 't', label)
        self.assertTrue(s['any'])
        self.assertFalse(s['event'])          # IoU 1/17
        self.assertEqual(s['false_events'], 1)
        self.assertAlmostEqual(s['wrong_seconds'], 2.0)

    def test_record_events_by_rule(self):
        # A 15 s play from 7 s: 3 s in window 0, 10 s in window 1, 2 s in
        # window 2 on the first grid; on windows from 5 s, 8 s and 7 s.
        d = candidate('t', [(7.0, 22.0)], 20)
        rec = sc.Record(record('q', [d]))
        e = rec.events('L@0', 240)
        self.assertEqual(list(e), ['t'])     # 60 + 200 + 40 = 300 in 3 windows
        self.assertEqual(rec.events('L@5', 240), {})   # 2 windows
        self.assertIn('t', rec.events('L2r', 240))
        self.assertIn('t', rec.events('V3', 240))
        self.assertIn('t', rec.events('W2', 240))
        self.assertEqual(rec.events('A15', 240), {})   # span 14.95 s
        (span,) = rec.events('Z20', 240)['t']
        self.assertAlmostEqual(span[0], 7.025, places=3)
        self.assertAlmostEqual(span[1], 21.975, places=3)
        # The search's own detection, as L and L+S see it.
        self.assertEqual(rec.events('L', 240), {'t': [(7.0, 22.0)]})
        weak = candidate('t', [(7.0, 22.0)], 20, hits=200)
        rec = sc.Record(record('q', [weak], [d]))
        self.assertEqual(rec.events('L', 240), {})
        self.assertEqual(rec.events('L+S', 240), {'t': [(7.0, 22.0)]})

    def test_causes_split_placement_from_evidence(self):
        # Found at some start but not at 0: a 20 s play from exactly 10 s
        # fills 2 windows on the first grid, 3 from 5 s. A weak play fails
        # everywhere; hits outside the play's span are not credited.
        placed = candidate('t', [(10.0, 30.0)], 20)
        weak = candidate('t', [(10.0, 30.0)], 5)
        outside = candidate('t', [(0.0, 20.0)], 20)
        rows = []
        for i, (d, label) in enumerate([(placed, (10.0, 30.0)), (weak, (10.0, 30.0)),
                                        (outside, (21.0, 36.0))]):
            rec = sc.Record(record(f'q{i}', [d]))
            rows.append({'name': f'q{i}', 'target': f'r{i}', 'length': 20, 'join': 'cut',
                         'present': {'L@240': sc.score_play({}, 't', label)},
                         'first': [sc.Within(c, label) for c in rec.target_first['t']],
                         'detected': True, 'unknown': False})
        out = sc.causes(rows)
        self.assertEqual(out['groups'], {'placement': 1, 'evidence': 2})
        self.assertEqual(out['search_conditions'], {'too few windows': 1, 'too few hits': 2})


class EndToEnd(unittest.TestCase):
    def test_score_reads_both_arms(self):
        with tempfile.TemporaryDirectory() as tmp:
            queries, present, held = [], [], []
            for i in range(4):
                name = f't{i:03d}-20s-cut'
                start = 10.0 + 1.5 * i
                queries.append({'name': name, 'target': f'set044/r{i}', 'fold': i % 2,
                                'length_seconds': 20, 'join': 'cut', 'start_seconds': start,
                                'end_seconds': start + 20, 'phase_seconds': start % 10})
                d = candidate(f'set044/r{i}', [(start, start + 20)], 20)
                d5 = candidate(f'set044/r{i}', [(start, start + 20)], 20, grid=5)
                present.append(record(name, [d], [d5]))
                other = candidate('set044/x', [(1.0, 4.0)], 20, hits=60, windows=1)
                held.append(record(name, [other] if i == 3 else []))
            plays = os.path.join(tmp, 'plays.json')
            with open(plays, 'w') as f:
                json.dump({'queries': queries, 'lengths': [20]}, f)

            def lines(path, recs):
                with open(path, 'w') as f:
                    for r in recs:
                        f.write(json.dumps(r) + '\n')
            lines(os.path.join(tmp, 'p.jsonl'), present)
            lines(os.path.join(tmp, 'h0.jsonl'), [r for r, q in zip(held, queries) if q['fold'] == 0])
            lines(os.path.join(tmp, 'h1.jsonl'), [r for r, q in zip(held, queries) if q['fold'] == 1])
            old, sc.EXPECTED, sc.BOOT = sc.EXPECTED, 4, 200
            try:
                out = sc.score(sc_args(plays, tmp))
            finally:
                sc.EXPECTED, sc.BOOT = old, 10000
            self.assertEqual(out['found']['L@240']['all']['any'], 3)   # phase 0 is lost
            self.assertEqual(out['found']['L+S@240']['all']['any'], 4)
            self.assertEqual(out['registered']['a']['found_b'], 4)
            self.assertEqual(out['held_out']['by_system']['L@240']['queries_naming_a_file'], 0)
            # The held-out search of a query's own target stops the scorer.
            held[0]['first'] = [candidate('set044/r0', [(1.0, 4.0)], 20)]
            lines(os.path.join(tmp, 'h0.jsonl'), [r for r, q in zip(held, queries) if q['fold'] == 0])
            old = sc.EXPECTED
            sc.EXPECTED = 4
            try:
                with self.assertRaises(SystemExit):
                    sc.score(sc_args(plays, tmp))
            finally:
                sc.EXPECTED = old


def sc_args(plays, tmp):
    import argparse
    return argparse.Namespace(plays=plays, plays_sha256=None, present=os.path.join(tmp, 'p.jsonl'),
                              present_report=None,
                              held_out=[os.path.join(tmp, 'h0.jsonl'), os.path.join(tmp, 'h1.jsonl')],
                              cost=None, cost_sha256=None)


if __name__ == '__main__':
    unittest.main()
