"""Session 99: Panako 2.1's `monitor` output on UnmixDB's open half, scored
as registered in `docs/brief-99.md` ("The counting", after experiment 0401).

usage: python3 -I scripts/analysis/panako_unmixdb.py COMMAND TRUTH ...

TRUTH is session 97's `truth.tsv` (columns in `work/s97/lists/README.txt`).
A RUN is `OUT:LOGS`: a folder holding one `monitor` output per mix, named
after the mix (`<mix stem>.out`, Panako's standard output), and a folder
holding each call's log (`<mix stem>.log`, Panako's standard error with
the exit line of `work/s99/scripts/run.sh`). A run is scored only when
every mix's log ends `exit 0` and its output holds exactly the windows
Panako queries in a file of that length (the duration its log reports).
Commands:

  tables TRUTH LABEL=RUN... [--json OUT]
      the registered tables, in Markdown, for each run at a score of at
      least 13 and at every printed answer; OUT gets the same numbers as
      JSON
  compare TRUTH SAMPLE LABEL=RUN LABEL=RUN...
      the variation between runs on the mixes listed in SAMPLE (one mix
      path per line): each later run against the first

Panako's result lines (its README) are `;`-separated: index, total, query
path, query start and stop, match path, match id, match start and stop,
match score, time factor, frequency factor, share of seconds with a
match. A `monitor` line's query path is the mix's path followed by
`-<window start>_<window stop>`; its query times are seconds within that
window and its match times are seconds in the reference. A window
without a match prints `null` and a score of -1. Reads nothing but
Panako's outputs and logs and the truth, and refuses any path of the
kept sets.
"""

import json
import re
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

THRESHOLD = 13
EVERY_ANSWER = 1
LADDER_REACH = 0.08
# 0401's test of a whole play (`unmixdb_tables.py`).
CLIPPED_TOLERANCE_SECONDS = 0.5
# Panako's documented time and frequency factor bounds (0.8-1.2).
FACTOR_RANGE = (0.8, 1.2)
MONITOR_STEP = 5.0
MONITOR_WINDOW = 10.0
SLACK = 1e-6
KEPT_SETS = re.compile(r"set(123|230|275)")
WINDOW = re.compile(r"^(.*)-(\d+(?:\.\d+)?)_(\d+(?:\.\d+)?)$")
DURATION = re.compile(r"to find duration of (\d+(?:\.\d+)?)")
VARIANTS = [f"{t}-{e}" for t in ("none", "resample", "stretch")
            for e in ("none", "bass", "compressor", "distortion")]


def refuse_kept(path):
    if KEPT_SETS.search(str(path)):
        raise SystemExit(f"refused: {path} belongs to a kept set (brief 97, D1)")
    return path


def opened(path):
    """A path checked, as given and resolved, before it is read."""
    refuse_kept(path)
    refuse_kept(Path(path).resolve())
    return Path(path)


def read_truth(path):
    lines = opened(path).read_text().splitlines()
    header = lines[0].split("\t")
    plays = []
    for line in lines[1:]:
        row = dict(zip(header, line.split("\t")))
        refuse_kept(row["mix"])
        refuse_kept(row["reference"])
        end, labelled_end = float(row["end_seconds"]), float(row["labelled_end_seconds"])
        start = float(row["start_seconds"])
        plays.append({
            "mix": row["mix"],
            "set": re.search(r"set(\d{3})mix", Path(row["mix"]).name).group(1),
            "position": int(row["position"]),
            "reference": row["reference"],
            "start": start,
            "end": end,
            "seconds": end - start,
            "speed": float(row["speed"]),
            "reference_start": float(row["reference_start_seconds"]),
            "timescale": row["timescale"],
            "effect": row["effect"],
            "whole": labelled_end - end <= CLIPPED_TOLERANCE_SECONDS,
        })
    return plays


def read_output(path, mix):
    """A mix's windows, every result row as printed, and the rows that
    name a reference."""
    windows, rows, lines = set(), [], []
    for raw in opened(path).read_text().splitlines():
        fields = [field.strip() for field in raw.split(";")]
        if len(fields) < 13 or not fields[0].isdigit():
            continue
        if raw.strip() in rows:
            raise SystemExit(f"{path}: a result row printed twice: {raw}")
        rows.append(raw.strip())
        window = WINDOW.match(fields[2])
        if not window or window.group(1) != mix:
            raise SystemExit(f"{path}: a query path that is not a window of {mix}: {fields[2]}")
        window_start, window_stop = float(window.group(2)), float(window.group(3))
        windows.add((window_start, window_stop))
        match = refuse_kept(";".join(fields[5:-7]))
        score = int(float(fields[-4]))
        if match in ("", "null") or score < 1:
            continue
        query_start, query_stop = float(fields[3]), float(fields[4])
        match_start, match_stop = float(fields[-6]), float(fields[-5])
        if not 0 <= query_start < query_stop <= window_stop - window_start + SLACK or match_stop <= match_start:
            raise SystemExit(f"{path}: a matched span that is empty or outside its window: {raw}")
        lines.append({
            "reference": match,
            "mix_start": window_start + query_start,
            "mix_end": window_start + query_stop,
            "query_seconds": query_stop - query_start,
            "match_start": match_start,
            "match_stop": match_stop,
            "score": score,
            "time_factor": float(fields[-3].rstrip("%").strip()),
            "frequency_factor": float(fields[-2].rstrip("%").strip()),
        })
    return sorted(windows), rows, lines


