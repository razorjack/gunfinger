"""1100. Paired, retrospective checks on freshly verified 1062 and 1081 results."""

from collections import Counter, defaultdict
from fractions import Fraction
import json
import random

import hit_sufficiency as hs
import mixing_score as ms
import reproduce_public as recipe
from fixed_hit_replay import credited, grid, inside, replay, select
from public_rescues import require, sc, wr


def empirical(pairs):
    """Integer multiplicities for all n**n ordered draws of n intact blocks."""
    n = len(pairs)
    # Pack the two sums in one integer, including signed changes. The
    # denominator never carries into the numerator, even on the last draw.
    radix = n * max(d for a, d in pairs) + 1
    weights = Counter(a * radix + d for a, d in pairs)
    law = {0: 1}
    for _ in pairs:
        nxt = defaultdict(int)
        for key, count in law.items():
            for offset, weight in weights.items():
                nxt[key + offset] += count * weight
        law = nxt
    require(sum(law.values()) == n**n, 'incomplete empirical law')
    mass = Counter()
    for key, count in law.items():
        a, d = divmod(key, radix)
        if d:
            mass[Fraction(a, d)] += count
        else:
            require(a == 0, 'nonzero contribution without eligibility')
    valid = sum(mass.values())
    limits = []
    cumulative = 0
    for value, count in sorted(mass.items()):
        cumulative += count
        while len(limits) < 2 and cumulative * 40 >= (1, 39)[len(limits)] * valid:
            limits.append(str(value))
    return dict(interval=limits if valid * 100 >= 99 * n**n else None,
                empty=(n**n - valid) / n**n, perfect=mass[1] / valid if valid else None)


def histogram(vectors):
    return [[*pair, count] for pair, count in sorted(Counter(vectors).items())]


def sensitivity(pairs):
    num, den = map(sum, zip(*pairs))
    estimates = [(num - a) / (den - d) for a, d in pairs if den != d]
    return dict(range=[min(estimates), max(estimates)] if estimates else None,
                undefined=len(pairs) - len(estimates))


def sampled(pairs, seed, draws=10000):
    rng = random.Random(seed)
    values = []
    for _ in range(draws):
        num, den = map(sum, zip(*(rng.choice(pairs) for _ in pairs)))
        values.append(ms.ratio(num, den))
    return ms.interval(values, draws)


def blocks(rows, key):
    groups = defaultdict(Counter)
    for r in rows:
        groups[r[key]].update(r['counts'])
    return [v for _, v in sorted(groups.items())]


def design_change(control, extension, draws=10000):
    """Compare two render designs on the same roster, without matching individual plays."""
    def by_target(rows):
        return {key: (sum(r['counts']['both'] for r in group),
                      sum(r['counts']['rescued'] for r in group),
                      sum(r['counts']['delta'] for r in group), len(group))
                for key, group in ms.groups(rows, 'target').items()}

    old, new = by_target(control), by_target(extension)
    require(old.keys() == new.keys(), 'target roster changed')
    pairs = [old[t] + new[t] for t in sorted(old)]
    rng = random.Random(18701)
    retention, gap = [], []
    for _ in range(draws):
        b, x, d, n, bb, xx, dd, nn = map(sum, zip(*(rng.choice(pairs) for _ in pairs)))
        retention.append(bb / xx - b / x if x and xx else None)
        gap.append(dd / nn - d / n)
    return dict(retention=ms.interval(retention, draws), difference=ms.interval(gap, draws))


def statistics(rows, control):
    targets, contexts = (blocks(rows, k) for k in ('target', 'context'))
    require(len(targets) == 117 and len(contexts) == 24, 'incomplete block frame')
    metrics = dict(search_gain=('rescued', 'n'), recount_gain=('recount_gain', 'n'),
                   difference=('delta', 'n'), retention=('both', 'rescued'),
                   in_label=('B', 'rescued'), strict=('C', 'rescued'),
                   sufficient=('frozen', 'rescued'), identical=('identical', 'rescued'))
    if control:
        metrics.update(feasible=('possible', 'miss'), retention97=('both', 'rescued'))
    estimates = {}
    for name, (a, d) in metrics.items():
        pairs = [(r[a], r[d]) for r in targets if name not in ('retention97', 'feasible') or r['miss']]
        groups = [(r[a], r[d]) for r in contexts]
        num, den = map(sum, zip(*pairs))
        require((num, den) == tuple(map(sum, zip(*groups))), 'block sums disagree')
        estimate = dict(numerator=num, denominator=den, target_histogram=histogram(pairs),
                        context_histogram=histogram(groups), omit_context=sensitivity(groups))
        if control or d == 'n':
            estimate['targets'] = empirical(pairs)
        if control:
            estimate['contexts'] = empirical(groups)
        else:
            estimate['sample'] = sampled(pairs, 18406)
        estimates[name] = estimate
    complete = sum(r['rescued'] > 0 and not r['second'] for r in targets)
    zero = sum(not r['rescued'] for r in targets)
    return dict(estimates=estimates, no_rescues=zero, complete=complete,
                no_rescue_contexts=sum(not r['rescued'] for r in contexts),
                loss_contexts=sum(bool(r['second']) for r in contexts),
                loss_targets=sum(bool(r['second']) for r in targets),
                columns=['rescued', 'A', 'B', 'C', 'frozen', 'identical'],
                joint=histogram(tuple(r[k] for k in ('rescued', 'A', 'B', 'C', 'frozen', 'identical'))
                                for r in targets))


