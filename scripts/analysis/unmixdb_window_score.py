#!/usr/bin/env python3
"""Session 141: the window rules of session 137 read on short plays
generated from UnmixDB's open half (docs/brief-141.md; registration 0850;
the plays from `unmixdb_window_plays.py`).

Each of the 702 queries is searched twice by the ladder's default
matcher with `--ladder-evidence` (both grids' searches and each
detection's hits with their query times): with the 117 targets indexed
(the present arm) and with the query's fold of targets left out (the
held-out arm). Every rule is replayed from that evidence with
`window_rules.py`'s definitions, unchanged (0790's table: L, L+S, L@g,
L2r, W2, V3, V4, A15, S15, Z20).

**Events.** Under a rule at threshold H, a file's event on a query is a
candidate that passes, spanning the query times of the hits the rule
counted: for L and L+S the search's own detection (start to end); for
L@g, W2, A15 and S15 the counted runs on their grid; for L2r each
passing grid; for V3 and V4 the counted runs of both grids; for Z20 the
hits of its densest 20 s. Overlapping events of one file are merged.

**Scores of a present play** (the target is the only indexed file
played; it is labelled audible from `start_seconds` to `end_seconds`):
- *any overlap* (the harness's old score): an event of the target
  overlaps the play's span;
- *event*: the target's events matched one to one to the play at an
  intersection over union of 0.30 or more (one label per query, so at
  most one match, the best); every other event is a false event (another
  file's, or the target's unmatched);
- *labelled seconds*: seconds of the play's span covered by the target's
  events (right), and seconds covered by other files' events or by the
  target's outside its span (wrong).

**Registered** (0850; before any query is searched): (a) L+S at 240
against L at 240, any overlap, on the 702 present plays, paired by play,
the difference in points with a 95% interval from 10,000 resamplings of
the 117 source recordings (seed 2410): the claim holds when the lower end
is above 0; (b) 0790's primary, L+S at 240 against V3 at 200, read with
0790's rule (`window_rules.reading`, margin 3 points); (c) the cause of
L's misses at 240: a miss is lost to *placement* when today's rule
passes on the first grid's saved evidence at some start of a continuous
grid (`window_rules.found_shares` above 0) and to *evidence* otherwise;
the share of placement among L's misses with a 95% interval from
resampling the recordings with a miss. The mechanism holds on these data
when placement is the majority with the lower end above 0.5, and is
contradicted when evidence is the majority with the upper end of
placement's share below 0.5.

The held-out arm must name nothing: every event there is reported with
the query, its target and the file named, and a held-out record that
names its own target stops the scorer (the target was indexed).

    unmixdb_window_score.py --plays PLAYS --present EV --present-report REPORT \
        --held-out EV0 ... EV4 [--plays-sha256 X] [--cost COST --cost-sha256 Y] OUT

Standard library only.
"""

import argparse
import bisect
import hashlib
import json
import os
import random
import sys
from collections import Counter, defaultdict

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import equal_cost as ec  # noqa: E402
import window_rules as wr  # noqa: E402

LADDER = wr.LADDER_RULE
# The thresholds 0790 froze (matched to L+S at 240 in related versions
# named on the shared panels' development halves; `work/s137/cost.json`).
FROZEN = {'L': 187, 'L2r': 198, 'W2': 187, 'V3': 200, 'V4': 200, 'A15': 187, 'S15': 187,
          'Z20': 114}
REPLAYED = [f'L@{g}' for g in wr.STARTS] + wr.ALTERNATIVES
RULES = ['L', 'L+S'] + REPLAYED
SYSTEMS = ([(r, LADDER) for r in RULES]
           + [(r, h) for r, h in FROZEN.items()])
IOU = 0.30
BOOT = 10000
BOOT_SEED = 2410
PHASE_BINS = 10
EXPECTED = 702
PRIMARY_A = (('L', LADDER), ('L+S', LADDER))
PRIMARY_B = (('V3', 200), ('L+S', LADDER))


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


# --- events --------------------------------------------------------------------

def merge(intervals):
    out = []
    for a, b in sorted(intervals):
        if out and a <= out[-1][1]:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return [tuple(x) for x in out]


