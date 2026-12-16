#!/usr/bin/env python3
"""Session 121: the registered bars P1-P5 at 262 tracks (0630) from the
saved reports of work/s121/w262, under each rule the runs were made with
(the union "A58 or T3-44", primary, and rule 100,95), from the harness's
own levels. Session 96's classes (work/s96/classes.py, unchanged; it reads
docs/pair-verdicts.txt and the duplicate clusters as they are now) with the
ladder's 262-track sweeps as witness; same titles count as right.
Standard library; reads reports only.  score262.py FRONT-END (reports in work/s121/w262-union and -100; the
ladder's witness sweeps in the union's)"""
import json, os, statistics, sys
sys.path.insert(0, '/home/razorjack/Projects/opensource/gunfinger/work/s96')
import classes

FE = sys.argv[1]
LADDER = 'work/s121/w262-union/reports'
SWEEPS = ['sweep-seed-2212', 'sweep-seed-2212-half-bin', 'sweep-seed-2213', 'sweep-seed-2213-half-bin']
RULES = {'union': 'a58-or-t3-44', '100': '100,95'}


def right(d):
    return d.get('correct') or d.get('same_title')


def check(report, rule, who, name):
    """Refuses a report made under another rule, quota or front end: the
    run's record (`rule`, `profile`, `made`, `invariant`) must name the
    rule, quota 40, and pooled-3 for the candidate only."""
    record = {k: report.get(k) for k in ('rule', 'profile', 'design', 'made', 'invariant')}
    text = json.dumps(record)
    ok_rule = ('T3-44' in text and 'A58' in text) if rule == 'union' else ('confident: 100 hits in 3 windows' in text)
    ok_quota = 'quota=40/s' in text
    ok_front = ('upper=pooled-3' in text) == (who == 'cand')
    if not (ok_rule and ok_quota and ok_front):
        sys.exit(f'{who} {name} under rule {rule}: not made as registered: {text[:400]}')


def sweep_right(path, rule, who):
    check(classes.load(path), rule, who, os.path.basename(path))
    qs = classes.sweep_queries(path)
    return {k for k, q in qs.items() if not q['held_out'] and any(right(d) and d['confident'] for d in q['detections'])}


def sweep_bad(rel, path, ladder):
    run = classes.sweep_run(rel, 'invariant', path, ladder)
    held = sum(1 for it in run.items if it['held_out'] and any(d['confident'] for d in it['rights'] + it['others']))
    wrong = [(it['query'], d['asset'], d['hits'], d['windows'], d['cls'], d['why']) for it in run.items
             if not it['held_out'] for d in it['others'] if d['confident']]
    return held, wrong


def robust(path, rule, who):
    r = classes.load(path)
    check(r, rule, who, 'robust')
    key = lambda q: (q['condition'], q['asset'], q['number'], round(q['speed'], 4))
    rights = {key(q) for q in r['queries'] if not q['held_out'] and q['confident']}
    by_condition = {}
    for q in r['queries']:
        if not q['held_out'] and q['confident']:
            by_condition[q['condition']] = by_condition.get(q['condition'], 0) + 1
    wrong = sum(q['wrong_confident'] for q in r['queries'] if not q['held_out'])
    wrong_queries = [key(q) for q in r['queries'] if not q['held_out'] and q['wrong_confident']]
    # A held-out query's same-title credit is a confident detection too.
    held = sum(1 for q in r['queries']
               if q['held_out'] and (q['confident'] or q['wrong_confident'] or q.get('same_title')))
    indexed = sum(1 for q in r['queries'] if not q['held_out'])
    return rights, by_condition, wrong, held, indexed, wrong_queries


