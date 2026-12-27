"""Reweight historical 30 s recall from the pinned 0803 aggregate only."""

import csv
import hashlib
import json
import sys
from dataclasses import dataclass, fields
from fractions import Fraction
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[2] / "docs/experiments/data/0803-risk-curves.json"
SHA256 = "e3ed753796c625aea533fd15c1efb2193fc662fe7e50af45ac7f0dabf8e720fa"
TOTAL = "present 30"
PREFIX = TOTAL + " / "
FIXED = ("cue+64b-at15s", "loop8bx2-at15s", "needle-skip-2s", "skip+2s-at9s")
DRAWN = ("cue-drawn", "skip2s-drawn")
REST = (
    "bass-kill-26db", "beatmatched--6db", "beatmatched-0db", "blend--6db",
    "broadcast", "clipping-12db", "control", "high-pass-1khz", "key-lock+5pct",
    "pink-noise-snr-0db", "pitch-ride-2pct", "pitch-ride-2pct-throughout",
)
BREAKS = FIXED + DRAWN
ALL = BREAKS + REST
BUDGETS = ((0.5, 0.05), (1, 0.1), (2, 0.2), (4, 0.5))


def require(ok, message):
    if not ok:
        raise ValueError(message)


def recover(n, percent):
    """Invert the original Python round(100.0 * hits / n, 2) without guessing."""
    require(type(n) is int and n > 0, "missing or empty stratum")
    candidates = [i for i in range(n + 1) if round(100.0 * i / n, 2) == percent]
    require(len(candidates) == 1, "inconsistent or ambiguous rounded percentage")
    return candidates[0]


@dataclass(frozen=True)
class Counts:
    n: int
    pair: int
    triplet: int
    pair_only: int
    triplet_only: int

    @property
    def gap(self):
        return Fraction(self.triplet - self.pair, self.n)


def counts(row):
    n = row["queries"]
    p, t = (recover(n, row[e]) for e in "LR")
    a, b = row["only_L"], row["only_R"]
    require(all(type(x) is int and x >= 0 for x in (a, b))
            and 0 <= p - a == t - b and p + b <= n, "inconsistent paired counts")
    if "R_minus_L" in row:
        require(round(100.0 * t / n - 100.0 * p / n, 2) == row["R_minus_L"],
                "inconsistent reported difference")
    return Counts(n, p, t, a, b)


def pool(cells, names):
    require(names and len(set(names)) == len(names), "empty or repeated group")
    return Counts(*(sum(getattr(cells[k], field.name) for k in names)
                    for field in fields(Counts)))


def read_cells(recall):
    names = {k.removeprefix(PREFIX) for k in recall if k.startswith(PREFIX)}
    require(names == set(ALL), "unexpected or missing 30 s condition")
    cells = {k: counts(recall[PREFIX + k]) for k in ALL}
    require(pool(cells, ALL) == counts(recall[TOTAL]), "pool does not reconcile")
    require([pool(cells, group).n for group in (ALL, BREAKS, REST)] == [2200, 536, 1664],
            "unexpected group sizes")
    return cells


def crossing(start, end, level=0):
    """Return the exact share, including endpoints, or an explicit flat/no-root case."""
    if start == end:
        return "all" if start == level else None
    x = Fraction(level - start, end - start)
    return x if 0 <= x <= 1 else None


def mix(start, end, x):
    require(0 <= x <= 1, "weight outside [0,1]")
    return (1 - x) * start + x * end


def passes(entry):
    """The original test tolerance flags used unrounded risks. Check safe margins."""
    require(entry["met"] and entry["reading"] in ("strict", "user"), "invalid calibration")
    tol = entry["tolerance"]
    checks = []
    for kind, ceiling in zip(("related", "other"), entry["budget"]):
        if kind == "related" and entry["reading"] == "user":
            continue
        a, b = (entry["achieved_test"][e][kind] for e in "LR")
        # Four decimals on each risk allow at most 0.0001 error in their gap.
        slack = min(1.5 * ceiling - max(a, b), 0.5 * ceiling - abs(a - b))
        require(abs(slack) > 0.0001, "rounded risks cannot verify tolerance")
        require((slack > 0) == tol[kind]["within"], "inconsistent risk flag")
        checks.append(slack > 0)
    require(all(checks) == tol["all_within"], "inconsistent overall tolerance")
    return all(checks)


