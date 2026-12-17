#!/usr/bin/env python3
"""Which stage of the broadcast processing costs the answers (brief 128,
step 2).

`answers` reads the seen rerun of session 119's present arm (quota 40
under the union with chains; the ladder's report) and counts, for each
condition, the queries each engine answers (the played excerpt's cluster
or a same-title file, `nas_panel.group_of`), R from the chains under A40
or T3-36, with the pairs against the ladder and, for each broadcast stage,
against the whole chain on the same excerpt.

`survival` reads an `event-survival --before-quota --broadcast-parts`
report and gives, per damage and per second of query, where the
reference's candidates are lost first (0590's classes), the true hits,
and the share of 10 s windows without a true hit.
"""

import argparse
import hashlib
import json
import os
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import composed as cp  # noqa: E402
import nas_panel as npn  # noqa: E402
import query_ledger as ql  # noqa: E402

PARTS = ('broadcast-slow-compressor', 'broadcast-fast-compressor', 'broadcast-limiter', 'broadcast-without-fast')
STEPS = ('anchor_gone', 'partner_gone', 'partners_changed', 'field_changed', 'quota_rejected', 'kept_and_alike')
BROADCAST = 'broadcast'


def cmd_answers(args):
    panel = ql.read_json(args.panel)
    with open(args.panel, 'rb') as f:
        digest = hashlib.sha256(f.read()).hexdigest()
    missing = [c for c in (BROADCAST,) + PARTS if c not in panel['conditions']]
    if missing or panel['speeds_percent'] != [-3.0]:
        sys.exit(f'the panel lacks {missing} or plays other speeds than -3%')
    of, titles, documented = cp.labels()
    system = cp.read_system(f'R={args.report},{args.chains}:A40T36')
    queries, quota, report = cp.panel_queries(system, panel, digest)
    configuration = report.get('configuration', '')
    if quota != 40 or 'quota=40/s' not in configuration or 'query-quota=none' not in configuration:
        sys.exit('R is quota 40 of query-dense')
    lreport = ql.read_json(args.ladder)
    if lreport['engine'] != 'ladder' or lreport.get('panel_sha256') != digest \
            or not lreport['rule'].startswith('confident: 240 hits in 3 windows') \
            or lreport.get('configuration') != 'default' or lreport.get('rungs') is not None:
        sys.exit('the ladder report is not of the default matcher and rungs on this panel file')
    lq = {}
    for q in lreport['queries']:
        if q['render'] in lq:
            sys.exit(f'the ladder searched {q["render"]} twice')
        lq[q['render']] = q
    if sorted(lq) != sorted(q['render'] for q in queries):
        sys.exit('the ladder did not search exactly the panel\'s queries')
    right = defaultdict(dict)
    for q in queries:
        e = panel['excerpts'][q['number']]
        blend = cp.is_blend(q['condition'])

        def ok(named):
            return any(npn.group_of(a, e, blend, of, titles, documented)[0] in ('a', 'b') for a in named)
        lr = lq.get(q['render'])
        if lr is None or lr['number'] != q['number'] or lr['condition'] != q['condition']:
            sys.exit(f'{q["render"]}: the ladder did not search this query')
        right[q['condition']][q['number']] = {
            'R': ok(cp.files_of(q, quota, False)),
            'ladder': ok({d['asset'] for d in lr['detections'] if d['confident']})}
    table = {}
    for condition, by_number in right.items():
        t = Counter(queries=len(by_number))
        for n, r in by_number.items():
            t['R'] += r['R']
            t['ladder'] += r['ladder']
            t['only R'] += r['R'] and not r['ladder']
            t['only the ladder'] += r['ladder'] and not r['R']
            if condition != BROADCAST and condition.startswith(BROADCAST) and BROADCAST in right:
                whole = right[BROADCAST][n]
                for engine in ('R', 'ladder'):
                    t[f'{engine}: right here, not under the whole chain'] += r[engine] and not whole[engine]
                    t[f'{engine}: right under the whole chain, not here'] += whole[engine] and not r[engine]
        t['recordings'] = len({panel['excerpts'][n]['cluster'] for n in by_number})
        table[condition] = dict(t)
    dump(args.out, {'panel': panel['name'], 'panel_sha256': digest, 'table': table})
    for k, v in table.items():
        print(k, v)


def group(c):
    if c.get('damage'):
        return c['damage']
    if c['key_lock']:
        return 'key-lock'
    frac = abs(c['bins_shifted']) % 1.0
    return 'half-bin' if abs(frac - 0.5) < 0.02 else 'whole-bin'


def cmd_survival(args):
    report = ql.read_json(args.report)
    if len(report['profiles']) != 1 or report['seed'] != 2026 or len(report['files']) != 24:
        sys.exit('one profile, seed 2026 and 24 files expected (0590)')
    profile = report['profiles'][0]
    if 'quota=40/s' not in profile['hashes'] or 'query-quota=none' not in profile['hashes']:
        sys.exit(f'not query-dense+quota-40: {profile["hashes"]}')
    damaged = Counter(c.get('damage') for c in profile['conditions'] if c.get('damage'))
    if any(damaged[d] != 2 for d in (BROADCAST,) + PARTS):
        sys.exit(f'the broadcast chain and its stages are not each rendered at two speeds: {dict(damaged)}')
    sums = defaultdict(lambda: {'steps': Counter(), 'seconds': 0.0, 'meet': 0, 'before': 0, 'windows': 0, 'empty': 0})
    for c in profile['conditions']:
        a = sums[group(c)]
        n = c['counts']
        a['seconds'] += n['query_seconds']
        a['meet'] += n['query_hashes_meeting']
        a['before'] += n['query_hashes_meeting_before_quota']
        for octave in n['eligible']:
            for s in STEPS + ('candidates',):
                a['steps'][s] += octave[s]
        for w in c['window_hits_per_file']:
            a['windows'] += len(w)
            a['empty'] += sum(1 for h in w if h == 0)
    table = {}
    for g, a in sums.items():
        sec = a['seconds']
        row = {s: round(a['steps'][s] / sec, 2) for s in ('candidates',) + STEPS}
        row['true hits/s'] = round(a['meet'] / sec, 2)
        row['with every candidate'] = round(a['before'] / sec, 2)
        row['windows without a true hit'] = f"{a['empty']} of {a['windows']}"
        table[g] = row
    dump(args.out, {'report': args.report, 'profile': profile['profile'], 'files': len(report['files']),
                    'table': table})
    for k, v in table.items():
        print(k, v)


def dump(path, out):
    with open(path, 'w') as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
        f.write('\n')


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    a = sub.add_parser('answers')
    a.add_argument('panel')
    a.add_argument('out')
    a.add_argument('--report', required=True)
    a.add_argument('--chains', required=True)
    a.add_argument('--ladder', required=True)
    a.set_defaults(func=cmd_answers)
    s = sub.add_parser('survival')
    s.add_argument('report')
    s.add_argument('out')
    s.set_defaults(func=cmd_survival)
    args = ap.parse_args(argv)
    args.func(args)


if __name__ == '__main__':
    main()
