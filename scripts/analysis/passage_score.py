"""1180. Join the frozen paired detections to the two historical scoring units."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import passage_study as study
import shared_score as shared
from shared_signals import design, require
from spectral_score import events, match, evaluate

RULES = ('L', 'B', 'L+S')
ARMS = ('ordinary', 'gain')


def passes(counts):
    return counts[0] >= 240 and counts[1] >= 3


def validate(grid, n, samples):
    attempts = {f['id']: f for f in grid['fits']}
    require(len(attempts) == len(grid['fits']), 'duplicate attempt')
    for f in attempts.values():
        require(0 <= f['file'] < n and 0 <= f['slice'][0] < f['slice'][1] <= samples, 'bounds')
    for arm in ARMS:
        run = grid[arm]
        rows = {r['id']: r for r in run['rows']}
        require(len(rows) == len(run['rows']) and len(set(run['kept'])) == len(run['kept'])
                and set(run['kept']) <= rows.keys(), 'kept inventory')
        for i, d in rows.items():
            require(0 <= d['file'] < n and d['L'] == passes(d['native'])
                    and d['B'] == (d['L'] or passes(d['shift'])), 'confidence')
            if i in attempts:
                require(d['fitted'] and all(d[k] == attempts[i][k] for k in ('file','speed','locked')),
                        'attempt mismatch')
            else:
                require(not d['fitted'] and d['native'][0] < 10, 'missing fit')
        run['by_id'] = rows
        run['output'] = [rows[i] for i in run['kept']]


def trace(path, hashes, members, names):
    require(study.checked(path) == hashes.pop(path.name), 'blind trace changed')
    with path.open() as stream:
        meta = study.header(stream, members)
        for name, line in zip(names, stream, strict=True):
            record = json.loads(line)
            require(record['query'] == name, 'query changed')
            pair = record['rows']
            for side in ('first','second'):
                validate(pair[side], len(members), pair['samples'])
            yield meta, pair


def check_signals(pair, q, members):
    require(pair['samples'] == 8000*(8+q['length']), 'duration')
    original = pair['first']['ordinary']['output']
    for rule, flag in [('default','L'), ('shifted','B')]:
        names = {members[d['file']] for d in original if d[flag]}
        require(shared.outcome(q, q['arm'], {m: [{'confidence':'confident'}] for m in names})
                == q[rule], 'historical credit')
    actual = sorted((members[d['file']], *d['span'], *d['track'], d['speed'], d['locked'],
                     *d['native'], *d['shift'], *d['overlap']) for d in original if d['native'][0] >= 60 or d['B'])
    saved = sorted((m, s['start_seconds'], s['end_seconds'], s['track_start_seconds'],
                    s['track_end_seconds'], s['speed'], s['playback']=='key-locked', s['hits'],
                    s['windows'], s['overlapping']['shifted_hits'], s['overlapping']['shifted_windows'],
                    s['overlapping']['hits'], s['overlapping']['windows'])
                   for m, segments in q['files'].items() for s in segments)
    for x, y in zip(actual, saved, strict=True):
        require(x[0] == y[0] and x[6:] == y[6:] and
                all(abs(a-b) < 1e-10 for a,b in zip(x[1:6], y[1:6])), 'historical segment')


def check_pilot(pair, old):
    require(pair['samples'] == 280000, 'pilot duration')
    grid = pair['first']
    fits = {f['id']: f for f in grid['fits']}
    for x, y in zip(grid['ordinary']['output'], old, strict=True):
        require(all(x[k] == y[k] for k in ('id','file','native','shift','span','speed','locked','L','B')),
                'historical detection')
        require(x['fitted'] == ('fit' in y), 'fit status')
        if x['fitted']:
            require(all(fits[x['id']][k] == y['fit'][k] for k in ('slice','pivot')), 'historical fit')


def calls(pair, arm, rule, timed):
    rows = list(pair['first'][arm]['output'])
    if rule == 'L+S':
        rows.extend(pair['second'][arm]['output'])
    flag = 'B' if rule == 'B' else 'L'
    if timed:
        return events(rows, flag)
    return [[file, 0, 1] for file in sorted({d['file'] for d in rows if d[flag]})]


def outcome(assertions, label):
    timed = 'onset' in label
    target = label['file']
    found = (match(assertions, target, label['onset']) if timed else
             next((i for i, e in enumerate(assertions) if e[0] == target), None))
    wrong = [e for i, e in enumerate(assertions) if i != found]
    files = {e[0] for e in wrong}
    related = files & label['copies'].keys()
    raw = int(found is not None)
    clean = int(raw and not wrong)
    state = ('blank' if not assertions else 'source' if clean else 'co' if raw
             else 'sub' if related else 'other')
    counts = dict(raw=raw, clean=clean, blank=int(not assertions), wrong=len(wrong),
                  pairs=len(files), affected=int(bool(wrong)), relative=len(related),
                  co=int(raw and bool(related)), substitution=int(not raw and bool(related)),
                  timing=sum(e[0] == target for e in wrong),
                  unrelated=len(files - related - {target}), assertions=len(assertions))
    return counts, state, wrong


def additions(before, after):
    """Match sorted disjoint events one to one by file and positive overlap."""
    available = before.copy()
    extra = []
    for e in after:
        for i, old in enumerate(available):
            if old[0] == e[0] and (old == e or min(old[2], e[2]) > max(old[1], e[1])):
                available.pop(i)
                break
        else:
            extra.append(e)
    return extra


def crossing(pair, rule, arm, event, timed):
    # First confident survivor in native order, first grid before second.
    other = 'ordinary' if arm == 'gain' else 'gain'
    for side in (('first','second') if rule == 'L+S' else ('first',)):
        grid = pair[side]
        for d in grid[arm]['output']:
            if d['file'] != event[0] or not d['B' if rule == 'B' else 'L']:
                continue
            if timed and not (event[1] <= d['span'][0] and d['span'][1] <= event[2]):
                continue
            prev = grid[other]['by_id'].get(d['id'])
            if prev is None:
                return 'no_fit'
            field = 'native' if d['L'] else 'shift'
            hits, windows = prev[field]
            if d['id'] not in grid[other]['kept']:
                return 'suppression'
            return ('both' if hits < 240 and windows < 3 else 'hits' if hits < 240
                    else 'windows' if windows < 3 else 'timing')
    raise ValueError('missing decisive detection')


def compare(pair, rule, label):
    timed = 'onset' in label
    left, right = [calls(pair, a, rule, timed) for a in ARMS]
    a, old, errors = outcome(left, label)
    b, new, wrong = outcome(right, label)
    result = Counter({f'{arm}_{k}':v for arm, row in zip(ARMS, (a,b)) for k,v in row.items()})
    result[f'{old}>{new}'] += 1
    for file, role in label['copies'].items():
        result[f'ordinary_role_{role}'] = int(any(e[0] == file for e in errors))
        result[f'gain_role_{role}'] = int(any(e[0] == file for e in wrong))
    result['newly_affected'] = int(bool(wrong) and not errors)
    for direction, x, y, before, after, arm, prev, now in (
            ('add', a,b,errors,wrong,'gain',left,right), ('drop', b,a,wrong,errors,'ordinary',right,left)):
        for field in ('raw','clean'):
            result[f'{direction}_{field}'] = int(y[field] > x[field])
        if y['raw'] > x['raw']:
            credited, = [e for e in now if e not in after]
            reason = crossing(pair, rule, arm, credited, timed)
            result[f'{direction}_source_{reason}'] += 1
        extra = {e[0] for e in after} - {e[0] for e in before}
        result[f'{direction}_pairs'] = len(extra)
        result[f'{direction}_events'] = len(additions(before, after))
        result[f'{direction}_affected_before'] = len(extra) if before else 0
        for file in extra:
            role = label['copies'].get(file, 'timing' if file == label['file'] else 'unrelated')
            result[f'{direction}_role_{role}'] += 1
            event = next(e for e in after if e[0] == file)
            reason = crossing(pair, rule, arm, event, timed)
            result[f'{direction}_wrong_{reason}'] += 1
        if label['ambiguous']:
            result[f'{direction}_ambiguous'] = len(additions(prev, now))
    result['changed'] = int(any(result[d+'_'+k] for d in ('add','drop') for k in ('raw','events')))
    return result


class Summary:
    def __init__(self):
        self.rows = defaultdict(Counter)
        self.groups = defaultdict(set)

    def add(self, keys, block, pair, label):
        for rule in RULES:
            counts = compare(pair, rule, label)
            counts['n'] = 1
            costs = [pair['default']] if rule == 'L' else [
                [pair['first'][a]['elapsed'] for a in ARMS]]
            sides = ['first']
            if rule == 'L+S':
                sides.append('second')
                costs.append([pair['second'][a]['elapsed'] for a in ARMS])
            counts['attempts'] = sum(len(pair[s]['fits']) for s in sides)
            counts['scale'] = pair['scale']
            for i, arm in enumerate(ARMS):
                counts[arm+'_seconds'] = sum(c[i] for c in costs)
                counts[arm+'_kept_fits'] = sum(d['fitted'] for s in sides for d in pair[s][arm]['output'])
            for key in keys:
                name = key+'/'+rule
                self.rows[name].update(counts)
                for k, v in counts.items():
                    if v and isinstance(v, int):
                        self.groups[name,k].add(block)
            yield rule, counts

    def finish(self):
        for (key, k), blocks in self.groups.items():
            self.rows[key][k+'_blocks'] = len(blocks)
        return self.rows


def calibration(work, dest, hashes):
    base = work / 's192/run'
    saved = work / 's192/score'
    rows = list(shared.paired_rows(base, 'calibration'))
    require(rows == shared.read(saved / 'rows.json')
            and shared.summarize(rows) == shared.read(saved / 'tables.json'), '1151 replay')
    summary = Summary()
    labels = iter(rows)
    names = [f'{i:04}.wav' for i, _ in enumerate(design())]
    for seed in study.SEEDS:
        for arm, members in shared.ARMS.items():
            path = dest / f'{seed}-{arm}.jsonl'
            files = [f'{j:03}.wav' for j in range(len(members))]
            stats = shared.read(base / str(seed) / f'{arm}.json')
            for (meta, pair), cue in zip(trace(path, hashes, files, names), design(), strict=True):
                q = next(labels)
                require((seed, arm, cue['key']) == (q['seed'], q['arm'], q['key'])
                        and meta['postings'] == stats['index']['postings'], '1150 inventory')
                check_signals(pair, q, members)
                group = shared.group(q)
                label = dict(file=0 if arm == 'present' and q['source'] == 'a' else None,
                             copies={members.index(c):c for c in 'bc'} if group in ('partial','identical') else {},
                             ambiguous=group == 'identical')
                key = arm+'/'+group
                keys = [key]
                if group == 'partial':
                    keys.extend(f'{key}/{k}-{q[k]}' for k in ('length','kind','join','onset','spectrum'))
                if group == 'private' and q['length'] == 24 and q['join'] == 'cut':
                    keys.append(arm+'/positive')
                for rule, counts in summary.add(keys, seed, pair, label):
                    if rule != 'L+S':
                        old = q['default' if rule == 'L' else 'shifted']
                        require(counts['ordinary_raw'] == old['credit']
                                and counts['ordinary_blank'] == old['blank'], '1150 file score')
    require(next(labels, None) is None, 'incomplete calibration')
    return summary.finish()


def pilot(work, dest, hashes):
    base = work / 's194/pilot'
    summary = Summary()
    for group in study.GROUPS:
        root = base / str(group)
        truth = shared.read(root / 'truth.json')
        names = shared.read(root / 'queries.json')
        require({q['query']:q['sha256'] for q in truth} == names and len(names) == 80, 'pilot labels')
        for arm in study.ARMS:
            members = shared.read(root / f'{arm}.json')
            path = dest / f'{group}-{arm}.jsonl'
            with (root / f'{arm}.jsonl').open() as stream:
                previous = study.header(stream, members)
                for i, ((meta, pair), q, line) in enumerate(zip(
                        trace(path, hashes, members, names), truth, stream, strict=True)):
                    old = json.loads(line)
                    block = 20*group + i//4
                    require(meta == previous and old['query'] == q['query'] == f'{group*80+i:04}.wav'
                            and q['block'] == block, 'pilot query')
                    check_pilot(pair, old['rows'])
                    slot = block % 20
                    target = slot if arm == 'source' or arm.startswith('both') else None
                    copy = slot+20 if arm not in ('source','absent') else None
                    label = dict(file=target, copy=copy, onset=q['onset'], ambiguous=arm.endswith('15'),
                                 copies={} if copy is None else {copy:'copy'})
                    keys = [arm, arm+'/'+q['join'], arm+'/phase'+str(q['half'])]
                    for rule, counts in summary.add(keys, block, pair, label):
                        if rule != 'L+S':
                            original = events(old['rows'], rule)
                            require(original == calls(pair, 'ordinary', rule, True), 'historical events')
                            score = evaluate(original, [], label)
                            require(all(counts['ordinary_'+k] == score[k] for k in (
                                'raw','clean','wrong','blank','pairs','timing','unrelated','co','substitution')),
                                '1173 exact credit')
    results = summary.finish()
    historical = shared.read(base / 'result.json')['results']
    for arm in study.ARMS:
        for rule in ('L','B'):
            totals = results[arm+'/'+rule]
            require(all(totals['ordinary_'+k] == historical[arm][rule][k] for k in (
                'raw','clean','wrong','blank','pairs','affected','timing','unrelated','co','substitution')),
                '1173 totals')
    return results


def decision(signals, music, rule):
    primary = signals['present/partial/'+rule]
    baseline = [signals[f'{a}/partial/L'] for a in shared.ARMS]
    require(all(r['ordinary_affected_blocks'] >= 8 for r in baseline), 'uninformative')
    controls = signals['present/positive/'+rule]
    checks = dict(positive=min(controls[a+'_clean'] for a in ARMS) >= 46,
                  partial=primary['add_clean'] > primary['drop_clean'],
                  heavy=music['source/'+rule]['add_clean'] > music['source/'+rule]['drop_clean'])
    for name, results, keys in (
            ('signals',signals,[f'{a}/{k}' for a in shared.ARMS for k in
                                ('partial','private','negative','identical')]),
            ('music',music,study.ARMS)):
        for key in keys:
            r = results[key+'/'+rule]
            require(r['n'] == (240 if name == 'music' else 576 if key.endswith('partial') else 288)
                    and r['n_blocks'] == (60 if name == 'music' else 24), 'wrong denominator')
            for metric in ('add_pairs','add_events','drop_clean','add_ambiguous','add_role_unrelated'):
                if r[metric]:
                    checks[f'{name}/{key}/{metric}'] = False
            if name == 'signals' and any(r[a+'_unrelated'] for a in ARMS):
                checks[key+'/negative'] = False
    return dict(checks=checks, passed=all(checks.values()))


def score(work, dest, out):
    require(study.original(work) == study.PIN, 'inputs changed')
    hashes = shared.read(dest / 'frozen.json')
    signals = calibration(work, dest, hashes)
    music = pilot(work, dest, hashes)
    require(not hashes, 'unused trace')
    decisions = {rule:decision(signals, music, rule) for rule in RULES}
    shared.write(out, dict(signals=signals, music=music, decisions=decisions))


if __name__ == '__main__':
    score(*map(Path, sys.argv[1:]))
