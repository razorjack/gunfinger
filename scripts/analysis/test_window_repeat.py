from dataclasses import replace
import hashlib
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import window_repeat as repeat


class Comparisons(unittest.TestCase):
    def test_equal_totals_can_hide_a_replacement(self):
        old = dict(events={'a': [(0, 10)]}, any=True, event=True)
        new = dict(events={'b': [(0, 10)]}, any=False, event=False)
        counts, largest = repeat.event_delta(old, new)
        self.assertEqual((counts['added'], counts['removed'], counts['paired']), (1, 1, 0))
        self.assertEqual((counts['any_loss'], counts['event_loss'], largest), (1, 1, 0))

    def test_unique_event_only_and_strict_thresholds(self):
        old = dict(events={'a': [(0, 10)], 'b': [(0, 5), (10, 15)]})
        new = dict(events={'a': [(.1, 10)], 'b': [(0, 15)]})
        counts, largest = repeat.event_delta(old, new)
        self.assertEqual((counts['ambiguous'], counts['paired'], largest), (1, 1, .1))
        self.assertEqual((counts['moved'], counts['over_ms'], counts['over_100ms']), (1, 1, 0))

    def test_second_search_can_change_without_changing_the_union(self):
        q = dict(target='t', start_seconds=1, end_seconds=10)
        d = dict(asset='x', hits=241, windows=3, confident=True, start_seconds=0, end_seconds=8)
        pair = [repeat.decisions(q, dict(first=[d], second=ds), False, False) for ds in ([d], [])]
        self.assertEqual(pair[0]['L+S@240'], pair[1]['L+S@240'])
        self.assertNotEqual(pair[0]['second@240'], pair[1]['second@240'])

    def test_weak_candidate_changes_are_visible(self):
        d = dict(asset='t', hits=4, windows=1, confident=False)
        counts = repeat.grid_delta([d], [dict(d, hits=6)])
        self.assertEqual((counts['hits'], counts['changed'], counts['confident']), (1, 1, 0))

    def test_reordering_does_not_change_fields(self):
        ds = [dict(asset=a, hits=n, confident=False) for a, n in [('x', 5), ('y', 9)]]
        counts = repeat.grid_delta(ds, ds[::-1])
        self.assertEqual((counts['order_only'], counts['paired'], counts['hits']), (1, 2, 0))
        counts = repeat.grid_delta(ds, [ds[0], ds[0]])
        self.assertEqual((counts['removed'], counts['ambiguous'], counts['paired']), (1, 1, 0))

    def test_failed_report_credit(self):
        with self.assertRaisesRegex(ValueError, 'credit differs'):
            repeat.check_credit(dict(score=dict(plays=[dict(level='possible')])),
                                {'L@240': dict(any=True)})

    def test_union_can_lose_iou_credit(self):
        q = dict(target='t', start_seconds=1, end_seconds=10)
        d = dict(asset='t', hits=241, windows=3, confident=True, start_seconds=0, end_seconds=8)
        row = repeat.decisions(q, dict(first=[d], second=[dict(d, end_seconds=40)]), True, False)
        self.assertTrue(row['L@240']['event'])
        self.assertFalse(row['L+S@240']['event'])
        self.assertIn('L@5@240', row)


class References(unittest.TestCase):
    def test_control_references_remain_distinct(self):
        recipe = repeat.runner.recipe
        old, new = [recipe.REFERENCES[v] for v in ('lines-chains-v2', 'lines-chains-v3')]
        self.assertEqual((old.strict, new.strict), (48, 49))
        self.assertNotEqual(old.score, new.score)
        self.assertEqual(recipe.TOTALS['L2r@240'], 563)
        self.assertEqual(recipe.CELLS['L2r@240'][1], 37)
        for ref in (old, new):
            self.assertEqual(sum(ref.cells['L2r@240']), ref.totals['L2r@240'])
            self.assertEqual(sum(ref.misses.values()), 239)
            self.assertEqual(463 + ref.misses['both'] + ref.misses['shifted_only'],
                             ref.totals['L2r@240'])

    def test_historical_and_unknown_versions(self):
        recipe = repeat.runner.recipe
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            info = root / 'versions.json'
            info.write_text('{"revision":"fixture"}')
            self.assertEqual(recipe.matching(root), 'lines-chains-v2')
            info.write_text('{"matching":"lines-chains-v3"}')
            self.assertEqual(recipe.matching(root), 'lines-chains-v3')
            info.write_text('{"matching":"future"}')
            with self.assertRaisesRegex(ValueError, 'No window study reference'):
                recipe.matching(root)

    def test_reversed_or_repeated_runs_fail_before_output(self):
        recipe = repeat.runner.recipe
        with tempfile.TemporaryDirectory() as tmp:
            old, new, out = [Path(tmp) / name for name in ('old', 'new', 'out')]
            refs = {}
            for root, version in ((old, recipe.ORIGINAL), (new, recipe.CURRENT)):
                score = root / 'control/score.json'
                score.parent.mkdir(parents=True)
                score.write_bytes(version.encode())
                digest = hashlib.sha256(score.read_bytes()).hexdigest()
                refs[version] = replace(recipe.REFERENCES[version], score=digest)
            with patch.dict(recipe.REFERENCES, refs):
                for left, right in ((new, old), (old, old), (new, new)):
                    with self.assertRaisesRegex(ValueError, 'score.json SHA-256'):
                        repeat.audit(left, right, out)
                    self.assertFalse(out.exists())

    def test_pins_cannot_be_exchanged(self):
        runner = repeat.runner
        recipe = runner.recipe
        old, new = 'lines-chains-v2', 'lines-chains-v3'
        self.assertEqual(len(runner.PINS[new]), 3)
        self.assertEqual(runner.PINS[old][:2], (runner.CONTROL, runner.RESULT))
        for a, b in zip(runner.PINS[old], runner.PINS[new], strict=True):
            self.assertNotEqual(a, b)
            with self.assertRaisesRegex(ValueError, 'expected'):
                recipe.check('digest', a, b)
