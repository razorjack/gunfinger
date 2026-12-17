#!/usr/bin/env python3
"""Evidence across a break in a play, and the phase of the windows (brief 116).

Reads what `gunfinger-eval invariant-nas panel` writes with
`--chain-windows`, `--break-lines` and `--second-grid` beside its report:

- the pooled decision: for a file that no confident detection names at
  that moment under the union "A58 or T3-44", two segments of lines in
  adjacent windows with one jump of reference time between them, both
  mappings kept (`pooled`);
- the phase: a detection of the grid moved 5 s that passes the union
  on its own (`second_grid_confident`), never added to the first grid's;
- `trace`: step 1, the lines of the played file on each break query
  classed by the mapping the recipe predicts, and the stage at which
  pooling stops for the played file and for every other file;
- `score`: the panel by arm and condition for U, U with pooling, U with
  the second grid and the ladder, paired, per cluster, with the
  confident detections of other recordings by group.

Times are query seconds; scaled hits are hits x 20 / quota.
"""

import argparse
import hashlib
import json
import math
import os
import re
import sys
from collections import Counter, defaultdict
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nas_panel as npn  # noqa: E402
import query_ledger as ql  # noqa: E402
import window_rule as wr  # noqa: E402

ROOT = ql.ROOT

# The ladder's link (`chains.rs`): 4 frames of 16 ms plus 0.004 of the
# time between the lines' centres.
LINK_SECONDS = 4 * 128 / 8000
LINK_SLOPE = 0.004
BEAT = 60.0 / 174.0
EXCERPT = 30.0
# A line's mapping is the recipe's when it predicts the reference time
# within this many seconds at its centre and its slope within this much.
TRUE_SECONDS = 0.25
TRUE_SLOPE = 0.006

# The pooled rule's settings (brief 116, step 2, registered in D10).
# `total` is twice the strongest pair the pilot's null held (39.3 scaled
# hits at quota 40, rounded up), `jump_max` the longest jump the pilot
# measured without a pair of a stranger reaching the side test (60 s gave
# the same null as 4 s), less than half; the others are the adviser's.
RULE = {
    'gap': 5.0,          # query seconds from one side's last hit to the other's first
    'slopes': 0.004,     # largest difference of slope among all lines of both sides
    'jump_min': 0.5,     # reference seconds; below it the link would have chained them
    'jump_max': 30.0,    # reference seconds
    'side': 20,          # scaled hits on each side
    'total': 79,         # scaled hits over both sides, a shared window counted once
    'windows': 3,        # distinct windows over both sides
    'short_side': False,  # one side may be a single line (measured, not the rule)
}
STAGES = ['no pair', 'gap', 'slopes', 'jump small', 'jump', 'side', 'windows', 'total', 'pass']


class Line:
    __slots__ = ('window', 'hits', 'speed', 'offset', 'first', 'last')

    def __init__(self, row):
        self.window, self.hits, self.speed, self.offset, self.first, self.last = row

    def ref(self, t):
        return self.speed * t + self.offset

    def centre(self):
        return (self.first + self.last) / 2

    def ref_span(self):
        a, b = self.ref(self.first), self.ref(self.last)
        return (min(a, b), max(a, b))


def links(e, l):
    """The ladder's link between a line and one in a later window."""
    t = l.centre()
    return abs(e.ref(t) - l.ref(t)) <= LINK_SECONDS + LINK_SLOPE * abs(t - e.centre())


def segments(lines, shortest=2):
    """Every chain of linked lines in consecutive windows, at least
    `shortest` lines, one per window, in window order."""
    by_window = defaultdict(list)
    for line in lines:
        by_window[line.window].append(line)
    out = []

    def extend(path):
        if len(path) >= shortest:
            out.append(tuple(path))
        for nxt in by_window.get(path[-1].window + 1, ()):
            if links(path[-1], nxt):
                extend(path + [nxt])

    for line in lines:
        extend([line])
    return out


def overlap(span, spans):
    """The length of `span` that the union of `spans` covers."""
    a, b = span
    pieces = sorted((max(a, x), min(b, y)) for x, y in spans if min(b, y) > max(a, x))
    covered, end = 0.0, a
    for x, y in pieces:
        x = max(x, end)
        if y > x:
            covered += y - x
            end = y
    return covered


