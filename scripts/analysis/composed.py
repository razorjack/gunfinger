#!/usr/bin/env python3
"""Tonight's changes composed into one candidate, scored beside its parts
(brief 119).

A system is an invariant run of `invariant-nas panel` (or `mixes`) with
`--chain-windows` (and, for pooling, `--break-lines`) under the union,
read with:

- a rule on each chain's hits per window: `U`, the union "A58 or T3-44",
  or `A40T36`, session 122's "A40 or T3-36" (0642), both in scaled hits
  (hits x 20 / quota);
- pooling across one break (session 116, `breaks.py`'s `RULE` and
  `pooled`) on or off: a file gains a pooled play when a pair of its line
  segments passes that rule and no detection the system's rule makes
  confident covers the pair's query span.

The ladder's reports are read with their own confidence.

`score` reads a panel, the systems and the ladder, and writes the table by
arm and condition, the paired gains and losses (also per cluster), and
every confident group (c) or (d) query-file pair a system makes that a
named base does not, each marked `inherited` when the base names the same
file confidently on the same excerpt's control query (brief 119, step 3),
with the bars of the registration (0611) where the systems they name are
given. `mixes` scores generated mixes at 262 tracks by plays, confident
seconds and entries of files no play of the mix covers.
"""

import argparse
import hashlib
import json
import os
import re
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import breaks as bk  # noqa: E402
import nas_panel as npn  # noqa: E402
import query_ledger as ql  # noqa: E402
import window_rule as wr  # noqa: E402

ROOT = ql.ROOT
RULES = ('U', 'A40T36')


def confident(rule, hits, quota):
    """The rule on a chain's hits per window."""
    det = {'lines': list(hits)}
    if rule == 'U':
        return wr.passes('AT', 44, det, quota, None)
    if rule == 'A40T36':
        return wr.passes('A58', 40, det, quota, None) or wr.passes('T3', 36, det, quota, None)
    sys.exit(f'no rule {rule}')


def by_label(rows, what):
    out = {}
    for row in rows:
        if row['label'] in out:
            sys.exit(f'two {what} lines for {row["label"]}')
        out[row['label']] = row
    return out


def read_system(spec):
    """`NAME=REPORT,CHAINS[,LINES]:RULE[+pool]` -> a system."""
    m = re.fullmatch(r'([^=]+)=([^,]+),([^,:]+)(?:,([^:]+))?:(U|A40T36)(\+pool)?', spec)
    if not m:
        sys.exit(f'a system is NAME=REPORT,CHAINS[,LINES]:RULE[+pool], not {spec}')
    name, report, chains, lines, rule, pool = m.groups()
    if pool and not lines:
        sys.exit(f'{name}: pooling needs the break lines')
    return {'name': name, 'report': report, 'chains': chains, 'lines': lines,
            'rule': rule, 'pool': bool(pool)}


