"""1260. Check the 1250 measurements on shorter queries, including unreported fits."""

from collections import Counter
from dataclasses import dataclass, field
from math import floor

import period_hits as trace
from boundary_hits import FPS, HOP, WIDTH, PLAYBACK, bind, passes, totals
from shared_signals import HZ, require


@dataclass
class File:
    proposed: int = 0
    selected: int = 0
    fits: list = field(default_factory=list)
    reported: list = field(default_factory=list)
    weak: int = 0
    suppressed: int = 0

    def stage(self):
        if self.reported:
            return 'reported'
        if self.weak:
            return 'below_floor'
        if self.suppressed:
            return 'suppressed'
        if self.fits:
            return 'empty'
        if self.selected:
            return 'below_refinement'
        return 'first_suppression' if self.proposed else 'no_chain'

    def counts(self):
        return Counter(proposed=self.proposed, first_suppressed=self.proposed-self.selected,
                       below_refinement=self.selected-len(self.fits), fits=len(self.fits),
                       empty=sum(not f.first for f in self.fits), suppressed=self.suppressed,
                       weak=self.weak, reported=len(self.reported))


def measure(stream, chain, shifted, duration):
    args = trace.read(stream, '@fit')
    fit = trace.measure(stream, args, shifted)
    fit.chain = chain
    start = int(max(chain[0].first/FPS - 10, 0)*HZ)
    end = min(int((chain[-1].last/FPS + 10)*HZ), duration*HZ)
    require((fit.start, fit.end) == (start, end), 'chain margins')
    origin = trace.read(stream, '@control')
    require(origin == [start - start % fit.hop, end], 'control span')
    fit.control = trace.measure(stream, origin + args[2:], shifted)
    return fit


def query(stream, shifted, duration, members, plays):
    files = {f'{i}.wav': File() for i in range(len(members))}
    tag, values = next(stream)
    rungs = set()
    while tag == '@rung':
        rung = tuple(values)
        points = trace.read(stream, '@points')
        trace.read(stream, '@bins')
        require(rung not in rungs and points[0] == floor(HOP/rung[1] + .5), 'ladder')
        rungs.add(rung)
        tag, values = next(stream)
    require(rungs == {(p, .92 + i*.004) for p in PLAYBACK for i in range(41)}, 'rung coverage')
    proposed, selected, lines = [], [], []
    while tag == '@proposed':
        proposed.append(tuple(values))
        tag, values = next(stream)
    while tag == '@candidate':
        line = trace.Line(*values)
        require(line.name in files, 'unknown asset')
        lines.append(line)
        tag, values = next(stream)
    while tag == '@selected':
        selected.append(tuple(values))
        tag, values = next(stream)
    require(len(set(proposed)) == len(proposed) and len(set(selected)) == len(selected)
            and set(selected) <= set(proposed), 'first suppression')
    for ids in proposed:
        require(ids and all(0 <= i < len(lines) for i in ids)
                and len({lines[i].name for i in ids}) == 1, 'chain membership')
        file = files[lines[ids[0]].name]
        file.proposed += 1
        file.selected += ids in selected
    fits = {}
    while tag == '@chain':
        name, ids = values
        chain = [lines[i] for i in ids]
        require(tuple(ids) not in fits and chain[0].name == name, 'fit identity')
        f = measure(stream, chain, shifted, duration)
        fits[tuple(ids)] = f
        files[name].fits.append(f)
        tag, values = next(stream)
    require(list(fits) == [ids for ids in selected if sum(lines[i].hits for i in ids) >= 10],
            'candidate threshold')
    kept = []
    while tag == '@keep':
        name, ids, *fields = values
        f = fits.pop(tuple(ids))
        require(name == f.chain[0].name, 'asset changed')
        seg = f.segment(fields, shifted)
        if seg:
            kept.append((name, seg, f))
        else:
            files[name].weak += 1
        tag, values = next(stream)
    require((tag, values) == ('@end', []), 'incomplete search')
    for f in fits.values():
        files[f.chain[0].name].suppressed += bool(f.first)
    for name, reported in bind(kept, plays).items():
        files[name].reported = reported
    return dict(zip(members, files.values(), strict=True))