def read_log(path):
    """Whether the call ended with exit 0, and the duration Panako read."""
    text = opened(path).read_text()
    last = text.rstrip().splitlines()[-1] if text.strip() else ""
    duration = DURATION.search(text)
    return last.startswith("exit 0 "), float(duration.group(1)) if duration else None


def expected_windows(duration):
    """Windows of 10 s every 5 s from 0, each wholly inside the file, as
    `monitor` printed them in the self-check (brief 99, D3)."""
    windows, start = [], 0.0
    while start + MONITOR_WINDOW <= duration + SLACK:
        windows.append((start, start + MONITOR_WINDOW))
        start += MONITOR_STEP
    return windows


def same_windows(windows, expected):
    return len(windows) == len(expected) and all(
        abs(a - c) < SLACK and abs(b - d) < SLACK for (a, b), (c, d) in zip(windows, expected))


def overlaps(line, play):
    return line["mix_start"] < play["end"] and play["start"] < line["mix_end"]


def speed_of(line):
    """Reference seconds per mix second over the matched spans (0130's A1)."""
    return (line["match_stop"] - line["match_start"]) / line["query_seconds"] if line["query_seconds"] > 0 else None


def load_run(truth, run):
    """Each mix's printed rows and matched lines; refuses a run in which a
    mix's call failed or its windows are not all there."""
    out, _, logs = run.partition(":")
    if not logs:
        raise SystemExit(f"expected OUT:LOGS, got {run}")
    mixes = sorted({play["mix"] for play in truth})
    outputs, incomplete = {}, []
    for mix in mixes:
        stem = Path(mix).stem
        output, log = opened(Path(out) / f"{stem}.out"), opened(Path(logs) / f"{stem}.log")
        if not output.exists() or not log.exists():
            incomplete.append(f"{stem}: no output or log")
            continue
        exited, duration = read_log(log)
        windows, rows, lines = read_output(output, mix)
        if not exited or duration is None or not same_windows(windows, expected_windows(duration)):
            incomplete.append(f"{stem}: exit {'0' if exited else 'not 0'}, duration {duration}, "
                              f"{len(windows)} windows")
            continue
        outputs[mix] = {"rows": sorted(rows), "lines": lines}
    if incomplete:
        raise SystemExit(f"{run}: incomplete mixes, not scored:\n" + "\n".join(incomplete))
    return outputs


def score(truth, outputs, threshold):
    by_mix = defaultdict(list)
    for play in truth:
        by_mix[play["mix"]].append(play)
    plays, wrong = [], []
    for mix, mix_plays in by_mix.items():
        lines = outputs[mix]["lines"]
        kept = [line for line in lines if line["score"] >= threshold]
        for line in kept:
            if not any(p["reference"] == line["reference"] and overlaps(line, p) for p in mix_plays):
                wrong.append({"mix": Path(mix).name, "reference": line["reference"],
                              "score": line["score"], "mix_start": round(line["mix_start"], 3)})
        for play in mix_plays:
            matching = [line for line in kept if line["reference"] == play["reference"] and overlaps(line, play)]
            printed = [line for line in lines if line["reference"] == play["reference"] and overlaps(line, play)]
            result = {**play, "found": bool(matching),
                      "evidence": "found" if matching else "weak" if printed else "nothing"}
            if matching:
                best = min(matching, key=lambda line: (-line["score"], line["mix_start"]))
                heard = play["reference_start"] + (best["mix_start"] - play["start"]) * play["speed"]
                speed = speed_of(best)
                result.update({
                    "best_score": best["score"],
                    "speed_error": speed / play["speed"] - 1 if speed is not None else None,
                    "time_factor": best["time_factor"],
                    "frequency_factor": best["frequency_factor"],
                    "position_error": best["match_start"] - heard,
                })
            plays.append(result)
    return {"plays": plays, "wrong": wrong, "threshold": threshold}


def variant(play):
    return f"{play['timescale']}-{play['effect']}"


