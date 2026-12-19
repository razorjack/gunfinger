#!/usr/bin/env python3
"""Session 138: risk curves for the ladder and the invariant engine's
research base R, each rule chosen on development recordings and read on
other recordings (docs/brief-138.md; experiments 0800-0809). Saved
reports and chains only; nothing is searched or rendered.

Material: every NAS-scale arm on disk where both engines searched the
same renders with detections saved far below their rules (MATERIALS).

Each detection is put in one class, by program, from the frozen snapshot
(`pair-verdicts.txt`, `same-titles.txt`, the NAS clusters):

- `a` the played recording's cluster; `b` a same-title credit (ADR 0022);
  `partner` a blend's partner or its same-title files (audibly in the
  query; neither right nor wrong);
- `c` a verified relation: a `different` verdict by ear with the played
  recording (or, on a blend, with the partner);
- `f` unresolved, but in the played recording's family by session 86's
  measured shared passage (40% of the shorter file);
- `d1` unresolved, not in the family, sharing an artist or title key by
  session 135's name rule (`stranger_tail.name_link`, with invisible
  format characters removed first);
- `d2` unresolved, none of these.

Risks, per hour of query audio and per opportunity:

- related-version substitution: a confident detection of class c, f or
  d1 (the brief's "documented relation or name link", with the measured
  family added); its opportunities are the queries whose played
  recording has an indexed relative (a verdict or a measured passage);
- other false name: class d2; every query is an opportunity;
- a bound with the unresolved counted the other way: c alone as related,
  f, d1 and d2 as other false names.

Rule families: the ladder at H hits in at least 3 windows (its own 240);
R at A80+k or T72+k (its own k = 0, A40 or T3-36 at quota 40), read as
the level 72 + k at which a detection last passes (`equal_cost.r_reach`).

    risk_curves.py inventory OUT.json
    risk_curves.py split OUT.json
    risk_curves.py score OUT.json [--reading trial]
    risk_curves.py pack-pairs SCORE.json OUTDIR
    risk_curves.py pack PAIRS_REPORT OUTDIR
"""

import argparse
import hashlib
import json
import os
import random
import sys
import unicodedata
from bisect import bisect_left
from collections import Counter, defaultdict

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import equal_cost as ec  # noqa: E402
import nas_panel as npn  # noqa: E402
import query_ledger as ql  # noqa: E402
import stranger_tail as st  # noqa: E402

ROOT = ql.ROOT
W = os.path.join(ROOT, 'work')
LAD = 'library-nas-dnb-peaks'
INV = 'engine-invariant/variant-query-dense+quota-40/library-nas-dnb-peaks'
R_RULE = ec.R_RULE
LADDER_OWN = 240
R_OWN = 72  # R's level at k = 0
# Rule grids (thresholds on each engine's level). The saved floors are 3
# hits for the ladder and 6 raw hits for R; both grids start above them.
LADDER_GRID = (20, 1500)
R_GRID = (12, 1072)
# The registered budgets, per hour of query audio: (related ceiling,
# other-false ceiling), from the strictest to the most lenient.
BUDGETS = [(0.5, 0.05), (1.0, 0.1), (2.0, 0.2), (4.0, 0.5)]
READINGS = ('strict', 'user')
# Tolerances for claiming a ranking (registered): on the test side each
# engine's achieved risk of every kind its reading constrains is at most
# TOL_OVER times the ceiling, and the two engines' achieved risks of that
# kind differ by at most TOL_GAP times the ceiling.
TOL_OVER = 1.5
TOL_GAP = 0.5
MARGIN = 5.0  # points: the readings' band, as 0720 and 0740
BOOT = 1000
BOOT_SEED = 2380
SPLIT_SALT = 's138-split/'
# The listening pack.
PACK_SEED = 2381
PACK_BANDS = [(0.25, 0.5), (0.5, 0.75), (0.75, 1.0), (1.0, None)]
PACK_PER_BAND = 13  # 4 bands x 13 = 52 sampled pairs at most, beside the 10 on purpose
PACK_17B = os.path.join(W, 'listening-2026-12-17b/pairs-2026-12-17b.txt')

RELATED = ('c', 'f', 'd1')
OTHER = ('d2',)
WRONG = ('c', 'f', 'd1', 'd2')
UNRESOLVED = ('f', 'd1', 'd2')
KINDS = {'related': RELATED, 'other': OTHER, 'wrong': WRONG, 'verified': ('c',),
         'unresolved': UNRESOLVED}


def _m(name, panel, ladder, r, chains=None, r_rule=R_RULE):
    return dict(name=name, panel=panel, ladder=ladder, r=r, chains=chains, r_rule=r_rule)


MATERIALS = [
    _m('s109', 's109/panels/s109-panel-seed-2100.json',
       f's109/panel/reports/{LAD}/panel-s109-panel-seed-2100.json',
       f's109/panel/reports/{INV}/panel-s109-panel-seed-2100.json',
       's109/panel/chains/q40-panel.jsonl', ('hits', 128)),
    _m('s119', 's119/panels/s119-panel-seed-2190.json',
       f's119/panel-arms/reports/{LAD}/panel-s119-panel-seed-2190.json',
       f's119/panel/reports/{INV}/panel-s119-panel-seed-2190.json', None, (116, 88)),
    _m('s124', 's124/panels/s124-panel-seed-2240.json',
       f's124/panel/reports/{LAD}/panel-s124-panel-seed-2240.json',
       f's124/panel/reports/{INV}/panel-s124-panel-seed-2240.json'),
    _m('s127-30-60', 's127/panels/s127-panel-seed-2270.json',
       f's127/panel/reports/{LAD}/panel-s127-panel-seed-2270-30-60s.json',
       f's127/panel/reports/{INV}/panel-s127-panel-seed-2270-30-60s.json'),
    _m('s127-90', 's127/panels/s127-panel-seed-2270.json',
       f's127/panel/reports/{LAD}/panel-s127-panel-seed-2270-90s.json',
       f's127/panel/reports/{INV}/panel-s127-panel-seed-2270-90s.json'),
    _m('s129', 's129/panels/s129-panel-seed-2291.json',
       f's129/panel/reports/{LAD}/panel-s129-panel-seed-2291.json',
       f's129/panel/reports/{INV}/panel-s129-panel-seed-2291.json'),
] + [
    _m(f's135-c{n}-{kind}', f's135/panels/s135-panel-seed-2351-c{n}-{kind}.json',
       f's135/panel/reports/{LAD}/panel-s135-panel-seed-2351-c{n}-{kind}.json',
       f's135/panel/reports/{INV}/panel-s135-panel-seed-2351-c{n}-{kind}.json',
       f's135/panel/chains/s135-panel-seed-2351-c{n}-{kind}.jsonl')
    for n in range(1, 7) for kind in ('control', 'blend')
]
# Arms on disk left out, and why (the inventory names them).
LEFT_OUT = {
    's109 pilot, s114 pilot and slice checks': 'R searched at quota 20, not the research base',
    's114 panel': 'no R search at quota 40 on its renders; present arm only',
    's116 panel': 'R and the ladder searched different query lists',
    's119 panel (present only)': 'the same renders as s119 panel-arms, which the material uses',
    's124 seen, s128 seen, s136 panel': 'reruns of seen panels (s119, s129) on the same recordings',
    's127 5-conditions-60s, noise-levels': 'reruns of s127\'s recordings; the ladder alone or a fourth length',
    's127, s129 and s135 pilots': 'drawn from seen recordings that can repeat the panels\' own',
}


