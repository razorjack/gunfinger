#!/usr/bin/env python3
"""Session 137: window rules replayed on fixed evidence (docs/brief-137.md;
experiments 0790-0799).

The harness's `--ladder-evidence` (`ladder_evidence.rs`) saves, for each
query, the ladder's search on the first grid of 10 s windows and the same
search on the second grid (`Grid::Second`, windows 5 s earlier, the
product's shifted windows), before any merge: every detection, and for
each detection of the second pass with 40 hits or more its fitted
alignment and the hits near it (query frame, deviation in reference
frames). A rule is replayed from those hits without another search.

**The second pass's count, replayed** (`measure`): a hit at query frame q
lies in window floor((q + shift) / W), W = 10 s of frames; each window's
hits within 24 frames of the alignment, sorted by deviation, give their
densest run (the first longest run whose deviations lie within 2 frames);
a window counts when its run holds 3 hits or more. The detection's hits
are the counted runs' sum, its windows their number, its span the first
to the last counted hit. Windows starting at g s (g in 0-9) take the
shift (10 - g) mod 10 s; g = 5 is the product's second grid.

**Rules** (H hits; a file is named on a query when one of its candidates
passes; `strengths` gives each rule's value, which passes at H when it
is H or more):

- `L@g`: today's rule, H in 3 counted windows or more, windows from g s.
- `L+S`: the product's second grid (ADR 0027): a detection of the first
  grid's search or of the second grid's search with H in 3 windows, each
  search's own detections (no replay). `L` is the first grid's search.
- `L2r`: `L@0` or `L@5` on the first grid's evidence (the second grid's
  decision with the evidence held fixed).
- `W2`: H in 2 counted windows or more (first grid).
- `V3`, `V4`: windows every 5 s: the counted windows of both grids on
  the first grid's evidence, at least 3 (4) of them, and H distinct hits
  in their counted runs (a hit in two overlapping windows counts once).
- `A15`: H counted hits whose first and last lie 15 s or more apart, any
  windows (first grid; `grid_cost.py`'s and `short_plays.py`'s "B(15)",
  0147's A(15)).
- `S15`: H counted hits holding 15 or more distinct whole seconds after
  the first counted hit (first grid; 0136's B(15), supported time).
- `Z20`: no grid: the aligned hits are the densest run of deviations
  within 2 frames over all the candidate's hits; H of them within some 20 s
  of query time.

Commands:

    window_rules.py check EVIDENCE...
    window_rules.py cost OUT
    window_rules.py panel --panel P --report R --evidence E [--cost COST] OUT
    window_rules.py draw --seed S --present P --absent A --exposed LEDGER OUT
    window_rules.py score --panel P --report R --evidence E --cost COST --seen SEEN OUT

`check` replays each detection on its own grid and counts those whose
hits, windows or span differ from the search's. `cost` reads the shared
panels' development halves searched with the evidence (419 queries,
played file left out, 262 tracks; `work/s137/lines/`) and writes each
rule's related versions named, its wrong files by grid start, and the
matched thresholds. `panel` reads a NAS panel's report and evidence and
writes plays found, misses by condition, the crossing of evidence and
decisions, the continuous start, strangers and the figure's rows.
`draw` draws the fresh panel; `score` reads it once under the rules
frozen in COST and SEEN.

Standard library only.
"""

import argparse
import bisect
import hashlib
import json
import math
import os
import random
import re
import sys
from collections import Counter, defaultdict

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import equal_cost as ec  # noqa: E402
import nas_panel as npl  # noqa: E402
import query_ledger as ql  # noqa: E402
import rule_candidates as rc  # noqa: E402

ROOT = ql.ROOT
S137 = os.path.join(ROOT, 'work', 's137')
LINE_SPAN = 2.0
MIN_RUN = 3
LADDER_RULE = 240
STARTS = list(range(10))
SPAN_SECONDS = 15.0
SUPPORTED_SECONDS = 15
STRETCH_SECONDS = 20.0
H_GRID = range(60, 401)
ALTERNATIVES = ['L2r', 'W2', 'V3', 'V4', 'A15', 'S15', 'Z20']
# Candidates for the registered comparison: every alternative of one
# search but the second grid's own decision, and the plain rule lowered.
CHOICES = ['L', 'W2', 'V3', 'V4', 'A15', 'S15', 'Z20']
BRIEF_LONGEST = 25.0
RULES = ['L', 'L+S'] + [f'L@{g}' for g in STARTS] + ALTERNATIVES
BOOT = 10000
BOOT_SEED = 2360
MARGIN = 3.0
AMID = re.compile(r'^amid(\d+(?:\.\d)?)s-(cut|fade)$')
AMID_LEAD = 5.0


# --- the replay ----------------------------------------------------------------

def shift_of(start, window):
    """The frames added before dividing by the window, for windows that
    start at `start` s (0-9): (10 - start) mod 10 s of frames."""
    return window * ((10 - start) % 10) / 10.0


def densest(devs):
    """The index range of the first longest run of sorted deviations that
    lie within LINE_SPAN (`refine::densest`)."""
    best = (0, 0)
    end = 0
    for s in range(len(devs)):
        end = max(end, s)
        while end < len(devs) and devs[end] - devs[s] <= LINE_SPAN:
            end += 1
        if end - s > best[1] - best[0]:
            best = (s, end)
    return best