def panel_queries(system, panel, digest, free_rule=False):
    """Per report query of a panel run: its detections with their hits per
    window, confident under the union (checked against the report) and
    under the system's rule, and its lines per asset when pooling."""
    report = ql.read_json(system['report'])
    if report.get('panel_sha256') != digest or report['panel'] != panel['name']:
        sys.exit(f'{system["name"]}: the report is not of this panel file')
    m = re.match(r'confident: A58 or T3-44 at quota (\d+) ', report['rule'])
    union_run = m is not None
    if union_run:
        quota = int(m.group(1))
    elif free_rule:
        # A seen panel run under another rule: the quota from the
        # configuration, the union read from the chains alone.
        q = re.search(r' quota=(\d+)/s ', report['configuration'])
        if not q:
            sys.exit(f'{system["name"]}: no quota in the configuration')
        quota = int(q.group(1))
    else:
        sys.exit(f'{system["name"]}: the report is not under the union: {report["rule"]}')
    expected = [(e['number'], c, v) for e in panel['excerpts']
                for c, v in npn.query_plan(panel['conditions'], panel['speeds_percent'])]
    if [(q['number'], q['condition'], q['speed_percent']) for q in report['queries']] != expected:
        sys.exit(f'{system["name"]}: the report does not hold the panel\'s queries in order')
    chain = by_label(bk.read_lines(system['chains']), 'chain')
    lined = by_label(bk.read_lines(system['lines']), 'break') if system['lines'] else None
    out = []
    for q in report['queries']:
        c = chain.get(q['render'])
        if c is None or len(c['detections']) != len(q['detections']):
            sys.exit(f'{system["name"]} {q["render"]}: no chain line with its detections')
        dets = []
        for d, traced in zip(q['detections'], c['detections']):
            if traced['asset'] != d['asset'] or traced['hits'] != d['hits']:
                sys.exit(f'{system["name"]} {q["render"]}: the chain names {traced["asset"]}, the report {d["asset"]}')
            hits = [x[1] for x in traced['lines']]
            if union_run and confident('U', hits, quota) != d['confident']:
                sys.exit(f'{system["name"]} {q["render"]}: the report\'s confidence of {d["asset"]} is not the union\'s')
            dets.append({'asset': d['asset'], 'confident': confident(system['rule'], hits, quota),
                         'span': (traced['start_seconds'], traced['end_seconds'])})
        lines = {}
        if lined is not None:
            b = lined.get(q['render'])
            if b is None or b['quota'] != quota:
                sys.exit(f'{system["name"]} {q["render"]}: no break line at quota {quota}')
            lines = {a: [bk.Line(r) for r in rows] for a, rows in b['lines'].items()}
        out.append({'render': q['render'], 'number': q['number'], 'condition': q['condition'],
                    'dets': dets, 'lines': lines})
    if len(chain) != len(out) or (lined is not None and len(lined) != len(out)):
        sys.exit(f'{system["name"]}: chain or break lines name queries the report does not hold')
    return out, quota, report


def files_of(q, quota, pool):
    """Asset -> how ('rule' or 'pool') for every file the system names
    confidently on a query; pooled plays only where no confident
    detection of the file covers the pair's span."""
    out = {d['asset']: 'rule' for d in q['dets'] if d['confident']}
    if pool:
        spans = defaultdict(list)
        for d in q['dets']:
            if d['confident']:
                spans[d['asset']].append(d['span'])
        for asset, lines in q['lines'].items():
            stage, _ = bk.pooled(lines, quota, bk.RULE, spans.get(asset, ()))
            if stage == 'pass':
                out.setdefault(asset, 'pool')
    return out


def is_blend(condition):
    return condition.startswith(('blend', 'beatmatched', 'cut-at'))


def labels():
    of, _ = ql.load_clusters([os.path.join(ROOT, p) for p in ql.CLUSTER_FILES])
    titles = npn.cluster_links(npn.same_title_pairs(npn.SAME_TITLES), of)
    documented = npn.cluster_links([(a, b) for label, a, b, _ in ql.verdict_lines(npn.VERDICTS)
                                    if label == 'different'], of)
    return of, titles, documented


def shared_passages(of):
    """Cluster pairs that session 86's measured pairs link at any
    coverage (session 122's record of shared audio, 0640)."""
    shared = set()
    for pr in ql.read_json(npn.LIBRARY_WIDE_PAIRS)['pairs']:
        if pr.get('same_recording'):
            continue
        ca, cb = ql.cluster_of(of, pr['query']), ql.cluster_of(of, pr['found'])
        shared |= {(ca, cb), (cb, ca)}
    return shared


# The ladder's hits on the same file and query that make a record (0640).
LADDER_SUPPORT = 60


