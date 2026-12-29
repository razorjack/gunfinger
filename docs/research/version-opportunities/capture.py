"""Recreate 1000 renders, prescribe membership and compare ordered detections."""
from ast import literal_eval
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

import real_versions as rv
from nominate import Line, nominate


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def matrix(recs, directions, cases):
    groups = defaultdict(set)
    for family, source, *_ in directions:
        groups[family].update(rv.copies(recs, source))
    for path, case in cases.items():
        name = path.name
        source = case['truth'][0]
        relative = case['relative']
        copies = rv.copies(recs, source)
        family = groups[case['family']]
        pool = set(recs)
        states = dict(present=pool, absent=pool - copies)
        if len(copies) > 1:
            states['rip'] = pool - {source}
        if case['kind'] == 'cue':
            background = pool - family
            states.update(both=background | {source, relative},
                          only=background | {relative}, source=background | {source})
        for arm, members in states.items():
            check(set(case['truth'][1:]) <= members, 'lost blend partner')
            yield dict(query=name, arm=arm, members=sorted(members), **case)


def plan(root):
    _, recs, directions, partner = rv.material(root)
    cases = {}
    for pilot in (True, False):
        cases.update(rv.queries(root, directions, partner, pilot))
    rows = list(matrix(recs, directions, cases))
    check(len(cases) == 156 and len(rows) == 462, 'incomplete plan')
    rv.save(root / 'design.json', dict(rows=rows, recs=recs, directions=directions))
    rv.save(root / 'renders.json', {path.name: digest(path) for path in cases})
    names = sorted(recs)
    batches = defaultdict(list)
    for row in rows:
        key = row['arm'], tuple(row['members'])
        batches[key].append(row['query'])
    with (root / 'jobs').open('x') as out:
        print(*names, file=out)
        for (_, members), queries in batches.items():
            print(*(names.index(n) for n in members), '|', *queries, file=out)


def compare(root):
    with (root / 'clean.txt').open() as clean, (root / 'trace.txt').open() as trace:
        ordinary = (row for row in trace if not row.startswith(('K ', 'F_samples ')))
        for a, b in zip(clean, ordinary, strict=True):
            check(a == b, 'observer changed output')


def detection(row, traces, order, durations):
    _, asset, mode, stage, grade, count, hits, rest = row.split(' ', 7)
    values, key = rest.split(' Detection ', 1)
    speed, *_ = literal_eval(values)
    i = int(asset)
    hits, count = int(hits), int(count)
    expected = 'Confident' if hits >= 240 and count >= 3 else 'Possible' if hits >= 60 else 'Weak'
    check(grade == expected and mode in ('Turntable', 'KeyLocked'), 'grade or mode')
    if stage != 'Fitted':
        check(grade == 'Weak' and hits < 10, 'missing fit')
        return Line(i, order, hits, grade, frozenset(), False, speed, None, durations[i])
    offset, windows = traces['Detection ' + key]
    ids = frozenset(w for w, _ in windows)
    check(len(ids) == len(windows) == count and sum(len(h) for _, h in windows) == hits,
          'window count')
    check(all(len(h) >= 3 and all(int(t / 625) == w for t in h) for w, h in windows),
          'anchor assignment')
    return Line(i, order, hits, grade, ids, mode == 'Turntable', speed, offset, durations[i])


def searches(root):
    cutoff = None
    with (root / 'trace.txt').open() as src:
        header = next(src)
        check(header.startswith('S 82 ') and 'lines-chains-v3' in header and
              'rate=8000' in header and 'hop=128' in header, 'unexpected search')
        for row in src:
            tag, _, value = row.strip().partition(' ')
            if tag == 'K':
                cutoff = int(value.removeprefix('Some(').removesuffix(')'))
            elif tag == 'I':
                members, durations = [], []
                postings = int(value)
            elif tag == 'A':
                name, duration = value.split()
                members.append(name)
                durations.append(int(duration))
            elif tag == 'Q':
                name, samples = value.split()
                lines, traces = [], {}
            elif tag == 'F_samples':
                key, offset, windows = value.split(' | ')
                observation = float(offset), literal_eval(windows)
                check(traces.setdefault(key, observation) == observation, 'ambiguous fit')
            elif tag == 'D':
                lines.append(detection(row.strip(), traces, len(lines), durations))
            elif tag == 'E':
                check(cutoff is not None, 'missing skip cutoff')
                yield name, members, postings, cutoff, int(samples), lines
            else:
                raise ValueError('unknown trace record')


def capture(root, build):
    plan(root)
    for variant in ('clean', 'trace'):
        with (root / 'jobs').open() as jobs, (root / f'{variant}.txt').open('x') as out:
            subprocess.run([build / variant, root], stdin=jobs, stdout=out, check=True)
    seal(root)


def seal(root):
    compare(root)
    with (root / 'blind.jsonl').open('x') as out:
        for query, members, postings, cutoff, samples, lines in searches(root):
            print(json.dumps(dict(query=query, members=members, postings=postings, cutoff=cutoff,
                                  samples=samples, lines=[vars(d) for d in lines],
                                  nominations=nominate(lines, samples)), default=sorted), file=out)


if __name__ == '__main__':
    capture(*map(Path, sys.argv[1:]))