def measure(frames, devs, shift, window, reach):
    """The counted windows on one grid: [(window, hit indices)], in window
    order, each window's densest run of 3 hits or more."""
    by = defaultdict(list)
    for i, (q, d) in enumerate(zip(frames, devs)):
        if abs(d) <= reach:
            by[int((q + shift) / window)].append(i)
    out = []
    for w in sorted(by):
        idx = sorted(by[w], key=lambda i: devs[i])
        a, b = densest([devs[i] for i in idx])
        if b - a >= MIN_RUN:
            out.append((w, idx[a:b]))
    return out


def summary(windows, frames):
    hits = sum(len(m) for _, m in windows)
    if not windows:
        return 0, 0, None, None
    first = min(frames[i] for i in windows[0][1])
    last = max(frames[i] for i in windows[-1][1])
    return hits, len(windows), first, last


class Candidate:
    """One detection's saved evidence."""

    def __init__(self, d, record):
        m = d['measured']
        self.frames = m['hit_frames']
        self.devs = m['hit_deviations']
        self.window = record['window_frames']
        self.fps = record['frames_per_second']
        self.reach = record['reach_frames']
        self._grids = {}

    def at(self, start):
        if start not in self._grids:
            self._grids[start] = measure(self.frames, self.devs, shift_of(start, self.window),
                                         self.window, self.reach)
        return self._grids[start]

    def today(self, start):
        hits, windows, _, _ = summary(self.at(start), self.frames)
        return hits if windows >= 3 else 0

    def strengths(self):
        f, fps = self.frames, self.fps
        g0, g5 = self.at(0), self.at(5)
        hits0, windows0, first0, last0 = summary(g0, f)
        out = {f'L@{g}': self.today(g) for g in STARTS}
        out['L2r'] = max(out['L@0'], out['L@5'])
        out['W2'] = hits0 if windows0 >= 2 else 0
        pooled = g0 + g5
        distinct = len({i for _, m in pooled for i in m})
        out['V3'] = distinct if len(pooled) >= 3 else 0
        out['V4'] = distinct if len(pooled) >= 4 else 0
        out['A15'] = hits0 if windows0 and (last0 - first0) / fps >= SPAN_SECONDS else 0
        counted = [f[i] for _, m in g0 for i in m]
        seconds = {int((q - first0) / fps) for q in counted} if counted else set()
        out['S15'] = hits0 if len(seconds) >= SUPPORTED_SECONDS else 0
        out['Z20'] = self.stretch()
        return out

    def stretch(self):
        idx = [i for i, d in enumerate(self.devs) if abs(d) <= self.reach]
        idx.sort(key=lambda i: self.devs[i])
        a, b = densest([self.devs[i] for i in idx])
        times = sorted(self.frames[i] for i in idx[a:b])
        width = STRETCH_SECONDS * self.fps
        best = 0
        for s in range(len(times)):
            e = bisect.bisect_left(times, times[s] + width)
            best = max(best, e - s)
        return best

    def passes_at(self, shift, h):
        hits, windows, _, _ = summary(measure(self.frames, self.devs, shift % self.window, self.window,
                                              self.reach), self.frames)
        return windows >= 3 and hits >= h


def found_shares(cands, h=LADDER_RULE, steps=None):
    """The share of grid starts, uniform over one window, at which today's
    rule at `h` passes for some candidate of `cands` (one play's right
    file), and the share at which it passes at the start or at the start
    5 s later. Exact by default: a candidate's count changes only at the
    shifts where one of its hits within reach crosses a window edge, so the
    shifts are cut there, and 5 s from there for the second decision, for
    every candidate, and each piece is decided at its midpoint. With
    `steps`, at that many evenly spaced shifts instead."""
    if not cands:
        return 0.0, 0.0
    w = cands[0].window
    if steps:
        shifts = [w * k / steps for k in range(steps)]
        weights = [1.0 / steps] * steps
    else:
        cuts = {0.0}
        for c in cands:
            for q, d in zip(c.frames, c.devs):
                if abs(d) <= c.reach:
                    cut = (-q) % w
                    cuts.add(cut)
                    cuts.add((cut - w / 2) % w)
        edges = sorted(cuts) + [w]
        pieces = [(a, b) for a, b in zip(edges, edges[1:]) if b > a]
        shifts = [(a + b) / 2 for a, b in pieces]
        weights = [(b - a) / w for a, b in pieces]
    one = either = 0.0
    for shift, weight in zip(shifts, weights):
        a = any(c.passes_at(shift, h) for c in cands)
        b = a or any(c.passes_at(shift + w / 2, h) for c in cands)
        one += weight * a
        either += weight * b
    return round(one, 6), round(either, 6)


def search_strength(d):
    return d['hits'] if d['windows'] >= 3 else 0


