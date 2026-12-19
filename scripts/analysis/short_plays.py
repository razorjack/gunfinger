#!/usr/bin/env python3
"""Short plays against the 10 s window grid, for both engines (brief 128,
steps 3 and 4).

`grid` reads `grid` reports (the same brief plays of 10-40 s slid across
the grid in 1 s steps, hard cuts, held-out audio around them): the ladder's
report, and the invariant engine's (quota 40) with its chains and its
break lines searched with `--second-grid`. Per length it counts the
queries each system finds: the ladder by its report's level; R (quota 40
under A40 or T3-36) from the chains, a confident detection of the brief
play's cluster overlapping it; R+grid2, R or a detection of the second
grid (windows moved 5 s) that passes the same rule. A brief play at one
length is `found at best` when a system finds it at some offset; the
queries it misses at other offsets are `lost by phase alone`. Every other
confident file is a wrong entry (the context is held out).

`mixes` reads generated mixes (the ladder's report; quota 40's report with
chains and second-grid break lines) and counts plays found by length, the
plays each system alone finds, and the wrong entries, for the same three
systems.

Clusters are the corpus's (`ql.CORPUS_CLUSTERS`); same-title credits are
not given (none of the 262-track library's files is judged to carry
another's title within the grid's draws).

Brief 129 adds a NAS-scale panel of brief plays between recordings the
index leaves out, for both engines, each with and without a second grid:

    short_plays.py draw --seed S --present P --absent A --relatives R --exposed LEDGER OUT
    short_plays.py draw --pilot --seed S ... --exposed PLAIN_LEDGER OUT
    short_plays.py panel --panel P --ladder REPORT --ladder-grid JSONL \
        --report R_REPORT --chains CHAINS --lines BREAK_LINES [--gain-ladder N --gain-r N] OUT

`draw` is `nas_panel.py`'s draw with brief 129's conditions, and each
present excerpt's partner (its surroundings) replaced by an excerpt of
the absent arm. `panel` scores four systems on the same renders: the
ladder (L, its own rule), L+2 (L or a confident detection of the ladder's
second grid, `--ladder-second-grid`), R (quota 40 under A40 or T3-36, from
the chains) and R+2 (R or a second-grid detection passing the same rule,
`--break-lines --second-grid`); the groups are `nas_panel.group_of`'s,
with the surroundings as the partner. The null's strengths on each grid,
B(15) beside L+2 (the ladder's first grid, 240 hits over a query span of
15 s or more, `grid.rs`'s span rule) and brief 129's bars are written
beside.

`dev` reads the three development mixes' scans at NAS scale: the
ladder's, the ladder's after a 5 s lead (`--scan-lead 5`), and R's with
its chains and second-grid break line, and credits each system's entries
to tracklist lines by `cascade.py`'s slots and slack, one test for every
system and grid.
"""

import argparse
import hashlib
import json
import os
import random
import re
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import breaks as bk  # noqa: E402
import cascade as cs  # noqa: E402
import composed as cp  # noqa: E402
import nas_panel as npl  # noqa: E402
import query_ledger as ql  # noqa: E402
import window_rule as wr  # noqa: E402

LEAD_IN = 30.0
GRID_LABEL = re.compile(r'/grid/seed-(\d+)/(\d\d)-(\d\d)s-(\d)\.mp3$')


def overlaps(a, b):
    return min(a[1], b[1]) > max(a[0], b[0])


def r_named(chain_line, break_line, quota):
    """(asset, span, how) of every detection R names: the first grid's
    chains under A40 or T3-36, then the second grid's detections under the
    same rule."""
    out = []
    for d in chain_line['detections']:
        if cp.confident('A40T36', [x[1] for x in d['lines']], quota):
            out.append((d['asset'], (d['start_seconds'], d['end_seconds']), 'R'))
    second = (break_line or {}).get('second_grid')
    if second is None:
        sys.exit(f'{chain_line["label"]}: no second grid in the break line')
    if second['offset_seconds'] != 5.0:
        sys.exit('the second grid is not moved 5 s')
    for d in second['detections']:
        if cp.confident('A40T36', [x[1] for x in d['lines']], quota):
            out.append((d['asset'], (d['start_seconds'], d['end_seconds']), 'grid2'))
    return out


def is_quota_40(report):
    """Whether the report's profile is `query-dense+quota-40`, by its
    design's text."""
    profile = report['invariant']['profile']
    return 'quota=40/s' in profile and 'query-quota=none' in profile


def quota_of(report):
    q = re.search(r'at quota (\d+) ', report['invariant']['rule'])
    if not q:
        sys.exit(f'no quota in {report["invariant"]["rule"]}')
    return int(q.group(1))


def keyed(path, pattern):
    out = {}
    for c in bk.read_lines(path):
        m = pattern(c['label'])
        if m is None:
            sys.exit(f'a line of another render: {c["label"]}')
        if m in out:
            sys.exit(f'two lines for {m}')
        out[m] = c
    return out


