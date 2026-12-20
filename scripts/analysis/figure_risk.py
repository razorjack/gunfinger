#!/usr/bin/env python3
"""Session 147: figure 3's data, thresholds and risk for both engines, from
session 138's material and classes (docs/brief-147.md).

The rows, their classes, the families and the test side are
`risk_curves.py`'s own (`load_all`, `assign`, `Side`, `Recall`); nothing
is searched, and nothing is classified here. This script adds what the
figure needs and 0803 does not hold: at each threshold of a thinned grid,
the test side's recall in every present slice with an interval, and the
risks per hour with their event counts and intervals. Intervals are the
2.5th and 97.5th percentiles over draws that resample the test side's
families with replacement (the unit 0803 resamples), each threshold read
on the same draws.

Support: a recall point is written only when its slice holds at least
`MIN_FAMILIES` families on the test side; a slice below it is listed with
its size and no points. Points are never interpolated: every value is read
at its own threshold.

    figure_risk.py OUT.json [--draws N] [--seed S]
"""

import argparse
import json
import os
import random
import sys
from bisect import bisect_left

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import risk_curves as rc  # noqa: E402

DRAWS = 500
SEED = 1470
MIN_FAMILIES = 20
# The figure's thresholds: each engine's own rule and the rules of the
# registered budgets are added to these.
GRID = {
    'L': list(range(20, 600, 20)) + list(range(600, 1501, 100)),
    'R': list(range(12, 200, 4)) + list(range(200, 600, 25)) + list(range(600, 1073, 100)),
}
RISK_KINDS = ('related', 'other', 'verified', 'unresolved')


def thresholds(engine, budgets):
    extra = {rc.own(engine)}
    for b in budgets:
        if b.get('met'):
            extra.add(b['rule'][engine])
    return sorted(set(GRID[engine]) | extra)


def right_table(recall, engine, ts):
    """Per active family: (queries, right count at each threshold)."""
    out = []
    for i in recall.active:
        lv = recall.levels[engine][i]
        out.append((i, recall.n[i], [len(lv) - bisect_left(lv, t) for t in ts]))
    return out


def shares(table, w, nt):
    q = 0
    right = [0] * nt
    for i, n, counts in table:
        wi = w[i]
        if not wi:
            continue
        q += wi * n
        for k in range(nt):
            right[k] += wi * counts[k]
    return [100.0 * r / q if q else None for r in right]


def risk_counts(side, engine, kind, ts):
    """Per family, the events of one kind at or above each threshold."""
    per = {}
    for level, i in side.events[(engine, kind)]:
        row = per.setdefault(i, [0] * len(ts))
        for k, t in enumerate(ts):
            if level >= t:
                row[k] += 1
    return per


def risks(per, side, w, nt):
    hours = side.hours_w(w)
    total = [0] * nt
    for i, row in per.items():
        wi = w[i]
        if not wi:
            continue
        for k in range(nt):
            total[k] += wi * row[k]
    return [x / hours if hours else None for x in total]


def interval(values):
    values = [v for v in values if v is not None]
    if not values:
        return None
    return [round(rc.pct(values, 0.025), 2), round(rc.pct(values, 0.975), 2)]


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    p.add_argument('out')
    p.add_argument('--draws', type=int, default=DRAWS)
    p.add_argument('--seed', type=int, default=SEED)
    args = p.parse_args(argv)

    ctx = rc.Context('snapshot')
    rows, _ = rc.load_all(ctx)
    rc.assign(rows, ctx)
    test = rc.Side([r for r in rows if r['side'] == 'test'])
    slices = rc.present_slices(test.rows)
    wanted = {s: pred for s, pred in slices.items()
              if s.startswith('present 30') or s.startswith('present 60')}
    recalls = {s: rc.Recall(test, pred) for s, pred in wanted.items()}
    score = json.load(open(os.path.join(rc.ROOT, 'work/s138/score.json')))
    budgets = score['budgets']
    committed = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..',
                                            'docs/experiments/data/0803-risk-curves.json')))
    # The material must be the one 0803 was scored on.
    assert [b['rule'] for b in budgets] == [b['rule'] for b in committed['budgets']]

    rng = random.Random(args.seed)
    draws = [test.weights(rng) for _ in range(args.draws)]
    one = test.weights()
    engines = {}
    for engine in ('L', 'R'):
        ts = thresholds(engine, budgets)
        nt = len(ts)
        out = {'thresholds': ts, 'own_rule': rc.own(engine), 'risk': {}, 'recall': {}}
        for kind in RISK_KINDS:
            per = risk_counts(test, engine, kind, ts)
            point = risks(per, test, one, nt)
            boot = [risks(per, test, w, nt) for w in draws]
            events = [sum(row[k] for row in per.values()) for k in range(nt)]
            out['risk'][kind] = {
                'per_hour': [round(x, 4) for x in point],
                'events': events,
                'interval': [interval([b[k] for b in boot]) for k in range(nt)],
            }
        for s, recall in recalls.items():
            families = len(recall.active)
            entry = {'queries': recall.queries(one), 'families': families}
            if families < MIN_FAMILIES:
                entry['points'] = None
                entry['left_out'] = f'fewer than {MIN_FAMILIES} families'
                out['recall'][s] = entry
                continue
            table = right_table(recall, engine, ts)
            point = shares(table, one, nt)
            boot = [shares(table, w, nt) for w in draws]
            entry['share'] = [round(x, 2) for x in point]
            entry['interval'] = [interval([b[k] for b in boot]) for k in range(nt)]
            out['recall'][s] = entry
        engines[engine] = out

    result = {
        'figure': 3,
        'made_by': 'scripts/analysis/figure_risk.py (session 147) on session 138\'s material and classes',
        'source': {'material': 'risk_curves.MATERIALS', 'classes': 'risk_curves (frozen snapshot)',
                   'experiments': ['0801', '0802', '0803']},
        'units': {'recall': 'percent of the test side\'s present-arm queries of the slice',
                  'risk': 'events per hour of the test side\'s query audio (all arms)',
                  'interval': f'2.5th-97.5th percentile over {args.draws} draws of the test side\'s families '
                              f'(seed {args.seed})'},
        'rules': committed['rules'],
        'classes': {'related': list(rc.RELATED), 'other': list(rc.OTHER), 'verified': ['c'],
                    'unresolved': list(rc.UNRESOLVED)},
        'test_side': {'queries': len(test.rows), 'families': len(test.fams),
                      'hours': round(sum(test.hours), 2)},
        'min_families': MIN_FAMILIES,
        'budgets': [{'budget': b['budget'], 'reading': b['reading'], 'met': b['met'],
                     'rule': b['rule'] if b['met'] else None} for b in budgets],
        'engines': engines,
    }
    with open(args.out, 'w') as f:
        json.dump(result, f, separators=(',', ':'))
    print(args.out, os.path.getsize(args.out), 'bytes')
    for engine, out in engines.items():
        k = out['thresholds'].index(out['own_rule'])
        print(engine, 'own', out['own_rule'],
              'related/h', out['risk']['related']['per_hour'][k],
              'other/h', out['risk']['other']['per_hour'][k],
              '30 s', out['recall']['present 30']['share'][k], out['recall']['present 30']['interval'][k],
              '60 s', out['recall']['present 60']['share'][k])


if __name__ == '__main__':
    main()