def cmd_score(args):
    panel = ql.read_json(args.panel)
    with open(args.panel, 'rb') as f:
        digest = hashlib.sha256(f.read()).hexdigest()
    if args.sha256 and not digest.startswith(args.sha256):
        sys.exit(f'the panel file is not the registered one: {digest}')
    of, titles, documented = labels()
    systems = [read_system(s) for s in args.system]
    names = [s['name'] for s in systems]
    if len(set(names)) != len(names):
        sys.exit('two systems of one name')
    renders = None
    files = {}
    meta = {}
    for s in systems:
        queries, quota, report = panel_queries(s, panel, digest, args.free_rule)
        rs = [q['render'] for q in queries]
        if renders is None:
            renders = rs
            info = {q['render']: (q['number'], q['condition']) for q in queries}
        elif rs != renders:
            sys.exit(f'{s["name"]} searched other renders than {systems[0]["name"]}')
        meta[s['name']] = {'report': s['report'], 'rule': s['rule'], 'pool': s['pool'], 'quota': quota,
                           'profile': report.get('profile') or report.get('invariant_profile'),
                           'configuration': report.get('configuration')}
        files[s['name']] = {q['render']: files_of(q, quota, s['pool']) for q in queries}
    witness = {}
    if args.ladder:
        lreport = ql.read_json(args.ladder)
        if lreport['panel'] != panel['name'] or lreport['engine'] != 'ladder':
            sys.exit('the ladder report is not of this panel')
        if not lreport['rule'].startswith('confident: 240 hits in 3 windows'):
            sys.exit(f'the ladder report is not of the default matcher: {lreport["rule"]}')
        if lreport.get('configuration') != 'default' or lreport.get('rungs') is not None:
            sys.exit('the ladder report is not of the default matcher and rungs')
        # The ladder searched the registered present-arm file: the same
        # name, numbers and renders, every one of its queries once.
        if not args.ladder_panel:
            sys.exit('--ladder needs --ladder-panel, the file the ladder searched')
        with open(args.ladder_panel, 'rb') as f:
            ldigest = hashlib.sha256(f.read()).hexdigest()
        lpanel = ql.read_json(args.ladder_panel)
        if lreport.get('panel_sha256') != ldigest:
            sys.exit('the ladder report is not of the given ladder panel file')
        if lpanel['name'] != panel['name'] or any(
                x != panel['excerpts'][x['number']] for x in lpanel['excerpts']):
            sys.exit('the ladder panel is not a part of this panel')
        arms = {x['arm'] for x in lpanel['excerpts']}
        numbers = {x['number'] for x in lpanel['excerpts']}
        lq = {}
        for q in lreport['queries']:
            if q['render'] not in info or info[q['render']] != (q['number'], q['condition']):
                sys.exit(f'the ladder searched a render the systems did not: {q["render"]}')
            if q['render'] in lq:
                sys.exit(f'the ladder searched a render twice: {q["render"]}')
            lq[q['render']] = {d['asset']: 'ladder' for d in q['detections'] if d['confident']}
            for d in q['detections']:
                witness[(q['render'], d['asset'])] = max(witness.get((q['render'], d['asset']), 0), d['hits'])
        want = [r for r in renders if info[r][0] in numbers]
        if sorted(lq) != sorted(want):
            sys.exit(f'the ladder report does not hold every query of the {sorted(arms)} arms')
        files['ladder'] = lq
        names.append('ladder')
    # Groups of every named file; right per query.
    table = defaultdict(lambda: defaultdict(Counter))
    right = defaultdict(dict)
    wrong = defaultdict(dict)
    added = defaultdict(dict)
    shared = shared_passages(of)
    for render in renders:
        number, condition = info[render]
        e = panel['excerpts'][number]
        for name in names:
            if render not in files[name]:
                continue
            named = files[name][render]
            groups = {a: npn.group_of(a, e, is_blend(condition), of, titles, documented)[0] for a in named}
            ok = any(g in ('a', 'b') for g in groups.values())
            t = table[(e['arm'], condition)][name]
            t['queries'] += 1
            t['right'] += ok
            t['right by pooling'] += ok and not any(groups[a] in ('a', 'b') and how != 'pool'
                                                    for a, how in named.items())
            for a, g in groups.items():
                if g in ('c', 'd'):
                    t[f'group {g}'] += 1
                    found = ql.cluster_of(of, a)
                    rec = ((e['cluster'], found) in shared
                           or (is_blend(condition) and (e['partner']['cluster'], found) in shared)
                           or witness.get((render, a), 0) >= LADDER_SUPPORT)
                    wrong[name][(render, a)] = {'group': g, 'how': named[a], 'arm': e['arm'],
                                                'render': render, 'asset': a, 'played': e['asset'],
                                                'number': number, 'condition': condition,
                                                'recorded': g == 'c' or rec}
                # Every confident file, for the absent arm's check.
                added[name][(render, a)] = {'group': g, 'arm': e['arm'], 'render': render, 'asset': a}
            right[name][render] = ok
    # Paired comparisons.
    paired = {}
    for pair in args.pair:
        a, b = pair.split(':')
        rows = defaultdict(lambda: {'gains': 0, 'losses': 0, 'ahead': set(), 'behind': set()})
        for render, ok_a in right[a].items():
            if render not in right[b]:
                continue
            number, condition = info[render]
            e = panel['excerpts'][number]
            r = rows[(e['arm'], condition)]
            if right[b][render] and not ok_a:
                r['gains'] += 1
                r['ahead'].add(e['cluster'])
            if ok_a and not right[b][render]:
                r['losses'] += 1
                r['behind'].add(e['cluster'])
        paired[f'{b} against {a}'] = {f'{arm} {c}': {'gains': r['gains'], 'losses': r['losses'],
                                                     'clusters ahead': len(r['ahead']),
                                                     'clusters behind': len(r['behind'])}
                                      for (arm, c), r in sorted(rows.items())}
    # New confident (c) and (d) pairs against a base, with the inherited mark.
    new_wrong = {}
    new_absent = {}
    for pair in args.pair:
        a, b = pair.split(':')
        if b == 'ladder' or a == 'ladder':
            continue
        on_control = {(info[r][0], asset) for r, named in files[a].items()
                      if info[r][1] == 'control' for asset in named}
        new = [dict(w, inherited=(w['number'], w['asset']) in on_control)
               for key, w in sorted(wrong[b].items()) if key not in wrong[a]]
        new_wrong[f'{b} against {a}'] = new
        new_absent[f'{b} against {a}'] = [w for key, w in sorted(added[b].items())
                                         if key not in added[a] and w['arm'] == 'absent']
    out = {'panel': panel['name'], 'panel_sha256': digest, 'systems': meta,
           'ladder': args.ladder, 'pooled rule': bk.RULE,
           'recordings': {arm: len({e['cluster'] for e in panel['excerpts'] if e['arm'] == arm})
                          for arm in ('present', 'absent', 'relatives')},
           'table': {f'{arm} {c}': {s: dict(v) for s, v in d.items()}
                     for (arm, c), d in sorted(table.items())},
           'paired': paired, 'new wrong': new_wrong, 'new on the absent arm': new_absent,
           'wrong': {name: sorted(w.values(), key=lambda x: (x['render'], x['asset']))
                     for name, w in wrong.items() if name != 'ladder'}}
    out['summary'] = summary(out)
    out['bars'] = {}
    for spec in args.bars:
        parts = spec.split(':')
        cand, base = parts[0], parts[1]
        rule_base = parts[2] if len(parts) > 2 and parts[2] else None
        allowance = int(parts[3]) if len(parts) > 3 else 50
        for a, b in ((base, cand),) + (((rule_base, cand),) if rule_base else ()):
            if f'{a}:{b}' not in args.pair:
                sys.exit(f'--bars {spec} needs --pair {a}:{b}')
        out['bars'][f'{cand} against {base}'] = bars(out, cand, base, rule_base, allowance)
    with open(args.out, 'w') as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
        f.write('\n')
    print_table(out)


