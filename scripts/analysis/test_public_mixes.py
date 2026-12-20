import hashlib
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import public_mixes as pm  # noqa: E402


def row(mix, position, kind="track", role=None, file=None, sha="0" * 64,
        artist="A", title="T", status="fetched"):
    if role is None:
        role = "development" if mix in pm.DEVELOPMENT else "kept"
    if file is None:
        file = f"{mix}/tracks/{position}/x.mp3"
    return {"mix": mix, "role": role, "position": position, "kind": kind, "status": status,
            "page_artist": artist, "page_title": title, "file": file, "sha256": sha,
            "duration_s": "100.0"}


class KeptRefusal(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.dataset = self.dir.name
        for mix in ("B1", "B2", "B3", "T10", "T17"):
            os.makedirs(os.path.join(self.dataset, mix, "tracks", "1"))

    def tearDown(self):
        self.dir.cleanup()

    def test_paths_under_a_kept_mix_are_refused(self):
        for mix in pm.KEPT:
            path = os.path.join(self.dataset, mix, "tracks", "1", "x.mp3")
            with self.assertRaises(pm.KeptMaterial):
                pm.refuse_kept(self.dataset, path)
        pm.refuse_kept(self.dataset, os.path.join(self.dataset, "B1", "tracks", "1", "x.mp3"))

    def test_a_link_into_a_kept_mix_is_refused(self):
        link = os.path.join(self.dataset, "B1", "tracks", "1", "link.mp3")
        os.symlink(os.path.join(self.dataset, "B2", "tracks", "1"), link)
        with self.assertRaises(pm.KeptMaterial):
            pm.refuse_kept(self.dataset, link)

    def test_a_development_row_pointing_into_a_kept_mix_is_refused(self):
        bad = row("B1", "3", file="B2/tracks/1/x.mp3")
        with self.assertRaises(pm.KeptMaterial):
            pm.development_rows([bad], self.dataset)
        dotted = row("B1", "3", file="B1/../B3/tracks/1/x.mp3")
        with self.assertRaises(pm.KeptMaterial):
            pm.development_rows([dotted], self.dataset)

    def test_a_development_mix_row_marked_kept_is_refused(self):
        with self.assertRaises(pm.KeptMaterial):
            pm.development_rows([row("T10", "4", role="kept")], self.dataset)

    def test_kept_rows_are_never_chosen_and_shared_tracks_are_left_out(self):
        rows = [
            row("B1", "mix", kind="mix", file="B1/mix/m.mp3", sha="a" * 64),
            row("B1", "1", sha="b" * 64, artist="X", title="Same"),
            row("B1", "2", sha="c" * 64),
            row("B1", "3", sha="d" * 64, artist="Q", title="Song"),
            row("B2", "1", sha="c" * 64),
            row("T17", "5", sha="e" * 64, artist="q", title="song"),
            row("B3", "8", kind="unlocated", status="unlocated", file=""),
        ]
        chosen, shared, refused = pm.development_rows(rows, self.dataset)
        self.assertEqual([(r["mix"], r["position"]) for r in chosen], [("B1", "mix"), ("B1", "1")])
        self.assertEqual([(r["mix"], r["position"]) for r in shared], [("B1", "2"), ("B1", "3")])
        self.assertEqual(refused, ["B2 1", "T17 5", "B3 8"])


def det(file, start, end, hits=300, windows=4, confident=True, speed=1.0):
    return {"file": file, "aliases": [], "start": start, "end": end, "speed": speed, "hits": hits,
            "windows": windows, "confident": confident, "under": False}


class Scoring(unittest.TestCase):
    def test_merge_joins_parts_of_one_file_within_the_gap(self):
        plays = pm.merge_plays([
            det("a", 0, 50), det("a", 60, 100, hits=500, speed=1.02), det("a", 200, 230),
            det("b", 40, 90), det("c", 0, 10, confident=False),
        ])
        self.assertEqual([(p["file"], p["start"], p["end"], p["parts"]) for p in plays],
                         [("a", 0, 100, 2), ("b", 40, 90, 1), ("a", 200, 230, 1)])
        self.assertEqual(plays[0]["speed"], 1.02)
        self.assertEqual(plays[0]["hits"], 800)

    def test_longest_increasing_is_deterministic(self):
        self.assertEqual(pm.longest_increasing([1, 2, 3]), [0, 1, 2])
        self.assertEqual(pm.longest_increasing([]), [])
        seq = [1, 3, 2, 4]
        chain = pm.longest_increasing(seq)
        self.assertEqual(len(chain), 3)
        self.assertEqual([seq[i] for i in chain], [1, 3, 4])

    def test_a_repeat_is_out_of_order_but_named_a_repeat(self):
        position_of = {"f1": 1, "f2": 2, "f3": 3, "f4": 4}
        plays = pm.merge_plays([
            det("f1", 0, 100), det("f2", 90, 200), det("f1", 400, 450),
            det("f3", 210, 300), det("f4", 500, 600),
        ])
        order = pm.order_score(plays, position_of)
        self.assertEqual(order["sequence"], [1, 2, 3, 1, 4])
        self.assertEqual(order["lcs"], 4)
        self.assertEqual(order["out_of_order"], [{"position": 1, "start": 400, "kind": "repeat"}])
        self.assertEqual(order["displaced"], 0)

    def test_a_displaced_play_and_consecutive_plays_of_one_position(self):
        position_of = {"f1": 1, "f2": 2, "f3": 3, "f3b": 3}
        plays = pm.merge_plays([
            det("f1", 0, 100), det("f3", 100, 150), det("f3b", 160, 180), det("f2", 300, 400),
        ])
        order = pm.order_score(plays, position_of)
        self.assertEqual(order["sequence"], [1, 3, 2])
        self.assertEqual(order["lcs"], 2)
        self.assertEqual(order["out_of_order"][0]["kind"], "displaced")

    def test_contents_lengths_overlaps_and_gaps(self):
        plays = [det("a", 10, 100), det("b", 90, 115), det("c", 200, 300)]
        c = pm.contents(plays, 400)
        self.assertEqual(c["shorter_than_30s"], 1)
        self.assertEqual(c["overlapping_pairs"], 1)
        self.assertEqual([(g["start"], g["end"]) for g in c["gaps"]],
                         [(0.0, 10.0), (115.0, 200.0), (300.0, 400.0)])
        self.assertEqual(c["gaps_45s_or_more"], 2)

    def test_score_run_finds_names_wrong_and_reports_the_strongest_miss(self):
        mix = {"duration_s": 600, "positions": [
            {"position": 1, "artist": "A", "title": "One", "files": [{"path": "B1/1/a.mp3"}]},
            {"position": 2, "artist": "B", "title": "Two",
             "files": [{"path": "B1/2/b.mp3"}, {"path": "B1/2-file2/b2.mp3"}]},
        ]}
        report = {"plays": [
            {"asset": "B1/1/a.mp3", "start_seconds": 0, "end_seconds": 200, "speed": 1.01,
             "hits": 900, "windows": 18, "confidence": "confident"},
            {"asset": "B1/2/b.mp3", "start_seconds": 210, "end_seconds": 240, "speed": 1.0,
             "hits": 150, "windows": 3, "confidence": "possible"},
            {"asset": "T10/3/c.mp3", "start_seconds": 300, "end_seconds": 400, "speed": 1.0,
             "hits": 400, "windows": 5, "confidence": "confident"},
        ]}
        all_files = {"T10/3/c.mp3": "T10 3"}
        s = pm.score_run(mix, all_files, "L", "identify", report)
        self.assertEqual(s["found"], 1)
        self.assertEqual(s["wrong"][0]["other_mix_position"], "T10 3")
        self.assertEqual(s["missing"][0]["strongest"]["why"], "hits 150 < 240")
        self.assertIn("B1/2-file2/b2.mp3", s["candidates"]["2"])

    def test_invariant_reasons_give_raw_and_counted_figures(self):
        c = {"hits": 120, "windows": 4, "counted_hits": 60, "counted_windows": 2}
        self.assertEqual(pm.why_not_confident("R", c),
                         "hits 120 in 4 windows, counted 60 in 2 windows (rule: 80 hits in 3 windows, "
                         "or 72 in 3 windows of at least 10)")
        self.assertIn("counted not reported", pm.why_not_confident("P2", {"hits": 9, "windows": 2}))
        self.assertEqual(pm.why_not_confident("L", {"hits": 150, "windows": 2}),
                         "hits 150 < 240; windows 2 < 3")


class Reports(unittest.TestCase):
    def test_scan_reports_of_both_shapes_are_read(self):
        candidate = {"asset": "B1/2/b.mp3", "start_seconds": 5.0, "end_seconds": 25.0, "speed": 1.0,
                     "windows": 2, "hits": 150, "confident": False}
        ladder = {"detections": [], "score": {"tracks": [{"strongest_candidate": candidate}],
                                              "false_candidates": [dict(candidate, hits=20)]}}
        found = pm.detections_of("scan", ladder)
        self.assertEqual(sorted(d["hits"] for d in found), [20, 150])
        invariant = {"detections": [dict(candidate, confident=True, counted={"hits": 140, "windows": 3})],
                     "tracks": [{"strongest_candidate": dict(candidate, confident=True)}]}
        found = pm.detections_of("scan", invariant)
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0]["counted_hits"], 140)