def span_of(windows, frames, fps):
    idx = [i for _, m in windows for i in m]
    if not idx:
        return None
    return (min(frames[i] for i in idx) / fps, max(frames[i] for i in idx) / fps)


def stretch_span(c):
    """Z20's count and the span of the hits it counts (`Candidate.stretch`,
    the first densest 20 s)."""
    idx = [i for i, d in enumerate(c.devs) if abs(d) <= c.reach]
    idx.sort(key=lambda i: c.devs[i])
    a, b = wr.densest([c.devs[i] for i in idx])
    times = sorted(c.frames[i] for i in idx[a:b])
    width = wr.STRETCH_SECONDS * c.fps
    best, where = 0, None
    for s in range(len(times)):
        e = bisect.bisect_left(times, times[s] + width)
        if e - s > best:
            best, where = e - s, (times[s] / c.fps, times[e - 1] / c.fps)
    return best, where


def candidate_events(c):
    """{rule: [(strength, span)]} for one candidate's saved evidence; a
    span is the query times of the hits the rule counts."""
    st = c.strengths()
    f, fps = c.frames, c.fps
    out = {}
    for g in wr.STARTS:
        out[f'L@{g}'] = [(st[f'L@{g}'], span_of(c.at(g), f, fps))]
    out['L2r'] = [(c.today(g), span_of(c.at(g), f, fps)) for g in (0, 5)]
    g0 = span_of(c.at(0), f, fps)
    for r in ('W2', 'A15', 'S15'):
        out[r] = [(st[r], g0)]
    pooled = span_of(c.at(0) + c.at(5), f, fps)
    for r in ('V3', 'V4'):
        out[r] = [(st[r], pooled)]
    count, where = stretch_span(c)
    assert count == st['Z20']
    out['Z20'] = [(count, where)]
    return out


class Record:
    """One query's search on both grids, each candidate measured once."""

    def __init__(self, record):
        self.raw = record
        self.searched = {'L': [], 'L+S': []}
        for k in ('first', 'second'):
            for d in record[k]:
                item = (d['asset'], wr.search_strength(d), (d['start_seconds'], d['end_seconds']))
                self.searched['L+S'].append(item)
                if k == 'first':
                    self.searched['L'].append(item)
        self.replayed = defaultdict(list)
        self.target_first = defaultdict(list)
        for d in record['first']:
            if not d.get('measured'):
                continue
            c = wr.Candidate(d, record)
            self.target_first[d['asset']].append(c)
            for rule, items in candidate_events(c).items():
                self.replayed[rule].extend((d['asset'], v, s) for v, s in items)

    def events(self, rule, h):
        """{file: merged spans} of the files named under `rule` at `h`."""
        items = self.searched[rule] if rule in self.searched else self.replayed[rule]
        out = defaultdict(list)
        for asset, strength, span in items:
            if strength >= h and span:
                out[asset].append(span)
        return {a: merge(v) for a, v in out.items()}


class Within(wr.Candidate):
    """A saved candidate keeping only its hits within the play's labelled
    span, so that a replay can credit only the play's own hits."""

    def __init__(self, c, label):
        lo, hi = label[0] * c.fps, label[1] * c.fps
        keep = [i for i, q in enumerate(c.frames) if lo <= q <= hi]
        self.frames = [c.frames[i] for i in keep]
        self.devs = [c.devs[i] for i in keep]
        self.window, self.fps, self.reach = c.window, c.fps, c.reach
        self._grids = {}


def iou(a, b):
    inter = max(0.0, min(a[1], b[1]) - max(a[0], b[0]))
    union = max(a[1], b[1]) - min(a[0], b[0])
    return inter / union if union > 0 else 0.0


def covered(spans, within=None):
    total = 0.0
    for a, b in spans:
        if within:
            a, b = max(a, within[0]), min(b, within[1])
        total += max(0.0, b - a)
    return total


def score_play(ev, target, label):
    """The scores of one present play from its events."""
    mine = ev.get(target, [])
    overlap = any(a < label[1] and b > label[0] for a, b in mine)
    best = max((iou(s, label) for s in mine), default=0.0)
    matched = best >= IOU
    n_events = sum(len(v) for v in ev.values())
    right = covered(mine, label)
    wrong = covered(mine) - right + sum(covered(v) for a, v in ev.items() if a != target)
    others = sorted(a for a in ev if a != target)
    return {'any': overlap, 'event': matched, 'iou': round(best, 4),
            'false_events': n_events - int(matched), 'right_seconds': right,
            'wrong_seconds': wrong, 'others': others}


