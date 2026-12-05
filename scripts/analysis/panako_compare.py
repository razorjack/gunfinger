"""Session 24b: Panako as an outside benchmark beside Gunfinger, scored as
pre-registered in `docs/brief-24b.md` (step 3) and experiment 0130.
Session 90 (`docs/brief-90.md`): the Linux machine's saved reports, renders
in other forms (`.wav`), a summary per run with its own S*, `misses`, and a
refusal of output files cut short.

usage: python3 -I scripts/analysis/panako_compare.py COMMAND MAIN ...

MAIN is the checkout whose `corpus/` and `work/` hold the audio, the
renders and Gunfinger's saved reports (read only). Commands:

  plan MAIN LIBRARY OUT      the index lists (OUT/index-all.txt,
                             index-seed-N.txt, index-stakka-out.txt;
                             absolute paths) from LIBRARY (one
                             library-relative path per line)
  gunfinger MAIN             Gunfinger's columns from its saved reports
  sweep MAIN SEED RESULTS    Panako's sweep answers (its `query` output)
  summary MAIN SEED RESULTS  the sweep in short: recalled and wrong at the
                             given --min-score, S* (1 + the highest wrong
                             score, 1 when none is wrong), recalled and in
                             position at S*, and the distinct recordings
                             (duplicate clusters) behind the indexed and
                             the recalled queries
  misses MAIN SEED RESULTS LOOSE
                             the indexed queries without a right answer at
                             --min-score in RESULTS, classed by LOOSE (a run
                             of the same queries with the acceptance opened):
                             no answer naming the right file, or its best
                             right answer above the best wrong one, or tied
                             with or below it (session 90, exploratory)
  scan MAIN SET RESULTS      Panako's detections in a development mix
  mixes MAIN RESULTS...      Panako's detections in seed 2026's mixes
                             (one output file per mix, named mix-NN*)
  selfcheck MAIN             the sweep scorer on made-up perfect answers

Panako's result lines (README) are `;`-separated: index, total, query
path, query start and stop, match path, match id, match start and stop,
score, time factor, frequency factor, share of seconds with a match.
The speed is the ratio of the matched spans in the reference and in the
query (0130's amendment A1); the printed time factor is not the speed
and is reported beside. A `monitor` line's query path ends in
`-<window start>_<window stop>`, and its times are within the window. A
sweep render is `NNN-+S.mp3` or `NNN-+S.wav` (the same excerpt in another
form, session 90); the truth is keyed by `NNN-+S`. Every printed result
is a confident answer; `--min-score S`
keeps those with a score of at least S (the stricter acceptance chosen
on seed 2026's sweep). Prints JSON with file names only. Refuses any
path naming the held-out test set.
"""

import json
import re
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import devscore  # noqa: E402

SEEDS = (2026, 2027, 2028, 2029)
# Seeds scored on the Linux machine (session 90): Gunfinger's side reads
# seed 2026's sweep from the baseline, 2027-2029 from the session's scratch
# reports (seed 2029 rendered there).
LINUX_SEEDS = (2026, 2027, 2028, 2029)
SPEEDS = (-8.0, -5.0, -3.0, -1.0, 0.0, 1.0, 3.0, 5.0, 8.0)
START_LIMIT = 3.0
SPEED_LIMIT = 1.0
# Both limits are inclusive; the slack keeps a speed error of exactly one
# point, computed in floating point, inside.
SLACK = 1e-9
RENDER = re.compile(r"^(\d{3})-([+-]\d+)\.(?:mp3|wav)$")
MIX = re.compile(r"(mix-\d{2})")
WINDOW = re.compile(r"-(\d+(?:\.\d+)?)_(\d+(?:\.\d+)?)$")
STAKKA = "stakka-skynet-knowledge"
PANELS = Path(__file__).resolve().parents[2] / "docs" / "panels"


def paths(main):
    main = Path(main)
    return {
        "library": main / "corpus" / "library",
        "corpus": main / "corpus",
        "baseline": main / "work" / "baselines" / "session-78-linux",
        "reports": main / "work" / "reports",
        "scratch_reports": main / "work" / "s90" / "gf" / "reports",
        "mixes": main / "work" / "mixes" / "seed-2026",
    }


