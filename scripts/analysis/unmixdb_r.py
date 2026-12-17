#!/usr/bin/env python3
"""The invariant engine's research base R beside the ladder on UnmixDB's
open half (brief 128, step 5; sets 044, 222 and 281 only, as brief 97's
truth holds them).

R is quota 40 (`query-dense+quota-40`) under A40 or T3-36, read from the
chains of an `external-mixes` run with `--chain-windows` (a detection's
hits per window), as `window_rule.py` joins them to the plays. The ladder
is its report's confident level. A play is found when a confident
detection of its file overlaps it (every file its own cluster, brief 97
D2); a wrong entry is a confident detection that overlaps no play of its
file.

Plays are split as experiments 0400-0402 split them: clipped plays (the
MP3 ends before the labels' last fade-out) and silent ones
(`work/s97/silent-plays.json`, below -70 dBFS for at least half the span)
apart; the rest are the audible whole plays, compared in pairs by effect,
timescale, speed (native within 0.5%, within 8%, past 8%) and overlap (the
share of the play's span that another play of the mix also covers).
"""

import argparse
import json
import os
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import composed as cp  # noqa: E402
import rule_candidates as rc  # noqa: E402
import unmixdb_tables as ut  # noqa: E402
import window_rule as wr  # noqa: E402

KEPT_SETS = ('123', '230', '275')


def speed_band(v):
    if abs(v - 1) <= 0.005:
        return 'native (within 0.5%)'
    if abs(v - 1) <= 0.08:
        return 'within 8%'
    return 'past 8%'


def overlap_band(share):
    if share < 0.25:
        return 'under 25%'
    if share < 0.5:
        return '25-50%'
    return '50% or more'


def overlap_shares(report):
    """(mix, position) -> the share of the play's span that another play
    of the mix covers."""
    out = {}
    for m in report['mixes']:
        plays = m['mix']['plays']
        for i, p in enumerate(plays, 1):
            a, b = p['start_seconds'], p['end_seconds']
            covered = []
            for j, o in enumerate(plays, 1):
                if j != i:
                    lo, hi = max(a, o['start_seconds']), min(b, o['end_seconds'])
                    if hi > lo:
                        covered.append((lo, hi))
            covered.sort()
            total, end = 0.0, a
            for lo, hi in covered:
                lo = max(lo, end)
                if hi > lo:
                    total += hi - lo
                    end = hi
            out[(m['mix']['name'], i)] = total / (b - a) if b > a else 0.0
    return out


def r_found(report, chains):
    """(mix, position) -> whether R names the play's file over it; and R's
    wrong entries."""
    found, wrong = {}, []
    for q in wr.mix_queries(report, chains, rc.Clusters([]), pairs=[]):
        passes = [d for d in q['dets']
                  if cp.confident('A40T36', d['lines'], 40)]
        if q['position'] is None:
            wrong += [(q['mix'], d['asset'], d['start_seconds'], d['end_seconds']) for d in passes]
        else:
            found[(q['mix'], q['position'])] = bool(passes)
    return found, wrong


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('truth')
    ap.add_argument('out')
    ap.add_argument('--ladder', required=True, help="the ladder's external-mixes report")
    ap.add_argument('--report', required=True, help="quota 40's external-mixes report")
    ap.add_argument('--chains', required=True)
    ap.add_argument('--silent', required=True, help='work/s97/silent-plays.json')
    args = ap.parse_args(argv)
    truth = ut.load_truth(args.truth)
    if any(facts['set'] in KEPT_SETS for facts in truth.values()):
        sys.exit('the truth names a mix of the kept half')
    lreport = ql_read(args.ladder)
    ladder = ut.plays_of(lreport, truth)
    levels = {(m['mix']['name'], i): scored['level']
              for m in lreport['mixes'] for i, scored in enumerate(m['score']['plays'], 1)}
    report = ql_read(args.report)
    if report.get('ladder') != 'invariant':
        sys.exit('the report is not of the invariant engine')
    # Session 105's report records no profile; a later one does.
    made = report.get('invariant')
    if made and not (made.get('quota') == 40 and 'query-quota=none' in made['profile']):
        sys.exit(f'not quota 40: {made}')
    found_r, wrong_r = r_found(report, wr.chains(args.chains))
    silent = {tuple(x) for x in json.load(open(args.silent))}
    overlaps = overlap_shares(report)
    if set(levels) != set(truth) or set(found_r) != set(truth):
        sys.exit('the reports do not hold exactly the truth\'s plays')
    plays = []
    for key, facts in sorted(truth.items()):
        mix, position = key
        # The silent list names a play by its index from 0.
        kind = 'clipped' if not facts['whole'] else ('silent' if (mix, position - 1) in silent else 'audible')
        plays.append({'mix': mix, 'position': position,
                      **{k: facts[k] for k in ('set', 'timescale', 'effect', 'asset', 'speed', 'seconds')},
                      'kind': kind, 'overlap': overlaps[key],
                      'ladder': levels[key] == 'confident', 'R': found_r[key]})
    tables = {}
    for name, key in (('kind', lambda p: p['kind']),
                      ('effect', lambda p: p['effect']),
                      ('timescale', lambda p: p['timescale']),
                      ('speed', lambda p: speed_band(p['speed'])),
                      ('overlap', lambda p: overlap_band(p['overlap'])),
                      ('effect and speed', lambda p: f"{p['effect']}, {speed_band(p['speed'])}")):
        t = defaultdict(Counter)
        for p in plays:
            if name != 'kind' and p['kind'] != 'audible':
                continue
            c = t[key(p)]
            c['plays'] += 1
            c['ladder'] += p['ladder']
            c['R'] += p['R']
            c['both'] += p['ladder'] and p['R']
            c['only R'] += p['R'] and not p['ladder']
            c['only the ladder'] += p['ladder'] and not p['R']
        tables[name] = {k: dict(v) for k, v in sorted(t.items())}
    variant = {(m, n): f"{f['timescale']}-{f['effect']}" for (m, n), f in truth.items()}
    by_mix = {m: v for (m, _), v in variant.items()}
    wrong_by_variant = defaultdict(Counter)
    for mix, _ in ladder['wrong']:
        wrong_by_variant[by_mix[mix]]['ladder'] += 1
    for mix, *_ in wrong_r:
        wrong_by_variant[by_mix[mix]]['R'] += 1
    tables['wrong entries by variant'] = {k: dict(v) for k, v in sorted(wrong_by_variant.items())}
    audible = [p for p in plays if p['kind'] == 'audible']
    out = {'truth': args.truth, 'ladder': args.ladder, 'report': args.report, 'chains': args.chains,
           'plays': len(plays), 'recordings': len({p['asset'] for p in plays}),
           'audible recordings': len({p['asset'] for p in audible}),
           'mixes': len({p['mix'] for p in plays}),
           'wrong entries': {'ladder': len(ladder['wrong']), 'R': len(wrong_r)},
           'recordings only R': len({p['asset'] for p in audible if p['R'] and not p['ladder']}),
           'recordings only the ladder': len({p['asset'] for p in audible if p['ladder'] and not p['R']}),
           'R wrong': wrong_r, 'tables': tables,
           'only the ladder': [p for p in audible if p['ladder'] and not p['R']]}
    with open(args.out, 'w') as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
        f.write('\n')
    print({k: out[k] for k in ('plays', 'recordings', 'audible recordings', 'mixes', 'wrong entries')})
    for name, t in tables.items():
        print(name)
        for k, v in t.items():
            print('  ', k, v)


def ql_read(path):
    with open(path) as f:
        return json.load(f)


if __name__ == '__main__':
    main()