def file_strengths(record):
    """Each file's strength under every rule on one query (the strongest
    of its candidates), and its candidates' evidence."""
    out = {}
    cands = defaultdict(list)

    def entry(asset):
        return out.setdefault(asset, {r: 0 for r in RULES})
    for d in record['first']:
        e = entry(d['asset'])
        e['L'] = max(e['L'], search_strength(d))
        e['L+S'] = max(e['L+S'], search_strength(d))
        if d.get('measured'):
            c = Candidate(d, record)
            cands[d['asset']].append(c)
            for r, v in c.strengths().items():
                e[r] = max(e[r], v)
    for d in record['second']:
        e = entry(d['asset'])
        e['L+S'] = max(e['L+S'], search_strength(d))
    return out, cands


# --- check ---------------------------------------------------------------------

def check_record(record):
    """(measured, differing) detections of both grids, each replayed on its
    own grid."""
    n = bad = 0
    for key, start in (('first', 0), ('second', 5)):
        for d in record[key]:
            if not d.get('measured'):
                continue
            n += 1
            c = Candidate(d, record)
            hits, windows, first, last = summary(c.at(start), c.frames)
            same = (hits == d['hits'] and windows == d['windows'] and first is not None
                    and abs(first / c.fps - d['start_seconds']) < 1e-3
                    and abs(last / c.fps - d['end_seconds']) < 1e-3)
            bad += not same
    return n, bad


def read_evidence(path):
    out = {}
    with open(path) as f:
        for line in f:
            r = json.loads(line)
            if r['label'] in out:
                sys.exit(f'two evidence lines for {r["label"]}')
            out[r['label']] = r
    return out


def cmd_check(args):
    total = {'records': 0, 'measured': 0, 'differ': 0, 'clamped': 0, 'clamped_hits_40': 0}
    for path in args.evidence:
        for r in read_evidence(path).values():
            n, bad = check_record(r)
            for d in r['first'] + r['second']:
                total['clamped'] += bool(d.get('clamped'))
                total['clamped_hits_40'] += bool(d.get('clamped')) and d['hits'] >= 40
            total['records'] += 1
            total['measured'] += n
            total['differ'] += bad
    print(json.dumps(total))
    if total['differ']:
        sys.exit(1)


# --- the cost: the shared panels -----------------------------------------------

SHARED_W = os.path.join(S137, 'w')
SHARED_SAVED = os.path.join(ROOT, 'work', 's134', 'w', 'reports', 'library-other')


class Roles:
    """`grid_cost.Roles`: each scenario's played and related files by their
    duplicate cluster."""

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


def shared_queries():
    """The 419 queries: each file's role and strengths, the report's first
    grid checked against the evidence and against session 134's run."""
    roles = Roles((os.path.join(SHARED_W, 'reports/duplicate-clusters.json'),
                   os.path.join(SHARED_W, 'reports/library-other/duplicate-clusters.json')))
    fam = ec.families()
    out = []
    for name in rc.SHARED:
        report = ql.read_json(os.path.join(SHARED_W, 'reports/library-other', name + '.json'))
        saved = ql.read_json(os.path.join(SHARED_SAVED, name + '.json'))
        left = {q['query']: q for q in report['results'] if q['index'] == 'played left out'}
        old = {q['query']: q for q in saved['results'] if q['index'] == 'played left out'}
        if list(left) != list(old):
            sys.exit(f'{name}: other queries than session 134\'s')
        plan = ql.read_json(os.path.join(ql.REPO, 'docs/panels', name + '.json'))
        scenarios, partner = {s['name']: s for s in plan['scenarios']}, plan.get('blend_partner')
        evidence = {}
        for label, r in read_evidence(os.path.join(S137, 'lines', f'evidence-{name}.jsonl')).items():
            stem = os.path.splitext(os.path.basename(label.split(' | ')[0]))[0]
            if stem in evidence:
                sys.exit(f'{name}: two evidence lines for {stem}')
            evidence[stem] = r
        if set(evidence) != set(left):
            sys.exit(f'{name}: the evidence lines are not one per query')
        for qname, q in left.items():
            fields = ('asset', 'hits', 'windows', 'level')
            if [tuple(d[f] for f in fields) for d in q['detections']] != \
                    [tuple(d[f] for f in fields) for d in old[qname]['detections']]:
                sys.exit(f'{qname}: the first grid differs from session 134\'s')
            r = evidence[qname]
            if [(d['asset'], d['hits'], d['windows']) for d in r['first']] != \
                    [(d['asset'], d['hits'], d['windows']) for d in q['detections']]:
                sys.exit(f'{qname}: the evidence\'s first grid is not the report\'s')
            s = scenarios[q['scenario']]
            strengths, _ = file_strengths(r)
            files = {a: dict(v, role=roles.of(s, a, partner)) for a, v in strengths.items()}
            out.append(dict(panel=name, query=qname, scenario=q['scenario'], family=fam[q['scenario']],
                            files=files))
    return out


def named(files, rule, h, role):
    return [a for a, v in files.items() if v['role'] == role and v[rule] >= h]


def cost_of(queries, rule, h, without=None, role='related'):
    return sum(bool(named(q['files'], rule, h, role)) for q in queries if q['family'] != without)


