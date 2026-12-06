import os
import tempfile
import unittest

from invariant_protocol import derive_rule, headline, label_matches, reports_dir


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


class ReportsDir(unittest.TestCase):
    def test_version_1_writes_to_the_base_and_version_0_below_it_since_session_96(self):
        with tempfile.TemporaryDirectory() as work:
            base = os.path.join(work, 'reports', 'engine-invariant')
            self.assertEqual(reports_dir(work, 'v1'), base)
            self.assertEqual(reports_dir(work, 'neighbours-band'),
                             os.path.join(base, 'variant-neighbours-band'))
            # A protocol of version 0 from before session 96 wrote to the base.
            self.assertEqual(reports_dir(work, 'v0'), base)
            os.makedirs(os.path.join(base, 'variant-v0'))
            self.assertEqual(reports_dir(work, 'v0'), os.path.join(base, 'variant-v0'))


class LabelMatches(unittest.TestCase):
    def test_each_profile_has_its_design_text(self):
        v0 = 'events-v0 rate=8000 step=64'
        v1 = v0 + ' triplets-v0 partners=2/loudest query-quota=none'
        band = v0 + ' triplets-v0 partners=2/loudest neighbours=intervals,band+-9'
        self.assertTrue(label_matches(v0, 'v0'))
        self.assertFalse(label_matches(v0, 'v1'))
        self.assertTrue(label_matches(v1, 'v1'))
        self.assertTrue(label_matches(v1, 'query-dense'))
        self.assertFalse(label_matches(v1, 'v0'))
        self.assertTrue(label_matches(band, 'neighbours-band'))
        self.assertFalse(label_matches(band, 'neighbours-band+query-dense'))

    def test_a_report_of_another_quota_is_refused(self):
        design = 'events-v0 rate=8000 step=64 triplets-v0 partners=2/loudest box=128x63 span>=16'
        v1 = design + ' quota=20/s intervals=/4 bands=8 ratio=6bit query-quota=none'
        denser = v1.replace('quota=20/s', 'quota=40/s')
        self.assertTrue(label_matches(v1, 'v1'))
        self.assertFalse(label_matches(denser, 'v1'))
        self.assertTrue(label_matches(denser, 'query-dense+quota-40'))
        self.assertFalse(label_matches(denser.replace('quota=40/s', 'quota=30/s'), 'query-dense+quota-40'))
        self.assertFalse(label_matches(v1, 'query-dense+quota-40'))
        self.assertFalse(label_matches('events-v0 rate=8000 step=64', 'quota-40'))

    def test_a_report_of_other_partners_is_refused(self):
        design = 'events-v0 rate=8000 step=64 triplets-v0 partners=2/loudest box=128x63 span>=16'
        base = design + ' quota=40/s intervals=/4 bands=8 ratio=6bit query-quota=none'
        nearest = base.replace('partners=2/loudest', 'partners=2/nearest>=32')
        halves = base.replace('partners=2/loudest', 'partners=2/loudest-per-half=16-63,64-128')
        self.assertTrue(label_matches(base, 'query-dense+quota-40'))
        self.assertFalse(label_matches(nearest, 'query-dense+quota-40'))
        self.assertTrue(label_matches(nearest, 'partners-nearest+query-dense+quota-40'))
        self.assertFalse(label_matches(base, 'partners-nearest+query-dense+quota-40'))
        self.assertTrue(label_matches(halves, 'partners-halves+query-dense+quota-40'))
        self.assertFalse(label_matches(halves, 'partners-loudest-nearest+query-dense+quota-40'))

    def test_a_report_of_another_refinement_is_refused(self):
        events = 'events-v0 rate=8000 step=64 blur=3x3'
        design = ' triplets-v0 partners=2/loudest box=128x63 quota=40/s ratio=6bit query-quota=none'
        whole = events + design
        refined = events + ' refine=parabola' + design
        self.assertTrue(label_matches(whole, 'query-dense+quota-40'))
        self.assertFalse(label_matches(refined, 'query-dense+quota-40'))
        self.assertTrue(label_matches(refined, 'refined+query-dense+quota-40'))
        self.assertFalse(label_matches(whole, 'refined+query-dense+quota-40'))


if __name__ == '__main__':
    unittest.main()
