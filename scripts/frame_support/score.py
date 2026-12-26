"""1300. Score frozen event groups and count gross transitions, including omissions."""
from collections import Counter, defaultdict
from contextlib import ExitStack
from itertools import product
import json
import random
import sys

from recount import RULES, assess, events, passes, verify
from study import (ARCHIVE, CONTROL, MIX, PILOT, S, SELECTIONS, digest, header, mixing,
                   passage, plan, read, require, verify_inputs, write)
from passage_score import additions
import spectral_score as spectral

MODES = ('base', 'filter', 'pair', 'combined')
COMPARISONS = (('base', 'filter'), ('base', 'pair'), ('base', 'combined'), ('pair', 'combined'))


def outcome(calls, target, span, relatives):
    scores = [(mixing.sc.iou((a, b), span), i) for i, (file, a, b) in enumerate(calls)
              if file == target]
    best, index = max(scores, key=lambda x: x[0], default=(0, None))
    found = index if best >= .3 else None
    wrong = [e for i, e in enumerate(calls) if i != found]
    files = {f for f, _, _ in wrong}
    raw = found is not None
    clean = raw and not wrong
    relative = bool(files & relatives)
    state = ('blank' if not calls else 'clean' if clean else 'co' if raw
             else 'sub' if relative else 'other')
    result = Counter(raw=raw, clean=clean, blank=not calls, wrong=len(wrong),
                     pairs=len(files), affected=bool(files), assertions=len(calls),
                     co=raw and relative, substitution=not raw and relative,
                     timing=sum(f == target for f, _, _ in wrong),
                     unrelated=sum(f != target and f not in relatives for f, _, _ in wrong),
                     any=any(v > 0 for v, _ in scores))
    return result, state, wrong


def compare(calls, scores, ambiguous, rescued):
    row = Counter(n=1)
    for mode, (counts, _, _) in scores.items():
        row.update({mode+'_'+k: v for k, v in counts.items()})
    for left, right in COMPARISONS:
        prefix = left + '_' + right + '_'
        a, b = scores[left], scores[right]
        row[prefix + a[1] + '>' + b[1]] += 1
        for direction, x, y, old, new in (('add', a, b, left, right), ('drop', b, a, right, left)):
            key = prefix + direction + '_'
            for metric in ('raw', 'clean', 'any', 'affected', 'blank', 'co', 'substitution'):
                row[key + metric] = y[0][metric] > x[0][metric]
            extra = {e[0] for e in y[2]} - {e[0] for e in x[2]}
            row[key+'pairs'] = len(extra)
            row[key+'already'] = len(extra) if x[2] else 0
            row[key+'events'] = len(additions(x[2], y[2]))
            if ambiguous:
                row[key+'ambiguous'] = len(additions(calls[old], calls[new]))
    for metric in ('raw', 'clean', 'any'):
        row['lost_pair_gain_'+metric] = (scores['pair'][0][metric] and not scores['base'][0][metric]
                                        and not scores['combined'][0][metric])
        for mode in ('filter', 'combined'):
            row[mode+'_lost_rescue_'+metric] = (rescued.get(metric, False)
                                                and not scores[mode][0][metric])
    return row


class Tables:
    def __init__(self):
        self.rows = defaultdict(Counter)
        self.groups = defaultdict(set)

    def add(self, keys, block, row):
        for key in keys:
            self.rows[key].update(row)
            for k, v in row.items():
                if v:
                    self.groups[key, k].add(block)

    def finish(self):
        for (key, k), blocks in self.groups.items():
            self.rows[key][k+'_blocks'] = len(blocks)
        return self.rows


def paired(streams, name, size, samples):
    arms = {}
    for mode, stream in streams.items():
        record = json.loads(next(stream))
        rows = record['rows']
        require(record['query'] == name and rows['n'] == samples, 'query or length')
        detections = rows['detections']
        require(len({d['id'] for d in detections}) == len(detections)
                and all(0 <= d['file'] < size for d in detections), 'detection membership')
        arms[mode] = [(d, verify(d, samples)) for d in detections]
    return arms