RULE_CONDITIONS = ['high-pass-1khz', 'clipping-12db', 'beatmatched-0db', 'beatmatched--6db',
                   'pink-noise-snr-0db']


def right_of(out, system, arm, condition):
    row = out['table'].get(f'{arm} {condition}', {}).get(system, {})
    return row.get('right', 0), row.get('queries', 0)


def net(out, base, other, arm, conditions):
    rows = out['paired'].get(f'{other} against {base}', {})
    return sum(rows.get(f'{arm} {c}', {}).get('gains', 0) - rows.get(f'{arm} {c}', {}).get('losses', 0)
               for c in conditions)


def bars(out, cand, base, rule_base=None, allowance=50):
    """The registered bars of 0611 for `cand` against `base`; with
    `rule_base`, also the rule's gain of `cand` over `rule_base` (the
    secondary R over C)."""
    r = {}
    right, n = right_of(out, cand, 'present', 'needle-skip-2s')
    r['K1a midpoint needle skip: right on 60% or more'] = (f'{right}/{n}', n > 0 and right >= 0.6 * n)
    lr, ln = right_of(out, 'ladder', 'present', 'needle-skip-2s')
    if ln and ln != n:
        sys.exit('the ladder did not search every midpoint needle skip of the present arm')
    pts = 100 * (right - lr) / max(n, 1)
    r['K1b midpoint needle skip: 10 points or more above the ladder'] = (
        f'{pts:+.1f}' if ln else 'not measured', bool(ln) and pts >= 10)
    for c in ('cue+64b-at15s', 'loop8bx2-at15s'):
        g = net(out, base, cand, 'present', [c])
        q = right_of(out, base, 'present', c)[1]
        r[f'K1c {c}: 20 points or more over the base'] = (f'{g:+d} of {q}', g >= 0.2 * q)
    losses = sum(v['losses'] for v in out['paired'].get(f'{cand} against {base}', {}).values())
    cc, bc = right_of(out, cand, 'present', 'control')[0], right_of(out, base, 'present', 'control')[0]
    r['K2 no query the base answers is lost; control at least the base'] = (
        f'{losses} lost; control {cc} against {bc}', losses == 0 and cc >= bc)
    new = out['new wrong'].get(f'{cand} against {base}', [])
    stranger = [w for w in new if w['group'] == 'd' and not w['recorded']]
    absent = out['new on the absent arm'].get(f'{cand} against {base}', [])
    a_strangers = [w for w in stranger if w['arm'] == 'absent']
    r['K3 no new confident pair on the absent arm without a record of shared audio'] = (
        f'{len(a_strangers)} (every new pair there: {len(absent)})', not a_strangers)
    d = {(w['played'], w['asset']) for w in stranger if not w['inherited']}
    r['K4 no new group (d) recording-file pair without a record, not inherited'] = (len(d), not d)
    rel = [w for w in new if w['recorded']]
    r[f'K5 new relatives ((c) or recorded (d)) query-file pairs, inherited included, at most {allowance}'] = (
        len(rel), len(rel) <= allowance)
    r['strict count: every new (c) or (d) query-file pair (reported)'] = (len(new), None)
    if rule_base:
        g = net(out, rule_base, cand, 'present', RULE_CONDITIONS)
        r[f'K1d the rule: at least +33 over {rule_base} on the five damaged conditions'] = (f'{g:+d}', g >= 33)
    return {k: {'value': v, 'holds': ok} for k, (v, ok) in r.items()}