def cmd_grid(args):
    of, _ = ql.load_clusters([os.path.join(ql.ROOT, ql.CORPUS_CLUSTERS)])
    rows = []
    for spec in args.run:
        ladder_path, inv_path, chains_path, lines_path = spec.split(',')
        lr, ir = ql.read_json(ladder_path), ql.read_json(inv_path)
        if lr['seed'] != ir['seed'] or lr['briefs'] != ir['briefs']:
            sys.exit(f'{spec}: the two reports are not of the same briefs')
        if lr['ladder'] == 'invariant' or ir['ladder'] != 'invariant':
            sys.exit(f'{spec}: give the ladder\'s report, then the invariant engine\'s')
        if not is_quota_40(ir):
            sys.exit(f'{spec}: the invariant report is not quota 40: {ir["invariant"]["profile"]}')
        quota = quota_of(ir)

        def label(text):
            m = GRID_LABEL.search(text or '')
            return tuple(int(x) for x in m.groups()) if m else None
        chain, lined = keyed(chains_path, label), keyed(lines_path, label)
        iq = {(q['brief'], q['seconds'], q['offset_seconds']): q for q in ir['queries']}
        for q in lr['queries']:
            k = (q['brief'], q['seconds'], q['offset_seconds'])
            if k not in iq:
                sys.exit(f'{spec}: the invariant report lacks {k}')
            brief = lr['briefs'][q['brief']]
            c = ql.cluster_of(of, brief['asset'])
            span = (LEAD_IN + q['offset_seconds'], LEAD_IN + q['offset_seconds'] + q['seconds'])
            lk = (lr['seed'], q['brief'], round(q['seconds']), q['offset_seconds'])
            if lk not in chain or lk not in lined:
                sys.exit(f'{spec}: no chain or break line for {lk}')
            if lined[lk]['quota'] != quota:
                sys.exit(f'{spec}: break lines at another quota than {quota}')
            reported = sorted((d['asset'], d['hits']) for d in iq[k]['matching'])
            traced = sorted((d['asset'], d['hits']) for d in chain[lk]['detections']
                            if ql.cluster_of(of, d['asset']) == c
                            and overlaps((d['start_seconds'], d['end_seconds']), span))
            if not set(reported) <= set(traced):
                sys.exit(f'{spec}: the chain line of {lk} lacks a reported detection of the brief play')
            named = r_named(chain[lk], lined[lk], quota)
            mine = [(a, s, how) for a, s, how in named if ql.cluster_of(of, a) == c and overlaps(s, span)]
            # Every other confident entry is wrong: another file, or the
            # brief play's file outside the play (the context is held out).
            others = [(a, how) for a, s, how in named
                      if not (ql.cluster_of(of, a) == c and overlaps(s, span))]
            rows.append({'seed': lr['seed'], 'brief': q['brief'], 'asset': brief['asset'],
                         'seconds': q['seconds'], 'offset': q['offset_seconds'],
                         'ladder': q['level'] == 'confident', 'ladder wrong': q['wrong_confident'],
                         'R': any(how == 'R' for _, _, how in mine),
                         'R+grid2': bool(mine),
                         'R wrong': sum(1 for _, how in others if how == 'R'),
                         'grid2 wrong': sorted({a for a, how in others if how == 'grid2'})})
    table = {}
    for seconds in sorted({r['seconds'] for r in rows}):
        here = [r for r in rows if r['seconds'] == seconds]
        t = Counter(queries=len(here))
        plays = defaultdict(list)
        for r in here:
            plays[(r['seed'], r['brief'])].append(r)
        t['brief plays'] = len(plays)
        t['recordings'] = len({r['asset'] for r in here})
        for system in ('ladder', 'R', 'R+grid2'):
            t[f'{system} found'] = sum(r[system] for r in here)
            best = [p for p in plays.values() if any(r[system] for r in p)]
            t[f'{system} found at best (plays)'] = len(best)
            t[f'{system} lost by phase alone'] = sum(not r[system] for p in best for r in p)
            t[f'{system} found at every offset (plays)'] = sum(all(r[system] for r in p) for p in plays.values())
        t['only the ladder, against R'] = sum(r['ladder'] and not r['R'] for r in here)
        t['only R, against the ladder'] = sum(r['R'] and not r['ladder'] for r in here)
        t['only the ladder, against R+grid2'] = sum(r['ladder'] and not r['R+grid2'] for r in here)
        t['only R+grid2, against the ladder'] = sum(r['R+grid2'] and not r['ladder'] for r in here)
        t['ladder wrong'] = sum(r['ladder wrong'] for r in here)
        t['R wrong'] = sum(r['R wrong'] for r in here)
        t['grid2 wrong (queries)'] = sum(bool(r['grid2 wrong']) for r in here)
        table[f'{seconds:g} s'] = dict(t)
    by_offset = defaultdict(Counter)
    for r in rows:
        if r['seconds'] in (20.0, 25.0, 30.0):
            o = by_offset[f'{r["seconds"]:g} s, offset {r["offset"]}']
            o['queries'] += 1
            for system in ('ladder', 'R', 'R+grid2'):
                o[system] += r[system]
    out = {'runs': args.run, 'table': table, 'by offset': {k: dict(v) for k, v in by_offset.items()},
           'grid2 wrong': [r for r in rows if r['grid2 wrong']], 'rows': rows}
    dump(args.out, out)
    for k, v in table.items():
        print(k, v)


