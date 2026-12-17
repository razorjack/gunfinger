#!/usr/bin/env python3
"""Session 134: what the second grid of windows costs in related versions
named, and whether a lower threshold buys the same brief plays
(docs/brief-134.md; experiments 0760-0769).

The cost of a rule is the number of queries of the shared panels'
development halves, played file left out (419 queries, 22 recordings in
nine families), on which a related-role detection passes it
(`equal_cost.py`). A system with a second grid passes a query when a
detection of either grid passes the rule on its own: the two grids' hits
are never added.

- L at H: the ladder's first grid, H hits in at least 3 windows (240 its
  own rule). L+2 at H: a detection of the first grid or of the second
  (a 5 s lead, `--ladder-second-grid`) at H hits in 3 windows.
- B(15) (session 129's `short_plays.py`): a first-grid detection of 240
  hits whose query span is 15 s or more, in any number of windows.
- R at k: quota 40 under A 80+k hits in 3 windows or 3 windows of 10
  hits or more summing to 72+k (`equal_cost.py`); R+2 at k: R, or a
  detection of R's second grid (`--break-lines --second-grid`) passing
  the same rule.

`cost` reads session 134's searches of the shared panels (the first grid
again, checked against session 91's and session 105's saved reports
query by query, and both second grids) and writes each system's cost
curve, the queries and files the second grid adds, and the matched rules:
H* (the ladder without a grid lowered to L+2's cost at 240) and H2* (L+2
raised to the plain ladder's cost at 240), each with the spread of rules
when one family is left out of both sides; the same for R (k* lowering R
to R+2's cost, k2* raising R+2 to R's).

`score` reads session 129's registered panel (0712: 900 brief plays on
150 new recordings, 120 absent, 30 seen relatives), paired by query, at
the rules registered in 0760; session 132's stranger arms (0742) for the
lowered ladder; and session 134's search of session 130's pieces of 10,
15, 20 and 30 s with the ladder's second grid (seen).

    grid_cost.py cost OUT
    grid_cost.py score COST OUT [--reading trial]

Standard library only.
"""

import argparse
import hashlib
import json
import os
import sys
from collections import defaultdict

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import breaks as bk  # noqa: E402
import equal_cost as ec  # noqa: E402
import mix_pieces as mp  # noqa: E402
import nas_panel as npl  # noqa: E402
import query_ledger as ql  # noqa: E402
import rule_candidates as rc  # noqa: E402
import short_plays as sp  # noqa: E402
import window_rule as wr  # noqa: E402

ROOT = ql.ROOT
W = os.path.join(ROOT, 'work')
S134 = os.path.join(W, 's134')
LADDER_RULE = 240
LEAD = 5.0
B15_SPAN = 15.0
LADDER_GRID = ec.LADDER_GRID
K_GRID = ec.K_GRID
# R's second grid is written from 40 raw hits (`break_lines`): R+2 is read
# only at rules whose T3 total is at least that.
R2_FLOOR = 40
# The equivalence margin of the primary reading, in points (as 0720, 0740).
MARGIN = 5.0

NEW_LADDER = os.path.join(S134, 'w/reports/library-other')
NEW_R = os.path.join(S134, 'w/reports/engine-invariant/variant-query-dense+quota-40/library-other')
LINES = os.path.join(S134, 'lines')
SHARED_CLUSTERS = (os.path.join(S134, 'w/reports/duplicate-clusters.json'),
                   os.path.join(S134, 'w/reports/library-other/duplicate-clusters.json'))

PANEL_129 = {
    'panel': 's129/panels/s129-panel-seed-2291.json',
    'ladder': 's129/panel/reports/library-nas-dnb-peaks/panel-s129-panel-seed-2291.json',
    'ladder_grid': 's129/panel/lines/ladder-grid.jsonl',
    'report': ('s129/panel/reports/engine-invariant/variant-query-dense+quota-40/library-nas-dnb-peaks/'
               'panel-s129-panel-seed-2291.json'),
    'chains': 's129/panel/chains/r.jsonl',
    'lines': 's129/panel/lines/r.jsonl',
}
PIECES = {
    'plan': 's134/pieces/mix-pieces-seed-2300-short.json',
    'report': 's134/pieces/reports/library-nas-dnb-peaks/pieces-mix-pieces-seed-2300-short.json',
    'grid': 's134/lines/ladder-pieces.jsonl',
    'saved_plan': ec.PIECES['plan'],
    'saved': ec.PIECES['L'],
}


