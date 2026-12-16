#!/usr/bin/env python3
"""Session 121, P6 analysis (0635), no bar: the base (session 98's run,
work/s98/p-quota-40) and pooled-3 (work/s121/wshared) on the shared panels'
development halves under rule 100,95, by query: with the played file left
out, a related version confident at 100 hits in 3 windows; with
everything indexed, the played file at 100 hits in 3 windows. Prints the
counts and every query whose answer differs. Standard library; reads
reports only."""
import json, collections
B = 'work/s98/p-quota-40/reports/engine-invariant/variant-query-dense+quota-40/library-other'
C = 'work/s121/wshared/reports/engine-invariant/variant-query-dense+quota-40/front-end-pooled-3/library-other'
for name in ['shared-material-seed-2026-development', 'shared-material-2-seed-2026-development']:
    out = {}
    for who, R in (('base', B), ('cand', C)):
        s = json.load(open(f'{R}/{name}.json'))
        left = [q for q in s['results'] if q['index'] == 'played left out']
        named = {q['query'] for q in left
                 if any(d['role'] == 'related' and d['level'] == 'confident' and d['hits'] >= 100 and d['windows'] >= 3
                        for d in q['detections'])}
        every = [q for q in s['results'] if q['index'] == 'everything']
        played = sum(1 for q in every if any(d['role'] == 'played' and d['hits'] >= 100 and d['windows'] >= 3
                                             for d in q['detections']))
        out[who] = named
        print(f'{name} {who}: related, played left out {len(named)} of {len(left)}; played, everything {played} of {len(every)}')
    for q in sorted(out['base'] ^ out['cand']):
        print(f'    {q}: {"base only" if q in out["base"] else "pooled-3 only"}')
