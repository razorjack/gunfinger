"""Run in fresh private scratch, or recheck saved synthetic observations."""
import json
import os
import subprocess
import sys
import unittest

from scratch import scratch, target

CASES = ("present", "absent")
MODES = (("Fitted", "both"), ("Fitted", "turntable"), ("Fitted", "key-lock"),
         ("Fitted", "gaps"), ("SinglePass", "both"))
FIELDS = ("start_seconds", "end_seconds", "track_start_seconds", "track_end_seconds",
          "speed", "playback", "confidence", "windows", "hits")


def run(directory):
    directory.mkdir(mode=0o700)
    bin_dir = target() / "release"
    env = {"HOME": str(directory), "TMPDIR": str(directory),
           "XDG_CONFIG_HOME": str(directory / "config"),
           "XDG_CACHE_HOME": str(directory / "cache"),
           "XDG_DATA_HOME": str(directory / "data"),
           "PATH": os.environ["PATH"], "LC_ALL": "C", "OPENBLAS_NUM_THREADS": "1",
           "OMP_NUM_THREADS": "1"}

    def capture(name, args):
        print(name, *args, flush=True)
        with (directory / name).open("xb") as out:
            subprocess.run(args, cwd=directory, env=env, stdout=out, check=True)

    (directory / "empty.toml").touch()
    capture("rows", [bin_dir / "probe218"])
    cli = [bin_dir / "gunfinger", "--config", "empty.toml", "--peaks-dir", "store",
           "--jobs", "1"]
    capture("index.out", cli + ["index", "files"])
    for case in CASES:
        for matcher, mode in MODES:
            args = ["identify", f"{case}.wav", "--library", "files", "--format", "json"]
            if case == "present":
                args.extend(["--start", "2"])
            if mode != "both":
                args.extend(["--playback", mode])
            if matcher == "SinglePass":
                args.append("--single-pass")
            capture(f"{case}-{matcher}-{mode}.json", cli + args)


def parse(text):
    rows = {}
    for line in text.splitlines():
        kind, *parts = line.split()
        if kind == "case":
            case, matcher, mode, count = parts
            key = case, matcher, mode
            if key in rows or int(count) != (82 if mode == "both" else 41):
                raise ValueError("case or progress")
            rows[key] = []
        elif kind == "files":
            rows[key].append((kind, *parts))
        elif kind in ("play", "segment"):
            if len(parts) != len(FIELDS):
                raise ValueError("row width")
            rows[key].append((kind, *map(float, parts[:5]), *parts[5:7], *map(int, parts[7:])))
        else:
            raise ValueError("row type")
    if set(rows) != {(c, m, p) for c in CASES for m, p in MODES}:
        raise ValueError("case coverage")
    return rows


def project(report):
    rows = []
    for play in report["plays"]:
        rows.append(("files", play["asset"], *play["same_audio"]))
        rows.append(("play", *(play[f] for f in FIELDS)))
        rows.extend(("segment", *(s[f] for f in FIELDS)) for s in play["segments"])
    return rows


def assess(report, case, matcher, mode, actual):
    query = report["query"]
    search = report["search"]
    fitted = matcher == "Fitted"
    name = "fitted-skip-0.01-links" if fitted else "single-pass"
    rule = f"confident: {240 if fitted else 200} hits in 3 windows; possible: 60 hits"
    profile = "peaks-v2 rate=8000 fft=1024 hop=128 bins=5..500 nbhd=12x12 floor=-10"
    if (report["schema_version"] != 3 or query["playback"] != mode
            or query["start_seconds"] != (2 if case == "present" else 0)
            or query["duration_seconds"] != 64 or search["profile"] != profile
            or not search["matching"].startswith(f"lines-chains-v3 {name} ")
            or search["confidence"] != rule + "; play=max-segment"
            or bool(search.get("key_lock_over_gaps")) != (mode == "gaps")
            or search.get("under") or search.get("second_grid")):
        raise ValueError("CLI settings")
    expected = project(report)
    if actual != expected:
        raise ValueError(f"different rows, CLI {expected}")
    if case == "absent":
        if expected:
            raise ValueError("unexpected play")
        return
    if (len(report["plays"]) != 1 or expected[0] != ("files", "a.wav", "b.wav")
            or expected[1][7] != "confident" or not report["plays"][0]["segments"]):
        raise ValueError("positive identity or confidence")
    _, start, end, left, right, speed, *_ = expected[1]
    if (abs(start - 18) > 1 or abs(end - 66) > 1 or abs(left) > 1
            or abs(right - 48) > 1 or abs(speed - 1) > 0.01):
        raise ValueError("planted position or speed")


