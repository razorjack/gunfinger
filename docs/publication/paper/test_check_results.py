"""Invented plays and mutations of the published aggregate text."""

import json
from pathlib import Path
from unittest.mock import patch
import subprocess
import sys
import tempfile
import unittest

import check_results as check
import window_results as results
from test_unmixdb_window import candidate, record


class Plays(unittest.TestCase):
    def test_control_loss_keeps_the_failed_bands_for_comparison(self):
        q = dict(name='example', target='t', surroundings='s', start_seconds=1, end_seconds=16,
                 phase_seconds=1, join='fade', length_seconds=15)
        item = dict(score=dict(plays=[dict(level='miss')]))
        def call(start):
            d = candidate('t', [(start, 16)], 25)
            return results.play(q, record('example', [d]), item, record('example', []))
        a, b = call(1), call(5)
        self.assertTrue(a['any']['recount'])
        self.assertTrue(b['any']['neither'])
        self.assertEqual(a['bands'], [[100, 250, 25]])
        self.assertEqual(b['bands'], [[250, 25]])

    def test_missing_first_fit_still_counts_as_a_gain(self):
        q = dict(name='example', target='t', surroundings='s', start_seconds=1, end_seconds=16,
                 phase_seconds=1, join='cut', length_seconds=15)
        second = candidate('t', [(1, 16)], 20, grid=5)
        second['confident'] = True
        item = dict(score=dict(plays=[dict(level='miss')]))
        for first in ([], [candidate('t', [(1, 16)], 20)]):
            row = results.play(q, record('example', first, [second]), item, record('example', []))
            s = row['any']
            self.assertTrue(s['rescued'])
            self.assertEqual(s['second'], not first)
            for k in ('measured', 'A', 'B', 'C', 'frozen', 'identical'):
                self.assertEqual(s[k], bool(first))
        with self.assertRaisesRegex(ValueError, 'unexpected event'):
            results.play(q, record('example', [], [second]), item, record('example', [], [second]))

    def test_equal_totals_and_bad_order(self):
        def row(name, found):
            return dict(name=name, any={k: found for k in results.ms.RULES})
        old = [row('a', True), row('b', False)]
        with self.assertRaisesRegex(ValueError, 'individual credits'):
            results.changes(old, [row('a', False), row('b', True)], False)
        with self.assertRaisesRegex(ValueError, 'unpaired'):
            results.changes(old, old[::-1], False)
        with self.assertRaises(ValueError):
            results.changes(old, old[:1], False)

    def test_missing_wrong_version_and_stale_score_fail_privately(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / 'invented'
            control = root / 'control'
            control.mkdir(parents=True)
            for version in ('v2', 'v3'):
                info = dict(revision='a' * 40, matching=check.starts.VERSIONS[version])
                (control / 'versions.json').write_text(json.dumps(info))
                for selected in ('v2', 'v3'):
                    with self.assertRaisesRegex(ValueError, 'wrong matcher|SHA-256'):
                        (control / 'score.json').write_text('{}')
                        check.starts.inputs(root, check.starts.VERSIONS[selected])
                (control / 'score.json').unlink()
                out = subprocess.run([sys.executable, '-IB', check.__file__, '--' + version, root],
                                     capture_output=True, text=True)
                self.assertEqual((out.returncode, out.stdout), (1, ''))
                self.assertNotIn('invented', out.stderr)
                self.assertIn('FileNotFoundError', out.stderr)


class Draft(unittest.TestCase):
    paper = (check.HERE / 'draft.md').read_text()
    methods = (check.HERE / 'methods.md').read_text()
    recipe = (check.HERE / '../unmixdb-window-test.md').read_text()

    def test_control_interval_in_percentage_points_and_retention_in_percent(self):
        gain = dict(points=13.68, low=11.11, high=16.24, queries=702)
        retained = dict(recordings_resampled=97, percentile95=[.947, 1])
        check.control_text(self.paper, gain, retained, .57)
        for old, new in [('94.7%', '91.3%'), ('97 targets', '117 targets'),
                         ('13.68 percentage points', '13.68%')]:
            with self.assertRaises(ValueError):
                check.control_text(self.paper.replace(old, new), gain, retained, .57)

    def test_headline_direction_and_populations(self):
        def verify(text):
            check.headline(text, dict(n=702, both=94, rescued=96, second=2, recount=6),
                           dict(n=5616, both=631, rescued=691, second=60, recount=29),
                           {'L': 10, 'L+S': 19, 'L2r': 19, 'neither': 916, 'n': 936}, 117)
        verify(self.paper)
        for a, b in [('(v2)', '(v3)'), ('missing 60', 'missing 29'), ('Search alone', 'Recount alone'),
                     ('of the 96 gains', 'of the 94 gains'), ('seven-second fades', 'three-second fades')]:
            with self.subTest(a=a), self.assertRaises(ValueError):
                verify(self.paper.replace(a, b))

    def test_table_labels_and_order(self):
        def verify(text):
            rows = check.table(text, '2', 'Hits available or selected | First study | Extension')
            check.check_rows(rows[2:], [('Earlier winners alone suffice', 94, 619),
                                        ('All earlier winners survive', 48, 366),
                                        ('Recount chose exactly those winners', 33, 272)])
        verify(self.paper)
        for old, new in [('First study | Extension', 'Extension | First study'), ('619', '622'),
                         ('All earlier winners survive', 'Earlier winners alone suffice'),
                         ('48 | 366', '33 | 272'), ('Table 2.', 'Table 1.')]:
            with self.subTest(old=old), self.assertRaises(ValueError):
                verify(self.paper.replace(old, new))

    def test_table_populations(self):
        for number, column, old, new in [
                ('1', 'Plays', 'the original misses', 'all generated plays'),
                ('1', 'Plays', 'a second search', 'a second decision'),
                ('2', 'Hits available or selected', 'only in-play hits', 'only out-of-play hits')]:
            header = column + ' | First study | Extension'
            check.table(self.paper, number, header)
            with self.subTest(old=old), self.assertRaises(ValueError):
                check.table(self.paper.replace(old, new), number, header)

    def test_version_columns(self):
        for version, total, extra, strict in [('v2', 563, 6, 48), ('v3', 562, 5, 49)]:
            c = dict(n=702, miss=239, both=94, second=2, recount=extra, neither=143-extra,
                     rescued=96, C=strict, frozen=94, lost=94-strict, identical=33, L2r=total)
            x = dict(rescued=691, C=414-strict, identical=320-strict)
            check.version_cells(self.recipe, version, c, x)
            for old, new in [('563 | 562', '562 | 563'), ('46 | 45', '45 | 46'),
                             ('allowing losses on those', 'with observed losses on those')]:
                with self.subTest(old=old), self.assertRaises(ValueError):
                    check.version_cells(self.recipe.replace(old, new), version, c, x)

    def test_percentage_points_and_retention_are_different_scales(self):
        def cell(both, gains, share, difference, limits, targets, kept, n):
            return dict(plays=dict(both=both, rescued=gains, n=n), retention=both/gains,
                        bootstrap=dict(retention=dict(ci=share, empty=0), difference=dict(ci=limits)),
                        targets=dict(rescued=targets), all_kept=kept, difference=difference)
        data = dict(all=cell(631, 691, [.883, .939], -.55, [-.96, -.16], 111, 69, 5616),
                    both_long=cell(291, 317, [.883, .950], -.21, [-.71, .28], 100, 78, 2808))
        check.extension(self.paper, self.methods, data)
        for old, new in [('−0.55 points', '−0.55%'), ('−0.16', '+0.16'), ('93.9%', '95.0%'),
                         ('All plays.', 'Seven-second fades.'), ('unresolved', 'successful'),
                         ('subtract Search from Recount', 'subtract Recount from Search'),
                         ('only the plays that Search recovered', 'every play in the population'),
                         ('includes every play', 'includes only the recoveries'),
                         ('40 targets', '40 plays'), ('117 whole targets', '97 whole targets')]:
            with self.subTest(old=old), self.assertRaises(ValueError):
                check.extension(self.paper.replace(old, new), self.methods.replace(old, new), data)


    def test_correction_populations(self):
        c = dict(rescued=96, C=48, frozen=94, identical=33, L2r=563)
        x = dict(rescued=691, C=366)
        run = dict(first=dict(plays=c), primary=dict(all=dict(plays=x)))
        check.correction(self.paper, self.methods, 'v2', run)
        for old, new in [('in the first study and from', 'in the extension and from'),
                         ('In the first study Recount fell', 'In the extension Recount fell'),
                         ('under v2 and v3', 'under v3 and v2')]:
            with self.subTest(old=old), self.assertRaises(ValueError):
                check.correction(self.paper.replace(old, new), self.methods, 'v2', run)


class Replay(unittest.TestCase):
    def test_replay_one_gain_with_identical_winners(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        q = dict(name='example', target='t', surroundings='s', start_seconds=1, end_seconds=16,
                 phase_seconds=1, join='long', length_seconds=15, fold=0, seconds=35,
                 reference_start_seconds=0, fade_seconds=7)
        design = dict(queries=[q], targets=['t'], folds=1, fold_of={'t': 0})
        first, second = [candidate('t', [(1, 16)], 20, grid=g) for g in (0, 5)]
        for d in (first, second):
            frames = d['measured']['hit_frames']
            d.update(start_seconds=frames[0]/62.5, end_seconds=frames[-1]/62.5)
        second['confident'] = True
        present = record('example', [first], [second])
        held = record('example', [])

        def write(path, data):
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(data))

        ms = results.ms
        for base in (root / 'control', root / 'study/0'):
            directory = base / 'Q' if base.name == 'control' else base
            write(directory / 'plays.json', [q])
            for arm, rec in [('present', present), ('fold-0', held)]:
                truth = ms.mc.truth(directory, [q], arm)
                write(directory / f'truth-{arm}.json', truth)
                item = dict(mix=truth['mixes'][0]['mix'], detections=rec['first'],
                            score=dict(plays=[dict(level='miss')]))
                run = base / 'R' / arm
                write(run / 'evidence.jsonl', rec)
                write(run / 'reports' / f'external-mixes-truth-{arm}.json',
                      dict(indexed_assets=len(rec['first']), mixes=[item]))
        row = ms.paired(q, results.sc.Record(present), results.sc.Record(held))
        audit = dict(present=dict(queries=1, measured=2), held=dict(queries=1, measured=0))
        cell = ms.cell([row], 'any')
        boot = dict(cell, bootstrap=ms.bootstrap([row], 'any'))
        control = dict(audit=audit, any=dict(all=cell), event=dict(all=cell))
        ext = dict(all=boot, both_long=boot)
        write(root / 'control-check.json', dict(control=control))
        write(root / 'result.json', dict(control=control, audit=audit, any=ext, event=ext,
                                         robustness='unresolved'))
        stats = dict(counts=dict(cell['plays'], identical=1))
        write(root / 'statistics.json', dict(control=stats, extension=stats, both_long=stats))
        found = {'L@240': False, 'L+S@240': True, 'L2r@240': True}
        pair = dict(target='t', present={k: dict(any=v) for k, v in found.items()})
        gain = results.sc.paired([pair], *results.sc.PRIMARY_A)
        gain['reading'] = results.sc.claim_a(gain['diff'])
        score = dict(registered=dict(a=gain), figure=[dict(q, found=found, length=15)])
        write(root / 'control/score.json', score)
        with patch.object(check.starts, 'inputs', return_value=design), patch.object(check.starts, 'BATCHES', [0]):
            run = results.replay(root, 'v2')
        self.assertEqual(run['primary']['both_long']['plays']['identical'], 1)
        found['L2r@240'] = False
        with self.assertRaisesRegex(ValueError, 'control play'):
            results.control_intervals(run['control'], score)

    def test_paired_examples_and_offsetting_replacements(self):
        def row(name, strict):
            return dict(name=name, first=1, second_credit=False, survival=(12, 12),
                        any=dict.fromkeys(results.ms.RULES, False) |
                        dict(C=strict, frozen=True, recount=False, neither=True))

        old, new = row('gain', False), row('gain', True)
        old.update(survival=(10, 12))
        lost = row('loss', False)
        lost.update(length=15, join='fade', bands=[[4, 240, 3]])
        lost['any'].update(L2r=True, recount=True)
        blank = row('loss', False)
        blank['bands'] = [[5, 245]]
        self.assertEqual(results.changes([old, lost], [new, blank], True)[0], (10, 12))
        kept = row('kept', False)
        kept['any'].update(dict.fromkeys(results.ms.RULES, True))
        extra = dict(kept, second_credit=True, first=2)
        self.assertEqual(results.changes([new, kept], [old, extra], False)[2], 1)
        old['any']['L2r'] = True
        extra['any'] = dict(kept['any'], L2r=False)
        with self.assertRaisesRegex(ValueError, 'individual credits'):
            results.changes([new, kept], [old, extra], False)


if __name__ == '__main__':
    unittest.main()