# --- rules -------------------------------------------------------------------

def ladder_at(h):
    return lambda d: d['windows'] >= 3 and d['hits'] >= h


def b15(d):
    return d['hits'] >= LADDER_RULE and d['end_seconds'] - d['start_seconds'] >= B15_SPAN


def r_at(k):
    rule = ec.raised(k)
    return lambda d: ec.r_passes(rule, d)


# A system: which grids it reads and the test on one detection of them.
def system(name, x):
    if name == 'L':
        return (1,), ladder_at(x)
    if name == 'L+2':
        return (1, 2), ladder_at(x)
    if name == 'B15':
        return (1,), b15
    if name == 'L|B15':
        return (1,), lambda d: ladder_at(x)(d) or b15(d)
    if name == 'L+2|B15':
        return (1, 2), lambda d, f=ladder_at(x): f(d) or (d['grid'] == 1 and b15(d))
    if name == 'R':
        return (1,), r_at(x)
    if name == 'R+2':
        return (1, 2), r_at(x)
    sys.exit(f'no system {name}')


def passes(name, x, dets, role_ok):
    grids, test = system(name, x)
    return any(d['grid'] in grids and role_ok(d) and test(d) for d in dets)


# --- the cost ------------------------------------------------------------------

class Roles:
    """Each scenario's played and related files as `shared.rs` makes them:
    a file's duplicate cluster and the scenario's listed files."""

    def __init__(self, cluster_files):
        self.cluster = {}
        for path in cluster_files:
            for group in ql.read_json(path)['duplicates']:
                for f in group:
                    self.cluster.setdefault(f, set()).update(group)

    def recording(self, f, also):
        return self.cluster.get(f, {f}) | set(also)

    def of(self, scenario, asset, partner=None):
        if asset in self.recording(scenario['played'], scenario.get('played_recording', [])):
            return 'played'
        if asset in self.recording(scenario['related'], scenario.get('related_recording', [])):
            return 'related'
        if partner and asset in self.cluster.get(partner['file'], {partner['file']}):
            return 'partner'
        return 'other'


def keyed_left_out(report):
    return {q['query']: q for q in report['results'] if q['index'] == 'played left out'}


def same_dets(a, b, fields):
    return [tuple(d[f] for f in fields) for d in a] == [tuple(d[f] for f in fields) for d in b]


def ladder_queries(roles):
    """The 419 queries with both grids of the ladder, each detection with
    its role and grid; the first grid checked against session 91's report
    and the grid lines against the new report."""
    fam = ec.families()
    out = []
    for name in rc.SHARED:
        saved = keyed_left_out(ql.read_json(os.path.join(ec.SHARED_RUNS['L'], 'library-other', name + '.json')))
        new_report = ql.read_json(os.path.join(NEW_LADDER, name + '.json'))
        if {q['index'] for q in new_report['results']} != {'played left out'}:
            sys.exit(f'{name}: the new ladder report holds another index')
        new = keyed_left_out(new_report)
        if list(new) != list(saved):
            sys.exit(f'{name}: the new ladder report holds other queries than session 91\'s')
        plan = ql.read_json(os.path.join(ql.REPO, 'docs/panels', name + '.json'))
        scenarios, partner = {s['name']: s for s in plan['scenarios']}, plan.get('blend_partner')
        lines = {}
        for line in bk.read_lines(os.path.join(LINES, f'ladder-{name}.jsonl')):
            stem = os.path.splitext(os.path.basename(line['label']))[0]
            if stem in lines:
                sys.exit(f'{name}: two grid lines for {stem}')
            lines[stem] = line
        for qname, q in saved.items():
            n = new[qname]
            if not same_dets(q['detections'], n['detections'], ('asset', 'hits', 'windows', 'level', 'role')):
                sys.exit(f'{qname}: the first grid differs from session 91\'s')
            line = lines.get(qname)
            if line is None or line['lead_seconds'] != LEAD:
                sys.exit(f'{qname}: no grid line led by {LEAD} s')
            if [(d['asset'], d['hits'], d['windows'], d['confident']) for d in line['first']] != \
                    [(d['asset'], d['hits'], d['windows'], d['level'] == 'confident') for d in n['detections']]:
                sys.exit(f'{qname}: the grid line\'s first grid is not the report\'s')
            s = scenarios[q['scenario']]
            dets = []
            for d in n['detections']:
                if roles.of(s, d['asset'], partner) != d['role']:
                    sys.exit(f'{qname}: the derived role of {d["asset"]} is not the report\'s')
                if (d['level'] == 'confident') != ladder_at(LADDER_RULE)(d):
                    sys.exit(f'{qname}: a level is not 240 hits in 3 windows')
                dets.append(dict(grid=1, role=d['role'], asset=d['asset'], hits=d['hits'], windows=d['windows'],
                                 start_seconds=d['start_seconds'], end_seconds=d['end_seconds']))
            for d in line['second']:
                dets.append(dict(grid=2, role=roles.of(s, d['asset'], partner), asset=d['asset'], hits=d['hits'],
                                 windows=d['windows'], start_seconds=d['start_seconds'],
                                 end_seconds=d['end_seconds']))
            out.append(dict(panel=name, query=qname, scenario=q['scenario'], family=fam[q['scenario']], dets=dets))
        if set(lines) != set(saved):
            sys.exit(f'{name}: the grid lines are not one per query')
    return out