# --- reading the runs ----------------------------------------------------------

def read_inputs(args):
    if args.plays_sha256 and sha256_file(args.plays) != args.plays_sha256:
        sys.exit('the plays file is not the registered one')
    with open(args.plays) as f:
        design = json.load(f)
    names = [q['name'] for q in design['queries']]
    if len(names) != EXPECTED or len(set(names)) != EXPECTED:
        sys.exit(f'expected {EXPECTED} distinct queries')
    present = wr.read_evidence(args.present)
    if set(present) != set(names):
        sys.exit('the present evidence is not one line per query')
    held, source = {}, {}
    for k, path in enumerate(args.held_out):
        for label, r in wr.read_evidence(path).items():
            if label in held:
                sys.exit(f'{label}: in two held-out files')
            held[label], source[label] = r, k
    if set(held) != set(names):
        sys.exit('the held-out evidence is not one line per query')
    for q in design['queries']:
        if source[q['name']] != q['fold']:
            sys.exit(f'{q["name"]}: searched in fold {source[q["name"]]}, drawn in {q["fold"]}')
        r = held[q['name']]
        if any(d['asset'] == q['target'] for d in r['first'] + r['second']):
            sys.exit(f'{q["name"]}: the held-out search names its own target, so it was indexed')
    report_check = check_report(args.present_report, present) if args.present_report else None
    if args.cost:
        if args.cost_sha256 and sha256_file(args.cost) != args.cost_sha256:
            sys.exit('the cost file is not the registered one')
        with open(args.cost) as f:
            matched = wr.matched_rules(json.load(f))
        if any(matched.get(r) != h for r, h in FROZEN.items()):
            sys.exit(f'the cost file\'s thresholds {matched} are not 0790\'s {FROZEN}')
    return design, present, held, report_check


def check_report(path, present):
    """The report's first grid against the evidence, and its confident
    plays against L at 240 with any overlap."""
    with open(path) as f:
        report = json.load(f)
    differ = level = 0
    for m in report['mixes']:
        name = m['mix']['name']
        r = present[name]
        if [(d['asset'], d['hits'], d['windows']) for d in m['detections']] != \
                [(d['asset'], d['hits'], d['windows']) for d in r['first']]:
            differ += 1
        play = m['mix']['plays'][0]
        label = (play['start_seconds'], play['end_seconds'])
        mine = Record(r).events('L', LADDER).get(play['asset'], [])
        ours = any(a < label[1] and b > label[0] for a, b in mine)
        theirs = m['score']['plays'][0]['level'] == 'confident'
        level += ours != theirs
    return {'mixes': len(report['mixes']), 'first_grid_differs': differ,
            'confident_play_differs_from_L240': level}


def rows_of(design, present, held):
    rows = []
    for q in design['queries']:
        label = (q['start_seconds'], q['end_seconds'])
        rp, rh = Record(present[q['name']]), Record(held[q['name']])
        row = {'name': q['name'], 'target': q['target'], 'length': q['length_seconds'],
               'join': q['join'], 'phase': q['phase_seconds'], 'fold': q['fold'], 'label': label,
               'present': {}, 'held': {}}
        for rule, h in SYSTEMS:
            key = f'{rule}@{h}'
            row['present'][key] = score_play(rp.events(rule, h), q['target'], label)
            row['held'][key] = rh.events(rule, h)
        row['first'] = [Within(c, label) for c in rp.target_first.get(q['target'], [])]
        row['detected'] = any(d['asset'] == q['target'] for d in rp.raw['first'])
        unmeasured = [d for d in rp.raw['first']
                      if d['asset'] == q['target'] and not d.get('measured')]
        row['unknown'] = any(d.get('clamped') or d['hits'] >= wr_floor(rp.raw) for d in unmeasured)
        row['strongest'] = {'present': strongest_other(rp, q['target']),
                            'held': strongest_other(rh, q['target'])}
        rows.append(row)
    return rows


