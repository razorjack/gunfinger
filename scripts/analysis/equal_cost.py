#!/usr/bin/env python3
"""Session 132: the ladder and the invariant engine compared at an equal
count of related versions named (docs/brief-132.md; experiments
0740-0749). Saved reports and chains only; nothing is searched.

The cost of a rule is the number of queries of the shared panels'
development halves, played file left out (419 queries, 22 recordings in
nine families), on which a related-role detection passes it.

- The ladder's rule is H hits in at least 3 windows (its own: 240). Its
  saved detections carry hits and windows only, so no per-window floor
  can be applied to it.
- R's rule (quota 40 under A40 or T3-36) is A = 80 hits in at least 3
  windows, or at least 3 windows of at least 10 hits each summing to
  T = 72 hits. R and P2 (refined places on pooled-3, session 126) move
  both thresholds together by k whole hits, as `pooled_refined.py` does.

`cost` derives the two matched points from the shared panels alone:
(i) the ladder lowered to R's cost: the smallest H naming no more related
versions than R's own rule; (ii) R and P2 raised to the ladder's cost:
the smallest k naming no more than the ladder at 240. The matched point
is the rule derived on all nine families. Each is derived again with
each family left out of both sides; the strictest and the most lenient
of those rules are read beside it as its spread (0680 took the
strictest; between engines that favours the engine held fixed).

`score` reads the materials at the engines' own rules and at the matched
points, paired query by query: session 127's panel (30, 60 and 90 s),
session 119's panel (14 conditions), session 130's pieces, and `robust`
seed 2026 at 262 tracks (the only material with P2 and the ladder). It
reports the curves (answers against the shared cost at each rule) and
the strangers: confident detections of other recordings on every absent
and relatives arm on disk where the ladder was searched, with the
strongest one against each rule.

    equal_cost.py cost OUT
    equal_cost.py score COST OUT [--reading trial] [--check]

Standard library only.
"""

import argparse
import hashlib
import json
import os
import random
import sys
from collections import defaultdict

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mix_pieces as mp  # noqa: E402
import nas_panel as npn  # noqa: E402
import query_ledger as ql  # noqa: E402
import rule_candidates as rc  # noqa: E402
import window_rule as wr  # noqa: E402

ROOT = ql.ROOT
W = os.path.join(ROOT, 'work')
QUOTA = 40
FLOOR = 10  # 5 scaled hits at quota 40: a window that counts in T3
R_RULE = (80, 72)
LADDER_RULE = 240
LADDER_GRID = range(60, 401)
K_GRID = range(-40, 201)
BOOT = 10000
BOOT_SEED = 2320

SNAPSHOT = {
    'docs/pair-verdicts.txt': '100bc83de7a691414102c4732a4669b7174b45562ca75ef245453ad4e3b4d1d0',
    'docs/same-titles.txt': 'b5e49fe1ebd108e7aca3b01d56676ee1b19620055de0f775b4f0746f853456a9',
}
NAS_CLUSTERS = ('work/reports/library-nas-dnb-peaks/duplicate-clusters.json',
                '4c2c8d4f4336063c9fff9fb6da00e4cbf20add540da14aca52c47e1c9e8998e4')
TRIAL = os.path.join(W, 'listening-2026-12-17')

