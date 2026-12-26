"""1270. Validate 1260 first, then require an unchanged report and trace per replay."""

from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from itertools import product
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chain_model as model
import chain_probe as run
import short_score as prior
from boundary_score import normalized
from chain_probe import (BATCHES, GROUPS, PINS, SEEDS, checked, data, digest, old, require,
                         safe, scratch, write)
from short_timing import ARMS, RULES, SLOTS


def baseline():
    _, _, result = run.archive()
    base = old.scratch()
    outputs = prior.frozen(base, base / 'run', PINS['run/frozen.json'])
    saved, settings = prior.history(base)
    with ProcessPoolExecutor(max_workers=16) as pool:
        rows = list(pool.map(prior.check_family, [(s, base / 'run', outputs, saved[s], settings)
                                                 for s in SEEDS]))
        for rule in RULES:
            controls = [q for q in old.HISTORY if q['kind'] == 'private' and q['length'] == 24
                        and q['join'] == 'cut']
            require(sum(r[q['key'], None, None, 'present', rule][0] == {'a'}
                        for r in rows for q in controls) == 48, 'positive controls')
        actual = prior.summarize(pool.map(prior.summarize_family, [
            (s, base / 'run', outputs, row) for s, row in zip(SEEDS, rows, strict=True)]))
    require(actual == result, '1260 score mismatch')
    return actual


def groups(raw):
    lines = []
    for line in raw.splitlines():
        if line.startswith(b'@'):
            lines.append(line)
            if line == b'@end []':
                yield lines
                lines = []
    require(not lines, 'unfinished trace')


def event(line):
    tag, values = line.split(b' ', 1)
    return tag, json.loads(values)


def query(lines, root, j, rule):
    require(event(lines[0]) == (b'@query', [str(root / 'queries' / f'{j:02}.wav'),
                                           rule == 'shifted']), 'trace query')


@dataclass
class Evidence:
    search: model.Search
    rungs: dict
    raw: list
    posts: dict
    maxima: dict
    fits: list


def parse(lines, replay):
    rungs, posts, maxima = {}, {}, {}
    raw, kept, proposed, selected = [], [], [], []
    current = None
    for line in lines[1:]:
        if line.startswith((b'@chain ', b'@end ')):
            break
        tag, values = event(line)
        if tag == b'@rung':
            current = tuple(values)
            require(current not in rungs, 'duplicate rung')
            rungs[current] = []
            start = len(raw)
            source = []
        elif tag == b'@points':
            require(current is not None, 'points outside rung')
            rungs[current].append(values)
        elif tag == b'@post':
            window, hits = values
            key = (*current, window)
            require(replay and hits and key not in posts, 'posting order')
            posts[key] = hits
            maxima[key], clusters = model.clusters(hits, window, *current)
            source.extend(clusters)
        elif tag == b'@raw':
            asset, window, offset, hits, first, last = values
            require(replay and 0 <= asset < 4, 'raw asset')
            raw.append(model.Line(f'{asset}.wav', window, *current, offset, hits, first, last))
        elif tag == b'@bins':
            rungs[current].append(values)
            if replay:
                require(values[3] == len(raw)-start and
                        [x for x in raw[start:] if x.name == '0.wav'] == source,
                        'posting clusters')
        elif tag == b'@candidate':
            kept.append(model.Line(*values))
        elif tag == b'@proposed':
            proposed.append(tuple(values))
        elif tag == b'@selected':
            selected.append(tuple(values))
        else:
            raise ValueError('unexpected discovery event')
    require(list(rungs) == model.LADDER and all(len(r) == 2 for r in rungs.values()), 'rung order')
    if replay:
        require(model.distinct(raw)[0] == kept, 'distinct reconstruction')
    fits = [tuple(event(line)[1][1]) for line in lines if line.startswith(b'@chain ')]
    require(fits == [ids for ids in selected if model.weight(kept, ids) >= 10], 'fit membership')
    return Evidence(model.verify(kept, proposed, selected), rungs, raw, posts, maxima, fits)


def trace(root, hashes):
    raw = data(root / 'cli.log')
    require(digest(raw) == hashes['cli.log'], 'trace digest')
    return groups(raw)


def paired(root, hashes, previous, saved, i):
    require(run.inventory(root, GROUPS[i]) == hashes, 'new inventory')
    a, b = [checked(r / '1.json', h['1.json']) for r, h in ((root, hashes), (previous, saved))]
    rev, old_rev = a.pop('revision'), b.pop('revision')
    require(a == b, 'catalogue')
    result = {}
    for j, lines in zip(GROUPS[i], trace(root, hashes), strict=True):
        query(lines, root, j, 'shifted')
        path = f'1-shifted/{j:02}.json'
        new = checked(root / path, hashes[path])
        original = checked(previous / path, saved[path])
        require(normalized(new, rev, root, '1', j) == normalized(original, old_rev, previous, '1', j),
                'changed report')
        result[j] = lines
    return result


def family(task):
    seed, outputs, dest, new = task
    evidence, answers = {}, {}
    for i, cases in enumerate(BATCHES):
        key = f'{seed}/{i}'
        root = old.scratch() / 'run' / key
        saved = outputs[key]
        fresh = paired(dest / key, new[key], root, saved, i) if i in GROUPS else {}
        stream = trace(root, saved)
        for arm, rule in product(ARMS, RULES):
            for j, (q, phase, period) in enumerate(cases):
                lines = next(stream)
                query(lines, root, j, rule)
                if phase is None:
                    continue
                case = q['key'], phase, period, arm
                name = f'{SLOTS[arm]}-{rule}/{j:02}.json'
                report = checked(root / name, saved[name])
                found = {ARMS[arm][int(f[0])] for p in report['plays']
                         if p['confidence'] == 'confident' for f in [p['asset'], *p['same_audio']]}
                answers[case, rule] = found
                replay = arm == 'present' and rule == 'shifted' and j in fresh
                if replay:
                    extra = fresh.pop(j)
                    require(lines[1:] == [l for l in extra[1:] if not l.startswith((b'@post ', b'@raw '))],
                            '1260 trace changed')
                    lines = extra
                item = parse(lines, replay)
                if rule == 'shifted':
                    previous = evidence[case]
                    require(previous.search == item.search and previous.rungs == item.rungs,
                            'rule altered first pass')
                evidence[case] = item
        require(not fresh and next(stream, None) is None, 'trace inventory')
    require(len(evidence) == 240 and len(answers) == 480, 'family inventory')
    return evidence, answers


def verified(dest, pin):
    inputs, original, _ = run.archive()
    frozen = checked(dest / 'frozen.json', pin)
    record = checked(dest / 'inputs.json', frozen['inputs'])
    run.pins(record)
    outputs = frozen['outputs']
    require(record['inputs'] == run.expected(inputs) and set(outputs) == set(record['inputs']),
            'new batch inventory')
    with ProcessPoolExecutor(max_workers=16) as pool:
        return list(pool.map(family, [(s, original, dest, outputs) for s in SEEDS]))


def output(path):
    require(safe(path).parent == scratch() and path.suffix == '.json' and not path.exists(),
            'new session score required')


if __name__ == '__main__':
    path = Path(sys.argv[1])
    output(path)
    run.sources()
    write(path, baseline())
    require(digest(data(path)) == PINS['result.json'], '1260 byte replay')
    print('1260 replay passed')