# --- names ------------------------------------------------------------------------

def clean(path):
    """The path without invisible format characters (session 135's defect:
    a left-to-right mark before a dash hid an artist)."""
    return ''.join(ch for ch in path if unicodedata.category(ch) != 'Cf')


def name_link(detected, played):
    return st.name_link(clean(detected), [clean(p) for p in played])


# --- levels -------------------------------------------------------------------------

def ladder_level(det):
    return det['hits'] if det['windows'] >= 3 else None


def r_level(det):
    reach = ec.r_reach(det)
    return None if reach is None else R_OWN + reach


def level_of(engine, det):
    return ladder_level(det) if engine == 'L' else r_level(det)


def own(engine):
    return LADDER_OWN if engine == 'L' else R_OWN


def grid(engine):
    lo, hi = LADDER_GRID if engine == 'L' else R_GRID
    return lo, hi


# --- classes ------------------------------------------------------------------------

class Context:
    """The classes' inputs: the frozen snapshot, or the trial files of
    2026-12-17 as a labelled reading."""

    def __init__(self, reading='snapshot'):
        base = ec.Context(reading)
        self.of, self.titles, self.documented, self.related = base.of, base.titles, base.documented, base.related
        _, self.members = ql.load_clusters([os.path.join(ROOT, p) for p in ql.CLUSTER_FILES])

    def members_of(self, cid):
        return ql.members_of(self.members, cid)


def measured(ctx, a, b):
    return 'measured' in ctx.related.get(a, {}).get(b, ())


def classify(asset, e, blend, ctx):
    """One class for a detection of `asset` on a query of excerpt `e`."""
    group, _ = npn.group_of(asset, e, blend, ctx.of, ctx.titles, ctx.documented)
    if group != 'd':
        return group
    c = ql.cluster_of(ctx.of, asset)
    if measured(ctx, e['cluster'], c) or (blend and measured(ctx, e['partner']['cluster'], c)):
        return 'f'
    played = list(ctx.members_of(e['cluster']))
    if blend:
        played += ctx.members_of(e['partner']['cluster'])
    return 'd1' if name_link(asset, played) else 'd2'


def eligible_related(e, partnered, indexed, ctx):
    """Whether a relative (a verdict or a measured passage) of the played
    recording, or on a query with an audible partner of the partner, has a
    file in the index: the opportunity for a related-version substitution.
    `indexed` is the collection's indexed files less the panel's excluded."""
    sources = [e['cluster']] + ([e['partner']['cluster']] if partnered else [])
    for c in sources:
        for r in ctx.related.get(c, {}):
            if any(m in indexed for m in ctx.members_of(r)):
                return True
    return False


def has_partner(condition):
    """Conditions whose render holds a second recording audibly: blends and
    plays between two passages of another recording."""
    return condition.startswith(('blend', 'beatmatched', 'amid'))


def canonical(e, ctx):
    """The excerpt with its cluster (and its partner's) taken from the
    frozen cluster map by file, not from the panel file."""
    out = dict(e, cluster=ql.cluster_of(ctx.of, e['asset']))
    if e.get('partner'):
        out['partner'] = dict(e['partner'], cluster=ql.cluster_of(ctx.of, e['partner']['asset']))
    return out


# --- loading ------------------------------------------------------------------------

def length_class(q):
    cond = q['condition']
    if cond.startswith('amid'):
        return 'brief'
    s = q.get('play_seconds') or 30.0
    return str(int(s))


def audio_seconds(q):
    """The query's audio: the excerpt's length, or for a play between two
    passages of another recording (`amid<n>s-...`) its expected length,
    5 s lead + 5 s mean phase + the play + 5 s tail (nas_panel.rs)."""
    cond = q['condition']
    if cond.startswith('amid'):
        return 15.0 + float(cond[4:].split('s-')[0])
    return float(q.get('play_seconds') or 30.0)


def sha256_of(path):
    return ec.sha256_of(path)


_INDEXED = []


def collection_files():
    if not _INDEXED:
        _INDEXED.append({item['asset'] for item in ql.read_json(npn.FILES)})
    return _INDEXED[0]


