import tempfile
import unittest
from pathlib import Path

from panako_unmixdb import compare, load_run, read_truth, score, speed_bin, summarise

HEADER = ("mix\tposition\treference\tstart_seconds\tend_seconds\tspeed\treference_start_seconds"
          "\ttimescale\teffect\tlabelled_end_seconds\n")
MIX_A = "/d/set044mix3-resample-none-00.mp3"
MIX_B = "/d/set281mix3-stretch-distortion-01.mp3"
ONE, TWO, THREE, OTHER = "/r/one.mp3", "/r/two.mp3", "/r/three.mp3", "/r/other.mp3"
# Mix A (89.04 s): three whole plays, the second at 1.05. Mix B (79.0 s):
# the third play is clipped (its labels end after the audio).
TRUTH = HEADER + "".join("\t".join(map(str, row)) + "\n" for row in [
    (MIX_A, 1, ONE, 0.0, 40.0, 1.0, 2.0, "resample", "none", 40.0),
    (MIX_A, 2, TWO, 34.0, 75.0, 1.05, 1.0, "resample", "none", 75.0),
    (MIX_A, 3, THREE, 69.0, 89.0, 1.25, 0.5, "resample", "none", 89.0),
    (MIX_B, 1, TWO, 0.0, 40.0, 1.0, 3.0, "stretch", "distortion", 40.0),
    (MIX_B, 2, ONE, 34.0, 75.0, 0.95, 1.0, "stretch", "distortion", 75.0),
    (MIX_B, 3, THREE, 69.0, 79.0, 1.0, 0.5, "stretch", "distortion", 95.0),
])
DURATIONS = {MIX_A: 89.04, MIX_B: 79.0}
HEAD = ("Index; Total ; Query path;Query start (s);Query stop (s); Match path;Match id; Match start (s); "
        "Match stop (s); Match score; Time factor (%); Frequency factor(%); Seconds with match (%)\n")


def line(mix, start, query=None, reference=None, match=(0.0, 0.0), score_=0, factors=(1.0, 1.0)):
    window = f"{mix}-{start:.1f}_{start + 10:.1f}"
    if reference is None:
        return f"1 ; 1 ; {window} ; 0.000 ; 0.000 ; null ; null ; -1.000 ; -1.000 ; -1 ; -1.000 % ; -1.000 %; 0.00\n"
    return (f"1 ; 1 ; {window} ; {query[0]:.3f} ; {query[1]:.3f} ; {reference} ; 7 ; "
            f"{match[0]:.3f} ; {match[1]:.3f} ; {score_} ; {factors[0]:.3f} % ; {factors[1]:.3f} %; 1.00\n")


def output(mix, answers):
    """Every window `monitor` queries in the mix (10 s every 5 s, inside
    the file), with the given answers by window start and no match in the
    rest."""
    out, start = HEAD, 0.0
    while start + 10.0 <= DURATIONS[mix]:
        out += answers.get(start) or line(mix, start)
        start += 5.0
    return out


def log(mix, exit_code=0):
    return (f"start x\nINFO: Executed external command 'ffprobe -i \"{mix}\"' to find duration of "
            f"{DURATIONS[mix]}\nexit {exit_code} end x\n")