def reused_share(line, spans):
    """The share of the line's reference span that `spans` cover; a line
    of one instant counts as covered when an interval holds it."""
    a, b = line.ref_span()
    if b - a <= 0:
        return 1.0 if any(x <= a <= y for x, y in spans) else 0.0
    return overlap((a, b), spans) / (b - a)


def scaled(hits, quota):
    return hits * 20 / quota


def reaches(hits, setting, quota):
    return 20 * hits >= Fraction(setting) * quota


def pair_stage(s1, s2, quota, rule):
    """The first condition the pair (s1 before s2) fails, or 'pass', with
    its jump and evidence."""
    a, b = s1[-1], s2[0]
    info = {}
    gap = b.first - a.last
    if gap > rule['gap']:
        return 'gap', info
    speeds = [line.speed for line in s1 + s2]
    if max(speeds) - min(speeds) > rule['slopes'] + 1e-12:
        return 'slopes', info
    t = (a.last + b.first) / 2
    jump = b.ref(t) - a.ref(t)
    info['jump'] = jump
    if abs(jump) < rule['jump_min']:
        return 'jump small', info
    if abs(jump) > rule['jump_max']:
        return 'jump', info
    # The second side's hits on reference time the first side holds are
    # not counted again (a jump back, a loop), pro rata over its span.
    first_spans = [line.ref_span() for line in s1]
    side1 = sum(line.hits for line in s1)
    kept2 = [(line, line.hits * (1 - reused_share(line, first_spans))) for line in s2]
    side2 = sum(h for _, h in kept2)
    info.update(side1=scaled(side1, quota), side2=scaled(side2, quota))
    if not (reaches(side1, rule['side'], quota) and reaches(side2, rule['side'], quota)):
        return 'side', info
    per_window = {}
    for line in s1:
        per_window[line.window] = max(per_window.get(line.window, 0), line.hits)
    for line, h in kept2:
        per_window[line.window] = max(per_window.get(line.window, 0), h)
    total = sum(per_window.values())
    info.update(windows=len(per_window), total=scaled(total, quota),
                spans=[(s1[0].first, a.last), (b.first, s2[-1].last)])
    if len(per_window) < rule['windows']:
        return 'windows', info
    if not reaches(total, rule['total'], quota):
        return 'total', info
    return 'pass', info


def pooled(lines, quota, rule, confident_spans=()):
    """The furthest stage any pair of the asset's segments reaches, with
    the strongest pair at that stage; pairs whose query span a confident
    detection of the asset already covers are left out."""
    segs = segments(lines, 1 if rule.get('short_side') else 2)
    best = ('no pair', {})
    order = {s: i for i, s in enumerate(STAGES)}
    for s1 in segs:
        for s2 in segs:
            if s2[0].window not in (s1[-1].window, s1[-1].window + 1):
                continue
            if not s1[-1].last < s2[0].first:
                continue
            if len(s1) + len(s2) < 3:
                continue
            lo, hi = s1[0].first, s2[-1].last
            if any(x < hi and lo < y for x, y in confident_spans):
                continue
            stage, info = pair_stage(s1, s2, quota, rule)
            key = (order[stage], info.get('total', info.get('side1', 0) + info.get('side2', 0)))
            if key > (order[best[0]], best[1].get('total', best[1].get('side1', 0) + best[1].get('side2', 0))):
                best = (stage, info)
    return best


def pairs_of(lines, quota, rule, confident_spans=()):
    """Every eligible pair of the asset's segments, as `pooled` takes them
    (the second side starts in the first side's last window or the next,
    after its last hit; at least 3 lines), each with the first condition
    it fails or 'pass' (`pair_stage`): a list of (stage, info, s1, s2).
    Pairs whose query span a confident detection of the asset covers in
    part are left out, as in `pooled` (brief 125: every passing pair, not
    the furthest one per file)."""
    segs = segments(lines, 1 if rule.get('short_side') else 2)
    # A segment that meets a confident span puts every pair holding it
    # there; dropping it first leaves the same pairs.
    if confident_spans:
        segs = [s for s in segs
                if not any(x < s[-1].last and s[0].first < y for x, y in confident_spans)]
    starting = defaultdict(list)
    for s in segs:
        starting[s[0].window].append(s)
    out = []
    for s1 in segs:
        for w in (s1[-1].window, s1[-1].window + 1):
            for s2 in starting.get(w, ()):
                if not s1[-1].last < s2[0].first:
                    continue
                if len(s1) + len(s2) < 3:
                    continue
                lo, hi = s1[0].first, s2[-1].last
                if any(x < hi and lo < y for x, y in confident_spans):
                    continue
                stage, info = pair_stage(s1, s2, quota, rule)
                out.append((stage, info, s1, s2))
    return out