def summary(out):
    """Per comparison: net gains by arm and condition, and the new (c) and
    (d) pairs: query-file pairs, recording-file pairs, those with no
    record of shared audio, and those not inherited from the base's
    control."""
    s = {}
    for key, rows in out['paired'].items():
        s[key] = {'net by condition': {c: r['gains'] - r['losses'] for c, r in rows.items()},
                  'losses': sum(r['losses'] for r in rows.values())}
    for key, new in out['new wrong'].items():
        d = s.setdefault(key, {})
        for label, ws in (('group c', [w for w in new if w['group'] == 'c']),
                          ('group d recorded', [w for w in new if w['group'] == 'd' and w['recorded']]),
                          ('group d no record', [w for w in new if w['group'] == 'd' and not w['recorded']])):
            d[f'{label} query-file pairs'] = len(ws)
            d[f'{label} recording-file pairs'] = len({(w['played'], w['asset']) for w in ws})
            d[f'{label} not inherited, query-file pairs'] = sum(1 for w in ws if not w['inherited'])
    return s


def print_table(out):
    print(out['panel'], out['recordings'])
    for key, d in out['table'].items():
        cells = '  '.join(f"{s} {v['right']}/{v['queries']}"
                          + ''.join(f" {g[-1]}{v[g]}" for g in ('group c', 'group d') if v.get(g))
                          for s, v in d.items())
        print(f'{key:32} {cells}')
    for key, v in out['summary'].items():
        print(key, json.dumps({k: x for k, x in v.items() if k != 'net by condition'}))
        net = {c: n for c, n in v.get('net by condition', {}).items() if n}
        if net:
            print('   net', net)
    for key, new in out['new wrong'].items():
        for w in new:
            if not w['inherited'] or not w['recorded']:
                print('  NEW', key, w['group'], 'recorded' if w['recorded'] else 'NO RECORD',
                      'inherited' if w['inherited'] else 'new', w['how'], w['render'], '->', w['asset'])
    for key, b in out.get('bars', {}).items():
        print('bars,', key)
        for k, v in b.items():
            mark = '     ' if v['holds'] is None else ('holds' if v['holds'] else 'FAILS')
            print(f"  {mark}  {k}: {v['value']}")


