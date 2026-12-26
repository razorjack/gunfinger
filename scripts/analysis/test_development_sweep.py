"""Invented sweeps and temporary inputs only."""
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import development_sweep as sweep


def detection(asset, correct):
    return dict(asset=asset, correct=correct, confident=True, windows=3, hits=240,
                speed_percent=0.0)


def fixture(nas):
    queries = []
    summaries = []
    for speed in sweep.SPEEDS:
        wrong = nas and speed <= 3
        summaries.append(dict(speed_percent=speed, indexed_excerpts=60, recalled=60, recall=1.0,
                              wrong_answers=int(wrong), mean_speed_error_percent=abs(speed),
                              max_speed_error_percent=abs(speed)))
        for i in range(80):
            file = f"example-{i}"
            found = [detection(file, True)] if i < 60 else []
            if i == 60 and wrong:
                found.append(detection("other", False))
            queries.append(dict(asset=file, held_out=i >= 60, start_seconds=i + 0.5,
                                speed_percent=speed, detections=found))
    return dict(seed=2026, indexed_assets=1000 if nas else 100, held_out_clusters=20,
                queries=queries, per_speed=summaries)


class DevelopmentSweep(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.reference = self.root / "reference"
        self.current = self.root / "current"
        self.report = fixture(True)
        self.reference.write_text(json.dumps(self.report))

    def compare(self, scale="nas"):
        self.current.write_text(json.dumps(self.report))
        output = io.StringIO()
        with redirect_stdout(output):
            sweep.compare(scale, self.reference, self.current, self.reference)
        return output.getvalue()

    def test_numeric_changes_keep_failure_visible(self):
        self.report["queries"][60]["detections"][0].update(hits=251, speed_percent=1.0)
        output = self.compare()
        self.assertIn("FAILED - 7", output)
        self.assertIn("query 60 hits 240 -> 251", output)
        self.assertIn("query 60 speed_percent 0.0 -> 1.0", output)
        self.assertIn("development regression only", output)

    def test_retained_error_needs_positive_playback_ratio(self):
        for speed in (-100.0, -101.0):
            self.report["queries"][60]["detections"][0].update(fitted=True, speed_percent=speed)
            with self.subTest(speed=speed), self.assertRaisesRegex(ValueError, "playback ratio"):
                self.compare()

    def test_disappearance(self):
        self.report["queries"][60]["detections"].clear()
        self.report["per_speed"][0]["wrong_answers"] = 0
        self.assertIn("Disappeared errors: 1", self.compare())

    def test_small_requires_zero(self):
        self.report = fixture(False)
        self.reference.write_text(json.dumps(self.report))
        self.assertIn("passed - 0", self.compare("small"))
        self.report["queries"][60]["detections"].append(detection("other", False))
        self.report["per_speed"][0]["wrong_answers"] = 1
        with self.assertRaisesRegex(ValueError, "new"):
            self.compare("small")

    def test_substitutions_and_multiplicity(self):
        queries = self.report["queries"]
        wrong = queries[60]["detections"]
        wrong[0]["asset"] = "substitute"
        with self.assertRaisesRegex(ValueError, "substituted"):
            self.compare()
        wrong[0]["asset"] = "other"
        queries[61]["detections"] = wrong
        queries[60]["detections"] = []
        with self.assertRaisesRegex(ValueError, "substituted"):
            self.compare()
        queries[60]["detections"] = wrong * 2
        queries[61]["detections"] = []
        self.report["per_speed"][0]["wrong_answers"] = 2
        with self.assertRaisesRegex(ValueError, "repeated"):
            self.compare()

    def test_malformed_and_changed_inputs(self):
        for delta in [dict(held_out=1), dict(asset="changed"), dict(start_seconds=1.0),
                      dict(speed_percent=-5), dict(detections={})]:
            with self.subTest(delta=delta), self.assertRaises(ValueError):
                self.report = fixture(True)
                self.report["queries"][60].update(delta)
                self.compare()
        for delta in [dict(correct=True), dict(same_title=True), dict(partner=True),
                      dict(confident=False), dict(windows=True), dict(hits=239),
                      dict(speed_percent=float("nan")), dict(asset="")]:
            with self.subTest(delta=delta), self.assertRaises(ValueError):
                self.report = fixture(True)
                self.report["queries"][60]["detections"][0].update(delta)
                self.compare()
        self.current.write_text('{"seed": 2026, "seed": 2026}')
        with self.assertRaisesRegex(ValueError, "duplicate"):
            sweep.read(self.current)

    def test_incomplete_or_inconsistent(self):
        for key in self.report["per_speed"][0]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.report = fixture(True)
                self.report["per_speed"][0][key] += 1
                self.compare()
        for field in ("queries", "per_speed"):
            self.report = fixture(True)
            self.report[field].pop()
            with self.assertRaisesRegex(ValueError, "incomplete"):
                self.compare()
        self.report = fixture(True)
        self.report["queries"][0] = self.report["queries"][1]
        with self.assertRaisesRegex(ValueError, "query"):
            self.compare()

    def test_recall_at_individual_speed(self):
        for misses in (3, 4):
            for q in self.report["queries"][80:80 + misses]:
                q["detections"].clear()
            self.report["per_speed"][1].update(recalled=60 - misses, recall=(60 - misses) / 60)
            if misses == 3:
                self.compare()
            else:
                with self.assertRaisesRegex(ValueError, "recall below"):
                    self.compare()

    def test_parent_must_reproduce(self):
        self.current.write_text("{}")
        with self.assertRaisesRegex(ValueError, "parent"):
            sweep.compare("nas", self.reference, self.reference, self.current)

    def test_corrected_parent_still_uses_frozen_errors(self):
        parent = self.root / "parent"
        self.report["queries"][60]["detections"][0]["speed_percent"] = 1.0
        parent.write_text(json.dumps(self.report))
        with patch.dict(sweep.WINDOW_SWEEPS, nas=sweep.digest(parent)):
            with redirect_stdout(io.StringIO()) as output:
                sweep.compare("nas", self.reference, parent, parent)
            self.assertIn("FAILED - 7", output.getvalue())
            self.assertIn("speed_percent 0.0 -> 1.0", output.getvalue())
            with self.assertRaisesRegex(ValueError, "parent"):
                sweep.check_parent("small", self.reference, parent)
            self.report["queries"][60]["detections"][0]["asset"] = "substitute"
            self.current.write_text(json.dumps(self.report))
            with self.assertRaisesRegex(ValueError, "substituted"):
                sweep.compare("nas", self.reference, self.current, parent)
            with self.assertRaisesRegex(ValueError, "parent"):
                sweep.check_parent("nas", self.reference, self.current)

    def test_scope_and_exit(self):
        args = ["check", "audit", "base", "small", str(self.root), "corpus", "store",
                "--jobs", "1"]
        with patch("sys.argv", args + ["--other", "other"]), self.assertRaisesRegex(
                SystemExit, "STOP.*scale"):
            sweep.main()
        with patch("sys.argv", args), self.assertRaisesRegex(SystemExit, "STOP"):
            sweep.main()

    def test_staged_inputs_and_command(self):
        work = self.root / "base/small"
        frozen = work / "baselines/listening-2026-12-15-linux"
        binary = self.root / "bin/base/gunfinger-eval"
        cluster = work / "reports/duplicate-clusters.json"
        panel = work / "panels" / sweep.SWEEP
        for path in (binary, cluster, panel):
            path.parent.mkdir(parents=True)
            path.write_text("fixture")
        for file in ("same-titles.txt", "pair-verdicts.txt"):
            (work / file).write_text("fixture")
        sha = sweep.digest(cluster)
        frozen.mkdir(parents=True)
        provenance = frozen / "provenance.json"
        provenance.write_text(json.dumps(dict(corpus_store={}, clusters=sha, pair_verdicts=sha,
                                              same_titles=sha, panels=sweep.listing(panel.parent))))
        (frozen / sweep.SWEEP).write_text(json.dumps(fixture(False)))

        def search(command, check):
            self.assertTrue(check)
            self.assertEqual(command[-3:], ["sweep", "--seed", "2026"])
            (work / "sweep/seed-2026").mkdir(parents=True)
            (work / "reports" / sweep.SWEEP).write_text(json.dumps(fixture(False)))

        args = ["check", "run", "base", "small", str(self.root), "corpus", "store", "--jobs", "1"]
        with (patch("sys.argv", args), patch.object(sweep, "check_store"),
              patch.object(sweep, "SMALL_CLUSTERS", sha),
              patch.dict(sweep.BASELINES, small=sweep.listing(frozen)),
              patch.object(sweep, "RENDERS", sweep.hashlib.sha256(b"{}").hexdigest()),
              patch.object(sweep.subprocess, "run", side_effect=search) as run,
              redirect_stdout(io.StringIO())):
            sweep.main()
            with self.assertRaisesRegex(SystemExit, "empty run"):
                sweep.main()
            args[1] = "audit"
            sweep.main()
            run.assert_called_once()
            args[-1] = "2"
            with self.assertRaisesRegex(SystemExit, "command"):
                sweep.main()
            panel.write_text("changed")
            with self.assertRaisesRegex(SystemExit, "panels"):
                sweep.main()
            provenance.write_text("{}")
            with self.assertRaisesRegex(SystemExit, "provenance"):
                sweep.main()

    def test_nas_candidate_checks_both_runs(self):
        def stage(build):
            work = self.root / build / "nas"
            binary = self.root / "bin" / build / "gunfinger-eval"
            reports = work / "reports/library-nas-dnb-peaks"
            frozen = work / "baselines/listening-2026-12-15-linux-nas"
            for path in (binary, work / "panels" / sweep.SWEEP, work / "pair-verdicts.txt",
                         work / "same-titles.txt", work / "reports/duplicate-clusters.json",
                         reports / "duplicate-clusters.json", reports / "library-map.json",
                         work / "indexes/library-nas-dnb-peaks.index"):
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("fixture")
            sha = sweep.digest(binary)
            frozen.mkdir(parents=True)
            data = dict(corpus_store={}, other_store={}, clusters=sha, pair_verdicts=sha,
                        same_titles=sha, panels=sweep.listing(work / "panels"))
            (frozen / "provenance.json").write_text(json.dumps(data))
            (frozen / sweep.SWEEP).write_bytes(self.reference.read_bytes())
            return work, sha, sweep.listing(frozen)

        def search(command, check):
            work = command[2]
            self.assertIn("--other-peaks-dir", command)
            (work / "sweep/seed-2026").mkdir(parents=True)
            (work / "reports/library-nas-dnb-peaks" / sweep.SWEEP).write_bytes(
                self.reference.read_bytes())

        parent, sha, pin = stage("base")
        candidate, _, _ = stage("candidate")
        args = ["check", "run", "base", "nas", str(self.root), "corpus", "store",
                "--other", "nas-dnb-peaks", "--jobs", "1"]
        with (patch("sys.argv", args), patch.object(sweep, "check_store"),
              patch.multiple(sweep, SMALL_CLUSTERS=sha, INDEX=sha, MAP=sha,
                             RENDERS=sweep.hashlib.sha256(b"{}").hexdigest()),
              patch.dict(sweep.BASELINES, nas=pin),
              patch.object(sweep.subprocess, "run", side_effect=search) as run,
              redirect_stdout(io.StringIO())):
            sweep.main()
            args[2] = "candidate"
            sweep.main()
            args[1] = "audit"
            sweep.main()
            for file, reason in [(parent / "development-sweep.json", "command"),
                                 (candidate / "reports/library-nas-dnb-peaks/library-map.json", "map"),
                                 (candidate / "indexes/library-nas-dnb-peaks.index", "index")]:
                saved = file.read_bytes()
                file.write_text("{}")
                with self.assertRaisesRegex(SystemExit, reason):
                    sweep.main()
                file.write_bytes(saved)
            (candidate / "sweep/seed-2026/extra").write_text("extra")
            with self.assertRaisesRegex(SystemExit, "render"):
                sweep.main()
            self.assertEqual(run.call_count, 2)
