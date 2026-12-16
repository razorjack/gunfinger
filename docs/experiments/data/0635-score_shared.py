#!/usr/bin/env python3
"""Session 121, P6 (0630; adapted from session 104's score_shared.py): queries of the shared panels'
development halves naming a related version confidently (100 hits in 3
windows) with the played file left out, from the candidate's reports;
the harness's 'played left out' rows. Standard library; reads reports."""
import json, sys
H = 100
R = 'work/s121/wshared/reports/engine-invariant/variant-query-dense+quota-40/front-end-pooled-3/library-other'
total = 0
for name in ['shared-material-seed-2026-development', 'shared-material-2-seed-2026-development']:
    s = json.load(open(f'{R}/{name}.json'))
    qs = [q for q in s['results'] if q['index'] == 'played left out']
    n = sum(1 for q in qs if any(d['role'] == 'related' and d['level'] == 'confident' and d['hits'] >= H and d['windows'] >= 3 for d in q['detections']))
    played = sum(1 for q in s['results'] if q['index'] == 'everything' and any(d['role'] == 'played' and d['level'] == 'confident' for d in q['detections']))
    print(f'{name}: played left out {len(qs)} queries, related confident {n}; everything indexed: played confident {played}')
    total += n
print(f'P6 related, panels 1 + 2: {total} (at most 92): {"holds" if total <= 92 else "fails"}')