# Generated mixes at 262 tracks.

def mix_label(render):
    # A kind other than `short` renders into `<kind>-seed-<seed>/`.
    m = re.search(r'/((?:[a-z]+-)?seed-\d+)/(mix-\d+)\.mp3$', render or '')
    return f'{m.group(1)}/{m.group(2)}' if m else None


def mix_rows(name, r, chains, lines, rule, pool, prefix):
    """Per mix: its confident entries (asset, spans, how); a pooled play
    keeps its two supported spans, without the time between them."""
    mixes = {m['mix']['name']: m for m in r['mixes']}
    named = {}
    if chains is None:
        # The ladder's default matcher: 240 hits in 3 windows.
        if r.get('invariant'):
            sys.exit(f'{name}: not a ladder report')
        for k, m in mixes.items():
            named[k] = [(d['asset'], [(d['start_seconds'], d['end_seconds'])], 'ladder')
                        for d in m['detections'] if d['windows'] >= 3 and d['hits'] >= 240]
        return named, None
    q = re.search(r'at quota (\d+) ', r['invariant']['rule'])
    if not q or not r['invariant']['rule'].startswith('confident: A58 or T3-44'):
        sys.exit(f'{name}: not under the union')
    quota = int(q.group(1))

    def keyed(path, what):
        out = {}
        for c in bk.read_lines(path):
            key = mix_label(c['label'])
            if key is None or not c['label'].startswith(prefix):
                sys.exit(f'{name}: a {what} line of another render: {c["label"]}')
            if key in out:
                sys.exit(f'{name}: two {what} lines for {key}')
            out[key] = c
        return out

    chain = keyed(chains, 'chain')
    lined = keyed(lines, 'break') if pool else {}
    if len(chain) != len(mixes) or (pool and len(lined) != len(mixes)):
        sys.exit(f'{name}: the chain or break lines do not hold one line per mix')
    for k, m in mixes.items():
        kind = '' if r.get('kind', 'short') == 'short' else f"{r['kind']}-"
        key = f"{kind}seed-{r['seed']}/{k}"
        c = chain.get(key)
        if c is None:
            sys.exit(f'{name}: no chain line for {key}')
        traced = [(t['asset'], t['hits'], t['start_seconds'], t['end_seconds']) for t in c['detections']]
        reported = [(d['asset'], d['hits'], d['start_seconds'], d['end_seconds']) for d in m['detections']]
        if traced != reported:
            sys.exit(f'{name}: the chain line of {key} does not hold the report\'s detections')
        dets = [{'asset': t['asset'], 'span': (t['start_seconds'], t['end_seconds']),
                 'confident': confident(rule, [x[1] for x in t['lines']], quota)}
                for t in c['detections']]
        rows = [(d['asset'], [d['span']], 'rule') for d in dets if d['confident']]
        if pool:
            b = lined.get(key)
            if b is None or b['quota'] != quota:
                sys.exit(f'{name}: no break line for {key}')
            spans = defaultdict(list)
            for d in dets:
                if d['confident']:
                    spans[d['asset']].append(d['span'])
            for asset, ls in b['lines'].items():
                stage, info = bk.pooled([bk.Line(x) for x in ls], quota, bk.RULE, spans.get(asset, ()))
                if stage == 'pass':
                    rows.append((asset, [tuple(x) for x in info['spans']], 'pool'))
        named[k] = rows
    return named, quota


