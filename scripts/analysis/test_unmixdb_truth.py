import tempfile
import unittest
from pathlib import Path

from unmixdb_truth import planned_mix, read_labels, set_number

# The labels of a resampled mix of set 222, as the dataset writes them.
LABELS = """\
-2.35542947719999995\t-2.35542947719999995\t1\tstart\t"one.excerpt40.mp3"
-2.35542947719999995\t-2.35542947719999995\t1\tspeed\t1.0
0.00000000000000000\t0.00000000000000000\t1\tbpm\t130.032367547
0.00000000000000000\t7.38394557820000053\t1\tfadein\t
20.30585034009999745\t20.30585034009999745\t1\tcutpoint\t
28.67852362068888183\t28.67852362068888183\t2\tstart\t"two.excerpt40.mp3"
28.67852362068888183\t28.67852362068888183\t2\tspeed\t1.08338678593
31.60816326529999643\t38.52558228890983116\t2\tfadein\t
31.60816326529999998\t38.99210884349999873\t1\tfadeout\t
41.35033016000000572\t41.35033016000000572\t1\tstop\t"one.excerpt40.mp3"
51.91033265356403348\t51.91033265356403348\t2\tcutpoint\t
59.30722642687392465\t59.30722642687392465\t3\tstart\t"three.excerpt40.mp3"
59.30722642687392465\t59.30722642687392465\t3\tspeed\t1.0403721829
62.64813879086560178\t70.05315280359829444\t2\tfadeout\t
62.64813879086560178\t70.03011240207872845\t3\tfadein\t
73.23988327155892364\t73.23988327155892364\t2\tstop\t"two.excerpt40.mp3"
82.94717129090302876\t82.94717129090302876\t3\tcutpoint\t
93.55980455502478321\t100.21641416823362647\t3\tfadeout\t
105.59381908885669077\t105.59381908885669077\t3\tstop\t"three.excerpt40.mp3"
"""

# Each excerpt's length, as its table gives it: the span from `start` to
# `stop` times the speed.
EXCERPTS = {
    "one.excerpt40.mp3": 43.705760,
    "two.excerpt40.mp3": (73.23988327155892364 - 28.67852362068888183) * 1.08338678593,
    "three.excerpt40.mp3": (105.59381908885669077 - 59.30722642687392465) * 1.0403721829,
}


def mix(duration):
    with tempfile.TemporaryDirectory() as folder:
        labels = Path(folder) / "set222mix3-resample-none-06.labels.txt"
        labels.write_text(LABELS)
        tracks = read_labels(labels)
    audio = Path("/data/set222mix3-resample-none-06.mp3")
    return planned_mix("222", "set222mix3-resample-none-06", audio, tracks, EXCERPTS, duration)


class Plays(unittest.TestCase):
    def test_a_play_is_audible_from_its_fade_in_to_the_end_of_its_fade_out(self):
        plays = mix(100.27)["mix"]["plays"]

        self.assertEqual([play["asset"] for play in plays],
                         ["set222/one.excerpt40.mp3", "set222/two.excerpt40.mp3", "set222/three.excerpt40.mp3"])
        self.assertEqual([round(play["start_seconds"], 6) for play in plays], [0.0, 31.608163, 62.648139])
        self.assertEqual([round(play["end_seconds"], 6) for play in plays], [38.992109, 70.053153, 100.216414])
        self.assertEqual([play["speed"] for play in plays], [1.0, 1.08338678593, 1.0403721829])

    def test_the_position_in_the_excerpt_is_the_time_since_start_times_the_speed(self):
        two = mix(100.27)["mix"]["plays"][1]

        self.assertAlmostEqual(two["source_start_seconds"], (31.60816326529999643 - 28.67852362068888183) * 1.08338678593)
        first = mix(100.27)["mix"]["plays"][0]
        self.assertAlmostEqual(first["source_start_seconds"], 2.35542947719999995)

    def test_audio_shorter_than_its_labels_clips_the_play_and_keeps_the_labels_end(self):
        three = mix(65.0)["mix"]["plays"][2]

        self.assertEqual(three["end_seconds"], 65.0)
        self.assertAlmostEqual(three["labelled_end_seconds"], 100.21641416823362647)
        self.assertEqual(three["fade_out_seconds"], 0.0)

    def test_the_variant_comes_from_the_mix_name(self):
        planned = mix(100.27)

        self.assertEqual((planned["timescale"], planned["effect"]), ("resample", "none"))
        self.assertFalse(any(play["key_locked"] for play in planned["mix"]["plays"]))


class Sets(unittest.TestCase):
    def test_a_kept_set_is_refused(self):
        with self.assertRaises(SystemExit):
            set_number(Path("/data/mixotic-set230-excerpts"))

    def test_an_open_set_gives_its_number(self):
        self.assertEqual(set_number(Path("/data/mixotic-set281-excerpts")), "281")


if __name__ == "__main__":
    unittest.main()
