"""Tabulate registered fields. Keep the two new fixtures separate."""
from collections import Counter
import json
import sys


def report(rows):
    print("updates", len(rows), "calls", sum(x["calls"] for x in rows),
          "samples", sum(x["samples"] for x in rows))
    for arm in ("old", "full", "forward", "new", "reverse", "open"):
        counts = Counter()
        for row in rows:
            counts.update(row["counts"][arm])
        print(arm, dict(counts))
    for name in sorted({k for r in rows for k in r["comparisons"]}):
        contrasts = [r["comparisons"][name] for r in rows if name in r["comparisons"]]
        values = {k: sum(len(c[k]) for c in contrasts)
                  for k in ("files", "confident", "lines", "chains")}
        values["updates"] = sum(bool(c["files"]) for c in contrasts)
        values["order_changed"] = sum(not c["key_order"] for c in contrasts)
        largest = Counter()
        for c in contrasts:
            largest |= Counter(c["maxima"])
        print(name, len(contrasts), values, "max", dict(largest))
    for arm in ("stale", "updated", "single_flip"):
        groups = [r["groups"][arm] for r in rows if arm in r["groups"]]
        if groups:
            print(arm, "exact", sum(g["exact"] for g in groups),
                  "raw concatenation", sum(g["concatenation"] for g in groups),
                  "copies", sum(len(g["copies"]) for g in groups),
                  "of", sum(len(g["target"]) for g in groups))
    print("hybrid exact", sum(r["groups"]["hybrid"] for r in rows))
    print("marked", sum(len(r["scans"]["affected"]) for r in rows))
    for field in ("violations", "absent", "positive", "unchanged_marked"):
        print(field, sum(len(r["retention"][field]) for r in rows))
    print("vacuous", sum(r["retention"]["vacuous"] for r in rows))
    for field in ("opened", "closed", "novel", "crossed64"):
        ns = [r["scans"][field] for r in rows]
        print(field, min(ns), max(ns), sum(ns))
    for field in ("old", "full"):
        print(field, "cutoffs", dict(Counter(r["scans"][field][2] for r in rows)),
              "crossing", sum(r["scans"][field][-1] for r in rows))
    for row in rows:
        print(row["seed"], row["case"], row["scans"]["old"], row["scans"]["full"],
              row["comparisons"]["baseline"]["files"], row["kept"],
              row["groups"]["stale"]["copies"])


def slope(lines):
    # Descriptive reconstruction in seconds from public line summaries.
    # This can round differently from the matcher's fit in frames.
    weights = [line[-1] for line in lines]
    query = [(line[2]+line[3])/2 for line in lines]
    source = [line[4]+(q-line[2])*line[5] for q, line in zip(query, lines)]
    x = sum(w*q for w,q in zip(weights,query))/sum(weights)
    y = sum(w*t for w,t in zip(weights,source))/sum(weights)
    return (sum(w*(q-x)*(t-y) for w,q,t in zip(weights,query,source)) /
            sum(w*(q-x)**2 for w,q in zip(weights,query)))


def detail(trial):
    cells = trial["cells"]
    for row in cells["old"]["result"]["raw"]:
        key = cells["old"]["keys"][row[0]]
        hits = [r[8] for r in cells["full"]["result"]["raw"]
                if cells["full"]["keys"][r[0]] == key]
        if row[8] not in hits:
            print("changed hits", trial["seed"], trial["case"], key, row[8], hits)
    if trial["seed"] == 22551:
        print("shorter", cells["full"]["result"]["raw"])
    if (trial["seed"], trial["case"]) != (22101, "copies"):
        return
    if "witness" not in trial:
        print("No aligned posting found for the single flip")
        return
    h, _, frame, posting, _, _ = trial["witness"]
    print("witness", trial["witness"], next(r for r in trial["lists"] if r[0] == h))
    for name in ("old", "one", "full", "forward", "reverse", "permuted"):
        cell = cells[name]
        rows = cell["result"]["raw"]
        print(name, [(cell["keys"][r[0]], r[8]) for r in rows])
        for row, chain in zip(rows, cell["chains"], strict=True):
            if cell["keys"][row[0]] == "m":
                lines = [cell["lines"][i] for i in chain]
                print(row, "reconstructed slope", slope(lines))
                if name == "old":
                    line = lines[0]
                    print("predicted offset", ((line[4]-line[2])*line[-1]
                           + (posting-frame)*128/8000)/(line[-1]+1))
                for line in lines:
                    print(line)


if __name__ == "__main__":
    with open(sys.argv[1]) as f:
        scores = json.load(f)
    report(scores[:22])
    for score in scores[22:]:
        report([score])
    with open(sys.argv[2]) as f:
        for line in f:
            detail(json.loads(line))