def load_material(m, ctx):
    """The material's queries, one row each, with both engines' levels per
    class and the wrong detections, after the checks of `equal_cost`:
    the reports are of this panel file, the same queries in the same
    order, the default ladder at 240 and R at quota 40 with the dense
    query, and every confident flag reproduced by its run's rule."""
    panel_path = os.path.join(W, m['panel'])
    panel = ql.read_json(panel_path)
    digest = sha256_of(panel_path)
    reports = {'L': ql.read_json(os.path.join(W, m['ladder'])), 'R': ql.read_json(os.path.join(W, m['r']))}
    for engine, rep in reports.items():
        if rep['panel_sha256'] != digest or rep['panel'] != panel['name']:
            sys.exit(f'{m["name"]} {engine}: the report is not of this panel file')
    if not reports['L']['rule'].startswith('confident: 240 hits in 3 windows') \
            or reports['L']['configuration'] != 'default':
        sys.exit(f'{m["name"]}: the ladder report is not the default matcher at 240')
    rc = reports['R']['configuration']
    if 'quota=40/s' not in rc or 'query-quota=none' not in rc:
        sys.exit(f'{m["name"]}: the invariant report is not quota 40 with the dense query')
    keys = lambda rep: [(q['number'], q['arm'], q['asset'], q['condition'], q['speed_percent'],
                         q.get('play_seconds'), os.path.basename(q['render'])) for q in rep['queries']]
    if keys(reports['L']) != keys(reports['R']):
        sys.exit(f'{m["name"]}: the two engines searched different queries')
    rq = reports['R']['queries']
    if m['chains']:
        rq = npn.joined(reports['R'], ec.wr.chains(os.path.join(W, m['chains'])))
    else:
        rq = [dict(q, dets=q['detections']) for q in rq]
    lq = [dict(q, dets=q['detections']) for q in reports['L']['queries']]
    indexed = collection_files() - set(panel['excluded'])
    rows = []
    floors = {'L': None, 'R': None, 'recanonicalised': 0}
    for ql_, qr in zip(lq, rq):
        raw = panel['excerpts'][ql_['number']]
        if raw['asset'] != ql_['asset']:
            sys.exit(f'{m["name"]}: query {ql_["number"]} is not its excerpt')
        e = canonical(raw, ctx)
        if e['cluster'] != raw['cluster'] or (raw.get('partner') and e['partner']['cluster'] != raw['partner']['cluster']):
            floors['recanonicalised'] += 1
        blend = has_partner(ql_['condition'])
        if blend and not e.get('partner'):
            sys.exit(f'{m["name"]}: query {ql_["number"]} plays a partner the panel does not name')
        row = dict(material=m['name'], arm=ql_['arm'], cluster=e['cluster'], asset=e['asset'],
                   partner=e['partner']['cluster'] if blend else None,
                   condition=ql_['condition'], length=length_class(ql_), seconds=audio_seconds(ql_),
                   key=[m['name'], ql_['number'], ql_['condition'], ql_['speed_percent'],
                        ql_.get('play_seconds')],
                   start=e.get('start_seconds'), eligible=eligible_related(e, blend, indexed, ctx))
        for engine, q in (('L', ql_), ('R', qr)):
            levels = {}
            wrong = []
            for d in q['dets']:
                if engine == 'L':
                    if d['confident'] != ec.ladder_passes(LADDER_OWN, d):
                        sys.exit(f'{m["name"]}: a ladder flag is not 240 hits in 3 windows')
                elif m['r_rule'][0] == 'hits':
                    if d['confident'] != ec.ladder_passes(m['r_rule'][1], d):
                        sys.exit(f'{m["name"]}: an R flag is not its run\'s rule {m["r_rule"]}')
                elif d['confident'] != ec.r_passes(m['r_rule'], d):
                    sys.exit(f'{m["name"]}: an R flag is not its run\'s rule {m["r_rule"]}')
                floors[engine] = d['hits'] if floors[engine] is None else min(floors[engine], d['hits'])
                if engine == 'R' and d.get('lines') is None and d.get('counted') is None:
                    sys.exit(f'{m["name"]}: an R detection holds neither its windows\' hits nor its counted windows')
                lv = level_of(engine, d)
                if lv is None:
                    continue
                k = classify(d['asset'], e, blend, ctx)
                levels[k] = max(levels.get(k, lv), lv)
                if k in WRONG:
                    wrong.append([lv, k, d['asset']])
            wrong.sort(key=lambda x: (-x[0], x[2]))
            row[engine] = dict(levels=levels, wrong=wrong)
        rows.append(row)
    return rows, floors


def load_all(ctx):
    rows, floors = [], {}
    for m in MATERIALS:
        r, f = load_material(m, ctx)
        rows += r
        floors[m['name']] = f
    return rows, floors


# --- families and the split ---------------------------------------------------------

def families(clusters, ctx):
    """Played cluster -> (family key, touches development material): the
    connected sets over same-title links, verdicts and measured passages,
    through clusters that are not played as well. The key is the smallest
    cluster of the whole set, played or not; a set touches development material when one
    of its clusters has a file outside the NAS collection (a corpus
    recording, searched in the development work since session 1)."""
    parent = {}

    def find(x):
        while parent.setdefault(x, x) != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    seen, stack = set(), list(clusters)
    while stack:
        c = stack.pop()
        if c in seen:
            continue
        seen.add(c)
        for o in set(ctx.titles.get(c, ())) | set(ctx.documented.get(c, ())) | set(ctx.related.get(c, {})):
            parent[find(o)] = find(c)
            stack.append(o)
    played = set(clusters)
    comp = defaultdict(list)
    for c in seen:
        comp[find(c)].append(c)
    out = {}
    for members in comp.values():
        keys = sorted(c for c in members if c in played)
        if not keys:
            continue
        dev = any(not m.startswith(ql.NAS_PREFIX) for c in members for m in ctx.members_of(c))
        for c in keys:
            out[c] = (min(members), dev)
    return out


def side_of(family):
    """'development' or 'test', by a hash of the family's key."""
    h = int(hashlib.sha256((SPLIT_SALT + family).encode('utf-8')).hexdigest(), 16)
    return 'development' if h % 2 == 0 else 'test'


EXCLUDED_SIDE = 'excluded: partner on the other side'


def assign(rows, ctx):
    """Each row's family and side. A query whose audible partner's family
    falls on the other side belongs to neither side, so that no recording's
    audio reaches both the calibration and the reading."""
    fam = families(sorted({r['cluster'] for r in rows} | {r['partner'] for r in rows if r['partner']}), ctx)
    for r in rows:
        r['family'], r['dev_material'] = fam[r['cluster']]
        r['side'] = side_of(r['family'])
        if r['partner'] and side_of(fam[r['partner']][0]) != r['side']:
            r['side'] = EXCLUDED_SIDE
    return fam


# --- rates and calibration ------------------------------------------------------------

def kind_level(row, engine, kind):
    lv = [v for k, v in row[engine]['levels'].items() if k in KINDS[kind]]
    return max(lv) if lv else None


def right_level(row, engine, credit=('a', 'b')):
    lv = [v for k, v in row[engine]['levels'].items() if k in credit]
    return max(lv) if lv else None


class Side:
    """One side's rows grouped by family, with the event levels of every
    kind and engine and the right levels of the present arm's slices."""

    def __init__(self, rows):
        self.rows = rows
        self.fams = sorted({r['family'] for r in rows})
        index = {f: i for i, f in enumerate(self.fams)}
        self.fi = [index[r['family']] for r in rows]
        self.seconds = [0.0] * len(self.fams)
        self.eligible = [0] * len(self.fams)
        self.queries = [0] * len(self.fams)
        for r, i in zip(rows, self.fi):
            self.seconds[i] += r['seconds']
            self.eligible[i] += r['eligible']
            self.queries[i] += 1
        # (engine, kind) -> events sorted by level, highest first: (level, family index)
        self.events = {}
        for engine in ('L', 'R'):
            for kind in KINDS:
                ev = [(kind_level(r, engine, kind), i) for r, i in zip(rows, self.fi)]
                ev = [x for x in ev if x[0] is not None]
                ev.sort(key=lambda x: -x[0])
                self.events[(engine, kind)] = ev

    def weights(self, rng=None):
        if rng is None:
            return [1] * len(self.fams)
        n = len(self.fams)
        w = [0] * n
        for _ in range(n):
            w[rng.randrange(n)] += 1
        return w

    @property
    def hours(self):
        return [x / 3600.0 for x in self.seconds]

    def hours_w(self, w):
        return sum(h * x for h, x in zip(self.seconds, w)) / 3600.0

    def risk(self, engine, kind, threshold, w, hw=None):
        """Weighted events at or above the threshold, per hour."""
        n = 0
        for lv, i in self.events[(engine, kind)]:
            if lv < threshold:
                break
            n += w[i]
        hw = self.hours_w(w) if hw is None else hw
        return n / hw if hw else 0.0


