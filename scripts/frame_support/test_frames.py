"""Fabricated fixtures. Run from this directory with S set to private scratch."""
from collections import Counter
from io import BytesIO
import json
import os
from pathlib import Path
import random
import subprocess
import tempfile
import unittest
from unittest.mock import patch
import study
import wave

from recount import assess, events, frame, lines, passes, retain, verify
from score import check_passing, compare, outcome
from study import S, SELECTIONS, copy_trace


def grid(*sizes):
    return [dict(w=i, n=abs(n), frames=2 if n > 0 else 1) for i, n in enumerate(sizes)]


class Recount(unittest.TestCase):
    def test_exact_inverse_and_half_step_guard(self):
        for locked in (True, False):
            for speed in (.96, 1., 1.03):
                hop = round(128/speed)
                def index(peak):
                    t = 113/8000 * 62.5 + peak*(hop*speed/128)/speed
                    return frame(t, 113, 180000, speed, locked, hop)
                self.assertEqual([index(v) for v in (50-31/64, 50, 50+31/64, 51-31/64)],
                                 [50, 50, 50, 51])
                for v in (50.5, 50.1, 2000):
                    with self.assertRaises(ValueError):
                        index(v)

    def test_fft_size_depends_on_playback(self):
        self.assertEqual(frame(0, 0, 1024, .94, True, 136), 0)
        with self.assertRaises(ValueError):
            frame(0, 0, 1024, .94, False, 136)

    def test_tied_later_run_never_replaces_one_frame(self):
        raw = [(3.125, 0), (3.25, 1), (3.25, 2), (7, 5), (8, 6), (9, 7)]
        chosen, ids = lines(raw, [3, 3, 3, 7, 8, 9], 0)
        self.assertEqual(ids, {0, 1, 2})
        self.assertEqual(chosen, grid(-3))
        self.assertEqual(retain(chosen), [])

    def test_shift_and_minimum_three_entries(self):
        raw = [(312, 0), (312, 1), (312.5, 2)]
        self.assertEqual(lines(raw, [312, 312, 313], 312.5), ([], set()))
        self.assertEqual(lines(raw, [312, 312, 313], 0)[0], grid(3))

    def test_minima(self):
        self.assertTrue(passes(retain(grid(-3, 3, 234, 3))))
        self.assertFalse(passes(retain(grid(-3, 3, 233, 3))))
        self.assertFalse(passes(retain(grid(-4, 240, 3))))

    def test_alternatives_and_shortfalls(self):
        counts = Counter()
        good = grid(3, 234, 3)
        lost = grid(-3, 234, 3)
        few = grid(200, 300)
        light = grid(3, 233, 3)
        self.assertFalse(assess([[few, light], [light, few]], counts))
        self.assertTrue(assess([[good, lost], [grid(3, 230, 4, -3), grid(-4, 237, 3)]], counts))
        self.assertEqual([counts[k] for k in ('other_grid', 'file_other_segment', 'fail_both',
                                             'fail_windows', 'fail_hits')], [1]*5)

    def test_frozen_group(self):
        row = dict(file=3, B=True, L=True, span=[2, 14])
        fits = [(grid(-3, 234, 3), [2, 14]), (grid(3, 234, 3), [4, 16])]
        self.assertEqual(events([(row, fits)], 'B', True, Counter()), ([[3, 2, 16]],)*2)
        self.assertEqual(events([(row, fits)], 'B', False, Counter()), ([[3, 2, 14]],)*2)
        self.assertEqual(events([(row, fits)], 'L', True, Counter()), ([[3, 2, 14]], []))

    def test_extra_wrong_and_changed_event(self):
        old = [[0, 0, 3], [1, 1, 4]]
        new = [[1, 5, 9], [2, 1, 4]]
        calls = dict(base=old, filter=old, pair=new, combined=new)
        scores = {m: outcome(v, 0, (0, 10), {1, 2}) for m, v in calls.items()}
        row = compare(calls, scores, True, {})
        self.assertEqual([row['base_combined_'+k] for k in (
            'co>sub', 'add_already', 'drop_raw', 'add_pairs', 'add_events', 'add_ambiguous')],
            [1, 1, 1, 1, 2, 2])

    def test_two_passing_grids_in_one_file(self):
        both = [[grid(3, 234, 3), grid(4, 240, 3)]]
        check_passing(both, 2, True)
        for count, confident in [(1, True), (2, False)]:
            with self.assertRaises(ValueError):
                check_passing(both, count, confident)

    def test_separate_event_can_survive_without_rescuing_the_first(self):
        for start, n in [(5, 1), (12, 0)]:
            rows = [(dict(file=2, L=True, span=[0, 10]), [(grid(-3, 234, 3), None)]),
                    (dict(file=2, L=True, span=[start, 25]), [(grid(3, 234, 3), None)])]
            counts = Counter()
            before, after = events(rows, 'L', False, counts)
            self.assertEqual((counts['file_other_segment'], counts['event_other_segment']), (1, n))
            self.assertEqual((len(before), len(after)), (2-n, 1))

    def test_archive_link_is_limited_to_the_assigned_name(self):
        with tempfile.TemporaryDirectory(dir=S) as directory, patch.object(study, 'W', Path(directory)):
            root = Path(directory)
            path = root / 's176/input/mixotic-set044-excerpts.zip'
            path.parent.mkdir(parents=True)
            data = root / 'datasets' / path.name
            data.parent.mkdir()
            data.write_bytes(b'fixture')
            path.symlink_to(data)
            self.assertEqual(study.archive_digest(path), study.digest(data))
            path.unlink()
            path.symlink_to(data.with_name('other.zip'))
            with self.assertRaises(ValueError):
                study.archive_digest(path)

    def test_trace_limit(self):
        self.assertEqual(copy_trace(BytesIO(b'abc'), BytesIO(), 3), 3)
        dest = BytesIO()
        with self.assertRaises(ValueError):
            copy_trace(BytesIO(b'abc'), dest, 2)
        self.assertFalse(dest.getvalue())

    def test_release_probe(self):
        with tempfile.TemporaryDirectory(dir=S) as directory:
            root = Path(directory)
            noise = random.Random(208).randbytes(8000*35*2)
            for sub in ('library', 'query'):
                (root / sub).mkdir()
                with wave.open(str(root / sub / '0.wav'), 'wb') as audio:
                    audio.setparams((1, 2, 8000, 0, 'NONE', ''))
                    audio.writeframes(noise)
            for mode in SELECTIONS:
                output = subprocess.check_output([S / 'target/release/gunfinger', root / 'library',
                                                  root / 'query', '1'], env=dict(os.environ, SELECTION=mode))
                _, line = output.splitlines()
                rows = json.loads(line)['rows']
                cases = [(d, verify(d, rows['n'])) for d in rows['detections']]
                for rule in ('L', 'B'):
                    before, after = events(cases, rule, True, Counter())
                    self.assertTrue(before)
                    self.assertEqual(before, after)
