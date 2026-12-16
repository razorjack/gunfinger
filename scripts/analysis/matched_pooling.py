#!/usr/bin/env python3
"""Session 124: the same pooling across a break for both engines (brief 124).

Session 116's pooled rule (`breaks.py`: two segments of linked lines in
adjacent windows on either side of one jump of reference time) applied to
the ladder's lines before chaining, as `gunfinger-eval invariant-nas panel
--ladder-index --ladder-lines` writes them, with amounts in the ladder's
own hits (`LADDER_RULE`), beside the invariant engine's pooling as the
harness reports it (`--pool-breaks`, the same rule in scaled hits).

- `seen`: step 2, on seen renders: the ladder's report checked against
  the lines file (and against an earlier report of the same renders), the
  played file's pairs on the present arm, and the strongest pairs of other
  files (the null) from which the ladder's total is derived.
- `score`: step 3, the registered panel: the ladder (L), the ladder with
  pooling (L+pool), quota 40 under "A40 or T3-36" (I) and the same with
  pooling (I+pool), by arm, condition, speed and the place of the cut,
  paired, with the files of other recordings by group, and the bars.

The ladder's hits are compared with its settings through `breaks.py`'s
arithmetic at a quota of 20, so that a scaled hit is a hit.
"""

import argparse
import hashlib
import json
import os
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import breaks as br  # noqa: E402
import nas_panel as npn  # noqa: E402
import query_ledger as ql  # noqa: E402

ROOT = ql.ROOT
# A quota under which `breaks.scaled` and `breaks.reaches` count whole hits.
LADDER_QUOTA = 20
# The ladder's 240 hits in 3 windows is the scale: a side needs a third of
# it, and a line a quarter of a side (as the invariant engine's floor, a
# quarter of the quota, is a quarter of its side of 20 scaled hits).
LADDER_FLOOR = 20
LADDER_SIDE = 80
LADDER_SCALE_TOTAL = 240
# The ladder's pooled rule: session 116's constraints, the ladder's amounts.
# The total is max(240, twice the strongest pair of a file new to its
# recording that passes every other condition on the seen renders, rounded
# up to 10) (brief 124, D4); no such pair passed (experiment 0660).
LADDER_TOTAL = 240
LADDER_RULE = dict(br.RULE, side=LADDER_SIDE, total=LADDER_TOTAL)
# The registration (experiment 0661): the panel file and bar M1.
REGISTERED_PANEL_SHA256 = '77c09f3dd9212cb9fc601b86eaeb70b62a23a92f98e570e6a0d7b98e7820453b'
GAIN_BAR = 30
INVARIANT_QUOTA = 40
INVARIANT_RULE = 'confident: A40 or T3-36 at quota 40 '
INVARIANT_CONFIGURATION = ('quota=40/s', 'query-quota=none')
SYSTEMS = ['L', 'L+pool', 'I', 'I+pool']
BREAKS = {'skip2s-drawn': 'skip', 'cue-drawn': 'cue'}
# Places of the cut, in seconds into the excerpt, for the tables.
BINS = [(4.0, 9.0), (9.0, 13.0), (13.0, 17.0), (17.0, 21.0), (21.0, 26.001)]


def read_jsonl(path):
    with open(path) as f:
        return [json.loads(line) for line in f]


