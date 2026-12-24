"""Prepare and check the local UnmixDB study candidate from the saved 1062 run."""

import argparse
from collections import Counter, defaultdict
import hashlib
import hmac
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import evidence_bundle as kit
import hit_sufficiency as hits
import public_rescues as rescues
import reproduce_public as runner
from public_rescues import require, sc, wr

# The concatenation of the six original JSONL streams, present then folds 0-4.
EVIDENCE = 'debaf09d695f768d600290caa9a1fa08bad7e117358040a61a22b3546f826125'
PLOT = ('L@240', 'L+S@240', 'L2r@240', 'V3@200')
FLAGS = (*PLOT, 'W2@187', 'A15@187', 'S15@187', 'Z20@114', 'L@187')
RECOUNT = (*FLAGS, 'L2r@198', 'W2@240', 'V3@240')
REPLAY = ('L2r', 'W2', 'V3', 'A15', 'S15', 'Z20')
CELLS = {(n, join) for n in (15, 20, 25) for join in ('cut', 'fade')}
ONE = 'share_of_grid_starts_L240'
EITHER = 'share_of_grid_starts_either_L240'


def encode(value):
    return (json.dumps(value, sort_keys=True, allow_nan=False, separators=(',', ':')) + '\n').encode()


def unique(rows, key):
    index = {r[key]: r for r in rows}
    require(len(index) == len(rows), 'duplicate ' + key)
    return index


def phase_bins(plays):
    bins = []
    for length in (15, 20):
        for second in range(10):
            group = [p for p in plays if p['length_seconds'] == length
                     and second <= p['phase_seconds'] < second + 1]
            require(group, 'missing phase bin')
            found = {rule: sum(p['found'][rule] for p in group) for rule in PLOT}
            bins.append(dict(length_seconds=length, second=second, plays=len(group), found=found))
    return dict(bins=bins)


def observations(queries, score, identify):
    figure = unique(score['figure'], 'name')
    shares = unique(score['continuous']['plays_each'], 'name')
    require(figure.keys() == shares.keys() == unique(queries, 'name').keys(), 'unmatched render')
    groups = defaultdict(list)
    plays, material = [], []
    for q in queries:
        name, target = q['name'], q['target']
        row, share = figure[name], shares[name]
        phase = round(q['phase_seconds'], 6)
        cell = q['length_seconds'], q['join']
        require(row['target'] == share['target'] == target and (row['length'], row['join']) == cell
                and row['phase'] == share['phase'] == phase, 'mismatched render')
        groups[target].append(cell)
        query = identify('render', name)
        material.append(dict(query=query, target=identify('group', target), length_seconds=cell[0],
                             join=cell[1], start_sample=q['start_sample']))
        plays.append(dict(query=query, phase_seconds=phase, found={k: int(row['found'][k]) for k in FLAGS},
                          **{ONE: share['one'], EITHER: share['either']}))
    require(len(groups) == 117 and all(Counter(c) == Counter(CELLS) for c in groups.values()),
            'expected six distinct conditions on each of 117 targets')
    require(len({m['target'] for m in material}) == 117, 'group collision')
    unique(material, 'query')
    return material, plays


def opportunities(query, target, arm, record, identify):
    result = []
    for grid in ('first', 'second'):
        candidates = []
        for d in record[grid]:
            asset = d['asset']
            replay = {}
            if grid == 'first' and d.get('measured'):
                events = sc.candidate_events(wr.Candidate(d, record))
                replay = {k: events[k] for k in REPLAY}
            candidates.append(dict(
                file=identify('file', [query, arm, asset]), target=asset == target,
                hits=d['hits'], windows=d['windows'], measured=bool(d.get('measured')),
                start_seconds=d['start_seconds'], end_seconds=d['end_seconds'],
                speed=d['speed'], key_locked=d['key_locked'], replay=replay))
        # Equal records keep their multiplicity. The array index identifies a fit.
        result.append(dict(query=query, arm=arm, grid=grid, candidates=sorted(candidates, key=encode)))
    return result


def events(grids, setting):
    rule, threshold = setting.rsplit('@', 1)
    spans = defaultdict(list)
    for grid in ('first', 'second') if rule == 'L+S' else ('first',):
        for c in grids[grid]:
            if rule in ('L', 'L+S'):
                values = [(wr.search_strength(c), (c['start_seconds'], c['end_seconds']))]
            else:
                values = c['replay'].get(rule, [])
            for strength, span in values:
                if strength >= int(threshold) and span:
                    spans['target' if c['target'] else c['file']].append(span)
    return {f: sc.merge(v) for f, v in spans.items()}