def union_confident(window_hits, quota):
    """The union "A58 or T3-44" on a chain's hits per window."""
    return wr.passes('AT', 44, {'lines': list(window_hits)}, quota, None)


# Reading the files.

LABEL = re.compile(r'/([^/]+)/(\d{4})-([+-]\d+\.\d\d)\.mp3$')


def read_lines(path):
    with open(path) as f:
        return [json.loads(line) for line in f]


def by_label(rows, what):
    out = {}
    for row in rows:
        if row['label'] in out:
            sys.exit(f'two {what} lines for {row["label"]}')
        out[row['label']] = row
    return out


def queries_of(report, chains, breaks, quota):
    """Per report query: its detections with their windows' hits and the
    union's level (checked against the report's), its lines per asset and
    the second grid's detections."""
    chain = by_label(chains, 'chain')
    lined = by_label(breaks, 'break')
    out = []
    for q in report['queries']:
        c, b = chain.get(q['render']), lined.get(q['render'])
        if c is None or b is None or len(c['detections']) != len(q['detections']):
            sys.exit(f'{q["render"]}: no chain or break line with its detections')
        if b['quota'] != quota:
            sys.exit(f'{q["render"]}: lines written at quota {b["quota"]}, not {quota}')
        dets = []
        for d, traced in zip(q['detections'], c['detections']):
            if traced['asset'] != d['asset'] or traced['hits'] != d['hits']:
                sys.exit(f'{q["render"]}: the chain names {traced["asset"]}, the report {d["asset"]}')
            hits = [x[1] for x in traced['lines']]
            ok = union_confident(hits, quota)
            if ok != d['confident']:
                sys.exit(f'{q["render"]}: the report\'s confidence of {d["asset"]} is not the union\'s')
            dets.append(dict(asset=d['asset'], hits=d['hits'], lines=hits, confident=ok,
                             span=(traced['start_seconds'], traced['end_seconds'])))
        if 'second_grid' not in b:
            sys.exit(f'{q["render"]}: no second grid (run with --second-grid)')
        second = [dict(asset=d['asset'], hits=d['hits'], lines=[x[1] for x in d['lines']],
                       confident=union_confident([x[1] for x in d['lines']], quota),
                       span=(d['start_seconds'], d['end_seconds']))
                  for d in b['second_grid']['detections']]
        m = LABEL.search(q['render'])
        if not m or m.group(1) != q['condition'] or int(m.group(2)) != q['number']:
            sys.exit(f'{q["render"]}: the label does not name its condition and excerpt')
        out.append(dict(q, dets=dets, second=second,
                        lines={a: [Line(r) for r in rows] for a, rows in b['lines'].items()},
                        seconds=(b['first_grid_seconds'], b['second_grid']['seconds'])))
    if len(chain) != len(out) or len(lined) != len(out):
        sys.exit('chain or break lines name queries the report does not hold')
    return out


def named_by_union(queries):
    """(excerpt, asset) for every file a confident first-grid detection
    names on the excerpt's control query, the recording played alone and
    intact (brief 116, D8)."""
    return {(q['number'], d['asset']) for q in queries if q['condition'] == 'control'
            for d in q['dets'] if d['confident']}


def pooled_of(q, quota, rule):
    """Asset -> (stage, info) for every asset with lines, its confident
    first-grid spans left out."""
    spans = defaultdict(list)
    for d in q['dets']:
        if d['confident']:
            spans[d['asset']].append(d['span'])
    return {a: pooled(lines, quota, rule, spans.get(a, ())) for a, lines in q['lines'].items()}


# The recipe's mappings, for step 1.

