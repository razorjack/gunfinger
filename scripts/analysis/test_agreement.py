"""Tests of agreement.py: the clauses, the position test at both ends of
the shared span, the joins and the stretches of the schedule."""

import unittest

import agreement


def detection(asset="a.mp3", start=0.0, end=30.0, track_start=100.0, speed=1.0, hits=300, windows=3, **more):
    return {"asset": asset, "start_seconds": start, "end_seconds": end,
            "track_start_seconds": track_start, "speed": speed, "hits": hits, "windows": windows, **more}


def count(exact, windows):
    return {"exact": exact, "query_pairs": 1000, "windows": [{"exact": n} for n in windows]}


class Positions(unittest.TestCase):
    def test_a_position_follows_the_detection_s_line(self):
        d = detection(start=10.0, track_start=50.0, speed=1.05)
        self.assertAlmostEqual(agreement.position(d, 10.0), 50.0)
        self.assertAlmostEqual(agreement.position(d, 30.0), 71.0)

    def test_the_shared_span_runs_from_the_later_start_to_the_earlier_end(self):
        v = detection(start=2.0, end=28.0, track_start=102.0)
        l = detection(start=5.0, end=30.0, track_start=105.0)
        agreed = agreement.agreement(v, l)
        self.assertEqual((agreed["start"], agreed["end"], agreed["shared"]), (5.0, 28.0, 23.0))
        self.assertAlmostEqual(agreed["at_start"], 0.0)
        self.assertAlmostEqual(agreed["at_end"], 0.0)

    def test_spans_that_do_not_meet_have_no_ends_to_compare(self):
        agreed = agreement.agreement(detection(start=0.0, end=10.0), detection(start=12.0, end=30.0))
        self.assertEqual((agreed["shared"], agreed["at_start"], agreed["at_end"]), (0.0, None, None))


class Verdicts(unittest.TestCase):
    def test_agreeing_engines_pass_g(self):
        v = detection(hits=50, windows=3)
        l = detection(hits=60, windows=2, track_start=100.05)
        self.assertEqual(agreement.g_verdict(v, l, spans_must_overlap=False), "G")

    def test_a_drift_fails_at_the_far_end_only(self):
        # Equal at the start, 0.15 s apart after 30 s: the speeds differ by 0.5%.
        v = detection(speed=1.0)
        l = detection(speed=1.005)
        agreed = agreement.agreement(v, l)
        self.assertAlmostEqual(agreed["at_start"], 0.0)
        self.assertAlmostEqual(agreed["at_end"], -0.15)
        self.assertEqual(agreement.g_verdict(v, l, spans_must_overlap=False), "position")

    def test_an_offset_beyond_a_tenth_of_a_second_fails(self):
        l = detection(track_start=100.101)
        self.assertEqual(agreement.g_verdict(detection(), l, spans_must_overlap=False), "position")

    def test_less_than_ten_shared_seconds_fails_on_the_overlap(self):
        v = detection(start=0.0, end=30.0)
        l = detection(start=21.0, end=40.0, track_start=121.0)
        self.assertEqual(agreement.g_verdict(v, l, spans_must_overlap=False), "overlap")

    def test_g0_needs_both_hit_conditions_and_the_same_file(self):
        self.assertIsNone(agreement.g_verdict(detection(hits=49), detection(), spans_must_overlap=False))
        self.assertIsNone(agreement.g_verdict(detection(windows=2), detection(), spans_must_overlap=False))
        self.assertIsNone(agreement.g_verdict(detection(), detection(hits=59), spans_must_overlap=False))
        self.assertIsNone(agreement.g_verdict(detection(), detection(asset="b.mp3"), spans_must_overlap=False))

    def test_in_a_mix_g0_needs_spans_that_overlap(self):
        v = detection(start=0.0, end=30.0)
        l = detection(start=60.0, end=90.0)
        self.assertEqual(agreement.g_verdict(v, l, spans_must_overlap=False), "overlap")
        self.assertIsNone(agreement.g_verdict(v, l, spans_must_overlap=True))


