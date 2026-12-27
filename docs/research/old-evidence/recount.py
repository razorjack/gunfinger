"""Count directly from the trace, without importing either verifier."""
from collections import Counter
import json
import sys


def files(cell):
    keys = cell["keys"]
    rows = {k: [] for k in keys}
    for i, *row in cell["result"]["raw"]:
        rows[keys[i]].append(tuple(row))
    return rows


def recount(trial):
    cells = trial["cells"]
    arms = {k: files(cell) for k, cell in cells.items()}
    old, full = arms["old"], arms["full"]
    counts = Counter(updates=1, old=len(old), new=len(arms["new"]))
    touched = set()
    for pos, name in [(1, "old"), (2, "full")]:
        lengths = sorted(r[pos] for r in trial["lists"] if r[pos])
        rank = int(len(lengths)*.01 + .5)
        boundary = lengths[-1-rank]
        assert [r[0] for r in trial["lists"] if r[pos] > boundary] == cells[name]["skipped"]
        counts["ties"] += int(bool(rank and lengths[-rank] == boundary))
    changed = set(cells["old"]["skipped"]) ^ set(cells["full"]["skipped"])
    for h, n, _, mask in trial["lists"]:
        if n and h in changed:
            touched.update(k for i,k in enumerate(old) if (mask >> i) & 1)
    counts["marked"] = len(touched)
    changed_files = {k for k in old if old[k] != full[k]}
    counts["missed"] = len(changed_files - touched)
    counts["changed"] = len(changed_files)
    counts["changed_updates"] = int(bool(changed_files))
    for k in old:
        counts["confident_delta"] += int(any(r[-1] == "Confident" for r in old[k]) !=
                                         any(r[-1] == "Confident" for r in full[k]))
        for i in range(10):
            counts[f"field{i+1}"] += int([r[i] for r in old[k]] != [r[i] for r in full[k]])
    for name in ("forward", "reverse", "open", "new"):
        target = old if name in ("reverse", "open") else full
        subset = old if name != "new" else arms[name]
        counts[name+"_diff"] = sum(arms[name][k] != target[k] for k in subset)
    for name in ("full", "stale", "updated"):
        result = cells["full"]["result"] if name == "full" else trial[name]
        counts[name+"_exact"] = int(result["groups"] == cells["full"]["result"]["groups"])
        expanded = Counter()
        for ids, rows in result["groups"]:
            counts[name+"_copies"] += int(len(ids) > 1)
            assert all(row[0] == ids[0] for row in rows)
            expanded.update((i, *r[1:]) for i in ids for r in rows)
        assert expanded == Counter(tuple(r) for r in result["raw"] if r[-1] != "Weak")
    return counts


if __name__ == "__main__":
    with open(sys.argv[1]) as src:
        trials = [json.loads(line) for line in src]
    assert len(trials) == 24
    for label, rows in [("historical", trials[:22]), ("isolated", trials[22:23]),
                        ("shorter", trials[23:])]:
        total = Counter()
        for trial in rows:
            total.update(recount(trial))
        print(label, json.dumps(total, sort_keys=True))