def mappings(condition, start, speed_percent):
    """The recipe's (from, to, reference at query 0) for each stretch of
    the played file in the excerpt: reference = r0 + v t on [from, to)."""
    v = 1 + speed_percent / 100
    if condition == 'needle-skip-2s':
        jump, at = 2.0, 15.0
    elif (m := re.fullmatch(r'skip([+-]\d+)s-at(\d+)s', condition)):
        jump, at = float(m.group(1)), float(m.group(2))
    elif (m := re.fullmatch(r'cue([+-]\d+)b-at(\d+)s', condition)):
        jump, at = float(m.group(1)) * BEAT, float(m.group(2))
    elif (m := re.fullmatch(r'loop(\d+)bx(\d+)-at(\d+)s', condition)):
        length, times, at = float(m.group(1)) * BEAT, int(m.group(2)), float(m.group(3))
        out = [(0.0, at, start)]
        for k in range(1, times):
            out.append((at + (k - 1) * length, at + k * length, start - v * k * length))
        out.append((at + (times - 1) * length, EXCERPT, start - v * (times - 1) * length))
        return out, v
    elif (m := re.fullmatch(r'cut-at(\d+)s', condition)):
        return [(0.0, float(m.group(1)), start)], v
    elif (m := re.fullmatch(r'brief(\d+)s', condition)):
        return None, v
    else:
        return [(0.0, EXCERPT, start)], v
    jump = max(jump, -at)
    return [(0.0, at, start), (at, EXCERPT, start + v * jump)], v


def side_of(line, stretches, v):
    """The index of the recipe's stretch whose mapping the line follows,
    or None."""
    if abs(line.speed - v) > TRUE_SLOPE:
        return None
    t = line.centre()
    for i, (lo, hi, r0) in enumerate(stretches):
        if lo - 1 <= t <= hi + 1 and abs(line.ref(t) - (r0 + v * t)) <= TRUE_SECONDS:
            return i
    return None


def is_break(condition):
    return bool(re.fullmatch(r'(needle-skip-2s|skip.*|cue.*|loop.*)', condition))


def cmd_trace(args):
    panel = ql.read_json(args.panel)
    report = ql.read_json(args.report)
    of, _ = ql.load_clusters([os.path.join(ROOT, p) for p in ql.CLUSTER_FILES])
    titles = npn.cluster_links(npn.same_title_pairs(npn.SAME_TITLES), of)
    documented = npn.cluster_links([(a, b) for label, a, b, _ in ql.verdict_lines(npn.VERDICTS)
                                    if label == 'different'], of)
    rule = dict(RULE, jump_max=args.jump_max, total=args.total)
    queries = queries_of(report, read_lines(args.chains), read_lines(args.lines), args.quota)
    played = defaultdict(Counter)
    totals = defaultdict(list)
    detail = []
    null = defaultdict(list)
    named = named_by_union(queries)
    for q in queries:
        e = panel['excerpts'][q['number']]
        blend = q['condition'] in ('beatmatched--6db', 'cut-at15s')
        pools = pooled_of(q, args.quota, rule)
        # The played file: step 1's counts.
        if e['arm'] == 'present' and is_break(q['condition']):
            stretches, v = mappings(q['condition'], e['start_seconds'], q['speed_percent'])
            lines = q['lines'].get(e['asset'], [])
            sides = defaultdict(set)
            for line in lines:
                s = side_of(line, stretches, v)
                if s is not None:
                    sides[s].add(line.window)
            two = [s for s in sides if len(sides[s]) >= 2]
            shared = len(sides[0] & sides[1]) > 0 if len(stretches) > 1 else False
            u = any(d['confident'] and npn.group_of(d['asset'], e, blend, of, titles, documented)[0] in 'ab'
                    for d in q['dets'])
            stage, info = pools.get(e['asset'], ('no lines', {}))
            c = played[q['condition']]
            c['queries'] += 1
            c['U'] += u
            c['both sides two windows'] += len(two) >= 2
            c['one side two windows'] += len(two) == 1
            c['sides share a window'] += shared
            c[f'stage {stage}'] += 1
            c['pooled or U'] += u or stage == 'pass'
            if stage == 'pass':
                totals[q['condition']].append(round(info['total'], 1))
            detail.append({'render': q['render'], 'U': u, 'stage': stage,
                           'info': {k: v for k, v in info.items() if k != 'spans'},
                           'windows by side': {str(k): sorted(w) for k, w in sides.items()}})
        # Every other file: the null.
        for asset, (stage, info) in pools.items():
            group = npn.group_of(asset, e, blend, of, titles, documented)[0]
            if group in ('a', 'b', 'partner'):
                continue
            if STAGES.index(stage) >= STAGES.index('total'):
                inherited = (q['number'], asset) in named
                null[(e['arm'], group, inherited)].append((info['total'], q['render'], asset, stage))
    out = {'rule': rule, 'played': {c: dict(v) for c, v in sorted(played.items())},
           'played totals': {c: sorted(v) for c, v in sorted(totals.items())},
           'null': {f'{arm} {group} {"named by U on its control" if inherited else "new to the recording"}':
                    {'pairs past every other condition': len(v),
                     'strongest': sorted(v, reverse=True)[:8]}
                    for (arm, group, inherited), v in sorted(null.items())},
           'played detail': detail}
    with open(args.out, 'w') as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
        f.write('\n')
    for c, v in out['played'].items():
        print(c, dict(v))
    for c, v in out['played totals'].items():
        print(c, 'pooled totals', v[:5], '...', len(v))
    for k, v in out['null'].items():
        print(k, v['pairs past every other condition'], [round(x[0], 1) for x in v['strongest']])


