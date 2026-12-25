"""Paired recording-level comparisons for 1090. One row per target per stratum."""

from collections import Counter
import json
import random
from statistics import median

RULES = ('default', 'shifted')
ARMS = ('remove', 'add', 'copies', 'less', 'more', 'delay', 'codec', 'redraw',
        'remove_fixed', 'add_fixed', 'copies_fixed')
BAND = range(210, 271)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def recording(file):
    return file.split('.')[0]


def validate(row, members):
    for d in row['found']:
        require(d['file'] in members, 'unknown file')
        first = d['hits'] >= 240 and d['windows'] >= 3
        h, w = d['later'] or (0, 0)
        require(first == d['default'] and (first or (h >= 240 and w >= 3)) == d['shifted'],
                'confidence disagrees with counts')


def grids(d, rule):
    yield d['hits'], d['windows']
    if rule == 'shifted' and d['later']:
        yield d['later']


def eligible(d, rule):
    return max((h for h, w in grids(d, rule) if w >= 3), default=0)


def target_fits(row, target):
    return [d for d in row['found'] if d['file'] == target + '.mp3' and d['later'] is not None]


def strength(row, target, rule):
    return max((eligible(d, rule) for d in target_fits(row, target)), default=0)


def choose(candidates, target, rule):
    near = [(abs(h - 240), name) for name, row in candidates.items()
            if (h := strength(row, target, rule)) in BAND]
    return min(near)[1] if near else None


def cause(row, target, rule):
    fits = target_fits(row, target)
    if not fits:
        return 'no_fit'
    if strength(row, target, rule) >= 240:
        return 'pass'
    if any(h >= 240 for d in fits for h, _ in grids(d, rule)):
        return 'windows'
    return 'hits'


def names(row, rule):
    return {d['file'] for d in row['found'] if d[rule]}


def pair(before, after, target, rule, absent):
    a, b = names(before, rule), names(after, rule)
    x, y = {recording(f) for f in a}, {recording(f) for f in b}
    right = set() if absent else {target}
    result = Counter(flip=x != y, replacement=bool(x - y and y - x),
                     file_flip=a != b, copies_only=a != b and x == y,
                     correct_before=bool(x & right), correct_after=bool(y & right),
                     gained=bool((y - x) & right), lost=bool((x - y) & right),
                     wrong_before=len(x - right), wrong_after=len(y - right),
                     wrong_files=len([f for f in b if recording(f) not in right]),
                     wrong_added=len(y - x - right), wrong_lost=len(x - y - right))
    if absent:
        return result
    result[cause(before, target, rule) + '_to_' + cause(after, target, rule)] += 1
    fits = [target_fits(row, target) for row in (before, after)]
    if not all(fits):
        result['lost_fit'] += bool(fits[0])
        result['new_fit'] += bool(fits[1])
        return result
    # Compare the leading original-file fit, even when it loses the third window.
    u, v = (max(group, key=lambda d: d['hits']) for group in fits)
    result.update(both_fit=1, speed=abs(u['speed'] - v['speed']) > 1e-6,
                  playback=u['mode'] != v['mode'], hits=u['hits'] != v['hits'],
                  windows=u['windows'] != v['windows'], later=u['later'] != v['later'],
                  five_percent=abs(u['hits'] - v['hits']) >= .05 * u['hits'])
    return result


def interval(values):
    if min(values) == max(values):
        return [100 * values[0]] * 3
    rng = random.Random(18509)
    n = len(values)
    draws = sorted(sum(rng.choices(values, k=n)) / n for _ in range(5000))
    return [round(x * 100, 2) for x in (sum(values) / n, draws[124], draws[4874])]


def compare(pairs, absent):
    totals, flips = {}, {}
    for rule in RULES:
        rows = [pair(a, b, t, rule, absent) for t, a, b in pairs]
        combined = Counter()
        for row in rows:
            combined.update(row)
        totals[rule] = dict(combined)
        flips[rule] = [int(r['flip']) for r in rows]
        if not absent:
            totals[rule]['net_pp'] = interval([int(r['gained']) - int(r['lost']) for r in rows])
    x, y = flips.values()
    totals['flip_difference_pp'] = interval([b - a for a, b in zip(x, y, strict=True)])
    totals['both_flip'] = sum(a and b for a, b in zip(x, y, strict=True))
    return totals


def regression(rows, rule):
    result = {}
    for label, band in [('below', range(210, 240)), ('above', range(240, 271))]:
        changes = [(strength(b, t, rule) - strength(a, t, rule)) for t, a, b in rows
                   if strength(a, t, rule) in band]
        result[label] = dict(n=len(changes), median=median(changes) if changes else None,
                             up=sum(x > 0 for x in changes), down=sum(x < 0 for x in changes))
    return result


def eligibility(rows, rule):
    hits = [strength(a, t, rule) for t, a, _ in rows]
    return dict(below=sum(210 <= h < 240 for h in hits), above=sum(240 <= h <= 270 for h in hits),
                causes=dict(Counter(cause(a, t, rule) for t, a, _ in rows)))


def summary(groups, results):
    out = {}
    for group, items in groups.items():
        rule = 'default' if group.startswith('long') else 'shifted'
        data = out[group] = {'n': len(items)}
        if not items:
            continue
        def pairs(arm, side, reference='base'):
            return [(t, results[side, reference][name], results[side, arm][name])
                    for t, name in sorted(items.items())]

        base = pairs('redraw', 'present')
        counts = [strength(a, t, rule) for t, a, _ in base]
        data['eligibility'] = {r: eligibility(base, r) for r in RULES}
        data.update(near=sum(h in BAND for h in counts), below=sum(210 <= h < 240 for h in counts),
                    within_ten=sum(abs(h - 240) <= 10 for h in counts),
                    adequate=len(items) >= 30 and sum(210 <= h < 240 for h in counts) >= 8
                    and sum(240 <= h <= 270 for h in counts) >= 8,
                    redraw=regression(base, rule))
        for side in ('present', 'absent'):
            data[side] = {arm: compare(pairs(arm, side), side == 'absent') for arm in ARMS}
            data[side + '_mask'] = {
                arm: compare(pairs(arm, side, arm + '_fixed'), side == 'absent')
                for arm in ('remove', 'add', 'copies')}
    return out


def dump(path, value):
    with path.open('x') as stream:
        json.dump(value, stream, indent=2, sort_keys=True)
        stream.write('\n')