class Times(unittest.TestCase):
    def test_times_take_the_first_system_in_order_and_refuse_collection_files(self):
        import json
        with tempfile.TemporaryDirectory() as d:
            positions = {"mixes": {"B1": {"duration_s": 100, "positions": [
                {"position": 1, "artist": "A", "title": "One", "files": [{"path": "B1/1/a.mp3"}]},
                {"position": 2, "artist": "B", "title": "Two", "files": [{"path": "B1/2/b.mp3"}]},
            ]}}}
            with open(os.path.join(d, "positions.json"), "w") as h:
                json.dump(positions, h)
            play = {"file": "B1/2/b.mp3", "start": 50.0, "end": 90.0, "speed": 1.03, "hits": 400,
                    "windows": 4}
            runs = {
                "L": {"found_positions": {}, "plays": [], "wrong": []},
                "R": {"found_positions": {"2": [play]}, "plays": [play], "wrong": []},
                "P2": {"found_positions": {"2": [dict(play, start=70.0)]}, "plays": [], "wrong": []},
                "L-scan": {"found_positions": {"1": [play]}, "plays": [], "wrong": []},
            }
            with open(os.path.join(d, "score.json"), "w") as h:
                json.dump({"mixes": {"B1": {"runs": runs}}}, h)
            [path] = pm.times(os.path.join(d, "score.json"), d, d)
            with open(path) as h:
                lines = [line.rstrip("\n").split("\t") for line in h]
            self.assertEqual(lines[1][8], "")
            self.assertEqual(lines[2][3:9], ["50.0", "90.0", "+3.00", "b.mp3", "R", "R,P2"])
            self.assertIn("not checked by ear", lines[2][9])
            runs["P2"]["found_positions"]["2"] = [dict(play, file="B1/2-mixpage/b.mp3")]
            positions["mixes"]["B1"]["positions"][1]["files"].append({"path": "B1/2-mixpage/b.mp3"})
            with open(os.path.join(d, "positions.json"), "w") as h:
                json.dump(positions, h)
            with open(os.path.join(d, "score.json"), "w") as h:
                json.dump({"mixes": {"B1": {"runs": runs}}}, h)
            [path] = pm.times(os.path.join(d, "score.json"), d, d)
            with open(path) as h:
                row = [line.rstrip("\n").split("\t") for line in h][2]
            self.assertIn("other file of this position named: 2-mixpage/b.mp3", row[9])
            runs["P2"]["found_positions"]["2"] = [dict(play, file="second-library/x.mp3")]
            with open(os.path.join(d, "score.json"), "w") as h:
                json.dump({"mixes": {"B1": {"runs": runs}}}, h)
            with self.assertRaises(SystemExit):
                pm.times(os.path.join(d, "score.json"), d, d)


