"""Tabulate verified trial rows. Files count once per update and category."""
from collections import Counter
import json
import sys

from verify import ADDED, ARMS, CELLS, SEEDS, design, keys, matrix, require, score, study


def mix(row):
    name = row["case"]
    return row["seed"], "single" if name in ("copies", "version") else name


def complete_counts(case, ids, raw):
    _, truth = design(case)
    added = ADDED[case]
    for copy, source in [("b", "a"), ("d", "m")]:
        if copy in added:
            truth[copy] = truth[source]
    counts = {}
    for scope, selected in (("old", "mn"), ("new", added)):
        subset = [r for r in raw if ids[r[0]] in selected]
        counts[scope] = score(subset, ids, truth, case.endswith("-loop"))["complete"]
    return counts


def recount(row, capture):
    require(study(capture) == row, "score differs from capture")
    names = keys(row["case"])
    for arm, result in row["arms"].items():
        ids = names["full" if arm == "regroup" else arm.split("_")[0]]
        observation = capture["cells"][arm]["result"] if arm in CELLS else capture[arm]
        counts = complete_counts(row["case"], ids, observation["raw"])
        require(sum(counts.values()) == result["complete"], "complete count differs")
        result["complete_by_scope"] = counts


def by_arm(rows, arm, scope):
    counts = Counter()
    affected = set()
    for r in rows:
        a = r["arms"][arm]
        ids = set(ADDED[r["case"]] if scope == "new" else "mn")
        counts["complete"] += a["complete_by_scope"][scope]
        counts["files"] += len(ids)
        counts["positive"] += len(ids.intersection(r["positives"]))
        for key in ("correct", "wrong", "timing", "aliases", "changed",
                    "lost_correct", "extra_correct", "lost_wrong", "extra_wrong"):
            counts[key] += len(ids.intersection(a[key]))
        if ids.intersection(a["lost_correct"] + a["extra_wrong"]):
            counts["failed_updates"] += 1
            affected.add(mix(r))
        counts["changed_updates"] += bool(ids.intersection(a["changed"]))
        for event, (samples, grade) in a["occurrences"].items():
            if event[0] in ids:
                counts["events"] += 1
                counts[grade] += 1
                counts["unsearched"] += samples == 0
    counts["affected_mixes"] = len(affected)
    return counts


def updates(rows):
    for index in ("full", "added"):
        print(index, "case old_correct/planted whole_correct/planted gaps padded "
              "wrong_whole wrong_gaps wrong_padded")
        for r in rows:
            old = by_arm([r], "old", "old")
            whole, gap, pad = [by_arm([r], index+suffix, "new")
                               for suffix in ("", "_gap", "_pad")]
            print(r["case"], f"{old['correct']}/{old['positive']}",
                  f"{whole['correct']}/{whole['positive']}", gap["correct"], pad["correct"],
                  whole["wrong"], gap["wrong"], pad["wrong"])


def report(rows):
    print("updates", len(rows), "mixes", len(set(map(mix, rows))))
    for scope, arms in [("new", ARMS[1:]), ("old", ("old", "full", "full_gap", "full_pad", "regroup"))]:
        fields = ("files positive correct wrong timing aliases lost_correct extra_correct "
                  "lost_wrong extra_wrong failed_updates affected_mixes changed changed_updates "
                  "events Confident Possible Weak None unsearched complete").split()
        print(scope, *fields)
        for arm in arms:
            counts = by_arm(rows, arm, scope)
            print(arm, *(counts[k] for k in fields))
    print("all files: logical calls, samples, executed searches, samples, "
          "confident, possible, weak segments, found, complete occurrences, merged groups")
    for arm in ARMS:
        observations = [r["arms"][arm] for r in rows]
        print(arm, *(sum(a[k] for a in observations)
                     for k in ("calls", "samples", "searches", "executed_samples")),
              *(sum(a["grades"].get(k, 0) for a in observations)
                for k in ("Confident", "Possible", "Weak")),
              *(sum(a[k] for a in observations) for k in ("found", "complete")),
              sum(len(a["copies"]) for a in observations))
    print("added keys: changed files, correct lost/gained, wrong lost/gained, timing lost/gained")
    for pair in rows[0]["contrasts"]:
        changes = [r["contrasts"][pair] for r in rows]
        print(pair, sum(len(d["changed"]) for d in changes),
              *(sum(len(d[k][i]) for d in changes)
                for k in ("correct", "wrong", "timing") for i in (0, 1)))
    print("equal regroupings", sum(r["regroup_equal"] for r in rows))


def main(path, capture_path):
    with open(path, encoding="utf-8") as source:
        rows = json.load(source)
    matrix(rows)
    with open(capture_path, encoding="utf-8") as source:
        for row, line in zip(rows, source, strict=True):
            recount(row, json.loads(line))
    for seed in SEEDS:
        print("family", seed)
        family = [r for r in rows if r["seed"] == seed]
        updates(family)
        report(family)
    print("both families")
    report(rows)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