def lowest_meeting(events, w, allowed, lo, hi):
    """The smallest integer threshold in [lo, hi] at which the weighted
    count of events at or above it is at most `allowed`; None if even hi
    has more. `events` are (level, family index), highest level first."""
    total = 0
    allowed += 1e-9  # the ceiling times summed seconds, free of rounding
    for lv, i in events:
        if lv < lo:
            break
        total += w[i]
        if total > allowed:
            t = int(lv) + 1
            return max(t, lo) if t <= hi else None
    return lo


def calibrate(side, engine, budget, reading, w):
    """The rule (a threshold on the engine's level) chosen for a budget on
    one side: the most lenient meeting the other-false ceiling and, under
    the strict reading, the related ceiling as well."""
    related, other = budget
    lo, hi = grid(engine)
    hw = side.hours_w(w)
    t = lowest_meeting(side.events[(engine, 'other')], w, other * hw, lo, hi)
    if t is None:
        return None
    if reading == 'strict':
        u = lowest_meeting(side.events[(engine, 'related')], w, related * hw, lo, hi)
        if u is None:
            return None
        t = max(t, u)
    return t


# --- the test side's readings -------------------------------------------------------

def present_slices(rows):
    """Slice name -> predicate on a row: the present arm by length, and by
    condition within each length."""
    out = {}
    lengths = sorted({r['length'] for r in rows if r['arm'] == 'present'})
    for ln in lengths:
        out[f'present {ln}'] = (lambda r, ln=ln: r['arm'] == 'present' and r['length'] == ln)
        for cond in sorted({r['condition'] for r in rows if r['arm'] == 'present' and r['length'] == ln}):
            out[f'present {ln} / {cond}'] = (lambda r, ln=ln, cond=cond: r['arm'] == 'present'
                                             and r['length'] == ln and r['condition'] == cond)
    return out


class Recall:
    """Per family, the right levels of one slice's queries, sorted."""

    def __init__(self, side, pred, credit=('a', 'b')):
        self.n = [0] * len(side.fams)
        self.levels = {e: [[] for _ in side.fams] for e in ('L', 'R')}
        self.pairs = []  # (family index, L level, R level) per query, for paired counts
        for r, i in zip(side.rows, side.fi):
            if not pred(r):
                continue
            self.n[i] += 1
            ll, rl = right_level(r, 'L', credit), right_level(r, 'R', credit)
            self.levels['L'][i].append(-1 if ll is None else ll)
            self.levels['R'][i].append(-1 if rl is None else rl)
            self.pairs.append((i, ll, rl))
        for e in self.levels:
            for x in self.levels[e]:
                x.sort()
        self.active = [i for i, n in enumerate(self.n) if n]

    def queries(self, w):
        return sum(self.n[i] * w[i] for i in self.active)

    def right(self, engine, t, w):
        lv = self.levels[engine]
        return sum(w[i] * (len(lv[i]) - bisect_left(lv[i], t)) for i in self.active if w[i])

    def share(self, engine, t, w):
        q = self.queries(w)
        return 100.0 * self.right(engine, t, w) / q if q else None

    def paired(self, tl, tr):
        a = sum(1 for _, ll, rl in self.pairs if (ll or -1) >= tl and not (rl or -1) >= tr)
        b = sum(1 for _, ll, rl in self.pairs if (rl or -1) >= tr and not (ll or -1) >= tl)
        return {'only_L': a, 'only_R': b}

    def family_mean(self, engine, t):
        lv = self.levels[engine]
        vals = [(len(lv[i]) - bisect_left(lv[i], t)) / self.n[i] for i in self.active]
        return 100.0 * sum(vals) / len(vals) if vals else None


def reading_of(diff, low, high, margin=MARGIN):
    """0740's table: R leads, the ladder leads, no difference, inconclusive."""
    if diff >= margin and low > 0:
        return 'R leads'
    if diff <= -margin and high < 0:
        return 'the ladder leads'
    if low >= -margin and high <= margin:
        return 'no difference'
    return 'inconclusive'


def pct(xs, q):
    xs = sorted(xs)
    if not xs:
        return None
    k = min(len(xs) - 1, max(0, int(round(q * (len(xs) - 1)))))
    return xs[k]


def interval(xs):
    return [pct(xs, 0.025), pct(xs, 0.975)]


def r2(x, digits=2):
    return None if x is None else round(x, digits)


def rounded(xs, digits=2):
    return [r2(x, digits) for x in xs]


NO_CLAIM = 'no ranking claimed (risks not matched on the test side)'


def achieved(side, engine, t, w=None):
    w = w or side.weights()
    out = {}
    hw = side.hours_w(w)
    for kind in KINDS:
        out[kind] = side.risk(engine, kind, t, w, hw) if t is not None else None
    return out


def per_opportunity(side, engine, t):
    """Related substitutions per eligible query and other false names per
    query (unweighted), with the events' counts."""
    rel = sum(1 for r in side.rows if r['eligible'] and (kind_level(r, engine, 'related') or -1) >= t)
    oth = sum(1 for r in side.rows if (kind_level(r, engine, 'other') or -1) >= t)
    elig = sum(r['eligible'] for r in side.rows)
    return {'related_events': rel, 'eligible_queries': elig,
            'related_per_opportunity': round(rel / elig, 5) if elig else None,
            'other_events': oth, 'queries': len(side.rows),
            'other_per_query': round(oth / len(side.rows), 6) if side.rows else None}


def pairs_at(side, engine, t, kinds=WRONG):
    """Recording-file and query-file pairs of the wrong classes passing t,
    by class; the other-false ones named."""
    rec = defaultdict(set)
    qf = defaultdict(set)
    named = []
    for r in side.rows:
        for lv, k, asset in r[engine]['wrong']:
            if lv < t or k not in kinds:
                continue
            qf[k].add((tuple(map(str, r['key'])), asset))
            if (r['cluster'], asset) not in rec[k]:
                rec[k].add((r['cluster'], asset))
                if k == 'd2':
                    named.append(dict(material=r['material'], arm=r['arm'], condition=r['condition'],
                                      played=r['asset'], named=asset, level=lv))
    return {'recording_file': {k: len(v) for k, v in rec.items()},
            'query_file': {k: len(v) for k, v in qf.items()}, 'd2_named': named}


# --- scoring --------------------------------------------------------------------------

