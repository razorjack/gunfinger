#!/usr/bin/env python3
"""Session 107's joint rule J (docs/brief-107.md, experiment 0502) scored on
saved reports, beside each engine alone, as experiments 0503 and 0504 did;
moved from `work/s107/scripts/joint.py` and `unmix_joint.py` in session 112
with every join by key.

    joint_rule.py sweep NAME INVARIANT_REPORT LADDER_REPORT|-
    joint_rule.py mixes NAME INVARIANT_REPORT LADDER_REPORT
    joint_rule.py robust NAME INVARIANT_REPORT LADDER_REPORT
    joint_rule.py unmix TRUTH LADDER_REPORT INVARIANT_REPORT

The pair is confident on a detection when (A) the ladder alone is confident
on it, or (B) the invariant engine's detection has 10 hits or more and its
ladder count (`--ladder-count`) is at least L = 576 exact pairs in total,
with W = 3 windows of K = 20 or more. A detection under 10 hits has no
count (the harness counts from 10), so it cannot meet B. Classes by
`relation_classes.py`.

Every join fails rather than guess. The two reports of a panel must have
the same seed and the same queries or plays, each once: sweep queries by
file, start and speed, with the same held-out flag; `robust` queries by
condition, speed and number, with the same file and held-out flag; mixes
by name, and each play by file, start and end; UnmixDB's plays by mix and
position with the same file, over every mix of the truth file. One join
stays positional because the report holds nothing else to join on: an
invariant report lists its ladder counts in the order of its detections
(`ladder_counts`, one list per query or mix), and the lists must be as
long as the detections. In `robust` every detection of 10 hits or more
must carry its count, so a report made without `--ladder-count` is
refused.

Two conventions are 0503's and are kept so that its totals reproduce:
clause B credits a mix's play to a detection of the play's recording
cluster only, where the harness's levels also credit a file judged to
carry the title; and in `robust` clause B credits a detection of role
`same-title` as right, where the engines' own columns count the query's
own recording only.

Relative paths resolve against the data root (`GUNFINGER_ROOT`, or the
current directory). Standard library only; reads reports, prints one JSON
object (or the UnmixDB table).
"""
import collections
import json
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import relation_classes as classes  # noqa: E402

L, W, K, H = 576, 3, 20, 10
ROOT = os.environ.get('GUNFINGER_ROOT', os.getcwd())


def load(p):
    with open(p if os.path.isabs(p) else os.path.join(ROOT, p)) as f:
        return json.load(f)


def clause_b(det, count):
    return (count is not None and det['hits'] >= H and count['exact'] >= L
            and sum(1 for w in count['windows'] if w['exact'] >= K) >= W)


def right(d):
    return bool(d.get('correct') or d.get('same_title'))


def overlaps(a, b):
    return a['start_seconds'] < b['end_seconds'] and b['start_seconds'] < a['end_seconds']


def paired(dets, counts, where):
    """Each detection with its ladder count, which must be listed one for one."""
    if counts is None or len(counts) != len(dets):
        sys.exit(f'{where}: {len(dets)} detections and '
                 f'{"no" if counts is None else len(counts)} ladder counts')
    return list(zip(dets, counts))


def unique(rows, key, where):
    """`rows` by `key`, failing on a key seen twice."""
    out = {}
    for row in rows:
        k = key(row)
        if k in out:
            sys.exit(f'{where}: {k} twice')
        out[k] = row
    return out


def same_seed(a, b, where):
    if a.get('seed') != b.get('seed'):
        sys.exit(f"{where}: seeds {a.get('seed')} and {b.get('seed')}")


def same_keys(a, b, where):
    if set(a) != set(b):
        missing = sorted(set(a) ^ set(b))[:3]
        sys.exit(f'{where}: the two reports hold other queries or plays, for example {missing}')


def sweep_key(q):
    return (q['asset'], round(q['start_seconds'], 3), round(q['speed_percent'], 3))


