#!/usr/bin/env python3
"""1080. Check the original and extended designs, then pair both searches and the recount."""

import argparse
from collections import Counter, defaultdict
import json
import math
import statistics
from pathlib import Path
import random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fixed_hit_replay as fh
import mixing_conditions as mc
from public_rescues import require, sc, wr

RULES = ('L', 'L+S', 'L2r')
METRICS = ('n', *RULES, 'miss', 'rescued', 'both', 'second', 'recount', 'neither',
           'measured', 'multiple', 'A', 'B', 'C', 'frozen', 'lost_search', 'lost_recount')


def validate_audio(out, q):
    data = (out / 'queries' / (q['name'] + '.wav')).read_bytes()
    require(mc.gp.sha256(data) == q['sha256'], 'render changed')
    return data


def check_design(out, design, batch):
    rows = json.loads((out / 'plays.json').read_text())
    indexed = {q['name']: q for q in rows}
    require(len(indexed) == len(rows) == 1872, 'missing or repeated play')
    for i, pad, start, speeds in list(mc.schedule())[39 * batch:39 * (batch + 1)]:
        target = design['targets'][i]
        beds = [set(), set()]
        for length, speed in zip(mc.LENGTHS, speeds, strict=True):
            for slot in range(2):
                for join, (fade, _) in mc.JOINS.items():
                    pair = []
                    for half in (1, 0):
                        q = indexed.pop(f'p{i:03}-{length}-{slot}-{join}-{half}')
                        onset = pad + (2 - half) * mc.FLANK
                        hz = mc.HZ
                        require(q['target'] == target and q['fold'] == design['fold_of'][target]
                                and q['reference_start_seconds'] == start / hz
                                and q['speed'] == speed / 100 and q['length_seconds'] == length
                                and q['join'] == join and q['fade_seconds'] == fade
                                and q['start_sample'] == onset and q['start_seconds'] == onset / hz
                                and q['end_seconds'] == (onset + length * hz) / hz
                                and q['phase_seconds'] == onset % (10 * hz) / hz
                                and q['seconds'] == length + 20 and q['slot'] == slot
                                and q['surroundings'] in design['surroundings'], 'invalid plan')
                        beds[slot].add((q['surroundings'], q['context_sample']))
                        samples = validate_audio(out, q)[58:]
                        a = (onset - mc.FLANK) * 4
                        b = a + (length + 10) * hz * 4
                        require(len(samples) == (length + 20) * hz * 4 and samples[:a] == bytes(a)
                                and samples[b:] == bytes(len(samples) - b), 'bad silence padding')
                        pair.append(samples[a:b])
                    require(pair[0] == pair[1], 'phase pair changed audio')
        require(all(len(s) == 1 for s in beds) and len({name for s in beds for name, _ in s}) == 2,
                'contexts repeated or changed')
    return rows


def validate_record(rec, item, members, audit):
    first = rec['first']
    for d, e in zip(first, item['detections'], strict=True):
        require(all(d[k] == e[k] for k in ('asset', 'hits', 'windows', 'start_seconds',
                                          'end_seconds', 'speed')), 'first report mismatch')
    for d in first + rec['second']:
        require(d['asset'] in members and d['confident'] == (wr.search_strength(d) >= 240),
                'confidence or membership mismatch')
        if d.get('clamped'):
            require(not d.get('measured') and d['hits'] < 40, 'unresolved fit above floor')
            audit['clamps'] += 1
    # Unlike 1030 allow flagged low-count clamps, recording their unavailability.
    fh.validate(dict(rec, **{k: [d for d in rec[k] if not d.get('clamped')]
                             for k in ('first', 'second')}))
    n, bad = wr.check_record(rec)
    require(not bad, 'native replay differs')
    audit['measured'] += n
    audit['queries'] += 1