class Corpus(unittest.TestCase):
    def make(self, dataset, rel, content):
        path = os.path.join(dataset, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as h:
            h.write(content)
        return hashlib.sha256(content).hexdigest()

    def rows(self, dataset):
        rows = []
        for mix in pm.DEVELOPMENT:
            rows.append(row(mix, "mix", kind="mix", file=f"{mix}/mix/m.mp3",
                            sha=self.make(dataset, f"{mix}/mix/m.mp3", mix.encode())))
            rows.append(row(mix, "1", file=f"{mix}/tracks/1/t.mp3", title=f"{mix} one",
                            sha=self.make(dataset, f"{mix}/tracks/1/t.mp3", (mix + "1").encode())))
        rows.append(row("B2", "1", file="B2/tracks/1/k.mp3", title="kept one",
                        sha=self.make(dataset, "B2/tracks/1/k.mp3", b"kept")))
        return rows

    def test_a_corpus_left_with_other_files_is_refused(self):
        with tempfile.TemporaryDirectory() as d:
            dataset, out = os.path.join(d, "data"), os.path.join(d, "out")
            rows = self.rows(dataset)
            summary = pm.build_lists(out, rows, dataset)
            self.assertEqual(summary["shared_with_kept"], [])
            self.assertEqual(summary["kept_rows_not_read"], ["B2 1"])
            stale = os.path.join(out, "corpus", "library", "B1", "2", "k.mp3")
            os.makedirs(os.path.dirname(stale))
            with open(stale, "wb") as h:
                h.write(b"kept")
            with self.assertRaises(pm.KeptMaterial):
                pm.build_lists(out, rows, dataset)

    def test_a_development_mix_row_with_a_kept_files_digest_is_refused(self):
        with tempfile.TemporaryDirectory() as d:
            dataset = os.path.join(d, "data")
            rows = self.rows(dataset)
            rows[0]["sha256"] = rows[-1]["sha256"]
            with self.assertRaises(pm.KeptMaterial):
                pm.development_rows(rows, dataset)


def seg(start, end, hits, windows, confidence):
    return {"start_seconds": start, "end_seconds": end, "speed": 1.0, "hits": hits,
            "windows": windows, "confidence": confidence}


class Identify(unittest.TestCase):
    def report(self):
        return {
            "plays": [{
                "asset": "B1/1/a.mp3", "same_audio": ["B1/1-file2/a2.mp3"], "start_seconds": 0,
                "end_seconds": 95, "speed": 1.0, "hits": 450, "windows": 6, "confidence": "confident",
                "segments": [seg(0, 20, 300, 3, "confident"), seg(75, 95, 150, 2, "possible")],
            }],
            "under": [{
                "asset": "B1/2/b.mp3", "start_seconds": 10, "end_seconds": 15, "speed": 1.0,
                "hits": 250, "windows": 3, "confidence": "confident",
                "segments": [seg(10, 15, 250, 3, "confident")],
            }],
        }

    def test_segments_aliases_and_under_plays(self):
        found = pm.detections_of("identify", self.report())
        self.assertEqual([(d["start"], d["confident"], d["under"]) for d in found],
                         [(0, True, False), (75, False, False), (10, True, True)])
        plays = pm.merge_plays(found)
        self.assertEqual([(p["file"], p["start"], p["end"], p["under"]) for p in plays],
                         [("B1/1/a.mp3", 0, 20, False), ("B1/2/b.mp3", 10, 15, True)])
        self.assertEqual(pm.position_for({"file": "x", "aliases": ["B1/1-file2/a2.mp3"]},
                                         {"B1/1-file2/a2.mp3": 1}), (1, "B1/1-file2/a2.mp3"))
        c = pm.contents(plays, 100)
        self.assertEqual(c["successive_overlap_s"]["max"], 5)

    def test_score_reads_aliases_and_fills_l_misses_from_the_ladder_scan(self):
        with tempfile.TemporaryDirectory() as d:
            positions = {"mixes": {"B1": {"duration_s": 300, "positions": [
                {"position": 1, "artist": "A", "title": "One",
                 "files": [{"path": "B1/1-file2/a2.mp3"}, {"path": "B1/1/a.mp3"}]},
                {"position": 2, "artist": "B", "title": "Two", "files": [{"path": "B1/2/b.mp3"}]},
                {"position": 3, "artist": "C", "title": "Three", "files": [{"path": "B1/3/c.mp3"}]},
            ]}}}
            with open(os.path.join(d, "positions.json"), "w") as h:
                json.dump(positions, h)
            report = self.report()
            report["under"] = []
            scan = {"detections": [
                {"asset": "B1/2/b.mp3", "start_seconds": 100, "end_seconds": 130, "speed": 1.0,
                 "hits": 400, "windows": 3, "confident": True},
                {"asset": "B1/3/c.mp3", "start_seconds": 200, "end_seconds": 215, "speed": 1.0,
                 "hits": 50, "windows": 2, "confident": False}]}
            paths = []
            for name, content in (("l.json", report), ("scan.json", scan)):
                paths.append(os.path.join(d, name))
                with open(paths[-1], "w") as h:
                    json.dump(content, h)
            out = os.path.join(d, "score.json")
            result = pm.score(d, [["B1", "L", "identify", paths[0]], ["B1", "L-scan", "scan", paths[1]]], out)
            run = result["mixes"]["B1"]["runs"]["L"]
            self.assertEqual(run["found_positions"]["1"][0]["file"], "B1/1/a.mp3")
            self.assertEqual(run["candidates"]["1"]["B1/1-file2/a2.mp3"]["confident_detections"], 1)
            missing = {m["position"]: m for m in run["missing"]}
            self.assertEqual(missing[2]["ladder_scan"], "confident in the harness's ladder scan")
            self.assertEqual(missing[3]["ladder_scan"]["hits"], 50)
            self.assertEqual(result["mixes"]["B1"]["disagreements"], [])
            with self.assertRaises(SystemExit):
                pm.score(d, [["B1", "L", "identify", paths[0]]],
                         os.path.join(pm.ROOT, "docs", "score.json"))


class Disagreement(unittest.TestCase):
    def test_different_files_of_one_position_are_listed(self):
        mix = {"positions": [{"position": 2, "artist": "B", "title": "Two", "files": []}]}
        runs = {"L": {"found_positions": {"2": [{"file": "B1/2/b.mp3", "start": 10.0}]}},
                "R": {"found_positions": {"2": [{"file": "B1/2-mixpage/b.mp3", "start": 12.0}]}}}
        [d] = pm.disagreements(mix, runs)
        self.assertEqual(d["files"], {"L": ["B1/2/b.mp3"], "R": ["B1/2-mixpage/b.mp3"]})


class Compare(unittest.TestCase):
    def test_distinct_collection_files_kept_lost_and_gained(self):
        with tempfile.TemporaryDirectory() as d:
            positions = {"mixes": {"B1": {"duration_s": 300, "positions": [
                {"position": 1, "artist": "A", "title": "Gettin' busy", "files": []},
                {"position": 2, "artist": "B", "title": "Two", "files": []}]}}}
            with open(os.path.join(d, "positions.json"), "w") as h:
                json.dump(positions, h)
            private = {"file": "second-library/x/Gettin_Busy (VIP).mp3", "start": 1.0, "hits": 300,
                       "collection": True}
            public = {"mixes": {"B1": {"runs": {"L-scan": {
                "found_positions": {"1": [{}], "2": [{}]}, "wrong": []}}}}}
            nas = {"mixes": {"B1": {"runs": {"L": {
                "found_positions": {"1": [{}]},
                "wrong": [private, dict(private, start=200.0, hits=500),
                          dict(private, file="second-library/y/Other.mp3")]}}}}}
            paths = []
            for name, content in (("public.json", public), ("nas.json", nas)):
                paths.append(os.path.join(d, name))
                with open(paths[-1], "w") as h:
                    json.dump(content, h)
            out = pm.compare(d, paths[0], paths[1], [["L", "L-scan"]], os.path.join(d, "c.json"))
            entry = out["B1"]["L vs L-scan"]
            self.assertEqual((entry["kept"], entry["lost"], entry["gained"]), ([1], [2], []))
            self.assertEqual(entry["collection_files"], 2)
            self.assertEqual(entry["collection_files_same_title"], 1)
            self.assertEqual(entry["collection"]["second-library/x/Gettin_Busy (VIP).mp3"]["plays"], 2)


if __name__ == "__main__":
    unittest.main()