# Scoring.

SYSTEMS = ['U', 'U+pool', 'U+grid2', 'ladder']


def confident_files(q, quota, rule, system):
    """The files a system names confidently on a query: (asset, how)."""
    out = {d['asset']: 'U' for d in q['dets'] if d['confident']}
    if system == 'U+pool':
        for asset, (stage, info) in pooled_of(q, quota, rule).items():
            if stage == 'pass':
                out.setdefault(asset, 'pool')
    elif system == 'U+grid2':
        for d in q['second']:
            if d['confident']:
                out.setdefault(d['asset'], 'grid2')
    return out


def cmd_score(args):
    panel = ql.read_json(args.panel)
    with open(args.panel, 'rb') as f:
        digest = hashlib.sha256(f.read()).hexdigest()
    report = ql.read_json(args.report)
    if report.get('panel_sha256') != digest or report['panel'] != panel['name']:
        sys.exit('the report is not of this panel file')
    if not report['rule'].startswith(f'confident: A58 or T3-44 at quota {args.quota} '):
        sys.exit(f'the report is not under the union at quota {args.quota}: {report["rule"]}')
    expected = [(e['number'], c, v) for e in panel['excerpts']
                for c in panel['conditions'] for v in panel['speeds_percent']]
    if [(q['number'], q['condition'], q['speed_percent']) for q in report['queries']] != expected:
        sys.exit('the report does not hold the panel\'s queries in order')
    of, _ = ql.load_clusters([os.path.join(ROOT, p) for p in ql.CLUSTER_FILES])
    titles = npn.cluster_links(npn.same_title_pairs(npn.SAME_TITLES), of)
    documented = npn.cluster_links([(a, b) for label, a, b, _ in ql.verdict_lines(npn.VERDICTS)
                                    if label == 'different'], of)
    rule = dict(RULE, jump_max=args.jump_max, total=args.total)
    queries = queries_of(report, read_lines(args.chains), read_lines(args.lines), args.quota)
    ladder = None
    if args.ladder:
        # The ladder may have searched one arm of the panel (a file of the
        # same name holding that arm's excerpts): each of its queries must
        # be one of the report's, on the same excerpt and condition.
        lreport = ql.read_json(args.ladder)
        if lreport['panel'] != panel['name'] or lreport['engine'] != 'ladder':
            sys.exit('the ladder report is not of this panel')
        if not lreport['rule'].startswith('confident: 240 hits in 3 windows'):
            sys.exit(f'the ladder report is not of the default matcher: {lreport["rule"]}')
        if lreport.get('configuration') != 'default' or lreport.get('rungs') is not None:
            sys.exit('the ladder report is not of the default matcher and rungs')
        arms = {e['arm'] for e in panel['excerpts'] if e['number'] in {q['number'] for q in lreport['queries']}}
        expected = [(q['render'], q['number'], q['condition'], q['speed_percent'])
                    for q in report['queries'] if panel['excerpts'][q['number']]['arm'] in arms]
        found = [(q['render'], q['number'], q['condition'], q['speed_percent']) for q in lreport['queries']]
        if found != expected:
            sys.exit(f'the ladder report does not hold every query of the {sorted(arms)} arm once, in order')
        ladder = {q['render']: q for q in lreport['queries']}
    table = defaultdict(lambda: defaultdict(Counter))
    right = defaultdict(dict)
    wrong = []
    seconds = Counter()
    for q in queries:
        e = panel['excerpts'][q['number']]
        blend = q['condition'] in ('beatmatched--6db', 'cut-at15s')
        seconds['first grid'] += q['seconds'][0]
        seconds['second grid'] += q['seconds'][1]
        seconds['queries'] += 1
        for system in SYSTEMS:
            if system == 'ladder':
                if ladder is None or q['render'] not in ladder:
                    continue
                files = {d['asset']: 'ladder' for d in ladder[q['render']]['detections'] if d['confident']}
            else:
                files = confident_files(q, args.quota, rule, system)
            groups = {a: npn.group_of(a, e, blend, of, titles, documented)[0] for a in files}
            ok = any(g in ('a', 'b') for g in groups.values())
            t = table[(e['arm'], q['condition'])][system]
            t['queries'] += 1
            t['right'] += ok
            for a, g in groups.items():
                if g in ('c', 'd'):
                    t[f'group {g}'] += 1
                    wrong.append({'system': system, 'arm': e['arm'], 'render': q['render'],
                                  'asset': a, 'group': g, 'how': files[a],
                                  'played': e['asset']})
            right[system][q['render']] = (ok, e['cluster'], e['arm'], q['condition'])
    paired = {}
    for a, b in (('U', 'U+pool'), ('U', 'U+grid2'), ('U', 'ladder'), ('U+pool', 'ladder')):
        if not right[b]:
            continue
        rows = defaultdict(lambda: {'gains': 0, 'losses': 0, 'clusters ahead': set(), 'clusters behind': set()})
        for render, (ok_a, cluster, arm, condition) in right[a].items():
            if render not in right[b]:
                continue
            ok_b = right[b][render][0]
            r = rows[(arm, condition)]
            if ok_b and not ok_a:
                r['gains'] += 1
                r['clusters ahead'].add(cluster)
            if ok_a and not ok_b:
                r['losses'] += 1
                r['clusters behind'].add(cluster)
        paired[f'{b} against {a}'] = {f'{arm} {c}': {'gains': r['gains'], 'losses': r['losses'],
                                                     'clusters ahead': len(r['clusters ahead']),
                                                     'clusters behind': len(r['clusters behind'])}
                                      for (arm, c), r in sorted(rows.items())}
    # Wrong confident detections a system makes that U does not.
    # Each is marked when U names the same file on the same excerpt's
    # control query (a relation the unpooled rule shows on the intact play).
    base = {(w['render'], w['asset']) for w in wrong if w['system'] == 'U'}
    named = named_by_union(queries)
    number = {q['render']: q['number'] for q in queries}
    new_wrong = [dict(w, named_on_excerpt=(number[w['render']], w['asset']) in named)
                 for w in wrong if w['system'] in ('U+pool', 'U+grid2')
                 and (w['render'], w['asset']) not in base]
    summary = Counter((w['system'], w['arm'], w['group'],
                       'named by U on its control' if w['named_on_excerpt'] else 'new to the recording')
                      for w in new_wrong)
    out = {'panel': panel['name'], 'report': args.report, 'quota': args.quota, 'rule': rule,
           'table': {f'{arm} {c}': {s: dict(v) for s, v in d.items()}
                     for (arm, c), d in sorted(table.items())},
           'paired': paired, 'new wrong': new_wrong,
           'new wrong by kind': {' '.join(k): v for k, v in sorted(summary.items())},
           'wrong': [w for w in wrong if w['system'] != 'ladder'],
           'recordings': {arm: len({e['cluster'] for e in panel['excerpts'] if e['arm'] == arm})
                          for arm in ('present', 'absent', 'relatives')},
           'seconds per query': {k: seconds[k] / max(seconds['queries'], 1)
                                 for k in ('first grid', 'second grid')}}
    out['bars'] = bars(out)
    with open(args.out, 'w') as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
        f.write('\n')
    print_table(out)


