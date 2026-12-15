"""Tests of schedule.py: the two schedules from the ladder's detections,
the windows the harness searches, and the causes of a lost gain."""

import unittest

import agreement
import schedule


def detection(asset="a.mp3", start=0.0, end=30.0, hits=300, windows=3, **more):
    return {"asset": asset, "start_seconds": start, "end_seconds": end, "hits": hits,
            "windows": windows, "fitted": False, **more}


class Schedules(unittest.TestCase):
    def test_s1_pads_the_unsure_stretches_outside_the_sure_ones_and_s2_everything_not_sure(self):
        detections = [
            detection(start=40.0, end=80.0, hits=300),           # confident
            detection("b.mp3", start=70.0, end=100.0, hits=120),  # unsure, partly under the sure
            detection("c.mp3", start=150.0, end=160.0, hits=59),  # under 60 hits: none
        ]
        made = schedule.stretches(detections, 200.0)
        self.assertEqual(made["sure"], [(40.0, 80.0)])
        self.assertEqual(made["unsure"], [(80.0, 100.0)])
        self.assertEqual(made["S1"], [(70.0, 110.0)])
        self.assertEqual(made["S2"], [(0.0, 50.0), (70.0, 200.0)])

    def test_padding_stops_at_the_mix_s_ends(self):
        self.assertEqual(schedule.padded([(2.0, 8.0), (95.0, 100.0)], 100.0), [(0.0, 18.0), (85.0, 100.0)])

    def test_times_are_written_to_the_millisecond(self):
        self.assertEqual(schedule.padded([(109.99999999999999, 120.0)], 200.0), [(100.0, 130.0)])

    def test_a_mix_the_ladder_covers_whole_has_nothing_to_search(self):
        made = schedule.stretches([detection(start=0.0, end=100.0)], 100.0)
        self.assertEqual((made["S1"], made["S2"]), ([], []))


class Windows(unittest.TestCase):
    def test_the_windows_are_those_the_harness_searches(self):
        self.assertEqual(schedule.searched_windows([(12.0, 25.0)], 100.0), {1, 2})
        self.assertEqual(schedule.searched_windows([(0.0, 10.0)], 100.0), {0})
        self.assertEqual(schedule.searched_windows([(0.0, 5.0), (31.0, 35.0)], 100.0), {0, 1, 2, 3})
        self.assertEqual(schedule.searched_windows([(0.0, 5.0), (41.0, 45.0)], 100.0), {0, 4})
        self.assertEqual(schedule.searched_windows([(0.0, 1.0), (31.0, 32.0)], 30.0), {0})

    def test_the_audio_of_the_windows_ends_with_the_mix(self):
        self.assertEqual(schedule.audio_seconds({0, 1, 2}, 25.0), 25.0)
        self.assertEqual(schedule.audio_seconds({2, 7}, 25.0), 5.0)


class Credit(unittest.TestCase):
    def test_a_play_is_credited_to_its_file_and_not_to_another(self):
        mix = Causes.mix(None, set(), [])
        self.assertTrue(mix.credited(detection("a.mp3"), mix.plays[0]))
        self.assertFalse(mix.credited(detection("b.mp3"), mix.plays[0]))


class Causes(unittest.TestCase):
    def mix(self, windows, ladder):
        ladder_report = {"mix": {"name": "m", "seconds": 200.0,
                                 "plays": [{"asset": "a.mp3", "start_seconds": 0.0, "end_seconds": 200.0,
                                            "held_out": False}]},
                         "score": {"plays": [{"level": "possible"}]}, "detections": ladder}
        full = {"detections": [detection(start=50.0, end=90.0, hits=80)]}
        return schedule.Mix("m", ladder_report, full, {"detections": []}, windows,
                            agreement.Relations(None), lambda *_: True)

    def test_a_gain_cut_by_the_searched_windows_is_lost_at_an_edge(self):
        mix = self.mix({7, 8, 9}, [])
        self.assertEqual(mix.lost_cause(mix.plays[0]), "edge")

    def test_a_gain_inside_the_searched_windows_is_lost_inside(self):
        mix = self.mix({4, 5, 6, 7, 8}, [])
        self.assertEqual(mix.lost_cause(mix.plays[0]), "inside")

    def test_a_gain_outside_them_is_lost_under_a_confident_play_or_in_a_gap(self):
        under = self.mix({15}, [detection("b.mp3", start=40.0, end=95.0, hits=400)])
        self.assertEqual(under.lost_cause(under.plays[0]), "confident")
        gap = self.mix({15}, [detection("b.mp3", start=80.0, end=95.0, hits=400)])
        self.assertEqual(gap.lost_cause(gap.plays[0]), "gap")


if __name__ == "__main__":
    unittest.main()
