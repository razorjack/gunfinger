"""1270. Reconstruct the fitted matcher's first pass without running refinement."""

from collections import Counter
from dataclasses import dataclass, replace
from itertools import combinations
from math import floor

from period_hits import Line, require

LADDER = [(p, .92 + .004*i) for p in ('Turntable', 'KeyLocked') for i in range(41)]


def rung(line):
    return line.playback, line.speed


def group(speed):
    if speed == 1:
        return 'unit'
    return 'divides' if 80000 % floor(128/speed + .5) == 0 else 'remainder'


def neighbour(speed):
    return abs(abs(speed-1)-.004) < 1e-12


def centre(line):
    return (line.first + line.last)/2


def at(line, frame):
    return line.speed*frame + line.offset


def translate(line, periods):
    frames = periods*625
    return replace(line, window=line.window+periods, first=line.first+frames,
                   last=line.last+frames, offset=line.offset-line.speed*frames)


def equivalent(a, b):
    return (len(a) == len(b) and all(
        (x.name, x.window, rung(x), x.hits) == (y.name, y.window, rung(y), y.hits)
        and max(abs(x.first-y.first), abs(x.last-y.last), abs(x.offset-y.offset)) <= 1e-8
        for x, y in zip(a, b)))


def clusters(postings, window, playback, speed):
    """Include subthreshold maxima and preserve ordinary f64 accumulation."""
    hits = sorted((ref-frame, frame/speed) for _, frame, ref in postings)
    candidates = []
    end = best = 0
    for start, (offset, _) in enumerate(hits):
        while end < len(hits) and hits[end][0]-offset <= 2:
            end += 1
        best = max(best, end-start)
        if end-start >= 3:
            candidates.append((start, end))
    chosen, lines = [], []
    for start, end in sorted(candidates, key=lambda pair: pair[0]-pair[1]):
        if any(start < b and a < end for a, b in chosen):
            continue
        chosen.append((start, end))
        times = []
        total = 0.
        for offset, frame in hits[start:end]:
            total += offset
            times.append(frame)
        lines.append(Line('0.wav', window, playback, speed, total/(end-start),
                          end-start, min(times), max(times)))
        if len(lines) == 3:
            break
    return best, lines


def distinct(raw):
    kept, displaced = [], {}
    for line in sorted(raw, key=lambda x: (x.name, x.window, -x.hits)):
        t = centre(line)
        for other in kept:
            if ((line.name, line.window) == (other.name, other.window)
                    and abs(at(other, t)-at(line, t)) <= 4):
                displaced[line] = other
                break
        else:
            kept.append(line)
    return kept, displaced


def failures(a, b):
    gap = b.window - a.window
    t = centre(b)
    errors = []
    if not 1 <= gap <= 3:
        errors.append('distance')
    if abs(a.speed-b.speed) > 1.5*.004:
        errors.append('speed')
    if gap > 1 and min(a.hits, b.hits) < 10:
        errors.append('weak_gap')
    if abs(at(a, t)-at(b, t)) > 4 + .004*abs(t-centre(a)):
        errors.append('time')
    return errors


def edges(lines):
    return [(a, b) for a, b in combinations(sorted(lines, key=lambda x: x.window), 2)
            if a.name == b.name and not failures(a, b)]


def weight(lines, ids):
    return sum(lines[i].hits for i in ids)


@dataclass
class Search:
    lines: list
    proposed: list
    selected: list
    ties: Counter

    def chains(self, name):
        return [[self.lines[i] for i in ids] for ids in self.proposed
                if self.lines[ids[0]].name == name]


def discover(lines):
    scores, previous, ties = [], [], Counter()
    for i, line in enumerate(lines):
        options = [j for j in reversed(range(i)) if lines[j].name == line.name
                   and not failures(lines[j], line)]
        pred = max(options, key=scores.__getitem__, default=None)
        previous.append(pred)
        scores.append(line.hits + (scores[pred] if pred is not None else 0))
        if pred is not None and sum(scores[j] == scores[pred] for j in options) > 1:
            ties['predecessor'] += 1
    ends = sorted(range(len(lines)), key=lambda i: (lines[i].name, -scores[i]))
    taken, proposed = set(), []
    for n, end in enumerate(ends):
        if n and lines[end].name == lines[ends[n-1]].name and scores[end] == scores[ends[n-1]]:
            ties['end'] += 1
        chain = []
        while end is not None and end not in taken:
            taken.add(end)
            chain.append(end)
            end = previous[end]
        if len(chain) >= 2:
            proposed.append(tuple(reversed(chain)))
    proposed.sort(key=lambda ids: -weight(lines, ids))
    selected = []
    for ids in proposed:
        a, b = lines[ids[0]], lines[ids[-1]]
        if not any(lines[x[0]].name == a.name and lines[x[0]].first/62.5 < b.last/62.5
                   and a.first/62.5 < lines[x[-1]].last/62.5 for x in selected):
            selected.append(ids)
    return Search(lines, proposed, selected, ties)


def verify(lines, proposed, selected):
    search = discover(lines)
    require(search.proposed == proposed and search.selected == selected, 'chain reconstruction')
    return search


def transplant(receiver, donor, periods):
    """The matcher merges in ladder order, irrespective of execution order."""
    lines = [x for x in receiver if not neighbour(x.speed)]
    lines.extend(translate(x, periods) for x in donor if neighbour(x.speed))
    lines.sort(key=lambda x: LADDER.index(rung(x)))
    return discover(distinct(lines)[0])