def invariant_queries(roles):
    """R's 419 queries: the first grid from session 105's report and
    chains (`equal_cost.invariant_shared`), checked against the new run's
    report, and the second grid from the new break lines."""
    first = ec.invariant_shared(*ec.SHARED_RUNS['R'])
    by = {(q['panel'], q['query']): q for q in first}
    out = []
    for name in rc.SHARED:
        new = keyed_left_out(ql.read_json(os.path.join(NEW_R, name + '.json')))
        saved = keyed_left_out(ql.read_json(os.path.join(ec.SHARED_RUNS['R'][0], 'library-other', name + '.json')))
        if list(new) != list(saved):
            sys.exit(f'{name}: the new R report holds other queries than session 105\'s')
        plan = ql.read_json(os.path.join(ql.REPO, 'docs/panels', name + '.json'))
        scenarios, partner = {s['name']: s for s in plan['scenarios']}, plan.get('blend_partner')
        lines = {}
        for line in bk.read_lines(os.path.join(LINES, f'r-{name}.jsonl')):
            stem = os.path.splitext(os.path.basename(line['label']))[0]
            if stem in lines:
                sys.exit(f'{name}: two break lines for {stem}')
            lines[stem] = line
        if set(lines) != set(saved):
            sys.exit(f'{name}: the break lines are not one per query')
        for qname, q in saved.items():
            if not same_dets(q['detections'], new[qname]['detections'], ('asset', 'hits', 'windows', 'level', 'role')):
                sys.exit(f'{qname}: R\'s first grid differs from session 105\'s')
            line = lines[qname]
            second = line.get('second_grid')
            if second is None or second['offset_seconds'] != LEAD or line['quota'] != ec.QUOTA:
                sys.exit(f'{qname}: no second grid moved {LEAD} s at quota {ec.QUOTA}')
            s = scenarios[q['scenario']]
            base = by[(name, qname)]
            dets = [dict(d, grid=1) for d in base['dets']]
            for d in second['detections']:
                dets.append(dict(grid=2, role=roles.of(s, d['asset'], partner), asset=d['asset'],
                                 lines=[x[1] for x in d['lines']], hits=d['hits'], windows=d['windows']))
            out.append(dict(panel=name, query=qname, scenario=q['scenario'], family=base['family'], dets=dets))
    return out


def cost_of(queries, name, x, without=None):
    related = lambda d: d['role'] == 'related'
    return sum(passes(name, x, q['dets'], related) for q in queries if q['family'] != without)


def matched(qs, fixed, x_fixed, moving, grid, fams):
    """The first rule of `grid` (lowest threshold first) at which `moving`
    names no more related versions than `fixed` at `x_fixed`, on every
    family and with each family left out of both sides."""
    def first(without):
        target = cost_of(qs, fixed, x_fixed, without)
        for x in grid:
            if cost_of(qs, moving, x, without) <= target:
                return x
        return None
    full = first(None)
    left = {f: first(f) for f in fams}
    if full is None or None in left.values():
        sys.exit(f'{moving}: no rule of the grid matches {fixed} at {x_fixed}')
    return {'full': full, 'families_left_out': left,
            'spread': [min([full, *left.values()]), max([full, *left.values()])],
            'cost': cost_of(qs, moving, full), 'target': cost_of(qs, fixed, x_fixed)}


