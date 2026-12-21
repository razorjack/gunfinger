"""Synthetic fixtures only."""

import unittest

import scoring_audit as audit


def detection(hits, windows, pooled, shifted=0):
    return dict(asset='a', hits=hits, windows=windows,
                overlapping=dict(hits=pooled, windows=3, shifted_hits=shifted, shifted_windows=3))


class Plays(unittest.TestCase):
    def test_pool_counts_hit_indices_once_and_does_not_read_second(self):
        record = dict(window_frames=10, frames_per_second=1, reach_frames=24,
                      first=[dict(asset='a', hits=120, windows=2, confident=False,
                                  measured=dict(hit_frames=[2, 8, 14] * 40, hit_deviations=[0]*120))],
                      second=[dict(asset='a', confident=True)])
        files = audit.passing(record)
        self.assertEqual([r for r in files if files[r]], ['S', 'second'])
        record['first'][0]['hits'] = 240
        record['first'][0]['measured'] = dict(hit_frames=[2, 8, 14] * 80, hit_deviations=[0]*240)
        files = audit.passing(record)
        self.assertEqual({r for r in files if files[r]}, {'S', 'second', 'V200', 'V240', 'W187', 'W240'})

    def test_title_only_changes_eligibility_and_rescue_origin(self):
        files = dict(L={'t'}, S={'t', 'a'}, D={'t'}, second={'a'}, recount={'t'})
        groups = {'a': 'a', 't': 'b', 'x': 'partner'}
        self.assertEqual(audit.rescue(audit.credit(files, groups, [], 'ab')['found']), 'ineligible')
        self.assertEqual(audit.rescue(audit.credit(files, groups, [], 'a')['found']), 'search')
        files['L'].clear()
        score = audit.credit(files, groups, [], 'ab')
        self.assertEqual(audit.rescue(score['found']), 'shared')
        self.assertFalse(score['same_file'])

    def test_bootstrap_skips_no_rescue_and_preserves_sign(self):
        result = audit.bootstrap({'b': (0, 0), 'a': (0, 0)}, n=100)
        self.assertEqual(result, dict(interval=None, skipped=100, targets=2))
        self.assertEqual(audit.bootstrap({'a': (-1, 10)}, 100, 10)['interval'], [-10, -10])
        units = {'b': (1, 1), 'a': (0, 2)}
        self.assertEqual(audit.bootstrap(units, n=100), audit.bootstrap(dict(reversed(units.items())), n=100))


class Stress(unittest.TestCase):
    def test_fallback_and_boundaries(self):
        p = audit.accepted(detection(240, 3, 241))
        self.assertTrue(p['V242+L'] and p['V200'])
        self.assertFalse(p['V242'])
        p = audit.accepted(detection(187, 2, 200, 240))
        self.assertTrue(p['W187'] and p['V200'] and p['D'])
        self.assertFalse(p['V240'] or p['W240'] or p['L'])

    def test_clipped_durations_and_alternate(self):
        scenario = dict(name='a', played='f', played_recording=['g'],
                        passage_start_seconds=2, passage_end_seconds=17.4)
        keys = audit.expected_keys(dict(scenarios=[scenario]), [('a', 10, 'source left out', 0)],
                                   lambda f: {f})
        self.assertEqual(len(keys), 60)
        self.assertEqual(keys['a', 15, 'source left out', 3], (2, 18.4, {'f'}))

    def test_membership_preserves_own_recordings_and_excludes_other_families(self):
        scenarios = [dict(name='x-1', played_recording=['a', 'copy'], related_recording=['b']),
                     dict(name='x-2', played_recording=['b'], related_recording=['c']),
                     dict(name='y-1', played_recording=['d'], related_recording=['e'])]
        family = {'x-1': 1, 'x-2': 1, 'y-1': 2}
        versions = audit.development_versions(scenarios, family)
        self.assertEqual(versions, {'x-1': {'c'}, 'x-2': {'a', 'copy'}, 'y-1': set()})
        family['y-1'] = 1
        with self.assertRaises(ValueError):
            audit.development_versions(scenarios, family)

    def test_file_swaps_and_unknown_roles(self):
        k = ('s', 10, 'everything', 0)
        a, b, t = (k, 'a'), (k, 'b'), (k, 't')
        selected = {r: {a} for r in audit.POLICIES}
        selected['W187'] = {b, t}
        summary, cells = audit.stress_counts(selected, {a: 'related', b: 'unknown', t: 'played'},
                                             [k], {'s': 'f'}, {'s': 'p'})
        self.assertEqual(summary['differences']['W240 W187'][1], [1, 1])
        self.assertEqual(summary['counts']['W187']['N'], [True, None, False])
        self.assertEqual(cells['W187']['10 everything'], {'both': 1})

    def test_reordering_preserves_multiplicity(self):
        a, b = dict(asset='x', id=3), dict(asset='y', id=2)
        fields = ['asset']
        self.assertEqual(audit.signature([a, b], fields), audit.signature([b, dict(a, id=1)], fields))
        self.assertNotEqual(audit.signature([a, b], fields), audit.signature([a, a, b], fields))


if __name__ == '__main__':
    unittest.main()
