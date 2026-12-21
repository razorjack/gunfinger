"""0990. Exact audible blocks on a common clock, no audio retrieval."""
import json
from pathlib import Path

FAMILIES = (("abacad", "acabad"), ("efgehi", "efgejk"))
FIGURE = Path("docs/publication/figures/data/fig4-mix/mix.json")


def evidence(query, candidate, others):
    """Any aligned pair, a distinctive block in a pair, a distinctive run."""
    pair = block = order = False
    for start in range(len(query)):
        for offset in range(len(candidate)):
            for step, token in enumerate(candidate[offset:]):
                if start + step >= len(query) or token not in query[start + step]:
                    break
                if step:
                    pair = True
                    run = candidate[offset:offset + step + 1]
                    block |= any(all(t not in r for r in others) for t in run)
                    order |= all(run not in r for r in others)
    return pair, block, order


def cases(a, b):
    for source, other in ((a, b), (b, a)):
        for length in (2, 3, 4):
            for start in range(len(source) - length + 1):
                q = source[start:start + length]
                yield "present", q, {source}, (a, b)
                yield "absent", q, {source}, (other,)
                yield "mask", q[:1] + "-" + q[2:], {source}, (a, b)
    for i in range(4):
        for j in range(4):
            q = [set(p) for p in zip(a[i:i+3], b[j:j+3])]
            yield "both", q, {a, b}, (a, b)
    # A third edit borrows four blocks. Neither indexed source plays.
    yield "edit", a[:4] + "xy", set(), (a, b)
    # Two unindexed decks alternating audible blocks reconstruct A.
    left = a[0] + "x" + a[2] + "x"
    right = "y" + a[1] + "y" + a[3]
    yield "splice", [set(p) for p in zip(left, right)], set(), (a, b)


def score(a, b):
    totals = {}
    for arm, query, truth, index in cases(a, b):
        row = totals.setdefault(arm, [0, 0, *([0] * 6)])
        row[0] += 1
        row[1] += len(truth.intersection(index))
        for ref in index:
            for rule, named in enumerate(evidence(query, ref, set(index) - {ref})):
                row[2 + 2 * rule + (ref not in truth)] += named
    return totals


def describe():
    detections = json.loads(FIGURE.read_text())["detections"]
    possible, = [d for d in detections if d["level"] == "possible"]
    for d in detections:
        if d["start_seconds"] <= possible["start_seconds"] and d["end_seconds"] >= possible["end_seconds"]:
            hits = dict(d["second_pass"])
            if sum(hits.values()) != d["hits"]:
                raise ValueError("second pass does not reconcile")
            print(d["level"], d["track"], d["hits"], len(hits),
                  [(w, hits.get(w, 0)) for w, _ in possible["second_pass"]])


if __name__ == "__main__":
    describe()
    for family in FAMILIES:
        print(family)
        for arm, counts in score(*family).items():
            print(arm, *counts)
