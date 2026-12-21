"""Generated metadata only. Never invoke the inventory on the collection."""
from contextlib import redirect_stderr
from io import StringIO
import unittest
from unittest.mock import patch

import passage_inventory as inv


def pair(a, b, seconds=20, coverage=.22, hits=30):
    return dict(query=a, found=b, speed=1, hits=hits, coverage=coverage, same_recording=coverage >= .80,
                query_start_seconds=3, query_end_seconds=3 + seconds,
                found_start_seconds=0, found_end_seconds=seconds)


class Inventory(unittest.TestCase):
    def test_requires_opt_in(self):
        with patch('sys.argv', ['inventory']), patch.object(inv, 'read') as read:
            with redirect_stderr(StringIO()), self.assertRaises(SystemExit):
                inv.main()
            read.assert_not_called()
        with self.assertRaises(KeyError):
            inv.read('another-input')

    def test_registration_must_match(self):
        marker = unittest.mock.Mock()
        marker.read_text.return_value = 'a' * 40 + '\n'
        inv.check_registration(marker, 'a' * 40)
        with self.assertRaises(ValueError):
            inv.check_registration(marker, 'b' * 40)

    def test_alias_chain_and_singleton(self):
        of, members = inv.cluster_map([{'duplicates': [['c', 'b']]}, {'duplicates': [['a', 'b']]}])
        self.assertEqual(members, {'a': ['a', 'b', 'c']})
        self.assertEqual(inv.ends(pair('c', 'd'), of), ('a', 'd'))
        self.assertFalse(inv.candidates([pair('c', 'a'), pair('b', 'd')], of, {'a'}))

    def test_boundary_and_invalid_spans(self):
        rows = [pair('a', 'b', t) for t in (19.9, 20, 21, 22)]
        rows[2]['found_end_seconds'] = 19
        rows[3]['query_end_seconds'] = float('nan')
        self.assertEqual(inv.candidates(rows, {}, set()), [rows[1]])
        self.assertEqual(inv.candidates(rows, {}, set(), clocks=['query']), rows[1:3])
        self.assertIsNone(inv.span({}, inv.BOTH))
        self.assertFalse(inv.candidates([pair('a', 'b', coverage=.8)], {}, set()))

    def test_missing_and_reversed_bounds(self):
        a, b = pair('a', 'b'), pair('a', 'b')
        del a['query_start_seconds']
        b['query_start_seconds'] = float('nan')
        self.assertEqual(inv.signature(a), inv.signature(b))
        b['query_start_seconds'] = 30
        self.assertFalse(inv.candidates([a, b], {}, set()))

    def test_reloaded_doubles(self):
        p = pair('a', 'b', coverage=.40)
        up = inv.math.nextafter(.40, 1)
        self.assertEqual(inv.check_measurements([p], [dict(p, coverage=up)]), {'coverage': 1})
        for q in (dict(p, coverage=inv.math.nextafter(.40, 0)),
                  dict(p, coverage=inv.math.nextafter(up, 1)),
                  dict(p, query_end_seconds=inv.math.nextafter(23, 0)),
                  dict(p, hits=29), dict(p, found='c')):
            with self.assertRaises(ValueError):
                inv.check_measurements([p], [q])
        with self.assertRaises(ValueError):
            inv.check_measurements([p, p], [p, p])

    def test_invalid_reload(self):
        p = pair('a', 'b')
        for q in (dict(p, coverage=float('inf')), dict(p, speed=None)):
            with self.assertRaises(ValueError):
                inv.check_measurements([q], [q])
        with self.assertRaises(ValueError):
            inv.check_measurements([dict(p, query_end_seconds=3)],
                                   [dict(p, query_end_seconds=inv.math.nextafter(3, 4))])

    def test_inventory(self):
        a, b, c, d, e, f, g, h = ['second-library/' + x for x in 'abcdefgh']
        rows = [pair(a, b), pair(b, c, 8, .4), pair(d, e), pair(e, d, hits=29),
                pair(f, g, 30), pair(g, f, 30), pair(h, f)]
        wide = [dict(p) for p in rows]
        wide[2]['same_recording'] = True
        stages = {'151': set(), '153': {c}, 'relatives': {c, h}}
        kinds = {'same-title': {h}, 'verdict': {c}}
        maps = [{'pairs': wide}]
        of = {'z.mp3': d, d: d}
        result = inv.inventory(rows, maps, of, stages, kinds)
        self.assertEqual(result['control']['envelope'], 3)
        self.assertEqual(result['stages']['151']['overlap'],
                         dict(measured_edges=0, touch_measured=1, outside_envelope=2))
        self.assertEqual(result['stages']['153']['direct']['edges'], 4)
        self.assertEqual(result['stages']['153']['whole']['edges'], 3)
        self.assertEqual(result['quarantine']['namespace']['edges'], 1)
        self.assertEqual(result['durations']['20']['all']['edges'], 0)
        clean = inv.inventory(rows, maps, {}, {'151': set(), 'relatives': {c}}, kinds)
        self.assertEqual(clean['durations']['20']['both']['rows'], 2)
        self.assertEqual(clean['durations']['20']['both']['edges'], 1)
        self.assertEqual(clean['durations']['31.2']['all']['rows'], 0)

    def test_direction_copy_and_component_are_different_units(self):
        rows = [pair('a', 'b'), pair('b', 'a'), pair('c', 'b'), pair('b', 'd')]
        of = {'c': 'a'}
        graphs = inv.links([{'pairs': rows}], of)
        self.assertEqual(inv.units(rows, of, graphs['all']),
                         dict(rows=4, files=4, file_pairs=3, clusters=3, edges=2, components=1))
        self.assertEqual(graphs['measured'].parent, {})

    def test_block_through_short_or_weak_edges(self):
        graphs = inv.links([{'pairs': [pair('a', 'b', 8, .40, 29),
                                       pair('b', 'c', 19), pair('c', 'd', 30)]}], {})
        self.assertEqual(inv.blocked_by(graphs['all'], {'a'}), set('abcd'))
        self.assertEqual(inv.blocked_by(graphs['0297'], {'a'}), {'a'})
        self.assertEqual(inv.blocked_by(graphs['measured'], {'a'}), set('ab'))

    def test_possible_alias_blocks_both_sides(self):
        graph = inv.ledger.Clusters()
        graph.union('a', 'b')
        collisions = inv.alias_blocks(graph, {'folder/É': 'b'}, {'z/e\u0301'})
        self.assertEqual(collisions, {'b', 'z/e\u0301'})
        self.assertIn('a', inv.blocked_by(graph, collisions))

    def test_extension_covers_every_role(self):
        rows = [('a', 'b', frozenset('cd'))]
        ext = {'excerpts': [dict(arm='present', cluster='a', asset='a', relations={'c': [], 'd': []}),
                            dict(arm='surrounding', cluster='b', asset='b', relations={})]}
        inv.check_extension(rows, ext, {})
        del ext['excerpts'][0]['relations']['d']
        with self.assertRaises(ValueError):
            inv.check_extension(rows, ext, {})

    def test_wrong_cluster_cannot_supply_a_partner(self):
        entry = dict(asset='a', cluster='a', cluster_members=['a'], relatives=['b'])
        entry['partner'] = dict(asset='c', cluster='d', cluster_members=['d'])
        with self.assertRaises(ValueError):
            inv.roles({'excerpts': [entry]}, {}, {})


if __name__ == '__main__':
    unittest.main()
