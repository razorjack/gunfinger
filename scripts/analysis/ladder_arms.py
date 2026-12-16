#!/usr/bin/env python3
"""The ladder beside the invariant systems on every arm of a registered
panel (brief 119, D15; registered in 0617; a measurement, no bar).

`ladder_arms.py PANEL LADDER OUT --present-ladder REPORT --system SPEC...`

LADDER is the ladder's default matcher on the whole panel (renders made
again from the same recipes, so joined by excerpt, condition and
speed; one speed per condition). Its present arm must equal REPORT (0613's ladder run on the
present arm) query by query, detections and their hits, apart from
timing; a difference is reported, not fatal. Each SPEC is
`NAME=REPORT,CHAINS[,LINES]:RULE[+pool]` as for `composed.py`.

Per system and arm: queries naming a group (c) file, queries naming a
group (d) file, and distinct recording-file pairs of each group, group
(d) split by session 86's measured pairs alone. The ladder's 60 hits
are never a record here; for each system's group (d) pairs a column
counts those the ladder holds at 60 hits or more on the same query, as
information. The query-file pairs on the absent and relatives arms
that C names and the ladder does not, and the reverse, are listed by
recording-file pair with their conditions.
"""

import argparse
import hashlib
import json
import os
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import composed as cp  # noqa: E402
import nas_panel as npn  # noqa: E402
import query_ledger as ql  # noqa: E402

SUPPORT = 60
ARMS = ('present', 'absent', 'relatives')


def key(q):
    # One speed per condition in these panels (checked against the plan).
    return (q['number'], q['condition'])


def ladder_queries(report, panel, digest):
    if report.get('panel_sha256') != digest or report['panel'] != panel['name']:
        sys.exit('the ladder report is not of this panel file')
    if report.get('engine') != 'ladder' or not report['rule'].startswith('confident: 240 hits in 3 windows'):
        sys.exit('not the ladder\'s default matcher')
    if report.get('configuration') != 'default' or report.get('rungs') is not None:
        sys.exit('not the ladder\'s default matcher and rungs')
    expected = [(e['number'], c, v) for e in panel['excerpts']
                for c, v in npn.query_plan(panel['conditions'], panel['speeds_percent'])]
    if len({(c, v) for _, c, v in expected}) != len({c for _, c, _ in expected}):
        sys.exit('a condition with two speeds')
    if [(q['number'], q['condition'], q['speed_percent']) for q in report['queries']] != expected:
        sys.exit('the ladder report does not hold the panel\'s queries in order')
    return {key(q): q for q in report['queries']}


def identity(full, present):
    """Queries of the present-arm report whose detections differ."""
    differ = []
    for q in present['queries']:
        f = full.get(key(q))
        strip = lambda x: [(d['asset'], d['hits'], d['windows'], d['confident']) for d in x['detections']]  # noqa: E731
        if f is None or strip(f) != strip(q):
            differ.append(f'{q["number"]} {q["condition"]}')
    return {'present queries compared': len(present['queries']), 'different': differ}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('panel')
    ap.add_argument('ladder')
    ap.add_argument('out')
    ap.add_argument('--present-ladder', required=True)
    ap.add_argument('--system', action='append', required=True)
    args = ap.parse_args(argv)
    panel = ql.read_json(args.panel)
    with open(args.panel, 'rb') as f:
        digest = hashlib.sha256(f.read()).hexdigest()
    lq = ladder_queries(ql.read_json(args.ladder), panel, digest)
    out = {'identity': identity(lq, ql.read_json(args.present_ladder))}
    witness = {}
    named = {'L': {}}
    for k, q in lq.items():
        named['L'][k] = {d['asset']: 'ladder' for d in q['detections'] if d['confident']}
        for d in q['detections']:
            witness[(k, d['asset'])] = max(witness.get((k, d['asset']), 0), d['hits'])
    for spec in args.system:
        s = cp.read_system(spec)
        queries, quota, _ = cp.panel_queries(s, panel, digest)
        named[s['name']] = {key(q): cp.files_of(q, quota, s['pool']) for q in queries}
        if set(named[s['name']]) != set(lq):
            sys.exit(f'{s["name"]} searched other queries than the ladder')
    of, titles, documented = cp.labels()
    shared = cp.shared_passages(of)
    pairs = defaultdict(dict)
    for name, by in named.items():
        for k, files in by.items():
            e = panel['excerpts'][k[0]]
            blend = cp.is_blend(k[1])
            for a in files:
                g = npn.group_of(a, e, blend, of, titles, documented)[0]
                if g not in ('c', 'd'):
                    continue
                found = ql.cluster_of(of, a)
                rec = ((e['cluster'], found) in shared
                       or (blend and (e['partner']['cluster'], found) in shared))
                pairs[name][(k, a)] = {'arm': e['arm'], 'group': g, 'recorded': rec,
                                       'played': e['asset'], 'asset': a, 'condition': k[1],
                                       'ladder hits': witness.get((k, a), 0)}
    table = {}
    for name in named:
        rows = {}
        for arm in ARMS:
            ws = [w for w in pairs[name].values() if w['arm'] == arm]
            rf = lambda f: len({(w['played'], w['asset']) for w in ws if f(w)})  # noqa: E731
            rows[arm] = {
                'queries with (c)': len({k for (k, _), w in pairs[name].items() if w['arm'] == arm and w['group'] == 'c'}),
                'queries with (d)': len({k for (k, _), w in pairs[name].items() if w['arm'] == arm and w['group'] == 'd'}),
                'recording-file pairs (c)': rf(lambda w: w['group'] == 'c'),
                'recording-file pairs (d), recorded by session 86': rf(lambda w: w['group'] == 'd' and w['recorded']),
                'recording-file pairs (d), no record': rf(lambda w: w['group'] == 'd' and not w['recorded']),
                'of the (d) pairs, the ladder at 60 hits or more on the same query':
                    rf(lambda w: w['group'] == 'd' and w['ladder hits'] >= SUPPORT),
            }
        table[name] = rows
    out['table'] = table
    lists = {}
    if 'C' in named:
        for a, b in (('C', 'L'), ('L', 'C')):
            g = defaultdict(list)
            for (k, asset), w in pairs[a].items():
                if w['arm'] in ('absent', 'relatives') and (k, asset) not in pairs[b]:
                    g[(w['arm'], w['group'], w['recorded'], w['played'], asset)].append(w['condition'])
            lists[f'{a} not {b}'] = [{'arm': x[0], 'group': x[1], 'recorded': x[2], 'played': x[3], 'asset': x[4],
                                      'conditions': sorted(v)} for x, v in sorted(g.items())]
    out['lists'] = lists
    with open(args.out, 'w') as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
        f.write('\n')
    print('identity', out['identity']['present queries compared'], 'different', len(out['identity']['different']))
    for name, rows in table.items():
        for arm, r in rows.items():
            print(f'{name:3} {arm:10}', ' '.join(str(v) for v in r.values()))
    for k, ws in lists.items():
        print(k, len(ws))
        for w in ws:
            print('  ', w['arm'], w['group'], 'rec' if w['recorded'] else 'NOREC', os.path.basename(w['played']), '->',
                  os.path.basename(w['asset']), w['conditions'])


if __name__ == '__main__':
    main()