def load_json(path):
    return devscore.load_json(path)


def panel(seed):
    return load_json(PANELS / f"sweep-seed-{seed}.json")


def held_out(seed, cluster_of):
    """The seed's held-out files, each extended to its cluster
    (`Plan::for_seed`)."""
    return set().union(*(cluster_of(asset) for asset in panel(seed)["held_out"]))


def speed_of(answer):
    """The ratio of the matched spans in the reference and in the query."""
    query = answer["query_stop"] - answer["query_start"]
    return (answer["match_stop"] - answer["match_start"]) / query if query > 0 else None


def in_mix(answer):
    """Mix times of a `monitor` answer: its window's start added when its
    times lie within the window (a whole-file `query` has no window)."""
    window = WINDOW.search(answer["query"])
    if not window:
        return answer["query_start"], answer["query_stop"]
    start, stop = float(window.group(1)), float(window.group(2))
    if answer["query_stop"] <= stop - start + 1.0:
        return start + answer["query_start"], start + answer["query_stop"]
    return answer["query_start"], answer["query_stop"]


def answers(results, library, min_score=1):
    """Panako's result lines as answers. The query path and the last seven
    fields are fixed; the match path is what lies between. A line without
    a match (no path, or a score below 1) is no answer."""
    found = []
    prefix = str(library).rstrip("/") + "/"
    indices, totals = set(), set()
    with open(results) as file:
        for line in file:
            fields = [field.strip() for field in line.split(";")]
            if len(fields) < 13 or not fields[0].isdigit():
                continue
            indices.add(int(fields[0]))
            totals.add(int(fields[1]))
            match = ";".join(fields[5:-7])
            if match in ("", "null"):
                continue
            try:
                score = int(float(fields[-4]))
            except ValueError:
                continue
            if score < max(min_score, 1):
                continue
            answer = {
                "query": fields[2],
                "query_start": float(fields[3]),
                "query_stop": float(fields[4]),
                "asset": match[len(prefix):] if match.startswith(prefix) else match,
                "match_start": float(fields[-6]),
                "match_stop": float(fields[-5]),
                "score": score,
                "time_factor": float(fields[-3].rstrip("%").strip()),
                "frequency_factor": float(fields[-2].rstrip("%").strip()),
                "seconds_with_match": float(fields[-1].rstrip("%").strip()),
            }
            found.append(answer)
    # Every query prints at least one line, numbered 1..Total; an output
    # cut short (scored before its run ended) lacks some numbers. An output
    # with no result line at all (an index holding no print) is allowed.
    if totals and (len(totals) > 1 or not set(range(1, max(totals) + 1)) <= indices):
        raise SystemExit(f"incomplete output: {results}")
    return found


def sweep_truth(seed):
    draws = panel(seed)["draws"]
    return {
        f"{number:03}-{speed:+.0f}": {**draws[number], "speed_percent": speed}
        for number in range(len(draws))
        for speed in SPEEDS
    }


def in_position(speed_error, start_error):
    return abs(start_error) <= START_LIMIT + SLACK and abs(speed_error) <= SPEED_LIMIT + SLACK


