#!/usr/bin/env python3
"""Session 146: what each part of the ladder buys, measured by taking it
away (docs/brief-146.md; experiments 0890-0899).

The arms (each the default with one part removed, replaced or added):

- `default`: both ladders (41 turntable and 41 key-locked rungs), the
  fitted matcher (first pass on the index less its fullest 1% of posting
  lists, the second pass), 240 hits in 3 windows of 10 s. Searched once
  with `--ladder-evidence`, which also saves the hits each rule below
  needs, so that the rule arms are replayed (session 137, `window_rules`).
- `original`: one first-pass rung, the turntable rung at the original
  speed (`--ladder original`); the second pass still fits the speed of
  what that rung finds. Read against `turntable`, so that the key-locked
  rungs are not counted with the speed search.
- `turntable`: the turntable ladder alone (`--ladder turntable`): no key
  lock.
- `first-pass`: the default without its second pass (`--first-pass-only`),
  its detections on the first pass's scale, confident at H hits in 3
  windows, H chosen on development material (`calibrate`).
- `hits-alone` (replayed): H counted hits on the first grid in any number
  of counted windows (`T1`), H chosen on development material.
- `second-grid` (replayed): the product's second grid, either search's own
  detections at 240 hits in 3 windows (`L+S`).
- `windows-5s` (replayed): windows every 5 s on one search, 3 or more
  counted windows and 200 distinct hits (`V3` at 200, session 137's
  registered choice).

Thresholds chosen by `calibrate` name no more related versions than the
default at 240 on the shared panels' development halves (419 queries, the
played file left out, 262 tracks; session 137's construction,
`window_rules.matched`): `hits-alone` from session 137's saved evidence,
`first-pass` from that material searched with `--first-pass-only`.

Commands:

    ladder_ablation.py draw --seed S --exposed LEDGER OUTDIR
    ladder_ablation.py calibrate --first-pass-reports DIR OUT
    ladder_ablation.py score --panels P... --runs DIR --calibration C OUT

`draw` writes nine panel files from one draw: per block (three), the
present arm at -3%, the present arm at the original speed, and the
left-out arms (absent, relatives); every file leaves out the same files,
so that every run searches the same index. `score`
reads every arm's reports of every panel searched and writes the table.
The cost of each searched run is its CPU time over its queries' audio.

Standard library only.
"""

import argparse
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
import nas_panel as npl  # noqa: E402
import query_ledger as ql  # noqa: E402
import window_rules as wr  # noqa: E402

ROOT = ql.ROOT
S146 = os.path.join(ROOT, 'work', 's146')

# --- the material ----------------------------------------------------------------

BASE_SPEED = -3.0
# Cut after the pause of 02:05-03:30 (brief 146, D9): fewer conditions,
# more recordings per cell.
TURNTABLE = ['speed-8pct', 'speed-5pct', 'speed+2pct', 'speed+6pct']
KEY_LOCK = ['key-lock-5pct', 'key-lock+2pct', 'key-lock+6pct']
DAMAGE = ['pitch-ride-2pct', 'pink-noise-snr-0db', 'beatmatched--6db']
LENGTHS = ['amid15s-cut', 'amid30s-cut']
BASE_CONDITIONS = ['control'] + TURNTABLE + KEY_LOCK + DAMAGE + LENGTHS
# A third file per block: the present excerpts at the original speed and
# at the ladder's fastest rung (review 1). A condition of the panel's own
# speed is named with `@0` when that speed is 0.
NATIVE_SPEED = 0.0
NATIVE_FILE_CONDITIONS = ['control']
NATIVE = ['control@0']
PRESENT_CONDITIONS = BASE_CONDITIONS + NATIVE
LEFT_OUT_CONDITIONS = ['control', 'speed-5pct', 'key-lock+2pct', 'amid15s-cut']
LONGEST = 30.0
BLOCKS = 3
SIZES = {'present': 180, 'absent': 120, 'relatives': 40}
# The timed pilot: seen recordings only (`nas_panel.draw`'s pilot rule).
PILOT_SIZES = {'present': 6, 'absent': 4, 'relatives': 0}
# Condition groups for the table.
GROUPS = {
    'all': PRESENT_CONDITIONS,
    'turntable': ['control@0', 'control'] + TURNTABLE,
    'key lock': KEY_LOCK,
    'damage': DAMAGE,
    'short plays': LENGTHS,
}

