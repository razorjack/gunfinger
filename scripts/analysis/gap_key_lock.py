"""Session 144: key lock over the gaps of the turntable ladder (`identify --playback gaps`)
against both ladders, scored as registered in experiment 0860.

gap_key_lock.py mixes REF=mixes.json ARM=mixes.json ...
    Generated key-locked mixes (`gunfinger-eval mixes --playing key-locked`). The first arm is
    the reference (B, both ladders): per arm the key-locked and turntable plays found
    confidently (the scorer's level), the plays paired against the reference (lost and gained,
    named), wrong confident answers as distinct (mix, file) pairs and those new against the
    reference, wrong possible answers, and bars K-G1 and K-W of 0860.
gap_key_lock.py robust REF=robust.json ARM=robust.json ...
    `gunfinger-eval robust`: confident queries overall and in the key-lock conditions, wrong
    confident answers, and query by query (paired by condition, speed, number and file) the
    confident answers lost and gained and the queries with more wrong confident answers than
    the reference (new) or with wrong confident answers in both (to be checked by name with
    `--verify --only`).
gap_key_lock.py identify REF=report.json ARM=report.json
    Two `gunfinger identify --format json` reports of one recording and excerpt: the
    reference's confident plays kept, lost and added (matched one to one: a confident play of a
    shared file overlapping in time, the largest overlap first), and the plays below the
    confident tier that differ (whole plays, segments and copies compared).
gap_key_lock.py sweep BASELINE=sweep.json ARM=sweep.json
    Two `sweep` reports of the same queries (C3; added after the registration, which named the
    comparison but `regress` prints only counts): per query the set of confident (file,
    correct) answers, the queries where it differs, the wrong confident answers new against the
    baseline, and the queries whose correct confident answer is lost or gained.
gap_key_lock.py timing LOG ...
    `/usr/bin/time -v` logs named `t-<mix>-<n>-<arm>.log`, each holding one complete block and
    ending with the line `exit 0`: per run user + system CPU, wall time and peak memory; per mix
    and arm the median of its runs (two required); per mix the ratio of the medians, gaps/both.
"""
import json
import re
import statistics
import sys

LEVEL = {"confident": 0, "possible": 1, "weak": 2, "none": 2}


def load(path):
    with open(path) as f:
        return json.load(f)


def arms(args):
    return [(a.split("=", 1)[0], load(a.split("=", 1)[1])) for a in args]


def mix_plays(report):
    """Every play of an indexed file (not held out), by mix and ordinal: key -> (truth, level)."""
    plays = {}
    for mix in report["mixes"]:
        name = mix["mix"]["name"]
        for ordinal, play in enumerate(mix["score"]["plays"]):
            truth = play["truth"]
            if truth["held_out"]:
                continue
            plays[(name, ordinal)] = (truth, LEVEL[play["level"]])
    return plays


def label_of(key, truth):
    return f"{key[0]} #{key[1]} @{truth['start_seconds']:.1f} {truth['asset']}"


def mix_wrong(report):
    confident, possible = set(), 0
    for mix in report["mixes"]:
        name = mix["mix"]["name"]
        for wrong in mix["score"]["wrong_confident"]:
            confident.add((name, wrong["asset"]))
        possible += len(mix["score"]["wrong_possible"])
    return confident, possible


def mixes(args):
    loaded = arms(args)
    ref_label, ref = loaded[0]
    ref_plays = mix_plays(ref)
    ref_wrong, _ = mix_wrong(ref)
    out = {}
    for label, report in loaded:
        if (report["seed"], report["playing"]) != (ref["seed"], ref["playing"]):
            raise SystemExit(f"{label}: another seed or playing than {ref_label}'s")
        plays = mix_plays(report)
        if set(plays) != set(ref_plays) or any(
            plays[k][0] != ref_plays[k][0] for k in ref_plays
        ):
            raise SystemExit(f"{label}: the planned plays differ from {ref_label}'s")
        wrong, wrong_possible = mix_wrong(report)
        row = {}
        for kind, locked in (("key-locked", True), ("turntable", False)):
            keys = [k for k, (t, _) in ref_plays.items() if bool(t.get("key_locked")) == locked]
            row[kind] = {
                "plays": len(keys),
                "confident": sum(1 for k in keys if plays[k][1] == 0),
                "reference confident": sum(1 for k in keys if ref_plays[k][1] == 0),
                "lost against the reference": sorted(
                    label_of(k, ref_plays[k][0])
                    for k in keys
                    if ref_plays[k][1] == 0 and plays[k][1] != 0
                ),
                "gained against the reference": sorted(
                    label_of(k, ref_plays[k][0])
                    for k in keys
                    if plays[k][1] == 0 and ref_plays[k][1] != 0
                ),
            }
        locked = row["key-locked"]
        points_below = 100.0 * (locked["reference confident"] - locked["confident"]) / locked["plays"]
        new_wrong = sorted(wrong - ref_wrong)
        row["wrong confident (mix, file)"] = sorted(wrong)
        row["new wrong confident against the reference"] = new_wrong
        row["wrong possible"] = wrong_possible
        row["K-G1"] = {
            "key-locked points below the reference": round(points_below, 2),
            "turntable plays lost": len(row["turntable"]["lost against the reference"]),
            "holds": points_below <= 5.0 + 1e-9
            and not row["turntable"]["lost against the reference"],
        }
        row["K-W holds"] = not new_wrong
        out[label] = row
    print(json.dumps(out, indent=1, ensure_ascii=False))


