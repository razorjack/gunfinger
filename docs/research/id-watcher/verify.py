"""Recompute the registered comparisons from the probe's JSON lines."""
from collections import Counter
from itertools import product
import json
import math
import sys

RATE = 8000
SEEDS = (22101, 22151)
ADDED = dict(single="a", covered="a", blend="a", short="a", edges="abcdz", split="abcdz",
             copies="abcdz", version="cz", negative="z")
ADDED.update({"old-loop": "dz", "new-loop": "a"})
CELLS = ("old", "full", "full_gap", "full_pad", "added", "added_gap", "added_pad")
ARMS = CELLS + ("control", "regroup")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def design(case):
    # Mix start, end and source start. Missing keys are never positives.
    if case in ("covered", "blend"):
        return 96, {"m": [(0, 96, 0)], "a": [(20, 76, 8)]}
    if case == "short":
        return 108, {"m": [(0, 36, 0)], "a": [(36, 72, 8)], "n": [(72, 108, 0)]}
    if case == "edges":
        return 144, {"m": [(0, 46, 0)], "a": [(32, 112, 4)], "n": [(98, 144, 0)]}
    if case == "split":
        return 164, {"m": [(60, 104, 0)], "a": [(4, 56, 8), (108, 160, 8)]}
    if case in ("old-loop", "new-loop"):
        return 64, {"m" if case == "old-loop" else "a": [(0, 64, 0)]}
    truth = {"m": [(0, 40, 0)], "n": [(104, 144, 0)]}
    if case != "negative":
        truth["a"] = [(44, 100, 8)]
    return 144, truth


def keys(case):
    new = ADDED[case]
    return {"old": "mn", "added": new, "full": "".join(sorted("mn" + new)),
            "control": new}


def cutoff(lists):
    lengths = sorted(lists.values(), reverse=True)
    rank = (len(lengths) + 50) // 100
    boundary = lengths[rank]
    return boundary, lengths.count(boundary), {h for h, n in lists.items() if n > boundary}


def audit(indexes, names):
    lists, skipped, stats = {}, {}, {}
    require(indexes.keys() == names.keys(), "index matrix")
    for name, ids in names.items():
        data = indexes[name]
        require(data["keys"] == list(ids), "local ID order")
        pairs = data["lists"]
        lengths = dict(pairs)
        require(lengths and list(lengths) == sorted(lengths) and len(lengths) == len(pairs)
                and all(0 <= h < 2**21 and n > 0 for h, n in pairs), "posting lists")
        lists[name] = lengths
        cut, ties, omitted = cutoff(lengths)
        if name == "control":
            omitted = skipped["full"].intersection(lengths)
        require(data["skipped"] == sorted(omitted), "skip decisions")
        skipped[name] = omitted
        if name != "control":
            stats[name] = [len(lengths), cut, ties, len(omitted)]
    require(Counter(lists["old"]) + Counter(lists["added"]) == lists["full"]
            and lists["added"] == lists["control"], "postings lost")
    for name in ("old", "added"):
        changed = skipped[name] ^ skipped["full"]
        stats[name + "_xor"] = len(changed)
        stats[name + "_moved"] = len(changed.intersection(lists[name]))
    return stats


def validate(rows, ids, duration):
    for i, start, end, left, right, speed, mode, windows, hits, grade in rows:
        require(type(i) is int and 0 <= i < len(ids), "unknown ID")
        require(all(math.isfinite(x) for x in (start, end, left, right, speed))
                and -1 < start < end <= duration + 1 and left < right and speed > 0
                and mode in ("Turntable", "KeyLocked"), "bounds or playback")
        expected = ("Confident" if hits >= 240 and windows >= 3 else
                    "Possible" if hits >= 60 else "Weak")
        require(type(windows) is int and type(hits) is int and min(windows, hits) >= 0
                and grade == expected, "evidence or grade")


def groups(rows):
    plays = []
    for row in sorted(rows, key=lambda x: (x[0], x[1])):
        if row[-1] == "Weak":
            continue
        if (plays and plays[-1][0][0] == row[0]
                and row[1] - max(s[2] for s in plays[-1]) <= 90):
            plays[-1].append(row)
        else:
            plays.append([row])
    merged = {}
    for play in sorted(plays, key=lambda p: p[0][1]):
        signature = tuple(tuple(d[1:]) for d in play)
        merged.setdefault(signature, [[], play])[0].append(play[0][0])
    return list(merged.values())