# --- the arms --------------------------------------------------------------------

DEFAULT_RULE = 240
V3_RULE = 200
# (arm, run, rule key, threshold or None for a calibrated one)
ARMS = [
    ('default', 'default', 'L', DEFAULT_RULE),
    ('original', 'original', 'L', DEFAULT_RULE),
    ('turntable', 'turntable', 'L', DEFAULT_RULE),
    ('first-pass', 'first-pass', 'L', None),
    ('hits-alone', 'default', 'T1', None),
    ('second-grid', 'default', 'L+S', DEFAULT_RULE),
    ('windows-5s', 'default', 'V3', V3_RULE),
]
RUNS = ['default', 'original', 'turntable', 'first-pass']
# Each part: the arm with it, the arm without it (for the additions, the
# arm that adds it against the default), and the conditions it was made
# for. The speed search is read against the turntable arm, so that the
# key-locked rungs are not counted with it (review 1).
PARTS = [
    ('speed search', 'turntable', 'original', 'all'),
    ('key lock', 'default', 'turntable', 'key lock'),
    ('second pass', 'default', 'first-pass', 'all'),
    ('3 windows', 'default', 'hits-alone', 'all'),
    ('second grid (added)', 'default', 'second-grid', 'short plays'),
    ('windows every 5 s (added)', 'default', 'windows-5s', 'short plays'),
]
BOOT = 10000
BOOT_SEED = 2460
MARGIN = 3.0  # points of recall
AMID = re.compile(r'^amid(\d+(?:\.\d)?)s-(cut|fade)$')


def dump(path, out):
    with open(path, 'w') as f:
        json.dump(out, f, indent=1, ensure_ascii=False, sort_keys=False)
        f.write('\n')


