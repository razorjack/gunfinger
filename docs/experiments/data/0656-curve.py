#!/usr/bin/env python3
"""Experiment 0656 (session 123, seen data, no bar): answers against related versions named over a range of
hits rules "H hits in at least 3 windows", for the base (query-dense+quota-40) and pooled-3, from saved reports and chains.
Shared panels' development halves (played file left out): base session 98's run, pooled-3 session 121's (both rule 100,95).
robust 2214 at 262 tracks: session 121's rule-100 runs (base, pooled-3) and session 123's union run of the pair (best hits and
windows do not depend on the rule). Session 121's NAS panel at 7,688 files: chains of both systems (every chained detection).
Standard library; run from the main checkout."""
import json
from collections import Counter, defaultdict
W = 'work'
TS = sorted(set(list(range(60, 161, 5)) + [128, 170, 180, 200]))
V = 'reports/engine-invariant/variant-query-dense+quota-40'
SH = {'base': f'{W}/s98/p-quota-40/{V}/library-other', 'pooled-3': f'{W}/s121/wshared/{V}/front-end-pooled-3/library-other'}
RB = {'base': f'{W}/s121/w262-100/{V}/robust-seed-2214.json',
      'pooled-3': f'{W}/s121/w262-100/{V}/front-end-pooled-3/robust-seed-2214.json',
      'pair': f'{W}/s123/w262/reports/engine-invariant/variant-refined+query-dense+quota-40/front-end-pooled-3/robust-seed-2214.json'}
P = f'{W}/s121/panel'
PR = {'base': f'{P}/{V}/library-nas-dnb-peaks/collection-files-7688-4df547f63589/panel-s121-panel-seed-2216.json',
      'pooled-3': f'{P}/{V}/front-end-pooled-3/library-nas-dnb-peaks/collection-files-7688-4df547f63589/panel-s121-panel-seed-2216.json'}
PC = {'base': f'{P}/chains/base.jsonl', 'pooled-3': f'{P}/chains/cand.jsonl'}

def ok(h, w, t):
    return h >= t and w >= 3

_SHARED = {}

def shared_results(who, name):
    if (who, name) not in _SHARED:
        _SHARED[(who, name)] = json.load(open(f'{SH[who]}/{name}.json'))['results']
    return _SHARED[(who, name)]

def shared(who, t):
    n = other = 0
    for name in ['shared-material-seed-2026-development', 'shared-material-2-seed-2026-development']:
        for q in shared_results(who, name):
            if q['index'] != 'played left out':
                continue
            n += any(d['role'] == 'related' and ok(d['hits'], d['windows'], t) for d in q['detections'])
            other += any(d['role'] == 'other' and ok(d['hits'], d['windows'], t) for d in q['detections'])
    return n, other

def robust_rows(who):
    r = json.load(open(RB[who]))
    return [q for q in r['queries'] if not q['held_out']]

def robust(rows, t, cond=None):
    return sum(1 for q in rows if (cond is None or q['condition'] == cond) and ok(q['best_hits'], q['best_windows'], t))

def robust_wrong_bound(rows, t):
    return sum(1 for q in rows if q['strongest_wrong_hits'] >= t)

def panel(who):
    rep = json.load(open(PR[who]))
    ch = {}
    for line in open(PC[who]):
        j = json.loads(line)
        ch[j['label']] = j['detections']
    rows = []
    for q in rep['queries']:
        dets = ch.get(q['render'])
        assert dets is not None, q['render']
        rows.append((q['arm'], q['asset'], q['condition'], dets))
    return rows

def panel_at(rows, t):
    present = Counter(); absent = set(); rel = set(); rel_other_q = 0
    for arm, asset, cond, dets in rows:
        good = [d for d in dets if ok(d['hits'], d['windows'], t)]
        if arm == 'present':
            if any(d['asset'] == asset for d in good):
                present[cond] += 1
            for d in good:
                if d['asset'] != asset:
                    absent.add(('present', asset, d['asset']))
        elif arm == 'absent':
            for d in good:
                absent.add(('absent', asset, d['asset']))
        else:
            for d in good:
                if d['asset'] != asset:
                    rel.add((asset, d['asset']))
    return present, absent, rel

