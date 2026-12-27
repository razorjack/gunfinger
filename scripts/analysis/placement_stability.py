"""1360. Score five-second placement pairs from a completed 1080 run, without audio."""

import argparse
import csv
from collections import Counter, defaultdict
from itertools import product
import json
from pathlib import Path
import random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mixing_conditions as mc
import window_repeat as repeat
from public_rescues import require, sc
from reproduce_mixing import BATCHES, PINS, recipe, verify

RULES = dict(default='L@240', search='L+S@240', recount='L2r@240',
             second='second@240', shifted='L@5@240')
POLICIES = ('default', 'search', 'recount')
CONTRASTS = (('default', 'search'), ('default', 'recount'), ('search', 'recount'))
STATES = ('00', '10', '01', '11')  # Earlier start first.
PAIRS = 'ff0937164c00511cdb1650fbfc85c4e00563b396cb88bfa77d8a14e8c0492f41'
SUMMARY = '303ed9a9dcc6b6224054cd621780bc872ded097a4abf4edf3a96e9f07c6cf4e9'


def group(rows, key):
    groups = defaultdict(list)
    for row in rows:
        groups[key(row)].append(row)
    return groups


def ordered(rows, pad):
    a, b = sorted(rows, key=lambda q: q['start_sample'])
    varying = {'name', 'sha256', 'start_sample', 'start_seconds', 'end_seconds', 'phase_seconds'}

    def fixed(q):
        return {k: v for k, v in q.items() if k not in varying}

    require(fixed(a) == fixed(b) and a['name'] != b['name'] and a['sha256'] != b['sha256'],
            'different blend or repeated render')
    require(0 <= pad < mc.FLANK, 'bad pad')
    for q, onset in ((a, pad + mc.FLANK), (b, pad + 2 * mc.FLANK)):
        length = q['length_seconds']
        require(q['start_sample'] == onset and q['start_seconds'] == onset / mc.HZ
                and q['end_seconds'] == (onset + length * mc.HZ) / mc.HZ
                and q['phase_seconds'] == onset % (10 * mc.HZ) / mc.HZ
                and q['seconds'] == length + 20, 'wrong start, duration or phase')
    return a, b


def design_pairs(rows, design, batch):
    groups = group(rows, lambda q: (q['target'], q['length_seconds'], q['slot'], q['join']))
    require(len({q['name'] for q in rows}) == len(rows) == 1872, 'missing or repeated play')
    for i, pad, sample, speeds in list(mc.schedule())[39 * batch:39 * (batch + 1)]:
        target = design['targets'][i]
        beds = [set(), set()]
        for length, speed in zip(mc.LENGTHS, speeds, strict=True):
            for slot, join in product(range(2), mc.JOINS):
                pair = ordered(groups.pop((target, length, slot, join)), pad)
                q = pair[0]
                require(q['reference_start_seconds'] == sample / mc.HZ
                        and q['speed'] == speed / 100 and q['fold'] == design['fold_of'][target]
                        and q['surroundings'] in design['surroundings']
                        and q['fade_seconds'] == mc.JOINS[join][0], 'unexpected blend')
                beds[slot].add((q['surroundings'], q['context_sample']))
                yield pair
        require(all(len(s) == 1 for s in beds) and len({n for s in beds for n, _ in s}) == 2,
                'wrong context allocation')
    require(not groups, 'unexpected cell')


def read_archive(path):
    verify(path / 'summary.json', SUMMARY)
    verify(path / 'pairs.jsonl', PAIRS)
    rows = {}
    with (path / 'pairs.jsonl').open() as stream:
        for item in map(json.loads, stream):
            if item['study'] == 'extension':
                key = item['design']['name'], item['arm']
                require(key not in rows, 'duplicate decision')
                rows[key] = item
    require(len(rows) == 11232, 'missing decision')
    return rows


def check_archive(archive, q, arm, calls, version, changes):
    row = archive.pop((q['name'], arm))
    side = 'before' if version == recipe.ORIGINAL else 'after'
    require(row['design'] == q and json.loads(json.dumps(calls)) == row[side],
            'replay disagrees with archive')
    for name, key in RULES.items():
        a, b = row['before'][key], row['after'][key]
        counts = changes['present' if arm == 'present' else 'omitted'][name]
        counts['queries'] += 1
        counts['files'] += a['events'].keys() != b['events'].keys()
        if arm == 'present':
            for score in ('any', 'event'):
                counts[score] += a[score] != b[score]


