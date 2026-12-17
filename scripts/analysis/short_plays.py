#!/usr/bin/env python3
"""Short plays against the 10 s window grid, for both engines (brief 128,
steps 3 and 4).

`grid` reads `grid` reports (the same brief plays of 10-40 s slid across
the grid in 1 s steps, hard cuts, held-out audio around them): the ladder's
report, and the invariant engine's (quota 40) with its chains and its
break lines searched with `--second-grid`. Per length it counts the
queries each system finds: the ladder by its report's level; R (quota 40
under A40 or T3-36) from the chains, a confident detection of the brief
play's cluster overlapping it; R+grid2, R or a detection of the second
grid (windows moved 5 s) that passes the same rule. A brief play at one
length is `found at best` when a system finds it at some offset; the
queries it misses at other offsets are `lost by phase alone`. Every other
confident file is a wrong entry (the context is held out).

`mixes` reads generated mixes (the ladder's report; quota 40's report with
chains and second-grid break lines) and counts plays found by length, the
plays each system alone finds, and the wrong entries, for the same three
systems.

Clusters are the corpus's (`ql.CORPUS_CLUSTERS`); same-title credits are
not given (none of the 262-track library's files is judged to carry
another's title within the grid's draws).
"""

import argparse
import json
import os
import re
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import breaks as bk  # noqa: E402
import composed as cp  # noqa: E402
import query_ledger as ql  # noqa: E402

LEAD_IN = 30.0
GRID_LABEL = re.compile(r'/grid/seed-(\d+)/(\d\d)-(\d\d)s-(\d)\.mp3$')


def overlaps(a, b):
    return min(a[1], b[1]) > max(a[0], b[0])


def r_named(chain_line, break_line, quota):
    """(asset, span, how) of every detection R names: the first grid's
    chains under A40 or T3-36, then the second grid's detections under the
    same rule."""
    out = []
    for d in chain_line['detections']:
        if cp.confident('A40T36', [x[1] for x in d['lines']], quota):
            out.append((d['asset'], (d['start_seconds'], d['end_seconds']), 'R'))
    second = (break_line or {}).get('second_grid')
    if second is None:
        sys.exit(f'{chain_line["label"]}: no second grid in the break line')
    if second['offset_seconds'] != 5.0:
        sys.exit('the second grid is not moved 5 s')
    for d in second['detections']:
        if cp.confident('A40T36', [x[1] for x in d['lines']], quota):
            out.append((d['asset'], (d['start_seconds'], d['end_seconds']), 'grid2'))
    return out


def is_quota_40(report):
    """Whether the report's profile is `query-dense+quota-40`, by its
    design's text."""
    profile = report['invariant']['profile']
    return 'quota=40/s' in profile and 'query-quota=none' in profile


def quota_of(report):
    q = re.search(r'at quota (\d+) ', report['invariant']['rule'])
    if not q:
        sys.exit(f'no quota in {report["invariant"]["rule"]}')
    return int(q.group(1))


def keyed(path, pattern):
    out = {}
    for c in bk.read_lines(path):
        m = pattern(c['label'])
        if m is None:
            sys.exit(f'a line of another render: {c["label"]}')
        if m in out:
            sys.exit(f'two lines for {m}')
        out[m] = c
    return out