def witness(candidates, label, method):
    """Require one alignment throughout. A missing vector stays in the denominator."""
    require(len(candidates) <= 1, 'multiple measured first fits on a rescue')
    if not candidates:
        return Counter(unavailable=1)
    c, = candidates
    fit = replay(c, label)
    frozen = fit['zero'].ids & inside(c, label)
    require(not fit['zero'].passes() and not select(c, frozen, grid(c, 0)).passes(),
            'rescue passed at zero')
    trace = hs.diagnostic(c, label)
    survivors = fit['C'].ids
    require(survivors <= frozen, 'replacement entry in frozen selection')
    counts = Counter(measured=1)
    for k in ('enough hits', 'enough windows', 'numerical', 'emitted', 'merged'):
        counts[k] = trace[k]
    eligible = True
    for k in ('A', 'B', 'C', 'frozen'):
        selection = fit['C' if k == 'frozen' else k]
        if k == 'frozen':
            eligible = True
        eligible &= selection.passes() and (k != 'C' or survivors == frozen)
        counts[k + '_count'] = eligible
        events = sc.merge([selection.span] if eligible else [])
        eligible &= bool(events) and credited(selection.span, label, method)
        counts[k + '_span'] = eligible
        counts[k] = eligible and sc.score_play({'t': events}, 't', label)[method]
        eligible = counts[k]
    require(counts['frozen'] == trace[method + ' first pass'], '1071 disagreement')
    failure, = [k.split()[-1] for k, v in trace.items() if k.startswith(method + ' first ') and v]
    counts['frozen outcome ' + failure] = 1
    full = fit['A'].ids
    counts['identical'] = counts['A'] and full == frozen
    counts['original'] = counts['A'] and full == fit['zero'].ids
    counts['includes_frozen'] = counts['A'] and full >= frozen
    if counts['frozen']:
        loss = len(frozen - survivors)
        counts['lost'] = loss > 0
        counts['loss size ' + str(loss)] = 1
        for k in ('A', 'B'):
            counts[k + ' equals frozen'] = fit[k].ids == frozen
            counts[k + ' includes frozen'] = frozen <= fit[k].ids
            for relation in ('equals survivors', 'includes survivors', 'restores lost'):
                key = k + ' ' + relation
                counts[key] = trace[key]
                counts['loss ' + key] = loss > 0 and trace[key]
        counts['loss ties'] = trace['ties'] if loss else 0
        counts['without B'] = not counts['B']
        counts['no loss outside C'] = not loss and not counts['C']
        counts['loss bins mixed'] = trace['adjacent wide']
        counts['loss middle'] = trace['loss bin 2/3']
        counts['small bins'] = trace['small bins']
    return counts


def classify(q, calls, method):
    t = q['target']
    label = q['start_seconds'], q['end_seconds']
    l, x, y = [sc.score_play(calls.events(k, 240), t, label)[method] for k in ms.RULES]
    require(not l or (x and y), 'lost original success')
    s = Counter(n=1, L=l, L2r=y, miss=not l, rescued=x and not l, both=x and y and not l,
                second=x and not y, recount=y and not x, neither=not x and not y,
                recount_gain=y and not l, delta=y - x)
    s['L+S'] = x
    if s['rescued']:
        s.update(witness(calls.target_first[t], label, method))
        require(s['A'] == s['both'], 'shared credit and full witness disagree')
    return s


def placement(calls, q, possible, method):
    """0851's raw cause uses label-restricted counts, W2 uses full zero-grid spans."""
    label = q['start_seconds'], q['end_seconds']
    t = q['target']
    candidates = calls.target_first[t]
    counts = [select(c, inside(c, label), grid(c, 0)) for c in candidates]
    raw = any(len(s.ids) >= 240 for s in counts)
    w2 = sc.score_play(calls.events('W2', 240), t, label)[method]
    require(not any(s.passes() for s in counts), 'clipped pass at zero on miss')
    return (int(possible), int(w2), int(raw))