def wr_floor(record):
    return record.get('floor_hits', 40)


def strongest_other(rec, target):
    """The strongest file other than the target under each rule (any
    threshold), as (strength, file)."""
    out = {}
    for rule in RULES:
        items = rec.searched[rule] if rule in rec.searched else rec.replayed[rule]
        out[rule] = max(((v, a) for a, v, _ in items if a != target), default=(0, None))
    return out


# --- tables --------------------------------------------------------------------

def cell(row):
    return f'{row["length"]} s {row["join"]}'


def found_table(rows):
    out = {}
    for rule, h in SYSTEMS:
        key = f'{rule}@{h}'
        t = defaultdict(lambda: Counter())
        for r in rows:
            s = r['present'][key]
            for c in (cell(r), f'{r["length"]} s', r['join'], 'all'):
                t[c]['plays'] += 1
                t[c]['any'] += s['any']
                t[c]['event'] += s['event']
                t[c]['false_events'] += s['false_events']
                t[c]['right_seconds'] += s['right_seconds']
                t[c]['wrong_seconds'] += s['wrong_seconds']
                t[c]['labelled_seconds'] += r['label'][1] - r['label'][0]
        out[key] = {c: {k: (round(v, 2) if isinstance(v, float) else v) for k, v in d.items()}
                    for c, d in sorted(t.items())}
    return out


def by_phase(rows):
    """Plays found (any overlap) by length and the play's phase against the
    first grid in whole seconds, per rule; and each play's row for the
    figure (its continuous phase and whether each rule found it)."""
    out = {}
    for rule, h in SYSTEMS:
        key = f'{rule}@{h}'
        t = defaultdict(lambda: [0, 0])
        for r in rows:
            b = min(int(r['phase']), PHASE_BINS - 1)
            for c in (f'{r["length"]} s', f'{r["length"]} s {r["join"]}'):
                t[f'{c} | {b}'][0] += r['present'][key]['any']
                t[f'{c} | {b}'][1] += 1
        out[key] = {k: v for k, v in sorted(t.items())}
    figure = [{'name': r['name'], 'target': r['target'], 'length': r['length'], 'join': r['join'],
               'phase': round(r['phase'], 6),
               'found': {f'{rule}@{h}': r['present'][f'{rule}@{h}']['any'] for rule, h in SYSTEMS}}
              for r in rows]
    return out, figure


def paired(rows, a, b, score='any', subset=None):
    ps = [r for r in rows if subset is None or subset(r)]
    ka, kb = f'{a[0]}@{a[1]}', f'{b[0]}@{b[1]}'
    xs = [r['present'][ka][score] for r in ps]
    ys = [r['present'][kb][score] for r in ps]
    units = [r['target'] for r in ps]
    only_a = [u for u, x, y in zip(units, xs, ys) if x and not y]
    only_b = [u for u, x, y in zip(units, xs, ys) if y and not x]
    return {'a': ka, 'b': kb, 'score': score, 'plays': len(ps), 'found_a': sum(xs),
            'found_b': sum(ys), 'only_a': len(only_a), 'only_a_recordings': len(set(only_a)),
            'only_b': len(only_b), 'only_b_recordings': len(set(only_b)),
            'diff': ec.boot_diff(xs, ys, units, seed=BOOT_SEED, n=BOOT)}


def claim_a(diff):
    return 'holds' if diff['low'] > 0 else 'does not hold'


