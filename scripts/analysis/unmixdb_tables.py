#!/usr/bin/env python3
"""The tables of brief 97's registration from `external-mixes` reports.

Usage: unmixdb_tables.py TRUTH NAME=REPORT [NAME=REPORT ...]

TRUTH is the `truth.json` that `unmixdb_truth.py` wrote; each REPORT an
`external-mixes-*.json` of one system, searched with that truth or a part
of it (`truth-stretch.json`), and NAME the system's label with its
confident rule's hits after a colon (such as `ladder:200`), which the
count of plays lost to the window condition needs. A detection of the
ladder's second pass is held to that pass's 240 hits instead. Each cell
counts the plays its system searched.

The unit is a play. A play is whole when the mix's audio holds its whole
audible span by the labels (`labelled_end_seconds` within 0.5 s of
`end_seconds`); the headline counts whole plays, and clipped plays are
counted apart. A play is found when a confident detection of its file
overlaps its span (`mixes::score`, every file its own cluster: D2). A
wrong entry is a confident detection that matches no play of its mix,
in any mix. Run it with `python3 -I`.
"""

import json
import statistics
import sys
from collections import Counter, defaultdict

TIMESCALES = ["none", "resample", "stretch"]
EFFECTS = ["none", "bass", "compressor", "distortion"]
CLIPPED_TOLERANCE_SECONDS = 0.5
# Both engines search the ladder's speeds, 0.92 to 1.08 (`speed::ladder`).
LADDER_REACH = 0.08
# `confidence::FITTED_RULE`'s hits, for detections of the second pass.
FITTED_RULE_HITS = 240


def main(argv):
    if len(argv) < 3:
        sys.exit(__doc__)
    truth = load_truth(argv[1])
    systems = []
    for argument in argv[2:]:
        name, path = argument.split("=", 1)
        label, hits = name.split(":")
        with open(path) as file:
            systems.append((label, int(hits), plays_of(json.load(file), truth)))
    for title, key in [("timescale and effect", variant),
                       ("timescale and speed", lambda p: f"{p['timescale']}, {speed_bin(p)}"),
                       ("set", lambda p: p["set"]),
                       ("position in the playlist", lambda p: str(p["position"])),
                       ("audible length", length_bin), ("speed against native", speed_bin)]:
        print_table(title, key, systems)
    print_wrong(systems)
    print_speeds(systems)
    print_misses(systems)
    print_clipped(systems)


def load_truth(path):
    """Each play's facts by (mix name, position)."""
    with open(path) as file:
        mixes = json.load(file)["mixes"]
    truth = {}
    for given in mixes:
        name = given["mix"]["name"]
        _, timescale, effect, _ = name.split("-")
        for position, play in enumerate(given["mix"]["plays"], 1):
            truth[(name, position)] = {
                "set": name[3:6], "timescale": timescale, "effect": effect, "position": position,
                "asset": play["asset"], "speed": play["speed"],
                "seconds": play["end_seconds"] - play["start_seconds"],
                "whole": play["labelled_end_seconds"] - play["end_seconds"] <= CLIPPED_TOLERANCE_SECONDS,
            }
    return truth


def plays_of(report, truth):
    """The report's plays joined with the truth, and its wrong entries."""
    plays, wrong, seen = [], [], set()
    for mix in report["mixes"]:
        name = mix["mix"]["name"]
        for position, scored in enumerate(mix["score"]["plays"], 1):
            if (name, position) not in truth or (name, position) in seen:
                sys.exit(f"{name}: play {position} is not in the truth, or twice in the report")
            seen.add((name, position))
            facts = truth[(name, position)]
            if scored["truth"]["asset"] != facts["asset"]:
                sys.exit(f"{name}: play {position} is of another file in the report than in the truth")
            matching = [d for d in mix["detections"] if d["asset"] == facts["asset"]
                        and d["start_seconds"] < scored["truth"]["end_seconds"]
                        and scored["truth"]["start_seconds"] < d["end_seconds"]]
            plays.append({**facts, "level": scored["level"], "best": scored["best"],
                          "position_error": scored["position_error_seconds"], "matching": matching})
        wrong += [(name, d) for d in mix["score"]["wrong_confident"]]
    mixes = {name for name, _ in seen}
    if seen != {key for key in truth if key[0] in mixes}:
        sys.exit("the report scores a mix without all of its plays")
    return {"plays": plays, "wrong": wrong}


def variant(play):
    return f"{play['timescale']}-{play['effect']}"


