import copy
import os
from pathlib import Path
import tempfile
import unittest

from checks import intervals, play, report, SHORT
from compare import (CASES, COMMANDS, FIXTURES, check, comparable, compare, environment,
                     fresh, provenance, snapshot)


class Tests(unittest.TestCase):
    def test_empty_and_incomplete(self):
        for names in ([], COMMANDS[:-1], COMMANDS + ["extra"]):
            rows = {name: {"err": ""} for name in names}
            with self.assertRaises(ValueError):
                compare(rows, rows)

    def test_one_wrong_result(self):
        original = {name: dict(err="", out='{"hits":321}', code=0) for name in COMMANDS}
        compare(original, original)
        for key, value in (("out", '{"hits":322}'), ("code", 1), ("err", "warning")):
            changed = copy.deepcopy(original)
            changed["open"][key] = value
            with self.assertRaisesRegex(ValueError, "open: CLI difference"):
                compare(original, changed)

    def test_times(self):
        def row(elapsed, searched):
            return comparable(dict(err=f"searched 2:08 of audio in {elapsed} s (decoding {elapsed} s)\n"
                                   f"searched key lock over 1 stretches, {searched} s of 128.0 s"))
        self.assertEqual(row("2.0", "43.1"), row("0.1", "43.1"))
        self.assertNotEqual(row("2.0", "43.1"), row("2.0", "43.2"))

    def test_keep_non_timing_diagnostics(self):
        for message in ("warning: retry in 1.0 s", "decoding 1.0 s", "other in 1.0 s",
                        "loaded the saved index /in 1.0 s/cache.index in 2.0 s"):
            self.assertIn("1.0 s", comparable(dict(err=message))["err"])

    def test_provenance(self):
        inputs = {name: dict(size=int(name != "empty.toml"), modified_nanos=0, digest="f" * 64)
                  for name in FIXTURES}
        inputs["tools"] = {"ffmpeg": "/ffmpeg", "ffprobe": "/ffprobe"}
        binaries = dict.fromkeys(("baseline", "candidate", "fixture"), "a" * 64)
        evidence = dict(inputs=inputs, binaries=binaries, core={"err": ""})
        provenance(evidence)
        for key, field in (("inputs", "files/b.wav"), ("core", "err"), ("binaries", "fixture")):
            partial = copy.deepcopy(evidence)
            del partial[key][field]
            with self.assertRaises(ValueError):
                provenance(partial)

    def test_wrong_clocks_or_missing_copy_on_both_sides(self):
        segment = dict(start_seconds=4, end_seconds=22, track_start_seconds=9,
                       track_end_seconds=27.576, speed=1.032, playback="turntable",
                       confidence="possible", hits=350, windows=2)
        item = dict(segment, asset="a.wav", same_audio=["b.wav"], segments=[segment],
                    tags={"title": "Burst Alpha"}, same_audio_tags={"b.wav": {"title": "Burst Beta"}})
        play(item, "a", SHORT, "possible")
        for field in ("start_seconds", "track_end_seconds", "speed"):
            bad = dict(segment)
            bad[field] += 3
            with self.assertRaises(ValueError):
                play(dict(item, segments=[bad], **{field: bad[field]}), "a", SHORT, "possible")
        for bad in (dict(item, same_audio=[]), dict(item, segments=[])):
            with self.assertRaises(ValueError):
                play(bad, "a", SHORT, "possible")

    def test_inconsistent_grade(self):
        segment = dict(start_seconds=4, end_seconds=22, track_start_seconds=9,
                       track_end_seconds=27.576, speed=1.032, playback="turntable",
                       confidence="confident", hits=60, windows=1)
        item = dict(segment, asset="x.wav", same_audio=[], segments=[segment])
        with self.assertRaisesRegex(ValueError, "inconsistent grade"):
            play(item, "x", SHORT)

    def test_incomplete_capture(self):
        with self.assertRaisesRegex(ValueError, "incomplete"):
            check({"phase": "candidate mask"})

    def test_unexpected_files(self):
        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch)
            for name in ("files", "bin"):
                (root / name).mkdir()
            for name in ("mix.wav", "short.wav", "blend.wav", "absent.wav", "omit", "empty.toml"):
                (root / name).touch()
            snapshot(root)
            (root / "extra").touch()
            with self.assertRaisesRegex(ValueError, "unexpected files"):
                snapshot(root)

    def test_stale(self):
        for replaced, saved in ((False, "{}"), (True, "old")):
            with self.assertRaisesRegex(ValueError, "replacement|stale"):
                report(CASES[0], dict(code=0, out="{}", saved=saved, replaced=replaced), {})

    def test_intervals(self):
        core = "covered 0\nopen 1\n28 100 224000 800000\njoin ok\n"
        turn = {"plays": [{"segments": [{"end_seconds": 41}, {"start_seconds": 93}]}],
                "query": {"start_seconds": 3}}
        rows = {k: {"err": f"searched key lock over {n} stretches, {t} s of 128.0 s"}
                for k, n, t in (("open", 1, "72.0"), ("warm", 0, "0.0"), ("stale", 0, "0.0"), ("covered", 0, "0.0"))}
        intervals(core, turn, rows)
        for wrong in (core.replace("800000", "799999"), core.replace("28 ", "27 "),
                      core.replace("covered 0", "covered 1")):
            with self.assertRaises(ValueError):
                intervals(wrong, turn, rows)

    def test_environment(self):
        root = Path("/invented")
        env = environment(root)
        self.assertFalse(any(key.startswith("GUNFINGER") for key in env))
        for key in ("HOME", "XDG_DATA_HOME", "XDG_CACHE_HOME", "XDG_CONFIG_HOME", "PATH", "TMPDIR"):
            self.assertTrue(Path(env[key]).is_relative_to(root))

    def test_reject_reused_directory_or_link(self):
        with tempfile.TemporaryDirectory() as scratch:
            parent = Path(scratch)
            link = parent / "link"
            link.symlink_to(parent)
            for path in (link, parent / "link" / ".."):
                with self.assertRaises((ValueError, FileExistsError)):
                    fresh(path)
            os.chmod(parent, 0o750)
            with self.assertRaises(ValueError):
                fresh(parent / "new")


if __name__ == "__main__":
    unittest.main()
