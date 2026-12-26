"""1280. Check release selection, chain reconstruction, fits and the final files."""

from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chain_evidence as audit
import chain_model as model
import compatible_run as run
import short_fits as fits
import short_score as prior
from compatible_run import (ARMS, BATCHES, GROUPS, RULES, SEEDS, SLOTS, checked, data,
                            digest, old, require, safe, scratch, sources, write)


def recover(raw, kept):
    additions = []
    ties = Counter()
    for name in sorted({line.name for line in raw}):
        winners = [l for l in kept if l.name == name]
        if model.edges(winners):
            continue
        ordered = sorted((l for l in raw if l.name == name), key=lambda l: (l.window, -l.hits))
        pairs = model.edges(ordered)
        if pairs:
            scores = [a.hits+b.hits for a, b in pairs]
            best = max(scores)
            ties[name] = int(scores.count(best) > 1)
            additions.extend(l for l in pairs[scores.index(best)] if l not in winners)
    return sorted(kept + additions, key=lambda l: (l.name, l.window)), ties


def read_raw(lines, size):
    raw = []
    for line in lines:
        if line.startswith(b'@rung '):
            rung = audit.event(line)[1]
            start = len(raw)
        elif line.startswith(b'@raw '):
            asset, window, *fields = audit.event(line)[1]
            require(0 <= asset < size, 'unknown asset')
            raw.append(model.Line(f'{asset}.wav', window, *rung, *fields))
        elif line.startswith(b'@bins '):
            require(len(raw)-start == audit.event(line)[1][3], 'raw count')
    return raw


def decode(lines, root, hashes, case, revision, settings, mode):
    arm, rule, j = case
    members = ARMS[arm]
    audit.query(lines, root, j, rule)
    path = f'{SLOTS[arm]}-{rule}/{j:02}.json'
    report = checked(root / path, hashes[path])
    clean = [l for l in lines if not l.startswith(b'@raw ')]
    raw = read_raw(lines, len(members))
    parsed = audit.parse(clean, False)
    winners = model.distinct(raw)[0]
    expected, ties = recover(raw, winners) if mode == 'pair' else (winners, Counter())
    require(parsed.search.lines == expected, 'candidate selection')
    shifted = rule == 'shifted'
    stream = fits.trace.edge.events(b'\n'.join(clean[1:]))
    files = fits.query(stream, shifted, 33, members, report['plays'])
    require(next(stream, None) is None, 'trace tail')
    confident = {r for p in report['plays'] if p['confidence'] == 'confident'
                 for r in [members[int(n[0])] for n in [p['asset'], *p['same_audio']]]}
    segments = prior.length.decode(report, root, arm, {'length': 25}, j, rule, revision, settings)
    require(confident == {r for r, group in segments.items()
                          if any(s['confidence'] == 'confident' for s in group)}
            == {r for r, f in files.items() if any(fits.strong(x, shifted) for x in f.reported)},
            'confidence mismatch')
    # Include fits later suppressed or reported only on shifted evidence.
    measurements = tuple(l for l in clean if l.startswith(
        (b'@chain ', b'@fit ', b'@measured ', b'@control ', b'@hit ', b'@bins2 ')))
    facts = {}
    for i, role in enumerate(members):
        name = f'{i}.wav'
        f = files[role]
        counts = f.counts()
        if mode == 'baseline' and role == 'a' and not f.proposed:
            counts['raw_links'] = len(model.edges([l for l in raw if l.name == name]))
            counts['distinct_links'] = len(model.edges([l for l in winners if l.name == name]))
        counts.update(raw=sum(l.name == name for l in raw), lines=sum(l.name == name for l in expected),
                      tied_pair=ties[name], measured=sum(bool(x.first) for x in f.fits),
                      samples=sum(x.end-x.start for x in f.fits),
                      local=sum(bool(x.first) and fits.strong(x, shifted) for x in f.fits),
                      final=int(role in confident))
        facts[role] = dict(counts)
    state = dict(names=''.join(sorted(confident)), roles=facts)
    return state, (raw, parsed.search, parsed.rungs, measurements, prior.old.original(segments)), clean


