"""1140. Score native decisions, attempt-level witnesses and paired target changes."""
from collections import Counter
import json
from pathlib import Path
import random
from statistics import mean, median
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import refinement_gain as rg
from refinement_gain import JOINS, ms, require, write

ARMS = ('present', 'held')
METRICS = ('endpoints', 'peaks', 'ends', 'paired', 'exact')


def cells(rows, key):
    counts = Counter((r['base'][key], r['gain'][key]) for r in rows)
    return [counts[a, b] for a, b in [(False, False), (True, False), (False, True), (True, True)]]


def strength(d, shifted):
    values = [(d['hits'], d['windows'])]
    if shifted and d['shift']:
        values.append(d['shift'])
    return max((n for n, bins in values if bins >= 3), default=0)


def scores(q, grids, variant, held):
    first, second = [g[variant] for g in grids]
    target = q['target']
    label = q['start_seconds'], q['end_seconds']
    for d in first + second:
        require(d['confident'] == (strength(d, False) >= 240)
                and d['either'] == (strength(d, True) >= 240), 'wrong confidence')
        require(not held or d['asset'] != target, 'omission contains target')
    events = ms.sc.Record(dict(first=first, second=second)).events('L+S', 240)
    score = ms.sc.score_play(events, target, label)
    result = dict(credit=score['any'], event=score['event'], false_events=score['false_events'])
    for key, items, shifted in [('first', first, False), ('second', second, False),
                                ('native', first + second, False), ('shifted', first, True)]:
        other = [d for d in items if d['asset'] != target]
        result[key + '_max'] = max((strength(d, shifted) for d in other), default=0)
        result[key + '_wrong'] = {d['asset'] for d in other if strength(d, shifted) >= 240}
        result[key] = any(d['asset'] == target and strength(d, shifted) >= 240
                          and d['start_seconds'] < label[1] and d['end_seconds'] > label[0] for d in items)
    require(result['credit'] == result['native'] and set(score['others']) == result['native_wrong'],
            'credit or competing names differ')
    result['competitors'] = {d['asset'] for d in first + second if d['asset'] != target and d['fitted']}
    result['max_any'] = max((d['hits'] for d in first + second if d['asset'] != target), default=0)
    return result


def read_row(q, trace, folds):
    require(trace['name'] == q['name'], 'wrong trace')
    row = dict(target=q['target'], context=q['context'], join=q['join'], speed=q['speed'],
               maximum=trace['maximum'], attempts=Counter(), amplify=trace['amplify_seconds'])
    for arm in ARMS:
        held = arm == 'held'
        row[arm + '_before'] = [max(g['before'][i] for g in trace[arm]) for i in (0, 1)]
        row[arm + '_time'] = [sum(g['elapsed'][i] for g in trace[arm]) for i in (0, 1)]
        for grid in trace[arm]:
            for d in grid['fits'] + grid['base'] + grid['gain']:
                require(d['asset'] in folds and (not held or folds[d['asset']] != folds[q['target']]),
                        'wrong fold')
            for fit in grid['fits']:
                match = fit['asset'] == q['target']
                require(match == ('survival' in fit) and 0 <= fit['begin'] < fit['end'] <= 280000,
                        'missing attempt or wrong span')
                row['attempts'][arm, match, fit['key_locked']] += 1
        for variant in ('base', 'gain'):
            row[('held_' if held else '') + variant] = scores(q, trace[arm], variant, held)
    witnesses = [f['survival'] for g in trace['present'] for f in g['fits'] if 'survival' in f]
    for metric in (*METRICS, 'points'):
        width = 2 if metric == 'points' else 4
        row[metric] = [sum(w[metric][i] for w in witnesses) for i in range(width)]
    return row


def paired(rows, draws=10000):
    targets = ms.groups(rows, 'target')
    vectors = []
    for key in sorted(targets):
        group = targets[key]
        vectors.append((len(group), sum(r['gain']['credit'] - r['base']['credit'] for r in group),
                        sum(r['endpoints'][2] - r['endpoints'][1] for r in group)))
    rng = random.Random(19106)
    samples = [[], []]
    for _ in range(draws):
        n, credit, endpoints = map(sum, zip(*(rng.choice(vectors) for _ in vectors)))
        samples[0].append(100 * credit / n)
        samples[1].append(endpoints / n)
    trim = draws // 40
    return [[min(s), max(s)] if not trim else [sorted(s)[trim], sorted(s)[-trim - 1]] for s in samples]


def negatives(rows, arm):
    base = [r[arm + 'base'] for r in rows]
    gain = [r[arm + 'gain'] for r in rows]
    out = {}
    for key in ('first', 'second', 'native', 'shifted'):
        k = key + '_wrong'
        out[key] = dict(maximum=[max(x[key + '_max'] for x in group) for group in (base, gain)],
                        wrong=[sum(len(x[k]) for x in group) for group in (base, gain)],
                        new=sum(len(y[k] - x[k]) for x, y in zip(base, gain, strict=True)))
    out['any_windows'] = [max(x['max_any'] for x in group) for group in (base, gain)]
    out['competitors'] = [sum(len(x['competitors']) for x in group) for group in (base, gain)]
    out['false_events'] = [sum(x['false_events'] for x in group) for group in (base, gain)]
    return out


