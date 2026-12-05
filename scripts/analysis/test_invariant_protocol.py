import unittest

from invariant_protocol import derive_rule, headline


MARGIN = """rule: hits >= 40 and windows >= 3
weakest identifying: {weakest} hits, 3 windows (sweep a.mp3 at +8.00%: a.mp3)
strongest false:     {strongest} hits, 2 windows (scan-x.json: b.mp3 at 1223 s)
"""


class DeriveRule(unittest.TestCase):
    def test_twice_the_strongest_false_rounded_up_to_five(self):
        self.assertEqual(derive_rule(MARGIN.format(weakest=47, strongest=20)), (40, 35, None))
        self.assertEqual(derive_rule(MARGIN.format(weakest=90, strongest=21)), (45, 40, None))

    def test_a_collision_takes_the_geometric_mean(self):
        hits, possible, note = derive_rule(MARGIN.format(weakest=50, strongest=30))
        self.assertEqual((hits, possible), (39, 34))
        self.assertIn('geometric mean', note)

    def test_a_calibration_miss_is_reported_and_never_gives_a_rule_of_zero(self):
        hits, possible, note = derive_rule(MARGIN.format(weakest=0, strongest=20))
        self.assertEqual((hits, possible), (40, 35))
        self.assertIn('no right detection', note)


class Headline(unittest.TestCase):
    def test_sums_the_exact_truth_panels_and_the_related_versions_with_the_played_file_left_out(self):
        part = dict(right=10, of=10, wrong=1, held_out=1)
        scan = dict(right=3, of=3, wrong=1)
        shared = {'played left out': dict(queries=5, related=2, flagged=2, played=0)}
        panels = dict(sweep_2026=part, sweeps=[part, part, part], half_bin=part, key_lock=part,
                      robust=part, mixes=part, scans=[scan, scan, scan], shared=[shared, shared])
        self.assertEqual(headline(panels), dict(right=89, wrong=11, related=4, related_of=10))

    def test_a_missing_panel_leaves_its_total_open(self):
        part = dict(right=10, of=10, wrong=0, held_out=0)
        panels = dict(sweep_2026=part, sweeps=[part, None, part], half_bin=part, key_lock=part,
                      robust=part, mixes=part, scans=[None, None, None], shared=[None, None])
        self.assertEqual(headline(panels), dict(right=None, wrong=None, related=None, related_of=None))


if __name__ == '__main__':
    unittest.main()