def sha256(path):
    with open(path, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()


# --- draw ------------------------------------------------------------------------

def blocks_of(excerpts, blocks=BLOCKS):
    """Each arm's excerpts split into `blocks` blocks in draw order (block
    k takes the k-th share of every arm), renumbered from 0 per file."""
    out = [[] for _ in range(blocks)]
    for arm in ('present', 'absent', 'relatives'):
        of_arm = [e for e in excerpts if e['arm'] == arm]
        size = math.ceil(len(of_arm) / blocks)
        for k in range(blocks):
            out[k].extend(of_arm[k * size:(k + 1) * size])
    return out


def panel_file(name, seed, excerpts, excluded, conditions, exposed, speed=BASE_SPEED):
    excerpts = [dict(e, number=i) for i, e in enumerate(excerpts)]
    sizes = Counter(e['arm'] for e in excerpts)
    return {
        'name': name, 'seed': seed, 'drawn_by': 'scripts/analysis/ladder_ablation.py draw',
        'sizes': {arm: sizes.get(arm, 0) for arm in ('present', 'absent', 'relatives')},
        'conditions': conditions, 'speeds_percent': [speed], 'excluded': excluded,
        'excerpts': excerpts, 'design': 's146', 'exposed_from': exposed,
    }


def cmd_draw(args):
    """The draw: present and absent recordings never used as queries (the
    ledger `--exposed`); no cluster with an indexed relative is left
    unexposed (sessions 135 and 137), so the relatives arm is drawn from
    seen clusters by `short_plays.with_seen_relatives` and marked `seen`."""
    lengths, of, members, exposed, related = npl.load_inputs(args.exposed)
    ineligible = npl.ineligible_paths(ql.read_json(npl.CANDIDATES_0065))
    pilot = bool(args.pilot)
    sizes = dict(PILOT_SIZES if pilot else SIZES, relatives=0)
    excerpts, excluded = npl.draw(args.seed, sizes, lengths, of, members, exposed, related,
                                  ineligible, set(lengths), pilot=pilot,
                                  excerpt=math.ceil(LONGEST) + 1.0)
    import short_plays as sp
    if not pilot:
        seen = argparse.Namespace(relatives=0, seen_ledger=args.exposed, seen_seed=args.seed + 1,
                                  seen_avoid=[], seen_relatives=SIZES['relatives'])
        excerpts, excluded = sp.with_seen_relatives(seen, excerpts, excluded, sizes)
    sp.surround(args.seed, excerpts)
    rel_exposed = os.path.relpath(os.path.abspath(args.exposed), ROOT)
    os.makedirs(args.outdir, exist_ok=True)
    written = []
    for k, block in enumerate(blocks_of(excerpts, 1 if pilot else BLOCKS), start=1):
        for part, conditions, speed in (('present', BASE_CONDITIONS, BASE_SPEED),
                                        ('left-out', LEFT_OUT_CONDITIONS, BASE_SPEED),
                                        ('native', NATIVE_FILE_CONDITIONS, NATIVE_SPEED)):
            chosen = [e for e in block if (e['arm'] == 'present') == (part != 'left-out')]
            name = f"s146-{'pilot' if pilot else 'seed'}-{args.seed}-b{k}-{part}"
            panel = panel_file(name, args.seed, chosen, excluded, conditions, rel_exposed, speed)
            path = os.path.join(args.outdir, name + '.json')
            dump(path, panel)
            written.append((path, panel['sizes'], len(chosen) * len(conditions)))
    for path, s, q in written:
        print(f'{os.path.basename(path)}: {s}, {q} queries')
    print(f'{len(excluded)} files left out in every file')


# --- the rules on saved evidence -------------------------------------------------

def t1_strength(cand):
    """`T1`: the counted hits on the first grid, in any number of counted
    windows (one or more)."""
    hits, windows, _, _ = wr.summary(cand.at(0), cand.frames)
    return hits if windows >= 1 else 0


_WR_FILE_STRENGTHS = wr.file_strengths


def file_strengths(record):
    """`window_rules.file_strengths` with `T1` added for each file (the
    strongest of its candidates)."""
    out, cands = _WR_FILE_STRENGTHS(record)
    for asset, e in out.items():
        e['T1'] = max([t1_strength(c) for c in cands.get(asset, [])] or [0])
    return out, cands


# --- calibrate -------------------------------------------------------------------

def shared_with_t1():
    """Session 137's 419 shared queries with `T1` among each file's
    strengths: its own reader, with this module's `file_strengths` in place
    of its own for the duration of the call."""
    saved = wr.file_strengths
    wr.file_strengths = file_strengths
    try:
        return wr.shared_queries()
    finally:
        wr.file_strengths = saved


def shared_first_pass(qs, reports_dir):
    """The same queries searched with `--first-pass-only`: each file's
    strength `P` (hits when in 3 windows or more), with the roles of
    session 137's construction. The queries must be those of `qs`."""
    roles = wr.Roles((os.path.join(wr.SHARED_W, 'reports/duplicate-clusters.json'),
                      os.path.join(wr.SHARED_W, 'reports/library-other/duplicate-clusters.json')))
    by = {(q['panel'], q['query']): q for q in qs}
    out = []
    for name in wr.rc.SHARED:
        report = ql.read_json(os.path.join(reports_dir, name + '.json'))
        plan = ql.read_json(os.path.join(ql.REPO, 'docs/panels', name + '.json'))
        scenarios, partner = {s['name']: s for s in plan['scenarios']}, plan.get('blend_partner')
        left = [q for q in report['results'] if q['index'] == 'played left out']
        if any(d.get('fitted') is not False for q in left for d in q['detections']):
            sys.exit(f'{name}: a detection of the second pass in the first-pass report')
        if any('error' in q for q in left):
            sys.exit(f'{name}: a failed query in the first-pass report')
        for q in left:
            base = by.get((name, q['query']))
            if base is None:
                sys.exit(f'{name} {q["query"]}: not among session 137\'s queries')
            files = {}
            for d in q['detections']:
                s = wr.search_strength(d)
                e = files.setdefault(d['asset'], {'P': 0, 'role': roles.of(scenarios[q['scenario']],
                                                                            d['asset'], partner)})
                e['P'] = max(e['P'], s)
            out.append(dict(panel=name, query=q['query'], family=base['family'], files=files))
    if len(out) != len(qs):
        sys.exit(f'{len(out)} first-pass queries, not {len(qs)}')
    return out


def matched_to(queries, rule, target, fams, grid=wr.H_GRID):
    """The lowest H at which `rule` names no more related versions than
    `target` (a count per family left out: `target(without)`), on all
    families and with each family left out of both sides."""
    def first(without):
        t = target(without)
        for h in grid:
            if wr.cost_of(queries, rule, h, without) <= t:
                return h
        return None
    full = first(None)
    left = {f: first(f) for f in fams}
    if full is None or None in left.values():
        return {'full': None}
    return {'full': full, 'families_left_out': left,
            'spread': [min([full, *left.values()]), max([full, *left.values()])],
            'cost': wr.cost_of(queries, rule, full), 'target': target(None)}


def cmd_calibrate(args):
    qs = shared_with_t1()
    fams = sorted({q['family'] for q in qs})

    def target(without):
        return wr.cost_of(qs, 'L', DEFAULT_RULE, without)
    out = {'queries': len(qs), 'families': len(fams),
           'default_related': target(None),
           'default_other': wr.cost_of(qs, 'L', DEFAULT_RULE, role='other')}
    t1 = matched_to(qs, 'T1', target, fams)
    out['hits-alone'] = dict(t1, rule='T1', other=(wr.cost_of(qs, 'T1', t1['full'], role='other')
                                                    if t1['full'] else None))
    fp = shared_first_pass(qs, args.first_pass_reports)
    p = matched_to(fp, 'P', target, fams)
    out['first-pass'] = dict(p, rule='P', other=(wr.cost_of(fp, 'P', p['full'], role='other')
                                                  if p['full'] else None))
    out['curves'] = {
        'L': {h: wr.cost_of(qs, 'L', h) for h in range(60, 401, 20)},
        'T1': {h: wr.cost_of(qs, 'T1', h) for h in range(60, 401, 20)},
        'P': {h: wr.cost_of(fp, 'P', h) for h in range(60, 401, 20)},
    }
    out['first_pass_reports'] = os.path.relpath(os.path.abspath(args.first_pass_reports), ROOT)
    dump(args.out, out)
    print(json.dumps({k: out[k] for k in ('default_related', 'default_other')}, indent=1))
    for arm in ('hits-alone', 'first-pass'):
        print(arm, {k: out[arm].get(k) for k in ('full', 'spread', 'cost', 'other')})


def thresholds(calibration):
    """Each arm's (rule key, H), with the calibrated thresholds filled in."""
    out = {}
    for arm, _run, rule, h in ARMS:
        if h is None:
            h = calibration[arm]['full']
            if h is None:
                sys.exit(f'{arm}: no calibrated threshold')
        out[arm] = (rule, h)
    return out


# --- score -----------------------------------------------------------------------

RUN_DIRS = {'default': 'default', 'original': 'original', 'turntable': 'turntable',
            'first-pass': 'first_pass'}


def report_path(runs, run, panel_name):
    """Each run has its own work directory under `runs`, with the default
    reports' name (`reports/library-nas-dnb-peaks/panel-<name>.json`)."""
    return os.path.join(runs, RUN_DIRS[run], 'reports/library-nas-dnb-peaks', f'panel-{panel_name}.json')


def render_key(path):
    """A render's path below its run's `nas-panel/`, the same in every run
    (each run's `nas-panel` is a link to the same renders)."""
    if '/nas-panel/' not in path:
        sys.exit(f'{path}: not a panel render')
    return path.split('/nas-panel/', 1)[1]


def expected_queries(panel):
    return [(e['number'], e['arm'], e['asset'], c, v) for e in panel['excerpts']
            for c, v in npl.query_plan(panel['conditions'], panel['speeds_percent'])]


def check_run(report, panel, digest, run):
    if report.get('panel_sha256') != digest or report['panel'] != panel['name']:
        sys.exit(f'{run}: the report is not of panel {panel["name"]}')
    found = [(q['number'], q['arm'], q['asset'], q['condition'], q['speed_percent'])
             for q in report['queries']]
    if found != expected_queries(panel):
        sys.exit(f'{run}: the report does not hold the panel\'s queries in order')
    if report['engine'] != 'ladder' or report.get('conditions_searched') or report.get('lengths_searched'):
        sys.exit(f'{run}: not a full ladder run')
    fitted = 'confident: 240 hits in 3 windows; possible: 60 hits'
    first = 'confident: 200 hits in 3 windows; possible: 60 hits'
    want = {'default': ('default', None, fitted),
            'original': ('default', 'turntable 1 rungs 1.000..1.000; key lock 0 rungs', fitted),
            'turntable': ('default', 'turntable 41 rungs 0.920..1.080; key lock 0 rungs', fitted),
            'first-pass': ('first-pass-only', None, first)}[run]
    if report['configuration'] != want[0]:
        sys.exit(f'{run}: configuration {report["configuration"]}, not {want[0]}')
    rungs = report.get('rungs')
    if (want[1] is None) != (rungs is None) or (want[1] and want[1] not in rungs):
        sys.exit(f'{run}: rungs {rungs}')
    if report['rule'] != want[2]:
        sys.exit(f'{run}: rule {report["rule"]}')


def snapshot(args):
    of, _ = ql.load_clusters([os.path.join(ROOT, p) for p in ql.CLUSTER_FILES])
    titles = npl.cluster_links(npl.same_title_pairs(args.same_titles), of)
    documented = npl.cluster_links([(a, b) for label, a, b, _ in ql.verdict_lines(args.verdicts)
                                    if label == 'different'], of)
    return of, titles, documented


def forbidden_clusters(panel, of):
    out = {ql.cluster_of(of, p) for p in panel['excluded']}
    for e in panel['excerpts']:
        if e['arm'] != 'present':
            out.add(e['cluster'])
    return out


def condition_key(query, panel):
    """The condition's name in the table: `control@0` for the control of
    a file whose panel speed is 0, otherwise the harness's name."""
    if panel['speeds_percent'] == [NATIVE_SPEED] and npl.own_speed(query['condition']) is None:
        return query['condition'] + '@0'
    return query['condition']


def is_blend(condition):
    return bool(AMID.match(condition)) or condition.startswith(('blend-', 'beatmatched-'))


def grouped(files, e, condition, of, titles, documented, forbidden, label):
    """{file: group} for one query's files (`nas_panel.group_of`); a file
    of a left-out cluster stops the scoring."""
    out = {}
    for a in files:
        if ql.cluster_of(of, a) in forbidden:
            sys.exit(f'{label} detects {a}, which the panel leaves out')
        out[a], _via = npl.group_of(a, e, is_blend(condition), of, titles, documented)
    return out


def panel_rows(panel_path, runs, snap):
    """One row per query of one panel: the excerpt, the condition and, per
    arm, each named-candidate file's strength under the arm's rule key."""
    of, titles, documented = snap
    panel = ql.read_json(panel_path)
    digest = sha256(panel_path)
    forbidden = forbidden_clusters(panel, of)
    by_cluster = {x['cluster']: x for x in panel['excerpts']}
    reports = {}
    for run in RUNS:
        reports[run] = ql.read_json(report_path(runs, run, panel['name']))
        check_run(reports[run], panel, digest, run)
    evidence = wr.read_evidence(os.path.join(runs, 'default', f'evidence-{panel["name"]}.jsonl'))
    rows = []
    for i, q in enumerate(reports['default']['queries']):
        e = panel['excerpts'][q['number']]
        r = evidence.get(q['render'])
        if r is None:
            sys.exit(f'{q["render"]}: no evidence line')
        if r.get('label') != q['render']:
            sys.exit(f'{q["render"]}: the evidence line is labelled {r.get("label")}')
        if [(d['asset'], d['hits'], d['windows'], d['confident']) for d in r['first']] != \
                [(d['asset'], d['hits'], d['windows'], d['confident']) for d in q['detections']]:
            sys.exit(f'{q["render"]}: the evidence\'s first grid is not the report\'s')
        strengths, _ = file_strengths(r)
        arms = {}
        for arm, run, rule, _h in ARMS:
            if run == 'default':
                arms[arm] = {a: v[rule] for a, v in strengths.items()}
            else:
                rq = reports[run]['queries'][i]
                if render_key(rq['render']) != render_key(q['render']):
                    sys.exit(f'{run}: render {rq["render"]} where the default has {q["render"]}')
                s = {}
                for d in rq['detections']:
                    s[d['asset']] = max(s.get(d['asset'], 0), wr.search_strength(d))
                arms[arm] = s
        files = sorted({a for s in arms.values() for a in s})
        groups = grouped(files, e, q['condition'], of, titles, documented, forbidden, q['render'])
        related = {a for a in files if ql.cluster_of(of, a) in e.get('relations', {})}
        partner = by_cluster.get(e['partner']['cluster']) if is_blend(q['condition']) else None
        around = {a for a in files if partner and ql.cluster_of(of, a) in partner.get('relations', {})}
        rows.append({'panel': panel['name'], 'render': render_key(q['render']), 'arm': e['arm'],
                     'recording': e['cluster'], 'condition': condition_key(q, panel),
                     'groups': groups, 'related': sorted(related), 'around': sorted(around),
                     'arms': arms})
    seconds = {run: [q['search_seconds'] for q in reports[run]['queries']] for run in RUNS}
    return panel, digest, rows, seconds


def named(row, arm, h, groups):
    return [a for a, s in row['arms'][arm].items() if s >= h and row['groups'][a] in groups]


def found(row, arm, h):
    return bool(named(row, arm, h, ('a', 'b')))


def recall_cells(rows, rules):
    """Per arm and condition group: plays found of the present arm."""
    out = {}
    present = [r for r in rows if r['arm'] == 'present']
    for arm, (_rule, h) in rules.items():
        cells = {}
        for g, conditions in list(GROUPS.items()) + [(c, [c]) for c in PRESENT_CONDITIONS]:
            sub = [r for r in present if r['condition'] in conditions]
            k = sum(found(r, arm, h) for r in sub)
            cells[g] = {'found': k, 'queries': len(sub),
                        'share': round(100.0 * k / len(sub), 2) if sub else None}
        out[arm] = cells
    return out


def paired(rows, a, b, rules, conditions, boot=BOOT, seed=BOOT_SEED):
    """Arm `b` against arm `a` on the present arm's plays under
    `conditions`, paired by query: plays only `a` finds and only `b`
    finds, the difference b - a in points, and its 95% interval from
    resampling recordings."""
    ha, hb = rules[a][1], rules[b][1]
    by = defaultdict(list)
    for r in rows:
        if r['arm'] == 'present' and r['condition'] in conditions:
            by[r['recording']].append((found(r, a, ha), found(r, b, hb)))
    recs = sorted(by)
    n = sum(len(v) for v in by.values())
    if not n:
        return None
    only_a = sum(1 for v in by.values() for x, y in v if x and not y)
    only_b = sum(1 for v in by.values() for x, y in v if y and not x)
    diff = 100.0 * (only_b - only_a) / n
    per = [(sum(y - x for x, y in by[rec]), len(by[rec])) for rec in recs]
    rng = random.Random(seed)
    draws = []
    for _ in range(boot):
        d = t = 0
        for _ in recs:
            dd, tt = per[rng.randrange(len(recs))]
            d += dd
            t += tt
        draws.append(100.0 * d / t)
    draws.sort()
    lo, hi = draws[int(0.025 * boot)], draws[int(0.975 * boot) - 1]
    rec_a = len({rec for rec in recs if any(x and not y for x, y in by[rec])})
    rec_b = len({rec for rec in recs if any(y and not x for x, y in by[rec])})
    return {'queries': n, 'recordings': len(recs), 'only_a': only_a, 'only_b': only_b,
            'recordings_only_a': rec_a, 'recordings_only_b': rec_b,
            'difference': round(diff, 2), 'interval': [round(lo, 2), round(hi, 2)]}


def reading(p, margin=MARGIN):
    """Registered reading of a part's difference (arm without it minus the
    default, or the default plus an addition minus the default)."""
    if p is None:
        return 'no queries'
    lo, hi = p['interval']
    if hi < 0:
        return 'loses'
    if lo > 0:
        return 'gains'
    # With few recordings an interval of [0, 0] (no play differs) cannot
    # exclude a difference of `margin` points: the rule of three over
    # recordings bounds what they could not show (review 1).
    if -margin < lo and hi < margin and 300.0 / p['recordings'] < margin:
        return 'no measurable difference'
    return 'undecided'


def errors(rows, rules):
    """Per arm: wrong names as recording-file and query-file pairs, by
    group (c related, d unresolved) and query arm, and the related versions
    named on the relatives arm's queries."""
    out = {}
    for arm, (_rule, h) in rules.items():
        cell = {}
        for qarm in ('present', 'absent', 'relatives'):
            for group in ('c', 'd'):
                pairs, qpairs = set(), set()
                for r in rows:
                    if r['arm'] != qarm:
                        continue
                    for a in named(r, arm, h, (group,)):
                        pairs.add((r['recording'], a))
                        qpairs.add((r['render'], a))
                cell[f'{qarm} {group}'] = {'recording_file': len(pairs), 'query_file': len(qpairs),
                                           'pairs': sorted(pairs)}
        cell['related named'] = sum(cell[f'{x} c']['recording_file'] for x in ('present', 'absent', 'relatives'))
        cell['unresolved named'] = sum(cell[f'{x} d']['recording_file'] for x in ('present', 'absent', 'relatives'))
        # A relative by the draw's relations (a verdict or session 86's
        # measured passage) that the frozen verdicts leave in group (d).
        measured = {(r['recording'], a) for r in rows for a in named(r, arm, h, ('c', 'd'))
                    if a in r['related']}
        cell['relatives by the draw named'] = {'recording_file': len(measured), 'pairs': sorted(measured)}
        # Added after the registration (D13), a secondary reading: group
        # (d) files that are relatives by the draw of the recording heard
        # around a play (a blend's partner or a play's surroundings).
        around = {(r['recording'], a) for r in rows for a in named(r, arm, h, ('d',))
                  if a in r.get('around', ()) and a not in r['related']}
        cell['relatives of the surroundings named'] = {'recording_file': len(around), 'pairs': sorted(around)}
        cell['by condition group'] = {}
        for g, conditions in GROUPS.items():
            sub = [r for r in rows if r['condition'] in conditions]
            cell['by condition group'][g] = {
                grp: len({(r['recording'], a) for r in sub for a in named(r, arm, h, (grp,))})
                for grp in ('c', 'd')}
        out[arm] = cell
    return out


def cmd_score(args):
    calibration = ql.read_json(args.calibration)
    rules = thresholds(calibration)
    snap = snapshot(args)
    rows, digests, seconds = [], {}, defaultdict(list)
    for p in args.panels:
        panel, digest, prow, sec = panel_rows(p, args.runs, snap)
        rows.extend(prow)
        digests[panel['name']] = digest
        for run, s in sec.items():
            seconds[run].extend(s)
    if args.calibration_sha256 and sha256(args.calibration) != args.calibration_sha256:
        sys.exit('the calibration file is not the registered one')
    out = {'panels': digests, 'calibration_sha256': sha256(args.calibration),
           'verdicts_sha256': sha256(args.verdicts), 'same_titles_sha256': sha256(args.same_titles),
           'rules': {arm: {'rule': r, 'threshold': h} for arm, (r, h) in rules.items()},
           'queries': Counter(r['arm'] for r in rows),
           'recordings': {arm: len({r['recording'] for r in rows if r['arm'] == arm})
                          for arm in ('present', 'absent', 'relatives')}}
    out['recall'] = recall_cells(rows, rules)
    out['parts'] = []
    for part, base, arm, group in PARTS:
        added = part.endswith('(added)')
        conditions = GROUPS[group]
        p_home = paired(rows, base, arm, rules, conditions)
        p_all = paired(rows, base, arm, rules, PRESENT_CONDITIONS)
        out['parts'].append({'part': part, 'base': base, 'arm': arm, 'added': added, 'home': group,
                             'home_paired': p_home, 'home_reading': reading(p_home),
                             'all_paired': p_all, 'all_reading': reading(p_all)})
    out['by_condition'] = {arm: {c: paired(rows, 'default', arm, rules, [c]) for c in PRESENT_CONDITIONS}
                           for arm in rules if arm != 'default'}
    out['errors'] = errors(rows, rules)
    out['search_seconds'] = {run: {'queries': len(s), 'mean': round(sum(s) / len(s), 3) if s else None}
                             for run, s in seconds.items()}
    out['cpu'] = cpu_cost(args.logs, args.panels, args.runs)
    dump(args.out, out)
    print_score(out)


def print_score(out):
    print(f"queries {dict(out['queries'])}, recordings {out['recordings']}")
    print('rules', {a: f"{v['rule']}@{v['threshold']}" for a, v in out['rules'].items()})
    for arm, cells in out['recall'].items():
        print(f"{arm:12s} " + '  '.join(f"{g} {c['found']}/{c['queries']}" for g, c in cells.items()
                                        if g in GROUPS))
    for p in out['parts']:
        h = p['home_paired']
        print(f"{p['part']:28s} {p['home']:12s} {h and h['difference']} {h and h['interval']} "
              f"{p['home_reading']}; all {p['all_paired'] and p['all_paired']['difference']} "
              f"{p['all_paired'] and p['all_paired']['interval']} {p['all_reading']}")
    for arm, cell in out['errors'].items():
        print(f"{arm:12s} related {cell['related named']} unresolved {cell['unresolved named']}")


# --- cost ------------------------------------------------------------------------

def audio_seconds(path):
    """A render's length in seconds, as FFmpeg's `ffprobe` reads it."""
    import subprocess
    out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                          '-of', 'default=noprint_wrappers=1:nokey=1', path],
                         capture_output=True, text=True, check=True, cwd=ROOT)
    return float(out.stdout.strip())