def matched(queries, rule, target_rule, fams):
    """The first H (lowest up) at which `rule` names no more related
    versions than `target_rule` at 240, on all families and with each left
    out of both sides."""
    def first(without):
        target = cost_of(queries, target_rule, LADDER_RULE, without)
        for h in H_GRID:
            if cost_of(queries, rule, h, without) <= target:
                return h
        return None
    full = first(None)
    left = {f: first(f) for f in fams}
    if full is None or None in left.values():
        return {'full': None}
    return {'full': full, 'families_left_out': left,
            'spread': [min([full, *left.values()]), max([full, *left.values()])],
            'cost': cost_of(queries, rule, full), 'target': cost_of(queries, target_rule, LADDER_RULE)}


def cmd_cost(args):
    qs = shared_queries()
    fams = sorted({q['family'] for q in qs})
    out = {'queries': len(qs), 'families': len(fams),
           'family_sizes': Counter(q['family'] for q in qs)}
    out['at_240'] = {r: {'related': cost_of(qs, r, LADDER_RULE),
                         'other': cost_of(qs, r, LADDER_RULE, role='other'),
                         'played': cost_of(qs, r, LADDER_RULE, role='played')} for r in RULES}
    # Wrong files by grid start (D3): query-file pairs and queries.
    out['by_start'] = {g: {role: {'queries': cost_of(qs, f'L@{g}', LADDER_RULE, role=role),
                                  'pairs': sum(len(named(q['files'], f'L@{g}', LADDER_RULE, role)) for q in qs)}
                           for role in ('played', 'related', 'other')} for g in STARTS}
    out['matched'] = {r: matched(qs, r, 'L+S', fams) for r in ['L'] + ALTERNATIVES}
    out['curves'] = {r: {h: cost_of(qs, r, h) for h in range(60, 401, 20)} for r in ['L', 'L+S'] + ALTERNATIVES}
    out['other_at_matched'] = {r: (cost_of(qs, r, m['full'], role='other') if m['full'] else None)
                               for r, m in out['matched'].items()}
    out['related_files'] = {r: sorted({(q['query'], a) for q in qs
                                       for a in named(q['files'], r, LADDER_RULE, 'related')})
                            for r in ('L', 'L+S', 'L2r')}
    dump(args.out, out)
    print(json.dumps({k: out[k] for k in ('at_240', 'matched', 'other_at_matched')}, indent=1))


# --- NAS panels ------------------------------------------------------------------

def brief_offset(seed):
    """`nas_panel::brief_offset`: the play's place after the lead, in
    seconds, from the render's noise seed."""
    state = (seed ^ 0xb21ef000) & (2 ** 64 - 1)
    state = (state + 0x9e3779b97f4a7c15) & (2 ** 64 - 1)
    z = state
    z = ((z ^ (z >> 30)) * 0xbf58476d1ce4e5b9) & (2 ** 64 - 1)
    z = ((z ^ (z >> 27)) * 0x94d049bb133111eb) & (2 ** 64 - 1)
    z ^= z >> 31
    unit = (z >> 11) / float(1 << 53)
    return math.floor(unit * 10000.0) / 1000.0


def play_onset(panel, excerpt):
    """Query time of a play's first sample (`Condition::Amid`)."""
    return AMID_LEAD + brief_offset(panel['seed'] ^ (excerpt << 8))


def check_report(report, panel, digest):
    if report.get('panel_sha256') != digest or report['panel'] != panel['name']:
        sys.exit('the report is not of this panel file')
    expected = [(e['number'], e['arm'], e['asset'], c, v) for e in panel['excerpts']
                for c in panel['conditions'] for v in panel['speeds_percent']]
    found = [(q['number'], q['arm'], q['asset'], q['condition'], q['speed_percent']) for q in report['queries']]
    if found != expected:
        sys.exit(f'the report does not hold the panel\'s {len(expected)} queries in order')
    if report['engine'] != 'ladder' or report['configuration'] != 'default' or report.get('rungs'):
        sys.exit('the report is not the ladder\'s default matcher')