def sweep(name, inv_path, lad_path, rel):
    inv = load(inv_path)
    unique(inv['queries'], sweep_key, inv_path)
    lq = None
    if lad_path != '-':
        lad = load(lad_path)
        same_seed(inv, lad, lad_path)
        lq = unique(lad['queries'], sweep_key, lad_path)
        same_keys({sweep_key(q) for q in inv['queries']}, lq, lad_path)
    counts_of = inv.get('ladder_counts')
    if counts_of is None or len(counts_of) != len(inv['queries']):
        sys.exit(f'{inv_path}: the ladder counts do not list every query')
    out = collections.Counter()
    named = collections.defaultdict(list)
    for q, counts in zip(inv['queries'], counts_of):
        label = f"{q['asset']} {q['speed_percent']:+.0f}%"
        if lq is None:
            lad_dets = []
        else:
            if lq[sweep_key(q)]['held_out'] != q['held_out']:
                sys.exit(f'{lad_path}: {label} is held out in one report only')
            lad_dets = lq[sweep_key(q)]['detections']
        pairs = paired(q['detections'], counts, f'{inv_path}, {label}')
        if not q['held_out']:
            out['indexed'] += 1
            lad_right = any(right(d) and d['confident'] for d in lad_dets)
            inv_right = any(right(d) and d['confident'] for d in q['detections'])
            b_right = any(right(d) and clause_b(d, c) for d, c in pairs)
            out['ladder right'] += lad_right
            out['invariant right'] += inv_right
            out['pair right'] += lad_right or b_right
            out['B only'] += b_right and not lad_right and not inv_right
            out['invariant only lost by pair'] += inv_right and not (lad_right or b_right)

        def witness(asset):
            key = rel.key(asset)
            return max((x['hits'] for x in lad_dets if rel.key(x['asset']) == key), default=0)

        def others(engine, confident_dets):
            for d in confident_dets:
                if right(d) and not q['held_out']:
                    continue
                ladder = engine == 'ladder'
                cls, why = classes.classify(rel, 'ladder' if ladder else 'invariant', [q['asset']], d['asset'],
                                            0 if ladder else witness(d['asset']))
                yield cls, why, d
        lad_conf = [d for d in lad_dets if d['confident']]
        b_conf = [d for d, c in pairs if clause_b(d, c)]
        inv_conf = [d for d in q['detections'] if d['confident']]
        pair_keys = set()
        for cls, why, d in others('ladder', lad_conf):
            out[f'ladder {cls}'] += 1
            named[f'ladder {cls}'].append(f"{label} -> {d['asset']} ({d['hits']})")
            pair_keys.add(rel.key(d['asset']))
            out[f'pair {cls}'] += 1
            named[f'pair {cls}'].append(f"{label} -> {d['asset']} (ladder {d['hits']})")
        for cls, why, d in others('invariant', b_conf):
            if rel.key(d['asset']) in pair_keys:
                continue
            out[f'pair {cls}'] += 1
            named[f'pair {cls}'].append(f"{label} -> {d['asset']} (B, {d['hits']} hits) {why}")
        for cls, why, d in others('invariant', inv_conf):
            out[f'invariant {cls}'] += 1
    timing = dict(search=inv['mean_search_seconds'], count=inv['mean_ladder_count_seconds'],
                  analysis=inv['mean_analysis_seconds'])
    return dict(name=name, counts=dict(out), named=dict(named), seconds=timing)


def play_key(play):
    truth = play['truth']
    return (truth['asset'], round(truth['start_seconds'], 3), round(truth['end_seconds'], 3))