def cmd_mixes(args):
    of, _ = ql.load_clusters([os.path.join(ql.ROOT, ql.CORPUS_CLUSTERS)])
    lr, ir = ql.read_json(args.ladder), ql.read_json(args.report)
    if [m['mix'] for m in lr['mixes']] != [m['mix'] for m in ir['mixes']]:
        sys.exit('the reports hold other mixes')
    if not is_quota_40(ir):
        sys.exit('the invariant report is not quota 40')
    quota = quota_of(ir)
    lnamed, _ = cp.mix_rows('ladder', lr, None, None, None, False, args.prefix)
    def label(text):
        if not (text or '').startswith(args.prefix):
            sys.exit(f'a line of another render: {text}')
        return cp.mix_label(text)
    chain = keyed(args.chains, label)
    lined = keyed(args.lines, label)
    if any(b['quota'] != quota for b in lined.values()):
        sys.exit(f'break lines at another quota than {quota}')
    counts = defaultdict(Counter)
    only = defaultdict(list)
    wrong = []
    for m in ir['mixes']:
        name = m['mix']['name']
        key = f"seed-{ir['seed']}/{name}"
        named = {'ladder': [(a, s[0], how) for a, s, how in lnamed[name]]}
        traced = [(t['asset'], t['hits'], t['start_seconds'], t['end_seconds']) for t in chain[key]['detections']]
        if traced != [(d['asset'], d['hits'], d['start_seconds'], d['end_seconds']) for d in m['detections']]:
            sys.exit(f'the chain line of {key} does not hold the report\'s detections')
        rn = r_named(chain[key], lined[key], quota)
        named['R'] = [x for x in rn if x[2] == 'R']
        named['R+grid2'] = rn
        plays = [p for p in m['mix']['plays'] if not p.get('held_out')]
        for p in plays:
            c = ql.cluster_of(of, p['asset'])
            span = (p['start_seconds'], p['end_seconds'])
            band = 'under 31 s' if span[1] - span[0] < 31 else '31 s or more'
            found = {s: any(ql.cluster_of(of, a) == c and overlaps(sp, span) for a, sp, _ in named[s])
                     for s in named}
            counts[band]['plays'] += 1
            for s, ok in found.items():
                counts[band][s] += ok
            for a, b in (('ladder', 'R'), ('R', 'ladder'), ('ladder', 'R+grid2'), ('R+grid2', 'ladder'),
                         ('R+grid2', 'R')):
                if found[a] and not found[b]:
                    counts[band][f'only {a}, against {b}'] += 1
                    only[f'{a} against {b}'].append({'mix': name, 'asset': p['asset'],
                                                     'seconds': round(span[1] - span[0], 2)})
        for s, entries in named.items():
            for a, sp, how in entries:
                c = ql.cluster_of(of, a)
                if not any(ql.cluster_of(of, p['asset']) == c and overlaps(sp, (p['start_seconds'], p['end_seconds']))
                           for p in plays):
                    counts['wrong entries'][s] += 1
                    wrong.append({'system': s, 'mix': name, 'asset': a, 'span': sp, 'how': how})
    out = {'ladder': args.ladder, 'report': args.report, 'counts': {k: dict(v) for k, v in counts.items()},
           'only': only, 'wrong': wrong}
    dump(args.out, out)
    for k, v in out['counts'].items():
        print(k, v)
    for k, v in only.items():
        print(k, v)
    for w in wrong:
        print('wrong', w)


# Brief 129: brief plays between recordings the index leaves out.

S129_CONDITIONS = ['control', 'amid15s-cut', 'amid20s-cut', 'amid25s-cut',
                   'amid15s-fade', 'amid20s-fade', 'amid25s-fade']
S129_SPEEDS = [-3.0]
AMID = re.compile(r'^amid(\d+)s-(cut|fade)$')
SYSTEMS = ['L', 'L+2', 'R', 'R+2']
ENGINES = (('L', 'L+2'), ('R', 'R+2'))
LADDER_HITS = 240
B15_SPAN = 15.0
R_QUOTA = 40


def surround(seed, excerpts):
    """Each present excerpt's partner becomes an excerpt of the absent arm,
    in an order of its own seed, so that the plays of the present arm sit
    between recordings the index leaves out; the absent and relatives arms
    keep the draw's partners, of their own arm."""
    absent = [e for e in excerpts if e['arm'] == 'absent']
    order = absent[:]
    random.Random(f'surroundings-{seed}').shuffle(order)
    present = [e for e in excerpts if e['arm'] == 'present']
    for i, e in enumerate(present):
        a = order[i % len(order)]
        e['partner'] = {'asset': a['asset'], 'start_seconds': a['start_seconds'],
                        'cluster': a['cluster'], 'arm': 'absent',
                        'cluster_members': a['cluster_members']}


def with_seen_relatives(args, excerpts, excluded, sizes):
    """The panel's excerpts with a relatives arm of `--seen-relatives N`
    excerpts drawn by `nas_panel.draw`'s pilot rule (exposed clusters only,
    from the plain ledger `--seen-ledger`, seed `--seen-seed`, skipping the
    clusters of `--seen-avoid`'s panels), when the
    session's own ledger leaves too few unexposed clusters with relatives.
    Renumbered after the panel's own; refused when either draw would leave
    out a file the other plays or keeps as a relative."""
    if args.relatives:
        sys.exit('give --relatives 0 with --seen-relatives')
    lengths, of, members, exposed, related = npl.load_inputs(args.seen_ledger)
    # Clusters of the panels named by --seen-avoid (the pilot) are not drawn.
    for path in args.seen_avoid:
        for e in ql.read_json(path)['excerpts']:
            exposed.pop(e['cluster'], None)
    ineligible = npl.ineligible_paths(ql.read_json(npl.CANDIDATES_0065))
    seen, seen_excluded = npl.draw(args.seen_seed, {'present': 0, 'absent': 0, 'relatives': args.seen_relatives},
                                   lengths, of, members, exposed, related, ineligible, set(lengths), pilot=True)
    if len(seen) != args.seen_relatives:
        sys.exit(f'the seen draw found {len(seen)} relatives, not {args.seen_relatives}')
    ours = {e['cluster'] for e in excerpts}
    if ours & {e['cluster'] for e in seen}:
        sys.exit('the seen relatives share a cluster with the panel')
    kept = {r for e in seen for r in e['relations']}
    played = {ql.cluster_of(of, p) for e in excerpts if e['arm'] == 'present' for p in [e['asset']]}
    if any(ql.cluster_of(of, p) in kept | played for p in excluded) or \
            any(ql.cluster_of(of, p) in ours for p in seen_excluded):
        sys.exit('the two draws would leave out a file the other plays or keeps')
    for e in seen:
        e['number'] = len(excerpts)
        e['seen'] = True
        excerpts.append(e)
    sizes['relatives'] = args.seen_relatives
    return excerpts, sorted(set(excluded) | set(seen_excluded))


