"""Check the edit sequence, posting accounting and both searches independently."""
from collections import Counter
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "old-evidence"))
from check import FIELDS, check_cell, named, policy, require

PAIRS = [f"a{i:02}" for i in range(64)]
MATRIX = {
    "copies": [
        ("initial", "mn"), ("add", "abcdmnz"), ("drop-first", "bcmnz"),
        ("replace", "bcmnz"), ("restore", "bcmnz"), ("mixed", "abmn"),
        ("back", "mn"), ("again", "abcdmnz"), ("return", "mn"),
    ],
    "short": [
        ("initial", "mn"), ("add", "abcdmnz"), ("drop-old", "abcdnz"), ("return", "mn"),
    ],
    "isolated": [
        ("initial", "mnz"), ("add", PAIRS + list("mnz")),
        ("boundary", PAIRS[:-1] + list("mnz")), ("duplicate", PAIRS + list("mnz")),
        ("return", "mnz"),
    ],
}


def compare(row, keys, omitted):
    candidate, reference = row["candidate"], row["reference"]
    for cell in (candidate, reference):
        check_cell(cell, keys, omitted, 144)
    require(candidate == reference, "ordered search")
    return candidate


def accounting(work, before, now, step):
    retained = before.keys() & now.keys()
    if step in ("replace", "restore"):
        retained.remove("b")
    require(all(before[k] == now[k] for k in retained), "retained multiplicity")
    kept = sum(now[k] for k in retained)
    moved = sum(now[k] for k in retained if list(before).index(k) != list(now).index(k))
    expected = dict(kept=kept, inserted=sum(now.values()) - kept,
                    removed=sum(before.values()) - kept, renumbered=moved,
                    records_kept=len(retained), hashed=len(now)-len(retained))
    require(all(work[k] == v for k, v in expected.items()), "posting accounting")
    require(moved <= work["compact_writes"] <= kept and 0 <= work["merge_writes"] <= kept
            and work["capacity"] >= sum(now.values())
            and work["before_capacity"] >= sum(before.values())
            and work["delta_bytes"] >= 8 * expected["inserted"], "storage accounting")
    require(work["initialized"] == expected["inserted"] and work["compact_offsets"] == 2**21
            and 0 <= work["expanded_offsets"] <= 2**21
            and bool(work["expanded_offsets"]) == bool(work["inserted"]), "array work")
    return retained


def changed_fields(before, after, retained, counts):
    for key in retained:
        left, right = named(before, [key]), named(after, [key])
        counts["with_detection"] += bool(right)
        if left == right:
            continue
        counts["changed_files"] += 1
        if len(left) != len(right):
            counts["different_row_count"] += 1
            continue
        for i, field in enumerate(FIELDS, start=1):
            counts[field] += any(a[i] != b[i] for a, b in zip(left, right, strict=True))