def added(qs, base, plus, x):
    """Query-file pairs `plus` at `x` names as related and `base` does
    not (a file `base` already names on that query is not added), with
    the strongest detection that does it; `new_query` marks the queries
    `base` names no related version on."""
    related = lambda d: d['role'] == 'related'
    out = []
    grids, test = system(plus, x)
    bgrids, btest = system(base, x)
    for q in qs:
        named_base = {d['asset'] for d in q['dets'] if d['grid'] in bgrids and related(d) and btest(d)}
        files = defaultdict(list)
        for d in q['dets']:
            if d['grid'] in grids and related(d) and test(d) and d['asset'] not in named_base:
                files[d['asset']].append(d)
        for asset, ds in sorted(files.items()):
            d = max(ds, key=lambda d: d['hits'])
            out.append(dict(panel=q['panel'], query=q['query'], family=q['family'], asset=asset,
                            grid=d['grid'], hits=d['hits'], windows=d['windows'], new_query=not named_base))
    return out


def cmd_cost(args):
    roles = Roles(SHARED_CLUSTERS)
    lq = ladder_queries(roles)
    iq = invariant_queries(roles)
    if [(q['panel'], q['query']) for q in lq] != [(q['panel'], q['query']) for q in iq]:
        sys.exit('the two engines\' queries differ')
    fams = sorted({q['family'] for q in lq})
    out = {'queries': len(lq), 'families': {f: sum(q['family'] == f for q in lq) for f in fams}}
    own = {'L': cost_of(lq, 'L', LADDER_RULE), 'L+2': cost_of(lq, 'L+2', LADDER_RULE),
           'B15': cost_of(lq, 'B15', LADDER_RULE), 'L|B15': cost_of(lq, 'L|B15', LADDER_RULE),
           'L+2|B15': cost_of(lq, 'L+2|B15', LADDER_RULE),
           'R': cost_of(iq, 'R', 0), 'R+2': cost_of(iq, 'R+2', 0)}
    if own['L'] != 105 or own['R'] != 181:
        sys.exit(f'the own rules do not reproduce 0740 (ladder {own["L"]}, R {own["R"]})')
    out['own'] = own
    out['by_family'] = {f: {s: cost_of([q for q in (lq if s[0] != 'R' else iq) if q['family'] == f], s,
                                       LADDER_RULE if s[0] != 'R' else 0)
                            for s in ('L', 'L+2', 'R', 'R+2')} for f in fams}
    out['added'] = {'L+2': added(lq, 'L', 'L+2', LADDER_RULE), 'R+2': added(iq, 'R', 'R+2', 0),
                    'L|B15': added(lq, 'L', 'L|B15', LADDER_RULE)}
    out['matched'] = {
        'H*: L lowered to L+2 at 240': matched(lq, 'L+2', LADDER_RULE, 'L', LADDER_GRID, fams),
        'H2*: L+2 raised to L at 240': matched(lq, 'L', LADDER_RULE, 'L+2', LADDER_GRID, fams),
        'k*: R lowered to R+2 at 0': matched(iq, 'R+2', 0, 'R', K_GRID, fams),
        'k2*: R+2 raised to R at 0': matched(iq, 'R', 0, 'R+2', range(0, K_GRID[-1] + 1), fams),
    }
    out['curve'] = {s: {h: cost_of(lq, s, h) for h in LADDER_GRID} for s in ('L', 'L+2', 'L|B15', 'L+2|B15')}
    out['curve'] |= {'R': {k: cost_of(iq, 'R', k) for k in K_GRID},
                     'R+2': {k: cost_of(iq, 'R+2', k) for k in K_GRID if ec.raised(k)[1] >= R2_FLOOR}}
    ec.dump(out, args.out)
    print(f"queries {out['queries']}; own rules {own}")
    for name, m in out['matched'].items():
        print(f"{name}: {m['full']} (names {m['cost']}, target {m['target']}), spread {m['spread']}")
    for s, rows in out['added'].items():
        print(f"{s} adds {len(rows)} query-file pairs on {len({(r['panel'], r['query']) for r in rows})} queries, "
              f"{len({(r['panel'], r['query']) for r in rows if r['new_query']})} of them newly named")
        for r in rows:
            print(f"  {r['panel']} {r['query']} [{r['family']}] new {r['new_query']} grid {r['grid']}: {r['hits']} hits, "
                  f"{r['windows']} windows, {r['asset']}")


# --- session 129's panel ---------------------------------------------------------