def causes(rows):
    """L's misses at 240 by cause: *placement* when today's rule passes at
    some start of a continuous grid on the first grid's saved hits within
    the play's span (`found_shares` above 0); *evidence* when the saved
    hits fail at every start, or when no detection of the target holds 40
    hits within reach (below the writer's floor, so no rule at 240 can
    pass); *unknown* when a detection of the target was saved without hits
    for another reason (a clamped alignment). Unknown counts against
    placement. Beside, 0790's search conditions (no candidate, too few
    hits, too few windows)."""
    units, groups, search, cells = [], Counter(), Counter(), Counter()
    for r in rows:
        if r['present'][f'L@{LADDER}']['any']:
            continue
        one, _ = wr.found_shares(r['first']) if r['first'] else (0.0, 0.0)
        if one > 0:
            g = 'placement'
        elif r['unknown'] and not r['first']:
            g = 'unknown'
        else:
            g = 'evidence'
        placement = g == 'placement'
        groups[g] += 1
        cells[f'{cell(r)}: {g}'] += 1
        hits = r['first']
        if not r['detected']:
            why = 'no candidate'
        elif not hits:
            why = 'no saved hits (below the floor or clamped)'
        else:
            best = max(wr.summary(c.at(0), c.frames)[0] for c in hits)
            why = 'too few hits' if best < LADDER else 'too few windows'
        search[why] += 1
        units.append((r['target'], placement))
    share = None
    if units:
        by = defaultdict(lambda: [0, 0])
        for u, p in units:
            by[u][0] += 1
            by[u][1] += p
        keys = sorted(by)
        rng = random.Random(BOOT_SEED)

        def frac(sample):
            return sum(by[u][1] for u in sample) / sum(by[u][0] for u in sample)
        stats = sorted(frac([rng.choice(keys) for _ in keys]) for _ in range(BOOT))
        cut = int(0.025 * BOOT)
        share = {'share': round(frac(keys), 4), 'low': round(stats[cut], 4),
                 'high': round(stats[BOOT - 1 - cut], 4), 'misses': len(units),
                 'recordings': len(keys)}
    if share is None:
        verdict = 'no misses'
    elif share['share'] > 0.5 and share['low'] > 0.5:
        verdict = 'placement: the mechanism holds on these data'
    elif share['share'] < 0.5 and share['high'] < 0.5:
        verdict = 'evidence: the mechanism is contradicted on these data'
    else:
        verdict = 'inconclusive'
    return {'groups': dict(groups), 'by_cell': dict(sorted(cells.items())),
            'search_conditions': dict(search), 'placement_share': share, 'verdict': verdict}


def continuous(rows):
    """The share of continuous grid starts at which today's rule at 240
    finds each play on the first grid's saved hits within its span, and
    the start or the start 5 s later, summed by cell, with each play's
    values (0790's D5)."""
    t = defaultdict(lambda: {'plays': 0, 'one': 0.0, 'either': 0.0})
    each = []
    for r in rows:
        one, either = wr.found_shares(r['first']) if r['first'] else (0.0, 0.0)
        each.append({'name': r['name'], 'target': r['target'], 'phase': round(r['phase'], 6),
                     'one': one, 'either': either})
        for c in (cell(r), 'all'):
            t[c]['plays'] += 1
            t[c]['one'] += one
            t[c]['either'] += either
    out = {c: {k: (round(v, 3) if isinstance(v, float) else v) for k, v in d.items()}
           for c, d in sorted(t.items())}
    out['plays_each'] = each
    return out


def held_out(rows):
    """Every file named on the held-out arm, per rule, as recording-file
    pairs and query-file pairs, with the strongest other file's strength."""
    out = {}
    for rule, h in SYSTEMS:
        key = f'{rule}@{h}'
        pairs = defaultdict(list)
        queries = 0
        for r in rows:
            named = r['held'][key]
            queries += bool(named)
            for a, spans in named.items():
                pairs[(r['target'], a)].append({'query': r['name'], 'spans': spans})
        out[key] = {'queries_naming_a_file': queries,
                    'recording_file_pairs': len(pairs),
                    'query_file_pairs': sum(len(v) for v in pairs.values()),
                    'named': [{'target': t, 'file': a, 'queries': len(v), 'where': v}
                              for (t, a), v in sorted(pairs.items())]}
    strongest = {}
    for rule in RULES:
        best = max(((r['strongest']['held'][rule][0], r['strongest']['held'][rule][1], r['name'])
                    for r in rows), default=(0, None, None), key=lambda x: x[0])
        strongest[rule] = {'strength': best[0], 'file': best[1], 'query': best[2]}
    return {'by_system': out, 'strongest_other': strongest}


def present_others(rows):
    out = {}
    for rule, h in SYSTEMS:
        key = f'{rule}@{h}'
        pairs = Counter()
        for r in rows:
            for a in r['present'][key]['others']:
                pairs[(r['target'], a)] += 1
        out[key] = [{'target': t, 'file': a, 'queries': n} for (t, a), n in sorted(pairs.items())]
    return out