def match_main(rows, old, files):
    for (d, _), prev in zip(rows, old.raw['first'], strict=True):
        require((files[d['file']], d['speed'], d['locked'], d['span'], d['native'], d['L']) ==
                (prev['asset'], prev['speed'], prev['key_locked'],
                 [prev['start_seconds'], prev['end_seconds']],
                 [prev['hits'], prev['windows']], prev['confident']), '1080 first report')
        if prev.get('measured'):
            candidate = mixing.wr.Candidate(prev, old.raw)
            for field, offset in (('native', 0), ('shift', 5)):
                grid = candidate.at(offset)
                require(d[field] == [sum(len(ids) for _, ids in grid), len(grid)], '1080 recount')
        else:
            require(not d['B'], 'unverified passing fit')


def match_pilot(rows, old):
    for (d, _), prev in zip(rows, old, strict=True):
        require(all(d[k] == prev[k] for k in ('id', 'file', 'native', 'shift', 'span', 'speed',
                                              'locked', 'L', 'B')), '1173 detection')
        require(('fit' in d) == ('fit' in prev), '1173 fit status')
        if 'fit' in d:
            require(all(d['fit'][k] == prev['fit'][k] for k in ('slice', 'pivot', 'hop', 'raw')),
                    '1173 raw evidence')


def historical(old, files, rule):
    return sorted([files.index(f), a, b] for f, spans in old.events(rule, 240).items()
                  for a, b in spans)


def verify_music(main, calls, old, files, rule, target, span, copy, ambiguous, scores):
    if main:
        expected = historical(old, files, 'L' if rule == 'L' else 'L2r')
        require(len(expected) == len(calls['base']), '1080 event count')
        for x, y in zip(expected, calls['base'], strict=True):
            require(x[0] == y[0] and max(abs(x[i]-y[i]) for i in (1, 2)) <= .001,
                    '1080 event identity')
        require(outcome(expected, target, span, set())[0] == scores['base'][0], '1080 credit')
    else:
        require(spectral.events(old, rule) == calls['base'], '1173 calls')
        label = dict(file=target, onset=span[0], copy=copy, ambiguous=ambiguous)
        counts = spectral.evaluate(calls['base'], [], label)
        require(all(counts[k] == scores['base'][0][k] for k in
                    ('raw', 'clean', 'blank', 'wrong', 'pairs', 'co', 'substitution',
                     'timing', 'unrelated', 'affected')), '1173 score')