def mixes(name, inv_path, lad_path, rel):
    inv = load(inv_path)
    lad_report = load(lad_path)
    same_seed(inv, lad_report, lad_path)
    lad = unique(lad_report['mixes'], lambda m: m['mix']['name'], lad_path)
    inv_mixes = unique(inv['mixes'], lambda m: m['mix']['name'], inv_path)
    same_keys(inv_mixes, lad, lad_path)
    out = collections.Counter()
    named = collections.defaultdict(list)
    for m in inv['mixes']:
        lm = lad[m['mix']['name']]
        pairs = paired(m['detections'], m.get('ladder_counts'), f"{inv_path}, {m['mix']['name']}")
        b_dets = [d for d, c in pairs if clause_b(d, c)]
        inv_plays, lad_plays = m['score']['plays'], lm['score']['plays']
        if [play_key(p) for p in inv_plays] != [play_key(p) for p in lad_plays]:
            sys.exit(f"{m['mix']['name']}: the two reports' plays differ")
        unique(inv_plays, play_key, f"{inv_path}, {m['mix']['name']}")
        for inv_play, lad_play in zip(inv_plays, lad_plays):
            truth = inv_play['truth']
            if truth['held_out']:
                continue
            out['plays'] += 1
            key = rel.key(truth['asset'])
            lad_ok = lad_play['level'] == 'confident'
            inv_ok = inv_play['level'] == 'confident'
            b_ok = any(rel.key(d['asset']) == key and overlaps(d, truth) for d in b_dets)
            out['ladder right'] += lad_ok
            out['invariant right'] += inv_ok
            out['pair right'] += lad_ok or b_ok
            out['B only'] += b_ok and not lad_ok and not inv_ok
        out['ladder wrong'] += len(lm['score']['wrong_confident'])
        out['invariant wrong'] += len(m['score']['wrong_confident'])
        plays = m['mix']['plays']
        for d in b_dets:
            here = [p for p in plays if overlaps(p, d)]
            if any(rel.key(p['asset']) == rel.key(d['asset']) and not p['held_out'] for p in here):
                continue
            cls, why = classes.classify(rel, 'invariant', [p['asset'] for p in here] or [p['asset'] for p in plays],
                                        d['asset'], 0)
            out[f'pair B {cls}'] += 1
            named[f'pair B {cls}'].append(f"{m['mix']['name']} {d['start_seconds']:.0f}s -> {d['asset']} {why}")
        for w in lm['score']['wrong_confident']:
            named['ladder wrong'].append(f"{m['mix']['name']} -> {w.get('asset', w)}")
    out['pair wrong (ladder wrong + B not right)'] = out['ladder wrong'] + sum(
        v for k, v in out.items() if k.startswith('pair B '))
    return dict(name=name, counts=dict(out), named=dict(named))


def robust_key(q):
    return (q['condition'], round(q['speed'], 4), q['number'])


def robust(name, inv_path, lad_path, rel):
    inv = load(inv_path)
    lad = load(lad_path)
    same_seed(inv, lad, lad_path)
    lq = unique(lad['queries'], robust_key, lad_path)
    same_keys(unique(inv['queries'], robust_key, inv_path), lq, lad_path)
    for q in inv['queries']:
        for f in q.get('verified', []):
            if f['hits'] >= H and f.get('ladder_count') is None:
                sys.exit(f'{inv_path}: {robust_key(q)} has a detection of {f["hits"]} hits without its ladder count')
    out = collections.Counter()
    named = collections.defaultdict(list)
    for q in inv['queries']:
        lqq = lq[robust_key(q)]
        if (lqq['asset'], lqq['held_out']) != (q['asset'], q['held_out']):
            sys.exit(f'{lad_path}: {robust_key(q)} is of another file or held out in one report only')
        found = q.get('verified', [])
        if not q['held_out']:
            out['indexed'] += 1
            b_ok = any(f['role'] in ('own', 'same-title') and clause_b(f, f.get('ladder_count')) for f in found)
            out['ladder right'] += lqq['confident']
            out['invariant right'] += q['confident']
            out['pair right'] += lqq['confident'] or b_ok
            out['B only'] += b_ok and not lqq['confident'] and not q['confident']
        out['ladder wrong confident'] += lqq['wrong_confident']
        out['invariant wrong confident'] += q['wrong_confident']
        for f in found:
            if f['role'] == 'other' and clause_b(f, f.get('ladder_count')):
                cls, why = classes.classify(rel, 'invariant', [q['asset']], f['asset'], 0)
                out[f'pair B {cls}'] += 1
                named[f'pair B {cls}'].append(f"{q['condition']} {q['number']} -> {f['asset']} {why}")
    return dict(name=name, counts=dict(out), named=dict(named))


def band(speed, reach):
    """UnmixDB's speeds as 0504 reports them: the range 0.80-1.30 the
    invariant engine fitted (`--invariant-speeds 0.80..1.30`) counted
    directly, not by distance from 1. Each end counts inside its band
    (1.08 - 1 exceeds 0.08 in floating point)."""
    if speed == 1:
        return '1 native'
    if 1 - reach - 1e-9 <= speed <= 1 + reach + 1e-9:
        return '2 within 8%, not native'
    if 0.80 - 1e-9 <= speed <= 1.30 + 1e-9:
        return '3 past 8%, within 0.80-1.30'
    return '4 outside 0.80-1.30'