def robust(args):
    loaded = arms(args)
    ref_label, ref = loaded[0]

    def by_query(report):
        queries = {}
        for q in report["queries"]:
            key = (q["condition"], q["speed"], q["number"], q["asset"])
            if key in queries:
                raise SystemExit(f"two queries {key}")
            queries[key] = q
        return queries

    ref_queries = by_query(ref)
    out = {}
    for label, report in loaded:
        if report["seed"] != ref["seed"]:
            raise SystemExit(f"{label}: another seed than {ref_label}'s")
        queries = by_query(report)
        if set(queries) != set(ref_queries):
            raise SystemExit(f"{label}: other queries than {ref_label}'s")
        indexed = [k for k, q in queries.items() if not q["held_out"]]
        key_lock = [k for k in indexed if k[0].startswith("key-lock")]
        name = lambda k: f"{k[0]} {k[1]} #{k[2]} {k[3]}"
        out[label] = {
            "queries (indexed)": len(indexed),
            "confident": sum(queries[k]["confident"] for k in indexed),
            "key-lock conditions confident": sum(queries[k]["confident"] for k in key_lock),
            "key-lock conditions queries": len(key_lock),
            "wrong confident": sum(q["wrong_confident"] for q in queries.values()),
            "wrong possible": sum(q["wrong_possible"] for q in queries.values()),
            "confident lost against the reference": sorted(
                name(k) for k in indexed if ref_queries[k]["confident"] and not queries[k]["confident"]
            ),
            "confident gained against the reference": sorted(
                name(k) for k in indexed if queries[k]["confident"] and not ref_queries[k]["confident"]
            ),
            "queries with more wrong confident answers (new)": sorted(
                name(k)
                for k in queries
                if queries[k]["wrong_confident"] > ref_queries[k]["wrong_confident"]
            ),
            "queries with wrong confident answers in both (check by name)": sorted(
                name(k)
                for k in queries
                if queries[k]["wrong_confident"] > 0 and ref_queries[k]["wrong_confident"] > 0
            ),
        }
    print(json.dumps(out, indent=1, ensure_ascii=False))


def files(play):
    return {play["asset"], *play.get("same_audio", [])}


def overlaps(a, b):
    return a["start_seconds"] < b["end_seconds"] and b["start_seconds"] < a["end_seconds"]


def describe(play):
    return (
        f"{play['start_seconds']:.1f}-{play['end_seconds']:.1f} {play['confidence']} "
        f"{play['playback']} {play['speed']:.4f} {play['hits']} hits/{play['windows']}w {play['asset']}"
    )


def matched(ref_plays, other_plays):
    """One-to-one matches of confident plays sharing a file and overlapping in time, the
    largest overlaps first (ties by position): (matched pairs, unmatched ref, unmatched other)."""
    candidates = []
    for i, a in enumerate(ref_plays):
        for j, b in enumerate(other_plays):
            if files(a) & files(b) and overlaps(a, b):
                both = min(a["end_seconds"], b["end_seconds"]) - max(a["start_seconds"], b["start_seconds"])
                candidates.append((-both, i, j))
    candidates.sort()
    used_ref, used_other, pairs = set(), set(), []
    for _, i, j in candidates:
        if i not in used_ref and j not in used_other:
            used_ref.add(i)
            used_other.add(j)
            pairs.append((i, j))
    return (
        pairs,
        [p for i, p in enumerate(ref_plays) if i not in used_ref],
        [p for j, p in enumerate(other_plays) if j not in used_other],
    )