def compare_archive(lines, previous, root, hashes, original, saved, case, rev, old_rev):
    arm, rule, j = case
    slot = SLOTS[arm]
    audit.query(previous, original, j, rule)
    require(lines[1:] == previous[1:], '1260 trace changed')
    path = f'{slot}-{rule}/{j:02}.json'
    a = audit.normalized(checked(root / path, hashes[path]), rev, root, slot, j)
    b = audit.normalized(checked(original / path, saved[path]), old_rev, original, slot, j)
    require(a == b, '1260 report changed')


def family(task):
    seed, dest, outputs, archive, settings, mode = task
    result = {}
    for i, slots in GROUPS.items():
        key = f'{seed}/{i}'
        root = dest / key
        original = old.scratch() / 'run' / key
        hashes, saved = outputs[key], archive[key]
        require(run.inventory(root) == hashes, 'frozen reports')
        stream = audit.trace(root, hashes)
        previous = audit.trace(original, saved)
        for arm in ARMS:
            path = SLOTS[arm] + '.json'
            new = checked(root / path, hashes[path])
            before = checked(original / path, saved[path])
            rev, old_rev = new.pop('revision'), before.pop('revision')
            require(new == before, 'catalogue')
            first = {}
            for rule in RULES:
                for j, (q, phase, period) in enumerate(BATCHES[i]):
                    earlier = next(previous)
                    if j not in slots:
                        continue
                    case = arm, rule, j
                    state, common, clean = decode(next(stream), root, hashes, case, rev, settings, mode)
                    require(first.setdefault(j, common) == common, 'first pass or first grid changed')
                    if mode == 'baseline':
                        compare_archive(clean, earlier, root, hashes, original, saved, case, rev, old_rev)
                    else:
                        require(audit.parse(earlier, False).rungs == common[2], 'ladder changed')
                    k = q['key'], phase, period, arm, rule
                    require(k not in result, 'duplicate')
                    result[k] = (state, digest(repr(common[0]).encode()))
        require(next(stream, None) is None and next(previous, None) is None, 'trace count')
    require(len(result) == 480, 'family size')
    return result


def frozen(dest, log, mode, inputs):
    require(safe(dest).parent == safe(log).parent == scratch() and dest.name.startswith('run'),
            'session scope')
    lines = data(log).decode().splitlines()
    require(len(lines) == 3 and lines[-1] == 'EXIT=0' and lines[1].startswith('Frozen evidence '),
            'observation status')
    record = checked(dest / 'frozen.json', lines[1].split()[2])
    require(lines[0] == 'Frozen inputs ' + record['inputs'], 'input pin')
    build = checked(dest / 'inputs.json', record['inputs'])
    run.pins(build)
    require(build['mode'] == mode and build['inputs'] == run.expected(inputs)
            and set(record['outputs']) == set(build['inputs']), 'observation scope')
    return record['outputs']


def verify(runs):
    sources()
    inputs, archive, _ = run.prior.archive()
    _, settings = prior.history(scratch())
    results = []
    for mode, dest, log in runs:
        outputs = frozen(dest, log, mode, inputs)
        tasks = [(s, dest, outputs, archive, settings, mode) for s in SEEDS]
        with ProcessPoolExecutor(max_workers=16) as pool:
            rows = dict(zip(SEEDS, pool.map(family, tasks), strict=True))
        results.append(rows)
        print(mode, 'verified', sum(map(len, rows.values())), flush=True)
    return results


def paired(a, b):
    for seed, q, phase, period, arm, rule in product(
            SEEDS, old.SHORT, old.PHASES, (0, 1), ARMS, RULES):
        key = q['key'], phase, period, arm, rule
        left, raw = a[seed][key]
        right, other = b[seed][key]
        require(raw == other, 'changed raw lines')
        yield dict(seed=seed, q=q, phase=phase, period=period, arm=arm, rule=rule,
                   base=left, pair=right)


if __name__ == '__main__':
    verify([('baseline', *map(Path, sys.argv[1:]))])
