import sys
import unittest
from itertools import product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import support
from boundary_hits import Fit, Hit, Point
from score import additions
from tables import counts, motif, outer


def point(i, start):
    return Point(i, start + 2, start, start + 1024)


def make_fit(values):
    f = Fit(0, 264000, 1, 0, 0, 0, 'Turntable', 128)
    f.hits = [Hit(point(i, start), point(50, start+2048), (start+2)/128, dev)
              for i, (start, dev) in enumerate(values)]
    f.first = f.select(0)
    f.second = f.select(1)
    return f


class Splice(unittest.TestCase):
    def test_positions(self):
        for last, onset, phase, period in product((False, True), (16000, 55936), (0, 64), (0, 1)):
            q = dict(length=15, kind='before' if last else 'after', onset=onset,
                     start=264000 if last else 432000, shared_samples=96000,
                     shared_start=onset + 24000*last)
            copy = support.passage(q, phase, period)
            self.assertEqual(copy.edge, onset + phase + 80000*period + (24000 if last else 96000))
            self.assertEqual(copy.distance(copy.edge + 8), 8 if last else -8)

    def test_exact_and_repeated_posting(self):
        cp = support.Passage(40000, 136000, True)
        hits = [Hit(point(i, 39936), point(j, 41000), 312, 0)
                for i, j in product((0, 1), (2, 3))]
        self.assertTrue(support.support(hits, cp)['exact'])
        self.assertFalse(support.support(hits[:3] + hits[:1], cp)['exact'])
        self.assertEqual(support.support(hits, cp)['target_inside'], 4)

    def test_three_windows_required_for_motif(self):
        r = dict(side='before')
        lines = [dict(exact=True)] + [dict(exact=False)]*3
        self.assertFalse(motif(r, dict(before=lines)))
        self.assertTrue(motif(r, dict(before=lines[:3])))

    def test_endpoints(self):
        cp = support.Passage(40000, 136000, True)
        f = make_fit([(38976, 0), (40000, 0), (39999, 0)])
        data = support.support(f.hits, cp)
        self.assertEqual((data['cross'], data['inside'], data['beyond']), (1, 1, 1))

    def test_ties_and_reselection(self):
        f = make_fit([(39936, x) for x in (-2, -2, 0)] + [(40192, 4)]*3)
        self.assertEqual(support.select(f, 0, None), ({0: {0, 1, 2}}, [0]))
        self.assertEqual(support.select(f, 0, 40000), ({0: {3, 4, 5}}, []))
        self.assertEqual(support.recount(f, 0, support.Passage(40000, 136000, True))
                         ['replacements'], 3)

    def test_remove_unselected_too(self):
        f = make_fit([(39936, -4)]*4 + [(39936, 1)]*3 + [(40192, 1)]*2)
        self.assertEqual(support.select(f, 0, 40000), ({}, []))

    def test_precise_grid(self):
        f = make_fit([(39999, 0)]*3)
        self.assertEqual(set(support.select(f, 1, None)[0]), {1})
        self.assertEqual(set(support.select(f, 0, None)[0]), {0})

    def test_separate_minima(self):
        for a, b, c, expected in [(3, 100, 137, 'pass'), (2, 100, 140, 'windows'),
                                  (3, 100, 136, 'hits'), (2, 100, 139, 'both')]:
            f = make_fit([(39936, 0)]*a + [(40192, 0)]*b + [(121000, 0)]*c)
            self.assertEqual(support.reason(f.second), expected)

    def test_any_grid_or_segment(self):
        bad = dict(was='pass', now='both')
        good = dict(was='pass', now='pass')
        self.assertFalse(support.outcome([dict(grids=[bad, good])])['loss'])
        self.assertFalse(support.outcome([dict(grids=[bad]), dict(grids=[good])])['loss'])
        self.assertTrue(support.outcome([dict(grids=[bad])])['loss'])
        self.assertFalse(support.outcome([])['loss'])

    def test_distinct_units(self):
        rows = [dict(seed=0, side='after', join='cut', onset=16000, file=r, period=p)
                for p, r in [(0, 'b'), (1, 'b'), (1, 'c')]]
        self.assertEqual(counts(rows), [3, 2, 1, 1])
        self.assertEqual(outer(rows[0], [1, 2, 3]), 3)

    def test_same_report_different_file(self):
        def added(names):
            return additions([dict(seed=0, q=dict(key='q'), period=0,
                                   base=dict(names=''), pair=dict(names=names))])
        self.assertEqual(added('ab'), added('b'))
        self.assertNotEqual(added('ab'), added('c'))


if __name__ == '__main__':
    unittest.main()