def replay(root, version, archive, changes):
    verify(root / 'control/score.json', recipe.REFERENCES[version].score)
    for name, pin in zip(('control-check', 'result', 'statistics'), PINS[version], strict=True):
        verify(root / f'{name}.json', pin)
    control = root / 'control/Q/plays.json'
    verify(control, recipe.DESIGN)
    design = repeat.read(control)
    for batch, pin in enumerate(BATCHES):
        base = root / 'study' / str(batch)
        verify(base / 'plays.json', pin)
        rows = repeat.read(base / 'plays.json')
        pairs = list(design_pairs(rows, design, batch))
        answers = defaultdict(dict)
        for arm, members in mc.gp.library_members(design):
            records, _ = repeat.load_arm(base, rows, arm, set(members), False)
            for q in rows:
                present = arm == 'present'
                if not present and arm != f"fold-{q['fold']}":
                    continue
                rec, item = records.pop(q['name'])
                calls = repeat.decisions(q, rec, present, False)
                if present:
                    repeat.check_credit(item, calls)
                check_archive(archive, q, arm, calls, version, changes)
                answers[q['name']][present] = calls
            require(not records, 'unpaired reports')
        for pair in pairs:
            yield blend(pair, answers)
    require(not archive, 'unpaired archived decisions')


def outcomes(events, held, target, label):
    score = sc.score_play(events, target, label)
    return dict(name=target in events, clean=set(events) == {target}, blank=not events,
                wrong=bool(score['others']), any=score['any'], event=score['event'],
                false_event=bool(score['false_events']), omitted=bool(held))


def bits(first, last):
    return f'{int(first)}{int(last)}'


def blend(pair, answers):
    q, _ = pair
    row = dict(target=q['target'], context=q['surroundings'], duration=q['length_seconds'],
               speed=q['speed'], join=q['join'])
    for name, key in RULES.items():
        results = []
        for play in pair:
            calls = answers[play['name']]
            label = play['start_seconds'], play['end_seconds']
            results.append(outcomes(calls[True][key]['events'], calls[False][key]['events'],
                                    play['target'], label))
        a, b = results
        row[name] = {m: bits(a[m], b[m]) for m in a}
        for present, field in ((True, 'files_changed'), (False, 'omitted_files_changed')):
            early, late = (answers[p['name']][present][key]['events'] for p in pair)
            row[name][field] = early.keys() != late.keys()
    return row


def four(states):
    counts = Counter(states)
    return {s: counts[s] for s in STATES}


def transition(left, right):
    counts = Counter(zip(left, right, strict=True))
    matrix = {a: {b: counts[a, b] for b in STATES} for a in STATES}
    moves = {}
    for i, side in enumerate(('early', 'late')):
        moves[side] = four(bits(a[i], b[i]) for a, b in counts.elements())
    return dict(matrix=matrix, moves=moves)


def table(rows, score='any'):
    states = {r: [q[r][score] for q in rows] for r in POLICIES}
    return dict(pairs=len(rows), targets=len({q['target'] for q in rows}),
                contexts=len({q['context'] for q in rows}),
                counts={r: four(v) for r, v in states.items()},
                changed_targets={r: len({q['target'] for q in rows if q[r][score] in ('01', '10')})
                                 for r in POLICIES},
                transitions={f'{a}_to_{b}': transition(states[a], states[b]) for a, b in CONTRASTS})


def reference(original, union):
    """Allocate the observed additions uniformly among misses, separately by start."""
    counts = four(original)
    moves = transition(original, union)['moves']
    require(not any(m['10'] for m in moves.values()), 'union lost positive overlap')
    early, late = (moves[s]['01'] for s in ('early', 'late'))
    zero = counts['00']
    p = early / (zero + counts['01']) if early else 0
    q = late / (zero + counts['10']) if late else 0
    # Each newly reached blend consumes one addition before it can earn a second.
    total = counts['11'] + early + late
    most_new = min(zero, early + late)
    least_new = max(0, early - counts['01'], late - counts['10'])
    return dict(minimum=total - most_new, maximum=total - least_new, observed=union.count('11'),
                expected=counts['11'] + p * counts['01'] + q * counts['10'] + p * q * zero)


def references(rows, key):
    result = {}
    for rule in ('search', 'recount'):
        total = Counter()
        for cell in group(rows, key).values():
            total.update(reference([r['default']['any'] for r in cell], [r[rule]['any'] for r in cell]))
        result[rule] = dict(total, expected=round(total['expected'], 4))
    return result


def metrics(rows):
    values = {}
    for name in POLICIES:
        c = four(q[name]['any'] for q in rows)
        values[name] = dict(twice=c['11'], either=len(rows) - c['00'], once=c['01'] + c['10'])
    for a, b in CONTRASTS:
        values[f'{a}_to_{b}'] = {k: values[b][k] - v for k, v in values[a].items()}
    return {f'{rule}.{key}': n for rule, data in values.items() for key, n in data.items()}


