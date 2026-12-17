#!/usr/bin/env python3
"""Session 127: does the invariant engine's lead over the ladder survive a
play longer than 30 seconds? (docs/brief-127.md, "The registration").

Scores the reports of `gunfinger-eval invariant-nas panel` on a panel with
lengths (`nas_panel.py draw --design s127`): R (quota 40 under A40 or
T3-36, the report's own `confident`) and the ladder's default matcher, on
the same renders. A query is right under an engine when it makes a
confident detection of group (a) or (b) (`nas_panel.group_of`; on a blend
the partner's recording is `partner`, neither right nor wrong). Groups (c)
and (d) are the errors counted on every arm.

    longer_plays.py score PANEL --invariant REPORT [--invariant REPORT] \\
        --ladder REPORT [--ladder REPORT] [--sha256 HEX] \\
        [--verdicts FILE --same-titles FILE] [--trial-verdicts FILE \\
        --trial-same-titles FILE] OUT
    longer_plays.py mixes --invariant REPORT,CHAINS --ladder REPORT \\
        --prefix DIR OUT

`mixes` (step 4): generated mixes searched by both engines, R read from
the chains of a run under the union as `composed.py mixes` reads it; per
play of an indexed file, which engines find it (a confident entry of its
cluster overlapping it) and the seconds each covers, and the plays found
by one engine only.

Several reports of one engine (searched by `--lengths`) are joined; both
engines must hold the same queries, every condition of each arm and
length they hold. With `--sha256` the panel must be the registered one.
With `--digests` (written by `digests` after the renders and before any
search) every render must still hold the bytes it held then. The trial
files give a labelled secondary reading (common.md, "Data").

    longer_plays.py digests PANEL RENDERS_DIR OUT

Two descriptions after the registered runs (the orchestrating thread's
request of 2026-12-17, 04:35; no bar):

    longer_plays.py windows PANEL --invariant REPORT,CHAINS \\
        --ladder REPORT,LINES OUT
    longer_plays.py noise PANEL --invariant REPORT [...] \\
        --ladder REPORT [...] RENDERS_DIR OUT

`windows`: on the 60 s plays, the fewest windows of 10 s from the play's
start after which each engine's rule passes on the right file's
evidence in those windows alone: R's chain lines under A40 or T3-36, and
for the ladder the strongest first-pass line of the file in each window
(`--ladder-lines`) under 240 hits in 3 windows, a proxy whose agreement
with the ladder's own answer on the whole play is reported. `noise`, on
a panel with lengths and one noise condition at 0 dB (the registered
one): each noise play's signal-to-noise ratio, assuming the noise's RMS
is the same in every cut (pink noise is stationary; its level is set
over the longest play, so a shorter play has its own ratio: the control
play's RMS level less the longest control play's, read by FFmpeg's
`astats`), and the answers of both engines by bands of it. A panel of
several noise levels at one length is read with `score` instead.
"""

import argparse
import functools
import hashlib
import json
import os
import random
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import breaks as bk  # noqa: E402
import composed as cp  # noqa: E402
import nas_panel as np_  # noqa: E402
import query_ledger as ql  # noqa: E402

ROOT = ql.ROOT
# The primary question (brief 127, step 3), fixed before the run: at
# PRIMARY_LENGTH s, on how many of these conditions R answers at least
# MARGIN points more than the ladder, paired, with the lower end of the
# interval over recordings above 0.
PRIMARY = ['pitch-ride-2pct', 'clipping-12db', 'beatmatched-0db', 'pink-noise-snr-0db']
PRIMARY_LENGTH = 60.0
MARGIN = 10.0
SURVIVES = 2
RESAMPLES = 10_000
BOOTSTRAP_SEED = 127
# The configuration text of `--invariant-variant query-dense+quota-40`,
# as the reports of session 127's pilot write it.
INVARIANT_CONFIGURATION = (
    'invariant-v0 triplets-v0 partners=2/loudest box=128x63 span>=16 quota=40/s intervals=/4 '
    'bands=8 ratio=6bit query-quota=none window=+-2 min-hits=3 line=4st span=2st shift=1bin '
    'per-asset=3 slopes=ladder=0.92..1.08/0.004; events-v0 rate=8000 step=64 cq=72/oct '
    'from=110Hz bins=360 q=brown/36 tile=11x12 floor=-60 blur=3x3 triplets-v0 partners=2/loudest '
    'box=128x63 span>=16 quota=40/s intervals=/4 bands=8 ratio=6bit query-quota=none')
