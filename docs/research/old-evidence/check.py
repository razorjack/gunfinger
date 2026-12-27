"""Audit observed scans, compare raw calls and regroup by stable fixture key."""
from collections import Counter
import json
import math
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "id-watcher"))
import verify as watcher
from verify import require

FIELDS = "start end source_start source_end speed playback windows hits pass grade".split()
HISTORY = [(s, c) for s in watcher.SEEDS for c in watcher.ADDED]
FRESH = [(22501, "isolated"), (22551, "shorter")]
REPRESENTATIVE = (22101, "copies")


def policy(counts):
    # Accumulate length classes, keeping the whole class containing the rank.
    rank = (len(counts) + 50) // 100
    above = 0
    for length, number in sorted(Counter(counts.values()).items(), reverse=True):
        if above + number > rank:
            return ({h for h, n in counts.items() if n > length},
                    [len(counts), rank, length, above, number, above < rank])
        above += number
    raise ValueError("empty index")


def plans(lists, old, sample):
    before, full, holders = {}, {}, {}
    last = -1
    for h, n, total, mask in lists:
        require(last < h < 2**21 and total > 0 and 0 <= n <= total, "inventory")
        require(0 <= mask < 2**len(old) and bool(n) == bool(mask)
                and mask.bit_count() <= n, "holders")
        last = h
        full[h] = total
        if n:
            before[h] = n
            holders[h] = {key for i, key in enumerate(old) if mask & (1 << i)}
    previous, left = policy(before)
    current, right = policy(full)
    common = current & before.keys()
    changed = previous ^ common
    affected = set().union(*(holders[h] for h in changed))
    added = {h: n - before.get(h, 0) for h, n in full.items() if n > before.get(h, 0)}
    expected = dict(old=previous, full=current, forward=common, new=current & added.keys(),
                    reverse=previous | (current - common), open=previous)
    if sample == REPRESENTATIVE:
        expected["permuted"] = current
    stats = dict(old=left, full=right, opened=len(previous - common),
                 closed=len(common - previous), novel=len(current - common),
                 crossed64=sum(n <= 64 < full[h] for h, n in before.items()),
                 affected=sorted(affected))
    return expected, stats, (before, full, added), holders


def legacy(result):
    def strip(row):
        require(row[-2] == "Fitted", "historical pass")
        return row[:9] + row[-1:]
    return dict(raw=[strip(r) for r in result["raw"]],
                groups=[[ids, [strip(r) for r in rows]] for ids, rows in result["groups"]])


def check_cell(cell, keys, omitted, duration):
    require(cell["keys"] == keys, "mapping")
    require(cell["skipped"] == sorted(omitted), "scan")
    raw = cell["result"]["raw"]
    for row in raw:
        require(len(row) == 11 and (row[9] == "Fitted" or
                (row[9] == "Ladder" and row[8] < 10)), "pass")
        i, start, end, left, right, speed, mode, windows, hits, _, grade = row
        require(type(i) is int and 0 <= i < len(keys), "unknown ID")
        require(all(math.isfinite(x) for x in row[1:6])
                and -1 < start <= end <= duration + 1 and left <= right and speed > 0
                and mode in ("Turntable", "KeyLocked"), "bounds or playback")
        expected = ("Confident" if hits >= 240 and windows >= 3 else
                    "Possible" if hits >= 60 else "Weak")
        require(type(windows) is int and type(hits) is int and min(windows, hits) > 0
                and grade == expected, "evidence or grade")
    require(cell["result"]["groups"] == watcher.groups(raw), "group order")
    lines = cell["lines"]
    require(all(len(l) == 8 and 0 <= l[0] < len(keys) for l in lines), "line")
    require(len(raw) == len(cell["chains"]), "chain count")
    for row, chain in zip(raw, cell["chains"]):
        require(len(chain) >= 2 and all(0 <= i < len(lines) and lines[i][0] == row[0]
                                         for i in chain), "chain ID")
        require(all(lines[i][1] < lines[j][1] for i, j in zip(chain, chain[1:])), "windows")

        hits = sum(lines[i][-1] for i in chain)
        require(row[9] == ("Fitted" if hits >= 10 else "Ladder"), "chain pass")
        if hits < 10:
            require(row[7:9] == [len(chain), hits], "unrefined chain")


def retention(left, right, old, affected):
    kept = set(old) - set(affected)
    changed = {k for k in old if named(left, [k]) != named(right, [k])}
    return dict(violations=sorted(changed & kept), unchanged_marked=sorted(set(affected)-changed),
                absent=sorted(k for k in kept if not named(left, [k])),
                positive=sorted(k for k in kept if any(r[-1] == "Confident"
                                                      for r in named(left, [k]))),
                vacuous=not kept)


def named(cell, keys):
    return [[cell["keys"][r[0]], *r[1:]] for r in cell["result"]["raw"]
            if cell["keys"][r[0]] in keys]


def projection(cell, key):
    i = cell["keys"].index(key)
    lines = cell["lines"]
    return ([r[1:] for r in lines if r[0] == i],
            [[lines[j][1:] for j in c] for r, c in zip(cell["result"]["raw"], cell["chains"])
             if r[0] == i])