def length_bin(play):
    seconds = play["seconds"]
    return "under 30 s" if seconds < 30 else "30-45 s" if seconds < 45 else "45 s or more"


def speed_bin(play):
    off = abs(play["speed"] - 1)
    if off == 0:
        return "native (1.0)"
    return "within 8%" if off <= LADDER_REACH else "past 8%"


def print_table(title, key, systems):
    keys = sorted({key(p) for _, _, data in systems for p in data["plays"] if p["whole"]}, key=order)
    print(f"\nWhole plays found confidently, by {title} (found of plays searched; possible in brackets)\n")
    print("| " + title + " | " + " | ".join(label for label, _, _ in systems) + " |")
    print("|---|" + "--:|" * len(systems))
    for value in keys + ["all"]:
        row = []
        for _, _, data in systems:
            group = [p for p in data["plays"] if p["whole"] and (value == "all" or key(p) == value)]
            found = sum(p["level"] == "confident" for p in group)
            possible = sum(p["level"] == "possible" for p in group)
            row.append(f"{found} of {len(group)} ({possible})" if group else "not searched")
        print(f"| {value} | " + " | ".join(row) + " |")


def order(value):
    """Variants and timescales in the dataset's order, other keys as text."""
    parts = value.replace(", ", "-", 1).split("-", 1)
    if len(parts) == 2 and parts[0] in TIMESCALES:
        rest = EFFECTS.index(parts[1]) if parts[1] in EFFECTS else parts[1]
        return (TIMESCALES.index(parts[0]), str(rest))
    return (99, value)


def print_wrong(systems):
    print("\nWrong entries (confident detections matching no play of their mix, every mix)\n")
    for label, _, data in systems:
        files = Counter(d["asset"] for _, d in data["wrong"])
        mixes = {name for name, _ in data["wrong"]}
        print(f"- {label}: {len(data['wrong'])} in {len(mixes)} mixes, {len(files)} distinct files"
              + (f"; strongest {max(d['hits'] for _, d in data['wrong'])} hits" if data["wrong"] else ""))


def print_speeds(systems):
    print("\nSpeed and position of the best matching detection of each whole play found confidently\n")
    for label, _, data in systems:
        found = [p for p in data["plays"] if p["whole"] and p["level"] == "confident"]
        if not found:
            continue
        signed = [p["best"]["speed"] / p["speed"] - 1 for p in found]
        errors = sorted(abs(e) for e in signed)
        positions = [p["position_error"] for p in found]
        print(f"- {label}, {len(found)} plays: speed error (reported over labelled, minus 1) median "
              f"{statistics.median(signed):+.5f}; absolute: 95th percentile "
              f"{errors[int(0.95 * (len(errors) - 1))]:.5f}, max {errors[-1]:.5f}, over 1%: "
              f"{sum(e > 0.01 for e in errors)}; position error median {statistics.median(positions):+.2f} s, "
              f"absolute over 2 s: {sum(abs(e) > 2 for e in positions)}")


def print_misses(systems):
    print("\nWhole plays not found confidently, by the strongest evidence that matches them\n")
    print("| system | timescale | speed | two windows, enough hits | possible | weak | nothing |")
    print("|---|---|---|--:|--:|--:|--:|")
    for label, rule_hits, data in systems:
        counts = defaultdict(Counter)
        for p in data["plays"]:
            if not p["whole"] or p["level"] == "confident":
                continue
            reach = "past 8%" if abs(p["speed"] - 1) > LADDER_REACH else "within 8%"
            counts[(p["timescale"], reach)][miss_cause(p, rule_hits)] += 1
        for (timescale, reach), causes in sorted(counts.items()):
            print(f"| {label} | {timescale} | {reach} | {causes['windows']} | {causes['possible']} "
                  f"| {causes['weak']} | {causes['nothing']} |")


def miss_cause(play, rule_hits):
    if any(d["windows"] == 2 and d["hits"] >= (FITTED_RULE_HITS if d.get("fitted") else rule_hits)
           for d in play["matching"]):
        return "windows"
    if play["level"] in ("possible", "weak"):
        return play["level"]
    return "nothing"


def print_clipped(systems):
    print("\nClipped plays (the mix's audio ends before the labels' end), apart\n")
    for label, _, data in systems:
        clipped = [p for p in data["plays"] if not p["whole"]]
        found = sum(p["level"] == "confident" for p in clipped)
        print(f"- {label}: {found} of {len(clipped)} found confidently")


if __name__ == "__main__":
    main(sys.argv)