# The shared panels' saved runs at 262 tracks.
SHARED_RUNS = {
    'L': os.path.join(W, 's91/w/reports'),
    'R': (os.path.join(W, 's105/p-q40/reports/engine-invariant/variant-query-dense+quota-40'),
          os.path.join(W, 's105/p-q40/chains')),
    'P2': (os.path.join(W, 's126/p262-P2/reports/engine-invariant/variant-refined+query-dense+quota-40/'
                           'front-end-pooled-3'),
           os.path.join(W, 's126/p262-P2/chains')),
}
ROBUST = {
    'L': os.path.join(W, 's91/w/reports/robust-seed-2026.json'),
    'R': (SHARED_RUNS['R'][0] + '/robust-seed-2026.json', SHARED_RUNS['R'][1] + '/robust-seed-2026.jsonl'),
    'P2': (SHARED_RUNS['P2'][0] + '/robust-seed-2026.json', SHARED_RUNS['P2'][1] + '/robust-seed-2026.jsonl'),
}
INV = 'engine-invariant/variant-query-dense+quota-40/library-nas-dnb-peaks'
LAD = 'library-nas-dnb-peaks'
# NAS-scale panels: (panel file, ladder report, R report, R's chains when
# its report lacks the counted windows, the rule R's report was run under).
PANELS = {
    's127-30-60': ('s127/panels/s127-panel-seed-2270.json',
                   f's127/panel/reports/{LAD}/panel-s127-panel-seed-2270-30-60s.json',
                   f's127/panel/reports/{INV}/panel-s127-panel-seed-2270-30-60s.json', None, R_RULE),
    's127-90': ('s127/panels/s127-panel-seed-2270.json',
                f's127/panel/reports/{LAD}/panel-s127-panel-seed-2270-90s.json',
                f's127/panel/reports/{INV}/panel-s127-panel-seed-2270-90s.json', None, R_RULE),
    's119': ('s119/panels/s119-panel-seed-2190.json',
             f's119/panel-arms/reports/{LAD}/panel-s119-panel-seed-2190.json',
             f's119/panel/reports/{INV}/panel-s119-panel-seed-2190.json', None, (116, 88)),
    's124': ('s124/panels/s124-panel-seed-2240.json',
             f's124/panel/reports/{LAD}/panel-s124-panel-seed-2240.json',
             f's124/panel/reports/{INV}/panel-s124-panel-seed-2240.json', None, R_RULE),
    's127-pilot': ('s127/panels/s127-pilot-seed-2271.json',
                   f's127/pilot/reports/{LAD}/panel-s127-pilot-seed-2271.json',
                   f's127/pilot/reports/{INV}/panel-s127-pilot-seed-2271.json', None, R_RULE),
    's129-pilot': ('s129/panels/s129-pilot-seed-2290.json',
                   f's129/pilot/reports/{LAD}/panel-s129-pilot-seed-2290.json',
                   f's129/pilot/reports/{INV}/panel-s129-pilot-seed-2290.json', None, R_RULE),
    's109': ('s109/panels/s109-panel-seed-2100.json',
             f's109/panel/reports/{LAD}/panel-s109-panel-seed-2100.json',
             f's109/panel/reports/{INV}/panel-s109-panel-seed-2100.json',
             's109/panel/chains/q40-panel.jsonl', None),
}
# The registered answer materials (brief 132, step 2) and the arms read
# for strangers (step 4).
ANSWER_PANELS = ('s127-30-60', 's119')
REPORTED_PANELS = ('s127-90',)
STRANGER_PANELS = ('s109', 's119', 's124', 's127-90')
# Seen pilots, a labelled reading apart: drawn from seen recordings, so
# they can repeat recordings of the panels above. Session 109's pilot is
# left out (no quota-40 search), and so is session 129's 2-condition
# rerun of its own pilot.
PILOT_PANELS = ('s127-pilot', 's129-pilot')
# The registered cost (`equal_cost.py cost`, work/s132/cost.json).
COST_SHA256 = '1abefb979115e1035050a358d3041a725a69b84b0f9d0afc0f7250647dc2852a'
PIECES = {
    'plan': 's130/plan/mix-pieces-seed-2300.json',
    'L': f's130/ladder/reports/{LAD}/pieces-mix-pieces-seed-2300.json',
    'R': f's130/r/reports/{INV}/pieces-mix-pieces-seed-2300.json',
}


# --- rules -------------------------------------------------------------------

def ladder_passes(h, det):
    return det['windows'] >= 3 and det['hits'] >= h


def evidence(det):
    """(windows, hits, counted windows, counted hits) of an invariant
    detection, from its chain's hits per window or its report's record."""
    if det.get('lines') is not None:
        counted = [x for x in det['lines'] if x >= FLOOR]
        return len(det['lines']), sum(det['lines']), len(counted), sum(counted)
    c = det['counted']
    return det['windows'], det['hits'], c['windows'], c['hits']


def r_passes(rule, det):
    a, t = rule
    windows, hits, cw, ch = evidence(det)
    return (windows >= 3 and hits >= a) or (cw >= 3 and ch >= t)


def raised(k):
    return (R_RULE[0] + k, R_RULE[1] + k)


def r_reach(det):
    """The largest k at which the detection passes A80+k or T72+k (None
    when it can pass at no k: fewer than 3 windows in both clauses)."""
    windows, hits, cw, ch = evidence(det)
    ks = ([hits - R_RULE[0]] if windows >= 3 else []) + ([ch - R_RULE[1]] if cw >= 3 else [])
    return max(ks) if ks else None


# --- the cost: the shared panels ---------------------------------------------

def families():
    """Scenario name -> family: the connected sets of files over each
    scenario's played and related recordings (as `pooled_refined.py`)."""
    parent = {}

    def find(x):
        while parent.setdefault(x, x) != x:
            x = parent[x]
        return x

    scenarios = []
    for name in rc.SHARED:
        for s in ql.read_json(os.path.join(ql.REPO, 'docs/panels', name + '.json'))['scenarios']:
            files = s['played_recording'] + s['related_recording']
            for f in files[1:]:
                parent[find(f)] = find(files[0])
            scenarios.append((s['name'], files[0]))
    out = {}
    for name, f in scenarios:
        out[name] = min(n for n, g in scenarios if find(g) == find(f))
    return out


def ladder_shared(reports):
    fam = families()
    out = []
    for name in rc.SHARED:
        report = ql.read_json(os.path.join(reports, 'library-other', name + '.json'))
        for q in report['results']:
            if q['index'] != 'played left out':
                continue
            for d in q['detections']:
                if (d['level'] == 'confident') != ladder_passes(LADDER_RULE, d):
                    sys.exit(f'{q["query"]}: the ladder\'s level is not 240 hits in 3 windows')
            out.append(dict(panel=name, query=q['query'], family=fam[q['scenario']],
                            dets=[dict(role=d['role'], hits=d['hits'], windows=d['windows'])
                                  for d in q['detections']]))
    return out


def invariant_shared(reports, chains):
    """As `pooled_refined.shared_queries`: each query's detections with
    their chain's hits per window."""
    fam = families()
    out = []
    for name in rc.SHARED:
        report = ql.read_json(os.path.join(reports, 'library-other', name + '.json'))
        lines = {}
        for line in wr.chains(os.path.join(chains, name + '.jsonl')):
            stem = os.path.splitext(os.path.basename(line['label']))[0]
            lines.setdefault(stem, []).append(line)
        for q in report['results']:
            if q['index'] != 'played left out':
                continue
            dk = wr.by_key(wr.content_line(q['detections'], lines.get(q['query'], [])))
            dets = [wr.det_of(d, dk[wr.key(d)]) | dict(role=d['role']) for d in q['detections']]
            out.append(dict(panel=name, query=q['query'], family=fam[q['scenario']], dets=dets))
    return out


