"""1290. Verify the archive before inspecting crossing support on fixed fits."""

from concurrent.futures import ProcessPoolExecutor
from itertools import product
import json
from pathlib import Path
import sys

from support import outcome, passage, segment
import compatible_score as prior
import compatible_evidence as evidence
from compatible_evidence import (ARMS, BATCHES, GROUPS, RULES, SEEDS, SLOTS, checked,
                                 data, digest, old, require, safe, scratch, write)

PINS = '20b21b08bb26ad949c9ae19733bb0873e5a2c1f09c5cf5f87d2f1a1e0af00f22'
BASE = '5281e780b05613b5b7e04e540503949492147447'
EXPECTED = {('shifted', 0): (7, 3, 59, 45, 452, 43),
            ('shifted', 64): (9, 3, 63, 63, 455, 39),
            ('default', 0): (1, 1, 6, 6, 251, 25),
            ('default', 64): (8, 3, 7, 7, 257, 26)}


def verify_pins(root):
    manifest = data(root / 'results.sha256')
    require(digest(manifest) == PINS, '1280 checksum list')
    pins = {}
    for line in manifest.decode().splitlines():
        pin, name = line.split('  ')
        path = Path(name)
        pins[path] = pin
        require(path.is_relative_to(root) and digest(data(path)) == pin, 'archive changed')
    require(data(root / 'WORK-DONE') == b'9f6523b554418a75e73f5d2484f73564f2b73e98\n'
            and data(root / 'REGISTERED') == b'094273e65b14f6b8c0ff70f887bf4c6006a63a45\n',
            'wrong study')
    for log in ('identity', 'score'):
        require(data(root / (log + '.log')).splitlines()[-1] == b'EXIT=0', 'failed run')
    require(data(root / 'prior.json') == data(old.scratch() / 'result.json'), '1260 score pin')
    require(list(SEEDS) == list(range(192000, 192024)), 'calibration range')
    return pins


def replay(root):
    require(evidence.ProcessPoolExecutor is not ProcessPoolExecutor, 'use scoped pool wrapper')
    runs = [('baseline', root / 'run-base', root / 'baseline.log'),
            ('pair', root / 'run-pair', root / 'pair.log')]
    states = evidence.verify(runs)
    tables = prior.summarize(evidence.paired(*states))
    result = dict(tests=prior.criteria(tables), tables=tables)
    raw = json.dumps(result, sort_keys=True, indent=1, allow_nan=False) + '\n'
    require(raw.encode() == data(root / 'result.json'), '1280 score mismatch')
    return states


def additions(rows):
    return {(r['seed'], r['q']['key'], r['period'], role)
            for r in rows for role in r['pair']['names']
            if role in 'bc' and role not in r['base']['names']}


def check_cases(states):
    rows = [r for r in evidence.paired(*states) if r['q']['kind'] in ('before', 'after')]
    for (rule, phase), expected in EXPECTED.items():
        by_arm = [[r for r in rows if (r['rule'], r['phase'], r['arm']) == (rule, phase, arm)]
                  for arm in ('present', 'missing')]
        present, missing = by_arm
        extra = additions(present)
        require(len(present) == len(missing) == 576 and extra == additions(missing)
                and len(extra) == len({x[:-1] for x in extra}), 'unmatched addition')
        for group in by_arm:
            require(all(set(r['base']['names']) <= set(r['pair']['names']) for r in group),
                    'unexpected loss')
        gains = [r for r in present if 'a' in r['pair']['names'] and 'a' not in r['base']['names']]
        require((len(extra), len({x[0] for x in extra}), len(gains),
                 sum(r['pair']['names'] == 'a' for r in gains),
                 sum('a' in r['base']['names'] for r in present),
                 sum(len(set(r['base']['names']) & set('bc')) for r in present)) == expected,
                '1281 or 1282 counts')


def partial(task):
    seed, mode, hashes, states, catalogues = task
    dest = scratch() / ('run-' + mode)
    result = []
    for i, slots in GROUPS.items():
        key = f'{seed}/{i}'
        root = dest / key
        pins = hashes[key]
        stream = evidence.audit.trace(root, pins)
        for arm, members in ARMS.items():
            slot = SLOTS[arm]
            meta = checked(root / (slot + '.json'), pins[slot + '.json'])
            require(meta['names'] == [f'{j}.wav' for j in range(len(members))]
                    and meta['stats'] == catalogues[arm] and meta['stats']['assets'] == len(members)
                    and meta['stats']['audio_seconds'] == 84*len(members)
                    and meta['stats']['index']['postings'] > 0, 'catalogue membership')
            for rule, j in product(RULES, slots):
                lines = next(stream)
                q, phase, period = BATCHES[i][j]
                if q['kind'] not in ('before', 'after'):
                    continue
                evidence.audit.query(lines, root, j, rule)
                copy = passage(q, phase, period)
                name = f'{slot}-{rule}/{j:02}.json'
                plays = checked(root / name, pins[name])['plays']
                events = evidence.fits.trace.edge.events(b'\n'.join(
                    line for line in lines[1:] if not line.startswith(b'@raw ')))
                shifted = rule == 'shifted'
                files = evidence.fits.query(events, shifted, 33, members, plays)
                require(next(events, None) is None, 'incomplete binding')
                state = states[q['key'], phase, period, arm, rule][0]
                for role, f in files.items():
                    segments = [segment(x, shifted, copy) for x in f.reported]
                    status = outcome(segments)
                    require(bool(status['passing']) == (role in state['names']), 'file level')
                    result.append(dict(seed=seed, side=q['kind'], join=q['join'], onset=q['onset'],
                                       phase=phase, period=period, arm=arm, rule=rule, file=role,
                                       edge=copy.edge, names=state['names'], segments=segments,
                                       **status))
        require(next(stream, None) is None, 'extra trace')
    return result


def census(states, pins):
    catalogues, _ = evidence.prior.history(scratch())
    results = []
    for mode, rows in zip(prior.MODES, states, strict=True):
        manifest = scratch() / ('run-' + mode) / 'frozen.json'
        hashes = checked(manifest, pins[manifest])['outputs']
        tasks = [(s, mode, hashes, rows[s], {a: catalogues[s][a] for a in ARMS}) for s in SEEDS]
        with ProcessPoolExecutor(max_workers=8) as pool:
            results.append([r for group in pool.map(partial, tasks) for r in group])
    require(len(results[0]) == 576*4*7, 'partial census')
    for a, b in zip(*results, strict=True):
        for key in ('seed', 'side', 'join', 'onset', 'phase', 'period', 'arm', 'rule', 'file'):
            require(a[key] == b[key], 'mismatched file')
        if a['passing']:
            require(a['segments'] == b['segments'], 'previously confident evidence changed')
        b['previous'] = a['names']
    return results[1]


def main():
    root = scratch()
    dest = safe(root.parent / 's207')
    output = safe(dest / sys.argv[1])
    require(output.parent == dest and output.suffix == '.json' and not output.exists(),
            'fresh session output required')
    commit = data(dest / 'REGISTERED').decode().strip()
    require(old.git('rev-parse', commit + '^').decode().strip() == BASE
            and not old.git('diff', '--name-only', commit, '--', ':/scripts/splice'),
            'registration changed')
    pins = verify_pins(root)
    states = replay(root)
    check_cases(states)
    print('1280 byte replay and matched cohorts verified', flush=True)
    records = census(states, pins)
    verify_pins(root)
    write(output, records)
    print(len(records), 'paired file observations', digest(data(output)))