def score_sweep(seed, found, cluster_of):
    """`sweep::speed_row`: recall per speed over the indexed queries, every
    answer outside the query's cluster wrong; speed and start errors of
    each query's strongest right answer, and a stricter recall that counts
    a query only when one of its right answers lies within START_LIMIT s
    and SPEED_LIMIT points; every right answer outside them is listed."""
    truth = sweep_truth(seed)
    by_query = {}
    for answer in found:
        name = Path(answer["query"]).name
        if not RENDER.search(name) or Path(name).stem not in truth:
            raise SystemExit(f"not a render of seed {seed}: {answer['query']}")
        name = Path(name).stem
        by_query.setdefault(name, []).append(answer)
    rows, wrong, other_position = [], [], []
    for speed in SPEEDS:
        recalled = strict = 0
        speed_errors, start_errors = [], []
        queries = [name for name, query in truth.items() if query["speed_percent"] == speed]
        for name in queries:
            query = truth[name]
            ratio = 1 + speed / 100
            own = cluster_of(query["asset"])
            right = []
            for answer in by_query.get(name, []):
                if answer["asset"] in own:
                    right.append(answer)
                else:
                    wrong.append({"query": name, "truth": query["asset"], "held_out": query["held_out"],
                                  "asset": answer["asset"], "score": answer["score"]})
            if query["held_out"] or not right:
                continue
            recalled += 1
            errors = []
            for answer in right:
                estimate = speed_of(answer)
                speed_error = (estimate - ratio) * 100 if estimate is not None else float("inf")
                start_error = answer["match_start"] - (query["start_seconds"] + ratio * answer["query_start"])
                errors.append((answer, speed_error, start_error))
                if not in_position(speed_error, start_error):
                    other_position.append({"query": name, "asset": answer["asset"], "score": answer["score"],
                                           "speed_error_points": speed_error,
                                           "start_error_seconds": start_error,
                                           "time_factor": answer["time_factor"],
                                           "frequency_factor": answer["frequency_factor"]})
            _, speed_error, start_error = max(errors, key=lambda error: error[0]["score"])
            speed_errors.append(abs(speed_error))
            start_errors.append(abs(start_error))
            if any(in_position(points, start) for _, points, start in errors):
                strict += 1
        indexed = sum(1 for name in queries if not truth[name]["held_out"])
        rows.append({
            "speed_percent": speed,
            "indexed": indexed,
            "recalled": recalled,
            "recalled_in_position": strict,
            "wrong": sum(1 for w in wrong if truth[w["query"]]["speed_percent"] == speed),
            "mean_speed_error_points": statistics.fmean(speed_errors) if speed_errors else None,
            "max_speed_error_points": max(speed_errors, default=None),
            "median_start_error_seconds": statistics.median(start_errors) if start_errors else None,
            "max_start_error_seconds": max(start_errors, default=None),
        })
    return {"seed": seed, "per_speed": rows, "wrong": wrong, "other_position": other_position,
            "strictest_wrong_score": max((w["score"] for w in wrong), default=None)}


def summary(seed, found, cluster_of, min_score):
    """The sweep in short, at the requested `min_score` and at the run's
    own S*: 1 + the highest score of a wrong answer among all 720 queries
    and every printed answer (0130's rule), or 1 when no answer is wrong.
    Recordings are duplicate clusters. `found` holds every printed answer."""
    truth = sweep_truth(seed)
    recording = {name: min(cluster_of(query["asset"])) for name, query in truth.items()}
    indexed = [name for name, query in truth.items() if not query["held_out"]]

    def at(threshold):
        kept = [a for a in found if a["score"] >= threshold]
        score = score_sweep(seed, kept, cluster_of)
        right = {Path(Path(a["query"]).name).stem for a in kept
                 if a["asset"] in cluster_of(truth[Path(Path(a["query"]).name).stem]["asset"])}
        return {
            "threshold": threshold,
            "recalled": sum(r["recalled"] for r in score["per_speed"]),
            "recalled_in_position": sum(r["recalled_in_position"] for r in score["per_speed"]),
            "recalled_per_speed": [r["recalled"] for r in score["per_speed"]],
            "wrong": len(score["wrong"]),
            "wrong_from_held_out": sum(1 for w in score["wrong"] if w["held_out"]),
            "recordings_recalled": len({recording[name] for name in indexed if name in right}),
            "wrong_answers": score["wrong"],
            "other_position": score["other_position"],
        }

    every = at(1)
    s_star = (max(w["score"] for w in every["wrong_answers"]) + 1) if every["wrong_answers"] else 1
    return {
        "seed": seed,
        "indexed_queries": len(indexed),
        "recordings_indexed": len({recording[name] for name in indexed}),
        "s_star": s_star,
        "every_answer": every,
        "at_min_score": at(min_score),
        "at_s_star": at(s_star),
    }