def cmd_draw(args):
    lengths, of, members, exposed, related = npl.load_inputs(args.exposed)
    ineligible = npl.ineligible_paths(ql.read_json(npl.CANDIDATES_0065))
    sizes = {'present': args.present, 'absent': args.absent, 'relatives': args.relatives}
    excerpts, excluded = npl.draw(args.seed, sizes, lengths, of, members, exposed, related,
                                  ineligible, set(lengths), pilot=args.pilot)
    if args.seen_relatives:
        excerpts, excluded = with_seen_relatives(args, excerpts, excluded, sizes)
    surround(args.seed, excerpts)
    name = f"s129-{'pilot' if args.pilot else 'panel'}-seed-{args.seed}"
    panel = {
        'name': name,
        'seed': args.seed,
        'drawn_by': 'scripts/analysis/short_plays.py draw' + (' --pilot' if args.pilot else ''),
        'sizes': sizes,
        'conditions': S129_CONDITIONS,
        'speeds_percent': S129_SPEEDS,
        'excluded': excluded,
        'excerpts': excerpts,
        'design': 's129',
        'exposed_from': os.path.relpath(os.path.abspath(args.exposed), ql.ROOT),
    }
    dump(args.out, panel)
    counts = Counter(e['arm'] for e in excerpts)
    print(f'{name}: {dict(counts)}, {len(excluded)} files left out, '
          f'{len(excerpts) * len(S129_CONDITIONS) * len(S129_SPEEDS)} queries; wrote {args.out}')


def by_label(rows, what):
    out = {}
    for row in rows:
        if row['label'] in out:
            sys.exit(f'two {what} lines for {row["label"]}')
        out[row['label']] = row
    return out


def check_queries(report, panel, digest, what):
    if report.get('panel_sha256') != digest or report['panel'] != panel['name']:
        sys.exit(f'the {what} report is not of this panel file')
    expected = [(e['number'], e['arm'], e['asset'], c, v) for e in panel['excerpts']
                for c in panel['conditions'] for v in panel['speeds_percent']]
    found = [(q['number'], q['arm'], q['asset'], q['condition'], q['speed_percent'])
             for q in report['queries']]
    if found != expected or report.get('conditions_searched'):
        sys.exit(f'the {what} report does not hold the panel\'s {len(expected)} queries in order')


def check_ladder(report):
    if (report['engine'] != 'ladder' or report['configuration'] != 'default'
            or not report['rule'].startswith(f'confident: {LADDER_HITS} hits in 3 windows')
            or report.get('rungs')):
        sys.exit(f'the ladder report is not the default matcher: {report["configuration"]}; {report["rule"]}')


def check_r(report):
    profile = report['configuration']
    expected = npl.PRIMARY_CONFIGURATION.replace('quota=20/s', f'quota={R_QUOTA}/s')
    if (report['engine'] != 'invariant' or profile != expected
            or not report['rule'].startswith(f'confident: A40 or T3-36 at quota {R_QUOTA} ')):
        sys.exit(f'the invariant report is not R: {profile}; {report["rule"]}')


def spanned(d, grid, system):
    return {'asset': d['asset'], 'hits': d['hits'], 'windows': d['windows'], 'grid': grid,
            'system': system, 'span': (d['start_seconds'], d['end_seconds'])}


def query_systems(lq, iq, lgrid, chain, lined):
    """Each system's confident detections of one render, and every
    detection either engine made on either grid (for the strengths and
    the removal check)."""
    first = lgrid['first']
    # Session 129's grid: 5 s of silence in front. Brief 136's: the
    # product's shifted windows (`--ladder-grid-shifted`), whose `second`
    # holds what `identify --shifted-windows` adds to the first grid.
    if not (lgrid['lead_seconds'] == 5.0 and not lgrid.get('shifted')
            or lgrid['lead_seconds'] == 0.0 and lgrid.get('shifted') is True):
        sys.exit(f'{lq["render"]}: the ladder\'s second grid is neither led by 5 s nor shifted')
    if [(d['asset'], d['hits'], d['windows'], d['confident']) for d in first] != \
            [(d['asset'], d['hits'], d['windows'], d['confident']) for d in lq['detections']]:
        sys.exit(f'{lq["render"]}: the ladder\'s grid line does not hold its report\'s detections')
    if len(chain['detections']) != len(iq['detections']):
        sys.exit(f'{iq["render"]}: the chain line does not hold the report\'s detections')
    for d, t in zip(iq['detections'], chain['detections']):
        if (d['asset'], d['hits'], d['windows']) != (t['asset'], t['hits'], t['windows']):
            sys.exit(f'{iq["render"]}: the chain names {t["asset"]}, the report {d["asset"]}')
        if d['confident'] != cp.confident('A40T36', [x[1] for x in t['lines']], R_QUOTA):
            sys.exit(f'{iq["render"]}: the report\'s level of {d["asset"]} differs from A40 or T3-36')
    second = lined.get('second_grid')
    if second is None or second['offset_seconds'] != 5.0 or lined['quota'] != R_QUOTA:
        sys.exit(f'{iq["render"]}: no second grid moved 5 s at quota {R_QUOTA} in the break line')
    named = {s: [] for s in SYSTEMS}
    for d in first:
        if d['confident']:
            named['L'].append(spanned(d, 1, 'L'))
    for d in lgrid['second']:
        if d['confident']:
            named['L+2'].append(spanned(d, 2, 'L+2'))
    named['L+2'] = named['L'] + named['L+2']
    for t in chain['detections']:
        if cp.confident('A40T36', [x[1] for x in t['lines']], R_QUOTA):
            named['R'].append(spanned(t, 1, 'R'))
    for t in second['detections']:
        if cp.confident('A40T36', [x[1] for x in t['lines']], R_QUOTA):
            named['R+2'].append(spanned(t, 2, 'R+2'))
    named['R+2'] = named['R'] + named['R+2']
    b15 = [spanned(d, 1, 'B15') for d in first
           if d['hits'] >= LADDER_HITS and d['end_seconds'] - d['start_seconds'] >= B15_SPAN]
    every = {
        'L': [dict(spanned(d, 1, 'L'), confident=d['confident']) for d in first]
        + [dict(spanned(d, 2, 'L'), confident=d['confident']) for d in lgrid['second']],
        'R': [dict(spanned(t, 1, 'R'), confident=cp.confident('A40T36', [x[1] for x in t['lines']], R_QUOTA),
                   lines=[x[1] for x in t['lines']]) for t in chain['detections']]
        + [dict(spanned(t, 2, 'R'), confident=cp.confident('A40T36', [x[1] for x in t['lines']], R_QUOTA),
                lines=[x[1] for x in t['lines']]) for t in second['detections']],
    }
    return named, b15, every