def summary(rows):
    out = dict(n=len(rows), targets=len({r['target'] for r in rows}),
               attempt_plays=sum(any(r['attempts']['present', True, k] for k in (False, True)) for r in rows),
               maximum=max(r['maximum'] for r in rows), intervals=paired(rows))
    for k in ('credit', 'event', 'first', 'second', 'shifted'):
        out[k] = cells(rows, k)
    out['targets_credited'] = [len({r['target'] for r in rows if r[a]['credit']}) for a in ('base', 'gain')]
    out['targets_changed'] = [len({r['target'] for r in rows if r[a]['credit'] and not r[b]['credit']})
                              for a, b in [('base', 'gain'), ('gain', 'base')]]
    for metric in (*METRICS, 'points'):
        out[metric] = list(map(sum, zip(*(r[metric] for r in rows), strict=True)))
    out['amplify'] = sum(r['amplify'] for r in rows)
    for arm in ARMS:
        out[arm] = negatives(rows, '' if arm == 'present' else 'held_')
        out[arm]['before'] = [max(r[arm + '_before'][i] for r in rows) for i in (0, 1)]
        out[arm]['time'] = [sum(r[arm + '_time'][i] for r in rows) for i in (0, 1)]
        for match in (True, False):
            out[arm]['target' if match else 'other'] = [
                sum(r['attempts'][arm, match, key] for r in rows) for key in (False, True)]
    return out


def decision(tables):
    mixed = tables['mixed']
    if any(t[arm][key]['new'] for name, t in tables.items() if name in JOINS
           for arm in ARMS for key in ('first', 'second', 'native', 'shifted')):
        return 'reject: new wrong name'
    if tables['cut']['credit'][2] < tables['cut']['credit'][1]:
        return 'reject: lower cut credit'
    if mixed['endpoints'][2] <= mixed['endpoints'][1] or mixed['credit'][2] <= mixed['credit'][1]:
        return 'stop: no net mixed gain in endpoints or credit'
    if mixed['intervals'][0][0] <= 0:
        return 'stop: unresolved mixed credit'
    return 'positive development result only'


def check_plan(plan, targets, batch):
    expected = {}
    for i, pad, speed in list(rg.schedule())[39 * batch:39 * (batch + 1)]:
        for slot in (0, 1):
            for join in JOINS:
                for half in (0, 1):
                    start = (pad + (1 + half) * rg.mc.FLANK) / rg.HZ
                    expected[f'g{i:03}-{slot}-{join}-{half}'] = (targets[i], slot, join, half, speed / 100, start)
    require(len(plan) == len(expected), 'wrong batch size')
    for q in plan:
        require(expected.pop(q['name'], None) == tuple(q[k] for k in
                ('target', 'slot', 'join', 'half', 'speed', 'start_seconds'))
                and abs(q['end_seconds'] - q['start_seconds'] - 15) < 1e-10
                and abs(q['reference_start_seconds'] - q['offset'] * q['speed'] / rg.HZ) < 1e-10,
                'wrong plan')
    for group in ms.groups(plan, 'target').values():
        require(len({q['offset'] for q in group}) == 1, 'target moved')
        for block in ms.groups(group, 'slot').values():
            require(len({(q['context'], q['context_sample'], q['target_gain']) for q in block}) == 1,
                    'context or target gain moved')


def within_draw(draws):
    overlaps = []
    for key, q in draws.items():
        others = [(r['context_sample'], r['context_sample'] + rg.WIDTH)
                  for other, r in draws.items() if other != key and r['context'] == q['context']]
        overlaps.append(rg.reuse(q['context_sample'], rg.WIDTH, others) / rg.WIDTH)
    return dict(n=len(overlaps), mean=mean(overlaps), median=median(overlaps),
                full=overlaps.count(1), none=overlaps.count(0))


def run(root):
    folds = json.loads((root / 'folds.json').read_text())
    require(len(folds) == 117 and sorted(Counter(folds.values()).values()) == [23, 23, 23, 24, 24],
            'fold sizes changed')
    rows = []
    draws = {}
    for batch in range(3):
        folder = root / str(batch)
        plan = json.loads((folder / 'plan.json').read_text())
        check_plan(plan, sorted(folds), batch)
        with (folder / 'traces.jsonl').open() as stream:
            for q, line in zip(plan, stream, strict=True):
                key = (q['target'], q['slot'])
                draws.setdefault(key, q)
                rows.append(read_row(q, json.loads(line), folds))
    blocks = ms.groups(rows, 'target')
    require(set(blocks) == set(folds) and len(draws) == 234, 'wrong target or context count')
    for target, group in blocks.items():
        require(Counter(q['join'] for q in group) == {j: 4 for j in JOINS}
                and len({q['context'] for q in group}) == 2, 'missing pairs')
    tables = {join: summary([r for r in rows if r['join'] == join]) for join in JOINS}
    mixed = [r for r in rows if r['join'] in ('long', 'loud')]
    tables['mixed'] = summary(mixed)
    for speed in (.97, 1, 1.03):
        tables[str(speed)] = summary([r for r in mixed if r['speed'] == speed])
    sensitivity = [100 * mean(r['gain']['credit'] - r['base']['credit'] for r in mixed if r['context'] != c)
                   for c in sorted({r['context'] for r in mixed})]
    reuse = dict(within_draw=within_draw(draws))
    for key, group in [('target_reuse', [q for (_, s), q in draws.items() if not s]),
                       ('context_reuse', list(draws.values()))]:
        x = [q[key] for q in group]
        reuse[key] = dict(n=len(x), mean=mean(x), median=median(x), full=x.count(1), none=x.count(0))
    write(root / 'summary.json', dict(tables=tables, reuse=reuse, decision=decision(tables),
          contexts=len(sensitivity), without_context=[min(sensitivity), max(sensitivity)]))


if __name__ == '__main__':
    run(Path(sys.argv[1]))