def misses(seed, found, loose, cluster_of, min_score):
    truth = sweep_truth(seed)

    def by_query(answers_):
        grouped = {}
        for answer in answers_:
            name = Path(answer["query"]).name
            if not RENDER.search(name) or Path(name).stem not in truth:
                raise SystemExit(f"not a render of seed {seed}: {answer['query']}")
            grouped.setdefault(Path(name).stem, []).append(answer)
        return grouped

    found, loose = by_query(found), by_query(loose)
    classes = {"no_right_answer": [], "right_strongest": [], "right_tied_or_outranked": []}
    scores = {"right_strongest": [], "right_tied_or_outranked": []}
    for name, query in truth.items():
        own = cluster_of(query["asset"])
        if query["held_out"] or any(a["asset"] in own and a["score"] >= min_score for a in found.get(name, [])):
            continue
        right = [a["score"] for a in loose.get(name, []) if a["asset"] in own]
        other = [a["score"] for a in loose.get(name, []) if a["asset"] not in own]
        if not right:
            classes["no_right_answer"].append(name)
            continue
        kind = "right_strongest" if max(right) > max(other, default=0) else "right_tied_or_outranked"
        classes[kind].append(name)
        scores[kind].append(max(right))
    missed = [name for names in classes.values() for name in names]
    return {
        "seed": seed,
        "min_score": min_score,
        "missed": len(missed),
        "missed_per_speed": [sum(1 for name in missed if truth[name]["speed_percent"] == speed) for speed in SPEEDS],
        "counts": {key: len(names) for key, names in classes.items()},
        "no_answer_at_all_in_loose": sum(1 for name in missed if not loose.get(name)),
        "right_scores": {kind: {"median": statistics.median(values) if values else None,
                                "at_least_min_score": sum(1 for value in values if value >= min_score),
                                "max": max(values, default=None)}
                         for kind, values in scores.items()},
        "queries": classes,
    }


def boundaries(tracks, report, cluster_of, only=None):
    """Per identified track, the earliest start of its credited confident
    detections minus the manifest's start."""
    slots = devscore.slots(tracks, report["duration_seconds"], cluster_of)
    result = []
    for slot in slots:
        position = slot["track"]["position"]
        if only is not None and position not in only:
            continue
        credited = [d["start_seconds"] for d in report["detections"]
                    if d["confident"] and devscore.covers(slot, d["asset"], d["start_seconds"], d["end_seconds"])]
        if slot["track"]["references"] and credited:
            result.append({"position": position, "error_seconds": min(credited) - slot["track"]["start"]})
    return result


BOUNDARY_TRACKS = {"razorjack-2003-03-29": {4}}
SETS = ("stakka-skynet-knowledge", "razorjack-2003-03-29", "nocny-trans-vertical-2002-08-23")


def score_set(main, name, report, cluster_of):
    tracks = devscore.load_set(name, False, paths(main)["corpus"])
    score = devscore.score_scan(report, tracks, cluster_of)
    return {
        "set": name,
        "referenced": score["referenced"],
        "identified": score["identified"],
        "found": [t["label"] for t in score["tracks"] if t["identified"]],
        "missed": [t["label"] for t in score["tracks"] if t["referenced"] and not t["identified"]],
        "wrong": [{"asset": d["asset"], "start_seconds": d["start_seconds"]}
                  for d in score["wrong_identifications"]],
        "boundaries": boundaries(tracks, report, cluster_of, BOUNDARY_TRACKS.get(name)),
    }


def score_mix(mix, detections, cluster_of):
    """`mixes::score` with every detection confident; the position error of
    each found play's strongest detection (`position_error_seconds`)."""
    plays = mix["plays"]

    def matches(detection, play):
        return (detection["asset"] in cluster_of(play["asset"])
                and detection["start_seconds"] < play["end_seconds"]
                and play["start_seconds"] < detection["end_seconds"])

    found = [any(matches(d, play) for d in detections) for play in plays]
    position_errors = []
    for play in plays:
        matching = [d for d in detections if matches(d, play)]
        if matching:
            best = max(matching, key=lambda d: d["score"])
            heard = play["source_start_seconds"] + (best["start_seconds"] - play["start_seconds"]) * play["speed"]
            position_errors.append(best["track_start_seconds"] - heard)
    return {
        "mix": mix["name"],
        "plays": len(plays),
        "indexed_plays": sum(1 for play in plays if not play["held_out"]),
        "found": sum(found),
        "missed": [play["asset"] for play, hit in zip(plays, found) if not hit and not play["held_out"]],
        "wrong": [d["asset"] for d in detections if not any(matches(d, play) for play in plays)],
        "position_errors_seconds": position_errors,
    }