def strength(engine, d):
    """A detection's strength in its engine's own unit: the ladder's hits,
    R's scaled hits (hits x 20 / quota)."""
    return d['hits'] if engine == 'L' else d['hits'] * 20 / R_QUOTA


def cmd_panel(args):
    panel = ql.read_json(args.panel)
    with open(args.panel, 'rb') as f:
        digest = hashlib.sha256(f.read()).hexdigest()
    of, _ = ql.load_clusters([os.path.join(ql.ROOT, p) for p in ql.CLUSTER_FILES])
    titles = npl.cluster_links(npl.same_title_pairs(args.same_titles), of)
    documented = npl.cluster_links([(a, b) for label, a, b, _ in ql.verdict_lines(args.verdicts)
                                    if label == 'different'], of)
    lr, ir = ql.read_json(args.ladder), ql.read_json(args.report)
    check_queries(lr, panel, digest, 'ladder')
    check_queries(ir, panel, digest, 'invariant')
    check_ladder(lr)
    check_r(ir)
    lgrid = by_label(bk.read_lines(args.ladder_grid), 'ladder grid')
    chains = by_label(wr.chains(args.chains), 'chain')
    lined = by_label(bk.read_lines(args.lines), 'break')
    renders = [q['render'] for q in lr['queries']]
    if renders != [q['render'] for q in ir['queries']]:
        sys.exit('the two reports searched other renders')
    for what, rows in (('ladder grid', lgrid), ('chain', chains), ('break', lined)):
        if set(rows) != set(renders):
            sys.exit(f'the {what} lines are not one per render')
    excerpts = panel['excerpts']
    # Every cluster the panel leaves out, from its excluded files and its
    # left-out excerpts and partners: no detection may name one.
    forbidden = {ql.cluster_of(of, path) for path in panel['excluded']}
    for e in excerpts:
        if e['arm'] != 'present':
            forbidden.add(e['cluster'])
        if (e['partner'].get('arm') or e['arm']) != 'present':
            forbidden.add(e['partner']['cluster'])
    rows = []
    strengths = []
    for lq, iq in zip(lr['queries'], ir['queries']):
        render = lq['render']
        e = excerpts[lq['number']]
        m = AMID.match(lq['condition'])
        if lq['condition'] != 'control' and not m:
            sys.exit(f'{render}: a condition outside brief 129\'s')
        named, b15, every = query_systems(lq, iq, lgrid[render], chains[render], lined[render])
        # Every partner in brief 129's draw is left out of the index: the
        # present arm's are absent excerpts, the others of their own arm.
        if (e['partner'].get('arm') or e['arm']) == 'present':
            sys.exit(f'excerpt {e["number"]}: its surroundings are indexed')
        for engine, dets in every.items():
            for d in dets:
                if ql.cluster_of(of, d['asset']) in forbidden:
                    sys.exit(f'{engine}: {render} detects {d["asset"]}, which the panel leaves out')
                group, via = npl.group_of(d['asset'], e, bool(m), of, titles, documented)
                # R's second grid is written from 40 raw hits up
                # (`break_lines`); its first grid is cut at the same floor
                # here, so that both grids show the same range.
                if engine == 'R' and d['hits'] < R_QUOTA:
                    continue
                if group in ('b', 'c', 'd', 'partner'):
                    strengths.append(dict(d, engine=engine, arm=e['arm'], render=render,
                                          condition=lq['condition'], group=group, via_partner=via,
                                          strength=strength(engine, d)))
        row = {'render': render, 'number': e['number'], 'arm': e['arm'], 'cluster': e['cluster'],
               'asset': e['asset'], 'condition': lq['condition'],
               'seconds': int(m.group(1)) if m else 30, 'surroundings': m.group(2) if m else 'intact',
               'partner': e['partner']['cluster'] if m else None, 'systems': {}}
        for s, dets in list(named.items()) + [('B15', b15)]:
            found = []
            for d in dets:
                group, via = npl.group_of(d['asset'], e, bool(m), of, titles, documented)
                found.append(dict(d, group=group, via_partner=via))
            row['systems'][s] = {'right': any(f['group'] in ('a', 'b') for f in found),
                                 'found': found}
        rows.append(row)
    out = {'panel': panel['name'], 'panel_sha256': digest, 'verdicts': args.verdicts,
           'same_titles': args.same_titles,
           'distinct': {arm: len({r['cluster'] for r in rows if r['arm'] == arm})
                        for arm in ('present', 'absent', 'relatives')}}
    out['table'] = table(rows)
    out['paired'] = paired_systems(rows)
    out['errors'] = errors(rows)
    out['bars'] = bars_129(out, rows, {'L': args.gain_ladder, 'R': args.gain_r})
    out['strongest'] = strongest(strengths)
    out['b15'] = b15_beside(rows)
    out['rows'] = rows
    dump(args.out, out)
    for k, v in out['table'].items():
        print(k, v)
    print('bars', json.dumps(out['bars'], indent=1))


