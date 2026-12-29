"""Ordinary file nominations. Input consists only of search and decode observations."""
from dataclasses import dataclass
from itertools import groupby
import math


@dataclass(frozen=True)
class Line:
    file: int
    order: int
    hits: int
    grade: str
    windows: frozenset
    coupled: bool
    speed: float
    offset: float | None  # Reference samples at query sample zero, absent for unrefined chains.
    duration: int


def run(windows):
    # Return length and start, breaking length ties toward earlier windows.
    spans = [list(group) for _, group in groupby(enumerate(sorted(windows)),
                                                 lambda item: item[1] - item[0])]
    return max(((len(s), s[0][1]) for s in spans), key=lambda x: x[0], default=(0, 0))


def primary(lines):
    return min((c for c in lines if c.grade == 'Confident'),
               key=lambda c: (-c.hits, run(c.windows)[1], c.order), default=None)


def rank(c, lines):
    choices = []
    for a in lines:
        if a.file == c.file or a.grade not in ('Confident', 'Possible'):
            continue
        length, start = run(c.windows & a.windows)
        if length >= 2:
            choices.append((-length, -a.hits, start, a.file, a.order))
    return sorted(choices)


def crop(c, a, query, length, start):
    lo = max([80000 * start, 0] + [-d.offset / d.speed for d in (c, a)])
    hi = min([80000 * (start + length), query] +
             [(d.duration - d.offset) / d.speed for d in (c, a)])
    # Inward rounding on the decoded query clock, before counting 256-sample steps.
    first = math.ceil(lo)
    steps = max(0, min(960, (math.floor(hi) - first) // 256))
    return first, steps


def nominate(lines, query):
    results = {}
    for c in lines:
        if c.grade != 'Confident':
            continue
        choices = rank(c, lines)
        if not choices:
            results[c.order] = None
            continue
        neg_length, _, start, _, order = choices[0]
        a = lines[order]
        first, steps = crop(c, a, query, -neg_length, start)
        results[c.order] = dict(order=order, length=-neg_length, start=start,
                                first=first, steps=steps, coupled=c.coupled and a.coupled,
                                ties=[sum(row[:k] == choices[0][:k] for row in choices) > 1
                                      for k in range(1, 5)])
    return results
