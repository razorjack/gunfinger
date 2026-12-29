"""Join the sealed blind observations to the frozen directions, never to tags."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys

from audit import joint, recount, verify_stages
from capture import check, rv
from nominate import Line, primary, rank


def direction(case):
    return int(case['query'].split('-')[0])


def stratum(i):
    if i // 2 in (4, 10):
        return 'weak'
    if i // 2 in (5, 7):
        return 'shared'
    return 'version'


def category(file, c, a, recs):
    if file == a:
        return 'exact'
    if recs[file] == recs[c]:
        return 'self_copy'
    if recs[file] == recs[a]:
        return 'alternate_copy'
    return 'other'


def stages(obs, c, a, recs):
    members = obs['members']
    counts = Counter(search=1)
    if c not in members:
        return counts
    counts['indexed'] += 1
    lines = [Line(**(d | {'windows': frozenset(d['windows'])})) for d in obs['lines']]
    found = [d for d in lines if members[d.file] == c]
    counts['returned'] += bool(found)
    counts['possible_up'] += any(d.grade != 'Weak' for d in found)
    top = primary(found)
    if not top:
        return counts
    counts['confident'] += 1
    counts['alternate_indexed'] += a in members
    counts['alternate_returned'] += any(members[d.file] == a for d in lines)
    counts['alternate_grade'] += any(members[d.file] == a and d.grade != 'Weak' for d in lines)
    choices = rank(top, lines)
    intended = next((r for r in choices if members[r[3]] == a), None)
    eligible = intended is not None
    counts['eligible'] += eligible
    pick = obs['nominations'][str(top.order)]
    if not pick:
        return counts
    counts['nominated'] += 1
    alternate = lines[pick['order']]
    kind = category(members[alternate.file], c, a, recs)
    counts[kind] += 1
    counts['possible_pick'] += alternate.grade == 'Possible'
    for k, tie in enumerate(pick['ties']):
        counts[f'tie{k}'] += tie
    if kind != 'exact':
        if eligible:
            counts[f'displaced_{kind}'] += 1
            fields = ('run', 'hits', 'start', 'file')
            reason = next(field for field, best, target in zip(fields, choices[0], intended)
                          if best != target)
            counts[f'lost_on_{reason}'] += 1
        return counts
    counts['online'] += 1  # Both reference durations came from complete decodes.
    if not pick['coupled']:
        return counts
    counts['coupled'] += 1
    counts['adequate'] += pick['steps'] >= 480
    return counts


def observations(root, design):
    batches = defaultdict(list)
    for case in design['rows']:
        batches[case['arm'], tuple(case['members'])].append(case)
    ordered = [case for batch in batches.values() for case in batch]
    with (root / 'blind.jsonl').open() as src:
        for case, row in zip(ordered, src, strict=True):
            obs = json.loads(row)
            check((case['query'], case['members']) == (obs['query'], obs['members']), 'wrong join')
            check(obs['nominations'] == recount(obs['lines'], obs['samples']), 'independent count')
            yield case, obs


def evaluate(root):
    design = rv.read(root / 'design.json')
    recs, directions = design['recs'], design['directions']
    neighbors = defaultdict(set)
    for i, (_, source, relative, *_) in enumerate(directions):
        if stratum(i) == 'version':
            neighbors[source].add(relative)
    totals, details, cues, errors = defaultdict(Counter), {}, {}, defaultdict(set)
    rows = list(observations(root, design))
    check(len(rows) == 462, 'incomplete observations')
    support = defaultdict(set)
    for case, obs in rows:
        i = direction(case)
        family, source, relative, *_ = directions[i]
        arm, kind, files = case['arm'], case['kind'], obs['members']
        check((family, source, relative) == (case['family'], case['truth'][0], case['relative']),
              'wrong direction')
        for role, c, a in [('relative', relative, source), ('source', source, relative)]:
            counts = stages(obs, c, a, recs)
            if verify_stages(obs, c, a, counts) and kind == 'cue' and arm in ('present', 'both'):
                support[role].add((arm, c, a))
            key = (i, kind, arm, role)
            check(key not in details, 'repeated cell')
            details[key] = counts
            for group in ('all', stratum(i), family, f'{stratum(i)}-{kind}', kind):
                totals[arm, role, group].update(counts)
            if kind == 'cue':
                cues[i, arm, role] = counts
        names, contributed = set(), set(case['truth'])
        related = set.union(*(neighbors[r] for r in contributed)) - contributed
        stats = Counter(search=1, decks=len(contributed))
        for d in obs['lines']:
            if d['grade'] != 'Confident':
                continue
            c = files[d['file']]
            names.add(recs[c])
            pick = obs['nominations'][str(d['order'])]
            label = 'played' if recs[c] in contributed else 'direct' if recs[c] in related else 'other'
            stats[label + '_lines'] += 1
            if pick:
                a = files[obs['lines'][pick['order']]['file']]
                stats[label + '_pick'] += 1
                stats[label + '_copy'] += recs[c] == recs[a]
                stats[label + '_to_played'] += recs[a] in contributed
                stats[label + '_to_first_file'] += a == source
                stats[label + '_usable_first'] += a == source and pick['coupled'] and pick['steps'] >= 480
        direct = names & related
        stats.update(right=len(names & contributed), direct=len(direct), other=len(names - contributed - related),
                     blank=not names, direct_search=bool(direct), alongside=bool(direct and names & contributed),
                     first=source in names, exact_relative=relative in names,
                     relative_error=relative in names - contributed)
        phase = 'pilot' if i < 2 else 'main'
        for group in (phase, phase + '-' + kind, family, 'all'):
            totals[arm, 'names', group].update(stats)
        for record in direct:
            for field, value in [('record', record), ('family', family), ('source', source)]:
                errors[phase, field].add(value)
    paired = set()
    for i, (family, *_) in enumerate(directions):
        for arm in ('present', 'both'):
            wrong, true = cues[i, arm, 'relative'], cues[i ^ 1, arm, 'source']
            counts = Counter(directions=1)
            for field in ('confident', 'eligible', 'exact', 'coupled', 'adequate'):
                counts[field + '_wrong'] = wrong[field]
                counts[field + '_true'] = true[field]
                counts[field] = wrong[field] * true[field]
            if wrong['adequate'] and true['eligible'] and not true['exact']:
                counts.update({k: n for k, n in true.items()
                               if k.startswith(('lost_on_', 'displaced_'))})
            if counts['adequate']:
                paired.add((arm, directions[i][2], directions[i][1]))
            for group in ('all', family, stratum(i), stratum(i) + '-' + str(i % 2)):
                totals[arm, 'paired', group].update(counts)
    check(joint(support) == paired, 'joint comparison')
    rv.save(root / 'cells.json', {' '.join(map(str, key)): value for key, value in details.items()})
    return dict(totals={' '.join(key): dict(value) for key, value in totals.items()},
                distinct={' '.join(key): len(value) for key, value in errors.items()},
                cutoffs=sorted({obs['cutoff'] for _, obs in rows}), paired=len(paired))


if __name__ == '__main__':
    print(json.dumps(evaluate(Path(sys.argv[1])), sort_keys=True, indent=2))