def panel_rows(ctx):
    """0712's 2,100 queries: every detection of either engine on either
    grid with its group, read and checked as `short_plays.py panel` does."""
    path = lambda k: os.path.join(W, PANEL_129[k])
    panel = ql.read_json(path('panel'))
    digest = ec.sha256_of(path('panel'))
    lr, ir = ql.read_json(path('ladder')), ql.read_json(path('report'))
    sp.check_queries(lr, panel, digest, 'ladder')
    sp.check_queries(ir, panel, digest, 'invariant')
    sp.check_ladder(lr)
    sp.check_r(ir)
    lgrid = sp.by_label(bk.read_lines(path('ladder_grid')), 'ladder grid')
    chains = sp.by_label(wr.chains(path('chains')), 'chain')
    lined = sp.by_label(bk.read_lines(path('lines')), 'break')
    renders = [q['render'] for q in lr['queries']]
    if renders != [q['render'] for q in ir['queries']]:
        sys.exit('the two reports searched other renders')
    for what, rows in (('ladder grid', lgrid), ('chain', chains), ('break', lined)):
        if set(rows) != set(renders):
            sys.exit(f'the {what} lines are not one per render')
    rows = []
    for lq, iq in zip(lr['queries'], ir['queries']):
        render = lq['render']
        e = panel['excerpts'][lq['number']]
        m = sp.AMID.match(lq['condition'])
        if lq['condition'] != 'control' and not m:
            sys.exit(f'{render}: a condition outside brief 129\'s')
        # Checks the grid line against the report, and the chains against R.
        sp.query_systems(lq, iq, lgrid[render], chains[render], lined[render])
        dets = {'L': [], 'R': []}
        for grid, ds in ((1, lgrid[render]['first']), (2, lgrid[render]['second'])):
            for d in ds:
                if d['confident'] != ladder_at(LADDER_RULE)(d):
                    sys.exit(f'{render}: a ladder level is not 240 hits in 3 windows')
                dets['L'].append(dict(grid=grid, asset=d['asset'], hits=d['hits'], windows=d['windows'],
                                      start_seconds=d['start_seconds'], end_seconds=d['end_seconds']))
        for grid, ds in ((1, chains[render]['detections']), (2, lined[render]['second_grid']['detections'])):
            for d in ds:
                dets['R'].append(dict(grid=grid, asset=d['asset'], hits=d['hits'], windows=d['windows'],
                                      lines=[x[1] for x in d['lines']]))
        for ds in dets.values():
            for d in ds:
                d['group'], d['via_partner'] = npl.group_of(d['asset'], e, bool(m), ctx.of, ctx.titles,
                                                            ctx.documented)
                d['measured'] = 'measured' in ctx.related.get(e['cluster'], {}).get(
                    ql.cluster_of(ctx.of, d['asset']), ())
        rows.append(dict(render=render, arm=e['arm'], cluster=e['cluster'], asset=e['asset'],
                         condition=lq['condition'], seconds=int(m.group(1)) if m else 30,
                         join=m.group(2) if m else 'intact', dets=dets))
    return rows


def engine_of(name):
    return 'R' if name.startswith('R') else 'L'


def right(row, name, x):
    return passes(name, x, row['dets'][engine_of(name)], lambda d: d['group'] in ('a', 'b'))


def paired(rows, a, b):
    """b - a over the rows, paired, by length and join and in all: counts,
    only-one counts, the difference in points with its 95% interval over
    recordings, and the recordings each only-one count rests on."""
    groups = defaultdict(list)
    for r in rows:
        groups[f"{r['seconds']} s {r['join']}"].append(r)
        groups[f"{r['seconds']} s"].append(r)
        groups[r['join']].append(r)
        groups['all'].append(r)
    out = {}
    for g, rs in groups.items():
        x = [right(r, *a) for r in rs]
        y = [right(r, *b) for r in rs]
        out[g] = {'queries': len(rs), 'a': sum(x), 'b': sum(y),
                  'only_a': sum(p and not q for p, q in zip(x, y)),
                  'only_b': sum(q and not p for p, q in zip(x, y)),
                  'only_a_recordings': len({r['cluster'] for r, p, q in zip(rs, x, y) if p and not q}),
                  'only_b_recordings': len({r['cluster'] for r, p, q in zip(rs, x, y) if q and not p}),
                  'recordings': len({r['cluster'] for r in rs}),
                  'b_minus_a': ec.boot_diff(x, y, [r['cluster'] for r in rs])}
    return out