def leave_one_out(dev, test, slc, budget, reading):
    """The paired difference at the frozen rules with each test family left
    out, and with each development family that holds an event left out of
    the calibration; their ranges."""
    w1d, w1t = dev.weights(), test.weights()
    tl = calibrate(dev, 'L', budget, reading, w1d)
    tr = calibrate(dev, 'R', budget, reading, w1d)
    if tl is None or tr is None:
        return None
    diffs = []
    for i in slc.active:
        w = list(w1t)
        w[i] = 0
        a, b = slc.share('L', tl, w), slc.share('R', tr, w)
        if a is not None:
            diffs.append(b - a)
    holders = sorted({i for k in ('related', 'other') for e in ('L', 'R') for _, i in dev.events[(e, k)]})
    rules = []
    for i in holders:
        w = list(w1d)
        w[i] = 0
        rules.append((calibrate(dev, 'L', budget, reading, w), calibrate(dev, 'R', budget, reading, w)))
    rl = [x for x, _ in rules if x is not None]
    rr = [y for _, y in rules if y is not None]
    dd = [slc.share('R', y, w1t) - slc.share('L', x, w1t) for x, y in rules if x is not None and y is not None]
    return {'test_families_left_out': [round(min(diffs), 2), round(max(diffs), 2)] if diffs else None,
            'development_families_left_out': len(holders),
            'development_left_out_unmet': sum(1 for x, y in rules if x is None or y is None),
            'L_rule_range': [min(rl), max(rl)] if rl else None,
            'R_rule_range': [min(rr), max(rr)] if rr else None,
            'difference_range': [round(min(dd), 2), round(max(dd), 2)] if dd else None}


def tolerance_check(achieved_l, achieved_r, budget, reading):
    related, other = budget
    kinds = [('other', other)] + ([('related', related)] if reading == 'strict' else [])
    out = {}
    ok = True
    for kind, ceiling in kinds:
        a, b = achieved_l[kind], achieved_r[kind]
        good = a <= TOL_OVER * ceiling and b <= TOL_OVER * ceiling and abs(a - b) <= TOL_GAP * ceiling
        out[kind] = {'L': a, 'R': b, 'ceiling': ceiling, 'within': good}
        ok = ok and good
    out['all_within'] = ok
    return out


def score(rows, boot=BOOT, seed=BOOT_SEED):
    dev = Side([r for r in rows if r['side'] == 'development'])
    test = Side([r for r in rows if r['side'] == 'test'])
    excluded = [r for r in rows if r['side'] == EXCLUDED_SIDE]
    slices = present_slices(test.rows)
    rec = {name: Recall(test, pred) for name, pred in slices.items()}
    rec_a = {name: Recall(test, pred, credit=('a',)) for name, pred in slices.items()}
    primary_slices = [s for s in ('present 30', 'present 60') if s in rec]
    length_slices = [s for s in rec if '/' not in s]
    out = {'sides': {}, 'budgets': [], 'own_rules': {},
           'excluded_partner_other_side': {'queries': len(excluded),
                                           'by_condition': dict(Counter(r['condition'] for r in excluded))}}
    for name, side in (('development', dev), ('test', test)):
        out['sides'][name] = {'queries': len(side.rows), 'families': len(side.fams),
                              'clusters': len({r['cluster'] for r in side.rows}),
                              'hours': round(sum(side.hours), 2),
                              'eligible_queries': sum(side.eligible),
                              'by_arm': dict(Counter(r['arm'] for r in side.rows)),
                              'dev_material_families': sorted({r['family'] for r in side.rows if r['dev_material']})}
    # The engines' own rules on the test side.
    own_t = {'L': LADDER_OWN, 'R': R_OWN}
    out['own_rules'] = {
        'achieved': {e: achieved(test, e, own_t[e]) for e in ('L', 'R')},
        'achieved_development': {e: achieved(dev, e, own_t[e]) for e in ('L', 'R')},
        'per_opportunity': {e: per_opportunity(test, e, own_t[e]) for e in ('L', 'R')},
        'pairs': {e: pairs_at(test, e, own_t[e]) for e in ('L', 'R')},
        'recall': {s: {'L': round(rec[s].share('L', own_t['L'], test.weights()), 2),
                       'R': round(rec[s].share('R', own_t['R'], test.weights()), 2),
                       'exact_cluster_only': {'L': r2(rec_a[s].share('L', own_t['L'], test.weights())),
                                              'R': r2(rec_a[s].share('R', own_t['R'], test.weights()))},
                       'family_mean': {'L': r2(rec[s].family_mean('L', own_t['L'])),
                                       'R': r2(rec[s].family_mean('R', own_t['R']))},
                       'queries': rec[s].queries(test.weights())} | rec[s].paired(own_t['L'], own_t['R'])
                   for s in rec},
    }
    # Bootstrap draws: families resampled on each side, the calibration
    # repeated on each development draw.
    rng = random.Random(seed)
    draws = [(dev.weights(rng), test.weights(rng)) for _ in range(boot)]
    for budget in BUDGETS:
        for reading in READINGS:
            w1d, w1t = dev.weights(), test.weights()
            tl = calibrate(dev, 'L', budget, reading, w1d)
            tr = calibrate(dev, 'R', budget, reading, w1d)
            entry = {'budget': list(budget), 'reading': reading, 'rule': {'L': tl, 'R': tr},
                     'k': None if tr is None else tr - R_OWN}
            if tl is None or tr is None:
                entry['met'] = False
                unmet = sum(1 for wd, _ in draws if calibrate(dev, 'L', budget, reading, wd) is None
                            or calibrate(dev, 'R', budget, reading, wd) is None)
                entry['draws_unmet'] = unmet
                entry['draws_unmet_share'] = round(unmet / len(draws), 4) if draws else None
                out['budgets'].append(entry)
                continue
            entry['met'] = True
            entry['achieved_development'] = {'L': achieved(dev, 'L', tl), 'R': achieved(dev, 'R', tr)}
            entry['achieved_test'] = {'L': achieved(test, 'L', tl), 'R': achieved(test, 'R', tr)}
            entry['per_opportunity_test'] = {'L': per_opportunity(test, 'L', tl),
                                             'R': per_opportunity(test, 'R', tr)}
            entry['pairs_test'] = {'L': pairs_at(test, 'L', tl), 'R': pairs_at(test, 'R', tr)}
            entry['tolerance'] = tolerance_check(entry['achieved_test']['L'], entry['achieved_test']['R'],
                                                 budget, reading)
            # Per draw: rules, recall per slice, achieved risks.
            per = defaultdict(list)
            unmet = 0
            want = set(rec)
            for wd, wt in draws:
                dl = calibrate(dev, 'L', budget, reading, wd)
                dr = calibrate(dev, 'R', budget, reading, wd)
                if dl is None or dr is None:
                    unmet += 1
                    continue
                per['rule L'].append(dl)
                per['rule R'].append(dr)
                for s in want:
                    a, b = rec[s].share('L', dl, wt), rec[s].share('R', dr, wt)
                    if a is None:
                        continue
                    per[f'{s} L'].append(a)
                    per[f'{s} R'].append(b)
                    per[f'{s} diff'].append(b - a)
                hw = test.hours_w(wt)
                for kind in ('related', 'other', 'unresolved', 'verified'):
                    per[f'risk L {kind}'].append(test.risk('L', kind, dl, wt, hw))
                    per[f'risk R {kind}'].append(test.risk('R', kind, dr, wt, hw))
            entry['draws_unmet'] = unmet
            entry['draws_unmet_share'] = round(unmet / len(draws), 4) if draws else None
            entry['intervals_note'] = 'over the draws in which both engines meet the budget'
            entry['rule_interval'] = {'L': interval(per['rule L']), 'R': interval(per['rule R'])}
            entry['risk_interval_test'] = {f'{e} {k}': rounded(interval(per[f'risk {e} {k}']), 4)
                                           for e in ('L', 'R') for k in ('related', 'other', 'unresolved',
                                                                         'verified')}
            entry['recall'] = {}
            for s in sorted(want):
                a, b = rec[s].share('L', tl, w1t), rec[s].share('R', tr, w1t)
                if a is None:
                    continue
                lo, hi = interval(per[f'{s} diff'])
                if lo is None:
                    entry['recall'][s] = {'L': round(a, 2), 'R': round(b, 2), 'interval': None,
                                          'reading': 'no draw met the budget with a query of this slice',
                                          'claim': NO_CLAIM}
                    continue
                d = b - a
                entry['recall'][s] = {
                    'queries': rec[s].queries(w1t), 'families': len(rec[s].active),
                    'clusters': len({r['cluster'] for r in test.rows if slices[s](r)}),
                    'L': round(a, 2), 'R': round(b, 2), 'R_minus_L': round(d, 2),
                    'interval': [round(lo, 2), round(hi, 2)],
                    'L_interval': rounded(interval(per[f'{s} L'])),
                    'R_interval': rounded(interval(per[f'{s} R'])),
                    'reading': reading_of(d, lo, hi),
                    'claim': reading_of(d, lo, hi) if entry['tolerance']['all_within'] else NO_CLAIM,
                    'family_mean': {'L': round(rec[s].family_mean('L', tl), 2),
                                    'R': round(rec[s].family_mean('R', tr), 2)},
                } | rec[s].paired(tl, tr)
                if s in rec_a:
                    entry['recall'][s]['exact_cluster_only'] = {
                        'L': r2(rec_a[s].share('L', tl, w1t)), 'R': r2(rec_a[s].share('R', tr, w1t))}
            entry['leave_one_out'] = {s: leave_one_out(dev, test, rec[s], budget, reading)
                                      for s in primary_slices}
            out['budgets'].append(entry)
    out['primary'] = primary(out, primary_slices)
    out['curves'] = curves(dev, test, rec, rec_a)
    out['strongest_wrong'] = strongest_wrong(rows)
    return out