INVARIANT_RULE = 'confident: A40 or T3-36'
LADDER_RULE = 'confident: 240 hits in 3 windows'
ENGINES = ['invariant', 'ladder']


def expected_queries(panel):
    """Every query the panel plays: (number, condition, speed, length)."""
    lengths = {'present': panel['lengths_seconds']}
    left_out = panel.get('left_out_lengths_seconds') or panel['lengths_seconds']
    lengths.update(absent=left_out, relatives=left_out)
    plan = np_.query_plan(panel['conditions'], panel['speeds_percent'])
    return {(e['number'], c, v, s) for e in panel['excerpts']
            for c, v in plan for s in lengths[e['arm']]}


def key_of(q):
    return (q['number'], q['condition'], q['speed_percent'], q['play_seconds'])


def joined_reports(paths, panel, digest, engine):
    """The queries of one engine's reports, by key, each searched once,
    each a query of this panel file, engine and configuration."""
    by_key = {}
    for path in paths:
        report = ql.read_json(path)
        if report.get('panel_sha256') != digest or report['panel'] != panel['name']:
            sys.exit(f'{path} is not a report of this panel file')
        if report['engine'] != engine:
            sys.exit(f'{path} is of the {report["engine"]} engine, not {engine}')
        if engine == 'invariant':
            ok = (report['configuration'] == INVARIANT_CONFIGURATION
                  and report['rule'].startswith(INVARIANT_RULE))
        else:
            ok = (report['configuration'] == 'default' and report['rule'].startswith(LADDER_RULE)
                  and report.get('rungs') is None)
        if not ok:
            sys.exit(f'{path} is not of the registered configuration: '
                     f'{report["configuration"]}; {report["rule"]}')
        for q in report['queries']:
            key = key_of(q)
            excerpt = panel['excerpts'][q['number']]
            if q['asset'] != excerpt['asset'] or q['arm'] != excerpt['arm']:
                sys.exit(f'{path}: query {key} names another file or arm than the panel')
            if key in by_key:
                sys.exit(f'{engine}: query {key} is searched twice')
            by_key[key] = q
    return by_key


def checked_queries(panel, reports):
    """Both engines' queries, the same keys and renders, each arm's every
    condition at each length searched."""
    expected = expected_queries(panel)
    keys = set(reports['invariant'])
    if keys != set(reports['ladder']):
        sys.exit('the engines searched different queries')
    if not keys <= expected:
        sys.exit('a report holds a query the panel does not play')
    searched = {(panel['excerpts'][n]['arm'], s) for n, _, _, s in keys}
    whole = {k for k in expected if (panel['excerpts'][k[0]]['arm'], k[3]) in searched}
    if keys != whole:
        sys.exit(f'{len(whole - keys)} queries of the arms and lengths searched are missing')
    for k in keys:
        if reports['invariant'][k]['render'] != reports['ladder'][k]['render']:
            sys.exit(f'query {k}: the engines searched different renders')
    return sorted(keys)


def relations(verdicts, same_titles, of):
    titles = np_.cluster_links(np_.same_title_pairs(same_titles), of)
    documented = np_.cluster_links([(a, b) for label, a, b, _ in ql.verdict_lines(verdicts)
                                    if label == 'different'], of)
    return titles, documented


def check_removal(panel, queries, of):
    """Stops on any detection of a left-out arm's played or partner
    cluster: a removal that failed."""
    for engine, by_key in queries.items():
        for k, q in by_key.items():
            e = panel['excerpts'][k[0]]
            if e['arm'] == 'present':
                continue
            gone = {e['cluster'], e['partner']['cluster']}
            for d in q['detections']:
                if ql.cluster_of(of, d['asset']) in gone:
                    sys.exit(f'{engine}: {q["render"]} detects {d["asset"]}, which the panel leaves out')