def panel_rows(args):
    """One row per query: arm, condition, each file's group and strengths,
    and the right file's candidates."""
    panel = ql.read_json(args.panel)
    with open(args.panel, 'rb') as f:
        digest = hashlib.sha256(f.read()).hexdigest()
    report = ql.read_json(args.report)
    check_report(report, panel, digest)
    evidence = read_evidence(args.evidence)
    of, _ = ql.load_clusters([os.path.join(ql.ROOT, p) for p in ql.CLUSTER_FILES])
    titles = npl.cluster_links(npl.same_title_pairs(args.same_titles), of)
    documented = npl.cluster_links([(a, b) for label, a, b, _ in ql.verdict_lines(args.verdicts)
                                    if label == 'different'], of)
    forbidden = {ql.cluster_of(of, p) for p in panel['excluded']}
    for e in panel['excerpts']:
        if e['arm'] != 'present':
            forbidden.add(e['cluster'])
        # Session 135's chunks of controls have no partner.
        if 'partner' in e and (e['partner'].get('arm') or e['arm']) != 'present':
            forbidden.add(e['partner']['cluster'])
    rows = []
    for q in report['queries']:
        r = evidence.get(q['render'])
        if r is None:
            sys.exit(f'{q["render"]}: no evidence line')
        if [(d['asset'], d['hits'], d['windows'], d['confident']) for d in r['first']] != \
                [(d['asset'], d['hits'], d['windows'], d['confident']) for d in q['detections']]:
            sys.exit(f'{q["render"]}: the evidence\'s first grid is not the report\'s')
        e = panel['excerpts'][q['number']]
        m = AMID.match(q['condition'])
        # The present arm holds controls and plays only; other arms may hold
        # blends (session 135's chunks), whose partner is in the audio.
        blend = bool(m) or q['condition'].startswith(('blend-', 'beatmatched-'))
        if q['condition'] != 'control' and not m and (e['arm'] == 'present' or not blend):
            sys.exit(f'{q["render"]}: a condition outside this panel\'s')
        strengths, cands = file_strengths(r)
        files = {}
        for a, v in strengths.items():
            if ql.cluster_of(of, a) in forbidden:
                sys.exit(f'{q["render"]} detects {a}, which the panel leaves out')
            group, via = npl.group_of(a, e, blend, of, titles, documented)
            files[a] = dict(v, group=group, via_partner=via)
        right = [a for a in files if files[a]['group'] in ('a', 'b')]
        row = {'render': q['render'], 'number': e['number'], 'arm': e['arm'], 'cluster': e['cluster'],
               'asset': e['asset'], 'condition': q['condition'],
               'seconds': float(m.group(1)) if m else 30.0,
               'edge': m.group(2) if m else ('intact' if q['condition'] == 'control' else q['condition']),
               'onset': play_onset(panel, e['number']) if m else 0.0, 'files': files,
               'played_paths': sorted(set(e.get('cluster_members') or []) | {e['asset']})}
        # The right file's evidence, for the misses and the continuous start.
        row['right_first'] = [c for a in right for c in cands.get(a, [])]
        row['right_search'] = {
            'first': max([d['hits'] for d in r['first'] if d['asset'] in right] or [0]),
            'first_windows': max([d['windows'] for d in r['first'] if d['asset'] in right] or [0]),
            'second_confident': any(d['confident'] for d in r['second'] if d['asset'] in right),
            'second_measured': [Candidate(d, r) for d in r['second']
                                if d['asset'] in right and d.get('measured')],
            'detected': any(d['asset'] in right for d in r['first']),
        }
        rows.append(row)
    return panel, digest, rows


def right(row, rule, h):
    return any(v['group'] in ('a', 'b') and v[rule] >= h for v in row['files'].values())


def plays(rows, longest=None):
    return [r for r in rows if r['arm'] == 'present' and r['condition'] != 'control'
            and (longest is None or r['seconds'] <= longest)]


def found_table(rows, systems):
    """Plays found per (rule, threshold) by length and edge."""
    out = {}
    for rule, h in systems:
        cell = Counter()
        for r in plays(rows):
            cell[f'{r["seconds"]:g} {r["edge"]}'] += right(r, rule, h)
        cell['all'] = sum(right(r, rule, h) for r in plays(rows))
        out[f'{rule}@{h}'] = dict(cell)
    return out


def miss_conditions(rows):
    """Why the first grid's search misses each play it misses: no candidate
    of the right file, too few hits (below 240), or 240 hits or more in too
    few windows; beside, how many of the missed plays have saved evidence
    of the right file (40 hits or more within the reach)."""
    out = Counter()
    by_hits = Counter()
    unsaved = Counter()
    for r in plays(rows):
        if right(r, 'L', LADDER_RULE):
            continue
        s = r['right_search']
        unsaved[bool(r['right_first'])] += 1
        if not s['detected']:
            why = 'no candidate'
        elif s['first'] < LADDER_RULE:
            why = 'too few hits'
        else:
            why = 'too few windows'
        out[why] += 1
        by_hits[f'{r["seconds"]:g} {r["edge"]}: {why}'] += 1
    return {'all': dict(out), 'by_cell': dict(sorted(by_hits.items())), 'missed': sum(out.values()),
            'with_saved_evidence': unsaved[True], 'without_saved_evidence': unsaved[False]}


def crossing(rows):
    """Evidence of either grid under decisions at starts 0 and 5 (D4), on
    the plays the first grid's search misses."""
    groups = Counter()
    units = []
    cross = Counter()
    for r in plays(rows):
        s = r['right_search']
        first = r['right_first']
        e0d0 = any(c.today(0) >= LADDER_RULE for c in first)
        e0d5 = any(c.today(5) >= LADDER_RULE for c in first)
        e5d5 = any(c.today(5) >= LADDER_RULE for c in s['second_measured'])
        e5d0 = any(c.today(0) >= LADDER_RULE for c in s['second_measured'])
        cross[f'E0D0 {int(e0d0)} E0D5 {int(e0d5)} E5D0 {int(e5d0)} E5D5 {int(e5d5)}'] += 1
        if right(r, 'L', LADDER_RULE):
            continue
        product = s['second_confident']
        if product and e0d5:
            g = 'rescued on unchanged evidence'
        elif product:
            g = 'rescued only with the second grid\'s evidence'
        elif e0d5:
            g = 'rescued only in the replay'
        else:
            g = 'not rescued'
        groups[g] += 1
        units.append((r['cluster'], product, g == 'rescued on unchanged evidence'))
    # The share of the product's rescues made on unchanged evidence, a
    # ratio of sums over every present recording with a missed play,
    # resampled by recording; a draw without a rescue has no share and is
    # left out (their number is reported).
    share = None
    if any(p for _, p, _ in units):
        by = defaultdict(lambda: [0, 0])
        for u, p, x in units:
            by[u][0] += p
            by[u][1] += x
        keys = sorted(by)
        rng = random.Random(BOOT_SEED)

        def frac(sample):
            den = sum(by[u][0] for u in sample)
            return sum(by[u][1] for u in sample) / den if den else None
        draws = [frac([rng.choice(keys) for _ in keys]) for _ in range(BOOT)]
        stats = sorted(x for x in draws if x is not None)
        n = len(stats)
        share = {'share': round(frac(keys), 4), 'low': round(stats[int(0.025 * n)], 4),
                 'high': round(stats[n - 1 - int(0.025 * n)], 4), 'draws_without_a_rescue': BOOT - n,
                 'rescues': sum(p for _, p, _ in units),
                 'recordings_with_a_rescue': len({u for u, p, _ in units if p}),
                 'recordings_resampled': len(keys)}
    return {'groups': dict(groups), 'unchanged_share': share, 'cells': dict(cross)}