def primary(out, slices):
    """The registered primary: the strict reading at the most lenient budget
    both engines meet on the development side; the user's reading the same,
    as the registered second reading."""
    res = {}
    for reading in READINGS:
        met = [b for b in out['budgets'] if b['reading'] == reading and b['met']]
        if not met:
            res[reading] = None
            continue
        b = met[-1]
        res[reading] = {'budget': b['budget'], 'rule': b['rule'],
                        'tolerance_within': b['tolerance']['all_within'],
                        'slices': {}}
        for s in slices:
            x = b['recall'].get(s)
            if x is None:
                continue
            claim = x['claim']
            res[reading]['slices'][s] = {'R_minus_L': x.get('R_minus_L'), 'interval': x['interval'],
                                         'table_reading': x['reading'], 'claim': claim}
    return res


def curve_points(engine):
    lo, hi = grid(engine)
    step = 5 if engine == 'L' else 2
    pts = list(range(lo, min(hi, 600) + 1, step)) + list(range(600, hi + 1, 50))
    return sorted(set(pts) | {own(engine)})


def curves(dev, test, rec, rec_a):
    """For each engine and threshold: each side's risks per hour, pooled and
    by arm, and the test side's recall in every present slice (lengths and
    conditions)."""
    out = {}
    parts = {}
    for name, side in (('development', dev), ('test', test)):
        parts[name] = [('all', side)] + [(arm, Side([r for r in side.rows if r['arm'] == arm]))
                                          for arm in ('present', 'absent', 'relatives')]
    for engine in ('L', 'R'):
        rows = []
        for t in curve_points(engine):
            row = {'threshold': t}
            for name, ps in parts.items():
                row[name] = {}
                for arm, side in ps:
                    w = side.weights()
                    hw = side.hours_w(w)
                    row[name][arm] = {k: round(side.risk(engine, k, t, w, hw), 4) for k in KINDS}
            w1t = test.weights()
            row['recall_test'] = {s: r2(rec[s].share(engine, t, w1t)) for s in rec}
            row['recall_test_exact_cluster_only'] = {s: r2(rec_a[s].share(engine, t, w1t)) for s in rec_a}
            rows.append(row)
        out[engine] = rows
    return out


def strongest_wrong(rows):
    """Per engine, the strongest wrong candidate of every query (any level,
    accepted or not), with its class and strength relative to the engine's
    own rule; for the listening pack."""
    out = []
    for r in rows:
        for engine in ('L', 'R'):
            if r[engine]['wrong']:
                lv, k, asset = r[engine]['wrong'][0]
                out.append(dict(engine=engine, played=r['asset'], named=asset, cls=k, level=lv,
                                strength=round(lv / own(engine), 4), material=r['material'],
                                condition=r['condition'], side=r['side'], start=r['start'],
                                length=r['length']))
    return out


# --- the listening pack -------------------------------------------------------------

def band_of(strength):
    for i, (lo, hi) in enumerate(PACK_BANDS):
        if strength >= lo and (hi is None or strength < hi):
            return i
    return None


def pack_frame(candidates, on_purpose):
    """Unordered pairs of the unresolved classes (f, d1, d2), each at its
    largest strength over engines and queries; pairs with a verdict (class
    c) and the pairs included on purpose are outside the frame."""
    best = {}
    for c in candidates:
        if c['cls'] not in UNRESOLVED:
            continue
        key = tuple(sorted((c['played'], c['named'])))
        if key in on_purpose:
            continue
        if key not in best or c['strength'] > best[key]['strength']:
            best[key] = c
    return best


def pack_sample(frame, seed=PACK_SEED, per_band=PACK_PER_BAND):
    """A stratified sample: up to `per_band` pairs from each band, drawn
    without replacement; each pair's probability is n / N of its band."""
    rng = random.Random(seed)
    by_band = defaultdict(list)
    for key, c in frame.items():
        b = band_of(c['strength'])
        if b is not None:
            by_band[b].append(key)
    out = []
    for b in range(len(PACK_BANDS)):
        keys = sorted(by_band[b])
        take = sorted(rng.sample(keys, min(per_band, len(keys))))
        for key in take:
            out.append(dict(frame[key], band=b, band_size=len(keys),
                            probability=round(len(take) / len(keys), 6)))
    return out


def read_pairs(path):
    out = []
    with open(path) as f:
        for line in f:
            if line.strip():
                a, b = line.rstrip('\n').split('\t')
                out.append((a, b))
    return out


# --- commands ---------------------------------------------------------------------------

def dump(obj, path):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, 'w') as f:
        json.dump(obj, f, indent=1, ensure_ascii=False, sort_keys=False)
        f.write('\n')