def recount(material, plays, opportunities):
    outcomes = unique(plays, 'query')
    require(unique(material, 'query').keys() == outcomes.keys(), 'missing outcome')
    runs = defaultdict(dict)
    for o in opportunities:
        grids = runs[o['query'], o['arm']]
        require(o['grid'] not in grids, 'duplicate search')
        grids[o['grid']] = o['candidates']
    require(len(runs) == 2 * len(material), 'wrong arm count')
    scores = {}
    for m in material:
        query = m['query']
        indexed, omitted = (runs[query, arm] for arm in ('indexed', 'omitted'))
        require(set(indexed) == set(omitted) == {'first', 'second'}, 'missing grid')
        start = m['start_sample'] / 44100
        label = start, (m['start_sample'] + 44100 * m['length_seconds']) / 44100
        scores[query] = {}
        for k in RECOUNT:
            require(not events(omitted, k), 'omitted name')
            score = sc.score_play(events(indexed, k), 'target', label)
            require(not score['others'] and not score['false_events'], 'unexpected event')
            if k in FLAGS:
                require(score['any'] == outcomes[query]['found'][k], 'outcome differs')
            scores[query][k] = score
    return scores


def files(material, plays, searches):
    result = {}
    manifest = dict(version=1, rate_hz=44100, speed_ratio=0.97, fade_seconds=3,
                    flags=FLAGS, recount=RECOUNT, files={})
    for name, rows in [('material', material), ('plays', plays), ('opportunity', searches)]:
        path = 'study-' + name + '.jsonl'
        data = b''.join(sorted(map(encode, rows)))
        result[path] = data
        manifest['files'][path] = dict(rows=len(rows), bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
    result['manifest.json'] = encode(manifest)
    return result


def source(root):
    runner.verify_generated(root / 'Q')
    paths = [root / 'R' / arm / 'evidence.jsonl' for arm in ['present', *runner.FOLDS]]
    digest = hashlib.sha256()
    for path in paths:
        digest.update(path.read_bytes())
    require(digest.hexdigest() == EVIDENCE, 'expected the six saved 1062 evidence files')
    require(sc.sha256_file(root / 'score.json') == hits.SCORE, 'expected the original score')
    args = argparse.Namespace(plays=root / 'Q/plays.json', plays_sha256=runner.DESIGN,
                              present=paths[0], held_out=paths[1:], present_report=None, cost=None)
    design, indexed, omitted, _ = sc.read_inputs(args)
    return design['queries'], indexed, omitted, json.loads((root / 'score.json').read_text())


def build(root, key, original=None):
    def identify(kind, value):
        return hmac.digest(key, encode(['study-v1', kind, value]), 'sha256').hex()[:32]

    queries, indexed, omitted, score = source(root)
    material, plays = observations(queries, score, identify)
    searches = []
    for m, q in zip(material, queries, strict=True):
        for arm, records in [('indexed', indexed), ('omitted', omitted)]:
            searches.extend(opportunities(m['query'], q['target'], arm, records[q['name']], identify))
    result = files(material, plays, searches)
    tables = [list(map(json.loads, result['study-' + name + '.jsonl'].splitlines()))
              for name in ('material', 'plays', 'opportunity')]
    scores = recount(*tables)
    # Restore the original order in memory only. Seeded draws index sorted target names.
    rows = []
    recovered = []
    by_id, flags = (unique(t, 'query') for t in tables[:2])
    raw = sc.rows_of({'queries': queries}, indexed, omitted)
    for q, r in zip(queries, raw, strict=True):
        query = identify('render', q['name'])
        m, p = by_id[query], flags[query]
        require(m['target'] == identify('group', q['target']), 'wrong group')
        for k in RECOUNT:
            require(scores[query][k] == r['present'][k] and not r['held'][k],
                    'recount differs from original events')
        recovered.append(dict(p, query=q['name'], target=q['target'], length_seconds=m['length_seconds'],
                              join=m['join']))
        rows.append(dict(target=q['target'], length=m['length_seconds'], join=m['join'], present=scores[query]))
    if original:
        old = json.loads(original.read_text())['plays']
        require(encode(unique(old, 'query')) == encode(unique(recovered, 'query')), '0851 rows differ')
    for name, pair in [('a', sc.PRIMARY_A), ('b', sc.PRIMARY_B)]:
        paired = sc.paired(rows, *pair)
        require(all(score['registered'][name][k] == v for k, v in paired.items()), 'paired score differs')
    return result, phase_bins(recovered)


def verify(directory, expected):
    require(not directory.is_symlink() and {p.name for p in directory.iterdir()} == expected.keys(),
            'unexpected or missing files')
    for name, data in expected.items():
        path = directory / name
        require(not path.is_symlink() and path.is_file() and path.read_bytes() == data,
                'candidate differs: ' + name)


def check_onsets(material):
    onsets = {}
    for m in material:
        start = m['start_sample']
        require(onsets.setdefault(m['target'], start) == start, 'inconsistent target onset')


def check_tables(directory, bins):
    tables = []
    for name in ('material', 'plays', 'opportunity'):
        path = directory / ('study-' + name + '.jsonl')
        require(not path.is_symlink() and path.is_file(), 'missing table')
        tables.append(list(map(json.loads, path.read_bytes().splitlines())))
    verify(directory, files(*tables))
    material, plays, searches = tables
    check_onsets(material)
    scores = recount(*tables)
    groups = defaultdict(list)
    flags = unique(plays, 'query')
    joined, pairs, pooled = [], [], {}
    for m in material:
        query, target = m['query'], m['target']
        cell = m['length_seconds'], m['join']
        groups[target].append(cell)
        p = flags[query]
        require(p['phase_seconds'] == round(m['start_sample'] / 44100 % 10, 6)
                and 0 <= p[ONE] <= p[EITHER] <= 1, 'invalid timing or share')
        joined.append(dict(p, length_seconds=cell[0]))
        found = scores[query]
        row = dict(target=target, present=found)
        pairs.append((row, rescues.group(row, 'event')))
        pooled[target, *cell] = {k for k, rule in hits.PUBLIC.items() if found[rule]['any']}
    require(len(groups) == 117 and all(Counter(c) == Counter(CELLS) for c in groups.values()),
            'incomplete target groups')
    require(phase_bins(joined) == json.loads(bins.read_text()), 'phase bins differ')
    for rule in RECOUNT:
        for method in ('any', 'event'):
            counts = [sum(scores[m['query']][rule][method] for m in material
                          if (m['length_seconds'], m['join']) == cell) for cell in sorted(CELLS)]
            if rule in runner.CELLS:
                require(counts == runner.CELLS[rule], 'cell counts differ')
            total = {**runner.TOTALS, 'W2@240': 629, 'V3@240': 630}[rule]
            require(sum(counts) == total, 'rule total differs')
    table = rescues.table(pairs)
    for name, count, targets in [('default', 463, 114), ('both', 94, 63), ('second_only', 2, 2),
                                 ('shifted_only', 6, 4), ('neither', 137, 78), ('misses', 239, 97)]:
        require(table[name] == dict(plays=count, recordings=targets), 'rescue counts differ')
    require(sum(p[ONE] > 0 and not p['found']['L@240'] for p in plays) == 165,
            'placement count differs')
    for name, expected in [('W240/V240', [629, 0, 1, 72]), ('W187/V200', [647, 3, 0, 52])]:
        all_plays = hits.paired(pooled)[name]['all']
        require([all_plays[k][0] for k in ('both', 'W', 'V', 'neither')] == expected,
                'pooling counts differ')
    print('Recounted 12 settings, rescue and pooling pairs, placements and phase bins.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['make', 'verify', 'recount'])
    parser.add_argument('repeat', type=Path, nargs='?')
    parser.add_argument('directory', type=Path)
    parser.add_argument('--key', type=Path)
    parser.add_argument('--original', type=Path, help='also compare the archival 0851 rows')
    parser.add_argument('--bins', type=Path, required=True, help='new plot input on make, checked on verify')
    args = parser.parse_args()
    if args.action == 'recount':
        return check_tables(args.directory, args.bins)
    if not args.key or not args.repeat:
        parser.error('make and verify require the repeat directory and --key')
    if args.action == 'verify':
        require(args.key.is_file(), 'missing study key')
    key = kit.load_key(args.key.absolute(), args.directory)
    require(len(key) == 32, 'expected 32-byte study key')
    expected, bins = build(args.repeat, key, args.original)
    plot = (json.dumps(bins, indent=2) + '\n').encode()
    if args.action == 'make':
        args.directory.mkdir(mode=0o700)
        for name, data in expected.items():
            with (args.directory / name).open('xb') as f:
                f.write(data)
        with args.bins.open('xb') as f:
            f.write(plot)
    verify(args.directory, expected)
    require(args.bins.read_bytes() == plot, 'phase bins differ')
    print('Verified 702 plays, 117 groups, 2808 searches and 20 plot bins.')


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError) as error:
        sys.exit(str(error))
