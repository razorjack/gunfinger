"""1310. Score frozen traces only. Keep the two confidence rules separate."""
from collections import Counter, defaultdict
from itertools import product
import json
import random
import sys

from collect import (ARMS, BATCHES, provenance, PRIOR, RULES, RUN, S, SEEDS, SLOTS,
                     chain_evidence, chain_probe, checked, digest, music_inputs,
                     read, require, short, six, study, write)
from stages import MODES, compare
import score as historical
from passage_score import additions
from recount import passes


def events(data, rule, main):
    # 1080 combines the two grids' passing spans, including touching
    # spans. 1173 uses the detection interval and strict overlap.
    spans = defaultdict(list)
    for d, grids in data:
        if not d[rule]:
            continue
        if main:
            spans[d['file']].extend(span for g, span in grids[:1 if rule == 'L' else 2] if passes(g))
        else:
            spans[d['file']].append(d['span'])
    result = []
    for file in sorted(spans):
        for a, b in sorted(spans[file]):
            if result and result[-1][0] == file and (a < result[-1][2] or main and a == result[-1][2]):
                result[-1][2] = max(result[-1][2], b)
            else:
                result.append([file, a, b])
    return result


def changes(calls, scores):
    row = Counter(n=1)
    for mode, (counts, _, _) in scores.items():
        row.update({mode+'_'+k: v for k, v in counts.items()})
        row[mode+'_all_co'] = counts['raw'] and counts['affected']
        row[mode+'_all_substitution'] = not counts['raw'] and counts['affected']
    a, b = MODES
    row['event_change'] = calls[a] != calls[b]
    row['name_change'] = {e[0] for e in calls[a]} != {e[0] for e in calls[b]}
    row['interval_only'] = row['event_change'] and not row['name_change']
    row[scores[a][1]+'>'+scores[b][1]] += 1
    for side, x, y in (('add_', a, b), ('drop_', b, a)):
        left, _, before = scores[x]
        right, _, after = scores[y]
        for k in ('raw', 'clean', 'any', 'affected', 'blank', 'co', 'substitution'):
            row[side+k] = right[k] > left[k]
        row[side+'wrong_pairs'] = len({e[0] for e in after} - {e[0] for e in before})
        row[side+'wrong_events'] = len(additions(before, after))
        row[side+'events'] = len(additions(calls[x], calls[y]))
        row[side+'names'] = len({e[0] for e in calls[y]} - {e[0] for e in calls[x]})
    return row


def load(path, hashes):
    require(digest(path) == hashes.pop(path.name), 'trace digest')
    return path.open()


def schedule_from_manifests(design):
    for arm, members in study.mixing.mc.gp.library_members(design):
        for i in range(3):
            queries = read(study.MIX / str(i) / 'plays.json')
            selected = {q['name']+'.wav': q['sha256'] for q in queries
                        if arm == 'present' or arm == f"fold-{q['fold']}"}
            yield 'main', i, arm, sorted(members), dict(sorted(selected.items()))
    for i in range(3):
        root = study.PILOT / str(i)
        for arm in study.passage.ARMS:
            yield 'pilot', i, arm, sorted(read(root / (arm+'.json'))), read(root / 'queries.json')