def score(args):
    design, present, held, report_check = read_inputs(args)
    rows = rows_of(design, present, held)
    phase, figure = by_phase(rows)
    a = paired(rows, *PRIMARY_A)
    b = paired(rows, *PRIMARY_B)
    out = {
        'plays_sha256': sha256_file(args.plays),
        'report_check': report_check,
        'replay_check': replay_check(present, held),
        'registered': {
            'a': dict(a, reading=claim_a(a['diff'])),
            'b': dict(b, reading=wr.reading(b['diff'])),
            'c': causes(rows),
        },
        'beside': {
            'a_event': paired(rows, *PRIMARY_A, score='event'),
            'b_event': paired(rows, *PRIMARY_B, score='event'),
            'a_by_length': {n: paired(rows, *PRIMARY_A, subset=lambda r, n=n: r['length'] == n)
                            for n in design['lengths']},
            'b_by_length': {n: paired(rows, *PRIMARY_B, subset=lambda r, n=n: r['length'] == n)
                            for n in design['lengths']},
        },
        'found': found_table(rows),
        'by_phase': phase,
        'continuous': continuous(rows),
        'held_out': held_out(rows),
        'present_others': present_others(rows),
        'strongest_other_present': {
            rule: max(((r['strongest']['present'][rule][0], r['strongest']['present'][rule][1],
                        r['name']) for r in rows), key=lambda x: x[0]) for rule in RULES},
        'recordings': len({r['target'] for r in rows}),
        'figure': figure,
    }
    return out


def replay_check(present, held):
    total = Counter()
    for arm, recs in (('present', present), ('held', held)):
        for r in recs.values():
            n, bad = wr.check_record(r)
            total[f'{arm}_measured'] += n
            total[f'{arm}_differ'] += bad
    return dict(total)


def text(out):
    lines = []
    reg = out['registered']
    for k in ('a', 'b'):
        p = reg[k]
        d = p['diff']
        lines.append(f'({k}) {p["b"]} - {p["a"]}: {p["found_b"]} against {p["found_a"]} of {p["plays"]}; '
                     f'{d["points"]:+.2f} points [{d["low"]:+.2f}, {d["high"]:+.2f}] over {d["units"]} '
                     f'recordings; only {p["a"]} {p["only_a"]} ({p["only_a_recordings"]}), only '
                     f'{p["b"]} {p["only_b"]} ({p["only_b_recordings"]}): {p["reading"]}')
    c = reg['c']
    lines.append(f'(c) L@240 misses: {c["groups"]}; share {c["placement_share"]}: {c["verdict"]}')
    lines.append(f'    search conditions: {c["search_conditions"]}')
    lines.append('')
    lines.append('found (any overlap / event at IoU 0.30), by cell:')
    cells = [k for k in out['found'][f'L@{LADDER}'] if ' s ' in k] + ['all']
    lines.append('system'.ljust(10) + ''.join(c.rjust(14) for c in cells))
    for key, t in out['found'].items():
        lines.append(key.ljust(10) + ''.join(f'{t[c]["any"]}/{t[c]["event"]}'.rjust(14) for c in cells))
    lines.append('')
    lines.append('held-out arm, queries naming a file:')
    for key, t in out['held_out']['by_system'].items():
        lines.append(f'  {key}: {t["queries_naming_a_file"]} ({t["recording_file_pairs"]} pairs) '
                     + '; '.join(f'{n["target"]} -> {n["file"]} x{n["queries"]}' for n in t['named'][:5]))
    lines.append(f'checks: report {out["report_check"]}; replay {out["replay_check"]}')
    return '\n'.join(lines)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument('--plays', required=True)
    p.add_argument('--plays-sha256')
    p.add_argument('--present', required=True)
    p.add_argument('--present-report')
    p.add_argument('--held-out', nargs='+', required=True)
    p.add_argument('--cost')
    p.add_argument('--cost-sha256')
    p.add_argument('out')
    args = p.parse_args(argv)
    out = score(args)
    with open(args.out, 'w') as f:
        json.dump(out, f, indent=1, sort_keys=True, default=list)
        f.write('\n')
    print(text(out))


if __name__ == '__main__':
    main()