def read_arm(out, runs, rows, arm, members, audit):
    expected = mc.truth(out, rows, arm)
    require(json.loads((out / f'truth-{arm}.json').read_text()) == expected, 'wrong arm or labels')
    records = wr.read_evidence(runs / arm / 'evidence.jsonl')
    report = json.loads((runs / arm / 'reports' / f'external-mixes-truth-{arm}.json').read_text())
    require(report['indexed_assets'] == len(members) and len(records) == len(expected['mixes']),
            'wrong index or evidence count')
    result = {}
    for item, planned in zip(report['mixes'], expected['mixes'], strict=True):
        mix = item['mix']
        key = mix['name']
        require(key == planned['mix']['name'] and abs(mix['seconds'] - planned['mix']['seconds']) < 1e-9
                and key not in result, 'wrong report order or duration')
        for actual, label in zip(mix['plays'], planned['mix']['plays'], strict=True):
            for k, value in label.items():
                observed = actual.get(k, False if k == 'key_locked' else None)
                require(abs(observed - value) < 1e-9 if isinstance(value, float) else observed == value,
                        'wrong report label')
        rec = records[key]
        validate_record(rec, item, members, audit)
        calls = sc.Record(rec)
        if arm == 'present':
            play, = mix['plays']
            span = (play['start_seconds'], play['end_seconds'])
            counted = sc.score_play(calls.events('L', 240), play['asset'], span)['any']
            require(counted == (item['score']['plays'][0]['level'] == 'confident'),
                    'report credit differs')
        result[key] = calls
    return result


def decide(original, search, recount, fits, label, method):
    miss = not original
    rescued = miss and search
    flags = fh.witnesses(fits, label, method) if rescued else set()
    # Frozen winners may be lost, but no replacement is allowed (1071).
    frozen = False
    if rescued:
        spans = sc.merge([f['C'].span for f in fits if f['C'].passes()])
        for f in fits:
            selected = f['C']
            if (not f['zero'].passes() and selected.passes()
                    and fh.credited(selected.span, label, method)
                    and any(a <= selected.span[0] and b >= selected.span[1]
                            and fh.credited((a, b), label, method) for a, b in spans)):
                frozen = True
    if method == 'any':
        require(miss or (search and recount), 'positive-overlap success lost')
    return dict(n=1, L=original, **{'L+S': search}, L2r=recount, miss=miss, rescued=rescued,
                both=rescued and recount, second=rescued and not recount,
                recount=miss and recount and not search, neither=miss and not search and not recount,
                measured=rescued and bool(fits), multiple=rescued and len(fits) > 1,
                A='A' in flags, B='B' in flags, C='C' in flags, frozen=frozen,
                lost_search=original and not search, lost_recount=original and not recount)


def paired(q, present, held):
    target = q['target']
    label = (q['start_seconds'], q['end_seconds'])
    scores = []
    errors = {}
    for rule in RULES:
        score = sc.score_play(present.events(rule, 240), target, label)
        omitted = held.events(rule, 240)
        errors[rule] = dict(other=len(score['others']), omitted=len(omitted),
                            false_events=score['false_events'], omitted_events=sum(map(len, omitted.values())))
        scores.append(score)
    fits = []
    if any(not scores[0][m] and scores[1][m] for m in fh.SCORES):
        fits = [fh.replay(c, label) for c in present.target_first[target]]
        require(fh.events(fits, ('zero', 'A')) == present.events('L2r', 240).get(target, []),
                'recount disagreement')
    strengths = {}
    for arm, calls in [('present', present), ('held', held)]:
        other = sc.strongest_other(calls, target)
        strengths[arm] = {k: other[k][0] for k in RULES}
        # Even below the replay floor, L2r includes the native zero-grid decision.
        strengths[arm]['L2r'] = max(other['L'][0], other['L2r'][0])
    return dict(strengths=strengths, target=target, context=q['surroundings'], length=q['length_seconds'],
                speed=q.get('speed', .97), join=q['join'], half=int(q['phase_seconds'] >= 5),
                slot=q.get('slot'), errors=errors,
                **{m: decide(*(s[m] for s in scores), fits, label, m) for m in fh.SCORES})


def score_batch(out, runs, rows, design, audit):
    held = {}
    for arm, members in mc.gp.library_members(design):
        calls = read_arm(out, runs, rows, arm, set(members), audit['present' if arm == 'present' else 'held'])
        if arm == 'present':
            present = calls
        else:
            require(held.keys().isdisjoint(calls), 'overlapping folds')
            held.update(calls)
    require(present.keys() == held.keys(), 'absent query mismatch')
    return [paired(q, present[q['name']], held[q['name']]) for q in rows]


