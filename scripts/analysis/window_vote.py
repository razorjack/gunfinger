#!/usr/bin/env python3
"""Session 148: windows of 10 s starting every 5 s, counted on one search,
as the product's option (`identify --overlapping-windows`, ADR 0028;
docs/brief-148.md; experiments 0900-0909).

Systems, all read from one report searched with the harness's
`--overlapping-windows` (the product's rule, `OVERLAPPING_RULE`):

- `P`: the product's option. A detection is confident at 200 distinct hits
  in 3 counted windows or more of both grids (`overlapping` in the
  report); its strength is those hits when the windows are 3 or more,
  else 0. The report's `confident` must agree on every detection.
- `L`: today's rule on the same search: the first grid's `hits` in 3
  `windows` or more, at 240.

Beside them, from session 137's saved evidence of the same panel
(`window_rules.py`): `V3` replayed at 200 and `L+S` (the second grid's
search, the product's `--shifted-windows`) at 240.

Commands:

    window_vote.py select --seed S --random N OUT_DIR CHUNK...
        CHUNK is PANEL,LADDER_REPORT,LADDER_GRID_LINES of session 135
    window_vote.py plays --panel P --report R --replay-report R137
        --evidence E137 OUT
    window_vote.py strangers --plays PLAYS_OUT --selection SEL OUT
        CHUNK... (CHUNK is PANEL,REPORT of this session's runs)
    window_vote.py strangers-replay OUT CHUNK...
        CHUNK is PANEL,REPORT,EVIDENCE of session 137's search of session
        135's control chunks (secondary, no bar)
    window_vote.py shared --rule R --run-rule R CLUSTERS RUN_CLUSTERS PANEL OUT RUN...
        RUN is INDEX=REPORT:BASE_REPORT (this session's report searched
        with `--only-index INDEX`, and session 142's report of the same
        queries without the option)

`select` draws the strangers' queries (registered in 0900): every query of
session 135's panel (control and blend) on which a file of group (c),
(d1) or (d2) holds 150 hits or more, in any number of windows, in the
first grid's search or the second grid's (the 5 s lead), and a random N of
the other queries (`random.Random(S)`, drawn from the sorted list of their
labels). It writes one panel file per condition with those excerpts,
renumbered, the same left-out files, and `selection.json`.

Standard library only.
"""

import argparse
import hashlib
import json
import os
import random
import sys
from collections import Counter, defaultdict

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import equal_cost as ec  # noqa: E402
import nas_panel as npl  # noqa: E402
import query_ledger as ql  # noqa: E402

RULE_HITS = 200
RULE_WINDOWS = 3
LADDER_HITS = 240
SELECT_HITS = 150
GROUPS = ('c', 'd1', 'd2')
OVERLAPPING_RULE_TEXT = ('confident: 200 distinct hits in 3 windows of 10 s starting every 5 s; '
                         'possible: 60 hits')
CONFIGURATION = 'overlapping-windows'
VERDICTS = os.path.join(ql.ROOT, 'docs', 'pair-verdicts.txt')
SAME_TITLES = os.path.join(ql.ROOT, 'docs', 'same-titles.txt')


def check_snapshot():
    """The frozen snapshot only: verdicts, same titles and NAS clusters."""
    for path in (VERDICTS, SAME_TITLES):
        if sha256(path) not in ec.SNAPSHOT.values():
            sys.exit(f'{path} is not the frozen snapshot')
    clusters, digest = ec.NAS_CLUSTERS
    if sha256(os.path.join(ql.ROOT, clusters)) != digest:
        sys.exit(f'{clusters} is not the frozen snapshot')