def gaps(old, duration):
    spans = sorted((d[1], d[2]) for _, segments in old
                   if any(s[-1] == "Confident" for s in segments) for d in segments)
    result = []
    end = 0
    for a, b in spans + [(duration, duration)]:
        if a - end >= 45:
            result.append([end, a])
        end = max(end, b)
    return result


def ranges(name, saved, length):
    if "_" not in name:
        return [[0, length]]
    pad = 15 if name.endswith("_pad") else 0
    parts = []
    for a, b in saved:
        lo = max(0, math.floor((a-pad)*RATE))
        hi = min(length, math.ceil((b+pad)*RATE))
        if parts and lo <= parts[-1][1]:
            parts[-1][1] = max(hi, parts[-1][1])
        else:
            parts.append([lo, hi])
    return parts


def check_cell(cell, ids, parts):
    calls = cell["calls"]
    require([c["range"] for c in calls] == parts, "excerpt coordinates")
    joined = []
    for c, (a, b) in zip(calls, parts, strict=True):
        local = c["local"]
        validate(local, ids, (b-a)/RATE)
        require(c["actual"] == groups(local), "shared path differed")
        joined.extend([[i, start+a/RATE, end+a/RATE, *rest] for i, start, end, *rest in local])
    # Disjoint ranges in this design cannot suppress one another.
    if len(calls) > 1:
        joined.sort(key=lambda x: -x[-2])
    require(cell["result"] == {"raw": joined, "groups": groups(joined)}, "restore or join")
    return joined


def by_file(rows, ids):
    return {k: [r[1:] for r in rows if r[0] == i] for i, k in enumerate(ids)}


def changed(left, right, ids):
    return "".join(k for k in ids if left[k] != right[k])


def aligned(row, span):
    _, a, b, x, y, speed, *_ = row
    lo, hi, src = span
    overlap = max(0, min(b, hi) - max(a, lo))
    return (overlap >= 0.5 * min(hi-lo, b-a) and abs(speed-1) <= 0.01
            and max(abs((x-src)-(a-lo)), abs((y-src)-(b-lo))) <= 1)


def score(rows, ids, truth, loop=False):
    timing, aliases = set(), set()
    correct, wrong, complete, events = set(), set(), set(), set()
    grades = Counter()
    for row in rows:
        key = ids[row[0]]
        grades[row[-1]] += 1
        if row[-1] != "Confident":
            continue
        for j, span in enumerate(truth.get(key, [])):
            if aligned(row, span):
                correct.add(key)
                events.add((key, j))
                lo, hi, src = span
                if max(abs(x-y) for x, y in zip(row[1:5], (lo, hi, src, src+hi-lo))) <= 1:
                    complete.add((key, j))
                break
        else:
            if key not in truth:
                wrong.add(key)
            else:
                timing.add(key)
                if loop:
                    shift = 3.2 * round((row[3]-row[1])/3.2)
                    if shift and aligned(row, (0, 64, shift)):
                        aliases.add(key)
    return dict(correct="".join(sorted(correct)), wrong="".join(sorted(wrong)),
                timing="".join(sorted(timing)), aliases="".join(sorted(aliases)),
                complete=len(complete), found=len(events), grades=dict(grades))


def occurrences(rows, ids, truth, parts):
    levels = ["None", "Weak", "Possible", "Confident"]
    result = {}
    for key in ids:
        for j, span in enumerate(truth.get(key, [])):
            a, b, _ = span
            overlap = sum(max(0, min(b*RATE, hi)-max(a*RATE, lo)) for lo, hi in parts)
            grades = [r[-1] for r in rows if ids[r[0]] == key and aligned(r, span)]
            result[key+str(j)] = [overlap, max(grades, key=levels.index, default="None")]
    return result


def condition(case, old, saved):
    # Check actual coverage before applying the reporting minimum.
    spans = sorted((d[1], d[2]) for _, segments in old
                   if any(s[-1] == "Confident" for s in segments) for d in segments)
    if case in ("covered", "blend"):
        end = 20
        for a, b in spans:
            if a <= end:
                end = max(end, b)
        return end >= 76
    if case == "short":
        return not saved and len(spans) == 2 and 0 < spans[1][0]-spans[0][1] < 45 and (
            abs(spans[0][1]-36) <= 1 and abs(spans[1][0]-72) <= 1)
    if case == "edges":
        return len(saved) == 1 and 32 < saved[0][0] < saved[0][1] < 112
    return None


