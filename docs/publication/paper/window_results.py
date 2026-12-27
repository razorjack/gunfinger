"""Replay the two studies from one extended run, using the original scoring code."""

from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'scripts/analysis'))
import check_paired_starts as starts
import mixing_score as ms
import public_rescues as rescues
import window_repeat as repeat
import window_statistics as stats
from public_rescues import require, sc


def play(q, record, item, omitted):
    present = sc.Record(record)
    row = ms.paired(q, present, sc.Record(omitted))
    s = row['any']
    require(s == row['event'], 'different overlap decisions')
    require(not any(any(errors.values()) for errors in row['errors'].values()), 'unexpected event')
    repeat.check_credit(item, {'L@240': {'any': s['L']}})
    label = q['start_seconds'], q['end_seconds']
    candidates = present.target_first[q['target']]
    if s['rescued']:
        witness = stats.witness(candidates, label, 'any')
        require(witness == stats.witness(candidates, label, 'event'), 'different hit witnesses')
        require(all(s[k] == witness[k] for k in ('A', 'B', 'C', 'measured', 'frozen'))
                and s['A'] == s['both'], 'different fixed decisions')
        require(not witness['without B'] and (not witness['identical'] or s['C']),
                'unexpected fixed selection overlap')
        s.update(identical=witness['identical'], lost=witness['lost'])
        if s['measured']:
            fit = ms.fh.replay(candidates[0], label)
            row['survival'] = len(fit['C'].ids), len(fit['frozen'])
    if s['miss'] and not s['rescued']:
        row['bands'] = [[len(ids) for _, ids in c.at(5)] for c in candidates]
    row['second_credit'] = any(d['confident'] and d['asset'] == q['target']
                               and d['start_seconds'] < label[1] and d['end_seconds'] > label[0]
                               for d in record['second'])
    row['name'] = q['name']
    row['first'] = hashlib.sha256(json.dumps(record['first'], sort_keys=True,
                                             allow_nan=False).encode()).digest()
    return row


def batch(base, rows, design, audit, control):
    held = {}
    for arm, members in ms.mc.gp.library_members(design):
        records, counts = repeat.load_arm(base, rows, arm, set(members), control)
        if arm == 'present':
            present = records
            audit['present'].update(counts)
        else:
            require(held.keys().isdisjoint(records), 'overlapping omissions')
            held.update(records)
            audit['held'].update(counts)
    require(present.keys() == held.keys(), 'different query sets')
    return [play(q, *present[q['name']], held[q['name']][0]) for q in rows]


def population(rows, result, saved, name, control=False):
    cell = ms.cell(rows, 'any')
    if not control:
        cell['bootstrap'] = ms.bootstrap(rows, 'any')
    for method in ('any', 'event'):
        reference = result[method][name]
        require(all(reference[k] == v for k, v in cell.items()), 'population differs')
    counts = cell['plays']
    for k in ('identical', 'lost'):
        counts[k] = sum(r['any'].get(k, 0) for r in rows)
    require(all(saved['counts'].get(k, 0) == v for k, v in counts.items()
                if k not in ('multiple', 'lost_search', 'lost_recount')), 'statistics differ')
    require(counts['lost'] + counts['C'] == counts['frozen'], 'incomplete loss partition')
    require(counts['rescued'] == counts['both'] + counts['second']
            and counts['miss'] == counts['rescued'] + counts['recount'] + counts['neither']
            and counts['n'] == counts['L'] + counts['miss'], 'incomplete miss partition')
    return cell


def control_intervals(rows, score):
    for r, entry in zip(rows, score['figure'], strict=True):
        require(all(r[k] == entry[k] for k in ('name', 'target', 'length', 'join'))
                and all(r['any'][k] == entry['found'][k + '@240'] for k in ms.RULES),
                'different control play')
    pairs = [dict(target=r['target'], present={k + '@240': {'any': r['any'][k]} for k in ms.RULES})
             for r in rows]
    gain = sc.paired(pairs, *sc.PRIMARY_A)
    require(dict(gain, reading=sc.claim_a(gain['diff'])) == score['registered']['a'], 'gain differs')
    misses = []
    for r in rows:
        s = r['any']
        if s['miss']:
            outcome = 'both' if s['both'] else 'second_only' if s['second'] else 'other'
            misses.append((r['target'], outcome))
    targets = ms.groups(rows, 'target')
    vectors = [tuple(sum(r['any'][k] for r in targets[t]) for k in ('rescued', 'B', 'C'))
               for t in sorted(targets)]
    return gain['diff'], rescues.uncertainty(misses), ms.fh.limits(vectors)['intervals']


def replay(root, version):
    design = starts.inputs(root, starts.VERSIONS[version])
    result = repeat.read(root / 'result.json')
    saved = repeat.read(root / 'statistics.json')
    require(repeat.read(root / 'control-check.json') == {'control': result['control']},
            'different control')
    audit = dict(present=Counter(), held=Counter())
    control = batch(root / 'control', design['queries'], design, audit, True)
    require(audit == result['control']['audit'], 'control fit totals differ')
    audit = dict(present=Counter(), held=Counter())
    extension = []
    for i in range(len(starts.BATCHES)):
        base = root / 'study' / str(i)
        extension.extend(batch(base, repeat.read(base / 'plays.json'), design, audit, False))
    require(audit == result['audit'], 'extension fit totals differ')
    long = [r for r in extension if r['join'] in ('long', 'loud')]
    first = population(control, result['control'], saved['control'], 'all', True)
    primary = {'all': population(extension, result, saved['extension'], 'all'),
               'both_long': population(long, result, saved['both_long'], 'both_long')}
    require(ms.robustness(primary) == result['robustness'] == 'unresolved', 'outcome differs')
    intervals = control_intervals(control, repeat.read(root / 'control/score.json'))
    return dict(control=control, extension=extension, first=first, primary=primary,
                intervals=intervals, short=ms.counts([r for r in long if r['length'] == 15], 'any'))


def changes(old, new, control):
    """Both designs are pinned. Compare ordered queries, never hit IDs between fits."""
    pairs = list(zip(old, new, strict=True))
    require(all(a['name'] == b['name'] for a, b in pairs), 'unpaired queries')
    for key in ms.RULES:
        changed = [(a, b) for a, b in pairs if a['any'][key] != b['any'][key]]
        if control and key == 'L2r':
            (a, b), = changed
            require(a['length'] == 15 and a['join'] == 'fade' and a['any']['recount']
                    and b['any']['neither'], 'wrong control change')
            bands = a['bands'], b['bands']
        else:
            require(not changed, 'different individual credits')
    strict = [(a, b) for a, b in pairs if a['any']['C'] != b['any']['C']]
    (a, b), = strict
    require(b['any']['C'] == control and a['any']['frozen'] and b['any']['frozen'],
            'wrong strict change')
    if control:
        return a['survival'], b['survival'], bands
    extra, = [(x, y) for x, y in pairs if x['second_credit'] != y['second_credit']]
    require(extra[1]['second_credit'] and extra[0]['any']['L'], 'wrong second search change')
    return a['survival'], b['survival'], sum(x['first'] != y['first'] for x, y in pairs)