def settings(data):
    yield "usual", 240, 0, "unmatched", data["own_rules"]["recall_test"]
    seen = set()
    for entry in data["budgets"]:
        index = BUDGETS.index(tuple(entry["budget"])) + 1
        status = "within" if passes(entry) else "failed"
        name = f'B{index}-' + ("joint" if entry["reading"] == "strict" else "other")
        require(name not in seen and entry["rule"]["R"] == 72 + entry["k"],
                "duplicate or inconsistent setting")
        seen.add(name)
        yield name, entry["rule"]["L"], entry["k"], status, entry["recall"]
    require(len(seen) == 8, "missing budget reading")


def scenarios(cells):
    """Only for usual rules or original budgets within tolerance."""
    base = pool(cells, REST).gap
    breaks = pool(cells, BREAKS).gap
    x = Fraction(536, 2200)
    require(mix(base, breaks, x) == pool(cells, ALL).gap, "mixture mismatch")
    yield "observed", base, breaks
    for group, name in ((FIXED, "fixed only"), (DRAWN, "drawn only")):
        yield name, base, pool(cells, group).gap
    yield "equal within groups", mean(cells, REST), mean(cells, BREAKS)
    for k in ALL:
        yield "omit " + k, pool(cells, without(REST, k)).gap, pool(cells, without(BREAKS, k)).gap
    for extreme in (min, max):
        other = extreme(cells[k].gap for k in REST)
        yield extreme.__name__ + " rest", other, breaks
        yield extreme.__name__ + " both", other, extreme(cells[k].gap for k in BREAKS)


def possible_signs(low, high):
    """Extrema are attained and every intermediate gap is a convex combination."""
    require(low <= high, "reversed bounds")
    return {sign for sign, possible in ((-1, low < 0), (0, low <= 0 <= high), (1, high > 0))
            if possible}


def without(group, name):
    return tuple(k for k in group if k != name)


def mean(cells, group):
    return sum(cells[k].gap for k in group) / len(group)


def analyse(data, out):
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(("setting", "H", "k", "original_risk", "group", "condition",
                     "queries", "pair", "triplet", "pair_only", "triplet_only"))
    sizes = None
    for name, h, k, status, recall in settings(data):
        cells = read_cells(recall)
        current = [c.n for c in cells.values()]
        require(sizes is None or sizes == current, "different denominators across rules")
        sizes = current
        for key, c in cells.items():
            group = "fixed" if key in FIXED else "drawn" if key in DRAWN else "rest"
            writer.writerow((name, h, k, status, group, key, c.n, c.pair, c.triplet,
                             c.pair_only, c.triplet_only))


def report(data, out):
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(("setting", "scenario", "rest_gap", "interrupted_gap", "at_536_of_2200",
                     "at_minus_5", "tie", "at_plus_5", "after_deletion", "possible_signs_at_536_of_2200"))
    for name, _, _, status, recall in settings(data):
        if status == "failed":
            continue
        cells = read_cells(recall)
        cases = list(scenarios(cells))
        endpoints = {label: (a, b) for label, a, b in cases}
        for label, a, b in cases:
            deleted = None
            if label == "fixed only":
                deleted = pool(cells, REST + FIXED).gap
            elif label == "drawn only":
                deleted = pool(cells, REST + DRAWN).gap
            elif label.startswith("omit "):
                deleted = pool(cells, without(ALL, label[5:])).gap
            roots = [crossing(a, b, Fraction(i, 100)) for i in (-5, 0, 5)]
            observed = mix(a, b, Fraction(536, 2200))
            signs = ""
            if label.startswith("min "):
                upper = mix(*endpoints["max " + label[4:]], Fraction(536, 2200))
                signs = " ".join(map(str, sorted(possible_signs(observed, upper))))
            writer.writerow((name, label, a, b, observed, *roots, deleted, signs))


def main():
    require(sys.argv[1:] in (["counts"], ["scenarios"]), "choose counts or scenarios")
    raw = SOURCE.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == SHA256, "0803 checksum mismatch")
    write = analyse if sys.argv[1] == "counts" else report
    write(json.loads(raw), sys.stdout)


if __name__ == "__main__":
    main()
