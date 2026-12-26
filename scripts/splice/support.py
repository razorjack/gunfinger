"""1290. Recount each reported alignment with and without crossing anchors."""

from collections import defaultdict
from dataclasses import dataclass
from math import floor
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'analysis'))
from boundary_hits import HZ, WIDTH, entries, passes, require, totals


@dataclass(frozen=True)
class Passage:
    left: int
    right: int
    last: bool

    @property
    def edge(self):
        return self.left if self.last else self.right

    def inside(self, point):
        return self.left <= point.start and point.end <= self.right

    def distance(self, sample):
        return sample - self.edge if self.last else self.edge - sample


def passage(q, phase, period):
    last = q['kind'] == 'before'
    require(q['length'] == 15 and q['kind'] in ('before', 'after')
            and q['start'] == (33 if last else 54)*HZ
            and q['shared_samples'] == 12*HZ
            and q['shared_start'] == q['onset'] + (3*HZ if last else 0)
            and q['onset'] in (16000, 55936) and phase in (0, 64) and period in (0, 1),
            'partial layout')
    left = q['shared_start'] + phase + period*10*HZ
    return Passage(left, left + 12*HZ, last)


def select(fit, grid, exclude):
    # Traverse right endpoints. The earliest maximum has the same left
    # endpoint as the core's first longest run. Compare exact ID sets.
    bins = defaultdict(list)
    for i, hit in enumerate(fit.hits):
        if exclude is None or not hit.anchor.crosses(exclude):
            w = floor((hit.frame + grid*WIDTH/2) / WIDTH)
            bins[w].append((hit.deviation, i))
    lines = {}
    ties = []
    for w, values in sorted(bins.items()):
        values.sort()
        start = best = size = count = 0
        for end, (residual, _) in enumerate(values, 1):
            while residual - values[start][0] > 2:
                start += 1
            if end - start > size:
                best, size, count = start, end - start, 1
            elif end - start == size:
                count += 1
        if size >= 3:
            lines[w] = frozenset(i for _, i in values[best:best+size])
            if count > 1:
                ties.append(w)
    require(lines == fit.select(grid, exclude), 'run disagreement')
    return lines, ties


def span(values):
    return [min(values), max(values)] if values else []


def support(hits, copy):
    anchors = {h.anchor for h in hits}
    targets = {h.target for h in hits}
    pairs = {(h.anchor, h.target) for h in hits}
    crossing = [h for h in hits if h.anchor.crosses(copy.edge)]
    frames = {h.anchor.start for h in crossing}
    internal = [h for h in hits if copy.inside(h.anchor) and copy.inside(h.target)]
    return dict(n=len(hits), peaks=len(anchors), frames=len({p.start for p in anchors}),
                targets=len(targets), pairs=len(pairs), cross=len(crossing),
                cross_frames=len(frames), cross_peaks=len({h.anchor for h in crossing}),
                cross_targets=len({h.target for h in crossing}),
                exact=(len(hits) == len(crossing) == len(pairs) == 4
                       and len(frames) == 1 and len(anchors) == len(targets) == 2),
                internal=len(internal), inside=sum(copy.inside(h.anchor) for h in hits),
                target_inside=sum(copy.inside(h.target) for h in hits),
                target_cross=sum(h.target.crosses(copy.edge) for h in hits),
                target_time=sum(copy.left <= h.target.sample < copy.right for h in hits),
                beyond=sum(copy.distance(h.anchor.end if copy.last else h.anchor.start) <= 0
                           for h in hits),
                sample=span([copy.distance(p.sample) for p in anchors]),
                start=span([copy.distance(p.start) for p in anchors]),
                end=span([copy.distance(p.end) for p in anchors]))


def reason(lines):
    windows, hits = totals(lines)
    if passes(lines):
        return 'pass'
    if windows < 3:
        return 'both' if hits < 240 else 'windows'
    return 'hits'


def recount(fit, grid, copy):
    before, ties = select(fit, grid, None)
    after, reties = select(fit, grid, copy.edge)
    require(before == (fit.first if grid == 0 else fit.second), 'recorded winners')
    require(all(w in before and len(ids) <= len(before[w]) for w, ids in after.items()),
            'exclusion increased support')

    def describe(lines):
        return [dict(w=w, **support([fit.hits[i] for i in ids], copy))
                for w, ids in lines.items()]

    return dict(grid=grid, before=describe(before), after=describe(after),
                was=reason(before), now=reason(after), ties=ties, reties=reties,
                replacements=len(entries(after) - entries(before)))


def segment(fit, shifted, copy):
    seen = {}
    for h, codes in zip(fit.hits, fit.codes, strict=True):
        for p, code in zip((h.anchor, h.target), codes[:2], strict=True):
            require(p.index < fit.points[1] and seen.setdefault(p.index, (p, code)) == (p, code),
                    'inconsistent point')
        require(abs(h.frame*128 - h.anchor.sample) <= 1e-8, 'sample origin')
    return dict(start=fit.start, end=fit.end, speed=fit.speed, hop=fit.hop,
                playback=fit.playback, all=support(fit.hits, copy),
                grids=[recount(fit, g, copy) for g in range(1 + shifted)])


def outcome(segments):
    grids = [g for seg in segments for g in seg['grids']]
    passing = [g for g in grids if g['was'] == 'pass']
    remaining = [g for g in grids if g['now'] == 'pass']
    require(all(g['was'] == 'pass' for g in remaining), 'new passing grid')
    return dict(passing=len(passing), remaining=len(remaining),
                loss=bool(passing and not remaining),
                reasons=sorted({g['now'] for g in passing if g['now'] != 'pass'}))