def contrasts(files, results, new):
    pairs = [("full"+suffix, "added"+suffix) for suffix in ("", "_gap", "_pad")]
    for name in ("full", "added"):
        pairs.extend([(name, name+"_gap"), (name, name+"_pad"), (name+"_gap", name+"_pad")])
    out = {}
    for left, right in pairs:
        diff = {"changed": changed(files[left], files[right], new)}
        for grade in ("correct", "wrong", "timing"):
            a, b = [set(results[k][grade]).intersection(new) for k in (left, right)]
            diff[grade] = ["".join(sorted(a-b)), "".join(sorted(b-a))]
        out[left+" to "+right] = diff
    return out


def study(data):
    case = data["case"]
    duration, truth = design(case)
    names = keys(case)
    full, new = names["full"], names["added"]
    for copy, source in [("b", "a"), ("d", "m")]:
        if copy in new:
            truth[copy] = truth[source]
    require(data["samples"] == duration*RATE and set(data["cells"]) == set(CELLS), "case matrix")
    stats = audit(data["indexes"], names)
    saved = gaps(data["cells"]["old"]["result"]["groups"], duration)
    require(data["gaps"] == saved, "old coverage")
    raw, files, results = {}, {}, {}
    for arm in ARMS:
        ids = names["full" if arm == "regroup" else arm.split("_")[0]]
        if arm in CELLS:
            parts = ranges(arm, saved, duration*RATE)
            rows = check_cell(data["cells"][arm], ids, parts)
        else:
            parts = [[0, duration*RATE]] if arm == "control" else []
            rows = data[arm]["raw"]
            validate(rows, ids, duration)
            require(data[arm]["groups"] == groups(rows), "control groups")
        raw[arm] = rows
        files[arm] = by_file(rows, ids)
        result = score(rows, ids, truth, case.endswith("-loop"))
        result["occurrences"] = occurrences(rows, ids, truth, parts if arm != "regroup"
                                            else [[0, duration*RATE]])
        routes = 2 if arm in CELLS else 1
        result["searches"] = routes*len(parts)
        result["samples"] = sum(b-a for a, b in parts)
        result["calls"] = len(parts)
        result["executed_samples"] = routes*result["samples"]
        result["copies"] = ["".join(ids[i] for i in members)
                            for members, _ in groups(rows) if len(members) > 1]
        results[arm] = result
    expected = [[full.index(names[k][i]), *rest] for k in ("old", "control")
                for i, *rest in raw[k]]
    require(raw["regroup"] == expected, "regroup remapping")
    reference = files["full"]
    for arm in ARMS:
        result = results[arm]
        result["changed"] = changed(files[arm], reference, files[arm])
        for grade in ("correct", "wrong", "timing"):
            a = set(result[grade])
            b = set(results["full"][grade]).intersection(files[arm])
            result["lost_"+grade] = "".join(sorted(b-a))
            result["extra_"+grade] = "".join(sorted(a-b))
    return dict(seed=data["seed"], case=case, index=stats, gaps=saved,
                condition=condition(case, groups(raw["old"]), saved),
                contrasts=contrasts(files, results, new),
                target=sorted(set(new).intersection(truth)),
                positives=sorted(set(full).intersection(truth)),
                events=sum(len(truth[k]) for k in full if k in truth),
                regroup_equal=groups(expected) == groups(raw["full"]), arms=results)


def matrix(rows):
    require([(r["seed"], r["case"]) for r in rows] == list(product(SEEDS, ADDED)),
            "missing, duplicate or reordered trial")
    for seed in SEEDS:
        part = [r for r in rows if r["seed"] == seed]
        require(any(r["arms"]["full"]["correct"] for r in part)
                and any(r["arms"]["control"]["correct"] for r in part)
                and any(r["arms"]["old"]["correct"] for r in part)
                and any(r["arms"]["full"]["copies"] for r in part)
                and any(r["index"]["old_moved"] for r in part)
                and any(r["index"]["added_moved"] for r in part)
                and any(not r["gaps"] for r in part)
                and any(len(r["gaps"]) > 1 for r in part), "uninformative matrix")
    require(not any(r["arms"]["control"]["changed"] for r in rows),
            "controlled detections differ")


def main(path):
    with open(path, encoding="utf-8") as source:
        rows = [study(json.loads(line)) for line in source]
    print(json.dumps(rows, sort_keys=True, indent=2))
    matrix(rows)


if __name__ == "__main__":
    main(sys.argv[1])
