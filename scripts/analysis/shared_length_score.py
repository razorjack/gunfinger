"""1200. Verify frozen reports, replay 1150 and count paired file changes."""

from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import shared_score as old_score
import shared_length as study
from shared_length import (ARMS, RULES, SEEDS, SIDES, LENGTHS, SLOTS, PINS, checked,
                           require, synth, write)


def history(old):
    base = old / 'run'
    outputs = checked(base / 'outputs.json', PINS['run/outputs.json'])
    require(set(outputs) == set(map(str, SEEDS)), 'wrong report families')
    # The unmodified 1150 reader expects ordinary files. Check each path first.
    for seed in SEEDS:
        root = base / str(seed)
        hashes = checked(root / 'reports.json', outputs[str(seed)])
        for arm, rule, q in product(ARMS, RULES, synth.design()):
            name = f"{arm}-{rule}/{q['key']}.json"
            checked(root / name, hashes.pop(name))
        require(not hashes, 'unexpected historical output')
    rows = list(old_score.paired_rows(base, 'calibration'))
    require(rows == checked(old / 'score/rows.json', PINS['score/rows.json'])
            and old_score.summarize(rows) == checked(old / 'score/tables.json', PINS['score/tables.json']),
            '1150 replay')
    return {(r['seed'], r['arm'], r['key']): r for r in rows}


def verify_run(old, dest, pin):
    frozen = checked(dest / 'frozen.json', pin)
    inputs = checked(dest / 'inputs.json', frozen['inputs'])['inputs']
    designs = study.plans(old)
    with ProcessPoolExecutor(max_workers=16) as pool:
        groups = pool.map(study.prepare, [(s, designs[s], None) for s in SEEDS])
        expected = {k: v for group in groups for k, v in group.items()}
    require(inputs == expected and set(inputs) == set(frozen['outputs']), 'changed design')
    for key in inputs:
        require(study.reports(dest / key) == frozen['outputs'][key], 'changed report inventory')
    return frozen['outputs']


def decode(report, root, arm, q, j, rule, revision, settings):
    slot = SLOTS[arm]
    actual = old_score.check_report(report, root, dict(q, key=f'{j:02}'), slot, rule)
    require(actual == dict(settings, library_revision=revision), 'settings or membership')
    members = ARMS[arm]
    names = {f'{i}.wav': m + '.wav' for i, m in enumerate(members)}
    for play in report['plays']:
        play['asset'] = names[play['asset']]
        play['same_audio'] = [names[n] for n in play['same_audio']]
    return old_score.evidence(report, rule, members)


def replay(row, pair, old):
    for rule in RULES:
        require(row[rule] == old[rule], 'historical outcome')
    require(dict(pair['shifted']) == old['files']
            and old_score.original(pair['default']) == old_score.original(old['files']),
            'historical evidence')


def block(root, hashes, seed, side, seconds, arm, settings, saved):
    slot = SLOTS[arm]
    n = len(ARMS[arm])
    path = slot + '.json'
    meta = checked(root / path, hashes[path])
    stats = meta['stats']
    require(meta['names'] == [f'{i}.wav' for i in range(n)] and stats['assets'] == n
            and stats['audio_seconds'] == 84*n and stats['index']['postings'] > 0, 'catalogue')
    for j, q in enumerate(study.cues(side)):
        pair = {}
        row = dict(seed=seed, side=side, seconds=seconds, arm=arm, **q)
        for rule in RULES:
            path = f'{slot}-{rule}/{j:02}.json'
            report = checked(root / path, hashes[path])
            files = decode(report, root, arm, q, j, rule, meta['revision'], settings)
            pair[rule] = files
            row[rule] = old_score.outcome(q, arm, files)
            require(not row[rule]['other'] and (q['kind'] == side or not row[rule]['related']),
                    'unrelated answer')
        require(old_score.original(pair['default']) == old_score.original(pair['shifted']),
                'first grid changed')
        if seconds == 18:
            replay(row, pair, saved[seed, arm, q['key']])
        row['files'] = pair['shifted']
        yield row


def checks(rows):
    for side, arm, rule in product(SIDES, ARMS, RULES):
        group = [r for r in rows if r['side'] == side and r['arm'] == arm]
        require(Counter(r['kind'] for r in group) == {side: 144, 'private': 144, 'negative': 144},
                'missing control')
        if arm == 'present':
            positives = [r for r in group if r['kind'] == 'private' and r['join'] == 'cut']
            require(len(positives) == 48 and sum(r[rule]['credit'] for r in positives) >= 46,
                    'positive control')