def music(tables, frozen):
    design = mixing.mc.control(CONTROL)
    targets = mixing.mc.gp.fisher_yates(sorted(design['targets']), random.Random(71000))
    for kind, i, arm, _, files, _, names in plan():
        main = kind == 'main'
        label = ('present' if arm == 'present' else 'missing') if main else arm
        with ExitStack() as stack:
            streams = {}
            meta = None
            for mode in SELECTIONS:
                path = S / 'run' / f'{kind}-{i}-{arm}-{mode}.jsonl'
                require(digest(path) == frozen.pop(path.name), 'trace changed')
                streams[mode] = stack.enter_context(path.open())
                observed = header(streams[mode], files)
                require(meta is None or meta == observed, 'index differs')
                meta = observed
            if main:
                root = MIX / str(i)
                plays = read(root / 'plays.json')
                old_rows = mixing.read_arm(root, root / 'R', plays, arm, set(files), Counter())
                truth = {q['name']+'.wav': q for q in plays if q['name'] in old_rows}
            else:
                root = PILOT / str(i)
                stream = stack.enter_context((root / (arm+'.jsonl')).open())
                require(header(stream, files) == meta, '1173 index')
                truth = {q['query']: q for q in read(root / 'truth.json')}
                require(len(truth) == 80, 'pilot size')
            require({k: q['sha256'] for k, q in truth.items()} == names, 'labels changed')
            for j, name in enumerate(names):
                q = truth[name]
                data = paired(streams, name, len(files), q.get('seconds', 35)*8000)
                copy = None
                if main:
                    old = old_rows[q['name']]
                    match_main(data['base'], old, files)
                    block = design['targets'].index(q['target'])
                    target = files.index(q['target']) if arm == 'present' else None
                    require((q['target'] in files) == (target is not None), 'omission')
                    span = q['start_seconds'], q['end_seconds']
                    cuts = [q['join'], str(q['length_seconds']), 'phase'+str(int(q['phase_seconds'] >= 5)),
                            'slot'+str(q['slot']), 'speed'+str(q['speed']), arm+'-catalogue']
                else:
                    record = json.loads(next(stream))
                    old = record['rows']
                    match_pilot(data['base'], old)
                    block = 20*i + j//4
                    require(name == record['query'] and q['block'] == block and q['target'] == targets[block]
                            and (q['join'], q['half']) == (('long', 'loud')[j%4//2], j%2),
                            'pilot schedule')
                    slot = block % 20
                    target = slot if arm == 'source' or arm.startswith('both') else None
                    copy = None if arm in ('source', 'absent') else slot+20
                    span = q['onset'], q['onset']+15
                    cuts = [q['join'], 'phase'+str(q['half']), 'speed'+str(q['speed'])]
                ambiguous = arm.endswith('15')
                relatives = set() if copy is None else {copy}
                for rule in RULES:
                    key = '/'.join((kind, label, rule))
                    counts = Counter()
                    calls = {}
                    for mode, filtered in (('base', 'filter'), ('pair', 'combined')):
                        support = Counter()
                        calls[mode], calls[filtered] = events(data[mode], rule, main, support)
                        counts.update({mode+'_'+k: v for k, v in support.items()})
                    scores = {m: outcome(v, target, span, relatives) for m, v in calls.items()}
                    verify_music(main, calls, old, files, rule, target, span, copy, ambiguous, scores)
                    rescues = {}
                    if main and rule == 'B' and target is not None:
                        plain, double = [outcome(historical(old, files, r), target, span, set())[0]
                                         for r in ('L', 'L+S')]
                        for k in ('raw', 'clean', 'any'):
                            rescues[k] = scores['base'][0][k] and double[k] and not plain[k]
                            counts['rescues_'+k] = rescues[k]
                    counts.update(compare(calls, scores, ambiguous, rescues))
                    tables.add([key, *(key+'/'+cut for cut in cuts)], block, counts)
            require(all(next(s, None) is None for s in streams.values())
                    and (main or next(stream, None) is None), 'extra query')
    require(not frozen, 'extra trace')


def check_passing(segments, reported, confident):
    n = sum(passes(g) for seg in segments for g in seg)
    require(n == reported and bool(n) == confident, '1290 segment confidence')


def synthetic(tables):
    rows = read(ARCHIVE / 'result.json')
    groups = defaultdict(dict)
    for r in rows:
        key = tuple(r[k] for k in ('seed', 'side', 'join', 'onset', 'period', 'phase', 'arm', 'rule'))
        require(r['file'] not in groups[key], 'duplicate file')
        groups[key][r['file']] = r
    design = product(range(192000, 192024), ('before', 'after'), ('cut', 'fade', 'blend'),
                     (16000, 55936), (0, 1), (0, 64), ('present', 'missing'), ('shifted', 'default'))
    require(len(rows) == 16128 and set(groups) == set(design), 'partial census')
    extra = defaultdict(set)
    for coords, files in groups.items():
        seed, side, join, onset, period, phase, arm, command = coords
        rule = 'B' if command == 'shifted' else 'L'
        require(set(files) == set('abcd' if arm == 'present' else 'bcd'), 'catalogue')
        names, = {(r['previous'], r['names']) for r in files.values()}
        base, pair = map(set, names)
        require(base <= pair <= files.keys(), 'previous confidence')
        counts = Counter()
        kept = set()
        for file, r in files.items():
            segments = []
            for seg in r['segments']:
                require([g['grid'] for g in seg['grids']] == list(range(2 if rule == 'B' else 1)),
                        'eligible grids')
                for g in seg['grids']:
                    require(passes(g['before']) == (g['was'] == 'pass'), '1290 grid')
                segments.append([g['before'] for g in seg['grids']])
            check_passing(segments, r['passing'], file in pair)
            support = Counter()
            if assess(segments, support):
                kept.add(file)
            # 1290 checked identical reported segments for previous calls.
            for mode, chosen in (('base', base), ('pair', pair)):
                if file in chosen:
                    counts.update({mode+'_'+k: v for k, v in support.items()})
            if file in pair - base and file != 'a':
                extra[phase, rule, arm].add((*coords[:5], file))
        target = 'a' if arm == 'present' else None
        calls = {k: [[f, 0, 1] for f in sorted(v)] for k, v in
                 zip(MODES, (base, base & kept, pair, kept), strict=True)}
        scores = {k: outcome(c, target, (0, 1), set('bc')) for k, c in calls.items()}
        counts.update(compare(calls, scores, False, {}))
        key = f'synthetic{phase}/{arm}/{rule}'
        tables.add([key, key+'/'+side, key+'/'+join, key+'/period'+str(period)], seed, counts)
    for (phase, rule), n in { (0, 'B'): 7, (64, 'B'): 9, (0, 'L'): 1, (64, 'L'): 8 }.items():
        a = extra[phase, rule, 'present']
        require(len(a) == n and a == extra[phase, rule, 'missing'], '1282 additions')


def validate(rows):
    for rule in RULES:
        main = rows['main/present/'+rule]
        n = 3062 if rule == 'B' else 2402
        require(main['base_any'] == n and main['base_wrong'] == 0
                and rows['main/missing/'+rule]['base_assertions'] == 0, '1081')
        if rule == 'B':
            require(main['rescues_any'] == 631, '1081 rescues')
    historical = read(PILOT / 'result.json')['results']
    for arm, rule in product(passage.ARMS, RULES):
        row = rows['pilot/'+arm+'/'+rule]
        require(all(row['base_'+k] == historical[arm][rule][k] for k in
                    ('raw', 'clean', 'wrong', 'blank', 'pairs', 'affected',
                     'timing', 'unrelated', 'co', 'substitution')), '1173 totals')
    for rule, phase, raw, gain, clean, new, errors, absent in (
            ('B', 0, 452, 59, 425, 469, 43, 43),
            ('B', 64, 455, 63, 422, 477, 39, 42),
            ('L', 0, 251, 6, 229, 235, 25, 25),
            ('L', 64, 257, 7, 237, 237, 26, 29)):
        x = rows[f'synthetic{phase}/present/{rule}']
        y = rows[f'synthetic{phase}/missing/{rule}']
        require([x['base_raw'], x['base_pair_add_raw'], x['base_clean'], x['pair_clean'],
                 x['base_pairs'], y['base_pairs']] == [raw, gain, clean, new, errors, absent],
                '1281/1282')
    for key, row in rows.items():
        if key.count('/') != 2:
            continue
        size = {'main': (5616, 117), 'pilot': (240, 60)}.get(key.split('/')[0], (576, 24))
        require((row['n'], row['n_blocks']) == size, 'denominators')
        for mode in MODES:
            require(row[mode+'_raw'] + row[mode+'_wrong'] == row[mode+'_assertions'],
                    'event accounting')


def decision(rows, mode, rule):
    prefix = 'base_'+mode+'_'
    cells = {key: r for key, r in rows.items() if key.endswith('/'+rule) and key.count('/') == 2}
    harm = {key: {k: row[prefix+k] for k in ('add_pairs', 'add_events', 'drop_raw',
                                             'drop_any', 'drop_clean', 'add_ambiguous') if row[prefix+k]}
            for key, row in cells.items()}
    main = cells['main/present/'+rule]
    if mode == 'filter':
        useful = any(r[prefix+'drop_pairs'] for k, r in cells.items()
                     if k.startswith(('main/', 'pilot/')) and '15/' not in k)
    else:
        useful = main[prefix+'add_clean'] >= 12 and main[prefix+'add_clean_blocks'] >= 6
    return dict(useful=useful, veto={k: v for k, v in harm.items() if v},
                passed=useful and not any(harm.values()))


def main(pin, output):
    verify_inputs(metadata=True)
    manifest = S / 'run/frozen.json'
    require(digest(manifest) == pin, 'frozen traces')
    tables = Tables()
    music(tables, read(manifest))
    synthetic(tables)
    rows = tables.finish()
    validate(rows)
    checks = {mode+'/'+rule: decision(rows, mode, rule)
              for mode, rule in product(('filter', 'combined'), RULES)}
    write(S / output, dict(rows=rows, checks=checks))
    print('Verified music and synthetic matrix', digest(S / output))


if __name__ == '__main__':
    main(*sys.argv[1:])