def gunfinger(main):
    where = paths(main)
    cluster_of = devscore.clusters_of(where["reports"] / "duplicate-clusters.json")
    sweeps = []
    for seed in LINUX_SEEDS:
        folder = where["baseline"] if seed == 2026 else where["scratch_reports"]
        report = load_json(folder / f"sweep-seed-{seed}.json")
        _, wrong = devscore.rescore_queries(report, cluster_of)
        sweeps.append({"seed": seed, "indexed_assets": report["indexed_assets"],
                       "per_speed": report["per_speed"], "wrong": len(wrong)})
    sets = []
    for name in SETS:
        sets.append(score_set(main, name, load_json(where["baseline"] / f"scan-{name}.json"), cluster_of))
    mixes = load_json(where["reports"] / "mixes-seed-2026-rescored.json")
    mix_rows = []
    for result in mixes["mixes"]:
        plays = result["score"]["plays"]
        mix_rows.append({
            "mix": result["mix"]["name"],
            "plays": len(plays),
            "indexed_plays": sum(1 for play in plays if not play["truth"]["held_out"]),
            "found": sum(1 for play in plays if play["level"] == "confident"),
            "wrong": len(result["score"]["wrong_confident"]),
        })
    return {"sweeps": sweeps, "sets": sets, "mixes": mix_rows}


def plan(main, library_list, out):
    where = paths(main)
    cluster_of = devscore.clusters_of(where["reports"] / "duplicate-clusters.json")
    library = Path(library_list).read_text().splitlines()
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    counts = {}
    (out / "index-all.txt").write_text("".join(f"{where['library'] / path}\n" for path in library))
    stakka = devscore.load_set(STAKKA, False, where["corpus"])
    stakka_out = set().union(*(cluster_of(reference) for track in stakka for reference in track["references"]))
    kept = [path for path in library if path not in stakka_out]
    (out / "index-stakka-out.txt").write_text("".join(f"{where['library'] / path}\n" for path in kept))
    counts["stakka-out"] = len(kept)
    for seed in SEEDS:
        left_out = held_out(seed, cluster_of)
        indexed = [path for path in library if path not in left_out]
        (out / f"index-seed-{seed}.txt").write_text(
            "".join(f"{where['library'] / path}\n" for path in indexed))
        counts[seed] = len(indexed)
    return {"library": len(library), "indexed_per_seed": counts}