def length_bin(play):
    return "under 30 s" if play["seconds"] < 30 else "30-45 s" if play["seconds"] < 45 else "45 s or more"


def speed_bin(play):
    """0401's bins (`unmixdb_tables.speed_bin`), past 8% split at Panako's
    factor range, both bounds inclusive."""
    off = abs(play["speed"] - 1)
    if off == 0:
        return "native (1.0)"
    if off <= LADDER_REACH:
        return "within 8%"
    low, high = FACTOR_RANGE
    return "past 8%, within 0.8-1.2" if low <= play["speed"] <= high else "past 8%, outside 0.8-1.2"


def counts(plays, key):
    found, total = Counter(), Counter()
    for play in plays:
        total[key(play)] += 1
        found[key(play)] += play["found"]
    return {k: [found[k], total[k]] for k in total}


def spread(values):
    values = sorted(values)
    if not values:
        return None
    absolute = sorted(abs(v) for v in values)
    return {"count": len(values), "median": statistics.median(values),
            "p95_abs": absolute[int(0.95 * (len(absolute) - 1))],
            "max_abs": absolute[-1]}


def summarise(result):
    whole = [p for p in result["plays"] if p["whole"]]
    clipped = [p for p in result["plays"] if not p["whole"]]
    found = [p for p in whole if p["found"]]
    speed_errors = [p["speed_error"] for p in found if p["speed_error"] is not None]
    by_timescale = {}
    for timescale in ("none", "resample", "stretch"):
        mine = [p for p in found if p["timescale"] == timescale]
        by_timescale[timescale] = {
            "speed_error": spread([p["speed_error"] for p in mine if p["speed_error"] is not None]),
            "time_factor_median": statistics.median([p["time_factor"] for p in mine]) if mine else None,
            "frequency_factor_median": statistics.median([p["frequency_factor"] for p in mine]) if mine else None,
        }
    misses = defaultdict(Counter)
    for play in whole:
        if not play["found"]:
            misses[variant(play)][play["evidence"]] += 1
            misses[f"{play['timescale']}, {speed_bin(play)}"][play["evidence"]] += 1
    return {
        "threshold": result["threshold"],
        "whole_plays": len(whole),
        "whole_found": len(found),
        "whole_references": len({p["reference"] for p in whole}),
        "found_references": len({p["reference"] for p in found}),
        "clipped_plays": len(clipped),
        "clipped_found": sum(p["found"] for p in clipped),
        "wrong_detections": len(result["wrong"]),
        "wrong_mixes": len({w["mix"] for w in result["wrong"]}),
        "wrong_references": len({w["reference"] for w in result["wrong"]}),
        "wrong_max_score": max((w["score"] for w in result["wrong"]), default=None),
        "wrong": result["wrong"],
        "by_variant": counts(whole, variant),
        "by_set": counts(whole, lambda p: p["set"]),
        "by_position": counts(whole, lambda p: str(p["position"])),
        "by_length": counts(whole, length_bin),
        "by_speed": counts(whole, speed_bin),
        "by_timescale_and_speed": counts(whole, lambda p: f"{p['timescale']}, {speed_bin(p)}"),
        "by_effect_without_native": counts([p for p in whole if p["speed"] != 1], lambda p: p["effect"]),
        "speed_error": spread(speed_errors),
        "speed_error_over_1_percent": sum(1 for e in speed_errors if abs(e) > 0.01),
        "by_timescale": by_timescale,
        "position_error": spread([p["position_error"] for p in found]),
        "position_error_over_2_s": sum(1 for p in found if abs(p["position_error"]) > 2),
        "misses": {k: dict(v) for k, v in misses.items()},
    }


def cell(pair):
    return f"{pair[0]} of {pair[1]}"