def share(out, arm, conditions, system):
    """Right answers of `system` over the arm's queries of `conditions`."""
    rows = [out['table'][f'{arm} {c}'].get(system, {}) for c in conditions]
    return sum(r.get('right', 0) for r in rows), sum(r.get('queries', 0) for r in rows)


def gain_points(out, arm, conditions, system, base='U'):
    """Paired gains less losses of `system` against `base`, in points of
    the queries."""
    key = f'{system} against {base}'
    rows = [out['paired'].get(key, {}).get(f'{arm} {c}', {'gains': 0, 'losses': 0}) for c in conditions]
    n = share(out, arm, conditions, base)[1]
    return 100 * sum(r['gains'] - r['losses'] for r in rows) / max(n, 1)


def bars(out):
    """The registered bars (brief 116, D10), each with its number and
    whether it holds. Present-arm conditions only for the gains; every
    arm for the errors."""
    result = {}
    right, n = share(out, 'present', ['needle-skip-2s'], 'U+pool')
    result['P1a needle skip at the middle: U+pool right on 60% or more'] = (f'{right}/{n}', right >= 0.6 * n)
    if 'ladder' in out['table'].get('present needle-skip-2s', {}):
        lr, ln = share(out, 'present', ['needle-skip-2s'], 'ladder')
        if ln != n:
            sys.exit('the ladder did not search every needle skip of the present arm')
        pts = 100 * (right - lr) / max(n, 1)
        result['P1b needle skip at the middle: U+pool 10 points or more above the ladder'] = (f'{pts:+.1f}', pts >= 10)
    for label, conditions in (('P2 jumps back away from the middle (12, 18 s)', ['skip-2s-at12s', 'skip-2s-at18s']),
                              ('P3 cue jump forward of 64 beats', ['cue+64b-at15s']),
                              ('P4 loop of 8 beats played twice', ['loop8bx2-at15s'])):
        pts = gain_points(out, 'present', conditions, 'U+pool')
        result[f'{label}: U+pool 20 points or more over U'] = (f'{pts:+.1f}', pts >= 20)
    pts = gain_points(out, 'present', ['skip+2s-at9s', 'skip+2s-at21s'], 'U+grid2')
    result['G1 skips forward away from the middle (9, 21 s): U+grid2 20 points or more over U'] = (f'{pts:+.1f}', pts >= 20)
    for system, tag in (('U+pool', 'P'), ('U+grid2', 'G')):
        losses = sum(r['losses'] for r in out['paired'].get(f'{system} against U', {}).values())
        result[f'{tag}5 {system}: no query U answers is lost'] = (losses, losses == 0)
        new = [w for w in out['new wrong'] if w['system'] == system and not w['named_on_excerpt']]
        # Distinct recording-file pairs: one file on several conditions of
        # a recording counts once.
        d = len({(w['played'], w['asset']) for w in new if w['group'] == 'd'})
        c = len({(w['played'], w['asset']) for w in new if w['group'] == 'c'})
        result[f'{tag}6 {system}: no group (d) file new to its recording (not named by U on its control), any arm'] = (d, d == 0)
        result[f'{tag}7 {system}: group (c) files new to their recording at most 2 (recording-file pairs)'] = (c, c <= 2)
        q = sum(1 for w in out['new wrong'] if w['system'] == system)
        result[f'{tag}8 {system}: query-file pairs of group (c) or (d) U does not make (reported)'] = (q, None)
    return {k: {'value': v, 'holds': ok} for k, (v, ok) in result.items()}