class Clauses(unittest.TestCase):
    def test_clause_b_needs_576_pairs_and_3_windows_of_20(self):
        self.assertTrue(agreement.clause_b(detection(hits=10), count(576, [20, 20, 20, 0])))
        self.assertFalse(agreement.clause_b(detection(hits=10), count(575, [300, 200, 75])))
        self.assertFalse(agreement.clause_b(detection(hits=10), count(900, [880, 20, 0])))
        self.assertFalse(agreement.clause_b(detection(hits=9), count(900, [300, 300, 300])))
        self.assertFalse(agreement.clause_b(detection(hits=500), None))

    def test_the_ladder_s_rule_depends_on_its_pass(self):
        self.assertTrue(agreement.ladder_confident(detection(hits=200, windows=3)))
        self.assertFalse(agreement.ladder_confident(detection(hits=239, windows=3, fitted=True)))
        self.assertFalse(agreement.ladder_confident(detection(hits=500, windows=2)))
        self.assertFalse(agreement.ladder_confident(detection(hits=900, confident=False)))

    def test_each_rule_accepts_its_files(self):
        ladder = [detection(asset="sure.mp3", hits=250), detection(asset="witness.mp3", hits=80),
                  detection(asset="drifts.mp3", hits=80, speed=1.01)]
        invariant = [(detection(asset="witness.mp3", hits=60), None),
                     (detection(asset="drifts.mp3", hits=60), None),
                     (detection(asset="alone.mp3", hits=70), count(600, [200, 200, 200]))]
        accepted = agreement.Accepted(ladder, invariant, spans_must_overlap=False)
        self.assertEqual(accepted.files("J"), {"sure.mp3", "alone.mp3"})
        self.assertEqual(accepted.files("JG"), {"sure.mp3", "alone.mp3", "witness.mp3"})
        self.assertEqual(accepted.files("JG0"), {"sure.mp3", "alone.mp3", "witness.mp3", "drifts.mp3"})
        self.assertEqual(accepted.files("AI"), {"sure.mp3", "witness.mp3", "drifts.mp3", "alone.mp3"})
        self.assertEqual(accepted.rejected("drifts.mp3"), "position")
        self.assertIsNone(accepted.rejected("witness.mp3"))

    def test_any_passing_pair_of_a_file_accepts_it_whatever_the_order(self):
        ladder = [detection(hits=90, speed=1.02), detection(hits=70)]
        invariant = [(detection(hits=55), None)]
        for order in (ladder, ladder[::-1]):
            accepted = agreement.Accepted(order, invariant, spans_must_overlap=False)
            self.assertEqual(accepted.files("JG"), {"a.mp3"})


class Rejections(unittest.TestCase):
    def test_a_rejection_counts_even_when_j_accepts_the_file(self):
        ladder = [detection(hits=250, speed=1.02)]
        invariant = [(detection(hits=60), None)]
        accepted = agreement.Accepted(ladder, invariant, spans_must_overlap=False)
        self.assertIn("a.mp3", accepted.files("J"))
        self.assertEqual(accepted.rejected("a.mp3"), "position")

    def test_the_listing_shows_a_passing_pair_first(self):
        ladder = [detection(hits=90, speed=1.02), detection(hits=70)]
        accepted = agreement.Accepted(ladder, [(detection(hits=55), None)], spans_must_overlap=False)
        self.assertTrue(agreement.strongest_pair(accepted, "a.mp3").endswith(", G"))