def markdown(summaries):
    """Each run's summaries at both thresholds, side by side."""
    labels = list(summaries)
    out = []

    def table(title, key, order=None):
        keys = order or sorted({k for s in summaries.values() for k in s[key]})
        out.append(f"\n{title}\n")
        out.append("| | " + " | ".join(labels) + " |")
        out.append("|---|" + "--:|" * len(labels))
        for k in keys:
            out.append(f"| {k} | " + " | ".join(cell(summaries[l][key][k]) if k in summaries[l][key] else ""
                                                 for l in labels) + " |")

    table("Whole plays found, by variant", "by_variant", VARIANTS)
    out.append("| **all** | " + " | ".join(f"**{s['whole_found']} of {s['whole_plays']}**"
                                            for s in summaries.values()) + " |")
    for title, key in (("By set", "by_set"), ("By position", "by_position"), ("By audible length", "by_length"),
                       ("By the truth's speed", "by_speed"),
                       ("By timescale and speed", "by_timescale_and_speed"),
                       ("By effect, plays not at native speed", "by_effect_without_native")):
        table(title, key)
    out.append("\nTotals\n")
    out.append("| | " + " | ".join(labels) + " |")
    out.append("|---|" + "--:|" * len(labels))
    for name in ("whole_plays", "whole_found", "whole_references", "found_references", "clipped_plays",
                 "clipped_found", "wrong_detections", "wrong_mixes", "wrong_references", "wrong_max_score",
                 "speed_error_over_1_percent", "position_error_over_2_s"):
        out.append(f"| {name} | " + " | ".join(str(s[name]) for s in summaries.values()) + " |")
    out.append("\nSpeed error (speed over the truth's, minus 1) and position error (s) of the plays found\n")
    for label, s in summaries.items():
        out.append(f"- {label}: speed {fmt(s['speed_error'])}; position {fmt(s['position_error'])}")
        for timescale, t in s["by_timescale"].items():
            out.append(f"  - {timescale}: speed {fmt(t['speed_error'])}; time factor median "
                       f"{t['time_factor_median']}, frequency factor median {t['frequency_factor_median']}")
    out.append("\nMissed whole plays by evidence (weak: the right reference printed below the threshold)\n")
    keys = sorted({k for s in summaries.values() for k in s["misses"]},
                  key=lambda k: (VARIANTS.index(k) if k in VARIANTS else len(VARIANTS), k))
    out.append("| | " + " | ".join(labels) + " |")
    out.append("|---|" + "--:|" * len(labels))
    for k in keys:
        out.append(f"| {k} | " + " | ".join(
            "weak {weak}, nothing {nothing}".format(weak=s["misses"].get(k, {}).get("weak", 0),
                                                     nothing=s["misses"].get(k, {}).get("nothing", 0))
            for s in summaries.values()) + " |")
    return "\n".join(out) + "\n"


def fmt(spread_):
    if not spread_:
        return "none"
    return (f"n {spread_['count']}, median {spread_['median']:.5f}, p95 |x| {spread_['p95_abs']:.5f}, "
            f"max |x| {spread_['max_abs']:.5f}")


def runs(arguments):
    pairs = []
    for argument in arguments:
        label, _, run = argument.partition("=")
        if not run:
            raise SystemExit(f"expected LABEL=RUN, got {argument}")
        pairs.append((label, run))
    return pairs


def tables(truth_path, arguments, json_out=None):
    truth = read_truth(truth_path)
    summaries = {}
    for label, run in runs(arguments):
        outputs = load_run(truth, run)
        for threshold, name in ((THRESHOLD, "at 13"), (EVERY_ANSWER, "every answer")):
            summaries[f"{label} {name}"] = summarise(score(truth, outputs, threshold))
    if json_out:
        Path(json_out).write_text(json.dumps(summaries, indent=1) + "\n")
    return markdown(summaries)


def compare(truth_path, sample_path, arguments):
    """Each later run against the first, on the sample's mixes only."""
    sample = {refuse_kept(line.strip()) for line in opened(sample_path).read_text().splitlines() if line.strip()}
    truth = [p for p in read_truth(truth_path) if p["mix"] in sample]
    if len({p["mix"] for p in truth}) != len(sample):
        raise SystemExit("the sample names mixes the truth does not hold")
    pairs = runs(arguments)
    outputs = {label: load_run(truth, run) for label, run in pairs}
    results = {label: score(truth, outputs[label], THRESHOLD) for label, _ in pairs}
    first = pairs[0][0]

    def found(label):
        return {(p["mix"], p["position"]) for p in results[label]["plays"] if p["whole"] and p["found"]}

    report = {"sample_mixes": len(sample), "whole_plays": sum(1 for p in truth if p["whole"]), "runs": {}}
    for label, _ in pairs:
        report["runs"][label] = {
            "whole_found": len(found(label)),
            "wrong_detections": len(results[label]["wrong"]),
            "wrong_mixes": len({w["mix"] for w in results[label]["wrong"]}),
        }
        if label != first:
            report["runs"][label].update({
                "found_only_here": len(found(label) - found(first)),
                "found_only_in_" + first: len(found(first) - found(label)),
                "mixes_with_other_rows": sum(1 for mix in sample
                                             if outputs[label][mix]["rows"] != outputs[first][mix]["rows"]),
            })
    return report


def main():
    arguments = sys.argv[1:]
    json_out = None
    if "--json" in arguments:
        at = arguments.index("--json")
        json_out = arguments[at + 1]
        del arguments[at:at + 2]
    if len(arguments) < 3:
        raise SystemExit(__doc__)
    command, truth, *rest = arguments
    if command == "tables":
        print(tables(truth, rest, json_out), end="")
    elif command == "compare":
        print(json.dumps(compare(truth, rest[0], rest[1:]), indent=1))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