def batch(rows, path, continuous, groups):
    records = wr.read_evidence(path / 'present/evidence.jsonl')
    require(len(rows) == len(records), 'unexpected evidence count')
    result = []
    for q in rows:
        calls = sc.Record(records.pop(q['name']))
        for method in ('any', 'event'):
            s = classify(q, calls, method)
            if continuous is not None and s['miss']:
                key = placement(calls, q, continuous[q['name']] > 0, method)
                groups[method][key] += 1
                s['possible'], s['W2'], s['raw'] = key
                s['feasible_neither'] = key[0] and s['neither']
            if method == 'any':
                primary = s
            else:
                require(primary == s, 'score definitions disagree on a play')
        result.append(dict(target=q['target'], context=q['surroundings'], join=q['join'], counts=primary))
    return result


def summarize(rows, reference, control, population='all'):
    counts = Counter()
    for row in rows:
        counts.update(row['counts'])
    for method in ('any', 'event'):
        cell = reference[method][population]
        for k in (*ms.RULES, 'n', 'miss', 'rescued', 'both', 'second', 'recount', 'neither',
                  'measured', 'A', 'B', 'C', 'frozen'):
            require(counts[k] == cell['plays'][k], f'{method} total differs for {k}')
    require(counts['lost'] + counts['C'] + counts['no loss outside C'] == counts['frozen'],
            'frozen and strict partitions differ')
    stats = statistics(rows, control)
    if not control:
        boot = reference['any'][population]['bootstrap']
        for key, old in [('retention', 'retention'), ('in_label', 'B'), ('strict', 'C')]:
            require(stats['estimates'][key]['sample'] == boot[old], 'target resampling changed')
        lo, hi = stats['estimates']['difference']['sample']['ci']
        require(all(abs(a * 100 - b) < 1e-10 for a, b in zip((lo, hi), boot['difference']['ci'],
                                                          strict=True)), 'paired interval differs')
    targets = blocks(rows, 'target')
    distinct = {k: sum(bool(r[k]) for r in targets) for k in
                ('L', 'L+S', 'L2r', 'rescued', 'both', 'second', 'recount', 'B', 'C', 'frozen', 'identical')}
    return dict(counts=counts, distinct=distinct, **stats)


def audit(out):
    root = out / 'control'
    reference = json.loads((out / 'result.json').read_text())
    design = json.loads((root / 'Q/plays.json').read_text())
    score = json.loads((root / 'score.json').read_text())
    continuous = {p['name']: p['one'] for p in score['continuous']['plays_each']}
    groups = defaultdict(Counter)
    rows = batch(design['queries'], root / 'R', continuous, groups)
    require(groups['any'] == groups['event'], 'placement tables disagree')
    cross = groups['any']
    require([sum(n * k[i] for k, n in cross.items()) for i in range(3)] == [165, 166, 166],
            'placement, W2 or raw margin differs')
    control = summarize(rows, reference['control'], True)
    control['possible_W2_raw'] = [[*k, n] for k, n in sorted(cross.items())]
    expected = {'identical': 33, 'original': 38, 'feasible_neither': 63,
                'enough hits': 96, 'enough windows': 94, 'emitted': 94, 'merged': 94,
                'loss A includes survivors': 45, 'loss A equals survivors': 19,
                'loss B includes survivors': 45, 'loss B equals survivors': 21,
                'A restores lost': 0, 'B restores lost': 0, 'lost': 46, 'loss ties': 13,
                'loss middle': 46, 'loss bins mixed': 46, 'small bins': 0}
    if recipe.matching(root) == recipe.CURRENT:
        expected.update({'feasible_neither': 64, 'lost': 45, 'loss ties': 12,
                         'loss middle': 45, 'loss bins mixed': 45})
    for key, n in expected.items():
        require(control['counts'][key] == n, f'control disagreement for {key}')
    ever = [{r['target'] for r in rows if r['counts'][k]} for k in ms.RULES]
    require(ever[0] == ever[1] == ever[2] and len(ever[0]) == 114, 'control target sets differ')
    extended = []
    for i in range(3):
        path = out / 'study' / str(i)
        extended.extend(batch(json.loads((path / 'plays.json').read_text()), path / 'R', None, groups))
    long = [r for r in extended if r['join'] in ('long', 'loud')]
    return dict(control=control, extension=summarize(extended, reference, False),
                both_long=summarize(long, reference, False, 'both_long'),
                change=design_change(rows, extended))