class Joins(unittest.TestCase):
    def test_rows_join_by_key_not_by_order(self):
        ladder = [{"k": 1, "x": "l1"}, {"k": 2, "x": "l2"}]
        invariant = [{"k": 2, "x": "i2"}, {"k": 1, "x": "i1"}]
        pairs = agreement.joined(ladder, invariant, lambda r: r["k"], "test")
        self.assertEqual([(k, l["x"], i["x"]) for k, l, i in pairs], [(1, "l1", "i1"), (2, "l2", "i2")])

    def test_a_query_in_one_report_only_stops_the_scoring(self):
        with self.assertRaises(SystemExit):
            agreement.joined([{"k": 1}], [{"k": 1}, {"k": 2}], lambda r: r["k"], "test")

    def test_a_key_seen_twice_stops_the_scoring(self):
        with self.assertRaises(SystemExit):
            agreement.joined([{"k": 1}, {"k": 1}], [{"k": 1}], lambda r: r["k"], "test")

    def test_counts_of_another_length_stop_the_scoring(self):
        with self.assertRaises(SystemExit):
            agreement.paired_counts([detection(), detection()], [None], "test")
        with self.assertRaises(SystemExit):
            agreement.paired_counts([detection()], None, "test")

    def test_a_sweep_detection_without_its_place_stops_the_scoring(self):
        with self.assertRaises(SystemExit):
            agreement.placed({"asset": "a.mp3", "hits": 60}, "test")
        merged = agreement.placed({"asset": "a.mp3", "placed": {"track_start_seconds": 4.0}}, "test")
        self.assertEqual(merged["track_start_seconds"], 4.0)


class Stretches(unittest.TestCase):
    def test_spans_merge_and_their_complement_fills_the_mix(self):
        spans = agreement.merged([(10.0, 20.0), (15.0, 30.0), (40.0, 50.0)])
        self.assertEqual(spans, [(10.0, 30.0), (40.0, 50.0)])
        self.assertEqual(agreement.complement(spans, 60.0), [(0.0, 10.0), (30.0, 40.0), (50.0, 60.0)])
        self.assertEqual(agreement.total(spans), 30.0)
        self.assertTrue(agreement.covered_by(12.0, 28.0, spans))
        self.assertFalse(agreement.covered_by(25.0, 45.0, spans))


    def test_subtracting_and_sharing_stretches(self):
        self.assertEqual(agreement.subtract([(0.0, 50.0)], [(10.0, 20.0), (30.0, 60.0)]),
                         [(0.0, 10.0), (20.0, 30.0)])
        self.assertEqual(agreement.common([(0.0, 50.0)], [(10.0, 20.0), (45.0, 60.0)]), 15.0)

    def test_a_timecode_reads_minutes_and_hours(self):
        self.assertEqual(agreement.timecode("5:04"), 304.0)
        self.assertEqual(agreement.timecode("1:02:03"), 3723.0)


class Groups(unittest.TestCase):
    def test_a_scan_entry_is_scored_by_its_own_span(self):
        relations = agreement.Relations(None)
        slots = [{"start": -90.0, "end": 390.0, "references": ["one.mp3"]},
                 {"start": 210.0, "end": 690.0, "references": ["two.mp3"]}]
        self.assertEqual(agreement.slot_group(slots, relations, "two.mp3", 250.0, 280.0), "a")
        self.assertEqual(agreement.slot_group(slots, relations, "two.mp3", 100.0, 200.0), "d")
        self.assertEqual(agreement.slot_group(slots, relations, "three.mp3", 250.0, 280.0), "d")

    def test_a_documented_relation_and_a_same_title_credit_are_read_from_the_record(self):
        relations = agreement.Relations(None)
        # A `different` verdict and a same-title line of the record.
        different = ("DJ Trace - Sonar.m4a",
                     "second-library/__youtube_archivists/i-witness-dnb/DJ Trace - Sonar (Mark System Revision).opus")
        self.assertEqual(relations.group(*different), "c")
        title = next(agreement.tab_lines(agreement.SAME_TITLES, 3))
        self.assertEqual(relations.group(title[1], title[2]), "b")
        self.assertEqual(relations.group("x.mp3", "x.mp3"), "a")
        self.assertEqual(relations.group("x.mp3", "y.mp3"), "d")


if __name__ == "__main__":
    unittest.main()