def table(rows):
    """Per arm, condition and system: queries, right, queries with a
    confident (b), (c) or (d) file."""
    out = {}
    for arm in ('present', 'absent', 'relatives'):
        for cond in S129_CONDITIONS:
            here = [r for r in rows if r['arm'] == arm and r['condition'] == cond]
            if not here:
                continue
            t = {'queries': len(here), 'recordings': len({r['cluster'] for r in here})}
            for s in SYSTEMS + ['B15']:
                t[f'{s} right'] = sum(r['systems'][s]['right'] for r in here)
                for g in ('b', 'c', 'd'):
                    t[f'{s} ({g}) queries'] = sum(any(f['group'] == g for f in r['systems'][s]['found'])
                                                  for r in here)
            out[f'{arm} {cond}'] = t
    return out


def paired_systems(rows):
    """Present queries right under one system and not the other, by
    condition, each listed by recording."""
    out = {}
    pairs = [('L', 'L+2'), ('R', 'R+2'), ('L', 'R'), ('L+2', 'R+2'), ('L', 'R+2'), ('L+2', 'R'),
             ('B15', 'L+2'), ('L', 'B15')]
    present = [r for r in rows if r['arm'] == 'present']
    for a, b in pairs:
        per = {}
        for cond in S129_CONDITIONS:
            here = [r for r in present if r['condition'] == cond]
            only_a = [r['cluster'] for r in here if r['systems'][a]['right'] and not r['systems'][b]['right']]
            only_b = [r['cluster'] for r in here if r['systems'][b]['right'] and not r['systems'][a]['right']]
            per[cond] = {f'only {a}': len(only_a), f'only {b}': len(only_b),
                         f'only {a} recordings': len(set(only_a)), f'only {b} recordings': len(set(only_b)),
                         f'only {a} list': only_a, f'only {b} list': only_b}
        out[f'{a} vs {b}'] = per
    return out


def error_pairs(rows, system, group, arm=None):
    """(played cluster, file) and (render, file) pairs a system names
    confidently in a group, on one arm or all."""
    rec, qry = set(), set()
    for r in rows:
        if arm and r['arm'] != arm:
            continue
        for f in r['systems'][system]['found']:
            if f['group'] == group:
                rec.add((r['cluster'], f['asset']))
                qry.add((r['render'], f['asset']))
    return rec, qry


def errors(rows):
    """Per system and group (b, c, d): the recording-file and query-file
    pairs, all arms and the absent arm; and each engine's second grid's
    added and dropped pairs, named."""
    out = {}
    for s in SYSTEMS + ['B15']:
        for g in ('b', 'c', 'd'):
            rec, qry = error_pairs(rows, s, g)
            arec, aqry = error_pairs(rows, s, g, 'absent')
            out[f'{s} ({g})'] = {'recording-file pairs': len(rec), 'query-file pairs': len(qry),
                                 'absent recording-file pairs': len(arec), 'absent query-file pairs': len(aqry),
                                 'pairs': sorted(rec)}
    for base, grid in ENGINES + (('L', 'B15'),):
        for g in ('c', 'd'):
            for arm in (None, 'absent'):
                rb, qb = error_pairs(rows, base, g, arm)
                rg, qg = error_pairs(rows, grid, g, arm)
                out[f'{base}->{grid} ({g}){" absent" if arm else ""}'] = {
                    'added recording-file': sorted(rg - rb), 'dropped recording-file': sorted(rb - rg),
                    'added query-file': len(qg - qb), 'dropped query-file': len(qb - qg),
                    'net recording-file': len(rg - rb) - len(rb - rg)}
    return out


def bars_129(out, rows, gains):
    """Brief 129's bars, each engine with its second grid against itself:
    B1 the present arm's brief plays right gained at least the registered
    number, none of its queries lost; B2 no confident group (d)
    recording-file pair on the absent arm that the second grid adds (the
    count under the engine with its grid, the first grid's pairs included,
    is written beside; registration 0711); B3 group (d) recording-file
    pairs added net of those dropped at most 2; B4 group (c) at most 2."""
    result = {}
    present = [r for r in rows if r['arm'] == 'present']
    for base, grid in ENGINES:
        brief = [r for r in present if r['condition'] != 'control']
        gained = sum(r['systems'][grid]['right'] and not r['systems'][base]['right'] for r in brief)
        lost = sum(r['systems'][base]['right'] and not r['systems'][grid]['right'] for r in present)
        e = out['errors']
        b1 = gains[base] is not None and gained >= gains[base] and lost == 0
        b2 = len(e[f'{base}->{grid} (d) absent']['added recording-file']) == 0
        b3 = e[f'{base}->{grid} (d)']['net recording-file'] <= 2
        b4 = e[f'{base}->{grid} (c)']['net recording-file'] <= 2
        result[grid] = {'B1 gained': gained, 'B1 registered': gains[base], 'B1 lost': lost, 'B1': b1,
                        'B2 new (d) on the absent arm': len(e[f'{base}->{grid} (d) absent']['added recording-file']),
                        'B2 (d) on the absent arm under the grid, all': e[f'{grid} (d)']['absent recording-file pairs'],
                        'B2': b2,
                        'B3 net (d)': e[f'{base}->{grid} (d)']['net recording-file'], 'B3': b3,
                        'B4 net (c)': e[f'{base}->{grid} (c)']['net recording-file'], 'B4': b4,
                        'passes': b1 and b2 and b3 and b4}
    return result