def sensitivity(rows, draws=10000):
    targets = group(rows, lambda q: q['target'])
    contexts = group(rows, lambda q: q['context'])
    blocks = [metrics(targets[t]) for t in sorted(targets)]
    require(len({len(x) for x in targets.values()}) == 1, 'unequal target weights')
    # Reuse one draw for every comparison, including zero-change targets.
    rng = random.Random(21401)
    indices = [rng.choices(range(len(blocks)), k=len(blocks)) for _ in range(draws)]
    dropped = []
    for subset in contexts.values():
        affected = {q['target'] for q in subset}
        keep = [q for q in rows if q['target'] not in affected]
        dropped.append((metrics(keep), len(keep)))
    output = {}
    for metric in blocks[0]:
        counts = sorted(b[metric] for b in blocks)
        samples = sorted(sum(blocks[i][metric] for i in draw) for draw in indices)
        trim = draws // 40
        k = (len(blocks) + 9) // 10
        leave = [m[metric] / n for m, n in dropped]
        output[metric] = dict(target_histogram=dict(sorted(Counter(counts).items())),
                              target_95_counts=[samples[trim], samples[-1-trim]],
                              drop_tenth_counts=[sum(counts[:-k]), sum(counts[k:])],
                              drop_context_rates=[round(min(leave), 6), round(max(leave), 6)])
    return dict(metrics=output, pairs_left=[min(n for _, n in dropped), max(n for _, n in dropped)],
                context_pairs=sorted(map(len, contexts.values())))


def exchange_reference(rows):
    # With exact translation, the opposite Default decision supplies the other grid.
    opposite = [r['default']['any'][::-1] for r in rows]
    ideal = ['00' if state == '00' else '11' for state in opposite]
    result = {}
    for component, policy in [('second', 'search'), ('shifted', 'recount')]:
        result[component] = transition(opposite, [r[component]['any'] for r in rows])
        result[policy] = transition(ideal, [r[policy]['any'] for r in rows])
    return result


def report(rows):
    require(len(rows) == 2808 and len({r['target'] for r in rows}) == 117
            and len({r['context'] for r in rows}) == 24, 'incomplete design')
    checks = {}
    for name in RULES:
        checks[name] = {}
        for key in rows[0][name]:
            values = [r[name][key] for r in rows]
            if key.endswith('_changed'):
                checks[name][key] = sum(values)
            else:
                checks[name][key] = four(values)
                if key in ('name', 'clean', 'event'):
                    checks[name][key + '_vs_any'] = sum(v != r[name]['any']
                                                        for v, r in zip(values, rows, strict=True))
    cells = {}
    for fields in (('duration',), ('speed',), ('join',), ('duration', 'join'),
                   ('duration', 'speed', 'join')):
        for key, subset in group(rows, lambda r: tuple(r[f] for f in fields)).items():
            cells[' '.join(f'{f}={v}' for f, v in zip(fields, key, strict=True))] = table(subset)
    return dict(overall=table(rows), event=table(rows, 'event'), cells=cells, checks=checks,
                exchange=exchange_reference(rows),
                by_condition=references(rows, lambda r: (r['duration'], r['speed'], r['join'])),
                within_target=references(rows, lambda r: (r['duration'], r['target'], r['join'])),
                sensitivity=sensitivity(rows))


def figure(result, stream):
    writer = csv.writer(stream, lineterminator='\n')
    writer.writerow(['version', 'cell', 'policy', 'targets', 'pairs', 'twice', 'early_only',
                     'late_only', 'neither', 'either', 'once', 'changed_targets'])
    for cell, data in [('all', result['overall']), *sorted(result['cells'].items())]:
        for rule in POLICIES:
            c = data['counts'][rule]
            writer.writerow([result['version'], cell, rule, data['targets'], data['pairs'],
                             c['11'], c['10'], c['01'], c['00'], data['pairs'] - c['00'],
                             c['10'] + c['01'], data['changed_targets'][rule]])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('version', choices=PINS)
    parser.add_argument('run', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--pairs', type=Path, required=True, help='directory of both pinned 1350 files')
    parser.add_argument('--figure', type=Path, help='write aggregate counts as CSV')
    args = parser.parse_args()
    archive = read_archive(args.pairs)
    changes = {arm: {r: Counter() for r in RULES} for arm in ('present', 'omitted')}
    result = report(list(replay(args.run, args.version, archive, changes)))
    result['version'] = args.version
    result['version_changes'] = changes
    with args.output.open('x') as stream:
        json.dump(result, stream, indent=1, sort_keys=True, allow_nan=False)
        stream.write('\n')
    if args.figure:
        with args.figure.open('x', newline='') as stream:
            figure(result, stream)


if __name__ == '__main__':
    main()