def sha256(path):
    with open(path, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()


def dump(path, out):
    with open(path, 'w') as f:
        json.dump(out, f, indent=1, sort_keys=True, default=str)
        f.write('\n')


# Detections with fewer first-pass hits are not measured again
# (`refine::MIN_HITS_TO_REFINE`), so they carry no overlapping windows.
MIN_HITS_TO_REFINE = 10
# Session 137's evidence keeps the hits of candidates with this many collected hits or more.
EVIDENCE_FLOOR = 40


def overlapping_of(d):
    """A detection's overlapping windows; those of a detection the second
    pass leaves as it is are none (0 windows, 0 hits)."""
    o = d.get('overlapping')
    if o is None:
        if d['hits'] >= MIN_HITS_TO_REFINE:
            sys.exit(f'{d["asset"]}: a measured detection without its overlapping windows')
        return {'windows': 0, 'hits': 0}
    return o


RULES = ('today', 'overlapping-200', 'overlapping-242', 'shifted-240', 'two-windows-240')


def confident_under(d, rule):
    """Whether detection `d` passes `rule` (`WindowRule::name`, or `today`
    for 240 hits in 3 first-grid windows), from the counts the report
    records (`confidence.rs`'s `Overlapping::level`)."""
    w, h = d['windows'], d['hits']
    o = overlapping_of(d)
    if (o['windows'] or o['hits']) and not {'shifted_windows', 'shifted_hits'} <= set(o):
        sys.exit(f'{d["asset"]}: no second-grid counts in this report')
    if rule == 'today':
        return h >= LADDER_HITS and w >= RULE_WINDOWS
    today = h >= LADDER_HITS and w >= RULE_WINDOWS
    if rule.startswith('overlapping-'):
        return today or (o['windows'] >= RULE_WINDOWS and o['hits'] >= int(rule.split('-')[1]))
    if rule == 'shifted-240':
        return (h >= LADDER_HITS and w >= RULE_WINDOWS) or \
            (o.get('shifted_windows', 0) >= RULE_WINDOWS and o.get('shifted_hits', 0) >= LADDER_HITS)
    if rule == 'two-windows-240':
        return h >= LADDER_HITS and w >= 2
    sys.exit(f'unknown rule {rule}')


def p_strength(d):
    """The product's strength of one detection: its overlapping windows'
    distinct hits when they number 3 windows or more, else 0."""
    o = overlapping_of(d)
    return o['hits'] if o['windows'] >= RULE_WINDOWS else 0


def l_strength(d):
    return d['hits'] if d['windows'] >= RULE_WINDOWS else 0


def check_detection(d, what):
    """The report's level is the product's rule, and today's rule implies
    it (`OVERLAPPING_RULE`'s doc)."""
    p = p_strength(d)
    if d['confident'] != (p >= RULE_HITS):
        sys.exit(f'{what}: {d["asset"]} confident {d["confident"]} at {p} overlapping hits')
    if l_strength(d) >= LADDER_HITS and p < RULE_HITS:
        sys.exit(f'{what}: {d["asset"]} passes 240 in 3 windows and not the overlapping rule')
    o = d.get('overlapping')
    if o is not None and (o['windows'] < d['windows'] or o['hits'] < d['hits']):
        sys.exit(f'{what}: {d["asset"]} counts fewer overlapping windows or hits than the first grid')


RUN_RULE_TEXTS = {
    'overlapping-200': OVERLAPPING_RULE_TEXT,
    'overlapping-242': OVERLAPPING_RULE_TEXT.replace('200 distinct', '242 distinct').replace(
        'every 5 s;', 'every 5 s, or 240 hits in 3 windows;'),
    'shifted-240': 'confident: 240 hits in 3 windows starting at 0 s or at 5 s; possible: 60 hits',
    'two-windows-240': 'confident: 240 hits in 2 windows; possible: 60 hits'}


def check_panel_report(report, panel, digest, run_rule=None):
    if report.get('panel_sha256') != digest or report['panel'] != panel['name']:
        sys.exit('the report is not of this panel file')
    expected = [(e['number'], e['arm'], e['asset'], c, v) for e in panel['excerpts']
                for c in panel['conditions'] for v in panel['speeds_percent']]
    found = [(q['number'], q['arm'], q['asset'], q['condition'], q['speed_percent'])
             for q in report['queries']]
    if found != expected:
        sys.exit(f'the report does not hold the panel\'s {len(expected)} queries in order')
    configuration, text = (CONFIGURATION, OVERLAPPING_RULE_TEXT) if run_rule is None else \
        (run_rule, RUN_RULE_TEXTS[run_rule])
    if (report['engine'] != 'ladder' or report['configuration'] != configuration
            or report.get('rungs') or report['rule'] != text):
        sys.exit(f'the report is not the ladder\'s default matcher with {configuration}')


def query_key(q):
    return (q['number'], q['condition'], q['speed_percent'])


# --- select ----------------------------------------------------------------------

def stranger_rows(chunks, ctx):
    """Per query of session 135's chunks: the strongest raw hits of a file
    of each group (c), (d1), (d2) over both grids."""
    import stranger_tail as st
    import breaks as bk
    import short_plays as sp
    panels = [ql.read_json(c[0]) for c in chunks]
    st.check_chunks(panels)
    for c, p in zip(chunks, panels):
        if st.REGISTERED.get(p['name']) != sha256(c[0]):
            sys.exit(f'{p["name"]}: not session 135\'s registered panel file')
    forbidden = {ql.cluster_of(ctx.of, p) for p in panels[0]['excluded']}
    for p in panels:
        for e in p['excerpts']:
            forbidden.add(e['cluster'])
            if 'partner' in e:
                forbidden.add(e['partner']['cluster'])
    rows = []
    for (panel_path, report_path, lines_path), panel in zip(chunks, panels):
        report = ql.read_json(report_path)
        sp.check_queries(report, panel, sha256(panel_path), 'ladder')
        sp.check_ladder(report)
        lines = sp.by_label(bk.read_lines(lines_path), 'ladder grid')
        blend = panel['conditions'] == [st.BLEND]
        for q in report['queries']:
            line = lines[q['render']]
            if [(d['asset'], d['hits'], d['windows']) for d in line['first']] != \
                    [(d['asset'], d['hits'], d['windows']) for d in q['detections']]:
                sys.exit(f'{q["render"]}: the grid line does not hold the report\'s detections')
            e = panel['excerpts'][q['number']]
            best = {g: 0 for g in GROUPS}
            for d in line['first'] + line['second']:
                if ql.cluster_of(ctx.of, d['asset']) in forbidden:
                    sys.exit(f'{q["render"]}: {d["asset"]} is left out of the index')
                group, _ = st.classify(d, e, blend, ctx)
                if group in GROUPS:
                    best[group] = max(best[group], d['hits'])
            rows.append(dict(panel=panel['name'], number=q['number'], condition=q['condition'],
                             label=f'{panel["name"]}#{q["number"]}', excerpt=e, best=best))
    return panels, rows


def chosen(rows, seed, n):
    over = sorted(r['label'] for r in rows if max(r['best'].values()) >= SELECT_HITS)
    rest = sorted(r['label'] for r in rows if max(r['best'].values()) < SELECT_HITS)
    drawn = sorted(random.Random(seed).sample(rest, min(n, len(rest))))
    return over, drawn


def cmd_select(args):
    import stranger_tail as st
    check_snapshot()
    ctx = st.Context(VERDICTS, SAME_TITLES)
    chunks = [c.split(',') for c in args.chunk]
    if any(len(c) != 3 for c in chunks):
        sys.exit('a chunk is PANEL,LADDER_REPORT,LADDER_GRID_LINES')
    panels, rows = stranger_rows(chunks, ctx)
    over, drawn = chosen(rows, args.seed, args.random)
    keep = set(over) | set(drawn)
    by_label = {r['label']: r for r in rows}
    os.makedirs(args.out_dir, exist_ok=True)
    written = {}
    for cond, suffix in ((st.CONTROL, 'control'), (st.BLEND, 'blend')):
        excerpts = [by_label[k]['excerpt'] for k in sorted(keep) if by_label[k]['condition'] == cond]
        if not excerpts:
            continue
        name = f's148-strangers-seed-{args.seed}-{suffix}'
        panel = {'name': name, 'seed': panels[0]['seed'],
                 'drawn_by': 'scripts/analysis/window_vote.py select',
                 'sizes': {'present': 0, 'absent': len(excerpts), 'relatives': 0},
                 'conditions': [cond], 'speeds_percent': [0.0],
                 'excluded': panels[0]['excluded'],
                 'excerpts': [dict(e, number=i) for i, e in enumerate(excerpts)],
                 'design': panels[0].get('design'),
                 'exposed_from': panels[0].get('exposed_from'),
                 'from_queries': sorted(k for k in keep if by_label[k]['condition'] == cond)}
        path = os.path.join(args.out_dir, name + '.json')
        dump(path, panel)
        written[name] = sha256(path)
    out = {'seed': args.seed, 'random': args.random, 'threshold': SELECT_HITS,
           'queries': len(rows), 'over': over, 'drawn': drawn,
           'over_by_condition': dict(Counter(by_label[k]['condition'] for k in over)),
           'chunks': [[os.path.basename(p) for p in c] for c in chunks],
           'chunk_sha256': {os.path.basename(c[0]): sha256(c[0]) for c in chunks},
           'panels': written}
    dump(os.path.join(args.out_dir, 'selection.json'), out)
    print(f'{len(rows)} queries; {len(over)} at {SELECT_HITS} hits or more '
          f'({out["over_by_condition"]}), {len(drawn)} drawn; panels {written}')


# --- plays -------------------------------------------------------------------------

def cmd_plays(args):
    import window_rules as wr
    panel = ql.read_json(args.panel)
    digest = sha256(args.panel)
    report = ql.read_json(args.report)
    check_panel_report(report, panel, digest)
    replay_args = argparse.Namespace(panel=args.panel, report=args.replay_report, evidence=args.evidence,
                                     verdicts=VERDICTS, same_titles=SAME_TITLES)
    check_snapshot()
    _, _, rows = wr.panel_rows(replay_args)
    replay = {(r['number'], r['condition']): r for r in rows}
    of, _ = ql.load_clusters([os.path.join(ql.ROOT, p) for p in ql.CLUSTER_FILES])
    titles = npl.cluster_links(npl.same_title_pairs(SAME_TITLES), of)
    documented = npl.cluster_links([(a, b) for label, a, b, _ in ql.verdict_lines(VERDICTS)
                                    if label == 'different'], of)
    out_rows = []
    same_first = 0
    for q in report['queries']:
        r = replay[(q['number'], q['condition'])]
        e = panel['excerpts'][q['number']]
        blend = r['condition'] != 'control'
        for d in q['detections']:
            check_detection(d, q['render'])
        first = [(d['asset'], d['hits'], d['windows'], d['speed_percent']) for d in q['detections']]
        files = {}
        for d in q['detections']:
            group, _ = npl.group_of(d['asset'], e, blend, of, titles, documented)
            f = files.setdefault(d['asset'], {'group': group, 'P': 0, 'L': 0})
            f['P'] = max(f['P'], p_strength(d))
            f['L'] = max(f['L'], l_strength(d))
        out_rows.append(dict(number=q['number'], condition=q['condition'], arm=r['arm'],
                             cluster=r['cluster'], seconds=r['seconds'], edge=r['edge'],
                             onset=r['onset'], files=files, replay=r, first=first,
                             detections=q['detections']))
    # The first grid's search must be 137's, detection by detection.
    replay_report = ql.read_json(args.replay_report)
    by_key = {query_key(q): q for q in replay_report['queries']}
    differ = []
    for q, row in zip(report['queries'], out_rows):
        old = [(d['asset'], d['hits'], d['windows'], d['speed_percent'])
               for d in by_key[query_key(q)]['detections']]
        if old == row['first']:
            same_first += 1
        else:
            differ.append(q['render'])
    out = plays_summary(out_rows)
    out['first_grid_same_as_137'] = same_first
    out['first_grid_differs'] = differ
    out['queries'] = len(out_rows)
    out['panel'] = panel['name']
    out['panel_sha256'] = digest
    out['report_sha256'] = sha256(args.report)
    out['verdicts_sha256'] = sha256(VERDICTS)
    out['same_titles_sha256'] = sha256(SAME_TITLES)
    dump(args.out, out)
    print(json.dumps({k: out[k] for k in ('found', 'differences_count', 'absent', 'first_grid_same_as_137')},
                     default=str))


def right(files, system, h):
    return any(v['group'] in ('a', 'b') and v[system] >= h for v in files.values())


def replay_right(row, rule, h):
    return any(v['group'] in ('a', 'b') and v[rule] >= h for v in row['replay']['files'].values())


def is_play(row):
    return row['arm'] == 'present' and row['condition'] != 'control'


def plays_summary(rows):
    plays = [r for r in rows if is_play(r)]
    systems = {
        'P@200': lambda r: right(r['files'], 'P', RULE_HITS),
        'L@240': lambda r: right(r['files'], 'L', LADDER_HITS),
        'V3@200 replay': lambda r: replay_right(r, 'V3', RULE_HITS),
        'L+S@240': lambda r: replay_right(r, 'L+S', LADDER_HITS),
        'L@240 replay report': lambda r: replay_right(r, 'L', LADDER_HITS),
    }
    found = {}
    for name, f in systems.items():
        cell = Counter()
        for r in plays:
            cell[f'{r["seconds"]:g} {r["edge"]}'] += f(r)
        cell['all'] = sum(f(r) for r in plays)
        found[name] = dict(cell)
    differences = []
    for r in plays:
        p, v = systems['P@200'](r), systems['V3@200 replay'](r)
        if p != v:
            right_files = [a for a, x in r['files'].items() if x['group'] in ('a', 'b')]
            differences.append(dict(
                play=f'{r["number"]} {r["condition"]}', cluster=r['cluster'], product=p, replay=v,
                product_detections=[dict(asset=d['asset'], hits=d['hits'], windows=d['windows'],
                                         overlapping=d.get('overlapping'))
                                    for d in r['detections'] if d['asset'] in right_files],
                replay_v3={a: x['V3'] for a, x in r['replay']['files'].items() if x['group'] in ('a', 'b')},
                replay_right_candidates=len(r['replay']['right_first'])))
    paired = {}
    for other in ('V3@200 replay', 'L+S@240', 'L@240'):
        only_p = [r for r in plays if systems['P@200'](r) and not systems[other](r)]
        only_o = [r for r in plays if systems[other](r) and not systems['P@200'](r)]
        paired[other] = {'only_product': len(only_p), 'only_other': len(only_o),
                         'only_product_recordings': len({r['cluster'] for r in only_p}),
                         'only_other_recordings': len({r['cluster'] for r in only_o})}
    errors = {}
    strongest = {}
    for arm in ('present', 'absent', 'relatives'):
        for system, h in (('P', RULE_HITS), ('L', LADDER_HITS)):
            pairs, queries = set(), set()
            best = (0, None)
            for r in rows:
                if r['arm'] != arm:
                    continue
                for a, v in r['files'].items():
                    if v['group'] in ('c', 'd'):
                        if v[system] >= h:
                            pairs.add((r['cluster'], a))
                            queries.add((r['number'], r['condition'], a, v['group']))
                        if v[system] > best[0]:
                            best = (v[system], (r['number'], r['condition'], a))
            errors[f'{arm} {system}@{h}'] = {'recording_file': sorted(pairs),
                                             'query_file': sorted(queries)}
            strongest[f'{arm} {system}'] = {'strength': best[0], 'where': best[1], 'margin': h - best[0]}
    right_strengths = {f'{r["number"]} {r["condition"]}': [v['P'] for v in r['files'].values()
                                                            if v['group'] in ('a', 'b')]
                       for r in plays}
    return {'plays': len(plays), 'recordings': len({r['cluster'] for r in plays}), 'found': found,
            'right_strengths': right_strengths,
            'paired': paired, 'differences': differences, 'differences_count': len(differences),
            'errors': errors, 'absent': strongest}


# --- strangers ---------------------------------------------------------------------

def cmd_strangers(args):
    import stranger_tail as st
    check_snapshot()
    ctx = st.Context(VERDICTS, SAME_TITLES)
    selection = ql.read_json(args.selection)
    chunks = [c.split(',') for c in args.chunk]
    rows = []
    for panel_path, report_path in chunks:
        panel = ql.read_json(panel_path)
        if selection['panels'].get(panel['name']) != sha256(panel_path):
            sys.exit(f'{panel["name"]}: not a panel of the selection')
        report = ql.read_json(report_path)
        check_panel_report(report, panel, sha256(panel_path))
        blend = panel['conditions'] == [st.BLEND]
        forbidden = {ql.cluster_of(ctx.of, p) for p in panel['excluded']}
        for q, label in zip(report['queries'], panel['from_queries']):
            e = panel['excerpts'][q['number']]
            files = {}
            for d in q['detections']:
                check_detection(d, q['render'])
                if ql.cluster_of(ctx.of, d['asset']) in forbidden:
                    sys.exit(f'{q["render"]}: {d["asset"]} is left out of the index')
                group, link = st.classify(d, e, blend, ctx)
                f = files.setdefault(d['asset'], {'group': group, 'link': link, 'P': 0, 'L': 0,
                                                  'hits': 0, 'windows': 0, 'overlapping': None})
                if p_strength(d) > f['P'] or (f['overlapping'] is None and d.get('overlapping')):
                    f.update(hits=d['hits'], windows=d['windows'], overlapping=d.get('overlapping'))
                f['P'] = max(f['P'], p_strength(d))
                f['L'] = max(f['L'], l_strength(d))
            rows.append(dict(label=label, condition=q['condition'], cluster=e['cluster'],
                             asset=e['asset'], selected=label in selection['over'], files=files))
    labels = [r['label'] for r in rows]
    if sorted(labels) != sorted(selection['over'] + selection['drawn']) or len(set(labels)) != len(labels):
        sys.exit('the reports do not hold the selection\'s queries once each')
    newly = []
    for r in rows:
        for a, v in r['files'].items():
            if v['group'] in GROUPS and v['P'] >= RULE_HITS and v['L'] < LADDER_HITS:
                newly.append(dict(query=r['label'], cluster=r['cluster'], file=a, **v))
    strongest = {}
    for cond in ('control', 'beatmatched-0db'):
        for g in GROUPS:
            best = None
            for r in rows:
                if r['condition'] != cond:
                    continue
                for a, v in r['files'].items():
                    if v['group'] == g and (best is None or v['P'] > best['P']):
                        best = dict(query=r['label'], file=a, P=v['P'], L=v['L'], hits=v['hits'],
                                    windows=v['windows'], overlapping=v['overlapping'])
            if best:
                best['margin_under_200'] = RULE_HITS - best['P']
            strongest[f'{cond} {g}'] = best
    out = {'queries': len(rows), 'selected_over_150': sum(r['selected'] for r in rows),
           'drawn': sum(not r['selected'] for r in rows),
           'recordings': len({r['cluster'] for r in rows}),
           'newly_named': newly, 'bar_met': not newly, 'strongest': strongest,
           'verdicts_sha256': sha256(VERDICTS), 'same_titles_sha256': sha256(SAME_TITLES)}
    if newly:
        # The threshold at which the option names none of them, and what it
        # finds on 0712's plays (the plays run's per-play strengths).
        h = max(v['P'] for v in newly) + 1
        out['threshold_naming_none'] = h
        if os.path.exists(args.plays):
            out['plays_at_that_threshold'] = plays_found_at(ql.read_json(args.plays), h)
        else:
            out['plays_at_that_threshold'] = None
    dump(args.out, out)
    print(json.dumps({k: out[k] for k in out if k not in ('strongest',)}, default=str)[:3000])
    for k, v in strongest.items():
        print(k, v)


def plays_found_at(plays_out, h):
    """Plays of the plays run found by the product's count at `h`: read
    from its saved right-file strengths."""
    return sum(max(v or [0]) >= h for v in plays_out['right_strengths'].values())


def cmd_strangers_replay(args):
    """Secondary reading (no bar): V3 at 200 replayed by `window_rules.py`
    from session 137's evidence of session 135's control chunks, every
    query, beside today's rule (`L`, the first grid's search) on the same
    evidence. Not the product's count: clamped detections have no replay
    (brief 148, step 1)."""
    import stranger_tail as st
    import window_rules as wr
    check_snapshot()
    ctx = st.Context(VERDICTS, SAME_TITLES)
    rows = []
    for spec in args.chunk:
        panel_path, report_path, evidence_path = spec.split(',')
        panel = ql.read_json(panel_path)
        if st.REGISTERED.get(panel['name']) != sha256(panel_path) or panel['conditions'] != [st.CONTROL]:
            sys.exit(f'{panel["name"]}: not a registered control chunk of session 135')
        report = ql.read_json(report_path)
        evidence = wr.read_evidence(evidence_path)
        forbidden = {ql.cluster_of(ctx.of, p) for p in panel['excluded']}
        for q in report['queries']:
            r = evidence.get(q['render'])
            if r is None:
                sys.exit(f'{q["render"]}: no evidence line')
            if [(d['asset'], d['hits'], d['windows']) for d in r['first']] != \
                    [(d['asset'], d['hits'], d['windows']) for d in q['detections']]:
                sys.exit(f'{q["render"]}: the evidence is not the report\'s search')
            e = panel['excerpts'][q['number']]
            strengths, _ = wr.file_strengths(r)
            clamped = sum(bool(d.get('clamped')) for d in r['first'])
            files = {}
            for a, v in strengths.items():
                if ql.cluster_of(ctx.of, a) in forbidden:
                    sys.exit(f'{q["render"]}: {a} is left out of the index')
                group, link = st.classify({'asset': a}, e, False, ctx)
                files[a] = dict({k: v[k] for k in ('L', 'L+S', 'L2r', 'W2', 'V3')}, group=group, link=link)
            rows.append(dict(label=f'{panel["name"]}#{q["number"]}', cluster=e['cluster'],
                             files=files, clamped=clamped))
    systems = [('L+S', LADDER_HITS), ('L2r', LADDER_HITS), ('W2', LADDER_HITS), ('V3', RULE_HITS), ('V3', 242)]
    newly = {f'{x}@{h}': [dict(query=r['label'], cluster=r['cluster'], file=a, **v) for r in rows
                          for a, v in r['files'].items()
                          if v['group'] in GROUPS and v[x] >= h and v['L'] < LADDER_HITS]
             for x, h in systems}
    newly_d2 = {k: [n for n in v if n['group'] == 'd2'] for k, v in newly.items()}
    strongest = {}
    for x, h in [('L', LADDER_HITS)] + systems:
        for g in GROUPS:
            best = max(((v[x], r['label'], a) for r in rows for a, v in r['files'].items()
                        if v['group'] == g), default=None)
            strongest[f'{x}@{h} {g}'] = None if best is None else {
                'strength': best[0], 'query': best[1], 'file': best[2], 'margin': h - best[0]}
    out = {'queries': len(rows), 'recordings': len({r['cluster'] for r in rows}),
           'detections_clamped': sum(r['clamped'] for r in rows),
           'newly_named': newly['V3@200'], 'newly_named_by_rule': newly,
           'newly_named_recordings_by_rule': {k: len({n['cluster'] for n in v}) for k, v in newly.items()},
           'newly_named_d2_recordings_by_rule': {k: len({n['cluster'] for n in v}) for k, v in newly_d2.items()},
           'strongest': strongest, 'chunks': list(args.chunk)}
    dump(args.out, out)
    print(json.dumps({k: out[k] for k in ('queries', 'detections_clamped', 'newly_named_recordings_by_rule',
                                          'newly_named_d2_recordings_by_rule')}))
    for k, v in strongest.items():
        print(k, v and (v['strength'], v['margin'], v['file'].split('/')[-1]))


def cmd_replay_at(args):
    """V3 replayed by `window_rules.py` at other thresholds, beside L, L+S,
    L2r and W2 at 240, on a NAS panel searched with session 137's evidence
    (no bar): plays found (present arm, 25 s or shorter, and by length),
    the absent arm's (c) and (d) files, and with `--cost` the shared
    panels' related versions named (0790's cost)."""
    import window_rules as wr
    check_snapshot()
    replay_args = argparse.Namespace(panel=args.panel, report=args.report, evidence=args.evidence,
                                     verdicts=VERDICTS, same_titles=SAME_TITLES)
    panel, digest, rows = wr.panel_rows(replay_args)
    systems = [('L', LADDER_HITS), ('L+S', LADDER_HITS), ('L2r', LADDER_HITS), ('W2', LADDER_HITS)] + \
        [('V3', h) for h in args.thresholds]
    plays = wr.plays(rows, wr.BRIEF_LONGEST)
    out = {'panel': panel['name'], 'panel_sha256': digest, 'plays_25s_or_shorter': len(plays),
           'recordings': len({r['cluster'] for r in plays}),
           'found_25s_or_shorter': {f'{r}@{h}': sum(wr.right(x, r, h) for x in plays) for r, h in systems},
           'found': wr.found_table(rows, systems),
           'errors': {f'{r}@{h}': wr.errors(rows, r, h) for r, h in systems}}
    out['paired_with_L+S'] = {f'{r}@{h}': wr.paired(rows, (r, h), ('L+S', LADDER_HITS), wr.BRIEF_LONGEST)
                              for r, h in systems[2:]}
    if args.cost:
        qs = wr.shared_queries()
        out['cost_related_queries'] = {f'{r}@{h}': wr.cost_of(qs, r, h) for r, h in systems}
        out['cost_other_queries'] = {f'{r}@{h}': wr.cost_of(qs, r, h, role='other') for r, h in systems}
    dump(args.out, out)
    print(json.dumps({k: out[k] for k in ('plays_25s_or_shorter', 'found_25s_or_shorter')}))
    for k, e in out['errors'].items():
        print(k, {a: e[a]['recording_file'] for a in e})
    if args.cost:
        print('cost', out['cost_related_queries'], out['cost_other_queries'])


def cmd_passage(args):
    """0882's two plays (session 147's evidence, `figure-data grid`): at
    each phase, whether each rule names the played file and the related
    file, replayed by `window_rules.py` (no bar)."""
    import window_rules as wr
    systems = [('L', LADDER_HITS), ('L+S', LADDER_HITS), ('L2r', LADDER_HITS), ('W2', LADDER_HITS),
               ('V3', RULE_HITS), ('V3', 242)]
    out = {}
    for line in open(args.evidence):
        r = json.loads(line)
        name = r['label'].split(' ')[0]
        strengths, _ = wr.file_strengths(r)
        cell = out.setdefault(name, {'phases': 0, 'files': {}})
        cell['phases'] += 1
        for a, v in strengths.items():
            f = cell['files'].setdefault(a, {f'{x}@{h}': 0 for x, h in systems})
            for x, h in systems:
                f[f'{x}@{h}'] += v[x] >= h
    dump(args.out, out)
    for name, cell in out.items():
        print(name, cell['phases'], 'phases')
        for a, f in cell['files'].items():
            if any(f.values()):
                print('  ', a, f)


def product_strengths(d):
    """One detection's strength under each one-search rule, from the counts
    the product's report records (any `--window-rule` run records all)."""
    o = overlapping_of(d)
    if (o['windows'] or o['hits']) and not {'shifted_windows', 'shifted_hits'} <= set(o):
        sys.exit(f'{d["asset"]}: no second-grid counts in this report')
    shifted = o.get('shifted_hits', 0) if o.get('shifted_windows', 0) >= RULE_WINDOWS else 0
    return {'L': l_strength(d), 'L2r': max(l_strength(d), shifted),
            'W2': d['hits'] if d['windows'] >= 2 else 0, 'V3': p_strength(d)}


def cmd_product_check(args):
    """Amendment 0904, part B: the product's counts on the strangers'
    control queries (searched again with `--window-rule`) against the replay
    of session 137's evidence of the same excerpts, file by file, for L,
    L2r, W2 and V3; and each rule's confident files at its threshold. Session
    137's evidence keeps no hits of a candidate under `EVIDENCE_FLOOR`
    collected hits, so strengths are compared from that floor up; a
    difference on a file whose detection 137 clamped is listed and exempt."""
    import stranger_tail as st
    import window_rules as wr
    check_snapshot()
    selection = ql.read_json(args.selection)
    replay = {}
    for spec in args.evidence:
        panel_path, report_path, evidence_path = spec.split(',')
        panel = ql.read_json(panel_path)
        if st.REGISTERED.get(panel['name']) != sha256(panel_path) or panel['conditions'] != [st.CONTROL]:
            sys.exit(f'{panel["name"]}: not a registered control chunk of session 135')
        evidence = wr.read_evidence(evidence_path)
        for q in ql.read_json(report_path)['queries']:
            r = evidence.get(q['render'])
            if r is None or [(d['asset'], d['hits'], d['windows']) for d in r['first']] != \
                    [(d['asset'], d['hits'], d['windows']) for d in q['detections']]:
                sys.exit(f'{q["render"]}: the evidence is not the report\'s search')
            label = f'{panel["name"]}#{q["number"]}'
            if label in replay:
                sys.exit(f'{label}: twice in the evidence')
            replay[label] = r
    rules = ('L', 'L2r', 'W2', 'V3')
    levels = {'L@240': lambda v: v['L'] >= 240, 'L2r@240': lambda v: v['L2r'] >= 240,
              'W2@240': lambda v: v['W2'] >= 240, 'V3@200': lambda v: v['V3'] >= 200,
              'V3@242': lambda v: v['V3'] >= 242 or v['L'] >= 240}
    seen, compared, differing_queries, below_floor = [], 0, 0, 0
    differences = []
    named = {k: [0, 0, 0] for k in levels}
    zero = {k: 0 for k in rules}
    for spec in args.chunk:
        panel_path, report_path = spec.split(',')
        panel = ql.read_json(panel_path)
        if selection['panels'].get(panel['name']) != sha256(panel_path):
            sys.exit(f'{panel["name"]}: not a panel of the selection')
        report = ql.read_json(report_path)
        check_panel_report(report, panel, sha256(panel_path), args.run_rule)
        control = panel['conditions'] == [st.CONTROL]
        for q, label in zip(report['queries'], panel['from_queries']):
            seen.append(label)
            for d in q['detections']:
                if confident_under(d, args.run_rule) != d['confident']:
                    sys.exit(f'{q["render"]}: {d["asset"]}: the level is not the run rule\'s')
            if not control:
                continue
            r = replay.get(label)
            if r is None:
                sys.exit(f'{label}: a control query without its replay')
            compared += 1
            if [(d['asset'], d['hits'], d['windows']) for d in r['first']] != \
                    [(d['asset'], d['hits'], d['windows']) for d in q['detections']]:
                differing_queries += 1
            mine = {}
            for d in q['detections']:
                v = product_strengths(d)
                m = mine.setdefault(d['asset'], dict(zero))
                for k in rules:
                    m[k] = max(m[k], v[k])
            theirs, _ = wr.file_strengths(r)
            for a in sorted(set(mine) | set(theirs)):
                x, y = mine.get(a, zero), theirs.get(a, zero)
                clamp = any(d.get('clamped') for d in r['first'] if d['asset'] == a)
                diff = {k: (x[k], y[k]) for k in rules
                        if x[k] != y[k] and max(x[k], y[k]) >= EVIDENCE_FLOOR}
                below_floor += any(x[k] != y[k] and max(x[k], y[k]) < EVIDENCE_FLOOR for k in rules)
                if diff:
                    differences.append(dict(query=label, file=a, clamped=clamp, product_replay=diff))
                for k, passes in levels.items():
                    p, e = passes(x), passes(y)
                    named[k][0] += p
                    named[k][1] += e
                    named[k][2] += p != e and not clamp
    if sorted(seen) != sorted(selection['over'] + selection['drawn']):
        sys.exit('the reports do not hold the selection\'s queries once each')
    unexempt = [d for d in differences if not d['clamped']]
    out = {'queries_compared': compared, 'first_grid_differs': differing_queries,
           'files_differing': len(differences), 'files_differing_unexempt': len(unexempt),
           'files_differing_below_floor': below_floor, 'differences': differences,
           'confident_files': {k: dict(product=v[0], replay=v[1], disagreeing_unexempt=v[2])
                               for k, v in named.items()}}
    out['bar_met'] = not unexempt and not differing_queries and \
        not any(v[2] for v in named.values())
    dump(args.out, out)
    print(json.dumps({k: out[k] for k in out if k != 'differences'}))
    for d in differences[:20]:
        print(d)


def confident_plays(report):
    return [p for p in report['plays'] if p['confidence'] == 'confident']


def cmd_devmix(args):
    """Registered part 4 (0900): `identify` of one mix without and with
    the option. Every confident play without it must be confident with it
    (same file and segments); the plays only the option makes confident are
    listed with their counts."""
    out = {}
    for spec in args.mix:
        name, off_path, on_path = spec.split(',')
        off, on = ql.read_json(off_path), ql.read_json(on_path)
        if 'overlapping' in json.dumps(off) or on['search']['confidence'] not in \
                {t + '; play=max-segment' for t in RUN_RULE_TEXTS.values()}:
            sys.exit(f'{name}: not a report without and one with the option')
        key = (lambda p: (p['asset'], round(p['start_seconds'], 3), round(p['end_seconds'], 3)))
        on_keys = {key(p) for p in confident_plays(on)}
        lost = [key(p) for p in confident_plays(off) if key(p) not in on_keys]
        off_keys = {key(p) for p in confident_plays(off)}
        added = [dict(asset=p['asset'], start=p['start_seconds'], end=p['end_seconds'],
                      speed=p['speed'], windows=p['windows'], hits=p['hits'],
                      segments=[(sg['confidence'], sg['windows'], sg['hits'], sg.get('overlapping'))
                                for sg in p['segments']])
                 for p in confident_plays(on) if key(p) not in off_keys]
        out[name] = {'confident_off': len(off_keys), 'confident_on': len(on_keys), 'lost': lost,
                     'added': added, 'plays_off': len(off['plays']), 'plays_on': len(on['plays']),
                     'gaps_off': len(off.get('gaps') or []), 'gaps_on': len(on.get('gaps') or [])}
    dump(args.out, out)
    for name, v in out.items():
        print(name, {k: v[k] for k in ('confident_off', 'confident_on', 'plays_off', 'plays_on',
                                       'gaps_off', 'gaps_on')}, 'lost', v['lost'])
        for a in v['added']:
            print('  added', a)


# --- shared -------------------------------------------------------------------------

def cmd_shared(args):
    import shifted_safety as ss
    import shared_outcomes as so
    panel = ss.load(args.panel)
    cluster_of = so.clusters_of(args.clusters)
    run_cluster_of = so.clusters_of(args.run_clusters)
    rows = []
    reproduced = 0
    bases = set()
    expected = set()
    for run in args.run:
        index, paths = run.split('=', 1)
        report_path, base_path = paths.split(':', 1)
        report, base = ss.load(report_path), ss.load(base_path)
        roles = ss.Roles(report, panel, cluster_of, run_cluster_of)
        if base_path not in bases:
            bases.add(base_path)
            expected |= {(r['query'], r['index']) for r in base['results']}
        base_results = {r['query']: r for r in base['results'] if r['index'] == index}
        rows_here, same = shared_rows(report, base_results, roles, index, args.run_rule, args.rule)
        rows += rows_here
        reproduced += same
    keys = [(r['query'], r['index']) for r in rows]
    if len(set(keys)) != len(keys):
        sys.exit('a result is in two runs')
    if set(keys) != expected:
        sys.exit(f'the runs hold {len(set(keys))} results, session 142\'s report {len(expected)}')
    if reproduced != len(rows):
        sys.exit(f'the first grid differs from session 142\'s on {len(rows) - reproduced} results')
    cells = Counter((r['scenario'], r['length'], r['index']) for r in rows)
    if set(cells.values()) != {ss.OFFSETS}:
        sys.exit('a passage lacks some of its ten offsets')
    out = ss.count_shared(rows)
    out['first_grid_same_as_142'] = reproduced
    out['runs'] = list(args.run)
    out['rule'] = args.rule
    out['run_rule'] = args.run_rule
    dump(args.out, out)
    lo, v = out['l'], out['ls']
    print(f"{out['results']} results; first grid as 142's on {reproduced}")
    print(f"  wrong result-file pairs: L {lo['wrong_result_file']} {list(lo['wrong_by_offset'].values())}")
    print(f"                           {args.rule} {v['wrong_result_file']} {list(v['wrong_by_offset'].values())}")
    print(f"  added {len(out['added_result_file'])}, dropped {len(out['dropped_result_file'])}; "
          f"passages wrong L {len(lo['passages_wrong'])}, P {len(v['passages_wrong'])}; new {out['new_passages']}")
    print(f"  right of {lo['right_of']}: L {lo['right']}, P {v['right']}")
    print(f"  reading: {out['reading']}")


def shared_rows(report, base_results, roles, index, run_rule, rule):
    """Rows as `shifted_safety.shared_results` makes them, `l` today's rule
    and `ls` `rule`, both from this report's detections; each detection's
    level must be `run_rule`'s, the rule the run searched with."""
    import shifted_safety as ss
    scenarios = {s['name']: s for s in report['scenarios']}
    rows, same = [], 0
    for r in report['results']:
        if r['index'] != index:
            sys.exit(f'{r["query"]} holds index {r["index"]}, not {index}')
        match = ss.NAME.match(r['query'])
        if match is None or r.get('error'):
            sys.exit(f'{r["query"]}: not a rendered silence-led query')
        old = base_results.get(r['query'])
        if old is None:
            sys.exit(f'{r["query"]}: not in the base report')
        fields = ('asset', 'hits', 'windows', 'start_seconds', 'end_seconds', 'speed', 'role')
        if [tuple(d[k] for k in fields) for d in old['detections']] == \
                [tuple(d[k] for k in fields) for d in r['detections']] and \
                all(old[k] == r[k] for k in ('scenario', 'kind', 'seconds', 'start_seconds', 'left_out')):
            same += 1
        scenario = scenarios[r['scenario']]
        judged = []
        for d in r['detections']:
            o = overlapping_of(d)
            if (d['level'] == 'confident') != confident_under(d, run_rule):
                sys.exit(f'{r["query"]}: {d["asset"]} level {d["level"]} is not {run_rule}\'s')
            if confident_under(d, 'today') and not confident_under(d, rule):
                sys.exit(f'{r["query"]}: {d["asset"]} passes today\'s rule and not {rule}')
            role = roles.harness(scenario, d['asset'])
            if role != d['role']:
                sys.exit(f'{r["query"]}: the derived role of {d["asset"]} is not the report\'s')
            judged.append(dict(asset=d['asset'], hits=d['hits'], windows=d['windows'], overlapping=o,
                               l=confident_under(d, 'today'), p=confident_under(d, rule),
                               role=roles.of(r['scenario'], dict(d, role=role))))
        kept = [d for d in judged if d['role'] != 'partner']
        partner = [d for d in judged if d['role'] == 'partner']

        def wrong(key):
            return sorted({d['asset'] for d in kept if d[key] and d['role'] != 'played'})

        def right_of(key):
            return any(d[key] and d['role'] == 'played' for d in kept)
        rows.append(dict(
            query=r['query'], index=index, scenario=r['scenario'], played=scenario['played'],
            offset=int(match['offset']), length=int(match['length']),
            wrong_l=wrong('l'), wrong_ls=wrong('p'), right_l=right_of('l'), right_ls=right_of('p'),
            partner_l=sorted({d['asset'] for d in partner if d['l']}),
            partner_ls=sorted({d['asset'] for d in partner if d['p']}),
            roles={d['asset']: d['role'] for d in kept},
            added=[d for d in kept if d['p'] and not d['l']]))
    return rows, same


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    sub = ap.add_subparsers(dest='cmd', required=True)
    s = sub.add_parser('select')
    s.add_argument('--seed', type=int, required=True)
    s.add_argument('--random', type=int, required=True)
    s.add_argument('out_dir')
    s.add_argument('chunk', nargs='+')
    s = sub.add_parser('plays')
    s.add_argument('--panel', required=True)
    s.add_argument('--report', required=True)
    s.add_argument('--replay-report', required=True)
    s.add_argument('--evidence', required=True)
    s.add_argument('out')
    s = sub.add_parser('strangers')
    s.add_argument('--plays', required=True)
    s.add_argument('--selection', required=True)
    s.add_argument('out')
    s.add_argument('chunk', nargs='+')
    s = sub.add_parser('strangers-replay')
    s.add_argument('out')
    s.add_argument('chunk', nargs='+')
    s = sub.add_parser('replay-at')
    s.add_argument('--panel', required=True)
    s.add_argument('--report', required=True)
    s.add_argument('--evidence', required=True)
    s.add_argument('--thresholds', type=int, nargs='+', required=True)
    s.add_argument('--cost', action='store_true')
    s.add_argument('out')
    s = sub.add_parser('passage')
    s.add_argument('evidence')
    s.add_argument('out')
    s = sub.add_parser('product-check')
    s.add_argument('--selection', required=True)
    s.add_argument('--evidence', nargs='+', required=True, help='PANEL,REPORT,EVIDENCE of 137')
    s.add_argument('--run-rule', choices=RULES[1:], required=True)
    s.add_argument('out')
    s.add_argument('chunk', nargs='+', help='PANEL,REPORT of the product run')
    s = sub.add_parser('devmix')
    s.add_argument('out')
    s.add_argument('mix', nargs='+', help='NAME,OFF_REPORT,ON_REPORT')
    s = sub.add_parser('shared')
    s.add_argument('--rule', choices=RULES[1:], required=True)
    s.add_argument('--run-rule', choices=RULES[1:], required=True)
    s.add_argument('clusters')
    s.add_argument('run_clusters')
    s.add_argument('panel')
    s.add_argument('out')
    s.add_argument('run', nargs='+')
    args = ap.parse_args(argv)
    {'select': cmd_select, 'plays': cmd_plays, 'strangers': cmd_strangers,
     'strangers-replay': cmd_strangers_replay, 'devmix': cmd_devmix, 'replay-at': cmd_replay_at,
     'passage': cmd_passage, 'product-check': cmd_product_check,
     'shared': cmd_shared}[args.cmd](args)


if __name__ == '__main__':
    main()