def strongest(strengths, top=5):
    """Per engine, arm and group (b, c, d, partner): the strongest
    detections on the first grid, on the second, and the stronger of the
    two per render and file, each with its level under the engine's own
    rule (`confident`); R's from 40 raw hits (20 scaled) up on both
    grids."""
    out = {'rules': {'L': f'{LADDER_HITS} hits in 3 windows (strength: hits)',
                     'R': 'A40 or T3-36 at quota 40 (strength: hits x 20 / 40)'}}
    for engine in ('L', 'R'):
        for arm in ('present', 'absent', 'relatives'):
            for group in ('b', 'c', 'd', 'partner'):
                here = [x for x in strengths if x['engine'] == engine and x['arm'] == arm and x['group'] == group]
                if not here:
                    continue
                best = {}
                for x in here:
                    k = (x['render'], x['asset'])
                    if k not in best or x['strength'] > best[k]['strength']:
                        best[k] = x

                def brief(x):
                    return {k: x[k] for k in ('render', 'asset', 'condition', 'grid', 'hits', 'windows',
                                              'strength', 'confident') if k in x} | (
                        {'lines': x['lines']} if 'lines' in x else {})
                key = (lambda x: x['strength'])
                out[f'{engine} {arm} ({group})'] = {
                    'grid 1': [brief(x) for x in sorted((x for x in here if x['grid'] == 1), key=key, reverse=True)[:top]],
                    'grid 2': [brief(x) for x in sorted((x for x in here if x['grid'] == 2), key=key, reverse=True)[:top]],
                    'either': [brief(x) for x in sorted(best.values(), key=key, reverse=True)[:top]],
                    'confident on grid 1': sum(1 for x in here if x['grid'] == 1 and x['confident']),
                    'confident on grid 2': sum(1 for x in here if x['grid'] == 2 and x['confident']),
                }
    return out


def b15_beside(rows):
    """The ladder's brief plays under B(15) and under L+2: right under
    both, under one only, by condition."""
    out = {}
    for cond in S129_CONDITIONS:
        here = [r for r in rows if r['arm'] == 'present' and r['condition'] == cond]
        b, g = (lambda r: r['systems']['B15']['right']), (lambda r: r['systems']['L+2']['right'])
        out[cond] = {'both': sum(b(r) and g(r) for r in here), 'only B15': sum(b(r) and not g(r) for r in here),
                     'only L+2': sum(g(r) and not b(r) for r in here),
                     'neither': sum(not b(r) and not g(r) for r in here)}
    return out


def dev_rows(ladder, led, r_report, chain_path, lines_path):
    """Each system's confident entries of one development mix, as
    (asset, [span], how): the ladder's scan, its scan after a 5 s lead
    (already in the mix's time), R from the chains (A40 or T3-36; the
    report's level checked) and R's second grid from the break line."""
    if ladder.get('lead_seconds') is not None or led.get('lead_seconds') != 5.0:
        sys.exit(f'{ladder["set"]}: give the plain scan, then the scan led by 5 s')
    if abs(led['duration_seconds'] - ladder['duration_seconds']) > 0.01:
        sys.exit(f'{ladder["set"]}: the led scan is not of the same mix')
    if not r_report['rule'].startswith(f'confident: A40 or T3-36 at quota {R_QUOTA} '):
        sys.exit(f'{ladder["set"]}: the invariant scan is not under A40 or T3-36 at quota {R_QUOTA}')
    (chain,) = bk.read_lines(chain_path)
    (lined,) = bk.read_lines(lines_path)
    if len(chain['detections']) != len(r_report['detections']):
        sys.exit(f'{ladder["set"]}: the chain line does not hold the scan\'s detections')
    second = lined.get('second_grid')
    if second is None or second['offset_seconds'] != 5.0 or lined['quota'] != R_QUOTA:
        sys.exit(f'{ladder["set"]}: no second grid moved 5 s at quota {R_QUOTA}')
    rows = {'L': [(d['asset'], [(d['start_seconds'], d['end_seconds'])], 'L')
                  for d in ladder['detections'] if d['confident']]}
    rows['L+2'] = rows['L'] + [(d['asset'], [(d['start_seconds'], d['end_seconds'])], 'grid2')
                               for d in led['detections'] if d['confident']]
    rows['R'] = []
    for d, t in zip(r_report['detections'], chain['detections']):
        if (t['asset'], t['hits'], t['windows']) != (d['asset'], d['hits'], d['windows']):
            sys.exit(f'{ladder["set"]}: the chain names {t["asset"]}, the scan {d["asset"]}')
        ok = cp.confident('A40T36', [x[1] for x in t['lines']], R_QUOTA)
        if ok != d['confident']:
            sys.exit(f'{ladder["set"]}: the scan\'s level of {d["asset"]} is not A40 or T3-36')
        if ok:
            rows['R'].append((d['asset'], [(d['start_seconds'], d['end_seconds'])], 'R'))
    rows['R+2'] = rows['R'] + [(t['asset'], [(t['start_seconds'], t['end_seconds'])], 'grid2')
                               for t in second['detections']
                               if cp.confident('A40T36', [x[1] for x in t['lines']], R_QUOTA)]
    # Each engine's cost of its second grid against its first: the ladder's
    # scans time decoding and search, R's break line the search alone, so
    # the two engines' figures are not compared with each other.
    work = {'ladder scan, decoding and search': ladder['wall_seconds'],
            'ladder scan led by 5 s, decoding and search': led['wall_seconds'],
            'R first grid, search': lined['first_grid_seconds'],
            'R second grid, search': second['seconds']}
    return rows, work


