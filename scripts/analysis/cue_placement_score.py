"""1210. Recheck historical evidence and pair placements of the same cue."""

from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cue_placement as study
import shared_length_score as length
import shared_score as score
from cue_placement import (ARMS, GROUPS, HOP, HZ, PHASES, SEEDS, SIDES, SLOTS,
                           checked, previous, require, synth, write)
from shared_search import RULES

CONTRASTS = {
    'primary': ((32, 125), (32, 250)),
    'secondary': ((36, 437), (36, 562)),
    'cycle': ((36, 62), (36, 687)),
    'edge': ((36, 187), (36, 188)),
    **{f'pad{hop}': ((32, hop), (36, hop)) for hop in (125, 250, 312, 437)},
}


def opportunity(side, phase):
    """Count strict interior boundaries of [start, end), in samples."""
    require(side in SIDES and phase in PHASES, 'unknown geometry')
    start = phase[1]*HOP + (12*HZ if side == 'before' else 0)
    end = start + 12*HZ
    # Subtract one sample from the right endpoint, exclude edges at start.
    return tuple((end - 1 + offset) // (10*HZ) - (start + offset) // (10*HZ)
                 for offset in (0, 5*HZ))


def catalogue(root, arm, hashes):
    slot = SLOTS[arm]
    name = slot + '.json'
    meta = checked(root / name, hashes[name])
    stats = meta['stats']
    n = len(ARMS[arm])
    require(meta['names'] == [f'{i}.wav' for i in range(n)] and stats['assets'] == n
            and stats['audio_seconds'] == 84*n and stats['index']['postings'] > 0, 'catalogue')
    return meta['revision']


def groups(report):
    return [(play['asset'], tuple(play['same_audio'])) for play in report['plays']
            if play['same_audio']]


def read_pair(root, hashes, arm, j, total, kind, revision, settings):
    row = {'groups': {}}
    files = {}
    # The 1150 header checker adds eight seconds to its duration argument.
    q = dict(length=total - 8, source='n' if kind == 'negative' else 'a')
    for rule in RULES:
        path = f'{SLOTS[arm]}-{rule}/{j:02}.json'
        report = checked(root / path, hashes[path])
        files[rule] = length.decode(report, root, arm, q, j, rule, revision, settings)
        row['groups'][rule] = groups(report)
        row[rule] = score.outcome(q, arm, files[rule])
        require(not row[rule]['other'] and (kind in SIDES or not row[rule]['related']),
                'unrelated answer')
    require(score.original(files['default']) == score.original(files['shifted']),
            'first grid changed')
    return dict(row, files=dict(files['shifted']), original=dict(files['default']))


