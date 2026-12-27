"""Check 1300's decisions, recover point identities, pair the two starts of 1080."""
from collections import Counter, defaultdict
from contextlib import ExitStack
import os
import json
from pathlib import Path
import random
import shutil
import subprocess

from archive import W, S, check, local, music, ps, require, study
import recount
import score as historical
from windows import grid, summarize


def credit(calls, q, files, arm, saved):
    for rule, policy in [('L', 'L@240'), ('B', 'L2r@240')]:
        names = {files[i] for i, _, _ in calls[rule]}
        for side in ('before', 'after'):
            ref = saved[side][policy]
            require(set(ref['events']) == names, 'version names')
            if arm == 'present':
                require(ref['any'] == ref['event'] == bool(names) and names <= {q['target']},
                        'version credit')
            else:
                require(not names, 'omission')


def groups(design):
    saved = ps.read_archive(W / 's213/pairs')
    for i in range(3):
        plays = study.read(W / f's184/study/{i}/plays.json')
        pairs = list(ps.design_pairs(plays, design, i))
        other = {q['name']: saved[t['name'], 'present']['before']['L@240']['any']
                 for a, b in pairs for q, t in [(a, b), (b, a)]}
        for arm, members in ps.mc.gp.library_members(design):
            chosen = sorted((q for q in plays if arm == 'present' or arm == f"fold-{q['fold']}"),
                            key=lambda q: q['name'])
            queries = [(q['name']+'.wav', q, saved.pop((q['name'], arm)), other[q['name']])
                       for q in chosen]
            yield 'main', i, arm, sorted(members), queries
    require(not saved, 'unpaired decisions')
    targets = ps.mc.gp.fisher_yates(sorted(design['targets']), random.Random(71000))
    for i in range(3):
        root = W / f's194/pilot/{i}'
        labels = {q['query']: q for q in study.read(root / 'truth.json')}
        queries = study.read(root / 'queries.json')
        require({name: q['sha256'] for name, q in labels.items()} == queries and len(labels) == 80,
                'pilot queries')
        for j, q in enumerate(labels[name] for name in sorted(queries)):
            block = i*20 + j//4
            require(q['block'] == block and q['target'] == targets[block]
                    and (q['join'], q['half']) == (('long', 'loud')[j%4//2], j%2), 'pilot design')
        for arm in study.passage.ARMS:
            files = sorted(study.read(root / (arm+'.json')))
            require(len(files) == 57, 'pilot files')
            yield 'pilot', i, arm, files, [(n, labels[n], None, None) for n in sorted(queries)]


def rows(kind, i, arm, files, queries):
    with ExitStack() as stack:
        streams = {}
        for mode in study.SELECTIONS:
            path = W / f's208/run/{kind}-{i}-{arm}-{mode}.jsonl'
            streams[mode] = stack.enter_context(path.open())
        a, b = [study.header(s, files) for s in streams.values()]
        require(a == b, 'catalogues')
        for name, q, saved, other in queries:
            data = historical.paired(streams, name, len(files), q.get('seconds', 35)*8000)
            yield name, q, saved, other, a, data
        require(all(next(s, None) is None for s in streams.values()), 'extra query')


def without_id(detection):
    return {k: v for k, v in detection.items() if k != 'id'}


def audit(design):
    """Compare every arm, including empty calls, against the saved event and window tables."""
    totals = defaultdict(Counter)
    jobs = defaultdict(list)
    for group in groups(design):
        kind, i, arm, files, _ = group
        main = kind == 'main'
        for name, q, saved, other, meta, data in rows(*group):
            if main:
                present = arm == 'present'
                target = files.index(q['target']) if present else None
                label = 'present' if present else 'missing'
                span = q['start_seconds'], q['end_seconds']
                block = design['targets'].index(q['target'])
                require(present == (q['target'] in files) and saved['design'] == q, 'membership')
            else:
                label = arm
                block = q['block']
                target = block % 20 if arm == 'source' or arm.startswith('both') else None
                span = q['onset'], q['onset'] + 15
            for mode, filtered in [('base', 'filter'), ('pair', 'combined')]:
                before = {}
                for rule in recount.RULES:
                    total = totals[kind, label, rule]
                    counts = Counter()
                    before[rule], after = recount.events(data[mode], rule, main, counts)
                    total.update({mode+'_'+k: v for k, v in counts.items()})
                    for key, events in [(mode, before[rule]), (filtered, after)]:
                        rel = {block % 20 + 20} if not main and arm not in ('source', 'absent') else set()
                        values, _, _ = historical.outcome(events, target, span, rel)
                        total.update({key+'_'+k: v for k, v in values.items()})
                        require(not values['timing'] and not values['unrelated']
                                and (not values['wrong'] or arm.endswith('15'))
                                and values['raw'] == values['any'], 'unexpected call')
                if main and mode == 'base':
                    credit(before, q, files, arm, saved)
                if main and before['B']:
                    selected = [d for d, _ in data[mode] if d['B']]
                    if mode == 'pair' and any(d['B'] for d, _ in data['base']):
                        require([without_id(d) for d in selected] ==
                                [without_id(d) for d, _ in data['base'] if d['B']],
                                'prior passing fit changed')
                        continue
                    gain = ('pair' if mode == 'pair' else 'default' if before['L']
                            else 'complete' if other else 'reach')
                    jobs[i, mode].append((name, q, block, gain, meta, [d for d, _ in data[mode]],
                                          dict(saved['grid']['first'])))
    ref = study.read(W / 's208/result.json')['rows']
    require(len(totals) == 24, 'music coverage')
    for key, total in totals.items():
        expected = ref['/'.join(key)]
        require(all(total[k] == v for k, v in expected.items() if not k.endswith('_blocks')
                    and k.startswith(('base_', 'filter_', 'pair_', 'combined_'))
                    and not k.startswith(('base_filter_', 'base_pair_', 'base_combined_',
                                          'pair_combined_', 'filter_lost_', 'combined_lost_'))),
                '1300 music counts')
    require(Counter(row[3] for batch in jobs.values() for row in batch) ==
            dict(default=2402, complete=611, reach=49, pair=8), 'gain cohorts')
    return jobs, {'/'.join(k): v for k, v in totals.items()}


def copy(pins, key, dest):
    src = local(W, key)
    check(src, pins[key])
    dest.parent.mkdir(parents=True, exist_ok=True)
    with src.open('rb') as stream, dest.open('xb') as out:
        shutil.copyfileobj(stream, out)
    check(dest, pins[key])


def run(jobs, pins, design, out):
    study.require_space(S, 60 * 2**30)
    out.mkdir()
    library = out / 'library'
    require(len(set(design['targets'])) == 117, 'target count')
    for key in design['targets']:
        name = 's184/control/L/present/library/' + key
        require(key.endswith('.mp3') and pins[name] == design['excerpts'][key]['mp3_sha256'],
                'reference membership')
        copy(pins, name, local(library, key))
    for (i, mode), batch in jobs.items():
        study.require_space(S, 40 * 2**30)
        folder = out / f'{i}-{mode}'
        for name, q, *_ in batch:
            key = f's184/study/{i}/queries/{name}'
            require(name == Path(name).name and pins[key] == q['sha256'], 'render')
            copy(pins, key, local(folder, name))
        with folder.with_suffix('.jsonl').open('xb') as stream:
            subprocess.run([S / 'target/release/gunfinger', library, folder, '10'],
                           env=dict(os.environ, SELECTION=mode), stdout=stream, check=True)
        print(i, mode, len(batch), flush=True)
        shutil.rmtree(folder)
    shutil.rmtree(library)


def parity(row, expected):
    tags = {}
    for d in row['rows']['detections']:
        if 'fit' in d:
            require('tags' in d['fit'], 'missing probe tags')
            tags[d['id']] = d['fit'].pop('tags')
    require(row == expected, '1300 replay changed')
    return tags


def enriched(d, tags, label):
    f = d['fit']
    points = []
    raw = f['raw']
    seen = {}
    for (t, _), (a, b, code) in zip(raw, tags, strict=True):
        centre = recount.frame(t, *f['slice'], d['speed'], d['locked'], f['hop'])
        require(0 <= a < b and 0 <= code < 2**21 and code & 63
                and seen.setdefault(a, (t, code >> 13)) == (t, code >> 13), 'point identity')
        points.append((centre*f['hop'], a, b, code >> 13))
    grids = []
    for i in range(2):
        expected = study.mixing.wr.measure(*zip(*raw), i*312.5, 625, 24)
        grids.append(grid(raw, points, i, label, {w: set(ids) for w, ids in expected}))
    return grids


def analyze(jobs, out):
    calls = []
    for (i, mode), batch in jobs.items():
        with (out / f'{i}-{mode}.jsonl').open() as stream:
            require(json.loads(next(stream)) == batch[0][4], 'index parity')
            for (name, q, block, gain, _, ds, change), row in zip(batch, map(json.loads, stream), strict=True):
                expected = dict(query=name, rows=dict(n=q['seconds']*8000, detections=ds))
                tags = parity(row, expected)
                label = q['start_seconds'], q['end_seconds']
                segments = [enriched(d, tags[d['id']], label) for d in ds if d['B']]
                for rule, grids in [('shifted', 2), ('default', 1)]:
                    if rule == 'default' and not any(d['L'] for d in ds):
                        continue
                    calls.append(dict(block=block, duration=q['length_seconds'], join=q['join'],
                                      early=q['phase_seconds'] >= 5, gain=gain, rule=rule,
                                      changed=mode == 'base' and bool(change['changed']),
                                      vectors=mode == 'base' and bool(change.get('hit_frames') or change.get('hit_deviations')),
                                      ambiguous=mode == 'base' and bool(change.get('ambiguous')),
                                      **summarize(segments, grids)))
    return calls
