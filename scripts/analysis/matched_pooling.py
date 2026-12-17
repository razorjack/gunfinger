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
- `reproduce` (brief 125, step 2): every passing pair per file and
  occurrence (`breaks.pairs_of`, `occurrences`) against `breaks.pooled`'s
  furthest pair per file, on session 124's saved panel: the same files.
- `real` (brief 125, steps 3-5): the ladder's scans of whole mixes at NAS
  scale, intact and with their referenced clusters left out, and the
  shared panels' queries, each traced (`--ladder-lines`) and untraced:
  the detections compared, every qualifying pair counted by occurrence at
  three levels (all; outside a confident span of the file, which is what
  pooling adds; outside any known play of its cluster), the failures'
  distance to the rule, the additions by group, and the bars.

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


def groups_context(verdicts=npn.VERDICTS, same_titles=npn.SAME_TITLES, cluster_files=None):
    of, _ = ql.load_clusters(cluster_files or [os.path.join(ROOT, p) for p in ql.CLUSTER_FILES])
    titles = npn.cluster_links(npn.same_title_pairs(same_titles), of)
    documented = npn.cluster_links([(a, b) for label, a, b, _ in ql.verdict_lines(verdicts)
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


# Brief 125: every passing pair per file and occurrence.

def occurrences(pairs):
    """The passing pairs of one file grouped into occurrences: pairs whose
    query spans (first side's first hit to second side's last) overlap,
    transitively. Each with its span, its pairs, its strongest pair's
    evidence and its distinct mappings (both sides' offsets and the jump,
    rounded to 0.1 s, and the speed of the first side's last line)."""
    rows = sorted(((s1[0].first, s2[-1].last, info, s1, s2) for stage, info, s1, s2 in pairs
                   if stage == 'pass'), key=lambda r: (r[0], r[1]))
    out = []
    for lo, hi, info, s1, s2 in rows:
        if out and lo < out[-1]['span'][1]:
            o = out[-1]
            o['span'][1] = max(o['span'][1], hi)
        else:
            o = {'span': [lo, hi], 'pairs': 0, 'strongest': None, 'mappings': set()}
            out.append(o)
        o['pairs'] += 1
        if o['strongest'] is None or info['total'] > o['strongest']['total']:
            o['strongest'] = dict(info)
        o['mappings'].add((round(s1[-1].offset, 1), round(s2[0].offset, 1),
                           round(info['jump'], 1), round(s1[-1].speed, 4)))
    for o in out:
        o['mappings'] = sorted(o['mappings'])
    return out


def ladder_lines_of(row):
    """A traced record's lines of `LADDER_FLOOR` hits or more, by file,
    for files with such lines in two windows or more."""
    lines = {}
    for asset, rows in row['lines'].items():
        kept = [br.Line(r[:6]) for r in rows if r[1] >= LADDER_FLOOR]
        if len({line.window for line in kept}) >= 2:
            lines[asset] = kept
    return lines


def confident_spans(detections, confident=lambda d: d['confident']):
    spans = defaultdict(list)
    for d in detections:
        if confident(d):
            spans[d['asset']].append((d['start_seconds'], d['end_seconds']))
    return spans


def file_pairs(lines, spans, rule):
    """For one file: its eligible pairs with no span left out, and with
    its confident spans left out."""
    return br.pairs_of(lines, LADDER_QUOTA, rule), br.pairs_of(lines, LADDER_QUOTA, rule, spans)


def distance(pairs):
    """How near the pairs that fail come to the rule: the strongest weaker
    side of a pair stopped at the side test, and the strongest total of a
    pair past every other condition (stopped at the total or the windows
    test). None where no pair stopped there."""
    side = [min(info['side1'], info['side2']) for stage, info, _, _ in pairs if stage == 'side']
    total = [info['total'] for stage, info, _, _ in pairs if stage in ('total', 'windows')]
    return {'strongest weaker side at the side test': max(side, default=None),
            'strongest total past every other test': max(total, default=None)}


def cmd_reproduce(args):
    """Step 2: on session 124's panel, the files with a passing pair by
    `pairs_of` (confident spans left out) are `pooled`'s passing files,
    query by query."""
    report = ql.read_json(args.ladder)
    lq = ladder_queries(report, args.ladder_lines)
    same = differ = files = occ = pairs = 0
    examples = []
    for q in lq:
        old = {a for a, (stage, _) in ladder_pooled(q, LADDER_RULE).items() if stage == 'pass'}
        new = set()
        for a, lines in q['lines'].items():
            listed = br.pairs_of(lines, LADDER_QUOTA, LADDER_RULE, q['spans'].get(a, ()))
            o = occurrences(listed)
            if o:
                new.add(a)
                occ += len(o)
                pairs += sum(x['pairs'] for x in o)
        files += len(new)
        if old == new:
            same += 1
        else:
            differ += 1
            examples.append((q['render'], sorted(old ^ new)))
    out = {'queries': len(lq), 'same files': same, 'different': differ, 'examples': examples[:10],
           'files passing': files, 'occurrences': occ, 'passing pairs': pairs}
    write(args.out, out)
    print(json.dumps(out, indent=1))
    if differ:
        sys.exit('pairs_of does not reproduce pooled at file level')


# The real material: whole mixes and the shared panels.

# The clusters the NAS-scale scans score with and leave out by (the
# harness's `reports/library-nas-dnb-peaks/duplicate-clusters.json`, the
# night's frozen copy): the primary reading uses these alone (review 1:
# the union of `ql.CLUSTER_FILES` joins clusters the scans keep apart).
NAS_CLUSTERS = 'work/reports/library-nas-dnb-peaks/duplicate-clusters.json'


def manifest_tracks(set_name):
    import tomllib
    with open(os.path.join(ROOT, 'corpus/sets', set_name, 'tracklist.toml'), 'rb') as f:
        return tomllib.load(f)['track']


def entries_of(report, of):
    """The scan's tracklist entries: label, the window the scan credits
    detections in (`scoring.rs`: from 90 s before its start to 90 s after
    the next entry's start) and the clusters of its references."""
    tracks = report['score']['tracks']
    refs = {t['position']: t.get('reference', []) for t in manifest_tracks(report['set'])}
    out = []
    for i, t in enumerate(tracks):
        nxt = tracks[i + 1]['start_seconds'] if i + 1 < len(tracks) else report['duration_seconds']
        position = int(t['label'].split('.')[0])
        out.append({'label': t['label'].strip(), 'position': position, 'references': refs[position],
                    'window': (t['start_seconds'] - TOLERANCE, nxt + TOLERANCE),
                    'clusters': {ql.cluster_of(of, r) for r in refs[position]}})
    return out


TOLERANCE = 90.0
RANK = {'a': 0, 'b': 1, 'c': 2, 'd': 3}


def group_in_mix(asset, span, entries, of, titles, documented):
    """The group of a file named over `span` of a mix: the best over the
    tracklist entries whose window meets the span ((a) one of the entry's
    clusters, (b) a same-title credit, (c) a documented relation, (d)
    unresolved), with the entries that give it."""
    best, who = 'd', []
    for e in entries:
        lo, hi = e['window']
        if not (lo < span[1] and span[0] < hi):
            continue
        for c in e['clusters']:
            g = npn.group_of(asset, {'cluster': c}, False, of, titles, documented)[0]
            if RANK[g] < RANK[best]:
                best, who = g, [e['label']]
            elif g == best and g != 'd':
                who.append(e['label'])
    return best, sorted(set(who))


def plain(x):
    """JSON values compared exactly (tuples as lists)."""
    return json.loads(json.dumps(x))


def scan_run(run, contexts, members):
    """One scan of a whole mix: identity, pairs by level, distance and
    additions by group under each reading of the verdicts."""
    report = ql.read_json(run['report'])
    untraced = ql.read_json(run['untraced'])
    rows = read_jsonl(run['lines'])
    if len(rows) != 1 or rows[0]['label'] != report['set'] or report['set'] != run['set']:
        sys.exit(f'{run["lines"]}: not one record of {run["set"]}')
    row = rows[0]
    of = contexts['present'][0]
    entries = entries_of(report, of)
    # The null leaves out the clusters of every manifest slot's references.
    expected = set()
    for e in entries:
        for r in e['references']:
            expected |= set(members.get(ql.cluster_of(of, r), [r]))
    out_assets = set(report['left_out_assets'])
    if report['left_out_assets'] != untraced['left_out_assets']:
        sys.exit(f'{run["set"]}: the traced and untraced scans leave out different files')
    if run['arm'] == 'left out':
        if out_assets != expected or len(report['left_out_tracks']) != len(entries):
            sys.exit(f'{run["set"]}: the left-out arm does not leave out every referenced cluster')
    elif out_assets:
        sys.exit(f'{run["set"]}: the intact arm leaves files out')
    if any(not d.get('placed') for d in report['detections']):
        sys.exit(f'{run["set"]}: a detection without its placement (run with --positions)')
    traced = [(d['asset'], d['hits'], d['windows'], d['confident']) for d in row['detections']]
    if traced != [(d['asset'], d['hits'], d['windows'], d['confident']) for d in report['detections']]:
        sys.exit(f'{run["set"]}: the lines file\'s detections are not the report\'s')
    identical = plain(report['detections']) == plain(untraced['detections']) \
        and plain(report['plays']) == plain(untraced['plays'])
    score_same = plain(report['score']) == plain(untraced['score'])
    spans = confident_spans(row['detections'])
    cluster_spans = defaultdict(list)
    for a, v in spans.items():
        cluster_spans[ql.cluster_of(of, a)].extend(v)
    # A grouped play with a confident segment is a known play over its
    # whole span (review 1).
    for p in report['plays']:
        if any(s['confident'] for s in p['segments']):
            cluster_spans[ql.cluster_of(of, p['asset'])].append((p['start_seconds'], p['end_seconds']))
    lines = ladder_lines_of(row)
    levels = Counter({k: 0 for k in LEVELS})
    pair_levels = Counter({k: 0 for k in LEVELS})
    added = []
    qualifying = []
    dist_rule = {'strongest weaker side at the side test': None,
                 'strongest total past every other test': None}
    for asset, ls in lines.items():
        every, ruled = file_pairs(ls, spans.get(asset, ()), LADDER_RULE)
        o_all, o_rule = occurrences(every), occurrences(ruled)
        levels[LEVELS[0]] += len(o_all)
        pair_levels[LEVELS[0]] += sum(o['pairs'] for o in o_all)
        for o in o_all:
            qualifying.append({'asset': asset, 'span': [round(x, 1) for x in o['span']],
                               'pairs': o['pairs'], 'jumps': sorted({m[2] for m in o['mappings']}),
                               'in a confident span of the file': any(
                                   x < o['span'][1] and o['span'][0] < y for x, y in spans.get(asset, ())),
                               'group': group_in_mix(asset, tuple(o['span']), entries,
                                                     *contexts['present'])[0]})
        levels[LEVELS[1]] += len(o_rule)
        pair_levels[LEVELS[1]] += sum(o['pairs'] for o in o_rule)
        d = distance(ruled)
        for k, v in d.items():
            if v is not None and (dist_rule[k] is None or v > dist_rule[k][0]):
                dist_rule[k] = (round(v, 1), asset)
        c = ql.cluster_of(of, asset)
        for o in o_rule:
            span = tuple(o['span'])
            known_detection = any(x < span[1] and span[0] < y for x, y in cluster_spans.get(c, ()))
            known_entry = any(e['window'][0] < span[1] and span[0] < e['window'][1] and c in e['clusters']
                              for e in entries)
            groups = {name: group_in_mix(asset, span, entries, *ctx) for name, ctx in contexts.items()}
            if not (known_detection or known_entry):
                levels[LEVELS[2]] += 1
                pair_levels[LEVELS[2]] += o['pairs']
            added.append({'asset': asset, 'span': [round(x, 1) for x in span], 'pairs': o['pairs'],
                          'strongest': {k: (round(v, 1) if isinstance(v, float) else v)
                                        for k, v in o['strongest'].items() if k != 'spans'},
                          'mappings': o['mappings'], 'known play of its cluster':
                          {'confident play': known_detection, 'tracklist entry': known_entry},
                          'group': {name: g for name, (g, _) in groups.items()},
                          'entries': groups['present'][1]})
    hours = report['duration_seconds'] / 3600
    return {
        'set': run['set'], 'arm': run['arm'], 'hours': round(hours, 4),
        'left out': len(report['left_out_assets']), 'left out tracks': len(report['left_out_tracks']),
        'identified': report['score']['identified'], 'referenced': report['score']['referenced'],
        'wrong': report['score']['wrong'],
        'detections': len(report['detections']),
        'confident detections': sum(1 for d in report['detections'] if d['confident']),
        'traced equals untraced': identical, 'scores equal': score_same,
        'files with lines in 2 windows': len(lines),
        'occurrences': dict(levels), 'passing pairs': dict(pair_levels),
        'per hour': {k: round(v / hours, 2) for k, v in levels.items()},
        'distance (confident spans left out)': dist_rule,
        'added by pooling': added,
        'every qualifying occurrence': qualifying,
    }


LEVELS = ['all', 'outside a confident span of the file', 'outside any known play of its cluster']
SHARED_INDEXES = ('everything', 'played left out')


def shared_runs(spec, contexts):
    """One shared panel at NAS scale, traced and untraced: identity, and
    the occurrences pooling adds on each query and index (outside the
    file's confident spans, also for a file confident elsewhere in the
    query), by the report's role and by group against the played
    cluster."""
    panel = ql.read_json(spec['panel'])
    report = ql.read_json(spec['report'])
    # Brief 125, D9: the untraced shared runs were dropped for time.
    untraced = ql.read_json(spec['untraced']) if spec.get('untraced') else None
    records = {}
    for row in read_jsonl(spec['lines']):
        if row['label'] in records:
            sys.exit(f'two ladder lines for {row["label"]}')
        records[row['label']] = row
    of = contexts['present'][0]
    played = {sc['name']: sc['played'] for sc in panel['scenarios']}
    if [sc['name'] for sc in report['scenarios']] != [sc['name'] for sc in panel['scenarios']]:
        sys.exit(f'{spec["report"]}: not the scenarios of {spec["panel"]}')
    where = [(r['scenario'], r['query'], r['index']) for r in report['results']]
    if untraced is not None and where != [(r['scenario'], r['query'], r['index'])
                                          for r in untraced['results']]:
        sys.exit('the untraced shared report holds other queries or another order')
    # Every query `shared` plans is searched under the two indexes every
    # scenario has; `source left out` only where another rip is indexed.
    planned = {(s, q) for s, q, _ in where}
    for index in SHARED_INDEXES:
        if {(s, q) for s, q, i in where if i == index} != planned:
            sys.exit(f'{spec["report"]}: not every query under {index}')
    is_conf = lambda d: d['level'] == 'confident'  # noqa: E731
    identical = differ = errors = 0
    used = set()
    by_index = defaultdict(Counter)
    added = []
    dist = defaultdict(lambda: {'strongest weaker side at the side test': None,
                                'strongest total past every other test': None})
    for i, r in enumerate(report['results']):
        if untraced is not None:
            if plain(r) == plain(untraced['results'][i]):
                identical += 1
            else:
                differ += 1
        c = by_index[r['index']]
        c['queries'] += 1
        if r.get('error'):
            errors += 1
            c['not rendered'] += 1
            continue
        label = [k for k in records if k.endswith(f' | {r["index"]}')
                 and os.path.splitext(os.path.basename(k.split(' | ')[0]))[0] == r['query']]
        if len(label) != 1:
            sys.exit(f'{r["query"]} | {r["index"]}: {len(label)} ladder lines')
        row = records[label[0]]
        used.add(label[0])
        if ([(d['asset'], d['hits'], d['windows'], d['confident'], d['start_seconds'], d['end_seconds'])
             for d in row['detections']]
                != [(d['asset'], d['hits'], d['windows'], is_conf(d), d['start_seconds'], d['end_seconds'])
                    for d in r['detections']]):
            sys.exit(f'{label[0]}: the traced detections are not the report\'s')
        spans = confident_spans(row['detections'])
        named = {d['asset'] for d in r['detections'] if is_conf(d)}
        role = {d['asset']: d['role'] for d in r['detections']}
        c['queries naming a file'] += bool(named)
        n = 0
        for asset, ls in ladder_lines_of(row).items():
            ruled = br.pairs_of(ls, LADDER_QUOTA, LADDER_RULE, spans.get(asset, ()))
            for k, v in distance(ruled).items():
                cur = dist[r['index']][k]
                if v is not None and (cur is None or v > cur[0]):
                    dist[r['index']][k] = (round(v, 1), r['query'], asset)
            for o in occurrences(ruled):
                n += 1
                e = {'cluster': ql.cluster_of(of, played[r['scenario']])}
                added.append({'index': r['index'], 'scenario': r['scenario'], 'query': r['query'],
                              'kind': r['kind'], 'asset': asset, 'span': [round(x, 1) for x in o['span']],
                              'confident elsewhere in the query': asset in named,
                              'role': role.get(asset, 'not reported'), 'played': played[r['scenario']],
                              'total': round(o['strongest']['total'], 1),
                              'group': {name: npn.group_of(asset, e, False, *ctx)[0]
                                        for name, ctx in contexts.items()}})
        c['queries pooling adds an occurrence to'] += bool(n)
        c['occurrences added'] += n
    if len(used) != len(records):
        sys.exit(f'{spec["lines"]}: lines of queries the report does not hold')
    return {'panel': spec['panel'], 'queries': {k: dict(v) for k, v in sorted(by_index.items())},
            'not rendered': errors,
            'traced equals untraced': ({'equal': identical, 'different': differ}
                                       if untraced is not None else None),
            'distance (confident spans left out)': dict(dist), 'added by pooling': added}


def cmd_real(args):
    config = ql.read_json(args.config)
    for name, path in (('verdicts', npn.VERDICTS), ('same titles', npn.SAME_TITLES)):
        if digest_of(path)[:8] != config['digests'][name]:
            sys.exit(f'{path} is not the night\'s snapshot')
    # A pilot at 262 tracks names the corpus clusters its scans used.
    clusters = os.path.join(ROOT, config.get('clusters', NAS_CLUSTERS))
    if digest_of(clusters)[:8] != config['digests']['clusters']:
        sys.exit(f'{clusters} is not the night\'s snapshot')
    paths = [clusters]
    contexts = {'present': groups_context(cluster_files=paths)}
    if config.get('trial'):
        contexts['trial'] = groups_context(config['trial']['verdicts'], config['trial']['same titles'],
                                           cluster_files=paths)
    _, members = ql.load_clusters(paths)
    mixes = [scan_run(run, contexts, members) for run in config['mixes']]
    shared = [shared_runs(spec, contexts) for spec in config.get('shared', [])]
    out = {'rule': LADDER_RULE, 'floor': LADDER_FLOOR, 'clusters': clusters, 'mixes': mixes,
           'shared': shared}
    out['bars'] = real_bars(out)
    write(args.out, out)
    for m in mixes:
        print(m['set'], m['arm'], f'{m["hours"]:.3f} h', m['identified'], '/', m['referenced'],
              'identical' if m['traced equals untraced'] else 'DIFFERENT',
              m['occurrences'], m['per hour'], m['distance (confident spans left out)'])
        for a in m['added by pooling']:
            print('   ', a['group'], a['span'], a['asset'], a['entries'], a['known play of its cluster'])
    for sh in shared:
        print(sh['panel'], sh['queries'], sh['traced equals untraced'])
        print('   distance', sh['distance (confident spans left out)'])
        for a in sh['added by pooling']:
            print('   ', a['index'], a['query'], a['role'], a['group'], a['asset'], a['span'])
    print(json.dumps(out['bars'], indent=1))


def real_bars(out):
    """Brief 125, step 5: the bars for the ladder's pooling on real
    material. B1 every traced search's report records (detections with
    placements, plays, shared results) equal the untraced ones; B2 nothing
    lost (pooling only adds a file, so it is a check of the reading: the
    scans' scores equal); B3 no occurrence of a file of group (c) or (d)
    added on any arm, under the present verdicts, counted as occurrences,
    query-file pairs (a scan is one query) and recording-file pairs (the
    entry or scenario played and the file; an occurrence no entry meets
    keeps its mix and span)."""
    differ = [f'{m["set"]} {m["arm"]}' for m in out['mixes'] if not m['traced equals untraced']]
    differ += [f'{sh["panel"]}: {sh["traced equals untraced"]["different"]}' for sh in out['shared']
               if sh['traced equals untraced'] and sh['traced equals untraced']['different']]
    unchecked = [sh['panel'] for sh in out['shared'] if sh['traced equals untraced'] is None]
    lost = [f'{m["set"]} {m["arm"]}' for m in out['mixes'] if not m['scores equal']]
    occ, wrong_q, wrong_r = 0, set(), set()
    for m in out['mixes']:
        for a in m['added by pooling']:
            if a['group']['present'] in ('c', 'd'):
                occ += 1
                wrong_q.add((m['set'], m['arm'], a['asset']))
                for e in a['entries'] or [f'{m["set"]} {m["arm"]} {a["span"]}']:
                    wrong_r.add((e, a['asset']))
    for sh in out['shared']:
        for a in sh['added by pooling']:
            if a['group']['present'] in ('c', 'd'):
                occ += 1
                wrong_q.add((a['query'], a['index'], a['asset']))
                wrong_r.add((a['played'], a['asset']))
    return {
        'B1 traced searches equal the untraced ones': {'value': differ, 'not run untraced': unchecked,
                                                       'holds': not differ},
        'B2 no play or file lost': {'value': lost, 'holds': not lost},
        'B3 no (c) or (d) file added': {'occurrences': occ, 'query-file pairs': len(wrong_q),
                                         'recording-file pairs': sorted(map(list, wrong_r)),
                                         'holds': not occ},
    }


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
    p = sub.add_parser('reproduce')
    p.add_argument('--ladder', required=True)
    p.add_argument('--ladder-lines', required=True)
    p.add_argument('out')
    p = sub.add_parser('real')
    p.add_argument('config', help='JSON: mixes (set, arm, report, lines, untraced), shared (panel, '
                   'report, lines, untraced), digests, trial (verdicts, same titles)')
    p.add_argument('out')
    args = parser.parse_args(argv)
    {'seen': cmd_seen, 'score': cmd_score, 'reproduce': cmd_reproduce, 'real': cmd_real}[args.command](args)


if __name__ == '__main__':
    main()