def group_of(asset, excerpt, blend, of, titles, documented):
    """`nas_panel.group_of`, except that on a blend a detection of the
    partner's cluster or its same-title files is `partner` even where a
    same-title line also links it to the played cluster, so that the
    partner's answer is never counted as the played recording's."""
    c = ql.cluster_of(of, asset)
    if blend and c != excerpt['cluster']:
        partner = excerpt['partner']['cluster']
        if c == partner or c in titles.get(partner, ()):
            return 'partner', False
    return np_.group_of(asset, excerpt, blend, of, titles, documented)


def outcome(q, excerpt, blend, of, titles, documented):
    """Whether the query is right, and its confident detections of other
    recordings with their groups."""
    right = False
    other = []
    for d in q['detections']:
        if not d['confident']:
            continue
        group, through = group_of(d['asset'], excerpt, blend, of, titles, documented)
        if group in ('a', 'b'):
            right = True
        elif group in ('c', 'd'):
            other.append({'asset': d['asset'], 'group': group, 'through_partner': through,
                          'hits': d['hits'], 'windows': d['windows']})
    return right, other


def bootstrap(differences, cell):
    """The 95% percentile interval of the mean of `differences` (one per
    recording, in points), resampling recordings, from a generator seeded
    by the cell alone, so that no other cell changes its interval."""
    rng = random.Random(f'{BOOTSTRAP_SEED} {cell}')
    n = len(differences)
    means = sorted(sum(differences[rng.randrange(n)] for _ in range(n)) / n
                   for _ in range(RESAMPLES))
    return means[int(0.025 * RESAMPLES)], means[int(0.975 * RESAMPLES) - 1]


def score(panel, keys, queries, of, titles, documented):
    """Per query and engine: right, and the other recordings named."""
    blends = {c for c in panel['conditions']
              if c.startswith(('blend-', 'beatmatched-'))}
    out = {}
    for k in keys:
        excerpt = panel['excerpts'][k[0]]
        out[k] = {engine: outcome(queries[engine][k], excerpt, k[1] in blends, of, titles, documented)
                  for engine in ENGINES}
    return out


def table(panel, keys, scored):
    """Right answers by arm, condition, length and engine, with the paired
    comparison of R and the ladder per recording."""
    cells = {}
    for k in keys:
        arm = panel['excerpts'][k[0]]['arm']
        cells.setdefault((arm, k[1], k[2], k[3]), []).append(k)
    rows = []
    for (arm, condition, speed, seconds), ks in sorted(cells.items()):
        r = [scored[k]['invariant'][0] for k in ks]
        lad = [scored[k]['ladder'][0] for k in ks]
        diffs = [100.0 * (int(a) - int(b)) for a, b in zip(r, lad)]
        cell = f'{arm} {condition} {speed:+.2f} {seconds:.0f}'
        lo, hi = bootstrap(diffs, cell) if arm == 'present' else (None, None)
        rows.append({
            'arm': arm, 'condition': condition, 'speed_percent': speed, 'seconds': seconds,
            'recordings': len(ks), 'invariant': sum(r), 'ladder': sum(lad),
            'only_invariant': sum(a and not b for a, b in zip(r, lad)),
            'only_ladder': sum(b and not a for a, b in zip(r, lad)),
            'difference_points': sum(diffs) / len(diffs), 'interval': [lo, hi],
            'only_invariant_numbers': [k[0] for k, a, b in zip(ks, r, lad) if a and not b],
            'only_ladder_numbers': [k[0] for k, a, b in zip(ks, r, lad) if b and not a],
        })
    return rows


def primary(rows):
    """The registered answer: the primary conditions at PRIMARY_LENGTH s
    on the present arm, each with its verdict, and the count."""
    found = {}
    for row in rows:
        if row['arm'] == 'present' and row['seconds'] == PRIMARY_LENGTH and row['condition'] in PRIMARY:
            lo = row['interval'][0]
            found[row['condition']] = dict(
                difference_points=row['difference_points'], interval=row['interval'],
                leads=row['difference_points'] >= MARGIN and lo is not None and lo > 0)
    if sorted(found) != sorted(PRIMARY):
        return None
    count = sum(v['leads'] for v in found.values())
    verdict = ('survives' if count >= SURVIVES else
               'one condition' if count == 1 else 'does not survive')
    return {'conditions': found, 'count': count, 'verdict': verdict}