def changes(left, right, keys):
    a, b = named(left, keys), named(right, keys)
    files, lines, chains, grades = [], [], [], []
    fields, maxima = set(), Counter()
    for key in keys:
        x, y = ([r[1:] for r in raw if r[0] == key] for raw in (a, b))
        if x != y:
            files.append(key)
            if len(x) != len(y):
                fields.add("count")
            for r, s in zip(x, y):
                for f, u, v in zip(FIELDS, r, s):
                    if u != v:
                        fields.add(f)
                        if isinstance(u, (float, int)):
                            maxima[f] = max(maxima[f], abs(u-v))
        if any(r[-1] == "Confident" for r in x) != any(r[-1] == "Confident" for r in y):
            grades.append(key)
        p, q = projection(left, key), projection(right, key)
        if p[0] != q[0]:
            lines.append(key)
        if p[1] != q[1]:
            chains.append(key)
    return dict(files=files, lines=lines, chains=chains, confident=grades,
                fields=sorted(fields), maxima=maxima, ordered=a == b,
                key_order=[r[0] for r in a] == [r[0] for r in b])


def counts(cell):
    rows = cell["result"]["raw"]
    return dict(Counter(r[-1] for r in rows), absent=len(cell["keys"])-len({r[0] for r in rows}))


def compare(data, baseline):
    sample = data["seed"], data["case"]
    case = sample[1]
    if case == "isolated":
        old, new = list("mnz"), [f"a{i:02}" for i in range(64)]
    else:
        old = list("mn")
        new = list(watcher.ADDED["copies" if case == "shorter" else case])
    full = sorted(old + new)
    duration = watcher.design(case)[0] if baseline else 144
    require(data["samples"] == duration * watcher.RATE, "duration")
    cells = data["cells"]
    expected, stats, lengths, holders = plans(data["lists"], old, sample)
    if baseline:
        for name, inventory in zip(("old", "full", "added"), lengths):
            require(dict(baseline["indexes"][name]["lists"]) == inventory, "baseline inventory")
        for arm in ("old", "full"):
            require(legacy(cells[arm]["result"]) == baseline["cells"][arm]["result"], "baseline")
        require(legacy(cells["new"]["result"]) == baseline["control"], "new baseline")
        require(legacy(data["stale"]) == baseline["regroup"], "stale baseline")
    if "witness" in data:
        h, anchor, frame, posting, first, second = data["witness"]
        require(sample == REPRESENTATIVE and "m" in holders[h] and anchor >= 0
                and int(frame + .5) == posting and first != second
                and first == (h not in expected["old"])
                and second == (h not in expected["forward"]), "witness")
        expected["one"] = expected["old"] ^ {h}
    require(cells.keys() == expected.keys(), "matrix")
    ids = dict(old=old, forward=old, one=old, new=new, permuted=full[::-1])
    for name, omitted in expected.items():
        check_cell(cells[name], ids.get(name, full), omitted, duration)
    contrasts = {}
    for name, a, b, keys in (
            ("policy_old", "old", "forward", old), ("policy_full", "reverse", "full", old),
            ("novel_old", "reverse", "open", old),
            ("one_forward", "one", "forward", old), ("one_full", "one", "full", old),
            ("baseline", "old", "full", old), ("forward", "forward", "full", old),
            ("reverse", "reverse", "old", old), ("open", "open", "old", old),
            ("new", "new", "full", new), ("novel_policy", "open", "reverse", new),
            ("permuted", "permuted", "full", full), ("one", "one", "old", old)):
        if a in cells:
            contrasts[name] = changes(cells[a], cells[b], keys)
    groups = {}
    unions = {"stale": "old", "updated": "forward"}
    if "one" in cells:
        unions["single_flip"] = "one"
    for arm, source in unions.items():
        rows = named(cells[source], old) + named(cells["new"], new)
        raw = [[full.index(r[0]), *r[1:]] for r in rows]
        require(data[arm] == dict(raw=raw, groups=watcher.groups(raw)), "regroup mapping")
        target = cells["full"]["result"]
        def copies(result):
            return [[full[i] for i in ids] for ids, _ in result["groups"] if len(ids) > 1]
        groups[arm] = dict(exact=data[arm]["groups"] == target["groups"],
                           concatenation=raw == target["raw"], copies=copies(data[arm]),
                           target=copies(target))
    # No sorting or rounding inside a file. Build the hypothetical union
    # from old evidence on retained keys and controlled calls elsewhere.
    keep = set(old) - set(stats["affected"])
    retained = named(cells["old"], keep) + named(cells["forward"], set(old)-keep)
    retained.extend(named(cells["new"], new))
    hybrid = [[full.index(r[0]), *r[1:]] for r in retained]
    groups["hybrid"] = watcher.groups(hybrid) == cells["full"]["result"]["groups"]
    reuse = retention(cells["old"], cells["full"], old, stats["affected"])
    if case == "isolated":
        reuse["discriminates"] = (stats["affected"] == ["m"] and stats["closed"] == 1
                                  and stats["opened"] == 0 and reuse["positive"] == ["n"]
                                  and reuse["absent"] == ["z"] and not reuse["violations"]
                                  and [(n, t) for _, n, t, _ in data["lists"] if n != t] == [(1,65)])
    return dict(retention=reuse, seed=sample[0], case=case, scans=stats, comparisons=contrasts, groups=groups,
                kept=sorted(keep), counts={k: counts(v) for k,v in cells.items()},
                calls=len(cells), samples=data["samples"] * len(cells))


def score(history, runs):
    require([(r["seed"], r["case"]) for r in history] == HISTORY, "historical matrix")
    require([(r["seed"], r["case"]) for r in runs] == HISTORY + FRESH, "study matrix")
    return [compare(d, b) for d,b in zip(runs, history+[None]*len(FRESH), strict=True)]


def read(path):
    with open(path) as src:
        return [json.loads(line) for line in src]


if __name__ == "__main__":
    print(json.dumps(score(*map(read, sys.argv[1:])), indent=2, sort_keys=True, allow_nan=False))