def reading(diff):
    """0760's reading of the primary difference (points, interval)."""
    if diff['points'] >= MARGIN and diff['low'] > 0:
        return 'favours the grid'
    if diff['points'] <= -MARGIN and diff['high'] < 0:
        return 'favours the lower threshold'
    if diff['low'] >= -MARGIN and diff['high'] <= MARGIN:
        return 'no difference'
    return 'inconclusive'


def errors(rows, name, x, arms):
    """Confident detections of groups (c), (d) and the surroundings'
    undocumented copies (partner), as recording-file and query-file
    pairs, named."""
    grids, test = system(name, x)
    rec, named = defaultdict(set), []
    for r in rows:
        if r['arm'] not in arms:
            continue
        seen = set()
        for d in r['dets'][engine_of(name)]:
            if d['grid'] in grids and d['group'] in ('c', 'd', 'partner') and test(d) and d['asset'] not in seen:
                seen.add(d['asset'])
                rec[d['group']].add((r['cluster'], d['asset']))
                named.append(dict(render=r['render'], arm=r['arm'], cluster=r['cluster'], played=r['asset'],
                                  condition=r['condition'], asset=d['asset'], group=d['group'],
                                  grid=d['grid'], hits=d['hits'], windows=d['windows'], measured=d['measured']))
    return {'recording_file': {g: len(v) for g, v in sorted(rec.items())},
            'query_file': {g: sum(1 for n in named if n['group'] == g) for g in sorted(rec)},
            'named': named}


def strongest_d(rows, arm):
    """The strongest group (d) detection of each engine on each grid of
    an arm: the ladder's hits in 3 windows or more, R's reach (k)."""
    out = {}
    for engine in ('L', 'R'):
        for grid in (1, 2):
            best = None
            for r in rows:
                if r['arm'] != arm:
                    continue
                for d in r['dets'][engine]:
                    if d['grid'] != grid or d['group'] != 'd':
                        continue
                    if engine == 'L':
                        v = d['hits'] if d['windows'] >= 3 else None
                    else:
                        v = ec.r_reach(d)
                    if v is not None and (best is None or v > best[0]):
                        best = (v, r['render'], r['asset'], d['asset'], d['hits'], d['windows'])
            out[f'{engine} grid {grid}'] = best and dict(zip(
                ('value', 'render', 'played', 'asset', 'hits', 'windows'), best))
    return out


# --- the pieces -------------------------------------------------------------------

def pieces_judged(ctx):
    """Session 130's pieces of 10-30 s searched again with the ladder's
    second grid: the first grid checked against session 130's report, piece
    by piece (samples and detections); judged by `mix_pieces.judged`
    under any system."""
    plan = ql.read_json(os.path.join(W, PIECES['plan']))
    saved_plan = ql.read_json(os.path.join(W, PIECES['saved_plan']))
    if ec.sha256_of(os.path.join(W, PIECES['saved_plan'])) != mp.REGISTERED:
        sys.exit('the saved pieces plan is not session 130\'s registered plan')
    saved_pieces = {p['id']: p for m in saved_plan['mixes'] for p in m['pieces']}
    for m in plan['mixes']:
        for p in m['pieces']:
            if saved_pieces.get(p['id']) != p:
                sys.exit(f'piece {p["id"]} is not session 130\'s')
    report = mp.load_report(os.path.join(W, PIECES['report']), plan, ec.sha256_of(os.path.join(W, PIECES['plan'])),
                            'ladder')
    saved = {p['id']: p for p in mp.load_report(os.path.join(W, PIECES['saved']), saved_plan, mp.REGISTERED,
                                                'ladder')['pieces']}
    grid = sp.by_label(bk.read_lines(os.path.join(W, PIECES['grid'])), 'pieces grid')
    if set(grid) != {p['id'] for p in report['pieces']}:
        sys.exit('the pieces grid lines are not one per piece')
    fields = ('asset', 'hits', 'windows', 'confident', 'query_start_seconds', 'query_end_seconds')
    spanned = lambda ds: [(d['asset'], d['hits'], d['windows'], d['confident'],
                           round(d['start_seconds'], 6), round(d['end_seconds'], 6)) for d in ds]
    for p in report['pieces']:
        s = saved[p['id']]
        if p['samples_sha256'] != s['samples_sha256'] or not same_dets(p['detections'], s['detections'], fields):
            sys.exit(f'piece {p["id"]}: the first grid differs from session 130\'s')
        g = grid[p['id']]
        mine = [dict(d, start_seconds=d['query_start_seconds'], end_seconds=d['query_end_seconds'])
                for d in p['detections']]
        if g['lead_seconds'] != LEAD or spanned(g['first']) != spanned(mine):
            sys.exit(f'piece {p["id"]}: the grid line\'s first grid is not the report\'s')

    def judged(name, x):
        grids, test = system(name, x)
        pieces = []
        for p in report['pieces']:
            g = grid[p['id']]
            dets = [dict(d, grid=1) for d in g['first']] + [dict(d, grid=2) for d in g['second']]
            pieces.append(dict(p, detections=[dict(d, confident=d['grid'] in grids and test(d),
                                                   possible=False) for d in dets]))
        return mp.judged(plan, dict(report, pieces=pieces), ctx.groups)
    return judged


