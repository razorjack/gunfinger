"""Audit the two generated CSVs against the paired margins and rounded rates."""

import csv
import hashlib
import json
import sys
from fractions import Fraction as F
from itertools import product

from engine_weights import PREFIX, REST, SHA256, SOURCE, TOTAL


def check(ok, message):
    if not ok:
        raise ValueError(message)


def verify_roots(row, a, b):
    check((a, b) == (F(row["rest_gap"]), F(row["interrupted_gap"])), "wrong endpoints")
    check(1664 * a + 536 * b == 2200 * F(row["at_536_of_2200"]), "wrong mixture")
    for field, goal in (("tie", 0), ("at_minus_5", F(-1, 20)), ("at_plus_5", F(1, 20))):
        root = row[field]
        if a == b == goal:
            check(root == "all", "missing constant equality")
        elif min(a, b) <= goal <= max(a, b):
            x = F(root)
            check(0 <= x <= 1 and (1 - x) * (a - goal) == x * (goal - b), "wrong root")
        else:
            check(not root, "spurious crossing")


def audit(cells, rows):
    # Derive gaps entirely from discordant counts, independently of marginal rates.
    n = {k: v["queries"] for k, v in cells.items()}
    d = {k: v["only_R"] - v["only_L"] for k, v in cells.items()}

    def pooled(keys):
        return F(sum(d[k] for k in keys), sum(n[k] for k in keys))

    def equal(keys):
        return sum(F(d[k], n[k]) for k in keys) / len(keys)

    fixed = {k for k in cells if k.startswith(("cue+", "loop", "needle", "skip+"))}
    drawn = {k for k in cells if k.endswith("-drawn")}
    breaks = fixed | drawn
    rest = cells.keys() - breaks
    check((len(fixed), len(drawn), len(rest)) == (4, 2, 12), "wrong partition")
    a, b = pooled(rest), pooled(breaks)
    expected = {"observed": (a, b), "fixed only": (a, pooled(fixed)),
                "drawn only": (a, pooled(drawn)), "equal within groups": (equal(rest), equal(breaks))}
    for key in cells:
        expected["omit " + key] = pooled(rest - {key}), pooled(breaks - {key})
    signs = {}
    for label, ends in (("rest", [b]), ("both", [F(d[k], n[k]) for k in breaks])):
        corners = list(product([F(d[k], n[k]) for k in rest], ends))
        gaps = [1664 * u + 536 * v for u, v in corners]
        attainable = {int(g > 0) - int(g < 0) for g in gaps}
        if {-1, 1} <= attainable:
            attainable.add(0)
        signs["min " + label] = " ".join(map(str, sorted(attainable)))
        for op in (min, max):
            # A single attaining corner must also bound all others at both endpoints.
            best = op(corners, key=sum)
            check(all(best[i] == op(c[i] for c in corners) for i in (0, 1)), "loose bounds")
            expected[op.__name__ + " " + label] = best
    for row in rows:
        label = row["scenario"]
        verify_roots(row, *expected.pop(label))
        check(row["possible_signs_at_536_of_2200"] == signs.get(label, ""), "wrong sign range")
        if label in ("fixed only", "drawn only"):
            removed = drawn if label == "fixed only" else fixed
            check(F(row["after_deletion"]) == pooled(cells.keys() - removed), "wrong subgroup deletion")
        elif label.startswith("omit "):
            key = label.removeprefix("omit ")
            check(F(row["after_deletion"]) == F(sum(d.values()) - d[key], 2200 - n[key]),
                  "wrong deletion")
        else:
            check(not row["after_deletion"], "unexpected deletion")
    check(not expected, "missing scenarios")


def article(scenarios):
    primary = [r for r in scenarios if r["setting"] == "B4-joint" and r["scenario"] == "observed"]
    check(len(primary) == 1, "missing eligible primary")
    values = [round(100 * F(primary[0][field]), 1) for field in ("at_536_of_2200", "rest_gap")]
    check(values == [F(-95, 10), F(17, 10)], "article reversal did not reproduce")