def cmd_mixes(args):
    """Per system: plays of indexed files found confidently, the seconds
    of those plays that confident entries of the played file's cluster
    cover, and confident entries that no play of their cluster overlaps
    (wrong entries), with their seconds; a same-title credit (ADR 0022)
    counts as found and is counted apart."""
    of, _ = ql.load_clusters([os.path.join(ROOT, ql.CORPUS_CLUSTERS)])
    titles = npn.cluster_links(npn.same_title_pairs(npn.SAME_TITLES), of)
    out = {}
    truth = None
    for spec in args.system:
        if spec.startswith('ladder='):
            name, report, chains, lines, rule, pool = 'ladder', spec[7:], None, None, None, False
        else:
            s = read_system(spec)
            name, report, chains, lines, rule, pool = (s['name'], s['report'], s['chains'],
                                                       s['lines'], s['rule'], s['pool'])
        r = ql.read_json(report)
        plays = {m['mix']['name']: m['mix']['plays'] for m in r['mixes']}
        if truth is None:
            truth = plays
        elif plays != truth:
            sys.exit(f'{name}: other mixes than the first system\'s')
        named, quota = mix_rows(name, r, chains, lines, rule, pool, args.prefix)
        res = Counter()
        wrong_rows = []
        for k, ps in truth.items():
            rows = named[k]
            for p in ps:
                if p.get('held_out'):
                    continue
                c = ql.cluster_of(of, p['asset'])
                window = (p['start_seconds'], p['end_seconds'])
                res['plays'] += 1
                res['play seconds'] += window[1] - window[0]
                for credit in ('cluster', 'title'):
                    ok = ((lambda x: x == c) if credit == 'cluster'
                          else (lambda x: x == c or x in titles.get(c, ())))
                    cover = [(max(a, window[0]), min(b, window[1]))
                             for asset, spans, _ in rows if ok(ql.cluster_of(of, asset)) for a, b in spans]
                    cover = [(a, b) for a, b in cover if b > a]
                    if cover:
                        res['plays found' + ('' if credit == 'cluster' else ', same titles credited')] += 1
                        if credit == 'cluster':
                            res['confident seconds'] += bk.overlap(window, cover)
            for asset, spans, how in rows:
                c = ql.cluster_of(of, asset)
                hit = [p for p in ps if any(min(b, p['end_seconds']) > max(a, p['start_seconds']) for a, b in spans)]
                if any(ql.cluster_of(of, p['asset']) == c for p in hit):
                    continue
                if any(c in titles.get(ql.cluster_of(of, p['asset']), ()) for p in hit):
                    res['same-title entries'] += 1
                    continue
                res['wrong entries'] += 1
                res['wrong seconds'] += sum(b - a for a, b in spans)
                wrong_rows.append({'mix': k, 'asset': asset, 'spans': spans, 'how': how})
        # The report's own count of plays found confidently, beside ours.
        res['plays confident by the report'] = sum(1 for m in r['mixes'] for p in m['score']['plays']
                                                   if p['level'] == 'confident' and not p['truth'].get('held_out'))
        out[name] = {'counts': dict(res), 'wrong': wrong_rows, 'quota': quota, 'rule': rule, 'pool': pool}
        print(name, {k: round(v, 1) for k, v in res.items()})
        for w in wrong_rows:
            print('   wrong', w)
    with open(args.out, 'w') as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
        f.write('\n')


