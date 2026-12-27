import unittest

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
