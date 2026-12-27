"""Independent expectations in recording and source seconds."""
import json
import math
from pathlib import Path


def require(condition, message):
    if not condition:
        raise ValueError(message)


# (recording start, recording end, source start, speed, playback)
REPEAT = [(3, 41, 7, 1.032, "turntable"), (93, 131, 7, 1.032, "turntable")]
LOCK = [(46, 88, 8, 1.052, "key-locked")]
COVER = [(46, 88, 0, 1, "turntable")]
SHORT = [(4, 22, 9, 1.032, "turntable")]
LOUD = [(0, 60, 4, 1.02, "turntable")]
QUIET = [(10, 50, 6, 0.98, "turntable")]


def play(item, asset, intervals, grade="confident", *, single=False, shifted=False):
    path = asset + ".wav"
    require(item["asset"] == path and item["confidence"] == grade, f"{asset} identity or grade")
    copies = ["b.wav"] if asset == "a" else []
    require(item["same_audio"] == copies, "copies")
    if copies:
        require(item["tags"]["title"] == "Burst Alpha" and
                item["same_audio_tags"]["b.wav"]["title"] == "Burst Beta", "copy tags")
    segments = item["segments"]
    require(len(segments) == len(intervals), "segment count")
    for segment, (start, end, source, speed, playback) in zip(segments, intervals):
        clocks = [start, end, source, source + (end - start) * speed]
        for field, expected in zip(("start_seconds", "end_seconds", "track_start_seconds",
                                    "track_end_seconds"), clocks):
            require(abs(segment[field] - expected) <= 1, f"{asset} {field}")
        require(abs(segment["speed"] - speed) <= 0.002 and segment["playback"] == playback,
                f"{asset} speed or playback")
        require(segment["confidence"] == grade and segment["hits"] >= 60 and
                segment["windows"] > 0, f"{asset} evidence")
        confident = segment["hits"] >= (200 if single else 240) and segment["windows"] >= 3
        if shifted:
            counts = segment["overlapping"]
            confident |= counts["shifted_hits"] >= 240 and counts["shifted_windows"] >= 3
        require(confident == (grade == "confident"), f"{asset} inconsistent grade")
    strongest = max(segments, key=lambda s: s["hits"])
    for field in ("hits", "windows"):
        require(item[field] == sum(s[field] for s in segments), f"total {field}")
    for field in ("speed", "playback"):
        require(item[field] == strongest[field], f"summary {field}")
    for field in ("start_seconds", "track_start_seconds", "end_seconds", "track_end_seconds"):
        require(item[field] == segments[0 if "start" in field else -1][field], f"summary {field}")


def report(case, row, evidence):
    name = case.name
    require(row["code"] == 0 and row["saved"], f"{name} missing result")
    require(row["replaced"] == (name != "reuse"), f"{name} replacement")
    if name == "reuse":
        require(not row["out"] and "every recording already has a report" in row["err"], "reuse")
    else:
        require(row["out"] == row["saved"], f"{name} stale file")
    data = json.loads(row["saved"])
    root = Path(evidence["root"])
    file = case.audio + ".wav"
    stamp = evidence["inputs"][file]
    duration = dict(mix=128, short=20, blend=60, absent=32)[case.audio]
    require(data["schema_version"] == 3 and data["library"] == str(root / "files") and
            data["query"] == dict(path=str(root / file), start_seconds=case.start,
                                  duration_seconds=duration, requested_duration_seconds=None,
                                  playback=case.mode, source={k: stamp[k] for k in
                                                              ("size", "modified_nanos")}),
            f"{name} query")
    search = data["search"]
    single = name == "single"
    matcher = "single-pass" if single else "fitted-skip-0.01-links"
    rule = f"confident: {200 if single else 240} hits in 3 windows"
    if name == "shift":
        rule += " starting at 0 s or at 5 s"
    require(search["matching"].startswith(f"lines-chains-v3 {matcher} ") and
            search["confidence"] == rule + "; possible: 60 hits; play=max-segment" and
            bool(search.get("key_lock_over_gaps")) == (case.mode == "gaps") and
            bool(search.get("under")) == (name == "mask") and "second_grid" not in search and
            search["profile"] == "peaks-v2 rate=8000 fft=1024 hop=128 bins=5..500 nbhd=12x12 floor=-10"
            and search["hashes"] and search["library_revision"], f"{name} settings")
    require(isinstance(data["gaps"], list) and isinstance(data["gap_repeats"], list),
            f"{name} gaps")
    if case.exclude:
        require("saved index is neither read nor written" in row["err"], f"{name} exclusions")
    if case.mode == "gaps":
        require("join=confident-first" in search["key_lock_over_gaps"], "gap settings")
    return data