def historical(work, outputs, seed, side, arm, settings):
    key = study.old_key(seed, side)
    root = work / 's197/run' / key
    hashes = outputs[key]
    revision = catalogue(root, arm, hashes)
    return {(q['kind'], q['join'], (32, q['onset'] // HOP)):
            read_pair(root, hashes, arm, j, 32, q['kind'], revision, settings)
            for j, q in enumerate(previous.cues(side))}


def block(work, dest, frozen, outputs, seed, side, arm, settings):
    old = historical(work, outputs, seed, side, arm, settings)
    for group in range(len(GROUPS)):
        key = f'{seed}/{SIDES.index(side)}/{group}'
        root = dest / key
        hashes = frozen[key]
        revision = catalogue(root, arm, hashes)
        for j, (kind, join, phase) in enumerate(study.queries(side, group)):
            row = read_pair(root, hashes, arm, j, phase[0], kind, revision, settings)
            if (kind, join, phase) in old:
                require(row == old.pop((kind, join, phase)), 'historical files or evidence')
            yield (seed, side, kind, join, phase, arm), row
    require(not old, 'incomplete replay')


def index_rows(rows):
    by_key = {}
    for key, row in rows:
        require(key not in by_key, 'duplicate cue')
        by_key[key] = row
    for seed, side, join, phase, arm in product(SEEDS, SIDES, synth.JOINS, PHASES, ARMS):
        for kind in (side, 'private', 'negative'):
            require((seed, side, kind, join, phase, arm) in by_key, 'missing cue')
    require(len(by_key) == len(SEEDS)*2*3*3*len(PHASES)*2, 'extra cue')
    return by_key


def collect(work, dest, pin):
    manifest = checked(dest / 'frozen.json', pin)
    inputs = checked(dest / 'inputs.json', manifest['inputs'])['inputs']
    with ProcessPoolExecutor(max_workers=16) as pool:
        require(inputs == study.generate(pool, work), 'changed inputs')
    frozen = manifest['outputs']
    require(set(frozen) == set(inputs), 'missing group')
    for key in inputs:
        require(previous.reports(dest / key) == frozen[key], 'changed report inventory')
    _, outputs = study.archive(work)
    first = study.old_key(SEEDS[0], SIDES[0])
    path = '1-default/00.json'
    settings = checked(work / 's197/run' / first / path, outputs[first][path])['search']
    settings.pop('confidence')
    settings.pop('library_revision')
    rows = index_rows(item for seed, side, arm in product(SEEDS, SIDES, ARMS)
                      for item in block(work, dest, frozen, outputs, seed, side, arm, settings))
    for side, phase, rule in product(SIDES, PHASES, RULES):
        positives = [rows[s, side, 'private', 'cut', phase, 'present'] for s in SEEDS]
        require(sum(r[rule]['credit'] for r in positives) >= 23, 'positive control')
    return rows


def grid_status(segments, i):
    rule = 'default' if i == 0 else 'shifted'
    counts = [list(length.grids(s, rule))[i] for s in segments]
    if not counts:
        return 'unreported'
    if any(h >= 240 and w >= 3 for h, w in counts):
        return 'pass'
    if any(h >= 240 for h, w in counts):
        return 'windows'
    return 'hits' if any(w >= 3 for h, w in counts) else 'both'


def diagnose(row, side, phase, rule):
    edges = opportunity(side, phase)
    grids = (0,) if rule == 'default' else (0, 1)
    shared = {name[0] for main, others in row['groups'][rule] for name in (main, *others)}
    files = row['original' if rule == 'default' else 'files']
    separate = [m for m in row[rule]['related'] if m not in shared]
    result = length.support({rule: dict(related=separate), 'files': files}, rule)
    for role in 'bc':
        named = role in row[rule]['related']
        result[role] += named
        relevant = [i for i in grids if edges[i] == 2]
        prefix = 'eligible' if relevant else 'outside'
        result[prefix] += 1
        result[prefix + '_named'] += named
        if role in shared:
            result[prefix + '_grouped'] += 1
            continue
        segments = files.get(role, [])
        for i in grids:
            status = grid_status(segments, i)
            result[f"grid{i}_{'in' if i in relevant else 'out'}_{status}"] += 1
        if not named:
            result[prefix + '_' + length.shortfall(files, role, rule)] += 1
        elif not any(grid_status(segments, i) == 'pass' for i in relevant):
            result['unexpected_grid'] += 1
        for seg in segments:
            if seg['confidence'] == 'confident':
                result['confident_segments'] += 1
                if not any(grid_status([seg], i) == 'pass' for i in relevant):
                    result['unexpected_segment'] += 1
    return result


def change(left, right, first, second):
    a, b = left[first], right[second]
    x, y = length.states(a), length.states(b)
    result = Counter()
    for key in ('source', 'clean', 'affected', 'blank'):
        result[key + '_gain'] = int(y[key] and not x[key])
        result[key + '_loss'] = int(x[key] and not y[key])
    for label, src, dst in [('add', a, b), ('drop', b, a)]:
        diff = set(dst['related']) - set(src['related'])
        result[label] = len(diff)
        for role in diff:
            result[label + '_' + role] += 1
    result['swap'] = int(bool(result['add'] and result['drop']))
    return result


def signatures(files, phase, rule):
    # Compare reported positions to a microsecond to absorb float subtraction noise.
    onset = phase[1]*HOP/HZ
    positions, counts = [], []
    for role, segments in files.items():
        for s in segments:
            positions.append((role, round(s['start_seconds'] - onset, 6),
                              round(s['end_seconds'] - onset, 6),
                              round(s['track_start_seconds'], 6), round(s['track_end_seconds'], 6),
                              s['playback'], s['speed']))
            counts.append((role, *length.grids(s, rule)))
    return sorted(positions), sorted(counts)


def summarize(rows):
    counts = defaultdict(Counter)
    families = defaultdict(set)
    for (seed, side, kind, join, phase, arm), row in rows.items():
        name = f'{phase[0]}-{phase[1]}'
        labels = ('all', join, f'band{seed % 3}') if kind == side else (kind, kind + '-' + join)

        def record(comparison, metrics):
            for label in labels:
                key = f'{arm}/{side}/{label}/{comparison}'
                counts[key].update(metrics)
                counts[key]['n'] += 1
                families[key, 'n'].add(seed)
                for k, v in metrics.items():
                    if v:
                        families[key, k].add(seed)

        for rule in RULES:
            metrics = length.states(row[rule])
            metrics['grouped_plays'] = len(row['groups'][rule])
            if kind == side:
                metrics.update(diagnose(row, side, phase, rule))
            record(f'{name}/{rule}', metrics)
            if arm == 'missing':
                present = rows[seed, side, kind, join, phase, 'present']
                delta = change(present, row, rule, rule)
                record(f'{name}/{rule}-removal', {k: v for k, v in delta.items()
                                                  if k.startswith(('add', 'drop', 'affected', 'swap'))})
        record(f'{name}/shift', change(row, row, 'default', 'shifted'))
        for label, (a, b) in CONTRASTS.items():
            if phase != b:
                continue
            left = rows[seed, side, kind, join, a, arm]
            for rule, field in [('default', 'original'), ('shifted', 'files')]:
                delta = change(left, row, rule, rule)
                old_fit, old_counts = signatures(left[field], a, rule)
                new_fit, new_counts = signatures(row[field], b, rule)
                delta['changed_positions'] = int(old_fit != new_fit)
                delta['changed_counts'] = int(old_counts != new_counts)
                if a[1] == b[1]:
                    delta['changed_segments'] = int(left[field] != row[field])
                record(f'{label}/{rule}', delta)
            transitions = [''.join('1' if r[rule]['related'] else '0' for r in (left, row))
                           for rule in RULES]
            record(f'{label}/joint', {'/'.join(transitions): 1})
    for (name, k), seeds in families.items():
        counts[name][k + '_families'] = len(seeds)
    return counts


if __name__ == '__main__':
    dest, pin, output = sys.argv[1:]
    work = study.scope(Path(dest), output=Path(output))
    write(Path(output), summarize(collect(work, Path(dest), pin)))