def print_table(out):
    print(f"{out['panel']} quota {out['quota']} rule {out['rule']}")
    for key, d in out['table'].items():
        cells = ' '.join(f"{s} {d[s]['right']}/{d[s]['queries']}"
                         + ''.join(f" {g}{d[s][g]}" for g in ('group c', 'group d') if d[s].get(g))
                         for s in SYSTEMS if s in d)
        print(f'{key:32} {cells}')
    for k, v in out['paired'].items():
        print(k)
        for c, r in v.items():
            if r['gains'] or r['losses']:
                print(f'  {c:32} +{r["gains"]} -{r["losses"]} ({r["clusters ahead"]} clusters ahead, {r["clusters behind"]} behind)')
    print('new wrong:', len(out['new wrong']), out['new wrong by kind'])
    for w in out['new wrong']:
        if not w['named_on_excerpt']:
            print('  ', w['system'], w['arm'], w['group'], w['render'], '->', w['asset'])
    print('seconds per query:', out['seconds per query'])
    for k, v in out.get('bars', {}).items():
        print(f"{'holds' if v['holds'] else ('fails' if v['holds'] is False else '     ')}  {k}: {v['value']}")


def cmd_mixes(args):
    """A development mix's scan: the files the pooled rule or the second
    grid names where no confident U detection of the file is, each marked
    `credited` when a detection the scan credits to the tracklist (one not
    among its false candidates) of the same file overlaps it."""
    report = ql.read_json(args.report)
    if not report['rule'].startswith(f'confident: A58 or T3-44 at quota {args.quota} '):
        sys.exit(f'the report is not under the union at quota {args.quota}: {report["rule"]}')
    (chain,) = read_lines(args.chains)
    (lined,) = read_lines(args.lines)
    if len(chain['detections']) != len(report['detections']):
        sys.exit('the chain line does not hold the report\'s detections')
    if lined['label'] != chain['label'] or lined['quota'] != args.quota:
        sys.exit('the break line is not of the chain line\'s search at this quota')
    false = {(d['asset'], d['start_seconds'], d['end_seconds']) for d in report['false_candidates']}
    credited = defaultdict(list)
    confident = defaultdict(list)
    for d, traced in zip(report['detections'], chain['detections']):
        if (traced['asset'], traced['hits'], traced['windows'], traced['start_seconds'],
                traced['end_seconds']) != (d['asset'], d['hits'], d['windows'],
                                           d['start_seconds'], d['end_seconds']):
            sys.exit(f'the chain names {traced["asset"]}, the report {d["asset"]}')
        ok = union_confident([x[1] for x in traced['lines']], args.quota)
        if ok != d['confident']:
            sys.exit(f'the report\'s confidence of {d["asset"]} is not the union\'s')
        span = (d['start_seconds'], d['end_seconds'])
        if ok:
            confident[d['asset']].append(span)
        if (d['asset'], *span) not in false:
            credited[d['asset']].append(span)
    rule = dict(RULE, jump_max=args.jump_max, total=args.total)
    added = []
    for asset, rows in lined['lines'].items():
        stage, info = pooled([Line(r) for r in rows], args.quota, rule, confident.get(asset, ()))
        if stage == 'pass':
            lo, hi = info['spans'][0][0], info['spans'][1][1]
            added.append(('U+pool', asset, lo, hi, info['total']))
    for d in lined['second_grid']['detections']:
        lo, hi = d['start_seconds'], d['end_seconds']
        if (union_confident([x[1] for x in d['lines']], args.quota)
                and not any(x < hi and lo < y for x, y in confident.get(d['asset'], ()))):
            added.append(('U+grid2', d['asset'], lo, hi, scaled(d['hits'], args.quota)))
    out = {'set': report['set'], 'quota': args.quota, 'rule': rule,
           'identified by U': report['identified'], 'referenced': report['referenced'],
           'added': [{'system': sy, 'asset': a, 'start_seconds': lo, 'end_seconds': hi,
                      'scaled_hits': round(h, 1),
                      'credited': any(x < hi and lo < y for x, y in credited.get(a, ()))}
                     for sy, a, lo, hi, h in sorted(added)],
           'seconds': (lined['first_grid_seconds'], lined['second_grid']['seconds'])}
    with open(args.out, 'w') as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
        f.write('\n')
    print(out['set'], 'U identified', out['identified by U'], 'of', out['referenced'])
    for a in out['added']:
        print(f"  {a['system']:8} {'credited' if a['credited'] else 'NOT CREDITED'} "
              f"{a['start_seconds']:7.1f}-{a['end_seconds']:7.1f} {a['scaled_hits']:6.1f} {a['asset']}")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    sub = parser.add_subparsers(dest='command', required=True)
    for name in ('trace', 'score'):
        p = sub.add_parser(name)
        p.add_argument('panel')
        p.add_argument('report')
        p.add_argument('chains')
        p.add_argument('lines')
        p.add_argument('out')
        p.add_argument('--quota', type=int, required=True)
        p.add_argument('--jump-max', type=float, default=RULE['jump_max'])
        p.add_argument('--total', type=float, default=RULE['total'])
        if name == 'score':
            p.add_argument('--ladder')
    p = sub.add_parser('mixes')
    p.add_argument('report')
    p.add_argument('chains')
    p.add_argument('lines')
    p.add_argument('out')
    p.add_argument('--quota', type=int, required=True)
    p.add_argument('--jump-max', type=float, default=RULE['jump_max'])
    p.add_argument('--total', type=float, default=RULE['total'])
    args = parser.parse_args(argv)
    {'trace': cmd_trace, 'score': cmd_score, 'mixes': cmd_mixes}[args.command](args)


if __name__ == '__main__':
    main()