class PanakoUnmixdbTest(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.root = Path(self.folder.name)
        (self.root / "truth.tsv").write_text(TRUTH)
        self.truth = read_truth(self.root / "truth.tsv")
        self.out, self.logs = self.root / "out", self.root / "logs"
        self.out.mkdir()
        self.logs.mkdir()
        self.run = f"{self.out}:{self.logs}"
        # Mix A. ONE at window 10-20, query 1-8 s, so mix 11-19: the truth
        # puts ONE's time 2 + 11 = 13 at mix 11, and Panako says 13 with a
        # span of 7 s. TWO at window 50-60, mix 52-59, played at 1.05: the
        # truth puts 1 + 18 x 1.05 = 19.9 at mix 52; Panako says 20.4 (0.5 s
        # late) over a span of 7.7 s (speed 1.1, 4.76% above the truth's).
        # OTHER at window 20-30 with score 20: a wrong entry. THREE at
        # window 75-85 with score 12: weak at 13. ONE at window 70-80 (mix
        # 71-78, outside its play) with score 1: wrong at every answer.
        # TWO at window 25-35, mix 25-34: it touches its play's start (34)
        # without overlapping it, so it is a wrong entry too, score 1.
        self.write(MIX_A, {
            10.0: line(MIX_A, 10.0, (1.0, 8.0), ONE, (13.0, 20.0), 40),
            20.0: line(MIX_A, 20.0, (1.0, 8.0), OTHER, (5.0, 12.0), 20),
            25.0: line(MIX_A, 25.0, (0.0, 9.0), TWO, (1.0, 10.0), 1),
            50.0: line(MIX_A, 50.0, (2.0, 9.0), TWO, (20.4, 28.1), 30, (1.05, 1.05)),
            70.0: line(MIX_A, 70.0, (1.0, 8.0), ONE, (1.0, 8.0), 1),
            75.0: line(MIX_A, 75.0, (1.0, 8.0), THREE, (8.0, 18.0), 12),
        })
        # Mix B. TWO found with a score of exactly 13; ONE (position 2) gets
        # nothing; the clipped THREE is found at window 65-75 (mix 71-74).
        self.write(MIX_B, {
            5.0: line(MIX_B, 5.0, (1.0, 8.0), TWO, (9.0, 16.0), 13),
            65.0: line(MIX_B, 65.0, (6.0, 9.0), THREE, (2.5, 5.5), 50),
        })

    def write(self, mix, answers, folder=None):
        out = folder or self.out
        stem = Path(mix).stem
        (out / f"{stem}.out").write_text(output(mix, answers))
        (self.logs / f"{stem}.log").write_text(log(mix))

    def tearDown(self):
        self.folder.cleanup()

    def scored(self, threshold):
        return score(self.truth, load_run(self.truth, self.run), threshold)

    def test_found_wrong_and_clipped_at_13(self):
        summary = summarise(self.scored(13))
        self.assertEqual((summary["whole_plays"], summary["whole_found"]), (5, 3))
        self.assertEqual((summary["clipped_plays"], summary["clipped_found"]), (1, 1))
        self.assertEqual((summary["wrong_detections"], summary["wrong_mixes"], summary["wrong_max_score"]),
                         (1, 1, 20))
        self.assertEqual(summary["by_variant"], {"resample-none": [2, 3], "stretch-distortion": [1, 2]})
        self.assertEqual(summary["misses"]["resample-none"], {"weak": 1})
        self.assertEqual(summary["misses"]["resample, past 8%, outside 0.8-1.2"], {"weak": 1})
        self.assertEqual(summary["misses"]["stretch-distortion"], {"nothing": 1})

    def test_every_printed_answer_down_to_score_1(self):
        summary = summarise(self.scored(1))
        self.assertEqual(summary["whole_found"], 4)
        self.assertEqual((summary["wrong_detections"], summary["wrong_references"]), (3, 3))
        self.assertEqual(summarise(self.scored(2))["wrong_detections"], 1)

    def test_speed_and_position(self):
        plays = {(p["mix"], p["position"]): p for p in self.scored(13)["plays"]}
        one = plays[(MIX_A, 1)]
        self.assertAlmostEqual(one["position_error"], 0.0, places=6)
        self.assertAlmostEqual(one["speed_error"], 0.0, places=6)
        two = plays[(MIX_A, 2)]
        self.assertAlmostEqual(two["position_error"], 0.5, places=6)
        self.assertAlmostEqual(two["speed_error"], 1.1 / 1.05 - 1, places=6)
        self.assertEqual(two["time_factor"], 1.05)

    def test_speed_bins_at_their_limits(self):
        def bin_of(speed):
            return speed_bin({"speed": speed})
        self.assertEqual(bin_of(1.0), "native (1.0)")
        self.assertEqual(bin_of(1.05), "within 8%")
        self.assertEqual(bin_of(0.95), "within 8%")
        self.assertEqual(bin_of(1.0800005), "past 8%, within 0.8-1.2")
        self.assertEqual(bin_of(1.2), "past 8%, within 0.8-1.2")
        self.assertEqual(bin_of(0.8), "past 8%, within 0.8-1.2")
        self.assertEqual(bin_of(1.2000005), "past 8%, outside 0.8-1.2")
        self.assertEqual(bin_of(1.25), "past 8%, outside 0.8-1.2")

    def test_a_missing_last_window_is_refused(self):
        out = self.out / "set281mix3-stretch-distortion-01.out"
        out.write_text("\n".join(out.read_text().splitlines()[:-1]) + "\n")
        with self.assertRaises(SystemExit):
            load_run(self.truth, self.run)

    def test_a_failed_call_is_refused(self):
        (self.logs / "set281mix3-stretch-distortion-01.log").write_text(log(MIX_B, 1))
        with self.assertRaises(SystemExit):
            load_run(self.truth, self.run)

    def test_a_row_printed_twice_is_refused(self):
        out = self.out / "set044mix3-resample-none-00.out"
        out.write_text(out.read_text() + line(MIX_A, 20.0, (1.0, 8.0), OTHER, (5.0, 12.0), 20))
        with self.assertRaises(SystemExit):
            load_run(self.truth, self.run)

    def test_an_empty_span_is_refused(self):
        self.write(MIX_A, {10.0: line(MIX_A, 10.0, (2.0, 2.0), ONE, (13.0, 13.0), 40)})
        with self.assertRaises(SystemExit):
            load_run(self.truth, self.run)

    def test_kept_sets_refused(self):
        (self.root / "kept.tsv").write_text(TRUTH.replace("set281mix3", "set230mix3"))
        with self.assertRaises(SystemExit):
            read_truth(self.root / "kept.tsv")
        kept = self.root / "set275"
        kept.mkdir()
        with self.assertRaises(SystemExit):
            read_truth(kept / "truth.tsv")

    def test_compare(self):
        other = self.root / "other"
        other.mkdir()
        for path in self.out.iterdir():
            (other / path.name).write_text(path.read_text())
        changed = other / "set281mix3-stretch-distortion-01.out"
        changed.write_text(changed.read_text().replace(" ; 13 ; ", " ; 12 ; "))
        # A no-match row printed otherwise (its seconds-with-match field)
        # changes no count but is a difference between the runs.
        null = other / "set044mix3-resample-none-00.out"
        null.write_text(null.read_text().replace("-1.000 %; 0.00\n", "-1.000 %; 0.0\n", 1))
        (self.root / "sample.txt").write_text(f"{MIX_A}\n{MIX_B}\n")
        report = compare(self.root / "truth.tsv", self.root / "sample.txt",
                         [f"a={self.run}", f"b={other}:{self.logs}"])
        self.assertEqual(report["runs"]["a"]["whole_found"], 3)
        self.assertEqual(report["runs"]["b"]["whole_found"], 2)
        self.assertEqual((report["runs"]["b"]["found_only_here"], report["runs"]["b"]["found_only_in_a"]), (0, 1))
        self.assertEqual(report["runs"]["b"]["mixes_with_other_rows"], 2)


if __name__ == "__main__":
    unittest.main()