def dev_credit(rows, lines, of):
    """Tracklist lines identified, credited seconds, and the entries no
    line credits: an entry is credited when its file, or its recording
    cluster, is one a line credits in any of the scans (the harness's
    credit by cluster and title) and it overlaps that line's stretch
    widened by `cascade`'s slack, the same test for every system and grid.
    Uncredited entries of one file whose spans overlap are one entry, with
    the grids that named it."""
    found, time, loose = set(), [], []
    clusters = [{ql.cluster_of(of, f) for f in files} for _, _, files, _ in lines]
    for asset, spans, how in rows:
        c = ql.cluster_of(of, asset)
        hit = [label for (label, (lo, hi), files, _), cl in zip(lines, clusters)
               if (asset in files or c in cl)
               and any(min(b, hi + cs.SLACK) > max(a, lo - cs.SLACK) for a, b in spans)]
        if hit:
            found.update(hit)
            time += spans
        else:
            loose.append((asset, spans[0], how))
    merged = []
    for asset, span, how in sorted(loose, key=lambda x: (x[0], x[1])):
        last = merged[-1] if merged else None
        if last and last['asset'] == asset and span[0] < last['span'][1]:
            last['span'] = (last['span'][0], max(last['span'][1], span[1]))
            last['grids'] = sorted(set(last['grids']) | {how})
        else:
            merged.append({'asset': asset, 'span': span, 'grids': [how]})
    for m in merged:
        m['span'] = (round(m['span'][0], 1), round(m['span'][1], 1))
    return found, cs.length(time), merged


def cmd_dev(args):
    of, _ = ql.load_clusters([os.path.join(ql.ROOT, p) for p in ql.CLUSTER_FILES])
    out = {}
    for spec in args.set:
        name, ladder_path, led_path, r_path, chain_path, lines_path = spec.split(',')
        ladder, led, r_report = ql.read_json(ladder_path), ql.read_json(led_path), ql.read_json(r_path)
        if not (ladder['set'] == led['set'] == r_report['set'] == name):
            sys.exit(f'{spec}: the scans are not all of {name}')
        rows, work = dev_rows(ladder, led, r_report, chain_path, lines_path)
        lines = cs.slots(ladder, r_report, ladder['duration_seconds'])
        # The led scan's credited files join each line's (its own harness
        # credit, by cluster and title).
        led_files = cs.slots(led, {}, led['duration_seconds'])
        lines = [(label, span, files | other[2], ref)
                 for (label, span, files, ref), other in zip(lines, led_files)]
        here = {'referenced lines': sum(1 for t in ladder['score']['tracks'] if t.get('referenced', True)),
                'duration': ladder['duration_seconds'], 'search seconds (shared machine)': work}
        found = {}
        for system, entries in rows.items():
            f, seconds, unc = dev_credit(entries, lines, of)
            found[system] = f
            here[system] = {'lines': len(f), 'credited seconds': round(seconds, 1), 'uncredited': unc}
        for a, b in (('L', 'L+2'), ('R', 'R+2'), ('L', 'R'), ('L+2', 'R+2')):
            here[f'{a} vs {b}'] = {f'only {a}': sorted(found[a] - found[b]), f'only {b}': sorted(found[b] - found[a])}
        out[name] = here
        print(name, {s: (here[s]['lines'], here[s]['credited seconds'], len(here[s]['uncredited'])) for s in rows})
    dump(args.out, out)


def dump(path, out):
    with open(path, 'w') as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
        f.write('\n')


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    g = sub.add_parser('grid')
    g.add_argument('out')
    g.add_argument('--run', action='append', required=True,
                   help='LADDER_REPORT,INVARIANT_REPORT,CHAINS,BREAK_LINES of one seed')
    g.set_defaults(func=cmd_grid)
    m = sub.add_parser('mixes')
    m.add_argument('out')
    m.add_argument('--ladder', required=True)
    m.add_argument('--report', required=True)
    m.add_argument('--chains', required=True)
    m.add_argument('--lines', required=True)
    m.add_argument('--prefix', required=True)
    m.set_defaults(func=cmd_mixes)
    d = sub.add_parser('draw')
    d.add_argument('out')
    d.add_argument('--seed', type=int, required=True)
    d.add_argument('--present', type=int, required=True)
    d.add_argument('--absent', type=int, required=True)
    d.add_argument('--relatives', type=int, required=True)
    d.add_argument('--exposed', required=True)
    d.add_argument('--pilot', action='store_true', help='draw from exposed clusters only')
    d.add_argument('--seen-relatives', type=int, default=0,
                   help='a relatives arm of this many seen excerpts (with --relatives 0)')
    d.add_argument('--seen-ledger')
    d.add_argument('--seen-seed', type=int)
    d.add_argument('--seen-avoid', action='append', default=[], help='a panel whose clusters the seen draw skips')
    d.set_defaults(func=cmd_draw)
    p = sub.add_parser('panel')
    p.add_argument('out')
    p.add_argument('--panel', required=True)
    p.add_argument('--ladder', required=True)
    p.add_argument('--ladder-grid', required=True)
    p.add_argument('--report', required=True)
    p.add_argument('--chains', required=True)
    p.add_argument('--lines', required=True)
    p.add_argument('--gain-ladder', type=int, default=None)
    p.add_argument('--gain-r', type=int, default=None)
    p.add_argument('--verdicts', default=npl.VERDICTS)
    p.add_argument('--same-titles', default=npl.SAME_TITLES)
    p.set_defaults(func=cmd_panel)
    v = sub.add_parser('dev')
    v.add_argument('out')
    v.add_argument('--set', action='append', required=True,
                   help='SET,LADDER_SCAN,LED_LADDER_SCAN,R_SCAN,R_CHAINS,R_BREAK_LINES')
    v.set_defaults(func=cmd_dev)
    args = ap.parse_args(argv)
    args.func(args)


if __name__ == '__main__':
    main()