def digest_of(path):
    with open(path, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()


def groups_context():
    of, _ = ql.load_clusters([os.path.join(ROOT, p) for p in ql.CLUSTER_FILES])
    titles = npn.cluster_links(npn.same_title_pairs(npn.SAME_TITLES), of)
    documented = npn.cluster_links([(a, b) for label, a, b, _ in ql.verdict_lines(npn.VERDICTS)
                                    if label == 'different'], of)
    return of, titles, documented


def check_ladder_report(report, panel):
    if report['panel'] != panel['name'] or report['engine'] != 'ladder':
        sys.exit('the ladder report is not of this panel')
    if not report['rule'].startswith('confident: 240 hits in 3 windows'):
        sys.exit(f'the ladder report is not of the default matcher: {report["rule"]}')
    if report.get('configuration') != 'default' or report.get('rungs') is not None:
        sys.exit('the ladder report is not of the default matcher and rungs')


def ladder_queries(report, lines_path):
    """Per report query: its confident detections' spans by file and the
    ladder's lines of `LADDER_FLOOR` hits or more by file. The lines file
    must hold one record per query whose detections are the report's, in
    order: the trace's search is the report's."""
    records = {}
    for row in read_jsonl(lines_path):
        if row['label'] in records:
            sys.exit(f'two ladder lines for {row["label"]}')
        records[row['label']] = row
    out = []
    for q in report['queries']:
        row = records.get(q['render'])
        if row is None:
            sys.exit(f'{q["render"]}: no ladder lines')
        traced = [(d['asset'], d['hits'], d['windows'], d['confident']) for d in row['detections']]
        reported = [(d['asset'], d['hits'], d['windows'], d['confident']) for d in q['detections']]
        if traced != reported:
            sys.exit(f'{q["render"]}: the traced detections are not the report\'s')
        spans = defaultdict(list)
        for d in row['detections']:
            if d['confident']:
                spans[d['asset']].append((d['start_seconds'], d['end_seconds']))
        lines = {}
        for asset, rows in row['lines'].items():
            kept = [br.Line(r[:6]) for r in rows if r[1] >= LADDER_FLOOR]
            if len({line.window for line in kept}) >= 2:
                lines[asset] = kept
        out.append(dict(q, spans=spans, lines=lines))
    if len(records) != len(out):
        sys.exit('the ladder lines name queries the report does not hold')
    return out


def ladder_pooled(q, rule):
    """Asset -> (stage, info) of its furthest pair under `rule`, the file's
    confident spans left out."""
    return {a: br.pooled(lines, LADDER_QUOTA, rule, q['spans'].get(a, ()))
            for a, lines in q['lines'].items()}


def ceil_to(x, step):
    return -(-x // step) * step


def cmd_seen(args):
    panel = ql.read_json(args.panel)
    report = ql.read_json(args.report)
    control = ql.read_json(args.control[0])
    for rep in (report, control):
        check_ladder_report(rep, panel)
    if {q['condition'] for q in control['queries']} != {'control'}:
        sys.exit('the control report holds other conditions')
    of, titles, documented = groups_context()
    controls = ladder_queries(control, args.control[1])
    queries = ladder_queries(report, args.lines) + controls
    identity = None
    if args.compare:
        # The same renders searched by an earlier build without the trace.
        # Keyed by excerpt, condition and speed: the renders were copied.
        where = lambda q: (q['number'], q['condition'], q['speed_percent'])  # noqa: E731
        earlier = {where(q): q for q in ql.read_json(args.compare)['queries']}
        same = differ = 0
        for q in queries:
            e = earlier.get(where(q))
            if e is None:
                continue
            key = lambda d: (d['asset'], d['hits'], d['windows'], d['confident'],  # noqa: E731
                             d['speed_percent'])
            if [key(d) for d in e['detections']] == [key(d) for d in q['detections']]:
                same += 1
            else:
                differ += 1
        present = sum(1 for q in queries if panel['excerpts'][q['number']]['arm'] == 'present')
        if same + differ != present:
            sys.exit(f'{same + differ} queries compared, not the {present} of the present arm')
        identity = {'queries compared': same + differ, 'equal detections': same, 'different': differ}
    # The null: every file but the played cluster and its same titles, with
    # the strongest pair past every condition but the total, sides of 80;
    # a file is new to its recording unless the ladder names it on the
    # excerpt's intact play, as 0580's null.
    probe = dict(LADDER_RULE, total=0)
    named = defaultdict(set)
    for q in controls:
        for d in q['detections']:
            if d['confident']:
                named[q['number']].add(d['asset'])
    played = defaultdict(Counter)
    played_totals = defaultdict(list)
    null = defaultdict(list)
    sides = defaultdict(list)
    for q in queries:
        e = panel['excerpts'][q['number']]
        pools = ladder_pooled(q, probe)
        if e['arm'] == 'present':
            c = played[q['condition']]
            c['queries'] += 1
            ok = any(d['confident'] and npn.group_of(d['asset'], e, False, of, titles, documented)[0] in 'ab'
                     for d in q['detections'])
            c['L right'] += ok
            stage, info = pools.get(e['asset'], ('no lines', {}))
            c[f'stage {stage}'] += 1
            if stage == 'pass':
                played_totals[q['condition']].append((info['total'], ok))
        for asset, (stage, info) in pools.items():
            group = npn.group_of(asset, e, False, of, titles, documented)[0]
            if group in ('a', 'b'):
                continue
            inherited = asset in named[q['number']]
            if stage == 'pass':
                null[(e['arm'], group, inherited)].append((info['total'], q['render'], asset))
            elif stage == 'side':
                sides[(e['arm'], group, inherited)].append(
                    (min(info['side1'], info['side2']), q['render'], asset))
    new = [x for (arm, group, inherited), v in null.items() if not inherited for x in v]
    strongest = max((x[0] for x in new), default=0.0)
    derived = max(LADDER_SCALE_TOTAL, ceil_to(2 * strongest, 10))
    out = {
        'panel': panel['name'], 'report': args.report, 'floor': LADDER_FLOOR, 'probe': probe,
        'identity': identity,
        'played': {c: dict(v) for c, v in sorted(played.items())},
        'played totals': {c: sorted(((round(t, 1), ok) for t, ok in v), reverse=True)
                          for c, v in sorted(played_totals.items())},
        'played passing at the derived total': {
            c: {'pass': sum(1 for t, _ in v if t >= derived),
                'pass where L misses': sum(1 for t, ok in v if t >= derived and not ok)}
            for c, v in sorted(played_totals.items())},
        'null past every condition but the total': {
            f'{arm} {group} {"named by L on the control" if inherited else "new to the recording"}':
            {'pairs': len(v), 'strongest': sorted(v, reverse=True)[:8]}
            for (arm, group, inherited), v in sorted(null.items())},
        'null stopped at the side test (weaker side)': {
            f'{arm} {group} {"named by L on the control" if inherited else "new to the recording"}':
            {'pairs': len(v), 'strongest': sorted(v, reverse=True)[:5]}
            for (arm, group, inherited), v in sorted(sides.items())},
        'strongest new pair total': strongest,
        'derived total': derived,
        'recordings': {arm: len({panel['excerpts'][q['number']]['cluster'] for q in queries
                                 if panel['excerpts'][q['number']]['arm'] == arm})
                       for arm in ('present', 'absent', 'relatives')},
        'queries': len(queries),
    }
    write(args.out, out)
    print(json.dumps({k: out[k] for k in ('identity', 'played', 'played passing at the derived total',
                                          'strongest new pair total', 'derived total', 'recordings')},
                     indent=1))
    for k, v in out['null past every condition but the total'].items():
        print(k, v['pairs'], [round(x[0], 1) for x in v['strongest']])


def write(path, out):
    with open(path, 'w') as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
        f.write('\n')


def place_of(e, condition):
    """The place of the drawn break in seconds and its jump in seconds of
    output."""
    b = e['breaks'][BREAKS[condition]]
    jump = b['seconds'] if condition == 'skip2s-drawn' else b['beats'] * br.BEAT
    return b['at'], jump


def bin_of(at):
    for lo, hi in BINS:
        if lo <= at < hi:
            return f'{lo:g}-{min(hi, 26):g} s'
    sys.exit(f'a break at {at} s lies outside 4-26 s')


def cmd_score(args):
    rule = LADDER_RULE
    panel = ql.read_json(args.panel)
    digest = digest_of(args.panel)
    lreport = ql.read_json(args.ladder)
    ireport = ql.read_json(args.invariant)
    check_ladder_report(lreport, panel)
    for name, rep in (('invariant', ireport), ('ladder', lreport)):
        if rep.get('panel_sha256') != digest or rep['panel'] != panel['name']:
            sys.exit(f'the {name} report is not of this panel file')
    if REGISTERED_PANEL_SHA256 != digest:
        sys.exit('the panel file is not the registered one')
    if ireport['engine'] != 'invariant' or not all(
            part in ireport['configuration'] for part in INVARIANT_CONFIGURATION):
        sys.exit(f'the invariant report is not of the dense query at quota 40: {ireport["configuration"]}')
    if not ireport['rule'].startswith(INVARIANT_RULE):
        sys.exit(f'the invariant report is not under A40 or T3-36 at quota 40: {ireport["rule"]}')
    expected = [(e['number'], c, v) for e in panel['excerpts']
                for c in panel['conditions'] for v in panel['speeds_percent']]
    for name, rep in (('invariant', ireport), ('ladder', lreport)):
        if [(q['number'], q['condition'], q['speed_percent']) for q in rep['queries']] != expected:
            sys.exit(f'the {name} report does not hold the panel\'s queries in order')
    if [q['render'] for q in lreport['queries']] != [q['render'] for q in ireport['queries']]:
        sys.exit('the two reports did not search the same renders')
    if any(q.get('pooled') is None for q in ireport['queries']):
        sys.exit('the invariant report has no pooled plays (run with --pool-breaks)')
    of, titles, documented = groups_context()
    lq = ladder_queries(lreport, args.ladder_lines)
    files_of = defaultdict(dict)
    for q, iq in zip(lq, ireport['queries']):
        pools = ladder_pooled(q, rule)
        r = q['render']
        files_of['L'][r] = {d['asset']: 'L' for d in q['detections'] if d['confident']}
        files_of['L+pool'][r] = dict(files_of['L'][r])
        for asset, (stage, _) in pools.items():
            if stage == 'pass':
                files_of['L+pool'][r].setdefault(asset, 'pool')
        files_of['I'][r] = {d['asset']: 'I' for d in iq['detections'] if d['confident']}
        files_of['I+pool'][r] = dict(files_of['I'][r])
        for p in iq['pooled']:
            files_of['I+pool'][r].setdefault(p['asset'], 'pool')
        q['ladder stage'] = {a: s for a, (s, _) in pools.items()}
    table = defaultdict(lambda: defaultdict(Counter))
    right = defaultdict(dict)
    wrong = []
    for q in lq:
        e = panel['excerpts'][q['number']]
        r, c, v = q['render'], q['condition'], q['speed_percent']
        keys = [(e['arm'], c, 'all speeds', 'all places'), (e['arm'], c, f'{v:+g}%', 'all places')]
        if e['arm'] == 'present' and c in BREAKS:
            at, _ = place_of(e, c)
            keys += [(e['arm'], c, 'all speeds', bin_of(at)),
                     (e['arm'], 'both breaks', 'all speeds', bin_of(at)),
                     (e['arm'], 'both breaks', 'all speeds', 'all places'),
                     (e['arm'], 'both breaks', f'{v:+g}%', 'all places')]
        for system in SYSTEMS:
            files = files_of[system][r]
            groups = {a: npn.group_of(a, e, False, of, titles, documented)[0] for a in files}
            ok = any(g in ('a', 'b') for g in groups.values())
            for k in keys:
                t = table[k][system]
                t['queries'] += 1
                t['right'] += ok
            for a, g in groups.items():
                if g in ('c', 'd'):
                    wrong.append({'system': system, 'arm': e['arm'], 'render': r, 'number': q['number'],
                                  'condition': c, 'asset': a, 'group': g, 'how': files[a],
                                  'played': e['asset'], 'cluster': e['cluster']})
            right[system][r] = (ok, e['cluster'], e['arm'], c)
    paired = {}
    for a, b in (('L', 'L+pool'), ('I', 'I+pool'), ('L', 'I'), ('L', 'I+pool'), ('L+pool', 'I+pool')):
        rows = defaultdict(lambda: {'gains': 0, 'losses': 0, 'ahead': set(), 'behind': set()})
        for r, (ok_a, cluster, arm, c) in right[a].items():
            ok_b = right[b][r][0]
            for key in (f'{arm} {c}', f'{arm} all conditions'):
                row = rows[key]
                if ok_b and not ok_a:
                    row['gains'] += 1
                    row['ahead'].add(cluster)
                if ok_a and not ok_b:
                    row['losses'] += 1
                    row['behind'].add(cluster)
        paired[f'{b} against {a}'] = {k: {'gains': x['gains'], 'losses': x['losses'],
                                          'clusters ahead': len(x['ahead']),
                                          'clusters behind': len(x['behind'])}
                                      for k, x in sorted(rows.items())}
    # Files of other recordings: query-file pairs and recording-file pairs
    # (the excerpt's cluster and the file) a pooled system makes and its
    # base does not, and between the two pooled systems both ways.
    def pairs(system, arm=None, groups=('c', 'd')):
        return {(w['cluster'], w['asset']) for w in wrong
                if w['system'] == system and w['group'] in groups and (arm is None or w['arm'] == arm)}

    def query_pairs(system):
        return {(w['render'], w['asset']) for w in wrong if w['system'] == system}

    errors = {}
    for system in SYSTEMS:
        errors[system] = {arm: {g: len({(w['render'], w['asset']) for w in wrong
                                        if w['system'] == system and w['arm'] == arm and w['group'] == g})
                                for g in ('c', 'd')}
                          for arm in ('present', 'absent', 'relatives')}
    added = {}
    for base, system in (('L', 'L+pool'), ('I', 'I+pool')):
        new_q = query_pairs(system) - query_pairs(base)
        rows = [w for w in wrong if w['system'] == system and (w['render'], w['asset']) in new_q]
        added[f'{system} over {base}'] = {
            'query-file pairs': len(new_q),
            'recording-file pairs new to the recording': sorted(
                {(w['arm'], w['group'], w['played'], w['asset']) for w in rows
                 if (w['cluster'], w['asset']) not in pairs(base)}),
            'recording-file pairs the base names on another query of the recording': len(
                {(w['cluster'], w['asset']) for w in rows if (w['cluster'], w['asset']) in pairs(base)}),
        }
    # M3: recording-file pairs of the absent arm, any group, that L+pool
    # names and L names on no query of the recording; query-file pairs too.
    def absent_files(system):
        out = set()
        for q in lq:
            e = panel['excerpts'][q['number']]
            if e['arm'] == 'absent':
                out |= {(q['render'], e['cluster'], a) for a in files_of[system][q['render']]}
        return out
    for base, system in (('L', 'L+pool'), ('I', 'I+pool')):
        b, x = absent_files(base), absent_files(system)
        b_rec = {(c, a) for _, c, a in b}
        added[f'{system} over {base}']['absent arm'] = {
            'query-file pairs': len({(r, a) for r, _, a in x} - {(r, a) for r, _, a in b}),
            'recording-file pairs': sorted({(c, a) for _, c, a in x} - b_rec),
        }
    between = {
        'I+pool not L+pool': sorted(pairs('I+pool', 'relatives') - pairs('L+pool', 'relatives')),
        'L+pool not I+pool': sorted(pairs('L+pool', 'relatives') - pairs('I+pool', 'relatives')),
    }
    # Where pooling stops the ladder on the played file, for the present
    # arm's breaks L+pool misses, by place.
    stops = defaultdict(Counter)
    for q in lq:
        e = panel['excerpts'][q['number']]
        if e['arm'] != 'present' or q['condition'] not in BREAKS or right['L+pool'][q['render']][0]:
            continue
        at, _ = place_of(e, q['condition'])
        stops[f'{q["condition"]} {bin_of(at)}'][q['ladder stage'].get(e['asset'], 'no lines')] += 1
    # The same for the invariant engine, from its lines (`--break-lines`):
    # a missed play's file has no confident detection to leave out.
    ilines = {}
    if args.invariant_lines:
        for row in read_jsonl(args.invariant_lines):
            if row['label'] in ilines or row['quota'] != INVARIANT_QUOTA:
                sys.exit(f'{row["label"]}: a second line, or lines at quota {row["quota"]}')
            ilines[row['label']] = row['lines']
        if set(ilines) != {q['render'] for q in ireport['queries']}:
            sys.exit('the invariant lines are not of the report\'s queries')
    istops = defaultdict(Counter)
    for q, iq in zip(lq, ireport['queries']):
        e = panel['excerpts'][q['number']]
        if e['arm'] != 'present' or q['condition'] not in BREAKS or right['I+pool'][q['render']][0]:
            continue
        at, _ = place_of(e, q['condition'])
        rows = ilines[iq['render']].get(e['asset']) if args.invariant_lines else None
        if not args.invariant_lines:
            stage = 'missed'
        elif rows is None:
            stage = 'no lines'
        else:
            stage = br.pooled([br.Line(r) for r in rows], INVARIANT_QUOTA, br.RULE)[0]
        istops[f'{q["condition"]} {bin_of(at)}'][stage] += 1
    out = {
        'panel': panel['name'], 'ladder rule': rule, 'ladder floor': LADDER_FLOOR,
        'invariant rule': ireport['rule'],
        'table': {' | '.join(k): {s: dict(x) for s, x in d.items()} for k, d in sorted(table.items())},
        'paired': paired, 'errors': errors, 'added by pooling': added,
        'relatives between the pooled systems': between,
        'ladder stops on the played file where L+pool misses': {k: dict(v) for k, v in sorted(stops.items())},
        'invariant stops on the played file where I+pool misses': {
            k: dict(v) for k, v in sorted(istops.items())},
        'recordings': {arm: len({e['cluster'] for e in panel['excerpts'] if e['arm'] == arm})
                       for arm in ('present', 'absent', 'relatives')},
        'wrong': wrong,
    }
    out['shares'] = shares(out)
    out['bars'] = bars(out, GAIN_BAR)
    write(args.out, out)
    print_summary(out)


def right_of(out, key, system):
    return out['table'].get(key, {}).get(system, {}).get('right', 0)


def shares(out):
    """The gain of I+pool over L on the present arm's breaks, split two
    ways: the ladder's own pooling then the engine, and the engine then
    the invariant engine's pooling."""
    key = 'present | both breaks | all speeds | all places'
    r = {s: right_of(out, key, s) for s in SYSTEMS}
    n = out['table'].get(key, {}).get('L', {}).get('queries', 0)
    return {
        'queries': n, 'right': r,
        'I+pool - L': r['I+pool'] - r['L'],
        'pooling on the ladder (L+pool - L)': r['L+pool'] - r['L'],
        'engine with pooling (I+pool - L+pool)': r['I+pool'] - r['L+pool'],
        'engine without pooling (I - L)': r['I'] - r['L'],
        'pooling on the invariant engine (I+pool - I)': r['I+pool'] - r['I'],
    }


def bars(out, gain):
    """The registered bars for the ladder's pooling (brief 124, D6)."""
    p = out['paired']['L+pool against L']
    breaks = [p.get(f'present {c}', {'gains': 0, 'losses': 0}) for c in BREAKS]
    gains = sum(x['gains'] for x in breaks)
    lost = p.get('present all conditions', {}).get('losses', 0) + sum(
        p.get(f'{arm} all conditions', {}).get('losses', 0) for arm in ('absent', 'relatives'))
    added = out['added by pooling']['L+pool over L']['recording-file pairs new to the recording']
    absent_new = out['added by pooling']['L+pool over L']['absent arm']['recording-file pairs']
    relatives_new = [x for x in added if x[0] == 'relatives' and x[1] == 'd']
    return {
        'M1 L+pool gains on the present arm\'s drawn breaks': {'value': gains, 'bar': gain,
                                                               'holds': gains >= gain},
        'M2 no query lost': {'value': lost, 'holds': lost == 0},
        'M3 no absent-arm file new to its recording': {'value': len(absent_new), 'holds': not absent_new},
        'M4 no relatives-arm group (d) file new to its recording': {'value': len(relatives_new),
                                                                     'holds': not relatives_new},
    }


def print_summary(out):
    for k, d in out['table'].items():
        if k.startswith('present'):
            print(k, {s: f'{d[s]["right"]}/{d[s]["queries"]}' for s in SYSTEMS if s in d})
    print(json.dumps(out['shares'], indent=1))
    print(json.dumps(out['errors'], indent=1))
    print(json.dumps({k: {**v, 'recording-file pairs new to the recording':
                          v['recording-file pairs new to the recording'][:10]}
                      for k, v in out['added by pooling'].items()}, indent=1, ensure_ascii=False))
    print(json.dumps(out['bars'], indent=1))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    sub = parser.add_subparsers(dest='command', required=True)
    p = sub.add_parser('seen')
    p.add_argument('panel')
    p.add_argument('report')
    p.add_argument('lines')
    p.add_argument('--control', nargs=2, metavar=('REPORT', 'LINES'), required=True,
                   help='the ladder\'s report and lines of the same excerpts\' control renders')
    p.add_argument('--compare', help='an earlier ladder report of the same renders')
    p.add_argument('out')
    p = sub.add_parser('score')
    p.add_argument('panel')
    p.add_argument('--ladder', required=True)
    p.add_argument('--ladder-lines', required=True)
    p.add_argument('--invariant', required=True)
    p.add_argument('--invariant-lines', help='its --break-lines file, for where pooling stops')
    p.add_argument('out')
    args = parser.parse_args(argv)
    {'seen': cmd_seen, 'score': cmd_score}[args.command](args)


if __name__ == '__main__':
    main()