def mixes(path, rule, who):
    m = classes.load(path)
    check(m, rule, who, 'mixes')
    rights = {(i, j) for i, mm in enumerate(m['mixes']) for j, p in enumerate(mm['score']['plays'])
              if not p['truth']['held_out'] and p['level'] == 'confident'}
    plays = sum(1 for mm in m['mixes'] for p in mm['score']['plays'] if not p['truth']['held_out'])
    wrong = [w for mm in m['mixes'] for w in mm['score']['wrong_confident']]
    held = sum(1 for mm in m['mixes'] for p in mm['score']['plays'] if p['truth']['held_out'] and p['level'] == 'confident')
    return rights, plays, wrong, held


rel = classes.Relations()
for rule, given in RULES.items():
    got = {}
    V = f'work/s121/w262-{rule}/reports/engine-invariant/variant-query-dense+quota-40'
    DIRS = {'base': V, 'cand': f'{V}/front-end-{FE}'}
    for who, d in DIRS.items():
        got[who] = dict(dir=d, sweeps={n: sweep_right(f'{d}/{n}.json', rule, who) for n in SWEEPS},
                        robust=robust(f'{d}/robust-seed-2214.json', rule, who),
                        mixes=mixes(f'{d}/mixes-seed-2215.json', rule, who))
    b, c = got['base'], got['cand']
    print(f'\n== rule {given}')
    lost = 0
    for n in SWEEPS:
        lost += len(b['sweeps'][n] - c['sweeps'][n])
        print(f'{n}: base {len(b["sweeps"][n])} cand {len(c["sweeps"][n])} lost {len(b["sweeps"][n] - c["sweeps"][n])} gained {len(c["sweeps"][n] - b["sweeps"][n])}')
    sb = sum(len(v) for v in b['sweeps'].values()); sc = sum(len(v) for v in c['sweeps'].values())
    rlost = len(b['robust'][0] - c['robust'][0]); mlost = len(b['mixes'][0] - c['mixes'][0])
    lost += rlost + mlost
    print(f'robust-2214 (of {b["robust"][4]} indexed): base {len(b["robust"][0])} cand {len(c["robust"][0])} lost {rlost} gained {len(c["robust"][0] - b["robust"][0])}')
    conds = sorted(set(b['robust'][1]) | set(c['robust'][1]))
    print('  by condition (cand - base): ' + ', '.join(f"{k} {c['robust'][1].get(k, 0) - b['robust'][1].get(k, 0):+d}" for k in conds if c['robust'][1].get(k, 0) != b['robust'][1].get(k, 0)))
    print(f'mixes-2215 (of {b["mixes"][1]} indexed plays): base {len(b["mixes"][0])} cand {len(c["mixes"][0])} lost {mlost} gained {len(c["mixes"][0] - b["mixes"][0])}')
    d1 = len(c['robust'][0]) - len(b['robust'][0]); d2 = len(c['mixes'][0]) - len(b['mixes'][0])
    print(f'P1 robust {d1:+d} (at least +15): {"holds" if d1 >= 15 else "fails"}')
    print(f'P2 mix plays {d2:+d} (at least -2): {"holds" if d2 >= -2 else "fails"}')
    print(f'P3 sweeps {sc - sb:+d} (at least 0): {"holds" if sc >= sb else "fails"}')
    print(f'P4 lost {lost} (at most 15): {"holds" if lost <= 15 else "fails"}')
    for who in DIRS:
        held = 0; listed = []
        for n in SWEEPS:
            hh, ww = sweep_bad(rel, f'{got[who]["dir"]}/{n}.json', f'{LADDER}/{n}.json')
            held += hh; listed += ww
        iii = [w for w in listed if w[4] == 'iii']
        g = got[who]
        print(f'P5 {who}: robust wrong {g["robust"][2]}, held-out {g["robust"][3]}; mixes wrong {len(g["mixes"][2])}, held-out {g["mixes"][3]}; '
              f'sweeps held-out confident {held}, other confident {len(listed)} (class iii {len(iii)})')
        for w in listed:
            print('   ', w)
        for w in g['mixes'][2]:
            print('    mix wrong:', w)
        for w in g['robust'][5]:
            print('    robust wrong (query):', w)
