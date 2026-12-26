"""1250. Check trace order, both suppressions, fits, hit identity and winners."""

from collections import Counter, defaultdict
from dataclasses import dataclass
from math import floor

import boundary_hits as edge
from boundary_hits import FPS, HOP, WIDTH, Fit, entries, require, totals


@dataclass(frozen=True)
class Line:
    name: str
    window: int
    playback: str
    speed: float
    offset: float
    hits: int
    first: float
    last: float

    def normalized(self, periods):
        shift = periods * WIDTH
        return (self.window - periods, self.playback, self.speed, self.hits,
                self.first - shift, self.last - shift, self.offset + self.speed * shift)


def read(stream, expected):
    tag, values = next(stream)
    require(tag == expected, f'expected {expected}, found {tag}')
    return values


def measure(stream, args, shifted):
    f = Fit(*args)
    f.points = read(stream, '@points')
    require(f.points[0] == f.hop, 'analysis hop')
    f.codes = []
    tag, values = next(stream)
    while tag == '@bins2':
        hit = read(stream, '@hit')
        f.add(*hit)
        f.codes.append((*values, hit[5], hit[6]))
        tag, values = next(stream)
    while tag == '@line':
        grid, window, ids = values
        require((grid, window) not in f.lines and len(set(ids)) == len(ids), 'repeated IDs')
        f.lines[grid, window] = frozenset(ids)
        tag, values = next(stream)
    require(tag == '@measured', 'missing measurement')
    f.verify(values, shifted)
    return f


def fitted(stream, chain, shifted):
    args = read(stream, '@fit')
    fit = measure(stream, args, shifted)
    fit.chain = chain
    start = int(max(chain[0].first/FPS - 10, 0)*8000)
    end = min(int((chain[-1].last/FPS + 10)*8000), 288000)
    require((fit.start, fit.end) == (start, end), 'chain margins')
    origin = read(stream, '@control')
    require(origin == [start - start % fit.hop, end], 'control span')
    fit.control = measure(stream, origin + args[2:], shifted)
    return fit


def query(stream, shifted, plays, stats):
    rungs = {}
    tag, values = next(stream)
    while tag == '@rung':
        rung = tuple(values)
        points = read(stream, '@points')
        bins = read(stream, '@bins')
        require(rung not in rungs and points[0] == floor(HOP/rung[1] + .5), 'ladder')
        rungs[rung] = points, bins
        tag, values = next(stream)
    require(set(rungs) == {(p, .92 + i*.004) for p in edge.PLAYBACK for i in range(41)},
            'rung coverage')
    proposed, selected = [], []
    while tag == '@proposed':
        proposed.append(tuple(values))
        tag, values = next(stream)
    lines = []
    while tag == '@candidate':
        lines.append(Line(*values))
        tag, values = next(stream)
    while tag == '@selected':
        selected.append(tuple(values))
        tag, values = next(stream)
    require(len(set(proposed)) == len(proposed) and set(selected) <= set(proposed),
            'first suppression')
    stats['proposed'] += len(proposed)
    stats['first_suppressed'] += len(proposed) - len(selected)
    fits = {}
    while tag == '@chain':
        name, ids = values
        chain = [lines[i] for i in ids]
        require(tuple(ids) not in fits and all(l.name == name for l in chain), 'fit identity')
        fits[tuple(ids)] = fitted(stream, chain, shifted)
        tag, values = next(stream)
    require(list(fits) == [ids for ids in selected if sum(lines[i].hits for i in ids) >= 10],
            'candidate threshold')
    stats['refined'] += len(fits)
    stats['empty'] += sum(not f.first for f in fits.values())
    kept = []
    while tag == '@keep':
        name, ids, *fields = values
        f = fits.pop(tuple(ids))
        require(name == f.chain[0].name, 'asset changed')
        seg = f.segment(fields, shifted)
        if seg:
            kept.append((name, seg, f))
        else:
            stats['weak'] += 1
        tag, values = next(stream)
    require((tag, values) == ('@end', []), 'incomplete search')
    stats['suppressed'] += sum(bool(f.first) for f in fits.values())
    stats['reported'] += len(kept)
    return rungs, lines, proposed, selected, edge.bind(kept, plays)


def fingerprint(points, start, periods):
    hop, count, origin, peaks, pairs = points
    return (hop, count, origin + 64*(start - periods*80000), peaks), pairs


def discovery(observation, name, periods):
    _, lines, proposed, selected, fits = observation
    distinct = [line.normalized(periods) for line in lines if line.name == name]

    def chains(groups):
        return [tuple(lines[i].normalized(periods) for i in ids)
                for ids in groups if lines[ids[0]].name == name]

    return distinct, chains(proposed), chains(selected), fits.get(name, [])


def identity(f, periods, ids):
    # The index stores hash and posting frame, not the original reference pair.
    def key(i):
        hit = f.hits[i]
        points = tuple((p.start - periods*80000, p.end - p.start, p.sample - periods*80000)
                       for p in (hit.anchor, hit.target))
        return points, f.codes[i]
    return Counter(key(i) for i in ids)


def tied(f, grid):
    bins = defaultdict(list)
    for h in f.hits:
        bins[int((h.frame + grid*WIDTH/2)/WIDTH)].append(h.deviation)
    for values in bins.values():
        values.sort()
        best = ties = end = 0
        for start, x in enumerate(values):
            while end < len(values) and values[end] - x <= 2:
                end += 1
            if end - start > best:
                best, ties = end - start, 1
            elif end - start == best:
                ties += 1
        if best >= 3 and ties > 1:
            return True
    return False


def geometry(f, periods):
    return f.playback, f.speed, f.pivot - periods*WIDTH, f.reference


def aligned(a, b):
    # Equivalent straight lines can have different pivots. Check both ends.
    return (a.playback == b.playback and
            all(abs(a.reference + a.speed*(x - a.pivot)
                    - (b.reference + b.speed*(x + WIDTH - b.pivot))) <= 1e-8
                for x in (0, 2250)))


def compare(a, b, grid):
    pair = (a, b)
    lines = [f.second if grid else f.first for f in pair]
    (w, h), (v, k) = map(totals, lines)
    selected = [identity(f, p, entries(lines[p])) for p, f in enumerate(pair)]
    near = [identity(f, p, range(len(f.hits))) for p, f in enumerate(pair)]
    (peaks, pairs), (other, hashes) = [fingerprint(f.points, f.start, p)
                                      for p, f in enumerate(pair)]
    return dict(hits=h != k, windows=w != v, counts=(h, w) != (k, v),
                early=h, late=k, delta=k-h, peaks=peaks != other, pairs=pairs != hashes,
                near=near[0] != near[1], winners=selected[0] != selected[1],
                common=(selected[0] & selected[1]).total(),
                equal_changed=h == k and selected[0] != selected[1],
                tied=any(tied(f, grid) for f in pair),
                lines={i: len(run) for i, run in lines[0].items()} !=
                      {i-1: len(run) for i, run in lines[1].items()})
