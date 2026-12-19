#!/usr/bin/env python3
"""Session 141, step 3: 0705's saved detections of UnmixDB's open half
(1,212 mixes, sets 044, 222 and 281) rescored by effect at the operating
points of 0741, as threshold transfer (docs/brief-141.md; experiment
0853).

0741 matched the engines at an equal count of related versions named on
the shared panels: (i) the ladder at 131 hits in 3 windows against R at
its rule (A40 or T3-36, raw hits A80 or T3-72), (ii) the ladder at 240
against R at k +21 (A101 or T3-93). UnmixDB's catalogue has almost no
related versions, so the equal cost cannot be measured here: these are
thresholds carried over, not a comparison at equal risk. R minus the
ladder in points has a 95% interval from 10,000 resamplings of the
recordings (seed 2410).

A play is found when a passing detection of its file overlaps it (every
file its own cluster); a wrong entry is a passing detection that overlaps
no play of its file. Plays are split as `unmixdb_r.py` splits them
(clipped, silent, audible). The ladder's detections are its report's
(every level); R's are quota 40's chains (`window_rule.mix_queries`), the
rule applied by `equal_cost.r_passes`. At the engines' own rules the
counts must equal 0705's (the ladder 2,368, R 2,795 audible whole plays),
or the script stops.

    unmixdb_transfer.py TRUTH OUT --ladder REPORT --report Q40REPORT --chains CHAINS --silent SILENT
"""

import argparse
import json
import os
import sys
from collections import Counter, defaultdict

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import composed as cp  # noqa: E402
import equal_cost as ec  # noqa: E402
import rule_candidates as rc  # noqa: E402
import unmixdb_r as ur  # noqa: E402
import unmixdb_tables as ut  # noqa: E402
import window_rule as wr  # noqa: E402

SYSTEMS = {'ladder 240': ('L', 240), 'ladder 131': ('L', 131),
           'R rule': ('R', ec.raised(0)), 'R k+21': ('R', ec.raised(21))}
POINTS = {'(i) ladder 131 / R rule': ('ladder 131', 'R rule'),
          '(ii) ladder 240 / R k+21': ('ladder 240', 'R k+21'),
          'own rules: ladder 240 / R rule': ('ladder 240', 'R rule')}
EXPECTED = {'ladder 240': 2368, 'R rule': 2795}
BOOT = 10000
BOOT_SEED = 2410


def ladder_found(report, h):
    found, wrong = {}, []
    for m in report['mixes']:
        name = m['mix']['name']
        truths = [p['truth'] for p in m['score']['plays']]
        passing = [d for d in m['detections'] if ec.ladder_passes(h, d)]
        for position, t in enumerate(truths, 1):
            found[(name, position)] = any(d['asset'] == t['asset'] and rc.overlaps(d, t) for d in passing)
        wrong += [(name, d['asset']) for d in passing
                  if not any(d['asset'] == t['asset'] and rc.overlaps(d, t) for t in truths)]
    return found, wrong


def r_found(report, chains, rule):
    found, wrong = {}, []
    for q in wr.mix_queries(report, chains, rc.Clusters([]), pairs=[]):
        passes = [d for d in q['dets'] if ec.r_passes(rule, {'lines': d['lines']})]
        if rule == ec.raised(0):
            same = [d for d in q['dets'] if cp.confident('A40T36', d['lines'], 40)]
            if len(same) != len(passes):
                sys.exit(f'{q["mix"]}: R at its rule differs from A40 or T3-36')
        if q['position'] is None:
            wrong += [(q['mix'], d['asset']) for d in passes]
        else:
            found[(q['mix'], q['position'])] = bool(passes)
    return found, wrong


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('truth')
    ap.add_argument('out')
    ap.add_argument('--ladder', required=True)
    ap.add_argument('--report', required=True)
    ap.add_argument('--chains', required=True)
    ap.add_argument('--silent', required=True)
    args = ap.parse_args(argv)
    truth = ut.load_truth(args.truth)
    if any(f['set'] in ur.KEPT_SETS for f in truth.values()):
        sys.exit('the truth names a mix of the kept half')
    lreport, qreport = ur.ql_read(args.ladder), ur.ql_read(args.report)
    chains = wr.chains(args.chains)
    silent = {tuple(x) for x in json.load(open(args.silent))}
    found, wrong = {}, {}
    for name, (engine, rule) in SYSTEMS.items():
        if engine == 'L':
            found[name], wrong[name] = ladder_found(lreport, rule)
        else:
            found[name], wrong[name] = r_found(qreport, chains, rule)
        if set(found[name]) != set(truth):
            sys.exit(f'{name}: not exactly the truth\'s plays')
    audible = [k for k, f in sorted(truth.items())
               if f['whole'] and (k[0], k[1] - 1) not in silent]
    for name, n in EXPECTED.items():
        got = sum(found[name][k] for k in audible)
        if got != n:
            sys.exit(f'{name}: {got} audible plays found, 0705 has {n}')
    by_effect = defaultdict(Counter)
    for k in audible:
        for group in (truth[k]['effect'], 'all'):
            c = by_effect[group]
            c['plays'] += 1
            for name in SYSTEMS:
                c[name] += found[name][k]
            for point, (a, b) in POINTS.items():
                c[f'{point}: only {a}'] += found[a][k] and not found[b][k]
                c[f'{point}: only {b}'] += found[b][k] and not found[a][k]
    diffs = {}
    for point, (a, b) in POINTS.items():
        for group in ('all', 'none', 'bass', 'compressor', 'distortion'):
            keys = [k for k in audible if group == 'all' or truth[k]['effect'] == group]
            diffs[f'{point} | {group}'] = ec.boot_diff(
                [found[a][k] for k in keys], [found[b][k] for k in keys],
                [truth[k]['asset'] for k in keys], seed=BOOT_SEED, n=BOOT)
    recordings = {name: len({truth[k]['asset'] for k in audible if found[name][k]}) for name in SYSTEMS}
    out = {'audible_plays': len(audible), 'recordings': len({truth[k]['asset'] for k in audible}),
           'mixes': len({k[0] for k in truth}),
           'by_effect': {e: dict(c) for e, c in sorted(by_effect.items())},
           'wrong_entries': {name: len(w) for name, w in wrong.items()},
           'wrong_named': {name: sorted(set(w)) for name, w in wrong.items()},
           'recordings_found': recordings,
           'r_minus_ladder_points': diffs}
    with open(args.out, 'w') as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
        f.write('\n')
    print(f'{out["audible_plays"]} audible plays of {out["recordings"]} recordings, {out["mixes"]} mixes')
    names = list(SYSTEMS)
    print('effect'.ljust(12) + 'plays'.rjust(7) + ''.join(n.rjust(12) for n in names))
    for e, c in out['by_effect'].items():
        print(e.ljust(12) + str(c['plays']).rjust(7) + ''.join(str(c[n]).rjust(12) for n in names))
    print('wrong entries', out['wrong_entries'])
    for k, d in diffs.items():
        print(f'R - ladder, {k}: {d["points"]:+.2f} [{d["low"]:+.2f}, {d["high"]:+.2f}] ({d["units"]} recordings)')


if __name__ == '__main__':
    main()