def collect(old, dest, pin):
    frozen = verify_run(old, dest, pin)
    saved = history(old)
    first = next(synth.design())
    key = f"present-default/{first['key']}.json"
    path = old / 'run' / str(SEEDS[0])
    settings = old_score.check_report(old_score.read(study.safe(path / key)), path,
                                      first, 'present', 'default')
    settings.pop('library_revision')
    results = []
    for seconds in LENGTHS:
        rows = []
        for seed, side, arm in product(SEEDS, SIDES, ARMS):
            slot = SIDES.index(side) * len(LENGTHS) + LENGTHS.index(seconds)
            key = f'{seed}/{slot}'
            rows.extend(block(dest / key, frozen[key], seed, side, seconds, arm, settings, saved))
        checks(rows)
        if seconds == 18:
            for arm in ARMS:
                require(len({r['seed'] for r in rows if r['arm'] == arm and
                             r['default']['related']}) >= 8, '1150 family control')
            print('1150 replay and both 18 s sides verified', flush=True)
        results.extend(rows)
    return results


def states(o):
    affected = bool(o['related'])
    return dict(source=o['credit'], miss=o['miss'], clean=o['credit'] and not affected,
                affected=affected, pairs=len(o['related']), co=o['beside'],
                sub=o['relative_without_source'], blank=o['blank'])


def grids(seg, rule):
    yield seg['hits'], seg['windows']
    if rule == 'shifted':
        extra = seg['overlapping']
        yield extra['shifted_hits'], extra['shifted_windows']


def shortfall(files, role, rule):
    """What evidence remains for the same file? Never infer an unreported fit."""
    counts = [g for seg in files.get(role, []) if rule == 'shifted' or seg['hits'] >= 60
              for g in grids(seg, rule)]
    require(not any(h >= 240 and w >= 3 for h, w in counts), 'passing segment on missing file')
    if not counts:
        return 'unreported'
    if any(h >= 240 for h, w in counts):
        return 'windows'
    return 'hits' if any(w >= 3 for h, w in counts) else 'both'


def change(left, right, first, second):
    a, b = left[first], right[second]
    x, y = states(a), states(b)
    result = Counter()
    for key in ('source', 'clean', 'affected', 'blank'):
        result[key + '_gain'] = int(y[key] and not x[key])
        result[key + '_loss'] = int(x[key] and not y[key])
    result['swap'] = int(bool(set(a['related']) - set(b['related']))
                         and bool(set(b['related']) - set(a['related'])))
    for label, src, dst, rule, missing in [('add', a, b, first, left),
                                            ('drop', b, a, second, right)]:
        diff = set(dst['related']) - set(src['related'])
        result[label] = len(diff)
        for role in diff:
            result[label + '_' + role] += 1
            result[label + '_' + shortfall(missing['files'], role, rule)] += 1
    return result


def support(row, rule):
    result = Counter()
    for role in row[rule]['related']:
        passes = set()
        same = False
        for seg in row['files'][role]:
            passing = {i for i, (h, w) in enumerate(grids(seg, rule)) if h >= 240 and w >= 3}
            same |= len(passing) == 2
            passes.update(passing)
        require(passes, 'missing passing grid')
        if len(passes) == 2:
            result['both_same_segment' if same else 'both_separate_segments'] += 1
        else:
            result['original_only' if 0 in passes else 'second_only'] += 1
    return result


def summarize(rows):
    counts = defaultdict(Counter)
    families = defaultdict(set)
    lookup = {(r['seed'], r['side'], r['key'], r['seconds'], r['arm']): r for r in rows}
    require(len(lookup) == len(rows), 'duplicate row')
    for (seed, side, key, seconds, arm), row in lookup.items():
        labels = [row['kind']]
        if row['kind'] == side:
            labels += ['partial', row['join'], str(row['onset']), f'band{seed % 3}',
                       f"{side}-{row['onset']}", f"{side}-{row['onset']}-{row['join']}"]
        else:
            labels = [side + '-' + row['kind']]

        def record(comparison, metrics):
            for label in labels:
                name = f'{arm}/{seconds}/{label}/{comparison}'
                counts[name].update(metrics)
                counts[name]['n'] += 1
                families[name, 'n'].add(seed)
                for k, v in metrics.items():
                    if v:
                        families[name, k].add(seed)

        if seconds != 18:
            baseline = lookup[seed, side, key, 18, arm]
            transitions = [''.join('1' if r[rule]['related'] else '0' for r in (baseline, row))
                           for rule in ('default', 'shifted')]
            record('affected-transitions', {'/'.join(transitions): 1})
        for rule in RULES:
            record(rule, dict(states(row[rule]), **support(row, rule)))
            if seconds != 18:
                record(rule + '-change', change(baseline, row, rule, rule))
            if arm == 'missing':
                present = lookup[seed, side, key, seconds, 'present']
                delta = change(present, row, rule, rule)
                record(rule + '-removal', {k: v for k, v in delta.items()
                                           if k.startswith(('add', 'drop', 'affected', 'swap'))})
        record('shift', change(row, row, 'default', 'shifted'))
    for (name, k), seeds in families.items():
        counts[name][k + '_families'] = len(seeds)
    return counts


if __name__ == '__main__':
    old, dest, pin, output = sys.argv[1:]
    study.scope(Path(old), Path(dest), output=Path(output))
    rows = collect(Path(old), Path(dest), pin)
    write(study.safe(Path(output)), summarize(rows))