def deletion_bound(families, cells):
    control = cells["control"]
    check(control["families"] == families and control["only_L"] == control["only_R"] == 0,
          "each family must contribute a tied control")
    support = [c for c in cells.values() if c["only_R"]]
    check(all(c["queries"] == c["families"] for c in support),
          "a family could contribute multiple triplet-only answers in one condition")
    n = sum(c["queries"] for c in cells.values())
    net = sum(c["only_R"] - c["only_L"] for c in cells.values())
    check(net > len(support), "cannot guarantee a positive numerator")
    # Removing i triplet-only queries removes at least i + 1 queries including the control.
    return min(F(net - i, n - 1 - i) for i in range(len(support) + 1))


def check_coverage(data):
    primary, = [b for b in data["budgets"] if b["reading"] == "strict" and b["budget"] == [4, 0.5]]
    recall = primary["recall"]
    families = recall[TOTAL]["families"]
    check(families == recall[TOTAL]["clusters"] == 307, "unexpected target coverage")
    rest = {k: recall[PREFIX + k] for k in REST}
    check(deletion_bound(families, rest) == F(23, 1658), "family deletion bound changed")


def verify(data, counts, scenarios):
    settings = {"usual": (240, 0, "unmatched", data["own_rules"]["recall_test"])}
    for index, budget in enumerate(((0.5, 0.05), (1, 0.1), (2, 0.2), (4, 0.5)), 1):
        for reading, label in (("strict", "joint"), ("user", "other")):
            entry, = [v for v in data["budgets"] if tuple(v["budget"]) == budget
                      and v["reading"] == reading]
            status = "within" if entry["tolerance"]["all_within"] else "failed"
            settings[f"B{index}-{label}"] = (entry["rule"]["L"], entry["rule"]["R"] - 72,
                                            status, entry["recall"])
    check(set(settings) == {r["setting"] for r in counts}, "wrong settings")
    check({s for s in settings if settings[s][2] != "failed"} == {r["setting"] for r in scenarios},
          "wrong eligible settings")
    for name, (h, k, status, recall) in settings.items():
        cells = {key.split(" / ")[1]: v for key, v in recall.items() if key.startswith("present 30 / ")}
        remaining = set(cells)
        total = recall["present 30"]
        for field in ("queries", "only_L", "only_R"):
            check(sum(v[field] for v in cells.values()) == total[field], "wrong paired total")
        for r in counts:
            if r["setting"] != name:
                continue
            key = r["condition"]
            remaining.remove(key)
            cell = cells[key]
            group = ("drawn" if key.endswith("-drawn") else "fixed"
                     if key.startswith(("cue+", "loop", "needle", "skip+")) else "rest")
            check((int(r["H"]), int(r["k"]), r["original_risk"], r["group"]) ==
                  (h, k, status, group), "wrong rule or group")
            check((int(r["queries"]), int(r["pair_only"]), int(r["triplet_only"])) ==
                  (cell["queries"], cell["only_L"], cell["only_R"]), "wrong margins")
            for column, e in (("pair", "L"), ("triplet", "R")):
                # The nearest integer is unique if half a rounding unit spans < 0.5 counts.
                projected = F(str(cell[e])) * cell["queries"] / 100
                check(abs(projected - int(r[column])) <= F(cell["queries"], 20000) < F(1, 2),
                      "integer outside the rounding band")
        check(not remaining, "missing count rows")
        if status != "failed":
            audit(cells, [r for r in scenarios if r["setting"] == name])


if __name__ == "__main__":
    raw = SOURCE.read_bytes()
    check(hashlib.sha256(raw).hexdigest() == SHA256, "0803 checksum mismatch")
    with open(sys.argv[1], newline="") as counts_file, open(sys.argv[2], newline="") as scenarios_file:
        scenarios = list(csv.DictReader(scenarios_file))
        data = json.loads(raw)
        verify(data, list(csv.DictReader(counts_file)), scenarios)
        check_coverage(data)
        article(scenarios)
    print("Paired margins, condition counts, settings, omissions, bounds, family coverage and crossings agree.")