def continuous(rows):
    """The share of uniform grid starts at which each play is found by
    today's rule, exactly, and by the start or the start 5 s later (the
    gain of two grids is the difference), on the first grid's evidence;
    beside, the 10 integer starts."""
    by = defaultdict(lambda: {'plays': 0, 'one': 0.0, 'either': 0.0, 'integer': 0, 'integer_either': 0})
    each = []
    for r in plays(rows):
        cell = by[f'{r["seconds"]:g} {r["edge"]}']
        cell['plays'] += 1
        best = found_shares(r['right_first'])
        each.append({'render': r['render'], 'cluster': r['cluster'], 'one': best[0], 'either': best[1]})
        cell['one'] += best[0]
        cell['either'] += best[1]
        cell['integer'] += sum(any(c.today(g) >= LADDER_RULE for c in r['right_first']) for g in STARTS) / 10
        cell['integer_either'] += sum(any(c.today(g) >= LADDER_RULE or c.today((g + 5) % 10) >= LADDER_RULE
                                          for c in r['right_first']) for g in STARTS) / 10
    out = {k: {kk: (round(vv, 3) if isinstance(vv, float) else vv) for kk, vv in v.items()}
           for k, v in sorted(by.items())}
    tot = {k: sum(v[k] for v in by.values()) for k in ('plays', 'one', 'either', 'integer', 'integer_either')}
    out['all'] = {k: round(v, 3) for k, v in tot.items()}
    out['plays_each'] = each
    return out


