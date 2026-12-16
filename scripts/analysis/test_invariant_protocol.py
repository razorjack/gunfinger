import os
import tempfile
import unittest

from invariant_protocol import (
    ROBUST_QUERIES, ROBUST_ROWS, SWEEP_DRAWS, check_complete, derive_rule, expected_reports, headline, label_matches,
    problems_of, reports_dir, rule_text,
)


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

    def test_a_report_of_another_refinement_is_refused(self):
        events = 'events-v0 rate=8000 step=64 blur=3x3'
        design = ' triplets-v0 partners=2/loudest box=128x63 quota=40/s ratio=6bit query-quota=none'
        whole = events + design
        refined = events + ' refine=parabola' + design
        self.assertTrue(label_matches(whole, 'query-dense+quota-40'))
        self.assertFalse(label_matches(refined, 'query-dense+quota-40'))
        self.assertTrue(label_matches(refined, 'refined+query-dense+quota-40'))
        self.assertFalse(label_matches(whole, 'refined+query-dense+quota-40'))

    def test_a_report_of_partners_chosen_by_place_is_refused(self):
        design = 'events-v0 rate=8000 step=64 triplets-v0 partners=2/loudest box=128x63 span>=16'
        base = design + ' quota=40/s intervals=/4 bands=8 ratio=6bit query-quota=none'
        nearest = base.replace('partners=2/loudest', 'partners=2/nearest>=32')
        self.assertTrue(label_matches(base, 'query-dense+quota-40'))
        self.assertFalse(label_matches(nearest, 'query-dense+quota-40'))
        self.assertTrue(label_matches('events-v0 rate=8000 step=64', 'v0'))



class Complete(unittest.TestCase):
    PROFILE = 'events-v0 rate=8000 triplets-v0 quota=20/s query-quota=none'

    def made(self, rule='50,45'):
        return {'profile': self.PROFILE, 'rule': rule_text(rule)}

    def sweep(self, draws=SWEEP_DRAWS, speeds=(-4.0, 4.0)):
        queries = [{'asset': f'{n}.mp3', 'start_seconds': 1.0, 'speed_percent': speed}
                   for n in range(draws) for speed in speeds]
        return {'invariant': self.made(), 'per_speed': [{} for _ in speeds], 'queries': queries}

    def robust(self):
        queries = [{'condition': f'c{row}', 'speed': 1.0, 'number': n, 'held_out': n < 10}
                   for row in range(ROBUST_ROWS) for n in range(ROBUST_QUERIES)]
        rows = [{'indexed': ROBUST_QUERIES - 10} for _ in range(ROBUST_ROWS)]
        return {'invariant': self.made(), 'rows': rows, 'queries': queries}

    def test_a_whole_sweep_made_under_the_profile_and_rule_passes(self):
        self.assertEqual(problems_of('sweep', self.sweep(), 'v1', '50,45'), [])

    def test_a_sweep_missing_a_draw_or_a_row_or_made_otherwise_is_refused(self):
        self.assertTrue(problems_of('sweep', self.sweep(draws=SWEEP_DRAWS - 1), 'v1', '50,45'))
        partial = self.sweep()
        partial['queries'].pop()
        self.assertTrue(problems_of('sweep', partial, 'v1', '50,45'))
        doubled = self.sweep()
        doubled['queries'][-1] = dict(doubled['queries'][-2])
        self.assertTrue(problems_of('sweep', doubled, 'v1', '50,45'))
        other = self.sweep()
        other['invariant'] = self.made('40,35')
        self.assertTrue(problems_of('sweep', other, 'v1', '50,45'))
        unknown = self.sweep()
        del unknown['invariant']
        self.assertTrue(problems_of('sweep', unknown, 'v1', '50,45'))

    def test_robust_without_its_held_out_queries_is_refused(self):
        self.assertEqual(problems_of('robust', self.robust(), 'v1', '50,45'), [])
        cut = self.robust()
        cut['queries'] = [q for q in cut['queries'] if not q['held_out']]
        self.assertTrue(problems_of('robust', cut, 'v1', '50,45'))

    def test_a_scan_or_shared_report_short_of_its_rows_is_refused(self):
        scan = {'invariant': self.made(), 'tracks': [{}] * 10}
        self.assertTrue(problems_of('scan', scan, 'v1', '50,45', 'stakka-skynet-knowledge'))
        scan['tracks'] = [{}] * 11
        self.assertEqual(problems_of('scan', scan, 'v1', '50,45', 'stakka-skynet-knowledge'), [])
        shared = {'invariant': self.made(), 'results': [
            {'scenario': 1, 'query': 'q', 'start_seconds': 0.0, 'index': 'everything'}]}
        self.assertTrue(problems_of('shared', shared, 'v1', '50,45', '2'))

    def test_a_report_cut_short_or_missing_stops_the_table(self):
        with tempfile.TemporaryDirectory() as work:
            for kind, path, _ in expected_reports(work, 'v1'):
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, 'w') as file:
                    file.write('{"queries": [')
            with self.assertRaises(SystemExit) as stopped:
                check_complete(work, 'v1', '50,45')
            self.assertIn('not whole', str(stopped.exception))
            os.remove(expected_reports(work, 'v1')[0][1])
            with self.assertRaises(SystemExit) as stopped:
                check_complete(work, 'v1', '50,45')
            self.assertIn('missing', str(stopped.exception))


if __name__ == '__main__':
    unittest.main()