def check(directory):
    saved = parse((directory / "rows").read_text())
    failures = 0
    for (case, matcher, mode), actual in saved.items():
        try:
            report = json.loads((directory / f"{case}-{matcher}-{mode}.json").read_text())
            assess(report, case, matcher, mode, actual)
            result = "pass"
        except (OSError, ValueError, KeyError, TypeError, IndexError, AttributeError) as error:
            failures += 1
            result = f"fail {error}"
        print(case, matcher, mode, result, *actual)
    if failures:
        raise ValueError(f"{failures} failed comparisons")


class Tests(unittest.TestCase):
    def test_projection(self):
        record = dict(zip(FIELDS, (2., 12., 3., 13., 1., "turntable", "possible", 1, 80)))
        play = dict(record, asset="a", same_audio=["b"], segments=[record])
        row = tuple(record.values())
        self.assertEqual(project({"plays": [play]}),
                         [("files", "a", "b"), ("play", *row), ("segment", *row)])
        self.assertEqual(project({"plays": []}), [])

    def test_settings_and_placement(self):
        record = dict(zip(FIELDS, (18., 66., 0., 48., 1., "turntable", "confident", 5, 800)))
        play = dict(record, asset="a.wav", same_audio=["b.wav"], segments=[record])
        search = dict(profile="peaks-v2 rate=8000 fft=1024 hop=128 bins=5..500 nbhd=12x12 floor=-10",
                      matching="lines-chains-v3 fitted-skip-0.01-links test",
                      confidence="confident: 240 hits in 3 windows; possible: 60 hits; play=max-segment")
        query = dict(start_seconds=2, duration_seconds=64, playback="both")
        report = dict(plays=[play], schema_version=3, search=search, query=query)
        args = report, "present", "Fitted", "both"
        assess(*args, project(report))
        with self.assertRaisesRegex(ValueError, "different"):
            assess(*args, [])
        play["start_seconds"] -= 2
        with self.assertRaisesRegex(ValueError, "planted"):
            assess(*args, project(report))
        search["key_lock_over_gaps"] = "unexpected"
        with self.assertRaisesRegex(ValueError, "settings"):
            assess(*args, project(report))

    def test_matrix(self):
        headers = [f"case {c} {m} {p} {82 if p == 'both' else 41}\n"
                   for c in CASES for m, p in MODES]
        rows = "files a b\nplay 1 2 3 4 1 key-locked confident 3 240\n"
        text = "".join(headers)
        self.assertEqual(parse(text + rows)["absent", "SinglePass", "both"][1],
                         ("play", 1., 2., 3., 4., 1., "key-locked", "confident", 3, 240))
        for bad in (text + headers[0], "".join(headers[:-1]), text.replace("82", "41"),
                    text + "play 1\n"):
            with self.assertRaises(ValueError):
                parse(bad)


if __name__ == "__main__":
    if sys.argv[1:] == ["test"]:
        unittest.main(argv=[sys.argv[0]])
    elif len(sys.argv) == 3 and sys.argv[1] in ("run", "check"):
        path = scratch(sys.argv[2])
        if sys.argv[1] == "run":
            run(path)
        check(path)
    else:
        sys.exit("test | run NEW_DIRECTORY | check SAVED_DIRECTORY")