def selfcheck(main):
    """Made-up answers: perfect ones must give full recall in position and
    no wrong answer; a stronger right answer elsewhere in the track must
    not cost the stricter recall; another file's answer counts as wrong;
    a monitor answer moves by its window's start."""
    where = paths(main)
    cluster_of = devscore.clusters_of(where["reports"] / "duplicate-clusters.json")
    truth = sweep_truth(2026)
    found = []
    for name, query in truth.items():
        if query["held_out"]:
            continue
        ratio = 1 + query["speed_percent"] / 100
        start = query["start_seconds"] + ratio
        found.append({"query": f"/x/{name}.mp3", "query_start": 1.0, "query_stop": 29.0,
                      "asset": query["asset"], "match_start": start, "match_stop": start + 28 * ratio,
                      "score": 50, "time_factor": 1 / (2 - ratio),
                      "frequency_factor": ratio, "seconds_with_match": 1.0})
    found.append({**found[0], "match_start": found[0]["match_start"] + 50,
                  "match_stop": found[0]["match_stop"] + 50, "score": 80})
    stranger = next(q for q in truth.values() if q["asset"] not in cluster_of(found[0]["asset"]))
    found.append({**found[0], "asset": stranger["asset"], "score": 7})
    score = score_sweep(2026, found, cluster_of)
    assert all(row["recalled_in_position"] == row["indexed"] == 60 for row in score["per_speed"]), score
    assert len(score["other_position"]) == 1, score["other_position"]
    assert all(row["max_speed_error_points"] < 1e-9 for row in score["per_speed"][1:]), score["per_speed"]
    assert len(score["wrong"]) == 1 and score["strictest_wrong_score"] == 7, score["wrong"]
    short = summary(2026, found, cluster_of, 13)
    assert short["s_star"] == 8 and short["at_s_star"]["wrong"] == 0, short
    assert short["at_s_star"]["recalled"] == short["indexed_queries"] == 540, short
    assert short["every_answer"]["wrong"] == 1 and short["at_min_score"]["threshold"] == 13, short
    edge = {**found[0], "query_start": 0.0, "query_stop": 30.0}
    edge_truth = truth[Path(edge["query"]).stem]
    edge_ratio = 1 + edge_truth["speed_percent"] / 100
    edge["match_start"] = edge_truth["start_seconds"]
    edge["match_stop"] = edge["match_start"] + 30.0 * (edge_ratio + 0.01)
    assert score_sweep(2026, [edge], cluster_of)["other_position"] == []
    wav = [{**answer, "query": answer["query"][:-4] + ".wav"} for answer in found[:3]]
    assert sum(r["recalled"] for r in score_sweep(2026, wav, cluster_of)["per_speed"]) == 3
    window = {"query": "/x/mix-00.mp3-20.0_30.0", "query_start": 1.0, "query_stop": 9.0}
    assert in_mix(window) == (21.0, 29.0)
    assert in_mix({**window, "query": "/x/mix-00.mp3"}) == (1.0, 9.0)
    return {"selfcheck": "passed"}


def main():
    arguments = sys.argv[1:]
    min_score = 1
    if "--min-score" in arguments:
        at = arguments.index("--min-score")
        min_score = int(arguments[at + 1])
        del arguments[at:at + 2]
    command, main_checkout, *rest = arguments
    where = paths(main_checkout)
    cluster_of = devscore.clusters_of(where["reports"] / "duplicate-clusters.json")
    if command == "plan":
        result = plan(main_checkout, *rest)
    elif command == "gunfinger":
        result = gunfinger(main_checkout)
    elif command == "sweep":
        seed, results = int(rest[0]), rest[1]
        result = score_sweep(seed, answers(results, where["library"], min_score), cluster_of)
    elif command == "summary":
        seed, results = int(rest[0]), rest[1]
        result = summary(seed, answers(results, where["library"]), cluster_of, min_score)
        for part in ("every_answer", "at_min_score", "at_s_star"):
            result[part]["other_position"] = len(result[part]["other_position"])
    elif command == "misses":
        seed, results, loose = int(rest[0]), rest[1], rest[2]
        result = misses(seed, answers(results, where["library"]), answers(loose, where["library"]),
                        cluster_of, min_score)
    elif command == "scan":
        name, results = rest
        devscore.refuse_test_set(name)
        report = load_json(where["reports"] / f"scan-{name}.json")
        detections = [{"asset": a["asset"], "start_seconds": in_mix(a)[0], "end_seconds": in_mix(a)[1],
                       "confident": True, "hits": a["score"]}
                      for a in answers(results, where["library"], min_score)]
        made = {"duration_seconds": report["duration_seconds"], "detections": detections, "plays": []}
        result = score_set(main_checkout, name, made, cluster_of)
    elif command == "mixes":
        result = []
        for results in rest:
            name = MIX.search(Path(results).name).group(1)
            mix = load_json(where["mixes"] / f"{name}.truth.json")
            detections = [{"asset": a["asset"], "start_seconds": in_mix(a)[0], "end_seconds": in_mix(a)[1],
                           "track_start_seconds": a["match_start"], "score": a["score"]}
                          for a in answers(results, where["library"], min_score)]
            result.append(score_mix(mix, detections, cluster_of))
    elif command == "selfcheck":
        result = selfcheck(main_checkout)
    else:
        raise SystemExit(__doc__)
    json.dump(result, sys.stdout, indent=1)
    print()


if __name__ == "__main__":
    main()