def figure_rows(rows, systems):
    """Plays found by length, edge, the play's onset within the 10 s window
    (whole seconds, from the replay at every start) and rule."""
    cells = defaultdict(lambda: [0, 0])
    for r in plays(rows):
        for g in STARTS:
            phase = int(((r['onset'] - g) % 10.0) // 1)
            ok = any(c.today(g) >= LADDER_RULE for c in r['right_first'])
            key = (r['seconds'], r['edge'], phase, f'L@{g}')
            cells[key][0] += 1
            cells[key][1] += ok
        phase = int((r['onset'] % 10.0) // 1)
        for rule, h in systems:
            key = (r['seconds'], r['edge'], phase, f'{rule}@{h}')
            cells[key][0] += 1
            cells[key][1] += right(r, rule, h)
    # Rows `L@g` replay today's rule with windows from g s (so each play
    # appears once per start, at its onset's place in that grid); the
    # other rows are each rule as searched, at the play's own onset.
    return [{'seconds': k[0], 'edge': k[1], 'onset_in_window': k[2], 'rule': k[3],
             'plays': v[0], 'found': v[1]} for k, v in sorted(cells.items())]


def errors(rows, rule, h):
    """Per arm, confident files of groups (c), (d) and the surroundings, as
    recording-file pairs (cluster, file) and query-file pairs."""
    out = {}
    for arm in ('present', 'absent', 'relatives'):
        for group in ('c', 'd', 'partner'):
            pairs = set()
            queries = set()
            for r in rows:
                if r['arm'] != arm:
                    continue
                for a, v in r['files'].items():
                    if v['group'] == group and v[rule] >= h:
                        pairs.add((r['cluster'], a))
                        queries.add((r['render'], a))
            out[f'{arm} {group}'] = {'recording_file': len(pairs), 'query_file': len(queries),
                                     'pairs': sorted(pairs), 'query_pairs': sorted(queries)}
    return out


def strongest_wrong(rows, rule, h, arm):
    """The strongest file of group (c) or (d) on `arm` under `rule`, and
    the margin of `h` over it."""
    best = (0, None)
    for r in rows:
        if r['arm'] != arm:
            continue
        for a, v in r['files'].items():
            if v['group'] in ('c', 'd') and v[rule] > best[0]:
                best = (v[rule], (r['render'], a))
    return {'strength': best[0], 'margin': h - best[0], 'where': best[1]}


def strongest_unlinked(rows, rule, h, arm):
    """As `strongest_wrong`, among group (d) files that share no artist and
    no title with the played recording's files (session 135's d2, by
    `stranger_tail.name_link`; added after the registration, beside)."""
    import stranger_tail as st
    best = (0, None)
    for r in rows:
        if r['arm'] != arm:
            continue
        for a, v in r['files'].items():
            if v['group'] == 'd' and v[rule] > best[0] and st.name_link(a, r['played_paths']) is None:
                best = (v[rule], (r['render'], a))
    return {'strength': best[0], 'margin': h - best[0], 'share_of_threshold': round((h - best[0]) / h, 3),
            'where': best[1]}


def paired(rows, a, b, longest=None):
    """b against a on the present arm's plays (of `longest` s or shorter),
    paired by play: only-a and only-b counts with their recordings, and the
    difference in points with a 95% interval from resampling recordings."""
    (ra, ha), (rb, hb) = a, b
    ps = plays(rows, longest)
    xs = [right(r, ra, ha) for r in ps]
    ys = [right(r, rb, hb) for r in ps]
    units = [r['cluster'] for r in ps]
    only_a = [r['cluster'] for r, x, y in zip(ps, xs, ys) if x and not y]
    only_b = [r['cluster'] for r, x, y in zip(ps, xs, ys) if y and not x]
    return {'a': f'{ra}@{ha}', 'b': f'{rb}@{hb}', 'found_a': sum(xs), 'found_b': sum(ys),
            'only_a': len(only_a), 'only_a_recordings': len(set(only_a)),
            'only_b': len(only_b), 'only_b_recordings': len(set(only_b)),
            'diff': ec.boot_diff(xs, ys, units, seed=BOOT_SEED, n=BOOT)}


def reading(diff, margin=MARGIN):
    p, lo, hi = diff['points'], diff['low'], diff['high']
    if p >= margin and lo > 0:
        return 'favours the second grid'
    if p <= -margin and hi < 0:
        return 'favours the alternative'
    if -margin <= lo and hi <= margin:
        return 'no difference'
    return 'inconclusive'


def matched_rules(cost):
    return {r: m['full'] for r, m in cost['matched'].items() if m.get('full')}


def choice_of(rows, matched, cost):
    """The alternative frozen for the registered comparison: of the
    alternatives matched in cost (not `L2r`, the second grid's own
    decision), those naming no file of group (c) or (d) on the absent arm
    are eligible; the one finding the most plays of 11-25 s wins, ties
    going to the larger margin of its threshold over the strongest (c) or
    (d) file on the absent arm, then to the lower attained cost, then to
    the name."""
    best = None
    for r in CHOICES:
        h = matched.get(r)
        if h is None:
            continue
        absent = errors(rows, r, h)
        if absent['absent c']['recording_file'] or absent['absent d']['recording_file']:
            continue
        margin = strongest_wrong(rows, r, h, 'absent')['margin']
        key = (-sum(right(x, r, h) for x in plays(rows, BRIEF_LONGEST)), -margin,
               cost['matched'][r]['cost'], r)
        if best is None or key < best[0]:
            best = (key, r, h)
    return {'alternative': best[1], 'threshold': best[2], 'plays_found': -best[0][0],
            'absent_margin': -best[0][1], 'attained_cost': best[0][2]} if best else None


def panel_out(args):
    panel, digest, rows = panel_rows(args)
    base = [('L', LADDER_RULE), ('L+S', LADDER_RULE)] + [(r, LADDER_RULE) for r in ALTERNATIVES]
    cost = ql.read_json(args.cost) if args.cost else None
    matched = matched_rules(cost) if cost else {}
    at_matched = [(r, h) for r, h in sorted(matched.items())]
    systems = base + [x for x in at_matched if x not in base]
    out = {'panel': panel['name'], 'panel_sha256': digest, 'verdicts': args.verdicts,
           'same_titles': args.same_titles,
           'distinct': {arm: len({r['cluster'] for r in rows if r['arm'] == arm})
                        for arm in ('present', 'absent', 'relatives')},
           'plays': len(plays(rows)), 'brief_plays': len(plays(rows, BRIEF_LONGEST))}
    out['found'] = found_table(rows, systems)
    out['found_starts'] = found_table(rows, [(f'L@{g}', LADDER_RULE) for g in STARTS])
    out['misses'] = miss_conditions(rows)
    out['crossing'] = crossing(rows)
    out['continuous'] = continuous(rows) if not args.no_continuous else None
    out['errors'] = {f'{r}@{h}': errors(rows, r, h) for r, h in systems}
    out['strongest_absent'] = {f'{r}@{h}': strongest_wrong(rows, r, h, 'absent') for r, h in systems}
    out['strongest_unlinked_absent'] = {f'{r}@{h}': strongest_unlinked(rows, r, h, 'absent') for r, h in systems}
    out['paired_240'] = {r: paired(rows, ('L', LADDER_RULE), (r, LADDER_RULE)) for r in ['L+S'] + ALTERNATIVES}
    out['paired_matched'] = {f'{r}@{h}': paired(rows, (r, h), ('L+S', LADDER_RULE), BRIEF_LONGEST)
                             for r, h in at_matched}
    out['choice'] = choice_of(rows, matched, cost) if cost else None
    out['figure'] = figure_rows(rows, systems)
    return out, rows


def cmd_panel(args):
    out, _ = panel_out(args)
    dump(args.out, out)
    for k in ('found', 'misses', 'crossing', 'choice'):
        print(k, json.dumps(out[k]))
    if out['continuous']:
        print('continuous', json.dumps(out['continuous']['all']))


# --- the fresh panel ---------------------------------------------------------------

CONDITIONS = ['control'] + [f'amid{s}s-{j}' for s in ('11', '15', '20', '22.1', '25', '30', '44.1')
                            for j in ('cut', 'fade')]
SPEEDS = [-3.0]
LONGEST = 44.1


def cmd_draw(args):
    lengths, of, members, exposed, related = npl.load_inputs(args.exposed)
    ineligible = npl.ineligible_paths(ql.read_json(npl.CANDIDATES_0065))
    sizes = {'present': args.present, 'absent': args.absent, 'relatives': 0}
    excerpts, excluded = npl.draw(args.seed, sizes, lengths, of, members, exposed, related,
                                  ineligible, set(lengths), excerpt=math.ceil(LONGEST) + 1.0)
    import short_plays as sp
    sp.surround(args.seed, excerpts)
    name = f's137-panel-seed-{args.seed}'
    panel = {
        'name': name, 'seed': args.seed, 'drawn_by': 'scripts/analysis/window_rules.py draw',
        'sizes': sizes, 'conditions': CONDITIONS,
        'speeds_percent': SPEEDS, 'excluded': excluded, 'excerpts': excerpts, 'design': 's129',
        'exposed_from': os.path.relpath(os.path.abspath(args.exposed), ql.ROOT),
    }
    dump(args.out, panel)
    counts = Counter(e['arm'] for e in excerpts)
    print(f'{name}: {dict(counts)}, {len(excluded)} files left out, '
          f'{len(excerpts) * len(CONDITIONS) * len(SPEEDS)} queries; wrote {args.out}')


def cmd_score(args):
    """The registered reading (0790): L+S at 240 against the alternative
    frozen in the seen panel's score (its SHA-256 given) at its threshold
    from COST, paired by play over the present arm's plays of 11-25 s."""
    with open(args.seen_score, 'rb') as f:
        if hashlib.sha256(f.read()).hexdigest() != args.seen_sha256:
            sys.exit('the seen score is not the registered one')
    with open(args.cost, 'rb') as f:
        if hashlib.sha256(f.read()).hexdigest() != args.cost_sha256:
            sys.exit('the cost is not the registered one')
    with open(args.panel, 'rb') as f:
        if hashlib.sha256(f.read()).hexdigest() != args.panel_sha256:
            sys.exit('the panel is not the registered one')
    for path in (args.verdicts, args.same_titles):
        with open(path, 'rb') as f:
            digest = hashlib.sha256(f.read()).hexdigest()
        if digest not in ec.SNAPSHOT.values():
            sys.exit(f'{path} is not the frozen snapshot: the primary reads the snapshot only')
    choice = ql.read_json(args.seen_score)['choice']
    cost = ql.read_json(args.cost)
    best, h = choice['alternative'], choice['threshold']
    if matched_rules(cost).get(best) != h:
        sys.exit('the frozen threshold is not the cost\'s matched one')
    out, rows = panel_out(args)
    # The fresh panel's own best alternative is reported under another
    # name: the registered choice is the seen panel's.
    out['best_on_this_panel_not_registered'] = out.pop('choice')
    if not plays(rows, BRIEF_LONGEST):
        sys.exit('no plays of 11-25 s on the present arm')
    prim = paired(rows, (best, h), ('L+S', LADDER_RULE), BRIEF_LONGEST)
    out['primary'] = dict(prim, reading=reading(prim['diff']), margin_points=MARGIN, alternative=best,
                          threshold=h, plays='present arm, plays of 11.0-25 s')
    dump(args.out, out)
    print('primary', json.dumps(out['primary']))


def dump(path, out):
    with open(path, 'w') as f:
        json.dump(out, f, indent=1, sort_keys=True, default=str)
        f.write('\n')


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest='cmd', required=True)
    c = sub.add_parser('check')
    c.add_argument('evidence', nargs='+')
    c = sub.add_parser('cost')
    c.add_argument('out')
    for name in ('panel', 'score'):
        c = sub.add_parser(name)
        c.add_argument('--panel', required=True)
        c.add_argument('--report', required=True)
        c.add_argument('--evidence', required=True)
        c.add_argument('--cost', required=(name == 'score'))
        c.add_argument('--verdicts', default=npl.VERDICTS)
        c.add_argument('--same-titles', default=npl.SAME_TITLES)
        c.add_argument('--no-continuous', action='store_true')
        if name == 'score':
            c.add_argument('--seen-score', required=True)
            c.add_argument('--seen-sha256', required=True)
            c.add_argument('--cost-sha256', required=True)
            c.add_argument('--panel-sha256', required=True)
        c.add_argument('out')
    c = sub.add_parser('draw')
    c.add_argument('--seed', type=int, required=True)
    c.add_argument('--present', type=int, required=True)
    c.add_argument('--absent', type=int, required=True)
    c.add_argument('--exposed', required=True)
    c.add_argument('out')
    args = p.parse_args(argv)
    {'check': cmd_check, 'cost': cmd_cost, 'panel': cmd_panel, 'draw': cmd_draw, 'score': cmd_score}[args.cmd](args)


if __name__ == '__main__':
    main()