def inventory(rows, floors):
    out = {}
    for m in MATERIALS:
        rs = [r for r in rows if r['material'] == m['name']]
        arms = {}
        for arm in ('present', 'absent', 'relatives'):
            a = [r for r in rs if r['arm'] == arm]
            if a:
                arms[arm] = {'queries': len(a), 'clusters': len({r['cluster'] for r in a}),
                             'hours': round(sum(r['seconds'] for r in a) / 3600.0, 2)}
        out[m['name']] = {'arms': arms, 'conditions': sorted({r['condition'] for r in rs}),
                          'lengths': sorted({r['length'] for r in rs}),
                          'saved_floor_hits': floors[m['name']],
                          'r_chains': bool(m['chains']), 'r_run_rule': m['r_rule']}
    return out


def cmd_inventory(args):
    ctx = Context()
    rows, floors = load_all(ctx)
    inv = inventory(rows, floors)
    dump({'materials': inv, 'left_out': LEFT_OUT,
          'totals': {'queries': len(rows), 'clusters': len({r['cluster'] for r in rows}),
                     'hours': round(sum(r['seconds'] for r in rows) / 3600.0, 2)}}, args.out)
    for name, x in inv.items():
        print(name, x['arms'], len(x['conditions']), x['lengths'], x['saved_floor_hits'])


def cmd_split(args):
    """The split, from cluster identifiers and stored relations alone (no
    detection is read)."""
    ctx = Context()
    clusters, partners = set(), set()
    for m in MATERIALS:
        panel = ql.read_json(os.path.join(W, m['panel']))
        mixed = any(has_partner(c) for c in panel['conditions'])
        for raw in panel['excerpts']:
            e = canonical(raw, ctx)
            clusters.add(e['cluster'])
            if mixed and e.get('partner'):
                partners.add((e['cluster'], e['partner']['cluster']))
    fam = families(sorted(clusters | {p for _, p in partners}), ctx)
    sides = {c: side_of(f) for c, (f, _) in fam.items()}
    fams = defaultdict(set)
    for c, (f, _) in fam.items():
        fams[f].add(c)
    dev_material = sorted({f for c, (f, d) in fam.items() if d})
    out = {'clusters': len(clusters), 'families': len(fams),
           'by_side': dict(Counter(side_of(f) for f in fams)),
           'clusters_by_side': dict(Counter(sides.values())),
           'largest_family': max(len(v) for v in fams.values()),
           'families_of_two_or_more': sum(1 for v in fams.values() if len(v) > 1),
           'dev_material_families': [{'family': f, 'side': side_of(f), 'clusters': sorted(fams[f])}
                                     for f in dev_material],
           'excerpts_with_a_partner': len(partners),
           'partner_on_the_other_side': sum(1 for c, p in partners if sides[c] != sides[p]),
           'side': sides}
    dump(out, args.out)
    print({k: v for k, v in out.items() if k not in ('side', 'dev_material_families')})
    for x in out['dev_material_families']:
        print('  development material:', x['side'], x['family'])


def cmd_score(args):
    ctx = Context(args.reading)
    rows, floors = load_all(ctx)
    # The split is the registered one under either reading: families from
    # the frozen snapshot.
    assign(rows, ctx if args.reading == 'snapshot' else Context('snapshot'))
    out = score(rows, boot=args.boot)
    out['reading_files'] = args.reading
    out['materials'] = [m['name'] for m in MATERIALS]
    dump(out, args.out)
    print_summary(out)


def print_summary(out):
    for name, s in out['sides'].items():
        print(name, {k: v for k, v in s.items() if k != 'dev_material_families'},
              'dev-material families', len(s['dev_material_families']))
    o = out['own_rules']
    print('own rules, test side: achieved', o['achieved'])
    for s in ('present 30', 'present 60', 'present 90', 'present brief'):
        if s in o['recall']:
            print(f'  {s}: {o["recall"][s]}')
    for b in out['budgets']:
        print(f"budget {b['budget']} {b['reading']}: rules {b['rule']} met {b['met']}")
        if not b['met']:
            continue
        print('   achieved test', b['achieved_test'])
        print('   tolerance', b['tolerance'])
        for s in ('present 30', 'present 60', 'present 90', 'present brief'):
            if s in b['recall']:
                x = b['recall'][s]
                print(f"   {s}: L {x['L']} R {x['R']} diff {x.get('R_minus_L')} {x['interval']} {x['claim']}")
    print('primary', json.dumps(out['primary'], indent=1))


def cmd_pack_pairs(args):
    score_ = ql.read_json(args.score)
    on_purpose = [tuple(p) for p in read_pairs(PACK_17B)]
    frame = pack_frame(score_['strongest_wrong'], {tuple(sorted(p)) for p in on_purpose})
    sample = pack_sample(frame)
    os.makedirs(args.out, exist_ok=True)
    pairs = [(c['played'], c['named']) for c in sample]
    with open(os.path.join(args.out, 'pairs-s138.txt'), 'w') as f:
        for a, b in pairs + on_purpose:
            f.write(f'{a}\t{b}\n')
    sizes = Counter(band_of(c['strength']) for c in frame.values())
    dump({'seed': PACK_SEED, 'bands': PACK_BANDS, 'per_band': PACK_PER_BAND,
          'frame_by_band': {str(b): sizes.get(b, 0) for b in range(len(PACK_BANDS))},
          'sampled': [dict(c, included='sampled') for c in sample],
          'on_purpose': [{'played': a, 'named': b, 'included': 'on purpose (work/listening-2026-12-17b)',
                          'probability': 1.0} for a, b in on_purpose]},
         os.path.join(args.out, 'sample-s138.json'))
    print(f'frame {len(frame)} pairs by band {dict(sizes)}; sampled {len(sample)}; on purpose {len(on_purpose)}')


NAS = '/mnt/atlas/Music/dnb'
FOLLOW_HITS = 40
SHORTEST_PIECE = 5.0
PACK_TEXT = ("A search named B while A played. How are A and B related? The shading shows where the search "
             "lines them up; outside it B plays on at the last alignment, so a difference in arrangement can be heard.")
PACK_CHOICES = [
    ("s", "same recording (another rip, upload or cut of it)", "same"),
    ("t", "another version, but one title: naming B while A plays is right", "same-title"),
    ("v", "different versions: naming B while A plays is wrong", "different-version"),
    ("d", "different tracks that share audio (a sample, a loop or a break)", "shared"),
    ("c", "nothing shared: chance", "chance"),
    ("u", "unsure", "unsure"),
]


def qid(kind, parts):
    """The listening tool's question identifier (FNV-1a over the kind and
    the sorted parts), as `work/listening-2026-12-17b/qid.py`."""
    h = 0xcbf29ce484222325
    for b in [kind.encode(), *[p.encode() for p in sorted(parts, key=lambda s: s.encode())]]:
        for x in b + b'\0':
            h ^= x
            h = (h * 0x100000001b3) & 0xFFFFFFFFFFFFFFFF
    return f'{kind}-{h:016x}'