def cmd_grid(args):
    of, _ = ql.load_clusters([os.path.join(ql.ROOT, ql.CORPUS_CLUSTERS)])
    rows = []
    for spec in args.run:
        ladder_path, inv_path, chains_path, lines_path = spec.split(',')
        lr, ir = ql.read_json(ladder_path), ql.read_json(inv_path)
        if lr['seed'] != ir['seed'] or lr['briefs'] != ir['briefs']:
            sys.exit(f'{spec}: the two reports are not of the same briefs')
        if lr['ladder'] == 'invariant' or ir['ladder'] != 'invariant':
            sys.exit(f'{spec}: give the ladder\'s report, then the invariant engine\'s')
        if not is_quota_40(ir):
            sys.exit(f'{spec}: the invariant report is not quota 40: {ir["invariant"]["profile"]}')
        quota = quota_of(ir)

        def label(text):
            m = GRID_LABEL.search(text or '')
            return tuple(int(x) for x in m.groups()) if m else None
        chain, lined = keyed(chains_path, label), keyed(lines_path, label)
        iq = {(q['brief'], q['seconds'], q['offset_seconds']): q for q in ir['queries']}
        for q in lr['queries']:
            k = (q['brief'], q['seconds'], q['offset_seconds'])
            if k not in iq:
                sys.exit(f'{spec}: the invariant report lacks {k}')
            brief = lr['briefs'][q['brief']]
            c = ql.cluster_of(of, brief['asset'])
            span = (LEAD_IN + q['offset_seconds'], LEAD_IN + q['offset_seconds'] + q['seconds'])
            lk = (lr['seed'], q['brief'], round(q['seconds']), q['offset_seconds'])
            if lk not in chain or lk not in lined:
                sys.exit(f'{spec}: no chain or break line for {lk}')
            if lined[lk]['quota'] != quota:
                sys.exit(f'{spec}: break lines at another quota than {quota}')
            reported = sorted((d['asset'], d['hits']) for d in iq[k]['matching'])
            traced = sorted((d['asset'], d['hits']) for d in chain[lk]['detections']
                            if ql.cluster_of(of, d['asset']) == c
                            and overlaps((d['start_seconds'], d['end_seconds']), span))
            if not set(reported) <= set(traced):
                sys.exit(f'{spec}: the chain line of {lk} lacks a reported detection of the brief play')
            named = r_named(chain[lk], lined[lk], quota)
            mine = [(a, s, how) for a, s, how in named if ql.cluster_of(of, a) == c and overlaps(s, span)]
            # Every other confident entry is wrong: another file, or the
            # brief play's file outside the play (the context is held out).
            others = [(a, how) for a, s, how in named
                      if not (ql.cluster_of(of, a) == c and overlaps(s, span))]
            rows.append({'seed': lr['seed'], 'brief': q['brief'], 'asset': brief['asset'],
                         'seconds': q['seconds'], 'offset': q['offset_seconds'],
                         'ladder': q['level'] == 'confident', 'ladder wrong': q['wrong_confident'],
                         'R': any(how == 'R' for _, _, how in mine),
                         'R+grid2': bool(mine),
                         'R wrong': sum(1 for _, how in others if how == 'R'),
                         'grid2 wrong': sorted({a for a, how in others if how == 'grid2'})})
    table = {}
    for seconds in sorted({r['seconds'] for r in rows}):
        here = [r for r in rows if r['seconds'] == seconds]
        t = Counter(queries=len(here))
        plays = defaultdict(list)
        for r in here:
            plays[(r['seed'], r['brief'])].append(r)
        t['brief plays'] = len(plays)
        t['recordings'] = len({r['asset'] for r in here})
        for system in ('ladder', 'R', 'R+grid2'):
            t[f'{system} found'] = sum(r[system] for r in here)
            best = [p for p in plays.values() if any(r[system] for r in p)]
            t[f'{system} found at best (plays)'] = len(best)
            t[f'{system} lost by phase alone'] = sum(not r[system] for p in best for r in p)
            t[f'{system} found at every offset (plays)'] = sum(all(r[system] for r in p) for p in plays.values())
        t['only the ladder, against R'] = sum(r['ladder'] and not r['R'] for r in here)
        t['only R, against the ladder'] = sum(r['R'] and not r['ladder'] for r in here)
        t['only the ladder, against R+grid2'] = sum(r['ladder'] and not r['R+grid2'] for r in here)
        t['only R+grid2, against the ladder'] = sum(r['R+grid2'] and not r['ladder'] for r in here)
        t['ladder wrong'] = sum(r['ladder wrong'] for r in here)
        t['R wrong'] = sum(r['R wrong'] for r in here)
        t['grid2 wrong (queries)'] = sum(bool(r['grid2 wrong']) for r in here)
        table[f'{seconds:g} s'] = dict(t)
    by_offset = defaultdict(Counter)
    for r in rows:
        if r['seconds'] in (20.0, 25.0, 30.0):
            o = by_offset[f'{r["seconds"]:g} s, offset {r["offset"]}']
            o['queries'] += 1
            for system in ('ladder', 'R', 'R+grid2'):
                o[system] += r[system]
    out = {'runs': args.run, 'table': table, 'by offset': {k: dict(v) for k, v in by_offset.items()},
           'grid2 wrong': [r for r in rows if r['grid2 wrong']], 'rows': rows}
    dump(args.out, out)
    for k, v in table.items():
        print(k, v)