def counts(rows, method):
    return {k: sum(q[method][k] for q in rows) for k in METRICS}


def ratio(a, b):
    return a / b if b else None


def cell(rows, method):
    scores = counts(rows, method)
    targets = {k: len({q['target'] for q in rows if q[method][k]}) for k in METRICS}
    errors = {}
    for rule in RULES:
        items = [q['errors'][rule] for q in rows]
        errors[rule] = {k: sum(e[k] for e in items) for k in items[0]}
        for k in ('other', 'omitted'):
            errors[rule][k + '_queries'] = sum(bool(e[k]) for e in items)
            errors[rule][k + '_targets'] = len({q['target'] for q in rows if q['errors'][rule][k]})
    margins = {arm: {k: 240 - max(q['strengths'][arm][k] for q in rows) for k in RULES}
               for arm in ('present', 'held')}
    difference = 100 * (scores['L2r'] - scores['L+S']) / scores['n']
    return dict(plays=scores, targets=targets, errors=errors, margins=margins,
                retention=ratio(scores['both'], scores['rescued']),
                difference=difference, absolute_difference=abs(difference),
                all_kept=targets['rescued'] - targets['second'])


def interval(values, draws):
    valid = sorted(x for x in values if x is not None)
    skip = len(valid) // 40
    limits = [valid[skip], valid[-skip - 1]] if len(valid) >= .99 * draws else None
    return dict(ci=limits, empty=draws - len(valid))


def groups(rows, key):
    out = defaultdict(list)
    for row in rows:
        out[row[key]].append(row)
    return out


def bootstrap(rows, method, draws=10000):
    by_target = groups(rows, 'target')
    vectors = []
    for key in sorted(by_target):
        block = by_target[key]
        s = counts(block, method)
        vectors.append((s['n'], s['L2r'] - s['L+S'], s['rescued'], s['both'], s['B'], s['C']))
    rng = random.Random(18406)
    estimates = defaultdict(list)
    for _ in range(draws):
        sample = (rng.choice(vectors) for _ in vectors)
        n, delta, rescued, both, b, c = map(sum, zip(*sample))
        estimates['difference'].append(100 * delta / n)
        estimates['absolute_difference'].append(100 * abs(delta) / n)
        for k, x in [('retention', both), ('B', b), ('C', c)]:
            estimates[k].append(ratio(x, rescued))
    return {k: interval(v, draws) for k, v in estimates.items()}


def sensitivity(rows, method):
    values = []
    for context in sorted(groups(rows, 'context')):
        s = counts([q for q in rows if q['context'] != context], method)
        values.append((ratio(s['both'], s['rescued']), ratio(100 * (s['L2r'] - s['L+S']), s['n'])))
    shares = [p for p, _ in values if p is not None]
    differences = [d for _, d in values if d is not None]
    return dict(contexts=len(values), undefined=len(values) - len(shares),
                retention=[min(shares), max(shares)] if shares else None,
                difference=[min(differences), max(differences)] if differences else None)


def contrasts(rows, draws=10000):
    """Changes in the paired recall difference, holding the sampled targets fixed."""
    targets = groups(rows, 'target')
    vectors = []

    def delta(part):
        return sum(q['any']['L2r'] - q['any']['L+S'] for q in part) / len(part)

    for key in sorted(targets):
        block = targets[key]
        joins = {k: delta(v) for k, v in groups(block, 'join').items()}
        halves = groups(block, 'half')
        vectors.append((joins['long'] - joins['fade'], joins['loud'] - joins['long'],
                        delta(halves[1]) - delta(halves[0])))
    rng = random.Random(18406)
    estimates = [[], [], []]
    for _ in range(draws):
        for values, col in zip(estimates, zip(*(rng.choice(vectors) for _ in vectors))):
            values.append(100 * sum(col) / len(col))
    labels = ['long_minus_fade', 'loud_minus_long', 'late_minus_early']
    return {k: dict(points=100 * sum(v) / len(v), **interval(sample, draws))
            for k, v, sample in zip(labels, zip(*vectors), estimates)}