def over_length(panel, keys, scored):
    """Per engine, condition and pair of lengths on the present arm: the
    recordings answered at the longer length and not the shorter (gained)
    and the reverse (lost)."""
    by = {}
    for k in keys:
        if panel['excerpts'][k[0]]['arm'] == 'present':
            by[k] = scored[k]
    lengths = sorted({k[3] for k in by})
    out = []
    for engine in ENGINES:
        for condition in panel['conditions']:
            for short, long_ in zip(lengths, lengths[1:]):
                gained = lost = 0
                for k in by:
                    if k[1] != condition or k[3] != short:
                        continue
                    other = (k[0], k[1], k[2], long_)
                    a, b = by[k][engine][0], by[other][engine][0]
                    gained += b and not a
                    lost += a and not b
                out.append({'engine': engine, 'condition': condition, 'from': short, 'to': long_,
                            'gained': gained, 'lost': lost})
    return out


def errors(panel, keys, scored):
    """Per arm, length and engine: queries naming a group (c) or (d) file,
    the query-file pairs and recording-file pairs, and the pairs that one
    engine names and the other does not on the same queries."""
    out = {}
    for k in keys:
        e = panel['excerpts'][k[0]]
        cell = out.setdefault(f"{e['arm']} {k[3]:.0f} s", {
            engine: {'queries': {'c': 0, 'd': 0}, 'query_file_pairs': set(),
                     'recording_file_pairs': {}} for engine in ENGINES})
        for engine in ENGINES:
            other = scored[k][engine][1]
            for group in ('c', 'd'):
                cell[engine]['queries'][group] += any(f['group'] == group for f in other)
            for f in other:
                cell[engine]['query_file_pairs'].add((k, f['asset']))
                pair = (e['asset'], f['asset'])
                cell[engine]['recording_file_pairs'].setdefault(pair, {
                    'group': f['group'], 'conditions': set(), 'most_hits': 0})
                cell[engine]['recording_file_pairs'][pair]['conditions'].add(k[1])
                cell[engine]['recording_file_pairs'][pair]['most_hits'] = max(
                    cell[engine]['recording_file_pairs'][pair]['most_hits'], f['hits'])
    result = {}
    for name, cell in sorted(out.items()):
        inv, lad = cell['invariant'], cell['ladder']
        result[name] = {
            engine: {'queries': c['queries'], 'query_file_pairs': len(c['query_file_pairs']),
                     'recording_file_pairs': len(c['recording_file_pairs']),
                     'pairs': [{'played': p[0], 'named': p[1], 'group': v['group'],
                                'conditions': sorted(v['conditions']), 'most_hits': v['most_hits']}
                               for p, v in sorted(c['recording_file_pairs'].items())]}
            for engine, c in cell.items()}
        for a, b, label in ((inv, lad, 'invariant_not_ladder'), (lad, inv, 'ladder_not_invariant')):
            result[name][label] = {
                'query_file_pairs': len(a['query_file_pairs'] - b['query_file_pairs']),
                'queries': sorted({f'{k[0]} {k[1]} {k[3]:.0f} s: {asset}'
                                   for k, asset in a['query_file_pairs'] - b['query_file_pairs']}),
                'recording_file_pairs': [
                    {'played': p[0], 'named': p[1], 'group': v['group'],
                     'conditions': sorted(v['conditions']), 'most_hits': v['most_hits']}
                    for p, v in sorted(a['recording_file_pairs'].items())
                    if p not in b['recording_file_pairs']]}
    return result


def reading(panel, keys, queries, of, verdicts, same_titles):
    titles, documented = relations(verdicts, same_titles, of)
    scored = score(panel, keys, queries, of, titles, documented)
    rows = table(panel, keys, scored)
    return scored, {'rows': rows, 'primary': primary(rows),
                    'over_length': over_length(panel, keys, scored),
                    'errors': errors(panel, keys, scored)}


def changed(panel, keys, first, second):
    """Queries whose outcome differs between two readings."""
    out = []
    for k in keys:
        for engine in ENGINES:
            if first[k][engine] != second[k][engine]:
                out.append({'number': k[0], 'played': panel['excerpts'][k[0]]['asset'],
                            'condition': k[1], 'seconds': k[3], 'engine': engine,
                            'present': first[k][engine], 'trial': second[k][engine]})
    return out


