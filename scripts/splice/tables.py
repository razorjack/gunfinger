"""1290. Aggregate within catalogue, rule and phase. Never pool grids."""

from collections import Counter
import json
from pathlib import Path
import sys


def key(r):
    return r['seed'], r['side'], r['join'], r['onset'], r['period'], r['file']


def cohort(r):
    if r['file'] != 'a':
        return 'old copy' if r['file'] in r['previous'] else 'new copy'
    if 'a' in r['previous']:
        return 'old A'
    return 'clean gain' if r['names'] == 'a' else 'other gain'


def passing(row):
    return [g for seg in row['segments'] for g in seg['grids'] if g['was'] == 'pass']


def outer(r, lines):
    return lines[0 if r['side'] == 'before' else -1]


def counts(rows):
    keys = [key(r) for r in rows]
    return [len(keys), len({k[:-1] for k in keys}), len({k[:-2] for k in keys}),
            len({k[0] for k in keys})]


def motif(r, g):
    return len(g['before']) == 3 and outer(r, g['before'])['exact']


def extent(values):
    values = list(values)
    return min(values), max(values)


def windows(grids):
    for grid in (0, 1):
        for result in ('pass', 'windows', 'hits', 'both'):
            group = [(r, g) for r, g in grids if g['grid'] == grid and g['now'] == result]
            if not group:
                continue
            for stage in ('before', 'after'):
                # Align windows by the imposed 10 s delay only.
                slots = sorted({l['w']-r['period'] for r, g in group for l in g[stage]})
                print('support', grid, result, stage, len(group),
                      extent(sum(l['n'] for l in g[stage]) for r, g in group))
                for w in slots:
                    lines = [l for r, g in group for l in g[stage] if l['w']-r['period'] == w]
                    print('window', w, len(lines),
                          {k: extent(l[k] for l in lines) for k in
                           ('n', 'peaks', 'frames', 'targets', 'cross', 'cross_frames',
                            'inside', 'internal', 'beyond', 'target_cross')},
                          'samples', extent(x for l in lines for x in l['sample']))


def report(rows):
    active = [r for r in rows if r['passing']]
    for arm in ('present', 'missing'):
        sets = {}
        for rule in ('shifted', 'default'):
            for phase in (0, 64):
                group = [r for r in active if (r['arm'], r['rule'], r['phase']) == (arm, rule, phase)]
                print(arm, rule, phase)
                for label in ('new copy', 'old copy', 'clean gain', 'other gain', 'old A'):
                    cases = [r for r in group if cohort(r) == label]
                    if not cases:
                        continue
                    losses = [r for r in cases if r['loss']]
                    grids = [(r, g) for r in cases for g in passing(r)]
                    lines = [outer(r, g['before']) for r, g in grids]
                    print(label, counts(cases), 'lost', counts(losses),
                          dict(Counter(tuple(r['reasons']) for r in losses)),
                          'grids', dict(Counter((g['grid'], g['now']) for _, g in grids)),
                          'outer zero/one/many',
                          [sum(min(l['cross_frames'], 2) == n for l in lines) for n in range(3)],
                          'motif grids', sum(motif(r, g) for r, g in grids),
                          'motif files', sum(all(motif(r, g) for g in passing(r)) for r in cases),
                          'windows only on all grids',
                          sum(all(g['now'] == 'windows' for g in passing(r)) for r in cases))
                    windows(grids)
                    if label == 'new copy':
                        sets[rule, phase] = {key(r) for r in cases}
                        if arm == 'present':
                            sources = {key(r)[:-1]: (cohort(r), r['loss'])
                                       for r in group if r['file'] == 'a'}
                            omitted = {key(r): r for r in active if r['arm'] == 'missing'
                                       and r['rule'] == rule and r['phase'] == phase}
                            print('also A', dict(Counter(sources.get(key(r)[:-1], 'absent')
                                                         for r in cases)))
                            print('paired loss, identical support', dict(Counter(
                                (r['loss'], omitted[key(r)]['loss'],
                                 r['segments'] == omitted[key(r)]['segments']) for r in cases)))
                    for field in ('side', 'join', 'period', 'onset'):
                        print(field, dict(Counter(r[field] for r in cases)),
                              'lost', dict(Counter(r[field] for r in losses)))
        for a, first in sets.items():
            for b, second in sets.items():
                if a < b:
                    print('shared', arm, a, b, len(first & second),
                          len({k[:-2] for k in first} & {k[:-2] for k in second}))


if __name__ == '__main__':
    report(json.loads(Path(sys.argv[1]).read_bytes()))
