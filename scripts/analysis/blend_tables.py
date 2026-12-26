#!/usr/bin/env python3
"""1110. Paired diagnostics. No policy selection or threshold fitting."""

from collections import Counter
import json
from pathlib import Path
import random
from statistics import median
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from blend_diagnosis import heavy, mc, ms, require, verify_search, wr, write

FPS = 62.5
WINDOW = FPS * 10
META = dict(frames_per_second=FPS, window_frames=WINDOW, reach_frames=24)


def opportunity(start, end):
    """Positive time in at least three bins, excluding the right endpoint."""
    return [end > (int((start + s) // 10) + 2) * 10 - s for s in (0, 5)]


def passes(count):
    return count[0] >= 240 and count[1] >= 3


def any_phase(frames, devs):
    # A shift changes the partition only where an anchor crosses a bin edge.
    if len(frames) < 240 or max(frames) - min(frames) <= WINDOW:
        return False
    edges = sorted({0., WINDOW, *((-q) % WINDOW for q in frames)})
    return any(passes(wr.summary(wr.measure(frames, devs, (a + b) / 2, WINDOW, 24), frames))
               for a, b in zip(edges, edges[1:]))


def oracle(info, sweep=False):
    frames = [h[0] for h in info['hits']]
    devs = [h[1] for h in info['hits']]
    counts = [wr.summary(wr.measure(frames, devs, s, WINDOW, 24), frames)[:2]
              for s in (0, WINDOW / 2)]
    out = dict(raw=len(frames), scanned=info['scanned'], other=info['other_bound'],
               tight=sum(abs(d) <= 1 for d in devs),
               span=(max(frames) - min(frames)) / FPS if frames else 0,
               hits=max(h for h, _ in counts), windows=max(w for _, w in counts),
               zero=passes(counts[0]), ok=any(map(passes, counts)))
    if sweep:
        out['any_phase'] = out['ok'] or any_phase(frames, devs)
    return out


def target_grids(trace, target):
    return [[d for d in grid['found'] if d['asset'] == target] for grid in trace]


def counts(grids):
    for grid in grids:
        for d in grid:
            yield d['hits'], d['windows']
    for d in grids[0]:
        if d['shift']:
            yield d['shift']


def outcome(trace, q):
    """Native L+S credit and first-fit shifted numerical decisions separately."""
    mine = target_grids(trace, q['target'])
    native = any(passes((d['hits'], d['windows'])) and d['start_seconds'] < q['end_seconds']
                 and d['end_seconds'] > q['start_seconds'] for grid in mine for d in grid)
    shifted = any(map(passes, counts([mine[0]])))
    others = {d['asset'] for g in trace for d in g['found']} - {q['target']}
    wrong = 0
    maximum = 0
    for target in others:
        strength = max((h for h, w in counts(target_grids(trace, target)) if w >= 3), default=0)
        maximum = max(strength, maximum)
        wrong += strength >= 240
    return dict(search=native, shifted=shifted, union=native or shifted, wrong=wrong, maximum=maximum)


def stage(q, row):
    first = target_grids(row['initial'], q['target'])
    final = target_grids(row['base'], q['target'])
    seed = [d for grid in first for d in grid]
    fit = [d for grid in final for d in grid if d['fitted']]
    compatible = [[d for d in grid if d['fitted'] and abs(d['error']) <= 24
                   and d['start_seconds'] < q['end_seconds'] and d['end_seconds'] > q['start_seconds']]
                  for grid in final]
    good = [d for grid in compatible for d in grid]
    best = max(good, key=lambda d: d['hits'], default=None)
    attempted = [d for d in seed if d['hits'] >= 10]
    aligned = [d for d in attempted if d['aligned_lines'] >= 2]
    all_counts = list(counts(compatible))
    hits = max((n for n, _ in all_counts), default=0)
    windows = max((n for _, n in all_counts), default=0)
    flags = dict(line=any(g['lines'] for g in row['initial']),
                 two_lines=any(g['aligned_windows'] >= 2 for g in row['initial']),
                 chain=bool(seed), attempted=bool(attempted), aligned=bool(aligned),
                 fitted=bool(fit), compatible=bool(good),
                 exported=any(d.get('measured') for g in q['saved'] for d in g if d['asset'] == q['target']),
                 target_numeric=any(map(passes, counts(final))),
                 hits=hits >= 240, windows=windows >= 3, numeric=any(map(passes, all_counts)))
    stop = next((k for k in ('line', 'chain', 'attempted', 'fitted', 'compatible') if not flags[k]), None)
    if stop is None:
        stop = {(False, False):'both_short', (True, False):'windows_short',
                (False, True):'hits_short', (True, True):'split'}[flags['hits'], flags['windows']]
        if flags['numeric']:
            stop = 'span' if q['baseline']['neither'] else 'credit'
    fixed = []
    continuous = []
    for grid in q['saved']:
        for d in grid:
            if d['asset'] == q['target'] and d.get('measured'):
                c = ms.sc.Within(wr.Candidate(d, META), (q['start_seconds'], q['end_seconds']))
                fixed.append(c.today(0) >= 240 or c.today(5) >= 240)
                continuous.append(fixed[-1] or any_phase(c.frames, c.devs))
    return dict(flags=flags, stop=stop, hits=hits, windows=windows,
                fixed_fit=any(fixed), move_fit=any(continuous) and not any(fixed),
                speed_error=abs(best['speed'] - q['speed']) if best else None)


def detailed(q, row, controls):
    verify_search(q, row)
    searches = {k: outcome(row[k], q) for k in ('base', 'added', 'full', 'added_held', 'full_held')}
    for k, control in controls.items():
        searches[k] = outcome(control['base'], q)
        searches[k + '_held'] = outcome(control['held'], q)
    require(searches['base']['search'] == q['baseline']['L+S']
            and searches['base']['shifted'] == q['baseline']['L2r'], 'policy reproduction failed')
    for key in ('added_held', 'full_held', 'flat_held', 'ramp_held', 'flank_held', 'taper_held'):
        require(not searches[key]['union'], 'omitted target returned')
    near = [oracle(x) for x in row['near']]
    return dict(stage(q, row), searches=searches,
                near={k: max(x[k] for x in near) for k in ('raw', 'scanned', 'hits', 'ok')})


def read(folder):
    for batch in range(3):
        part = folder / str(batch)
        plan = json.loads((part / 'plan.json').read_text())
        rows = json.loads((part / 'rows.json').read_text())
        probes = {}
        with (part / 'traces.jsonl').open() as stream:
            for p, line in zip(plan, stream, strict=True):
                trace = json.loads(line)
                require(p['name'] == trace['name'] and p['name'] not in probes, 'wrong probe')
                probes[p['name']] = (p, trace)
        require(len(probes) == 3900 and len(rows) == 1872, 'missing probes')
        for q in rows:
            p, row = probes[q['name']]
            controls = {k: probes[p[k]][1] for k in ('flat', 'ramp')}
            if heavy(q):
                controls.update({k: probes[p[k]][1] for k in ('flank', 'taper')})
            data = {k: dict(oracle(v['oracle'], heavy(q) and k == 'mix'), **v['survival'])
                    for k, v in dict(controls, mix=row).items()}
            geometry = opportunity(q['start_seconds'], q['end_seconds'])
            yield dict(name=q['name'], target=q['target'], context=q['surroundings'],
                       length=q['length_seconds'], join=q['join'], speed=q['speed'],
                       half=int(q['phase_seconds'] >= 5), dominant=p['dominant'],
                       geometry=geometry, baseline=q['baseline'], **data,
                       deep=detailed(q, row, controls) if heavy(q) else None)


def count(rows, predicate):
    selected = [q for q in rows if predicate(q)]
    return [len(selected), len({q['target'] for q in selected})]


def breakdown(rows):
    out = dict(n=count(rows, lambda q: True), median_dominant=median(q['dominant'] for q in rows),
               first_possible=sum(q['geometry'][0] for q in rows),
               neither_possible=sum(not any(q['geometry']) for q in rows),
               baseline={k: count(rows, lambda q: q['baseline'][k]) for k in (*ms.RULES, 'neither')})
    for key in ('flat', 'ramp', 'mix'):
        totals = {k: sum(q[key][k] for q in rows) for k in ('peaks','matched','pairs','both','chosen','exact')}
        out[key] = dict(totals, ok=count(rows, lambda q: q[key]['ok']),
                        raw240=count(rows, lambda q: q[key]['raw'] >= 240),
                        hits240=count(rows, lambda q: q[key]['hits'] >= 240),
                        three=count(rows, lambda q: q[key]['windows'] >= 3),
                        short=count(rows, lambda q: q[key]['span'] <= 10),
                        other=max(q[key]['other'] for q in rows),
                        **{k: median(q[key][k] for q in rows) for k in ('hits','raw','tight','span')})
    return out


def diagnostics(rows):
    result = breakdown(rows)
    details = [q['deep'] for q in rows]
    errors = [d['speed_error'] for d in details if d['speed_error'] is not None]
    result.update(stop={k: count(rows, lambda q: q['deep']['stop'] == k)
                        for k in sorted({d['stop'] for d in details})},
                  flags={k: count(rows, lambda q: q['deep']['flags'][k]) for k in details[0]['flags']},
                  error=median(errors) if errors else None, fitted_hits=median(d['hits'] for d in details),
                  fixed_fit=count(rows, lambda q: q['deep']['fixed_fit']),
                  move_fit=count(rows, lambda q: q['deep']['move_fit']),
                  oracle_phase=count(rows, lambda q: q['mix']['any_phase']),
                  near={k: median(d['near'][k] for d in details) for k in ('raw','scanned','hits')},
                  near_ok=count(rows, lambda q: q['deep']['near']['ok']))
    result['searches'] = {}
    for key in details[0]['searches']:
        def scores(q):
            return q['deep']['searches'][key]
        result['searches'][key] = dict(
            wrong=sum(scores(q)['wrong'] for q in rows), maximum=max(scores(q)['maximum'] for q in rows),
            lost=count(rows, lambda q: q['baseline']['L+S'] and not scores(q)['search']),
            gained=count(rows, lambda q: not q['baseline']['L+S'] and scores(q)['search']),
            **{k: count(rows, lambda q: scores(q)[k]) for k in ('search', 'shifted', 'union')})
    patterns = Counter()
    for q in rows:
        s = q['deep']['searches']
        patterns[''.join(k for k, check in [('I',s['flat']['search']), ('R',s['ramp']['search']),
                    ('O',s['flank']['search']), ('T',q['mix']['ok']), ('S',s['added']['search']), ('F',s['full']['search']),
                    ('P',q['deep']['move_fit'])] if check) or 'none'] += 1
    result['patterns'] = patterns
    return result


def paired(rows, metrics, draws=10000):
    """Resample all rows of a target together and keep paired differences."""
    blocks = ms.groups(rows, 'target')
    vectors = []
    for target in sorted(blocks):
        group = blocks[target]
        vectors.append([len(group)] + [sum(metric(q) for q in group) for metric in metrics.values()])
    estimates = [[] for _ in metrics]
    rng = random.Random(18801)
    for _ in range(draws):
        n, *values = map(sum, zip(*(rng.choice(vectors) for _ in vectors)))
        for series, value in zip(estimates, values):
            series.append(100 * value / n)
    return {name: dict(points=100 * sum(metric(q) for q in rows) / len(rows), **ms.interval(series, draws))
            for (name, metric), series in zip(metrics.items(), estimates, strict=True)}


def summarize(rows):
    short = [q for q in rows if q['deep']]
    missed = [q for q in short if q['baseline']['neither']]
    require((len(rows), len(short), len(missed)) == (5616, 936, 916), 'wrong denominators')
    out = {f'{j}_{t}': breakdown([q for q in rows if q['length'] == t and q['join'] == j])
           for j in mc.JOINS for t in mc.LENGTHS}
    by_phase = {(q['target'], q['context'], q['join'], q['half']): q for q in short}
    require(len(by_phase) == 936, 'duplicate phase pair')
    shifts = []
    for (target, context, join, half), q in by_phase.items():
        if half == 1:
            later = by_phase[target, context, join, 0]
            shifts.append(dict(target=target, **{k: later['baseline'][k] - q['baseline'][k] for k in ms.RULES}))
    out['phase'] = paired(shifts, {k: lambda q, k=k: q[k] for k in ms.RULES})
    for k in ms.RULES:
        out['phase'][k].update(gained=count(shifts, lambda q: q[k] == 1),
                               lost=count(shifts, lambda q: q[k] == -1))
    for key, group in [('all', short), ('miss', missed)]:
        out[key] = diagnostics(group)
        for axis in ('speed', 'half', 'join'):
            for label, block in ms.groups(group, axis).items():
                out[f'{key}_{axis}_{label}'] = diagnostics(block)
        def found(q, k):
            return q['deep']['searches'][k]['search']
        metrics = {k: (lambda q, key=k: found(q, key) - found(q, 'base'))
                   for k in ('flat','ramp','flank','taper','added','full')}
        metrics.update(ramp_loss=lambda q: found(q,'flat') - found(q,'ramp'),
                       truth=lambda q: q['mix']['ok'] - found(q,'base'),
                       time=lambda q: q['deep']['move_fit'],
                       interference_minus_ramp_loss=lambda q: found(q,'flank') - found(q,'base') - found(q,'flat') + found(q,'ramp'),
                       taper_minus_ramp_loss=lambda q: found(q,'taper') - found(q,'base') - found(q,'flat') + found(q,'ramp'),
                       taper_minus_truth=lambda q: found(q,'taper') - q['mix']['ok'],
                       interference_minus_truth=lambda q: found(q,'flank') - q['mix']['ok'])
        out[key]['paired'] = paired(group, metrics)
        contexts = ms.groups(group, 'context')
        estimates = [sum(found(q, 'flank') - found(q, 'base') for q in group if q['context'] != c)
                     / (len(group) - len(g)) for c, g in contexts.items()]
        out[key]['omit_context'] = [min(estimates), max(estimates)]
    return out


if __name__ == '__main__':
    folder = Path(sys.argv[1])
    rows = list(read(folder))
    write(folder / 'diagnosis.json', rows)
    write(folder / 'tables.json', summarize(rows))