def grids(f, shifted):
    return (f.first, f.second) if shifted else (f.first,)


def strong(f, shifted):
    return any(map(passes, grids(f, shifted)))


def phase(a, b):
    return a.hop == b.hop and (b.start-a.start-10*HZ) % a.hop == 0


def winners(f, shifted, period):
    return [{w-period: trace.identity(f, period, ids) for w, ids in lines.items()}
            for lines in grids(f, shifted)]


def shortfall(f, passing, shifted):
    # Inspect only grids which actually qualified at the other placement.
    reasons = set()
    for lines, other in zip(grids(f, shifted), grids(passing, shifted), strict=True):
        if passes(other):
            w, h = totals(lines)
            reasons.add('both' if w < 3 and h < 240 else 'hits' if h < 240 else 'windows')
    require(reasons and not strong(f, shifted), 'expected a decision change')
    return '+'.join(sorted(reasons))


def compare(left, right, shifted, early, late, onset):
    """Keep local threshold crossings distinct from report transitions."""
    change = early != late
    result = Counter(pairs=1, changed=change)
    result[f'stages/{left.stage()}/{right.stage()}'] += 1
    if change:
        result[f'changed/{left.stage()}/{right.stage()}'] += 1
    if len(left.fits) != 1 or len(right.fits) != 1:
        result['multiple'] += max(len(left.fits), len(right.fits)) > 1
        result['unpaired_change'] += change
        return result
    a, b = left.fits[0], right.fits[0]
    ca, cb = a.control, b.control
    both = bool(left.reported and right.reported)
    actual = strong(a, shifted), strong(b, shifted)
    control = strong(ca, shifted), strong(cb, shifted)
    crossing = actual[0] != actual[1]
    require(not both or actual == (early, late), 'file and fit differ')
    same = trace.aligned(a, b)
    moved = not phase(a, b)
    chain = [l.normalized(0) for l in a.chain] == [l.normalized(1) for l in b.chain]
    clear = all(f.start + 1024 + 12*HOP <= onset + p*10*HZ and
                f.end >= onset + (p*10+15)*HZ + 1024 + 12*HOP
                for p, f in enumerate((a, b)))
    # Require the early analysis to be untouched and a silent extension on the late fit.
    isolated = (same and moved and phase(ca, cb) and a.hop == b.hop == HOP and clear
                and a.start == ca.start and b.start > cb.start)
    recovered = (isolated and control == (actual[0], actual[0])
                 and winners(a, shifted, 0) == winners(ca, shifted, 0) == winners(cb, shifted, 1))
    result.update(singles=1, both_reported=both, equivalent=same, same_chain=chain,
                  phase_change=moved, isolated=isolated, restored=bool(recovered),
                  local_change=crossing, local_only=crossing and not change,
                  control_change=control[0] != control[1],
                  control_introduced=not crossing and control[0] != control[1],
                  control_resolved=crossing and control[0] == control[1],
                  recovered_local=crossing and recovered)
    for i, (x, y) in enumerate(zip(grids(a, shifted), grids(b, shifted), strict=True)):
        (w, h), (v, k) = totals(x), totals(y)
        result.update({f'g{i}/{key}': value for key, value in dict(
            early=h, late=k, lost=h > k, gained=h < k, windows=w != v,
            pass_change=passes(x) != passes(y)).items()})
    if change:
        result.update(single_change=1, changed_reported=both, changed_chain=not chain,
                      changed_fit=not same, changed_phase=moved, changed_isolated=isolated,
                      changed_restored=both and recovered, changed_same_chain=both and recovered and chain,
                      changed_exact=both and recovered and trace.geometry(a, 0) == trace.geometry(b, 1))
    if crossing:
        why = shortfall(a, b, shifted) if actual[1] else shortfall(b, a, shifted)
        direction = 'gain' if actual[1] else 'loss'
        outcome = 'changed' if change else 'unchanged'
        result[f'local/{outcome}/{left.stage()}/{right.stage()}/{direction}/{why}'] += 1
        if both:
            result[f'{direction}/{why}'] += 1
            if recovered:
                result[f'{direction}/restored'] += 1
    return result