def identify(args):
    (ref_label, ref), (label, other) = arms(args)
    for field in ("path", "source", "start_seconds", "requested_duration_seconds", "duration_seconds"):
        if ref["query"].get(field) != other["query"].get(field):
            raise SystemExit(f"the reports differ in query.{field}: not the same recording and excerpt")

    def confident(report):
        return [p for p in report["plays"] if p["confidence"] == "confident"]

    def key(play):
        return json.dumps({k: v for k, v in play.items() if k != "tags"}, sort_keys=True)

    _, lost, added = matched(confident(ref), confident(other))
    below_ref = {key(p): p for p in ref["plays"] if p["confidence"] != "confident"}
    below = {key(p): p for p in other["plays"] if p["confidence"] != "confident"}
    out = {
        "recording": ref["query"]["path"].rsplit("/", 1)[-1],
        "playback": [ref["query"]["playback"], other["query"]["playback"]],
        f"confident plays of {ref_label}": len(confident(ref)),
        f"confident plays of {label}": len(confident(other)),
        f"{ref_label}'s confident plays lost": [describe(p) for p in lost],
        f"confident plays added against {ref_label}": [describe(p) for p in added],
        f"plays below confident of {ref_label}": len(below_ref),
        f"plays below confident of {label}": len(below),
        f"plays below confident only in {ref_label}": sorted(
            describe(p) for k, p in below_ref.items() if k not in below
        ),
        f"plays below confident only in {label}": sorted(
            describe(p) for k, p in below.items() if k not in below_ref
        ),
        "identical plays": ref["plays"] == other["plays"],
    }
    print(json.dumps(out, indent=1, ensure_ascii=False))


def sweep(args):
    (ref_label, ref), (label, other) = arms(args)
    if len(ref["queries"]) != len(other["queries"]):
        raise SystemExit("the reports hold different numbers of queries")
    out = {"queries": len(ref["queries"]), "confident answers differ": [], "new wrong confident": [],
           "correct lost": 0, "correct gained": 0}
    for a, b in zip(ref["queries"], other["queries"]):
        key = (a["asset"], a["start_seconds"], a["speed_percent"])
        if key != (b["asset"], b["start_seconds"], b["speed_percent"]):
            raise SystemExit(f"the queries differ at {key}")
        ca = {(d["asset"], d["correct"]) for d in a["detections"] if d["confident"]}
        cb = {(d["asset"], d["correct"]) for d in b["detections"] if d["confident"]}
        name = f"{a['asset']} {a['speed_percent']:+.1f}% @{a['start_seconds']:.1f}"
        if ca != cb:
            out["confident answers differ"].append(name)
        out["new wrong confident"] += [f"{name}: {f}" for f, correct in cb - ca if not correct]
        out["correct lost"] += any(c for _, c in ca) and not any(c for _, c in cb)
        out["correct gained"] += any(c for _, c in cb) and not any(c for _, c in ca)
    print(json.dumps(out, indent=1, ensure_ascii=False))


def timing(paths):
    patterns = {
        "user": r"User time \(seconds\): ([0-9.]+)",
        "system": r"System time \(seconds\): ([0-9.]+)",
        "wall": r"Elapsed \(wall clock\) time \(h:mm:ss or m:ss\): ([0-9:.]+)",
        "rss_kib": r"Maximum resident set size \(kbytes\): ([0-9]+)",
    }
    runs = {}
    for path in paths:
        name = re.search(r"t-([a-z0-9]+)-([0-9]+)-(both|gaps)\.log$", path)
        if not name:
            raise SystemExit(f"{path}: not named t-<mix>-<n>-<arm>.log")
        with open(path) as f:
            text = f.read()
        if text.rstrip().splitlines()[-1] != "exit 0":
            raise SystemExit(f"{path}: the run did not end with exit 0")
        found = {}
        for field, pattern in patterns.items():
            values = re.findall(pattern, text)
            if len(values) != 1:
                raise SystemExit(f"{path}: {len(values)} values of {field}, one expected")
            found[field] = values[0]
        wall = 0.0
        for part in found["wall"].split(":"):
            wall = wall * 60 + float(part)
        cpu = float(found["user"]) + float(found["system"])
        rss = int(found["rss_kib"]) / 1024 / 1024
        mix, arm = name.group(1), name.group(3)
        runs.setdefault((mix, arm), []).append((cpu, wall))
        print(f"{path}\tcpu {cpu:.1f}\twall {wall:.1f}\trss_gib {rss:.2f}")
    medians = {}
    for (mix, arm), values in sorted(runs.items()):
        if len(values) != 2:
            raise SystemExit(f"{mix} {arm}: {len(values)} runs, two expected")
        medians[(mix, arm)] = tuple(statistics.median(v[i] for v in values) for i in (0, 1))
        print(f"median {mix} {arm}\tcpu {medians[(mix, arm)][0]:.1f}\twall {medians[(mix, arm)][1]:.1f}")
    for mix in sorted({m for m, _ in medians}):
        both, gaps = medians[(mix, "both")], medians[(mix, "gaps")]
        cpu_ratio, wall_ratio = gaps[0] / both[0], gaps[1] / both[1]
        print(f"ratio {mix} gaps/both\tcpu {cpu_ratio:.4f}\twall {wall_ratio:.4f}\tK-C {'holds' if cpu_ratio <= 0.8 else 'fails'}")


def main():
    command, *args = sys.argv[1:]
    {"mixes": mixes, "robust": robust, "identify": identify, "sweep": sweep, "timing": timing}[command](args)


if __name__ == "__main__":
    main()
