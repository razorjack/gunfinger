"""1170. Join immutable blind results to the development truth."""
from collections import Counter, defaultdict
from fractions import Fraction
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from spectral_study import ARMS, HZ, read, require, rg, write

RULES = ('T', 'strict', 'hits')
ABLATIONS = ('joint', 'outer')


def replay(raw, shift):
    windows = defaultdict(list)
    for t, d in raw:
        require(abs(d) <= 24, 'remote hit')
        windows[int((t + shift) // 625)].append((d, t))
    winners = []
    count = 0
    for hits in windows.values():
        hits.sort()
        best = []
        end = 0
        for i, (d, _) in enumerate(hits):
            while end < len(hits) and hits[end][0] - d <= 2:
                end += 1
            if end - i > len(best):
                best = hits[i:end]
        if len(best) >= 3:
            count += 1
            winners.extend(t for _, t in best)
    return [len(winners), count], sorted(set(winners))


def check(d, duration):
    f = d.get('fit')
    if not f:
        require(max(d['native'][0], d['shift'][0]) < 10 and not d['B'], 'unmeasured contender')
        return
    native, times = replay(f['raw'], 0)
    require(times == f['times'] and native == d['native'] and replay(f['raw'], 312.5)[0] == d['shift'],
            'recount differs')
    c = times[(len(times) - 1) // 2] / 62.5
    require(f['centre'] == c and [times[0]/62.5, times[-1]/62.5] == d['span'], 'wrong timing')
    require(d['L'] == (native[0] >= 240 and native[1] >= 3)
            and d['B'] == (d['L'] or (d['shift'][0] >= 240 and d['shift'][1] >= 3)), 'wrong rule')
    a, b = f['slice']
    q, ref = f['pivot']
    r = d['speed']
    require(0 <= a < b <= 280000 and f['hop'] == int(128/r + .5), 'invalid lattice')
    reaches = (not d['B'] and 60 <= native[0] <= 4096 and len(times) >= 30
               and times[-1]-times[0] >= 125 and .92 <= r <= 1.08
               and a/8000 <= c-7.1 and b/8000 >= c+7.1
               and ref + ((c-6.75)*62.5-q)*r >= 0
               and ref + ((c+6.75)*62.5-q)*r <= duration*62.5)
    require(reaches == (d['reason'] in ('probe', 'same', 'rival', 'mutual', 'cap', 'overlap')),
            'proposal eligibility differs')


def events(rows, rule):
    merged = []
    for file, (a, b) in sorted((d['file'], d['span']) for d in rows if d[rule]):
        if merged and merged[-1][0] == file and merged[-1][2] > a:
            merged[-1][2] = max(merged[-1][2], b)
        else:
            merged.append([file, a, b])
    return merged


def proposal(d):
    c = d['fit']['centre']
    return [d['file'], c-6.75, c+6.75]


def match(calls, file, onset):
    best = 0
    index = None
    for i, (asset, a, b) in enumerate(calls):
        if file != asset:
            continue
        overlap = max(0, min(b, onset+15) - max(a, onset))
        iou = overlap / (max(b, onset+15) - min(a, onset))
        if iou >= .3 and iou > best:
            index, best = i, iou
    return index


def evaluate(base, additions, q):
    target = q['file']
    found = match(base, target, q['onset'])
    gained = None if found is not None else match(additions, target, q['onset'])
    wrong = [e for i, e in enumerate(base) if i != found]
    extra = [e for i, e in enumerate(additions) if i != gained]
    wrong.extend(extra)
    raw = int(found is not None or gained is not None)
    relative = sum(e[0] == q['copy'] for e in wrong)
    timing = sum(e[0] == target for e in wrong)
    ambiguous = q['ambiguous']
    return dict(raw=raw, clean=int(raw and not wrong), blank=int(not base and not additions),
                wrong=len(wrong), pairs=len({e[0] for e in wrong}), affected=int(bool(wrong)),
                relative=relative, co=int(raw and relative > 0), substitution=int(not raw and relative > 0),
                timing=timing, unrelated=len(wrong)-relative-timing,
                sentinel=(len(base)+len(additions)) if ambiguous else 0,
                added=len(additions), unsafe=len(additions) if ambiguous else len(extra))


def placement(d, start, reference, speed):
    f = d['fit']
    pivot, anchor = f['pivot']
    c = f['centre']
    errors = []
    for t in (c-6.75, c, c+6.75):
        expected = 62.5*(reference + speed*(t-start))
        errors.append(anchor + d['speed']*(62.5*t-pivot) - expected)
    return dict(centred=int(abs(c-start-7.5) <= .75), aligned=int(max(map(abs, errors)) <= 24),
                locked=int(d['locked']), nonzero_origin=int(f['slice'][0] % f['hop'] != 0))


def saved(d, previous, names):
    require(names[d['file']] == previous['asset'] and d['native'] == [previous['hits'], previous['windows']]
            and d['locked'] == previous['key_locked'] and d['L'] == previous['confident']
            and abs(d['speed'] - previous['speed']) < 1e-10
            and all(abs(x-y) < 1e-10 for x, y in zip(d['span'], [previous['start_seconds'], previous['end_seconds']])),
            'saved detection changed')
    m = previous.get('measured')
    if not m:
        require(max(d['native'][0], d['shift'][0]) < 40, 'missing trace')
        return
    f = d['fit']
    require(all(abs(x-y) < 1e-8 for x, y in zip(f['pivot'], [m['query'], m['reference']]))
            and f['slice'] == [round(t*8000) for t in m['span_seconds']], 'map differs')
    raw = [(t, z) for t, z in zip(m['hit_frames'], m['hit_deviations'], strict=True) if abs(z) <= 24]
    require(all(abs(t-u) < 1e-8 and abs(z-v) < 1e-8
                for (t, z), (u, v) in zip(raw, f['raw'], strict=True)), 'saved vector changed')


def traces(folder, arm):
    with (folder / f'{arm}.jsonl').open() as stream:
        header = json.loads(next(stream))
        require([name for name, _ in header['files']] == list(read(folder / f'{arm}.json')), 'header changed')
        for q, line in zip(read(folder / 'truth.json'), stream, strict=True):
            record = json.loads(line)
            require(record['query'] == q['query'], 'wrong query')
            rows = record['rows']
            for d in rows:
                check(d, header['files'][d['file']][1])
            yield q, rows


def historical_union(q):
    rows = []
    first, second = q['saved']
    for d in first + second:
        passes = d['hits'] >= 240 and d['windows'] >= 3
        require(passes == d['confident'], 'saved confidence differs')
        if passes:
            require(d['asset'] == q['target'], 'historical wrong file')
            rows.append(dict(file=q['file'], span=[d['start_seconds'], d['end_seconds']], union=True))
    calls = events(rows, 'union')
    if not calls:
        return False
    require(len(calls) == 1 and match(calls, q['file'], q['start_seconds']) == 0,
            'historical union credit changed')
    return True


def reach(folder):
    names = sorted({q['target'] for q in read(folder / 'truth.json')})
    totals, reasons = Counter(), Counter()
    targets = set()
    maps = Counter()
    for q, rows in traces(folder, 'library'):
        for d, e in zip(rows, q['saved'][0], strict=True):
            saved(d, e, names)
            reasons[d['reason']] += 1
            if max(d['native'][0], d['shift'][0]) >= 60:
                require(d['file'] == q['file'], 'unexpected rival')
        totals['queries'] += 1
        for rule, label in [('L', 'L'), ('B', 'L2r')]:
            calls = events(rows, rule)
            require(len(calls) == int(q['baseline'][label]) and
                    (not calls or match(calls, q['file'], q['start_seconds']) == 0), 'baseline changed')
            totals[rule] += len(calls)
        union = historical_union(q)
        joint = not union and not events(rows, 'B')
        require(union == q['baseline']['L+S'] and joint == q['baseline']['neither'], 'joint miss differs')
        totals['second'] += union
        totals['joint_miss'] += joint
        proposals = [d for d in rows if d['reason'] == 'probe']
        if proposals:
            require(len(proposals) == 1 and not events(rows, 'B')
                    and match([proposal(proposals[0])], q['file'], q['start_seconds']) == 0, 'uncreditable')
            maps.update(placement(proposals[0], q['start_seconds'], q['reference_start_seconds'], q['speed']))
            targets.add(q['file'])
            totals['reachable'] += 1
            totals['joint'] += joint
            totals[q['join']] += 1
            totals['centred'] += abs(proposals[0]['fit']['centre'] - q['start_seconds'] - 7.5) <= .75
    totals['targets'] = len(targets)
    expected = dict(queries=936, L=10, B=19, second=19, joint_miss=916, reachable=385,
                    joint=384, targets=85, long=215, loud=170, centred=341)
    passed = dict(totals) == expected and reasons['reference'] == 1 and totals['reachable'] >= 47
    return {'totals': totals, 'reasons': reasons, 'placement': maps, 'pass': passed}


def scores(d):
    parts = d['projection']['counts']
    audit = [[0]*4 for _ in range(8)]
    bands = Counter()
    for g, _, _, _, positive, peak in d['projection']['probes']:
        bands[g] += 1
        require(bands[g] <= (12 if g < 8 else 8), 'cap exceeded')
        for i, x in enumerate([1, positive, peak, positive and peak]):
            audit[g//4][i] += x
    require(parts == audit, 'probe counts differ')

    def metric(outer, inner):
        rates = [Fraction(row[outer if b < 2 else inner], max(row[0], 24 if b < 2 else 16))
                 for b, row in enumerate(parts)]
        return min(*rates[:2], sorted(rates[2:])[-3])

    return dict(T=metric(1, 1), strict=metric(2, 2), hits=max(d['native'][0], d['shift'][0]),
                joint=metric(3, 3), outer=metric(3, 1))


def diagnostic(folder):
    reasons = Counter()
    for i in range(3):
        for arm in ARMS:
            for q, rows in traces(folder / str(i), arm):
                slot = q['block'] % 20
                q.update(file=slot if arm == 'source' or arm.startswith('both') else None,
                         copy=slot+20 if arm not in ('source', 'absent') else None,
                         ambiguous=arm.endswith('15'), arm=arm)
                calls = {k: events(rows, k) for k in ('L', 'B')}
                proposals = []
                q['placement'] = Counter()
                for d in rows:
                    reasons[d['reason']] += 1
                    if d['reason'] == 'probe':
                        e = proposal(d)
                        unsafe = evaluate(calls['B'], [e], q)['unsafe']
                        if e[0] == q['file']:
                            q['placement'].update(placement(d, q['onset'], q['a']/HZ, q['speed']/100))
                        proposals.append((e, unsafe, scores(d)))
                yield q, calls, proposals, reasons


def pilot(folder):
    data = list(diagnostic(folder))
    require(len(data) == 2400, 'incomplete matrix')
    cuts = {k: 0 for k in RULES}
    counts = defaultdict(Counter)
    maxima = {}
    blocks = defaultdict(set)
    ledger = []
    for q, calls, props, _ in data:
        arm = q['arm']
        bad = [(e, s) for e, unsafe, s in props if unsafe]
        counts[arm].update(q['placement'])
        counts[arm].update(queries=1, eligible=len(props), unsafe=len(bad), no_probe=int(not props),
                           wrong=sum(e[0] != q['file'] for e, _ in bad),
                           wrong_copy=sum(e[0] == q['copy'] for e, _ in bad))
        if bad:
            blocks[arm].add(q['block'])
        worst = {k: max((s[k] for _, s in bad), default=0) for k in RULES}
        for k in RULES:
            cuts[k] = max(cuts[k], worst[k])
            maxima.setdefault(arm, Counter())[k] = max(maxima[arm][k], worst[k])
        ledger.append(dict(query=q['query'], arm=arm, eligible=len(props), unsafe=[u for _, u, _ in props],
                           worst={k: str(v) for k, v in worst.items()}))
    results = defaultdict(lambda: defaultdict(Counter))
    gains = defaultdict(set)
    by_level = defaultdict(Counter)
    by_speed = defaultdict(Counter)
    primary = []
    for (q, calls, props, reasons), row in zip(data, ledger, strict=True):
        arm = q['arm']
        choices = {k: [e for e, _, s in props if s[k] > cuts.get(k, cuts['T'])]
                   for k in (*RULES, *ABLATIONS)}
        observed = {k: evaluate(calls[k], [], q) for k in ('L', 'B')}
        observed.update({k: evaluate(calls['B'], additions, q) for k, additions in choices.items()})
        for k, answer in observed.items():
            answer['gain'] = int(answer['clean'] > observed['B']['clean'])
            answer['loss'] = int(answer['clean'] < observed['B']['clean'])
            results[arm][k].update(answer)
            if arm == 'source' and answer['gain']:
                gains[k].add(q['block'])
        row['observed'] = observed
        if arm == 'source':
            primary.append(q)
            for k, answer in observed.items():
                by_level[q['join']][k] += answer['clean']
                by_speed[q['speed']][k] += answer['clean']
    write(folder / 'ledger.json', ledger)
    counts_by_block = {q['block']: q for q in primary}
    require(len(counts_by_block) == 60 and len(primary) == 240, 'primary changed')
    summary = results['source']
    net = {k: summary[k]['gain']-summary[k]['loss'] for k in RULES}
    needed = {k: summary['T']['gain']-summary[k]['gain'] for k in ABLATIONS}
    conditions = dict(gain=net['T'] >= 12, outer=needed['outer'] >= 1,
                      exposed=any(counts[a]['wrong_copy'] for a in ('only8', 'only10', 'only12')),
                      better=net['T'] > net['strict'],
                      safe=all(v[k]['unsafe'] == v[k]['loss'] == 0 for v in results.values() for k in RULES))
    sample = list(counts_by_block.values())
    repeated = []
    for q in sample:
        other = [(x['pos'], x['pos'] + 25*HZ) for x in sample if x['bed'] == q['bed'] and x != q]
        repeated.append(rg.reuse(q['pos'], 25*HZ, other)/(25*HZ))
    reuse = dict(within_bed=sum(repeated)/60, target=sum(x['reuse'] for x in sample)/60, bed=sum(x['bed_reuse'] for x in sample)/60,
                 disjoint=sum(x['reuse'] == 0 for x in sample), contexts=len({x['bed'] for x in sample}),
                 donors=len({x['donor'] for x in sample}), targets=len({x['target'] for x in sample}))
    return dict(counts=counts, exposed_blocks={k: len(blocks[k]) for k in ARMS}, results=results,
                reasons=reasons, net=net, required=needed, conditions=conditions, reuse=reuse,
                by_level=by_level, by_speed=by_speed, gain_blocks={k: len(gains[k]) for k in RULES},
                cuts={k: str(v) for k, v in cuts.items()},
                maxima={a: {k: str(v) for k, v in m.items()} for a, m in maxima.items()},
                passed=all(conditions.values()))


if __name__ == '__main__':
    folder = Path(sys.argv[1])
    require(folder.name in ('reach', 'pilot'), 'unknown stage')
    result = (reach if folder.name == 'reach' else pilot)(folder)
    write(folder / 'result.json', result)
    if folder.name == 'reach':
        require(result['pass'], 'reach discrepancy or low reach')