def absolute(name):
    if name.startswith('second-library/'):
        return f"{NAS}/{name[len('second-library/'):]}"
    return os.path.join(ROOT, 'corpus/library', name)


def clock(seconds):
    return f'{int(seconds) // 60}:{int(seconds) % 60:02d}'


def clip(file, length, start, end, offset, speed, label):
    low, high = max(start, -offset / speed), min(end, (length - offset) / speed)
    if high - low < 0.5:
        return None
    return {'file': file, 'start': round(low, 4), 'end': round(high - 0.0001, 4),
            'offset': offset, 'speed': speed, 'label': label}


def uncovered(spans, low, high):
    parts = [(low, high)]
    for s_, e in spans:
        parts = [p for a, b in parts for p in ((a, min(b, s_)), (max(a, e), b)) if p[1] > p[0]]
    return [p for p in parts if p[1] - p[0] >= SHORTEST_PIECE]


def follow(alignments, file, length, end):
    taken, spans = [], []
    for number, x in enumerate(alignments, 1):
        low, high = x['query_start_seconds'], x['query_end_seconds']
        taken += [(a, number, x) for a, _ in uncovered(spans, low, high)]
        spans.append((low, high))
    taken.sort(key=lambda t: t[0])
    pieces = []
    for i, (start, number, x) in enumerate(taken):
        piece = clip(file, length, start if i else 0.0, taken[i + 1][0] if i + 1 < len(taken) else end,
                     x['offset_seconds'], x['speed'], f'alignment {number}')
        if piece:
            pieces.append(piece)
    return pieces


def question(number, pair):
    """One blind question: nothing in it says which engine named the pair,
    how strongly, or whether it was sampled or included on purpose."""
    a, b = pair['query'], pair['found']
    a_file, b_file = absolute(a), absolute(b)
    a_len, b_len = pair['query_seconds'], pair['found_seconds']
    searches = [s for s in pair['searches'] if s['alignments']]
    if not searches:
        return None
    search = max(searches, key=lambda s: max(x['hits'] for x in s['alignments']))
    floor = min(FOLLOW_HITS, max(x['hits'] for x in search['alignments']) / 2)
    alignments = sorted((x for x in search['alignments'] if x['hits'] >= floor), key=lambda x: -x['hits'])
    top = alignments[0]
    end = round(a_len, 4)
    markers, spans, lines = [], [], []
    for i, x in enumerate(alignments, 1):
        low, high = x['query_start_seconds'], min(x['query_end_seconds'], end)
        line = (f"alignment {i}: A {clock(low)}-{clock(high)}, B {clock(x['found_start_seconds'])}-"
                f"{clock(x['found_end_seconds'])}, B at {(x['speed'] - 1) * 100:+.2f}%")
        lines.append(line)
        spans.append({'start': round(low, 4), 'end': round(high, 4), 'lanes': [0, 1], 'label': line})
        markers.append({'at': round(low, 4), 'label': f'alignment {i} starts', 'kind': 'listen'})
        markers.append({'at': round(high, 4), 'label': f'alignment {i} ends', 'kind': 'edge'})
    pieces = follow(alignments, b_file, b_len, end)
    main = clip(b_file, b_len, 0.0, end, top['offset_seconds'], top['speed'], 'alignment 1, throughout')
    start = clip(b_file, b_len, 0.0, end, 0.0, top['speed'], 'from the file\'s start')
    if not pieces or main is None or start is None:
        return None
    merged = []
    for m in sorted(markers, key=lambda m: m['at']):
        if merged and m['at'] - merged[-1]['at'] < 0.5:
            merged[-1]['label'] += '; ' + m['label']
            if m['kind'] == 'listen':
                merged[-1]['kind'] = 'listen'
        else:
            merged.append(m)
    return {
        'id': qid('relation', [a, b]),
        'kind': 'relation',
        'title': f'{number}. {os.path.splitext(os.path.basename(a))[0]} ~ {os.path.splitext(os.path.basename(b))[0]}',
        'text': PACK_TEXT,
        'details': [f'A is {clock(a_len)} long, B {clock(b_len)}.', 'Alignments, the strongest first:',
                    *lines, 'O plays B at alignment 1 throughout, then from its start.'],
        'files': [a, b],
        'timeline': {'start': 0.0, 'end': end, 'reference': 0},
        'lanes': [
            {'name': 'A', 'pieces': [{'file': a_file, 'start': 0.0, 'end': end, 'offset': 0.0, 'speed': 1.0}]},
            {'name': 'B', 'pieces': pieces, 'main': [main], 'from_start': [start]},
        ],
        'markers': merged,
        'spans': spans,
        'choices': [{'key': k, 'label': label, 'value': value} for k, label, value in PACK_CHOICES],
        'effect': {'type': 'log'},
    }


def cmd_pack(args):
    report = ql.read_json(args.report)
    order = read_pairs(os.path.join(args.out, 'pairs-s138.txt'))
    by = {(p['query'], p['found']): p for p in report}
    rng = random.Random(PACK_SEED + 1)
    shuffled = list(order)
    rng.shuffle(shuffled)
    questions, missing = [], []
    for a, b in shuffled:
        pair = by.get((a, b))
        q = question(len(questions) + 1, pair) if pair else None
        if q is None:
            missing.append((a, b))
            continue
        questions.append(q)
    record_path = os.path.join(args.out, 'sample-s138.json')
    record = ql.read_json(record_path)
    gone = set(missing)
    for item in record['sampled'] + record['on_purpose']:
        item['delivered'] = (item['played'], item['named']) not in gone
    record['delivered_note'] = ('a sampled pair is delivered when `pair` finds an alignment that makes a '
                                'question; the probabilities are those of the draw')
    dump(record, record_path)
    out = os.path.join(args.out, 'questions', '13-pack-s138.json')
    dump({'schema_version': 1, 'title': 'Listening pack, session 138 (blind)',
          'made_by': 'scripts/analysis/risk_curves.py pack', 'questions': questions}, out)
    print(f'{len(questions)} questions; {len(missing)} pairs without an alignment: {missing}; wrote {out}')


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    sub = p.add_subparsers(dest='cmd', required=True)
    a = sub.add_parser('inventory')
    a.add_argument('out')
    a = sub.add_parser('split')
    a.add_argument('out')
    a = sub.add_parser('score')
    a.add_argument('out')
    a.add_argument('--reading', choices=('snapshot', 'trial'), default='snapshot')
    a.add_argument('--boot', type=int, default=BOOT)
    a = sub.add_parser('pack-pairs')
    a.add_argument('score')
    a.add_argument('out')
    a = sub.add_parser('pack')
    a.add_argument('report')
    a.add_argument('out')
    args = p.parse_args(argv)
    {'inventory': cmd_inventory, 'split': cmd_split, 'score': cmd_score,
     'pack-pairs': cmd_pack_pairs, 'pack': cmd_pack}[args.cmd](args)


if __name__ == '__main__':
    main()