def music(tables, hashes, previous):
    design = read(study.CONTROL / 'Q/plays.json')
    targets = study.mixing.mc.gp.fisher_yates(sorted(design['targets']), random.Random(71000))
    for kind, i, arm, files, names in schedule_from_manifests(design):
        main = kind == 'main'
        label = ('present' if arm == 'present' else 'missing') if main else arm
        prefix = kind+'/'+label
        batch = f'{kind}-{i}-{arm}'
        paired = defaultdict(list)
        with load(RUN / (batch+'.jsonl'), hashes) as fresh, load(
                PRIOR / 'run' / (batch+'-base.jsonl'), previous) as prior:
            require(study.header(fresh, files) == study.header(prior, files), 'music catalogue')
            truth = (study.MIX if main else study.PILOT) / str(i)
            labels = read(truth / ('plays.json' if main else 'truth.json'))
            schedule = {(q['name']+'.wav' if main else q['query']): q for q in labels}
            for j, (name, a, b) in enumerate(zip(names, fresh, prior, strict=True)):
                q = schedule[name]
                record, saved = json.loads(a), json.loads(b)
                rows = record['rows']
                require(record['query'] == saved['query'] == name and q['sha256'] == names[name]
                        and dict(n=rows['n'], detections=rows['base']['detections']) == saved['rows']
                        and rows['n'] == q.get('seconds', 35)*8000, '1300 baseline')
                if main:
                    block = design['targets'].index(q['target'])
                    target = files.index(q['target']) if arm == 'present' else None
                    require((q['target'] in files) == (target is not None), 'fold membership')
                    span = q['start_seconds'], q['end_seconds']
                    relatives = set()
                else:
                    block = 20*i + j//4
                    require(block == q['block'] and q['target'] == targets[block]
                            and (q['join'], q['half']) == (('long', 'loud')[j%4//2], j%2),
                            'pilot schedule')
                    slot = block % 20
                    target = slot if arm == 'source' or arm.startswith('both') else None
                    relatives = set() if arm in ('source', 'absent') else {slot+20}
                    span = q['onset'], q['onset']+15
                stats, _, data = compare(rows, len(files))
                tables.add([prefix+'/search'], block, stats)
                for rule in ('B', 'L'):
                    calls = {k: events(v, rule, main) for k, v in data.items()}
                    scores = {k: historical.outcome(v, target, span, relatives) for k, v in calls.items()}
                    row = changes(calls, scores)
                    require(not row['event_change'] or stats['kept'], 'event without detection')
                    tables.add([prefix+'/'+rule], block, row)
                    cell = (block, q['join'], q.get('slot'), q.get('length_seconds'), rule)
                    paired[cell].append((span[0], [{e[0] for e in calls[k]} for k in MODES],
                                         [bool(scores[k][0]['raw']) for k in MODES]))
        for (block, _, _, _, rule), pair in paired.items():
            (x, a, ra), (y, b, rb) = sorted(pair)
            require(abs(y-x-5) < 1e-10, 'music delay')
            c = Counter(n=1)
            for i, mode in enumerate(MODES):
                c[mode+'_source'] = ra[i] != rb[i]
                c[mode+'_gain'] = rb[i] and not ra[i]
                c[mode+'_loss'] = ra[i] and not rb[i]
                c[mode+'_any'] = a[i] != b[i]
            for k in ('any', 'source'):
                c['new_'+k] = c['direct_'+k] and not c['base_'+k]
                c['resolved_'+k] = c['base_'+k] and not c['direct_'+k]
            tables.add([prefix+'/'+rule+'/delay'], block, c)
    for rule, n, heavy in [('B',3062,4), ('L',2402,2)]:
        for arm in ['present', 'missing']:
            r = tables.rows['main/'+arm+'/'+rule]
            require(r['n'] == 5616 and r['base_raw'] == r['base_clean'] ==
                    (n if arm == 'present' else 0) and r['base_wrong'] == 0, '1303')
        for arm in study.passage.ARMS:
            r = tables.rows['pilot/'+arm+'/'+rule]
            found = heavy if arm == 'source' or arm.startswith('both') else 0
            errors = heavy if arm.endswith('15') else 0
            require(r['n'] == 240 and r['base_raw'] == found
                    and r['base_pairs'] == r['base_wrong'] == errors
                    and r['base_clean'] == max(0, found-errors)
                    and r['base_co'] == (errors if found else 0)
                    and r['base_substitution'] == (0 if found else errors), '1305')


def segment(d, rule):
    hits, windows = d['native']
    s = dict(start_seconds=d['span'][0], end_seconds=d['span'][1],
             track_start_seconds=d['track'][0], track_end_seconds=d['track'][1],
             speed=d['speed'], playback='key-locked' if d['locked'] else 'turntable',
             hits=hits, windows=windows, confidence='confident' if d[rule] else 'possible')
    if rule == 'B':
        s['overlapping'] = dict(hits=d['union'][0], windows=d['union'][1],
                                shifted_hits=d['shift'][0], shifted_windows=d['shift'][1])
    return s


def parity(rows, data, root, saved, arm, j, prior):
    lines, proposed, selected, _ = rows['base']['stages']
    for command, rule in zip(RULES, ('L', 'B'), strict=True):
        trace = prior[command, j]
        chain_evidence.query(trace, root, j, command)
        old = chain_evidence.parse(trace, False)
        require(lines == [[int(l.name.split('.')[0]), l.window, l.playback == 'KeyLocked',
                          l.speed, l.offset, l.hits, l.first, l.last] for l in old.search.lines]
                and proposed == list(map(list, old.search.proposed))
                and selected == list(map(list, old.search.selected)), '1260 discovery')
        for (_, bins), (counts, _, raw, _) in zip(old.rungs.values(), rows['rungs'], strict=True):
            require([counts[1][1], len(raw)] == bins[2:], '1260 rung')
        path = f'{SLOTS[arm]}-{command}/{j:02}.json'
        plays = checked(root / path, saved[path])['plays']
        expected = defaultdict(list)
        for play in plays:
            for file in [play['asset'], *play['same_audio']]:
                expected[int(file.split('.')[0])].extend(play['segments'])
        actual = defaultdict(list)
        for d, _ in data['base']:
            if d[rule] or d['native'][0] >= 60:
                actual[d['file']].append(segment(d, rule))
        for group in actual.values():
            group.sort(key=lambda s: s['start_seconds'])
        require(actual == expected, '1260 report segments')
    # The 1271 cohort was defined before the first suppression.
    return (bool(old.search.chains('0.wav')),
            any(old.search.lines[ids[0]].name == '0.wav' for ids in old.fits),
            any(d['confidence'] == 'confident' for d in expected.get(0, [])))


def outcome(calls, eligible, identical):
    names = {e[0] for e in calls}
    correct = eligible and 'a' in names
    allowed = set('abc') if identical else {'a'} if eligible else set()
    wrong = [e for e in calls if e[0] not in allowed]
    clean = correct and not wrong
    state = ('blank' if not names else 'compatible' if identical and not wrong else
             'clean' if clean else 'co' if correct else 'sub')
    return Counter(compatible=len(names & allowed) if identical else 0, raw=correct, clean=clean, any=correct, affected=bool(wrong), pairs=len(wrong),
                   wrong=len(wrong), blank=not names, co=correct and bool(wrong),
                   substitution=bool(wrong) and not correct), state, wrong


def timing(a, b, identical=False):
    row = Counter(n=1)
    for i, mode in enumerate(MODES):
        x, y = a[i], b[i]
        row[mode+'_any'] = x != y
        if identical:
            row[mode+'_compatible_gain'] = len(y-x)
            row[mode+'_compatible_loss'] = len(x-y)
            continue
        row[mode+'_source'] = ('a' in x) != ('a' in y)
        row[mode+'_gain'] = 'a' in y-x
        row[mode+'_loss'] = 'a' in x-y
        row[mode+'_chain'] = a[i+2] != b[i+2]
    for k in ('source', 'any', 'chain'):
        row['new_'+k] = row['direct_'+k] and not row['base_'+k]
        row['resolved_'+k] = row['base_'+k] and not row['direct_'+k]
    if row['base_source'] and row['base_chain']:
        miss, hit = (b, a) if a[2] else (a, b)
        require('a' not in miss[0] and 'a' in hit[0], 'one-sided comparison')
        if miss[7] == 'B':
            require(miss[6] == (False, False, False) and hit[6] == (True, True, True),
                    'archived one-sided membership')
        row.update(one=1, restored_chain=miss[3], restored_selected=miss[4],
                   restored_eligible=miss[5], restored_name='a' in miss[1],
                   lost_selected=not hit[4], lost_eligible=not hit[5],
                   lost_chain=not hit[3], lost_name='a' not in hit[1])
    return row


def synthetic(tables, hashes):
    _, outputs, _ = chain_probe.archive()
    for seed in SEEDS:
        pairs = defaultdict(dict)
        for i, slots in short.GROUPS.items():
            key = f'{seed}/{i}'
            root = short.old.scratch() / 'run' / key
            saved = outputs[key]
            stream = chain_evidence.trace(root, saved)
            for arm, members in ARMS.items():
                traces = {(r, j): next(stream) for r in RULES for j in range(len(BATCHES[i]))}
                path = RUN / f'{seed}-{i}-{arm}.jsonl'
                with load(path, hashes) as fresh:
                    study.header(fresh, [f'{n}.wav' for n in range(len(members))])
                    for j, text in zip(slots, fresh, strict=True):
                        q, phase, period = BATCHES[i][j]
                        group = short_score_group(q)
                        key = f'short/{group}/{phase}/{arm}'
                        record = json.loads(text)
                        rows = record['rows']
                        require(record['query'] == f'{j:02}.wav' and rows['n'] == 264000, 'short input')
                        stats, files, data = compare(rows, len(members))
                        old = parity(rows, data, root, saved, arm, j, traces)
                        tables.add([key+'/search', key+'/search/'+str(period)], seed, stats)
                        source = [bool(f[0]['proposed']) and arm == 'present' for f in files]
                        selected = arm == 'present' and bool(files[1][0]['selected'])
                        eligible = arm == 'present' and bool(files[1][0]['eligible'])
                        if arm == 'present' and group == 'partial':
                            require(old[0] == old[1] == source[0], '1271 proposal and eligibility')
                        for rule in ('B', 'L'):
                            calls = {}
                            for mode, detections in data.items():
                                # 33 s is shorter than the 90 s grouping gap.
                                spans = defaultdict(list)
                                for d, _ in detections:
                                    if d[rule] or d['native'][0] >= 60:
                                        spans[members[d['file']]].extend(d['span'])
                                passing = {members[d['file']] for d, _ in detections if d[rule]}
                                calls[mode] = sorted([k, min(v), max(v)] for k, v in spans.items()
                                                     if k in passing)
                            scores = {k: outcome(v, arm == 'present' and group in ('partial','private'),
                                                 group == 'identical') for k, v in calls.items()}
                            row = changes(calls, scores)
                            tables.add([key+'/'+rule, key+'/'+rule+'/'+str(period)], seed, row)
                            names = [{e[0] for e in calls[k]} for k in MODES]
                            if rule == 'B' and arm == 'present':
                                require(old[2] == ('a' in names[0]), 'archived source credit')
                            pairs[key+'/'+rule, q['key']][period] = (
                                *names, *source, selected, eligible, old, rule)
            require(next(stream, None) is None, 'extra short trace')
        require(len(pairs) == 240, 'short schedule')
        for (key, _), pair in pairs.items():
            tables.add([key+'/delay'], seed, timing(pair[0], pair[1], '/identical/' in key))
    for phase, one, n in [(0,28,44),(64,39,63)]:
        row = tables.rows[f'short/partial/{phase}/present/B/delay']
        require((row['n'],row['one'],row['base_any']) == (288,one,n), '1271')


def short_score_group(q):
    return 'partial' if q['kind'] in ('before','after') else q['kind']


def score(pin):
    require(digest(RUN / 'frozen.json') == pin, 'trace manifest')
    frozen = read(RUN / 'frozen.json')
    require(provenance() == frozen['build']
            and frozen['inputs'] == short.expected(chain_probe.archive()[0]), 'frozen build or cues')
    previous = music_inputs(True)
    tables = historical.Tables()
    hashes = frozen['traces']
    synthetic(tables, hashes)
    music(tables, hashes, previous)
    require(not hashes, 'unused trace')
    return dict(period=six(), tables=tables.finish())


if __name__ == '__main__':
    write(S / sys.argv[2], score(sys.argv[1]))