def planted(name, data):
    plays = data["plays"]
    if name != "mask":
        require("under" not in data, "unexpected masking")
    if name == "negative":
        require(plays == [], "negative")
    elif name in ("short", "shift"):
        only, = plays
        play(only, "a", SHORT, "possible" if name == "short" else "confident", shifted=name == "shift")
    elif name in ("plain", "mask"):
        require(len(plays) in (1, 2), "blend plays")
        play(plays[0], "loud", LOUD)
        if len(plays) == 2:
            play(plays[1], "quiet", QUIET, "possible")
        if name == "mask":
            partner, = data["under"]
            play(partner, "quiet", QUIET)
            require(partner["under"] == {"play": 1, "asset": "loud.wav"}, "masked parent")
    elif name == "key":
        only, = plays
        play(only, "locked", LOCK)
    else:
        play(plays[0], "a", REPEAT, single=name == "single")
        if name in ("covered", "warm", "reuse", "stale"):
            require(len(plays) == 2, "covered")
            play(plays[1], "cover", COVER)
        elif name == "turn":
            require(len(plays) == 1 and len(data["gaps"]) == 1, "turntable gap")
        elif name == "all":
            require(len(plays) == 3, "full library")
            for asset, expected in (("locked", LOCK), ("cover", COVER)):
                match, = [p for p in plays if p["asset"] == asset + ".wav"]
                play(match, asset, expected)
        else:
            require(len(plays) == 2, f"{name} key-lock recovery")
            play(plays[1], "locked", LOCK, single=name == "single")


def intervals(core, turn, rows):
    covered, opened, line, join = core.splitlines()
    require((covered, opened, join) == ("covered 0", "open 1", "join ok"), "core controls")
    lo, hi, first, last = line.split()
    lo, hi = float(lo), float(hi)
    left, right = turn["plays"][0]["segments"]
    start = turn["query"]["start_seconds"]
    require(abs(lo - (left["end_seconds"] - start - 10)) < 1e-10 and
            abs(hi - (right["start_seconds"] - start + 10)) < 1e-10, "padded interval")
    require([int(first), int(last)] == [math.floor(x * 8000 + 0.5) for x in (lo, hi)],
            "sample interval")
    for name in ("covered", "warm", "stale", "open"):
        count, total = (1, hi - lo) if name == "open" else (0, 0.)
        message = f"searched key lock over {count} stretches, {total:.1f} s of 128.0 s"
        require(message in rows[name]["err"], f"{name} CLI intervals")


def assess(cases, rows, evidence):
    reports = {}
    for case in cases:
        data = report(case, rows[case.name], evidence)
        planted(case.name, data)
        reports[case.name] = data
    require("saved the index to" in rows["covered"]["err"] and
            "loaded the saved index" in rows["warm"]["err"], "cold/warm")
    require(rows["covered"]["saved"] == rows["reuse"]["saved"] == rows["warm"]["saved"],
            "cold/warm reports")
    require("current size and modification time" in rows["stale"]["err"] and
            rows["stale"]["saved"] == rows["warm"]["saved"], "stamp invalidation")
    require("another revision of the library" in rows["open"]["err"], "revision invalidation")
    require("other matching settings" in rows["single"]["err"], "matcher invalidation")
    require("another confidence rule" in rows["shift"]["err"], "rule invalidation")
    require("another setting of --under" in rows["mask"]["err"], "mask invalidation")
    def counts(name):
        return [(s["hits"], s["windows"]) for p in reports[name]["plays"] for s in p["segments"]]

    require(counts("combined") != counts("single"), "single pass evidence")
    require(reports["plain"]["plays"] == reports["mask"]["plays"], "main plays under masking")
    original, shifted = [reports[n]["plays"][0]["segments"][0] for n in ("short", "shift")]
    require(original["windows"] == 2 and shifted["overlapping"]["shifted_windows"] == 3 and
            shifted["overlapping"]["shifted_hits"] >= 240, "shifted rescue")
    for field in original.keys() - {"confidence"}:
        require(original[field] == shifted[field], f"shifted {field}")
    intervals(evidence["core"]["out"], reports["turn"], rows)