def related(queries, passes, without=None):
    return sum(any(passes(d) for d in q['dets'] if d['role'] == 'related')
               for q in queries if q['family'] != without)


def lowest(grid, count, cost):
    """The first rule of `grid` (from the lowest threshold up) whose count
    is no more than `cost`."""
    for x in grid:
        if count(x) <= cost:
            return x
    return None


def matched(fixed, moving, fams, grid, count_fixed, count_moving):
    """The matched rule on every family, and the rule with each family
    left out of both sides; the spread runs from the most lenient to the
    strictest of them, the rule on every family included."""
    full = lowest(grid, lambda x: count_moving(moving, x, None), count_fixed(fixed, None))
    left = {f: lowest(grid, lambda x, f=f: count_moving(moving, x, f), count_fixed(fixed, f)) for f in fams}
    if full is None or None in left.values():
        sys.exit('no rule of the grid matches the cost')
    return {'full': full, 'families_left_out': left,
            'spread': [min([full, *left.values()]), max([full, *left.values()])]}


def cmd_cost(args):
    L = ladder_shared(SHARED_RUNS['L'])
    inv = {n: invariant_shared(*SHARED_RUNS[n]) for n in ('R', 'P2')}
    for n, qs in inv.items():
        if [(q['panel'], q['query']) for q in qs] != [(q['panel'], q['query']) for q in L]:
            sys.exit(f'{n}: the shared queries differ from the ladder\'s')
    fams = sorted({q['family'] for q in L})
    lad = lambda qs, h, f: related(qs, lambda d: ladder_passes(h, d), f)
    inv_at = lambda qs, k, f: related(qs, lambda d: r_passes(raised(k), d), f)
    out = {'queries': len(L), 'families': {f: sum(q['family'] == f for q in L) for f in fams},
           'own': {'L': lad(L, LADDER_RULE, None), 'R': inv_at(inv['R'], 0, None),
                   'P2': inv_at(inv['P2'], 0, None)},
           'own_by_family': {f: {'L': lad([q for q in L if q['family'] == f], LADDER_RULE, None),
                                 'R': inv_at([q for q in inv['R'] if q['family'] == f], 0, None)}
                             for f in fams}}
    out['ladder_lowered'] = matched(inv['R'], L, fams, LADDER_GRID,
                                    lambda qs, f: inv_at(qs, 0, f), lad)
    out['raised'] = {n: matched(L, inv[n], fams, K_GRID,
                                lambda qs, f: lad(qs, LADDER_RULE, f), inv_at) for n in ('R', 'P2')}
    out['at_matched'] = {'L': lad(L, out['ladder_lowered']['full'], None)} | {
        n: inv_at(inv[n], out['raised'][n]['full'], None) for n in ('R', 'P2')}
    out['curve'] = {'L': {h: lad(L, h, None) for h in LADDER_GRID},
                    'R': {k: inv_at(inv['R'], k, None) for k in K_GRID},
                    'P2': {k: inv_at(inv['P2'], k, None) for k in K_GRID}}
    dump(out, args.out)
    print(f"shared queries {out['queries']}; families {out['families']}")
    print(f"own rules: ladder 240 -> {out['own']['L']}, R A80/T72 -> {out['own']['R']}, P2 -> {out['own']['P2']}")
    ll = out['ladder_lowered']
    print(f"(i) ladder lowered to R's {out['own']['R']}: H {ll['full']} on all (names {out['at_matched']['L']}), "
          f"spread {ll['spread']}; left out {ll['families_left_out']}")
    for n in ('R', 'P2'):
        m = out['raised'][n]
        print(f"(ii) {n} raised to the ladder's {out['own']['L']}: k {m['full']} on all "
              f"(A {raised(m['full'])[0]}, T {raised(m['full'])[1]} hits; names {out['at_matched'][n]}), "
              f"spread {m['spread']}; left out {m['families_left_out']}")
    for h in (60, 80, 100, 120, 140, 160, 180, 200, 220, 240, 280, 320, 400):
        print(f'  L H{h}: {out["curve"]["L"][h]}')
    for k in (-20, -10, 0, 10, 20, 40, 60, 80, 100, 150, 200):
        print(f'  k {k:+d}: R {out["curve"]["R"][k]}, P2 {out["curve"]["P2"][k]}')


# --- materials -----------------------------------------------------------------