def table(rows, method, control=False):
    subsets = {'all': rows}
    if not control:
        subsets['both_long'] = [q for q in rows if q['join'] in ('long', 'loud')]
    for axis in ('join', 'length', 'speed', 'half', 'slot'):
        for label, block in groups(rows, axis).items():
            if label is not None:
                subsets[f'{axis}_{label}'] = block
    result = {}
    for name, block in subsets.items():
        result[name] = cell(block, method)
        if not control and (method == 'any' or name in ('all', 'both_long')):
            result[name]['bootstrap'] = bootstrap(block, method)
        if name in ('all', 'both_long'):
            result[name]['omit_context'] = sensitivity(block, method)
    for join, joined in groups(rows, 'join').items():
        for length, block in groups(joined, 'length').items():
            result[f'{join}_{length}'] = cell(block, method)
            for axis in ('half', 'speed'):
                for label, subset in groups(block, axis).items():
                    result[f'{join}_{length}_{axis}_{label}'] = cell(subset, method)
    return result


def robustness(primary):
    if any(e['other'] or e['omitted'] for e in primary['all']['errors'].values()):
        return 'failed'
    outcome = 'robust'
    for name in ('all', 'both_long'):
        intervals = primary[name]['bootstrap']
        share = intervals['retention']['ci']
        delta = intervals['difference']['ci']
        if (share and share[1] < .90) or (delta and (delta[0] > 2 or delta[1] < -2)):
            return 'failed'
        if primary[name]['targets']['rescued'] < 40:
            outcome = 'unresolved'
        if not (share and share[0] > .90 and delta and -2 < delta[0] <= delta[1] < 2):
            outcome = 'unresolved'
    return outcome


def verify_control(design, root):
    ref = mc.recipe.REFERENCES[mc.recipe.matching(root)]
    rows = design['queries']
    for q in rows:
        validate_audio(root / 'Q', q)
    audit = defaultdict(Counter)
    pairs = score_batch(root / 'Q', root / 'R', rows, design, audit)
    for m in fh.SCORES:
        total = counts(pairs, m)
        require([total[k] for k in (*RULES, 'both', 'second', 'recount', 'neither',
                                    'A', 'B', 'C', 'frozen')] ==
                [463, 559, ref.totals['L2r@240'], *ref.misses.values(), 94, 94, ref.strict, 94],
                'control mismatch')
        for rule in RULES:
            require([sum(q[m][rule] for q in pairs if q['length'] == t and q['join'] == j)
                     for t in mc.LENGTHS for j in ('cut', 'fade')] == ref.cells[rule + '@240'],
                    'control cells differ')
    return dict(audit=audit, **{m: table(pairs, m, True) for m in fh.SCORES})


def edge_levels(rows):
    results = {}
    for join, block in groups(rows, 'join').items():
        if join == 'cut':
            continue
        results[join] = {}
        for i, side in enumerate(('in', 'out')):
            db = [20 * math.log10(q['context_rms'][i] / q['target_edges'][i])
                  for q in block if q['target_edges'][i]]
            results[join][side] = dict(silent_targets=len(block) - len(db),
                                       median_db=statistics.median(db) if db else None,
                                       context_louder=sum(x > 0 for x in db))
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('control', type=Path)
    parser.add_argument('--study', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    root = args.control.resolve()
    design = mc.control(root)
    result = {'control': verify_control(design, root)}
    if args.study:
        pairs = []
        audit = defaultdict(Counter)
        levels = []
        for batch in range(3):
            out = args.study.resolve() / str(batch)
            rows = check_design(out, design, batch)
            levels.extend(rows)
            pairs.extend(score_batch(out, out / 'R', rows, design, audit))
        result['audit'] = audit
        result['contrasts'] = contrasts(pairs)
        result['levels'] = dict(edges=edge_levels(levels),
                                max_peak=max(q['peak'] for q in levels),
                                min_target=min(q['target_rms'] for q in levels),
                                min_overlap=min(x for q in levels for x in q['context_rms']),
                                differing_scores=sum(q['any'] != q['event'] for q in pairs))
        result.update({m: table(pairs, m) for m in fh.SCORES})
        result['robustness'] = robustness(result['any'])
    with args.output.open('x') as dest:
        json.dump(result, dest, indent=1, sort_keys=True, allow_nan=False)
        dest.write('\n')


if __name__ == '__main__':
    main()