def audit(source, changes=None):
    stats = Counter()
    details = []
    for case, steps in MATRIX.items():
        seen = {}
        for step, ids in steps:
            row = json.loads(next(source))
            keys = list(ids)
            require((case, step) == (row["case"], row["step"]) and row["samples"] == 144*8000,
                    "study matrix")
            lists = row["lists"]
            lengths = dict(lists["lengths"])
            require(list(map(list, sorted(lengths.items()))) == lists["lengths"]
                    and all(0 <= h < 2**21 and n > 0 for h, n in lengths.items()), "lengths")
            now = dict(zip(keys, lists["by_file"], strict=True))
            total = sum(now.values())
            require(all(n > 0 for n in now.values()) and total == sum(lengths.values())
                    and lists["bytes"] == 4*(2**21+1+total), "index size")
            omitted, cut = policy(lengths)
            cell = compare(row, keys, omitted)
            stats["states"] += 1
            stats["samples"] += 2*row["samples"]
            if case == "isolated":
                h, scan, refine, narrow = row["visits"]
                length = lengths[h]
                require(scan > 0 and refine > 0 and narrow == (refine if length > 64 else 0),
                        "query lookup coverage")
                require((h in omitted) == (length > 1), "query scan policy")
                stats["samples"] += row["samples"]
                stats["query_scans"] += scan
                stats["query_refinements"] += refine
                stats["query_narrowed"] += narrow
            else:
                require(row["visits"] is None, "unexpected observer")
            stats["ties"] += cut[-1]
            stats["skipped"] += len(omitted)
            raw = cell["result"]["raw"]
            stats.update(r[-1] for r in raw)
            stats["absent"] += len(keys) - len({r[0] for r in raw})
            stats["files"] += len(keys)
            groups = cell["result"]["groups"]
            stats["groups"] += len(groups)
            stats["copies"] += sum(len(ids) > 1 for ids, _ in groups)
            if case == "copies" and step == "add":
                members = [[keys[i] for i in ids] for ids, _ in groups]
                require(["a", "b"] in members and ["d", "m"] in members, "copy types")
                require(any(a[8] == b[8] and a[0] != b[0] for a, b in zip(raw, raw[1:])),
                        "raw tie")
            if step == "initial":
                require(row["work"] is None, "initial build")
            else:
                work = row["work"]
                retained = accounting(work, before, now, step)
                stats["edits"] += 1
                stats["target_postings"] += total
                stats["target_files"] += len(keys)
                for k in ("kept", "removed", "inserted", "renumbered", "records_kept",
                          "hashed", "compact_writes", "merge_writes", "initialized",
                          "compact_offsets", "expanded_offsets"):
                    stats[k] += work[k]
                stats["capacity_growth"] += work["capacity"] > work["before_capacity"]
                stats["new_hashes"] += len(lengths.keys() - old_lengths.keys())
                stats["vanished"] += len(old_lengths.keys() - lengths.keys())
                changed = (omitted ^ old_omitted) & lengths.keys() & old_lengths.keys()
                stats["switches"] += len(changed)
                stats["stale"] += sum(named(previous, [k]) != named(cell, [k]) for k in retained)
                if changes is not None:
                    changed_fields(previous, cell, retained, changes)
                if case == "isolated":
                    diff = [h for h in lengths if lengths[h] != old_lengths[h]]
                    require(lengths.keys() == old_lengths.keys() and diff == [h]
                            and lengths[h] == {"add": 65, "boundary": 64, "duplicate": 66,
                                               "return": 1}[step], "long list")
                    if step == "duplicate":
                        require(lists["duplicates"] > seen["add"][0]["duplicates"], "multiplicity")
                if step == "replace":
                    require(now["b"] == now["z"] and named(previous, ["b"]) and
                            not named(cell, ["b"]), "same-key replacement")
            repeat = {"back": "initial", "return": "initial", "again": "add",
                      "restore": "drop-first"}.get(step)
            if repeat:
                require(seen[repeat] == (lists, cell), "return to earlier state")
                stats["returns"] += 1
            seen[step] = lists, cell
            before, previous, old_lengths, old_omitted = now, cell, lengths, omitted
            details.append(dict(case=case, step=step, postings=total, cut=cut, bytes=lists["bytes"],
                                visits=row["visits"][1:] if row["visits"] else None, work=row["work"]))
    require(next(source, None) is None, "extra state")
    for field in ("ties", "skipped", "Weak", "Possible", "Confident", "absent", "new_hashes",
                  "vanished", "switches", "stale", "renumbered", "kept"):
        require(stats[field] > 0, "missing coverage " + field)
    return dict(stats=stats, details=details)


if __name__ == "__main__":
    if sys.argv[2:] not in ([], ["--changes"]):
        raise SystemExit("usage: audit.py CAPTURE [--changes]")
    changes = Counter(dict.fromkeys([*FIELDS, "different_row_count"], 0)) if len(sys.argv) == 3 else None
    with open(sys.argv[1]) as source:
        score = audit(source, changes)
    if changes is not None:
        require(changes["changed_files"] == score["stats"]["stale"], "changed files")
    print(json.dumps(score if changes is None else changes, sort_keys=True))