def sha256_of(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


class Context:
    """The groups' inputs of one reading: the frozen snapshot, or the
    trial files of 2026-12-17 (the snapshot plus the 13 proposed lines)."""

    def __init__(self, reading):
        verdicts = os.path.join(ql.REPO, 'docs/pair-verdicts.txt')
        titles = os.path.join(ql.REPO, 'docs/same-titles.txt')
        if reading == 'trial':
            verdicts = os.path.join(TRIAL, 'trial-pair-verdicts.txt')
            titles = os.path.join(TRIAL, 'trial-same-titles.txt')
        else:
            for rel, digest in SNAPSHOT.items():
                if sha256_of(os.path.join(ql.REPO, rel)) != digest:
                    sys.exit(f'{rel} is not the frozen snapshot')
        if sha256_of(os.path.join(ROOT, NAS_CLUSTERS[0])) != NAS_CLUSTERS[1]:
            sys.exit('the NAS clusters are not the frozen snapshot')
        self.verdicts, self.titles_path = verdicts, titles
        self.of, _ = ql.load_clusters([os.path.join(ROOT, p) for p in ql.CLUSTER_FILES])
        self.titles = npn.cluster_links(npn.same_title_pairs(titles), self.of)
        self.documented = npn.cluster_links([(a, b) for label, a, b, _ in ql.verdict_lines(verdicts)
                                             if label == 'different'], self.of)
        self.related = npn.relations(ql.verdict_lines(verdicts),
                                     ql.read_json(npn.LIBRARY_WIDE_PAIRS)['pairs'], self.of)
        self.groups = mp.Groups(verdicts, titles)


def panel_rows(name, ctx):
    """Per engine, the panel's queries with their detections and each
    detection's group; the reports are checked against the panel and each
    other, and each report's confident flags against its stated rule."""
    panel_path, lpath, rpath, rchains, r_run_rule = PANELS[name]
    panel = ql.read_json(os.path.join(W, panel_path))
    digest = sha256_of(os.path.join(W, panel_path))
    reports = {'L': ql.read_json(os.path.join(W, lpath)), 'R': ql.read_json(os.path.join(W, rpath))}
    for engine, rep in reports.items():
        if rep['panel_sha256'] != digest or rep['panel'] != panel['name']:
            sys.exit(f'{name} {engine}: the report is not of this panel file')
    if not reports['L']['rule'].startswith('confident: 240 hits in 3 windows') \
            or reports['L']['configuration'] != 'default':
        sys.exit(f'{name}: the ladder report is not the default matcher at 240')
    if 'quota=40/s' not in reports['R']['configuration'] or 'query-quota=none' not in reports['R']['configuration']:
        sys.exit(f'{name}: the invariant report is not quota 40 with the dense query')
    keys = lambda rep: [(q['number'], q['arm'], q['asset'], q['condition'], q['speed_percent'],
                         q.get('play_seconds'), os.path.basename(q['render'])) for q in rep['queries']]
    if keys(reports['L']) != keys(reports['R']):
        sys.exit(f'{name}: the two engines searched different queries')
    rq = reports['R']['queries']
    if rchains:
        rq = npn.joined(reports['R'], wr.chains(os.path.join(W, rchains)))
    else:
        rq = [dict(q, dets=q['detections']) for q in rq]
    out = {}
    for engine, qs in (('L', [dict(q, dets=q['detections']) for q in reports['L']['queries']]), ('R', rq)):
        rows = []
        for q in qs:
            e = panel['excerpts'][q['number']]
            blend = q['condition'].startswith(('blend', 'beatmatched'))
            dets = []
            for d in q['dets']:
                if engine == 'L':
                    if d['confident'] != ladder_passes(LADDER_RULE, d):
                        sys.exit(f'{name}: a ladder detection\'s flag is not 240 hits in 3 windows')
                elif r_run_rule and d['confident'] != r_passes(r_run_rule, d):
                    sys.exit(f'{name}: an R detection\'s flag is not its run\'s rule {r_run_rule}')
                group, _ = npn.group_of(d['asset'], e, blend, ctx.of, ctx.titles, ctx.documented)
                measured = 'measured' in ctx.related.get(e['cluster'], {}).get(
                    ql.cluster_of(ctx.of, d['asset']), ())
                dets.append(dict(asset=d['asset'], hits=d['hits'], windows=d['windows'],
                                 lines=d.get('lines'), counted=d.get('counted'), group=group,
                                 measured=measured))
            rows.append(dict(key=(q['number'], q['condition'], q['speed_percent'], q.get('play_seconds')),
                             arm=q['arm'], cluster=e['cluster'], asset=e['asset'],
                             condition=q['condition'], seconds=q.get('play_seconds') or 30.0, dets=dets))
        out[engine] = rows
    return out


def passes_of(engine, rule):
    """A predicate on a detection: the ladder at H hits, R at (A, T)."""
    if engine == 'L':
        return lambda d: ladder_passes(rule, d)
    return lambda d: r_passes(rule, d)


def right(row, passes):
    return any(d['group'] in ('a', 'b') and passes(d) for d in row['dets'])


def boot_diff(a, b, units, seed=BOOT_SEED, n=BOOT):
    """b - a in points over paired booleans, a 95% interval from
    resampling the units (clusters or tracks)."""
    by = defaultdict(list)
    for x, y, u in zip(a, b, units):
        by[u].append((x, y))
    keys = sorted(by)
    if not keys:
        return None

    def diff(sample):
        pairs = [p for u in sample for p in by[u]]
        return 100.0 * sum(y - x for x, y in pairs) / len(pairs)
    rng = random.Random(seed)
    stats = sorted(diff([rng.choice(keys) for _ in keys]) for _ in range(n))
    cut = int(0.025 * n)
    return {'points': round(diff(keys), 2), 'low': round(stats[cut], 2), 'high': round(stats[n - 1 - cut], 2),
            'units': len(keys), 'queries': len(a)}


def compare(rows_l, rows_r, rule_l, rule_r, group_key):
    """Per group (condition and length, or length): queries, each engine's
    right answers, those only one engine answers, the paired difference
    R - L with its interval over clusters."""
    pl, pr = passes_of('L', rule_l), passes_of('R', rule_r)
    out = {}
    groups = defaultdict(list)
    for x, y in zip(rows_l, rows_r):
        if x['key'] != y['key']:
            sys.exit('the rows are not paired')
        groups[group_key(x)].append((x, y))
        groups['all'].append((x, y))
    for g, pairs in groups.items():
        a = [right(x, pl) for x, _ in pairs]
        b = [right(y, pr) for _, y in pairs]
        out[str(g)] = {'queries': len(pairs), 'L': sum(a), 'R': sum(b),
                       'only_L': sum(x and not y for x, y in zip(a, b)),
                       'only_R': sum(y and not x for x, y in zip(a, b)),
                       'clusters': len({x['cluster'] for x, _ in pairs}),
                       'R_minus_L': boot_diff(a, b, [x['cluster'] for x, _ in pairs])}
    return out


def others(rows, passes):
    """Confident detections of other recordings (groups c and d) on these
    rows: recording-file pairs and query-file pairs, named."""
    rec, qf = set(), set()
    named = []
    for r in rows:
        for d in r['dets']:
            if d['group'] in ('c', 'd') and passes(d):
                rec.add((r['cluster'], d['asset'], d['group']))
                if (r['key'], d['asset']) not in qf:
                    qf.add((r['key'], d['asset']))
                    named.append(dict(key=list(r['key']), cluster=r['cluster'], played=r['asset'],
                                      asset=d['asset'], group=d['group'],
                                      measured=d['measured'], condition=r['condition'],
                                      seconds=r['seconds'], hits=d['hits'], windows=d['windows']))
    by = lambda g: sorted({(a, b) for a, b, gg in rec if gg == g})
    return {'c_recording_file': len(by('c')), 'd_recording_file': len(by('d')),
            'd_recording_file_stranger': len({(r['cluster'], r['asset']) for r in named
                                              if r['group'] == 'd' and not r['measured']}),
            'c_query_file': sum(1 for x in named if x['group'] == 'c'),
            'd_query_file': sum(1 for x in named if x['group'] == 'd'),
            'named': named}


def strongest(rows):
    """The strongest group (d) detection per engine statistic: the
    ladder's hits in 3 windows or more (and with any windows), R's reach."""
    best = {}
    for r in rows:
        for d in r['dets']:
            if d['group'] != 'd':
                continue
            item = dict(key=list(r['key']), played=r['asset'], asset=d['asset'], condition=r['condition'],
                        seconds=r['seconds'], hits=d['hits'], windows=d['windows'], measured=d['measured'])
            if d.get('lines') is not None or d.get('counted') is not None:
                reach = r_reach(d)
                if reach is not None and reach > best.get('R_reach', {}).get('reach', -10**9):
                    best['R_reach'] = item | {'reach': reach, 'evidence': list(evidence(d))}
            else:
                if d['windows'] >= 3 and d['hits'] > best.get('L_3_windows', {}).get('hits', -1):
                    best['L_3_windows'] = item
                if d['hits'] > best.get('L_any', {}).get('hits', -1):
                    best['L_any'] = item
    return best


def robust_rows(engine):
    """`robust` seed 2026's indexed queries with the played recording's
    detections. The ladder's report keeps only its best detection's hits
    and windows and its confident flag: a query confident at 240 is right
    at every lower H, and otherwise the best detection alone decides
    (brief D4), which can miss a weaker detection in 3 windows when the
    best has fewer; the queries where that is possible are counted.
    R's and P2's chains hold every detection's windows."""
    if engine == 'L':
        report = ql.read_json(ROBUST['L'])
        out = []
        for q in report['queries']:
            det = dict(hits=q['best_hits'], windows=q['best_windows'])
            if ladder_passes(LADDER_RULE, det) and not q['confident']:
                sys.exit(f'robust {q["condition"]} {q["number"]}: the best detection passes, the flag does not')
            if not q['held_out']:
                out.append(dict(key=(q['condition'], q['number'], f'{q["speed"]:.3f}'), asset=q['asset'],
                                condition=q['condition'], rights=[det], flag=q['confident']))
        return out
    rpath, cpath = ROBUST[engine]
    report = ql.read_json(rpath)
    # Session 105's run of R records no rule: it ran under quota 40's own
    # rule then, 100 hits in 3 windows (0542); session 126's under A40 or T3-36.
    if 'A40 or T3-36' in str(report.get('invariant', '')):
        run_rule = lambda d: r_passes(R_RULE, d)
    else:
        run_rule = lambda d: ladder_passes(100, d)
    clusters = rc.Clusters([os.path.join(ROOT, 'work/reports/duplicate-clusters.json')])
    by = {}
    for line in wr.chains(cpath):
        m = wr.ROBUST_LABEL.search(line['label'] or '')
        by[(m.group(1), int(m.group(2)), m.group(3))] = line
    out = []
    for q in report['queries']:
        key = (q['condition'], q['number'], f'{q["speed"]:.3f}')
        own = wr.members(clusters, q['asset'])
        rights = [wr.det_of(t, t) for t in by[key]['detections'] if t['asset'] in own]
        if max((d['hits'] for d in rights), default=0) != q['best_hits']:
            sys.exit(f'robust {key}: the chains do not reproduce the best hits')
        if any(run_rule(d) for d in rights) != q['confident']:
            sys.exit(f'robust {key}: the run\'s rule does not reproduce the flag')
        if not q['held_out']:
            out.append(dict(key=key, asset=q['asset'], condition=q['condition'], rights=rights))
    return out


def robust_right(rows, engine, rule):
    p = passes_of('L' if engine == 'L' else 'R', rule)
    if engine == 'L':
        return {r['key']: (r['flag'] and rule <= LADDER_RULE) or p(r['rights'][0]) for r in rows}
    return {r['key']: any(p(d) for d in r['rights']) for r in rows}


def pieces(ctx):
    """Session 130's pieces judged by `mix_pieces.judged` under any rule:
    each report's confident flags are replaced by the rule's."""
    plan = ql.read_json(os.path.join(W, PIECES['plan']))
    plan_sha = sha256_of(os.path.join(W, PIECES['plan']))
    if plan_sha != mp.REGISTERED:
        sys.exit('the pieces plan is not session 130\'s registered plan')
    reports = {e: mp.load_report(os.path.join(W, PIECES[e]), plan, plan_sha, eng)
               for e, eng in (('L', 'ladder'), ('R', 'invariant'))}
    if [p['samples_sha256'] for p in reports['L']['pieces']] != [p['samples_sha256'] for p in reports['R']['pieces']]:
        sys.exit('the two engines\' pieces differ in their samples')
    for d in (d for p in reports['L']['pieces'] for d in p['detections']):
        if d['confident'] != ladder_passes(LADDER_RULE, d):
            sys.exit('a ladder piece detection\'s flag is not 240 hits in 3 windows')
    for d in (d for p in reports['R']['pieces'] for d in p['detections']):
        if d['confident'] != r_passes(R_RULE, d):
            sys.exit('an R piece detection\'s flag is not A80 or T72')

    def judged(engine, rule):
        p = passes_of(engine, rule)
        rep = dict(reports[engine], pieces=[dict(x, detections=[dict(d, confident=p(d)) for d in x['detections']])
                                            for x in reports[engine]['pieces']])
        return mp.judged(plan, rep, ctx.groups)
    return judged


def track_of(piece):
    return f"{piece['set']}:{piece['playing'][0]}"


def pieces_compare(jl, jr, seconds):
    ids = [i for i, p in jl.items() if p['class'] == 'one' and p['seconds'] == seconds]
    a = [jl[i]['right'] for i in ids]
    b = [jr[i]['right'] for i in ids]
    return {'pieces': len(ids), 'L': sum(a), 'R': sum(b),
            'only_L': sum(x and not y for x, y in zip(a, b)), 'only_R': sum(y and not x for x, y in zip(a, b)),
            'R_minus_L': boot_diff(a, b, [track_of(jl[i]) for i in ids])}


def pieces_errors(j):
    """Confident files of group (d), another track of the mix that is not
    adjacent, group (c), and adjacent tracks, over every piece."""
    out = defaultdict(set)
    for pid, p in j.items():
        for o in p['others']:
            out[o['group']].add((pid, o['asset']))
    return {g: {'piece_file': len(v), 'files': sorted({a for _, a in v})} for g, v in sorted(out.items())}


def distances(item, rules_l, rules_r):
    """The strongest detection's signed distance from each rule: hits (or
    R's reach) minus the rule's threshold; at 0 or above it passes."""
    if 'reach' in item:
        return {f'k {k:+d}': item['reach'] - k for k in rules_r}
    if item['windows'] < 3:
        return {}
    return {f'H {h}': item['hits'] - h for h in rules_l}


def stranger_arms(rows, rules_l, rules_r):
    arms = {}
    for arm in ('absent', 'relatives'):
        il = [i for i, r in enumerate(rows['L']) if r['arm'] == arm]
        if not il:
            continue
        al, ar = [rows['L'][i] for i in il], [rows['R'][i] for i in il]
        strong = strongest(al) | strongest(ar)
        for name, item in strong.items():
            item['distance'] = distances(item, rules_l, rules_r)
        arms[arm] = {'queries': len(il), 'clusters': len({r['cluster'] for r in al}),
                     'L': {h: others(al, passes_of('L', h)) for h in rules_l},
                     'R': {f'k {k:+d}': others(ar, passes_of('R', raised(k))) for k in rules_r},
                     'strongest': strong}
    return arms


def cmd_score(args):
    if sha256_of(args.cost) != COST_SHA256:
        sys.exit(f'{args.cost} is not the registered cost')
    cost = ql.read_json(args.cost)
    ctx = Context(args.reading)
    ll, rr_, pp = cost['ladder_lowered'], cost['raised']['R'], cost['raised']['P2']
    h_low, k_r, k_p2 = ll['full'], rr_['full'], pp['full']
    points = {'own': (LADDER_RULE, R_RULE),
              'i: ladder lowered': (h_low, R_RULE),
              'i, strict end': (ll['spread'][1], R_RULE),
              'i, lenient end': (ll['spread'][0], R_RULE),
              'ii: R raised': (LADDER_RULE, raised(k_r)),
              'ii, strict end': (LADDER_RULE, raised(rr_['spread'][1])),
              'ii, lenient end': (LADDER_RULE, raised(rr_['spread'][0]))}
    curve_h = sorted({60, 80, 100, 120, 140, 160, 180, 200, 220, 240, 280, 320, 400, h_low, *ll['spread']})
    curve_k = sorted({-20, -10, 0, 10, 20, 30, 40, 60, 80, 100, 150, 200, k_r, *rr_['spread']})
    stranger_h = sorted({LADDER_RULE, h_low, *ll['spread']})
    stranger_k = sorted({0, k_r, *rr_['spread']})
    # Every input is read and checked before any count at a new rule.
    names = sorted(set(ANSWER_PANELS) | set(REPORTED_PANELS) | set(STRANGER_PANELS) | set(PILOT_PANELS))
    seen = {name: panel_rows(name, ctx) for name in names}
    rob = {e: robust_rows(e) for e in ('L', 'R', 'P2')}
    for e in ('R', 'P2'):
        if [(r['key'], r['asset']) for r in rob[e]] != [(r['key'], r['asset']) for r in rob['L']]:
            sys.exit(f'robust: {e}\'s queries differ from the ladder\'s')
    judged = pieces(ctx)
    if args.check:
        print('every report and check passed; nothing counted or written')
        return
    out = {'reading': args.reading, 'cost': args.cost,
           'rules': {'ladder lowered H': h_low, 'R raised k': k_r, 'P2 raised k': k_p2,
                     'points': {p: [rl, list(rr)] for p, (rl, rr) in points.items()}},
           'shared_cost': {'own': cost['own'], 'at_matched': cost['at_matched']},
           'panels': {}, 'curves': {}, 'strangers': {}, 'pilot_strangers': {}}
    for name in names:
        rows = seen[name]
        if name in ANSWER_PANELS or name in REPORTED_PANELS:
            present = [i for i, r in enumerate(rows['L']) if r['arm'] == 'present']
            pl = [rows['L'][i] for i in present]
            pr = [rows['R'][i] for i in present]
            by = lambda x: f"{x['condition']}@{int(x['seconds'])}s"
            out['panels'][name] = {
                p: {'by_condition': compare(pl, pr, rl, rr, by),
                    'by_length': compare(pl, pr, rl, rr, lambda x: f"{int(x['seconds'])}s"),
                    'present_others': {'L': others(pl, passes_of('L', rl)), 'R': others(pr, passes_of('R', rr))}}
                for p, (rl, rr) in points.items()}
            lengths = sorted({int(x['seconds']) for x in pl})
            out['curves'][name] = {
                'L': {h: {'cost': cost['curve']['L'][str(h)],
                          'by_length': {n: sum(right(x, passes_of('L', h)) for x in pl if int(x['seconds']) == n)
                                        for n in lengths}} for h in curve_h},
                'R': {k: {'cost': cost['curve']['R'][str(k)],
                          'by_length': {n: sum(right(x, passes_of('R', raised(k))) for x in pr
                                               if int(x['seconds']) == n) for n in lengths}} for k in curve_k}}
        if name in STRANGER_PANELS:
            out['strangers'][name] = stranger_arms(rows, stranger_h, stranger_k)
        if name in PILOT_PANELS:
            out['pilot_strangers'][name] = stranger_arms(rows, stranger_h, stranger_k)
    # robust at 262 tracks (seen): the ladder, R and P2, at every point and spread end.
    units = [r['asset'] for r in rob['L']]
    keys = [r['key'] for r in rob['L']]
    rules_rob = {f'L H{h}': ('L', h) for h in sorted({LADDER_RULE, h_low, *ll['spread'], *curve_h})}
    rules_rob |= {f'R k{k:+d}': ('R', raised(k)) for k in sorted({0, k_r, *rr_['spread'], *curve_k})}
    rules_rob |= {f'P2 k{k:+d}': ('P2', raised(k)) for k in sorted({0, k_p2, *pp['spread'], *curve_k})}
    flags = {n: robust_right(rob[e], e, rule) for n, (e, rule) in rules_rob.items()}
    rob_out = {'queries': len(keys), 'clusters': len(set(units)),
               'right': {n: sum(f.values()) for n, f in flags.items()},
               'cost': {n: cost['curve'][e if e != 'L' else 'L'][str(rule if e == 'L' else rule[0] - R_RULE[0])]
                        for n, (e, rule) in rules_rob.items()},
               'ladder_lower_bound_queries': sum(
                   1 for r in rob['L'] if not r['flag'] and r['rights'][0]['windows'] < 3)}
    pairs = {'own': (f'L H{LADDER_RULE}', 'R k+0'),
             'i: ladder lowered': (f'L H{h_low}', 'R k+0'),
             'i, strict end': (f"L H{ll['spread'][1]}", 'R k+0'),
             'i, lenient end': (f"L H{ll['spread'][0]}", 'R k+0'),
             'ii: R raised': (f'L H{LADDER_RULE}', f'R k{k_r:+d}'),
             'ii, strict end': (f'L H{LADDER_RULE}', f"R k{rr_['spread'][1]:+d}"),
             'ii, lenient end': (f'L H{LADDER_RULE}', f"R k{rr_['spread'][0]:+d}"),
             'P2 own': (f'L H{LADDER_RULE}', 'P2 k+0'),
             'ii: P2 raised': (f'L H{LADDER_RULE}', f'P2 k{k_p2:+d}'),
             'ii: P2, strict end': (f'L H{LADDER_RULE}', f"P2 k{pp['spread'][1]:+d}"),
             'ii: P2, lenient end': (f'L H{LADDER_RULE}', f"P2 k{pp['spread'][0]:+d}")}
    by_cond = defaultdict(lambda: defaultdict(int))
    for r in rob['L']:
        for n, f in flags.items():
            by_cond[r['condition']][n] += f[r['key']]
    rob_out['by_condition'] = {c: {n: v[n] for a_b in pairs.values() for n in a_b} for c, v in sorted(by_cond.items())}
    rob_out['paired'] = {p: {'L': a, 'other': b, 'L right': rob_out['right'][a], 'other right': rob_out['right'][b],
                             'other - L': boot_diff([flags[a][k] for k in keys], [flags[b][k] for k in keys], units)}
                         for p, (a, b) in pairs.items()}
    out['robust'] = rob_out
    # session 130's pieces.
    jp = {}
    for p, (rl, rr) in points.items():
        jp.setdefault(('L', rl), judged('L', rl))
        jp.setdefault(('R', rr), judged('R', rr))
    lengths = [int(x) for x in mp.LENGTHS]
    out['pieces'] = {p: {f'{n}s': pieces_compare(jp[('L', rl)], jp[('R', rr)], n) for n in lengths}
                     for p, (rl, rr) in points.items()}
    out['pieces_errors'] = {f'{e} {rule}': pieces_errors(j) for (e, rule), j in jp.items()}

    def one_by_length(j):
        return {n: sum(p['right'] for p in j.values() if p['class'] == 'one' and p['seconds'] == n) for n in lengths}
    out['pieces_curve'] = {
        'L': {h: {'cost': cost['curve']['L'][str(h)], 'one': one_by_length(judged('L', h))} for h in curve_h},
        'R': {k: {'cost': cost['curve']['R'][str(k)], 'one': one_by_length(judged('R', raised(k)))} for k in curve_k}}
    out['recordings'] = {name: {arm: len({r['cluster'] for r in rows['L'] if r['arm'] == arm})
                                for arm in ('present', 'absent', 'relatives')}
                         for name, rows in seen.items()}
    dump(out, args.out)
    summary(out)


def dump(out, path):
    with open(path, 'w') as f:
        json.dump(out, f, indent=1, ensure_ascii=False, default=str)
        f.write('\n')


def cell(c):
    d = c['R_minus_L']
    ci = f"{d['points']:+.1f} [{d['low']:+.1f}, {d['high']:+.1f}]" if d else '-'
    return f"{c['L']} / {c['R']} of {c.get('queries', c.get('pieces'))} (only L {c['only_L']}, only R {c['only_R']}; R-L {ci})"


def summary(out):
    print(f"reading {out['reading']}; rules {out['rules']}; shared cost {out['shared_cost']}")
    for name, pts in out['panels'].items():
        for p, v in pts.items():
            print(f'== {name}, {p}')
            for g, c in sorted(v['by_length'].items()):
                print(f'  {g}: {cell(c)}')
            for g, c in sorted(v['by_condition'].items()):
                if g != 'all':
                    print(f'    {g}: {cell(c)}')
            o = v['present_others']
            print(f"  present others: L c/d rec-file {o['L']['c_recording_file']}/{o['L']['d_recording_file']}, "
                  f"R {o['R']['c_recording_file']}/{o['R']['d_recording_file']}")
    for p, v in out['pieces'].items():
        print(f'== pieces, {p}')
        for s, c in v.items():
            print(f'  {s}: {cell(c)}')
    for n, e in out['pieces_errors'].items():
        print(f"  pieces errors {n}: " + ', '.join(f"{g} {x['piece_file']}" for g, x in e.items()))
    rob = out['robust']
    print(f"== robust 262 (seen): {rob['queries']} queries, {rob['clusters']} recordings; "
          f"the ladder's lowered counts are lower bounds on {rob['ladder_lower_bound_queries']} queries")
    for p, v in rob['paired'].items():
        d = v['other - L']
        print(f"  {p}: {v['L']} {v['L right']} / {v['other']} {v['other right']} "
              f"({d['points']:+.1f} [{d['low']:+.1f}, {d['high']:+.1f}])")
    for label, part in (('strangers', out['strangers']), ('pilot strangers (seen)', out['pilot_strangers'])):
        for name, arms in part.items():
            for arm, a in arms.items():
                print_arm(label, name, arm, a)


def print_arm(label, name, arm, a):
    print(f"== {label} {name} {arm}: {a['queries']} queries, {a['clusters']} clusters")
    for e in ('L', 'R'):
        for rule, o in a[e].items():
            print(f"  {e} {rule}: c {o['c_recording_file']} ({o['c_query_file']}), "
                  f"d {o['d_recording_file']} ({o['d_query_file']}), of which no measured passage "
                  f"{o['d_recording_file_stranger']}")
    for k, s in a['strongest'].items():
        print(f"  strongest {k}: {s['hits']} hits, {s['windows']} windows"
              f"{', reach ' + str(s['reach']) if 'reach' in s else ''}; {s['asset']} on {s['played']}; "
              f"distance {s['distance']}")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    sub = ap.add_subparsers(dest='cmd', required=True)
    c = sub.add_parser('cost')
    c.add_argument('out')
    s = sub.add_parser('score')
    s.add_argument('cost')
    s.add_argument('out')
    s.add_argument('--reading', choices=['present', 'trial'], default='present')
    s.add_argument('--check', action='store_true',
                   help='read and check every input, print no count and write nothing')
    args = ap.parse_args(argv)
    {'cost': cmd_cost, 'score': cmd_score}[args.cmd](args)


if __name__ == '__main__':
    main()