def unmix(truth_path, ladder_path, inv_path):
    import unmixdb_tables as tables
    truth = tables.load_truth(truth_path if os.path.isabs(truth_path) else os.path.join(ROOT, truth_path))
    lad = load(ladder_path)
    inv = load(inv_path)

    def plays_by_key(report, where):
        plays = tables.plays_of(report, truth)['plays']
        order = [(m['mix']['name'], i) for m in report['mixes'] for i in range(1, len(m['score']['plays']) + 1)]
        if len(order) != len(plays):
            sys.exit(f'{where}: {len(plays)} plays scored for {len(order)} in the report')
        keyed = {}
        for k, p in zip(order, plays):
            if k in keyed:
                sys.exit(f'{where}: {k} twice')
            keyed[k] = p
        return keyed

    lad_plays = plays_by_key(lad, ladder_path)
    inv_plays = plays_by_key(inv, inv_path)
    same_keys(inv_plays, lad_plays, ladder_path)
    every_mix = {name for name, _ in truth}
    for path, report in ((ladder_path, lad), (inv_path, inv)):
        if {m['mix']['name'] for m in report['mixes']} != every_mix:
            sys.exit(f"{path}: {len(report['mixes'])} mixes, not the truth's {len(every_mix)}")
    inv_mixes = unique(inv['mixes'], lambda m: m['mix']['name'], inv_path)
    b_by_mix = {}
    wrong_b = []
    for name, mix in inv_mixes.items():
        pairs = paired(mix['detections'], mix.get('ladder_counts'), f'{inv_path}, {name}')
        b = [d for d, c in pairs if clause_b(d, c)]
        b_by_mix[name] = b
        for d in b:
            if not any(p['asset'] == d['asset'] and overlaps(p, d) for p in mix['mix']['plays']):
                wrong_b.append((name, d['asset'], d['hits']))
    rows = collections.defaultdict(collections.Counter)
    for (name, position), ip in inv_plays.items():
        lp = lad_plays[(name, position)]
        if ip['asset'] != lp['asset']:
            sys.exit(f'{name} play {position}: {ip["asset"]} against {lp["asset"]}')
        if not ip['whole']:
            continue
        mix_play = inv_mixes[name]['score']['plays'][position - 1]['truth']
        if mix_play['asset'] != ip['asset']:
            sys.exit(f'{name} play {position}: the truth names another file')
        b_ok = any(d['asset'] == ip['asset'] and overlaps(d, mix_play) for d in b_by_mix[name])
        lad_ok = lp['level'] == 'confident'
        inv_ok = ip['level'] == 'confident'
        for key in (band(ip['speed'], tables.LADDER_REACH), f"effect {ip['effect']}", 'all'):
            r = rows[key]
            r['plays'] += 1
            r['ladder'] += lad_ok
            r['invariant'] += inv_ok
            r['pair'] += lad_ok or b_ok
            r['ladder possible'] += lp['level'] == 'possible'
            r['ladder possible, pair finds'] += lp['level'] == 'possible' and b_ok
            r['invariant only, pair misses'] += inv_ok and not (lad_ok or b_ok)
    lines = ['| plays by | plays | ladder | invariant | pair | ladder possible | of those, pair | '
             'invariant only, pair misses |']
    for key in sorted(rows):
        r = rows[key]
        lines.append(f"| {key} | {r['plays']} | {r['ladder']} | {r['invariant']} | {r['pair']} | "
                     f"{r['ladder possible']} | {r['ladder possible, pair finds']} | {r['invariant only, pair misses']} |")
    wrong = tables.plays_of(lad, truth)['wrong'], tables.plays_of(inv, truth)['wrong']
    lines.append(f'wrong entries: ladder {len(wrong[0])} invariant {len(wrong[1])} clause B {len(wrong_b)} {wrong_b[:5]}')
    lines.append(f'mixes {len(inv_mixes)}')
    return '\n'.join(lines)


def main(argv):
    kind = argv[0]
    if kind == 'unmix':
        print(unmix(*argv[1:4]))
        return
    name, inv_path, lad_path = argv[1:4]
    rel = classes.Relations.under(ROOT)
    result = dict(sweep=sweep, mixes=mixes, robust=robust)[kind](name, inv_path, lad_path, rel)
    print(json.dumps(result, indent=1))


if __name__ == '__main__':
    main(sys.argv[1:])