def cmd_mixes(args):
    of, _ = ql.load_clusters([os.path.join(ql.ROOT, ql.CORPUS_CLUSTERS)])
    lr, ir = ql.read_json(args.ladder), ql.read_json(args.report)
    if [m['mix'] for m in lr['mixes']] != [m['mix'] for m in ir['mixes']]:
        sys.exit('the reports hold other mixes')
    if not is_quota_40(ir):
        sys.exit('the invariant report is not quota 40')
    quota = quota_of(ir)
    lnamed, _ = cp.mix_rows('ladder', lr, None, None, None, False, args.prefix)
    def label(text):
        if not (text or '').startswith(args.prefix):
            sys.exit(f'a line of another render: {text}')
        return cp.mix_label(text)
    chain = keyed(args.chains, label)
    lined = keyed(args.lines, label)
    if any(b['quota'] != quota for b in lined.values()):
        sys.exit(f'break lines at another quota than {quota}')
    counts = defaultdict(Counter)
    only = defaultdict(list)
    wrong = []
    for m in ir['mixes']:
        name = m['mix']['name']
        key = f"seed-{ir['seed']}/{name}"
        named = {'ladder': [(a, s[0], how) for a, s, how in lnamed[name]]}
        traced = [(t['asset'], t['hits'], t['start_seconds'], t['end_seconds']) for t in chain[key]['detections']]
        if traced != [(d['asset'], d['hits'], d['start_seconds'], d['end_seconds']) for d in m['detections']]:
            sys.exit(f'the chain line of {key} does not hold the report\'s detections')
        rn = r_named(chain[key], lined[key], quota)
        named['R'] = [x for x in rn if x[2] == 'R']
        named['R+grid2'] = rn
        plays = [p for p in m['mix']['plays'] if not p.get('held_out')]
        for p in plays:
            c = ql.cluster_of(of, p['asset'])
            span = (p['start_seconds'], p['end_seconds'])
            band = 'under 31 s' if span[1] - span[0] < 31 else '31 s or more'
            found = {s: any(ql.cluster_of(of, a) == c and overlaps(sp, span) for a, sp, _ in named[s])
                     for s in named}
            counts[band]['plays'] += 1
            for s, ok in found.items():
                counts[band][s] += ok
            for a, b in (('ladder', 'R'), ('R', 'ladder'), ('ladder', 'R+grid2'), ('R+grid2', 'ladder'),
                         ('R+grid2', 'R')):
                if found[a] and not found[b]:
                    counts[band][f'only {a}, against {b}'] += 1
                    only[f'{a} against {b}'].append({'mix': name, 'asset': p['asset'],
                                                     'seconds': round(span[1] - span[0], 2)})
        for s, entries in named.items():
            for a, sp, how in entries:
                c = ql.cluster_of(of, a)
                if not any(ql.cluster_of(of, p['asset']) == c and overlaps(sp, (p['start_seconds'], p['end_seconds']))
                           for p in plays):
                    counts['wrong entries'][s] += 1
                    wrong.append({'system': s, 'mix': name, 'asset': a, 'span': sp, 'how': how})
    out = {'ladder': args.ladder, 'report': args.report, 'counts': {k: dict(v) for k, v in counts.items()},
           'only': only, 'wrong': wrong}
    dump(args.out, out)
    for k, v in out['counts'].items():
        print(k, v)
    for k, v in only.items():
        print(k, v)
    for w in wrong:
        print('wrong', w)


def dump(path, out):
    with open(path, 'w') as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
        f.write('\n')


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    g = sub.add_parser('grid')
    g.add_argument('out')
    g.add_argument('--run', action='append', required=True,
                   help='LADDER_REPORT,INVARIANT_REPORT,CHAINS,BREAK_LINES of one seed')
    g.set_defaults(func=cmd_grid)
    m = sub.add_parser('mixes')
    m.add_argument('out')
    m.add_argument('--ladder', required=True)
    m.add_argument('--report', required=True)
    m.add_argument('--chains', required=True)
    m.add_argument('--lines', required=True)
    m.add_argument('--prefix', required=True)
    m.set_defaults(func=cmd_mixes)
    args = ap.parse_args(argv)
    args.func(args)


if __name__ == '__main__':
    main()