def file_digest(path):
    with open(path, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()


def render_digests(panel, renders):
    """Every render of the panel below `renders` (the run's
    `nas-panel/<name>`), by its path relative to it, with its SHA-256."""
    lengths = {'present': panel['lengths_seconds']}
    left_out = panel.get('left_out_lengths_seconds') or panel['lengths_seconds']
    lengths.update(absent=left_out, relatives=left_out)
    plan = np_.query_plan(panel['conditions'], panel['speeds_percent'])
    out = {}
    for e in panel['excerpts']:
        for c, v in plan:
            for s in lengths[e['arm']]:
                path = f"{c}/{e['number']:04d}-{v:+.2f}-{s:.0f}s.mp3"
                out[path] = file_digest(os.path.join(renders, path))
    return out


def cmd_digests(args):
    panel = ql.read_json(args.panel)
    out = {'panel_sha256': file_digest(args.panel), 'renders': render_digests(panel, args.renders)}
    with open(args.out, 'w') as f:
        json.dump(out, f, indent=1)
        f.write('\n')
    print(f"{len(out['renders'])} renders; wrote {args.out}")


def check_digests(panel, digest, keys, queries, path):
    """Every render searched still holds the bytes recorded before the
    first search, and both engines searched it at the same path."""
    recorded = ql.read_json(path)
    if recorded['panel_sha256'] != digest:
        sys.exit(f'{path} records the renders of another panel file')
    for k in keys:
        render = queries['invariant'][k]['render']
        relative = '/'.join(render.split('/')[-2:])
        if file_digest(render) != recorded['renders'].get(relative):
            sys.exit(f'{render} no longer holds the bytes recorded before the search')


def cmd_score(args):
    panel = ql.read_json(args.panel)
    digest = file_digest(args.panel)
    if args.sha256 and digest != args.sha256:
        sys.exit(f'the panel is not the registered one: {digest}')
    of, _ = ql.load_clusters([os.path.join(ROOT, p) for p in ql.CLUSTER_FILES])
    queries = {'invariant': joined_reports(args.invariant, panel, digest, 'invariant'),
               'ladder': joined_reports(args.ladder, panel, digest, 'ladder')}
    keys = checked_queries(panel, queries)
    if args.digests:
        check_digests(panel, digest, keys, queries, args.digests)
    check_removal(panel, queries, of)
    scored, result = reading(panel, keys, queries, of, args.verdicts, args.same_titles)
    titles, _ = relations(args.verdicts, args.same_titles, of)
    linked = [e['number'] for e in panel['excerpts']
              if e['partner']['cluster'] in titles.get(e['cluster'], ())]
    out = {'panel': panel['name'], 'panel_sha256': digest, 'renders_checked': bool(args.digests),
           'verdicts': args.verdicts, 'same_titles': args.same_titles,
           'partners_linked_by_title': linked,
           'recordings': {arm: sum(e['arm'] == arm for e in panel['excerpts'])
                          for arm in ('present', 'absent', 'relatives')},
           'queries': len(keys), **result}
    if args.trial_verdicts:
        trial_scored, trial = reading(panel, keys, queries, of,
                                      args.trial_verdicts, args.trial_same_titles)
        out['trial'] = {'verdicts': args.trial_verdicts, 'same_titles': args.trial_same_titles,
                        'primary': trial['primary'], 'errors': trial['errors'],
                        'changed': changed(panel, keys, scored, trial_scored)}
    with open(args.out, 'w') as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
        f.write('\n')
    print_summary(out)


def print_summary(out):
    print(f"panel {out['panel']}: {out['queries']} queries; recordings {out['recordings']}")
    print('arm condition length: R, ladder (of n); R only, ladder only; difference [95% interval]')
    for r in out['rows']:
        lo, hi = r['interval']
        interval = f' [{lo:+.1f}, {hi:+.1f}]' if lo is not None else ''
        print(f"{r['arm']:8} {r['condition']:28} {r['seconds']:3.0f} s: {r['invariant']:3d} {r['ladder']:3d} "
              f"(of {r['recordings']}); +{r['only_invariant']} -{r['only_ladder']}; "
              f"{r['difference_points']:+.1f}{interval}")
    p = out['primary']
    if p:
        print(f"primary at {PRIMARY_LENGTH:.0f} s: {p['count']} of {len(PRIMARY)} lead by {MARGIN:.0f} points "
              f"with the interval above 0: {p['verdict']}")
    for name, cell in out['errors'].items():
        print(f"errors {name}: " + '; '.join(
            f"{e} queries (c) {cell[e]['queries']['c']}, (d) {cell[e]['queries']['d']}, "
            f"query-file pairs {cell[e]['query_file_pairs']}, recording-file pairs {cell[e]['recording_file_pairs']}"
            for e in ENGINES))
    if 'trial' in out:
        t = out['trial']
        print(f"trial reading: primary {t['primary'] and t['primary']['verdict']}; {len(t['changed'])} query outcomes change")


def cmd_mixes(args):
    of, _ = ql.load_clusters([os.path.join(ROOT, ql.CORPUS_CLUSTERS)])
    report, chains = args.invariant.split(',')
    systems = {'invariant': (ql.read_json(report), chains, 'A40T36'),
               'ladder': (ql.read_json(args.ladder), None, None)}
    truth = None
    named = {}
    for engine, (r, chain_path, rule) in systems.items():
        plays = {m['mix']['name']: m['mix']['plays'] for m in r['mixes']}
        if truth is None:
            truth = plays
        elif plays != truth:
            sys.exit(f'{engine}: other mixes than the first engine\'s')
        named[engine], _ = cp.mix_rows(engine, r, chain_path, None, rule, False, args.prefix)
    rows = []
    for k, ps in sorted(truth.items()):
        for p in ps:
            if p.get('held_out'):
                continue
            c = ql.cluster_of(of, p['asset'])
            window = (p['start_seconds'], p['end_seconds'])
            row = {'mix': k, 'asset': p['asset'], 'seconds': window[1] - window[0]}
            for engine in ENGINES:
                cover = [(max(a, window[0]), min(b, window[1]))
                         for asset, spans, _ in named[engine][k]
                         if ql.cluster_of(of, asset) == c for a, b in spans]
                cover = [(a, b) for a, b in cover if b > a]
                row[engine] = bk.overlap(window, cover) if cover else None
            rows.append(row)
    found = {e: [r for r in rows if r[e] is not None] for e in ENGINES}
    out = {'plays': len(rows), 'play_seconds': sum(r['seconds'] for r in rows),
           'found': {e: len(found[e]) for e in ENGINES},
           'covered_seconds': {e: sum(r[e] for r in found[e]) for e in ENGINES},
           'only': {e: [r for r in found[e] if r[o] is None]
                    for e, o in (('invariant', 'ladder'), ('ladder', 'invariant'))},
           'rows': rows}
    with open(args.out, 'w') as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
        f.write('\n')
    print(f"{out['plays']} plays, {out['play_seconds']:.1f} s; found {out['found']}; "
          f"seconds {({e: round(v, 1) for e, v in out['covered_seconds'].items()})}")
    for e, only in out['only'].items():
        for r in only:
            print(f"only {e}: {r['mix']} {r['asset']} ({r['seconds']:.1f} s, {r[e]:.1f} s covered)")


WINDOW_SECONDS = 10.0
LADDER_TOTAL = 240
LADDER_WINDOWS = 3


def right_assets(q, excerpt, blend, of, titles, documented):
    return {d['asset'] for d in q['detections']
            if group_of(d['asset'], excerpt, blend, of, titles, documented)[0] in ('a', 'b')}


def ladder_needed(lines, windows):
    """The fewest leading windows whose strongest line per window sum to
    LADDER_TOTAL hits in LADDER_WINDOWS windows or more; None if all
    `windows` do not."""
    best = {}
    for row in lines:
        best[row[0]] = max(best.get(row[0], 0), row[1])
    for k in range(1, windows + 1):
        kept = [h for w, h in best.items() if w < k]
        if len(kept) >= LADDER_WINDOWS and sum(kept) >= LADDER_TOTAL:
            return k
    return None


def invariant_needed(lines, windows):
    for k in range(1, windows + 1):
        if cp.confident('A40T36', [x[1] for x in lines if x[0] < k], 40):
            return k
    return None


def cmd_windows(args):
    panel = ql.read_json(args.panel)
    digest = file_digest(args.panel)
    of, _ = ql.load_clusters([os.path.join(ROOT, p) for p in ql.CLUSTER_FILES])
    titles, documented = relations(np_.VERDICTS, np_.SAME_TITLES, of)
    blends = {c for c in panel['conditions'] if c.startswith(('blend-', 'beatmatched-'))}
    ireport, ichains = args.invariant.split(',')
    lreport, llines = args.ladder.split(',')
    inv = joined_reports([ireport], panel, digest, 'invariant')
    lad = joined_reports([lreport], panel, digest, 'ladder')
    chains = {c['label']: c for c in (json.loads(x) for x in open(ichains))}
    lines = {c['label']: c for c in (json.loads(x) for x in open(llines))}
    windows = int(args.seconds // WINDOW_SECONDS)
    rows = {}
    agree = {'invariant': [0, 0], 'ladder': [0, 0]}
    for k, lq in sorted(lad.items()):
        if k[3] != args.seconds or panel['excerpts'][k[0]]['arm'] != 'present':
            continue
        iq = inv[k]
        excerpt = panel['excerpts'][k[0]]
        right = right_assets(iq, excerpt, k[1] in blends, of, titles, documented)
        right |= {d['asset'] for d in lq['detections']
                  if group_of(d['asset'], excerpt, k[1] in blends, of, titles, documented)[0] in ('a', 'b')}
        chain = chains.get(iq['render'])
        traced = lines.get(lq['render'])
        if chain is None or traced is None:
            sys.exit(f'query {k}: no chain or ladder line for its render')
        i_need = min((n for d in chain['detections'] if d['asset'] in right
                      for n in [invariant_needed(d['lines'], windows)] if n), default=None)
        if iq['render'] != lq['render'] or traced['label'] != lq['render'] or chain['label'] != iq['render']:
            sys.exit(f'query {k}: the engines or their traces name different renders')
        l_need = min((n for asset, ls in traced['lines'].items()
                      if group_of(asset, excerpt, k[1] in blends, of, titles, documented)[0] in ('a', 'b')
                      for n in [ladder_needed(ls, windows)] if n), default=None)
        i_right = any(d['confident'] and d['asset'] in right for d in iq['detections'])
        l_right = any(d['confident'] and d['asset'] in right for d in lq['detections'])
        for engine, need, actual in (('invariant', i_need, i_right), ('ladder', l_need, l_right)):
            agree[engine][0] += (need is not None) == actual
            agree[engine][1] += 1
        row = rows.setdefault(k[1], {e: {str(n): 0 for n in range(1, windows + 1)} | {'never': 0}
                                     for e in ENGINES})
        row['invariant'][str(i_need) if i_need else 'never'] += 1
        row['ladder'][str(l_need) if l_need else 'never'] += 1
    out = {'seconds': args.seconds, 'window_seconds': WINDOW_SECONDS, 'needed': rows,
           'agreement_with_the_whole_play': agree}
    with open(args.out, 'w') as f:
        json.dump(out, f, indent=1)
        f.write('\n')
    print(f"agreement of the proxy with each engine's own answer on the whole play: {agree}")
    for condition, row in rows.items():
        for engine in ENGINES:
            print(f"{condition:22} {engine:9} " + ' '.join(f"{n}:{v}" for n, v in row[engine].items()))


@functools.cache
def rms_level(path):
    err = subprocess.run(['ffmpeg', '-nostdin', '-v', 'info', '-i', path, '-af',
                          'astats=measure_overall=RMS_level:measure_perchannel=none', '-f', 'null', '-'],
                         capture_output=True, text=True).stderr
    for line in err.splitlines():
        if 'RMS level dB:' in line:
            return float(line.rsplit(':', 1)[1])
    sys.exit(f'no RMS level for {path}')


NOISE_BANDS = [(-99.0, -3.0), (-3.0, -1.5), (-1.5, -0.5), (-0.5, 0.5), (0.5, 1.5), (1.5, 3.0), (3.0, 99.0)]


def cmd_noise(args):
    panel = ql.read_json(args.panel)
    digest = file_digest(args.panel)
    of, _ = ql.load_clusters([os.path.join(ROOT, p) for p in ql.CLUSTER_FILES])
    queries = {'invariant': joined_reports(args.invariant, panel, digest, 'invariant'),
               'ladder': joined_reports(args.ladder, panel, digest, 'ladder')}
    keys = checked_queries(panel, queries)
    scored = score(panel, keys, queries, of, *relations(np_.VERDICTS, np_.SAME_TITLES, of))
    longest = max(panel['lengths_seconds'])
    rows = []
    for k in keys:
        e = panel['excerpts'][k[0]]
        if k[1] != 'pink-noise-snr-0db' or e['arm'] != 'present':
            continue
        play = os.path.join(args.renders, f"control/{k[0]:04d}-{k[2]:+.2f}-{k[3]:.0f}s.mp3")
        whole = os.path.join(args.renders, f"control/{k[0]:04d}-{k[2]:+.2f}-{longest:.0f}s.mp3")
        snr = rms_level(play) - rms_level(whole)
        rows.append({'number': k[0], 'seconds': k[3], 'snr_db': snr,
                     'invariant': scored[k]['invariant'][0], 'ladder': scored[k]['ladder'][0]})
    bands = []
    for lo, hi in NOISE_BANDS:
        for seconds in sorted({r['seconds'] for r in rows}):
            inside = [r for r in rows if lo <= r['snr_db'] < hi and r['seconds'] == seconds]
            if inside:
                bands.append({'from_db': lo, 'to_db': hi, 'seconds': seconds, 'plays': len(inside),
                              'invariant': sum(r['invariant'] for r in inside),
                              'ladder': sum(r['ladder'] for r in inside)})
    with open(args.out, 'w') as f:
        json.dump({'rows': rows, 'bands': bands}, f, indent=1)
        f.write('\n')
    for b in bands:
        print(f"SNR {b['from_db']:+.1f} to {b['to_db']:+.1f} dB, {b['seconds']:.0f} s: {b['plays']} plays, "
              f"R {b['invariant']}, ladder {b['ladder']}")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    sub = parser.add_subparsers(dest='command', required=True)
    p = sub.add_parser('score')
    p.add_argument('panel')
    p.add_argument('--invariant', action='append', required=True)
    p.add_argument('--ladder', action='append', required=True)
    p.add_argument('--sha256')
    p.add_argument('--digests', help="the renders' digests, as `digests` wrote them before the search")
    p.add_argument('--verdicts', default=np_.VERDICTS)
    p.add_argument('--same-titles', default=np_.SAME_TITLES)
    p.add_argument('--trial-verdicts')
    p.add_argument('--trial-same-titles')
    p.add_argument('out')
    p = sub.add_parser('windows')
    p.add_argument('panel')
    p.add_argument('--invariant', required=True, help='REPORT,CHAINS')
    p.add_argument('--ladder', required=True, help='REPORT,LINES (--ladder-lines)')
    p.add_argument('--seconds', type=float, default=60.0)
    p.add_argument('out')
    p = sub.add_parser('noise')
    p.add_argument('panel')
    p.add_argument('--invariant', action='append', required=True)
    p.add_argument('--ladder', action='append', required=True)
    p.add_argument('renders', help="the run's nas-panel/<name> directory")
    p.add_argument('out')
    p = sub.add_parser('digests')
    p.add_argument('panel')
    p.add_argument('renders', help="the run's nas-panel/<name> directory")
    p.add_argument('out')
    p = sub.add_parser('mixes')
    p.add_argument('--invariant', required=True, help='REPORT,CHAINS of a run under the union')
    p.add_argument('--ladder', required=True)
    p.add_argument('--prefix', required=True, help="the renders' directory, as composed.py mixes takes it")
    p.add_argument('out')
    args = parser.parse_args(argv)
    if args.command == 'mixes':
        cmd_mixes(args)
        return
    if args.command in ('digests', 'windows', 'noise'):
        {'digests': cmd_digests, 'windows': cmd_windows, 'noise': cmd_noise}[args.command](args)
        return
    if bool(args.trial_verdicts) != bool(args.trial_same_titles):
        sys.exit('--trial-verdicts and --trial-same-titles go together')
    cmd_score(args)


if __name__ == '__main__':
    main()