def pieces_table(judged, systems, lengths=(10, 15, 20, 30)):
    out = {}
    for label, (name, x) in systems.items():
        j = judged(name, x)
        row = {}
        for s in lengths:
            ones = [p for p in j.values() if p['class'] == 'one' and p['seconds'] == s]
            errs = defaultdict(set)
            for pid, p in j.items():
                if p['seconds'] == s:
                    for o in p['others']:
                        errs[o['group']].add((pid, o['asset']))
            row[str(s)] = {'one_track': len(ones), 'right': sum(p['right'] for p in ones),
                           'errors_piece_file': {g: len(v) for g, v in sorted(errs.items())},
                           'error_files': {g: sorted({a for _, a in v}) for g, v in sorted(errs.items())}}
        out[label] = row
    return out


# --- the score --------------------------------------------------------------------

def cmd_score(args):
    if ec.sha256_of(args.cost) != COST_SHA256:
        sys.exit(f'{args.cost} is not the registered cost')
    cost = ql.read_json(args.cost)
    m = cost['matched']
    h_star, h2_star = m['H*: L lowered to L+2 at 240']['full'], m['H2*: L+2 raised to L at 240']['full']
    k_star, k2_star = m['k*: R lowered to R+2 at 0']['full'], m['k2*: R+2 raised to R at 0']['full']
    ctx = ec.Context(args.reading)
    # Every input is read and checked before any count at a matched rule.
    rows = panel_rows(ctx)
    stranger_rows = {name: ec.panel_rows(name, ctx) for name in ec.STRANGER_PANELS}
    pieces = pieces_judged(ctx)
    brief = [r for r in rows if r['arm'] == 'present' and r['condition'] != 'control']
    if len(brief) != 900:
        sys.exit(f'{len(brief)} brief plays, not 900')
    if args.check:
        print(f'inputs read and checked: {len(rows)} panel queries, {len(brief)} brief plays, '
              f'stranger panels {sorted(stranger_rows)}; no count made')
        return
    h_spread = m['H*: L lowered to L+2 at 240']['spread']
    h2_spread = m['H2*: L+2 raised to L at 240']['spread']
    out = {'reading': args.reading, 'rules': {'H*': h_star, 'H2*': h2_star, 'k*': k_star, 'k2*': k2_star},
           'recordings': {arm: len({r['cluster'] for r in rows if r['arm'] == arm})
                          for arm in ('present', 'absent', 'relatives')}}
    # The registered comparisons (0760): (a, b) systems; b - a.
    comparisons = {
        'primary: L+2 at 240 against L at H*': (('L', h_star), ('L+2', LADDER_RULE)),
        'L+2 at 240 against L at H*, lenient end': (('L', h_spread[0]), ('L+2', LADDER_RULE)),
        'L+2 at H2* against L at 240': (('L', LADDER_RULE), ('L+2', h2_star)),
        'L+2 at H2*, strict end, against L at 240': (('L', LADDER_RULE), ('L+2', h2_spread[1])),
        'L+2 at 240 against L at 240 (0712)': (('L', LADDER_RULE), ('L+2', LADDER_RULE)),
        'L at H* against L at 240': (('L', LADDER_RULE), ('L', h_star)),
        'B15 against L at H*': (('L', h_star), ('B15', LADDER_RULE)),
        'L|B15 at 240 against L at H*': (('L', h_star), ('L|B15', LADDER_RULE)),
        'R+2 at its rule against R at k*': (('R', k_star), ('R+2', 0)),
        'R+2 at k2* against R at its rule': (('R', 0), ('R+2', k2_star)),
    }
    out['brief_plays'] = {name: paired(brief, a, b) for name, (a, b) in comparisons.items()}
    primary = out['brief_plays']['primary: L+2 at 240 against L at H*']['all']['b_minus_a']
    out['primary'] = dict(primary, reading=reading(primary))
    out['controls'] = {f'{n} {x}': sum(right(r, n, x) for r in rows if r['arm'] == 'present'
                                       and r['condition'] == 'control')
                       for n, x in (('L', LADDER_RULE), ('L', h_star), ('L+2', LADDER_RULE), ('L+2', h2_star),
                                    ('B15', LADDER_RULE), ('L|B15', LADDER_RULE), ('L+2|B15', LADDER_RULE),
                                    ('R', 0), ('R', k_star), ('R+2', 0), ('R+2', k2_star))}
    systems = {'L 240': ('L', LADDER_RULE), f'L {h_star}': ('L', h_star), 'L+2 240': ('L+2', LADDER_RULE),
               f'L+2 {h2_star}': ('L+2', h2_star), 'B15': ('B15', LADDER_RULE), 'L|B15 240': ('L|B15', LADDER_RULE),
               'L+2|B15 240': ('L+2|B15', LADDER_RULE), 'R 0': ('R', 0), f'R {k_star:+d}': ('R', k_star),
               'R+2 0': ('R+2', 0), f'R+2 {k2_star:+d}': ('R+2', k2_star)}
    out['errors'] = {label: {arm: errors(rows, n, x, (arm,)) for arm in ('present', 'absent', 'relatives')}
                     for label, (n, x) in systems.items()}
    out['strongest_d'] = {arm: strongest_d(rows, arm) for arm in ('absent', 'relatives')}
    # Session 132's arms (0742): the ladder's first grid only.
    out['stranger_arms_0742'] = {}
    for name, srows in stranger_rows.items():
        out['stranger_arms_0742'][name] = {
            arm: {f'L {h}': ec.others([r for r in srows['L'] if r['arm'] == arm], ec.passes_of('L', h))
                  for h in sorted({LADDER_RULE, h_star, h2_star})}
            for arm in ('absent', 'relatives')}
    out['stranger_155'] = {'hits': 155, 'H*': h_star, 'passes at H*': 155 >= h_star,
                           'ratio H* / 155': round(h_star / 155, 2)}
    out['pieces'] = pieces_table(pieces, {'L 240': ('L', LADDER_RULE), f'L {h_star}': ('L', h_star),
                                          'L+2 240': ('L+2', LADDER_RULE), f'L+2 {h2_star}': ('L+2', h2_star),
                                          'B15': ('B15', LADDER_RULE), 'L|B15 240': ('L|B15', LADDER_RULE),
                                          'L+2|B15 240': ('L+2|B15', LADDER_RULE)})
    # Step 4: curves of brief plays against the shared cost at each rule.
    hs = sorted({60, 80, 100, 120, 131, 140, 160, 180, 200, 220, 240, 260, 280, 320, 400, h_star, h2_star})
    out['curves'] = {s: [{'H': h, 'cost': cost['curve'][s][str(h)],
                          'brief_plays': sum(right(r, s, h) for r in brief)} for h in hs]
                     for s in ('L', 'L+2', 'L|B15', 'L+2|B15')}
    ec.dump(out, args.out)
    print(f"rules {out['rules']}; primary {out['primary']}")
    for name, c in out['brief_plays'].items():
        a = c['all']
        print(f"{name}: a {a['a']}, b {a['b']}, only a {a['only_a']} ({a['only_a_recordings']}), "
              f"only b {a['only_b']} ({a['only_b_recordings']}), b - a {a['b_minus_a']}")


# The registered cost (`grid_cost.py cost`, work/s134/cost.json), pinned in 0760.
COST_SHA256 = 'ee53e48508676cb246b3cf8495dc5be7f6edfa707532a1f5c2bf4f0b15cae433'


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    sub = p.add_subparsers(dest='cmd', required=True)
    c = sub.add_parser('cost')
    c.add_argument('out')
    s = sub.add_parser('score')
    s.add_argument('cost')
    s.add_argument('out')
    s.add_argument('--reading', choices=('snapshot', 'trial'), default='snapshot')
    s.add_argument('--check', action='store_true', help='read and check every input, count nothing')
    args = p.parse_args(argv)
    {'cost': cmd_cost, 'score': cmd_score}[args.cmd](args)


if __name__ == '__main__':
    main()