def time_log(path):
    """User plus system CPU seconds from a `/usr/bin/time -v` log whose
    last line is `exit 0`."""
    with open(path) as f:
        lines = f.read().splitlines()
    if not lines or lines[-1] != 'exit 0':
        sys.exit(f'{path}: the run did not end with exit 0')
    cpu = 0.0
    for line in lines:
        line = line.strip()
        if line.startswith(('User time (seconds):', 'System time (seconds):')):
            cpu += float(line.rsplit(':', 1)[1])
    return cpu


def cpu_cost(logs, panels, runs):
    """CPU seconds (user and system, the whole run: index load, decoding
    and search) per minute of query audio, per searched run, over every
    panel scored; each run's log is `<run dir>-<panel's block and part>.log`."""
    minutes = {}
    out = {}
    for run in RUNS:
        cpu = audio = 0.0
        for p in panels:
            panel = ql.read_json(p)
            tail = panel['name'].split('-seed-2460-')[-1]
            cpu += time_log(os.path.join(logs, f'{RUN_DIRS[run]}-{tail}.log'))
            if panel['name'] not in minutes:
                report = ql.read_json(report_path(runs, 'default', panel['name']))
                minutes[panel['name']] = sum(audio_seconds(q['render']) for q in report['queries']) / 60.0
            audio += minutes[panel['name']]
        out[run] = {'cpu_seconds': round(cpu, 1), 'audio_minutes': round(audio, 2),
                    'cpu_seconds_per_minute': round(cpu / audio, 3) if audio else None}
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('draw')
    p.add_argument('--seed', type=int, required=True)
    p.add_argument('--exposed', required=True)
    p.add_argument('--pilot', action='store_true')
    p.add_argument('outdir')
    p = sub.add_parser('calibrate')
    p.add_argument('--first-pass-reports', required=True)
    p.add_argument('out')
    p = sub.add_parser('score')
    p.add_argument('--panels', nargs='+', required=True)
    p.add_argument('--runs', required=True)
    p.add_argument('--calibration', required=True)
    p.add_argument('--calibration-sha256', default=None)
    p.add_argument('--logs', default=os.path.join(S146, 'logs'))
    p.add_argument('--verdicts', default=os.path.join(ql.REPO, 'docs/pair-verdicts.txt'))
    p.add_argument('--same-titles', default=os.path.join(ql.REPO, 'docs/same-titles.txt'))
    p.add_argument('out')
    args = ap.parse_args(argv)
    {'draw': cmd_draw, 'calibrate': cmd_calibrate, 'score': cmd_score}[args.cmd](args)


if __name__ == '__main__':
    main()