def cmd_scan(args):
    """A development mix's scan (as `breaks.py mixes`): the confident
    detections a system names beyond the union's, by its rule or by
    pooling, each marked `credited` when a detection the scan credits to
    the tracklist (one not among its false candidates) of the same file
    overlaps it."""
    s = read_system(args.system)
    report = ql.read_json(s['report'])
    m = re.match(r'confident: A58 or T3-44 at quota (\d+) ', report['rule'])
    if not m:
        sys.exit(f'the report is not under the union: {report["rule"]}')
    quota = int(m.group(1))
    (chain,) = bk.read_lines(s['chains'])
    if len(chain['detections']) != len(report['detections']):
        sys.exit('the chain line does not hold the report\'s detections')
    lined = None
    if s['pool']:
        (lined,) = bk.read_lines(s['lines'])
        if lined['label'] != chain['label'] or lined['quota'] != quota:
            sys.exit('the break line is not of the chain line\'s search at this quota')
    false = {(d['asset'], d['start_seconds'], d['end_seconds']) for d in report['false_candidates']}
    credited = defaultdict(list)
    union = defaultdict(list)
    spans = defaultdict(list)
    added = []
    for d, traced in zip(report['detections'], chain['detections']):
        if (traced['asset'], traced['hits'], traced['windows'], traced['start_seconds'],
                traced['end_seconds']) != (d['asset'], d['hits'], d['windows'],
                                           d['start_seconds'], d['end_seconds']):
            sys.exit(f'the chain names {traced["asset"]}, the report {d["asset"]}')
        hits = [x[1] for x in traced['lines']]
        if confident('U', hits, quota) != d['confident']:
            sys.exit(f'the report\'s confidence of {d["asset"]} is not the union\'s')
        span = (d['start_seconds'], d['end_seconds'])
        if d['confident']:
            union[d['asset']].append(span)
        if confident(s['rule'], hits, quota):
            spans[d['asset']].append(span)
            if not d['confident']:
                added.append(('rule', d['asset'], *span, bk.scaled(d['hits'], quota)))
        if (d['asset'], *span) not in false:
            credited[d['asset']].append(span)
    if lined is not None:
        for asset, rows in lined['lines'].items():
            stage, info = bk.pooled([bk.Line(r) for r in rows], quota, bk.RULE, spans.get(asset, ()))
            if stage == 'pass':
                added.append(('pool', asset, info['spans'][0][0], info['spans'][1][1], info['total']))
    out = {'set': report['set'], 'system': s, 'quota': quota,
           'identified by U': report['identified'], 'referenced': report['referenced'],
           'added': [{'how': how, 'asset': a, 'start_seconds': lo, 'end_seconds': hi,
                      'scaled_hits': round(h, 1),
                      'credited': any(x < hi and lo < y for x, y in credited.get(a, ())),
                      'beside a confident detection of the file under U':
                          any(x < hi and lo < y for x, y in union.get(a, ()))}
                     for how, a, lo, hi, h in sorted(added)]}
    with open(args.out, 'w') as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
        f.write('\n')
    print(out['set'], s['name'], 'U identified', out['identified by U'], 'of', out['referenced'])
    for a in out['added']:
        print(f"  {a['how']:5} {'credited' if a['credited'] else 'NOT CREDITED'} "
              f"{a['start_seconds']:7.1f}-{a['end_seconds']:7.1f} {a['scaled_hits']:6.1f} {a['asset']}")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    sub = parser.add_subparsers(dest='command', required=True)
    p = sub.add_parser('score')
    p.add_argument('panel')
    p.add_argument('out')
    p.add_argument('--system', action='append', required=True,
                   help='NAME=REPORT,CHAINS[,LINES]:RULE[+pool]')
    p.add_argument('--ladder')
    p.add_argument('--ladder-panel', help='the panel file the ladder searched (its present arm)')
    p.add_argument('--pair', action='append', default=[], help='BASE:OTHER, paired and new wrong')
    p.add_argument('--bars', action='append', default=[],
                   help="CANDIDATE:BASE[:RULE_BASE[:ALLOWANCE]], 0611's bars")
    p.add_argument('--sha256', default=None, help='the registered panel digest (a prefix)')
    p.add_argument('--free-rule', action='store_true',
                   help='seen panels only: accept a run under another rule (the union read from the chains)')
    p = sub.add_parser('mixes')
    p.add_argument('out')
    p.add_argument('--system', action='append', required=True,
                   help='NAME=REPORT,CHAINS[,LINES]:RULE[+pool], or ladder=REPORT')
    p.add_argument('--prefix', required=True,
                   help="the renders' directory, which every chain and break line's label must start with")
    p = sub.add_parser('scan')
    p.add_argument('system', help='NAME=REPORT,CHAINS[,LINES]:RULE[+pool]')
    p.add_argument('out')
    args = parser.parse_args(argv)
    {'score': cmd_score, 'mixes': cmd_mixes, 'scan': cmd_scan}[args.command](args)


if __name__ == '__main__':
    main()