def main():
    rob = {w: robust_rows(w) for w in RB}
    pan = {w: panel(w) for w in PR}
    conds = sorted({q['condition'] for q in rob['base']})
    print('== Shared panels (development halves, played file left out; 419 queries): queries naming a related version / an other file')
    print('== robust 2214 (262 tracks; indexed queries, right at H in 3 windows); wrong: queries whose strongest wrong detection reaches H (windows unknown, an upper bound)')
    print('H | shared related base, pooled-3 | shared other base, pooled-3 | robust base, pooled-3, pair | high-pass base, pooled-3, pair | robust wrong bound base, pooled-3, pair')
    for t in TS:
        sb, sc = shared('base', t), shared('pooled-3', t)
        hp = [robust(rob[w], t, 'high-pass-1khz') for w in ('base', 'pooled-3', 'pair')]
        print(f"{t} | {sb[0]}, {sc[0]} | {sb[1]}, {sc[1]} | {robust(rob['base'], t)}, {robust(rob['pooled-3'], t)}, {robust(rob['pair'], t)} | "
              f"{hp[0]}, {hp[1]}, {hp[2]} | {robust_wrong_bound(rob['base'], t)}, {robust_wrong_bound(rob['pooled-3'], t)}, {robust_wrong_bound(rob['pair'], t)}")
    print('robust conditions:', ', '.join(f"{c} ({sum(1 for q in rob['base'] if q['condition'] == c)})" for c in conds))
    print()
    print('== NAS panel at 7,688 files (chains): present right by condition; absent and relatives arms: distinct recording-file pairs named (present arm: pairs of another file)')
    pconds = sorted({c for a, _, c, _ in pan['base'] if a == 'present'})
    print('H | present base, pooled-3 | high-pass base, pooled-3 | absent-arm pairs base, pooled-3 | present-arm other-file pairs base, pooled-3 | relatives-arm pairs base, pooled-3')
    keep = {}
    for t in TS:
        out = {w: panel_at(pan[w], t) for w in pan}
        keep[t] = out
        pb, pc = out['base'][0], out['pooled-3'][0]
        ab = {p for p in out['base'][1] if p[0] == 'absent'}; ac = {p for p in out['pooled-3'][1] if p[0] == 'absent'}
        ob = {p for p in out['base'][1] if p[0] == 'present'}; oc = {p for p in out['pooled-3'][1] if p[0] == 'present'}
        print(f"{t} | {sum(pb.values())}, {sum(pc.values())} | {pb['high-pass-1khz']}, {pc['high-pass-1khz']} | {len(ab)}, {len(ac)} | {len(ob)}, {len(oc)} | {len(out['base'][2])}, {len(out['pooled-3'][2])}")
    print('present by condition at the base H 100 and pooled-3 at H 100, 110, 120:')
    for c in pconds:
        print(f"  {c}: base {keep[100]['base'][0][c]}; pooled-3 {keep[100]['pooled-3'][0][c]}, {keep[110]['pooled-3'][0][c]}, {keep[120]['pooled-3'][0][c]}")
    for tb, tc in [(100, 110), (100, 115), (100, 120), (128, 140)]:
        b, c = keep[tb]['base'], keep[tc]['pooled-3']
        for arm in ('absent', 'present'):
            bb = {p for p in b[1] if p[0] == arm}; cc = {p for p in c[1] if p[0] == arm}
            print(f"base at {tb} against pooled-3 at {tc}: {arm}-arm pairs of another file added {len(cc - bb)}, dropped {len(bb - cc)}")
        print(f"base at {tb} against pooled-3 at {tc}: relatives-arm pairs added {len(c[2] - b[2])}, dropped {len(b[2] - c[2])}; present right {sum(b[0].values())}, {sum(c[0].values())}; high-pass {b[0]['high-pass-1khz']}, {c[0]['high-pass-1khz']}")
    print()
    print('== Equal cost: for the base at H, pooled-3 (and the pair) at the lowest integer H naming no more related versions on the shared panels; the NAS panel at the same two rules')
    print('base H, related, robust, high-pass | pooled-3 H, related, robust, high-pass | pair robust, high-pass | NAS present base, pooled-3 | NAS high-pass base, pooled-3')
    rel_c = {t: shared('pooled-3', t)[0] for t in range(60, 301)}
    for tb in range(80, 161, 5):
        rb = shared('base', tb)[0]
        tc = min(t for t in rel_c if rel_c[t] <= rb)
        nb, nc = panel_at(pan['base'], tb)[0], panel_at(pan['pooled-3'], tc)[0]
        r = [robust(rob[w], t) for w, t in (('base', tb), ('pooled-3', tc), ('pair', tc))]
        h = [robust(rob[w], t, 'high-pass-1khz') for w, t in (('base', tb), ('pooled-3', tc), ('pair', tc))]
        print(f"{tb}, {rb}, {r[0]}, {h[0]} | {tc}, {rel_c[tc]}, {r[1]} ({r[1] - r[0]:+d}), {h[1]} ({h[1] - h[0]:+d}) | {r[2]} ({r[2] - r[0]:+d}), {h[2]} ({h[2] - h[0]:+d}) | "
              f"{sum(nb.values())}, {sum(nc.values())} ({sum(nc.values()) - sum(nb.values()):+d}) | {nb['high-pass-1khz']}, {nc['high-pass-1khz']} ({nc['high-pass-1khz'] - nb['high-pass-1khz']:+d})")

main()
