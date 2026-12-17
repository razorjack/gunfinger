#!/usr/bin/env python3
"""Session 131: the pair (P2, refined places on pooled-3 under A40 or
T3-36) beside R and the ladder on every test of the night
(docs/brief-131.md, registered in experiment 0730).

Each subcommand reads one material with the scorer of the session that
made it, imported from this directory, and adds the third system:

    pair_everywhere.py panel PANEL --p2 REPORT... --r REPORT... \\
        --ladder REPORT... --digests FILE [--check SCORE] OUT
    pair_everywhere.py pieces PLAN --p2 REPORT --r REPORT \\
        --ladder REPORT OUT
    pair_everywhere.py mixes --system NAME REPORT CHAINS PREFIX ... \\
        --ladder REPORT --renders DIR DIR OUT
    pair_everywhere.py scans --system NAME REPORT ... OUT
    pair_everywhere.py unmixdb TRUTH --p2 REPORT CHAINS \\
        --r REPORT CHAINS --ladder REPORT --silent FILE [--check FILE] OUT
    pair_everywhere.py cost NAME=LOG ... OUT

`panel` uses session 127's `longer_plays.py`, `pieces` session 130's
`mix_pieces.py`, `mixes` `composed.mix_rows` as session 127 reads mixes,
and `unmixdb` session 128's `unmixdb_r.py`; those modules are imported
inside the subcommands, so that this file and its tests load without
them. Every comparison is paired: P2 against the ladder and against R,
gains and losses named.
"""

import argparse
import hashlib
import json
import os
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# The pair's configuration text, as session 126's reports write it
# (`--invariant-variant refined+query-dense+quota-40
# --invariant-front-end pooled-3`).
P2_CONFIGURATION = (
    'invariant-v0 triplets-v0 partners=2/loudest box=128x63 span>=16 quota=40/s intervals=/4 '
    'bands=8 ratio=6bit query-quota=none window=+-2 min-hits=3 line=4st span=2st shift=1bin '
    'per-asset=3 slopes=ladder=0.92..1.08/0.004; events-v0 rate=8000 step=64 cq=72/oct '
    'from=110Hz bins=360 q=brown/36 upper=pooled-3 tile=11x12 floor=-60 blur=3x3 refine=parabola '
    'triplets-v0 partners=2/loudest box=128x63 span>=16 quota=40/s intervals=/4 bands=8 '
    'ratio=6bit query-quota=none')
P2_WORDS = ['quota=40/s', 'query-quota=none', 'upper=pooled-3', 'refine=parabola',
            'A40 or T3-36 at quota 40']
# The registered panel (0690, 0730).
PANEL_SHA256 = 'a3648b8b0923ee006b12d40d4edad47a78c0d1e44543d224f5fdcbf0806d185c'
# The frozen judgment files of the night (common.md, "Data").
FROZEN = {'100bc83de7a691414102c4732a4669b7174b45562ca75ef245453ad4e3b4d1d0': 'pair-verdicts',
          'b5e49fe1ebd108e7aca3b01d56676ee1b19620055de0f775b4f0746f853456a9': 'same-titles'}
DEV_SETS = ['stakka-skynet-knowledge', 'razorjack-2003-03-29', 'nocny-trans-vertical-2002-08-23']
# The primary reading (0730): at PRIMARY_LENGTH s on the present arm, the
# conditions where P2 - ladder >= MARGIN points with the interval's lower
# end above 0.
PRIMARY = ['pitch-ride-2pct', 'clipping-12db', 'beatmatched-0db', 'pink-noise-snr-0db',
           'high-pass-1khz', 'broadcast']
DEFICITS = ['high-pass-1khz', 'broadcast']
PRIMARY_LENGTH = 60.0
MARGIN = 10.0
NARROWED = 5.0
NOISE = 'pink-noise-snr-0db'
SYSTEMS = ['P2', 'R', 'L']
PAIRS = [('P2', 'L'), ('P2', 'R'), ('R', 'L')]
SHORT_PLAY = 31.0


def write(out, path):
    with open(path, 'w') as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
        f.write('\n')


def file_sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


# --- the panel ---------------------------------------------------------------

def primary_reading(rows):
    """The registered answer from the P2 - ladder rows: each primary
    condition at PRIMARY_LENGTH s on the present arm, the count of leads
    and the conclusion 0730 fixes for it."""
    found = {}
    for row in rows:
        if row['arm'] == 'present' and row['seconds'] == PRIMARY_LENGTH and row['condition'] in PRIMARY:
            lo = row['interval'][0]
            found[row['condition']] = {
                'difference_points': row['difference_points'], 'interval': row['interval'],
                'leads': row['difference_points'] >= MARGIN and lo is not None and lo > 0}
    if sorted(found) != sorted(PRIMARY):
        return None
    leads = sorted(c for c, v in found.items() if v['leads'])
    if len(leads) >= 2:
        verdict = 'the lead survives a minute of play'
    elif leads == [NOISE]:
        verdict = 'one condition, noise: the front end does not change the 60 s picture'
    elif len(leads) == 1:
        verdict = 'one condition, not noise: the front end adds that condition'
    else:
        verdict = 'the lead does not survive'
    return {'conditions': found, 'count': len(leads), 'leads': leads, 'verdict': verdict}


def deficit_reading(to_ladder, to_r):
    """0730's reading of a deficit: closed when the P2 - ladder interval's
    upper end is at least 0; narrowed when not closed and P2 - R is at
    least NARROWED points with its lower end above 0; else unchanged."""
    if to_ladder['interval'][1] >= 0:
        return 'closed'
    if to_r['difference_points'] >= NARROWED and to_r['interval'][0] > 0:
        return 'narrowed'
    return 'unchanged'


def join_reports(lp, paths, panel, digest, engine, configuration, rule):
    """`longer_plays.joined_reports` with the configuration given: the
    queries of one system's reports by key, each searched once, and the
    reports' index audits."""
    by_key, audits = {}, []
    for path in paths:
        report = lp.ql.read_json(path)
        if report.get('panel_sha256') != digest or report['panel'] != panel['name']:
            sys.exit(f'{path} is not a report of this panel file')
        if report['engine'] != engine or report['configuration'] != configuration \
                or not report['rule'].startswith(rule) or report.get('rungs') is not None:
            sys.exit(f'{path}: not of the registered configuration: {report["configuration"]}; {report["rule"]}')
        audits.append((report['indexed_assets'], report['audit']))
        for q in report['queries']:
            key = lp.key_of(q)
            excerpt = panel['excerpts'][q['number']]
            if q['asset'] != excerpt['asset'] or q['arm'] != excerpt['arm']:
                sys.exit(f'{path}: query {key} names another file or arm than the panel')
            if key in by_key:
                sys.exit(f'{path}: query {key} is searched twice')
            by_key[key] = q
    return by_key, audits


def checked_keys(lp, panel, queries, digests_path, digest, partial):
    """The systems hold the same queries, every condition of each arm and
    length searched, and every render searched holds the bytes recorded
    before the first search, under the same condition and file name."""
    expected = lp.expected_queries(panel)
    keys = set(queries['L'])
    for name, by_key in queries.items():
        if set(by_key) != keys:
            sys.exit(f'{name} searched other queries than the ladder')
    if not keys <= expected:
        sys.exit('a report holds a query the panel does not play')
    searched = {(panel['excerpts'][n]['arm'], s) for n, _, _, s in keys}
    whole = {k for k in expected if (panel['excerpts'][k[0]]['arm'], k[3]) in searched}
    if keys != whole:
        sys.exit(f'{len(whole - keys)} queries of the arms and lengths searched are missing')
    if not partial and keys != expected:
        sys.exit(f'{len(expected - keys)} queries of the panel are not searched (give --partial for an interim score)')
    recorded = lp.ql.read_json(digests_path)
    if recorded['panel_sha256'] != digest:
        sys.exit(f'{digests_path} records the renders of another panel file')
    seen = {}
    for k in keys:
        # The render a query must have searched, named from its key as
        # `longer_plays.render_digests` names it.
        relative = f"{k[1]}/{k[0]:04d}-{k[2]:+.2f}-{k[3]:.0f}s.mp3"
        for n in queries:
            if not queries[n][k]['render'].endswith('/' + relative):
                sys.exit(f"query {k}: {n} searched {queries[n][k]['render']}")
        want = recorded['renders'].get(relative)
        if want is None:
            sys.exit(f'{relative}: no digest recorded before the search')
        for n in queries:
            path = queries[n][k]['render']
            if path not in seen:
                seen[path] = file_sha256(path)
            if seen[path] != want:
                sys.exit(f'{path} does not hold the bytes recorded before the search')
    return sorted(keys), len(seen)


def panel_reading(lp, panel, keys, queries, of, verdicts, same_titles):
    titles, documented = lp.relations(verdicts, same_titles, of)
    blends = {c for c in panel['conditions'] if c.startswith(('blend-', 'beatmatched-'))}
    scored = {}
    for k in keys:
        excerpt = panel['excerpts'][k[0]]
        scored[k] = {n: lp.outcome(queries[n][k], excerpt, k[1] in blends, of, titles, documented)
                     for n in SYSTEMS}
    pairs = {}
    for a, b in PAIRS:
        two = {k: {'invariant': v[a], 'ladder': v[b]} for k, v in scored.items()}
        pairs[f'{a}-{b}'] = {'rows': lp.table(panel, keys, two),
                             'errors': lp.errors(panel, keys, two),
                             'over_length': [{**x, 'engine': a if x['engine'] == 'invariant' else b}
                                             for x in lp.over_length(panel, keys, two)]}
    rows = pairs['P2-L']['rows']
    to_r = {(r['arm'], r['condition'], r['seconds']): r for r in pairs['P2-R']['rows']}
    deficits = {}
    for row in rows:
        if row['arm'] == 'present' and row['seconds'] == PRIMARY_LENGTH and row['condition'] in DEFICITS:
            other = to_r[(row['arm'], row['condition'], row['seconds'])]
            deficits[row['condition']] = {
                'P2': row['invariant'], 'R': other['ladder'], 'L': row['ladder'],
                'P2-L': [row['difference_points'], row['interval']],
                'P2-R': [other['difference_points'], other['interval']],
                'reading': deficit_reading(row, other)}
    return scored, {'pairs': pairs, 'primary': primary_reading(rows), 'deficits': deficits}


def cmd_panel(args):
    import longer_plays as lp
    panel = lp.ql.read_json(args.panel)
    digest = file_sha256(args.panel)
    if digest != PANEL_SHA256:
        sys.exit(f'the panel is not the registered one: {digest}')
    of, _ = lp.ql.load_clusters([os.path.join(lp.ROOT, p) for p in lp.ql.CLUSTER_FILES])
    joined = {
        'P2': join_reports(lp, args.p2, panel, digest, 'invariant', P2_CONFIGURATION, lp.INVARIANT_RULE),
        'R': join_reports(lp, args.r, panel, digest, 'invariant', lp.INVARIANT_CONFIGURATION, lp.INVARIANT_RULE),
        'L': join_reports(lp, args.ladder, panel, digest, 'ladder', 'default', lp.LADDER_RULE)}
    queries = {n: q for n, (q, _) in joined.items()}
    audits = {n: sorted(map(json.dumps, a)) for n, (_, a) in joined.items()}
    if len({json.dumps(audits[n]) for n in SYSTEMS}) != 1:
        sys.exit(f'the systems searched indexes of other files: {audits}')
    keys, files = checked_keys(lp, panel, queries, args.digests, digest, args.partial)
    lp.check_removal(panel, queries, of)
    inputs = {p: file_sha256(p) for p in (args.verdicts, args.same_titles)}
    if sorted(FROZEN.get(h) or '' for h in inputs.values()) != sorted(FROZEN.values()):
        sys.exit(f'the judgment files are not the frozen snapshot: {inputs}')
    scored, result = panel_reading(lp, panel, keys, queries, of, args.verdicts, args.same_titles)
    out = {'panel': panel['name'], 'panel_sha256': digest, 'queries': len(keys), 'partial': args.partial,
           'index_audit': audits['P2'],
           'render_files_checked': files, 'inputs_sha256': inputs, **result}
    if not args.partial and not args.check:
        sys.exit('the final score needs --check')
    if args.check:
        # R and the ladder recomputed here must equal session 127's score
        # on every cell that score holds.
        theirs = {(r['arm'], r['condition'], r['seconds']): r for r in lp.ql.read_json(args.check)['rows']}
        mine = {(r['arm'], r['condition'], r['seconds']): r for r in result['pairs']['R-L']['rows']}
        common = sorted(set(theirs) & set(mine))
        bad = [c for c in common if any(theirs[c][f] != mine[c][f] for f in
                                         ('invariant', 'ladder', 'only_invariant_numbers', 'only_ladder_numbers'))]
        if bad or not common:
            sys.exit(f'R and the ladder differ from {args.check} on {bad or "every cell (none in common)"}')
        out['checked_against'] = {'score': args.check, 'cells': len(common)}
    if args.trial_verdicts:
        t_scored, trial = panel_reading(lp, panel, keys, queries, of, args.trial_verdicts, args.trial_same_titles)
        out['trial'] = {'verdicts': args.trial_verdicts, 'same_titles': args.trial_same_titles,
                        'primary': trial['primary'], 'deficits': trial['deficits'],
                        'errors': {p: v['errors'] for p, v in trial['pairs'].items()},
                        'changed': sorted(f'{k[0]} {k[1]} {k[3]:.0f} s {n}' for k in keys for n in SYSTEMS
                                          if scored[k][n] != t_scored[k][n])}
    write(out, args.out)
    print_panel(out)


def print_panel(out):
    print(f"panel {out['panel']}: {out['queries']} queries, {out['render_files_checked']} render files checked")
    to_r = {(r['arm'], r['condition'], r['seconds']): r for r in out['pairs']['P2-R']['rows']}
    print('arm condition length: P2 R L (of n); P2-L +/- diff [interval]; P2-R +/- diff [interval]')
    for r in out['pairs']['P2-L']['rows']:
        o = to_r[(r['arm'], r['condition'], r['seconds'])]
        iv = (lambda x: f" [{x[0]:+.1f}, {x[1]:+.1f}]" if x[0] is not None else '')
        print(f"{r['arm']:8} {r['condition']:28} {r['seconds']:3.0f} s: {r['invariant']:3d} {o['ladder']:3d} "
              f"{r['ladder']:3d} (of {r['recordings']}); +{r['only_invariant']} -{r['only_ladder']} "
              f"{r['difference_points']:+.1f}{iv(r['interval'])}; +{o['only_invariant']} -{o['only_ladder']} "
              f"{o['difference_points']:+.1f}{iv(o['interval'])}")
    p = out['primary']
    if p:
        print(f"primary at {PRIMARY_LENGTH:.0f} s: {p['count']} of {len(PRIMARY)} ({', '.join(p['leads'])}): "
              f"{p['verdict']}")
    for c, d in out['deficits'].items():
        print(f"deficit {c}: P2 {d['P2']} R {d['R']} L {d['L']}: {d['reading']}")
    for pair, v in out['pairs'].items():
        for cell, e in v['errors'].items():
            a, b = e['invariant'], e['ladder']
            print(f"errors {pair} {cell}: (c) {a['queries']['c']}/{b['queries']['c']} (d) {a['queries']['d']}/"
                  f"{b['queries']['d']}; recording-file pairs {a['recording_file_pairs']}/{b['recording_file_pairs']}; "
                  f"added {len(e['invariant_not_ladder']['recording_file_pairs'])} "
                  f"dropped {len(e['ladder_not_invariant']['recording_file_pairs'])}")
    if 'trial' in out:
        t = out['trial']
        print(f"trial reading: primary {t['primary'] and t['primary']['verdict']}; {len(t['changed'])} outcomes change")


# --- the pieces --------------------------------------------------------------

def cmd_pieces(args):
    import mix_pieces as mp
    with open(args.plan) as f:
        plan = json.load(f)
    plan_sha = mp.sha256_of(args.plan)
    if plan_sha != mp.REGISTERED:
        sys.exit(f'the plan is not the registered one: {plan_sha}')
    paths = {'P2': (args.p2, 'invariant'), 'R': (args.r, 'invariant'), 'L': (args.ladder, 'ladder')}
    loaded = {n: mp.load_report(p, plan, plan_sha, e) for n, (p, e) in paths.items()}
    want = {'P2': P2_WORDS, 'R': mp.EXPECTED['R'], 'L': mp.EXPECTED['L']}
    for n, rep in loaded.items():
        text = rep['configuration'] + ' | ' + rep['rule']
        if not all(w in text for w in want[n]) or (n == 'R' and 'upper=pooled-3' in text):
            sys.exit(f"{n}: configuration {rep['configuration']!r}, rule {rep['rule']!r}")
    if loaded['P2']['indexed_assets'] != loaded['R']['indexed_assets']:
        sys.exit('P2 and R searched indexes of different sizes')
    readings = {'present files': (mp.VERDICTS, mp.SAME_TITLES),
                'proposed lines (secondary)': (os.path.join(mp.TRIAL, 'trial-pair-verdicts.txt'),
                                               os.path.join(mp.TRIAL, 'trial-same-titles.txt'))}
    out = {'plan': args.plan, 'plan_sha256': plan_sha, 'reports': {n: p for n, (p, _) in paths.items()},
           'configuration': {n: {k: rep[k] for k in ('configuration', 'rule', 'indexed_assets')}
                             for n, rep in loaded.items()},
           'inputs sha256': {p: mp.sha256_of(p) for v, s in readings.values() for p in (v, s)}}
    for reading, (v, s) in readings.items():
        groups = mp.Groups(v, s)
        systems = {n: mp.judged(plan, rep, groups) for n, rep in loaded.items()}
        summary = mp.summarise(systems, plan)
        against_r = {}
        for L in mp.LENGTHS:
            rows = [{'track': mp.key_track(r['set'], r['playing'][0]), 'x': r['right'],
                     'L': systems['R'][pid]['right'], 'id': pid}
                    for pid, r in systems['P2'].items() if r['class'] == 'one' and r['seconds'] == L]
            b = mp.boot_diff(rows, 'x', 'L') or {}
            b.pop('verdict', None)
            against_r[L] = {**b, 'only P2': sorted(r['id'] for r in rows if r['x'] and not r['L']),
                            'only R': sorted(r['id'] for r in rows if r['L'] and not r['x'])}
        summary['P2 against R'] = against_r
        # The registered comparison (0730) is P2 - ladder; `summarise`
        # puts R - ladder under `primary`, kept here by its own name.
        summary['R primary (0720)'] = summary.pop('primary')
        p2 = summary['paired with the ladder']['P2'][mp.PRIMARY_LENGTH]
        per_mix = {}
        for s_ in mp.SETS:
            rows = [(r['right'], systems['L'][pid]['right']) for pid, r in systems['P2'].items()
                    if r['class'] == 'one' and r['seconds'] == mp.PRIMARY_LENGTH and r['set'] == s_]
            per_mix[s_] = {'pieces': len(rows), 'P2': sum(a for a, _ in rows), 'L': sum(b for _, b in rows)}
        summary['primary'] = {'length': mp.PRIMARY_LENGTH, 'bar points': mp.BAR, **p2, 'by mix': per_mix}
        out[reading] = summary
    write(out, args.out)
    s = out['present files']
    for n in ('P2', 'R'):
        p = s['paired with the ladder'][n][mp.PRIMARY_LENGTH]
        print(f"{n} - L at {mp.PRIMARY_LENGTH} s: {p['difference']} [{p['low']}, {p['high']}] "
              f"over {p['tracks']} tracks, {p['pieces']} pieces: {p['verdict']}")
    p = s['P2 against R'][mp.PRIMARY_LENGTH]
    print(f"P2 - R at {mp.PRIMARY_LENGTH} s: {p['difference']} [{p['low']}, {p['high']}]")
    for n, c in s['curves'].items():
        x = c['all']['matched starts']
        print(n, 'matched starts', x['right of pieces'], 'half', x['half'], 'ninety', x['ninety'])
    for n, e in s['errors'].items():
        print('errors', n, {L: (v['counts'], v['wrong per hour']) for L, v in e['by length'].items()})
        for f, xs in e['files'].items():
            print('    ', f, len(xs), sorted({x['group'] for x in xs}))


# --- generated mixes ---------------------------------------------------------

def same_renders(a, b):
    """The two render directories hold the same files with the same bytes."""
    names = sorted(os.listdir(a))
    if not names or names != sorted(os.listdir(b)):
        sys.exit(f'{a} and {b} hold different files, or none')
    for n in names:
        pa, pb = os.path.join(a, n), os.path.join(b, n)
        if os.path.isfile(pa) and file_sha256(pa) != file_sha256(pb):
            sys.exit(f'{pa} differs from {pb}')
    return len(names)


def cmd_mixes(args):
    import breaks as bk
    import composed as cp
    import query_ledger as ql
    of, _ = ql.load_clusters([os.path.join(ql.ROOT, ql.CORPUS_CLUSTERS)])
    names = [x[0] for x in args.system]
    if len(set(names)) != len(names) or not set(names) <= {'P2', 'R'} or 'P2' not in names:
        sys.exit(f'systems {names}: P2, and R at most once')
    prefixes = {x[0]: x[3] for x in args.system}
    # The first render directory is R's (or the source's), the second P2's,
    # each below the prefix its chain labels name.
    if not os.path.abspath(args.renders[1]).startswith(os.path.abspath(prefixes['P2'])) or (
            'R' in prefixes and not os.path.abspath(args.renders[0]).startswith(os.path.abspath(prefixes['R']))):
        sys.exit('the render directories are not those the chains name')
    checked = same_renders(*args.renders)
    named, truth = {}, None
    for name, report, chains, prefix in args.system + [['L', args.ladder, None, None]]:
        r = ql.read_json(report)
        if r['seed'] != args.seed:
            sys.exit(f"{name}: seed {r['seed']}, not {args.seed}")
        profile = (r.get('invariant') or {}).get('profile', '')
        if name == 'P2' and (profile not in P2_CONFIGURATION or 'upper=pooled-3' not in profile
                             or 'quota=40/s' not in profile):
            sys.exit(f"P2: not the pair's profile: {profile}")
        if name == 'R' and ('upper=' in profile or 'refine=' in profile or 'quota=40/s' not in profile):
            sys.exit(f'R: not quota 40 on version 0\'s points: {profile}')
        if name == 'L' and r.get('invariant'):
            sys.exit('L: not a ladder report')
        plays = {m['mix']['name']: m['mix']['plays'] for m in r['mixes']}
        if truth is None:
            truth = plays
        elif plays != truth:
            sys.exit(f'{name}: other mixes than the first system\'s')
        named[name], _ = cp.mix_rows(name, r, chains, None, 'A40T36' if chains else None, False, prefix)
    if sum(len(ps) for ps in truth.values()) == 0 or len(truth) != len(named['L']):
        sys.exit('no plays, or mixes missing')
    rows, wrong = [], {n: [] for n in named}
    for k, ps in sorted(truth.items()):
        indexed = [p for p in ps if not p.get('held_out')]
        # A wrong entry overlaps no indexed play of its cluster (as session
        # 128's scorer reads one).
        for n in named:
            for a, spans, _ in named[n][k]:
                c = ql.cluster_of(of, a)
                if not any(ql.cluster_of(of, p['asset']) == c and min(b, p['end_seconds']) > max(x, p['start_seconds'])
                           for p in indexed for x, b in spans):
                    wrong[n].append({'mix': k, 'asset': a, 'spans': spans})
        for p in ps:
            if p.get('held_out'):
                continue
            c = ql.cluster_of(of, p['asset'])
            window = (p['start_seconds'], p['end_seconds'])
            row = {'mix': k, 'asset': p['asset'], 'seconds': window[1] - window[0]}
            for n in named:
                cover = [(max(a, window[0]), min(b, window[1])) for asset, spans, _ in named[n][k]
                         if ql.cluster_of(of, asset) == c for a, b in spans]
                cover = [(a, b) for a, b in cover if b > a]
                row[n] = bk.overlap(window, cover) if cover else None
            rows.append(row)
    out = {'seed': args.seed, 'renders_checked': checked, 'plays': len(rows), 'by length': {}, 'only': {},
           'covered_seconds': {n: sum(r[n] for r in rows if r[n] is not None) for n in named},
           'wrong': wrong, 'rows': rows}
    for band, sel in (('all', rows), (f'under {SHORT_PLAY:.0f} s', [r for r in rows if r['seconds'] < SHORT_PLAY]),
                      (f'{SHORT_PLAY:.0f} s or more', [r for r in rows if r['seconds'] >= SHORT_PLAY])):
        out['by length'][band] = {'plays': len(sel), **{n: sum(r[n] is not None for r in sel) for n in named}}
    for a, b in PAIRS:
        if a in named and b in named:
            out['only'][f'{a} not {b}'] = [r for r in rows if r[a] is not None and r[b] is None]
            out['only'][f'{b} not {a}'] = [r for r in rows if r[b] is not None and r[a] is None]
    write(out, args.out)
    print(f"seed {out['seed']}: {out['plays']} plays; {out['by length']}; "
          f"seconds {({n: round(v, 1) for n, v in out['covered_seconds'].items()})}; "
          f"wrong {({n: len(w) for n, w in wrong.items()})}")
    for label, xs in out['only'].items():
        for r in xs:
            print(f"  {label}: {r['mix']} {r['asset']} ({r['seconds']:.2f} s)")


# --- whole scans of the development mixes ------------------------------------

def cmd_scans(args):
    sets = defaultdict(dict)
    for name, path in args.system:
        if name not in SYSTEMS:
            sys.exit(f'{name}: not one of {SYSTEMS}')
        with open(path) as f:
            r = json.load(f)
        s = r.get('score', r)
        made = r.get('invariant')
        if name == 'L' and made:
            sys.exit(f'{path}: not a ladder report')
        if name != 'L' and not (made and made['rule'].startswith('confident: A40 or T3-36')
                                and ('upper=pooled-3' in made['profile']) == (name == 'P2')
                                and ('refine=parabola' in made['profile']) == (name == 'P2')):
            sys.exit(f'{path}: not the configuration of {name}: {made}')
        tracks = {t['label']: t for t in s['tracks'] if t['referenced']}
        if name in sets[r['set']]:
            sys.exit(f"{r['set']}: two reports of {name}")
        sets[r['set']][name] = {
            'report': path, 'referenced': s['referenced'], 'identified': s['identified'],
            'wrong': s['wrong'], 'possible': s.get('possible'),
            'identified_labels': sorted(lb for lb, t in tracks.items() if t['identified']),
            'wrong_identifications': s.get('wrong_identifications', []),
            'labels': sorted(tracks)}
    if sorted(sets) != sorted(DEV_SETS):
        sys.exit(f'sets {sorted(sets)}, not the three development mixes')
    out = {}
    for set_name, by in sorted(sets.items()):
        if sorted(by) != sorted(SYSTEMS):
            sys.exit(f'{set_name}: systems {sorted(by)}')
        if len({tuple(v['labels']) for v in by.values()}) != 1:
            sys.exit(f'{set_name}: the reports judge different tracks')
        only = {}
        for a, b in PAIRS:
            ia, ib = set(by[a]['identified_labels']), set(by[b]['identified_labels'])
            only[f'{a} not {b}'] = sorted(ia - ib)
            only[f'{b} not {a}'] = sorted(ib - ia)
        out[set_name] = {'systems': by, 'only': only}
        print(set_name, {n: (v['identified'], v['referenced'], v['wrong']) for n, v in by.items()},
              {k: v for k, v in only.items() if v})
    write(out, args.out)


# --- UnmixDB's open half -----------------------------------------------------

def cmd_unmixdb(args):
    import unmixdb_r as ur
    import unmixdb_tables as ut
    import window_rule as wr
    truth = ut.load_truth(args.truth)
    if any(facts['set'] in ur.KEPT_SETS for facts in truth.values()):
        sys.exit('the truth names a mix of the kept half')
    lreport = ur.ql_read(args.ladder)
    if lreport.get('ladder') == 'invariant' or lreport.get('invariant'):
        sys.exit('the ladder slot holds an invariant report')
    levels = {(m['mix']['name'], i): scored['level']
              for m in lreport['mixes'] for i, scored in enumerate(m['score']['plays'], 1)}
    ladder = ut.plays_of(lreport, truth)
    found, wrong = {}, {}
    for name, (path, chains) in (('P2', args.p2), ('R', args.r)):
        report = ur.ql_read(path)
        made = report.get('invariant') or {}
        if report.get('ladder') != 'invariant':
            sys.exit(f'{name}: not a report of the invariant engine')
        profile = made.get('profile', '')
        if name == 'P2' and not (made.get('quota') == 40 and 'upper=pooled-3' in profile
                                 and 'refine=parabola' in profile):
            sys.exit(f"P2: not the pair's profile: {made}")
        if name == 'R' and made and ('upper=' in profile or made.get('quota') != 40):
            sys.exit(f'R: not quota 40 on version 0\'s points: {made}')
        # Each mix once, each play of the truth's file at its position.
        ut.plays_of(report, truth)
        chain = wr.chains(chains)
        if len(chain) != len(report['mixes']):
            sys.exit(f'{name}: {len(chain)} chain lines for {len(report["mixes"])} mixes')
        found[name], wrong[name] = ur.r_found(report, chain)
        if set(found[name]) != set(truth):
            sys.exit(f'{name}: the report does not hold exactly the truth\'s plays')
    if set(levels) != set(truth):
        sys.exit('the ladder\'s report does not hold exactly the truth\'s plays')
    found['L'] = {k: levels[k] == 'confident' for k in truth}
    wrong['L'] = ladder['wrong']
    silent = {tuple(x) for x in json.load(open(args.silent))}
    plays = []
    for key, facts in sorted(truth.items()):
        mix, position = key
        kind = 'clipped' if not facts['whole'] else ('silent' if (mix, position - 1) in silent else 'audible')
        plays.append({'mix': mix, 'position': position, 'asset': facts['asset'], 'effect': facts['effect'],
                      'timescale': facts['timescale'], 'speed': ur.speed_band(facts['speed']), 'kind': kind,
                      **{n: found[n][key] for n in SYSTEMS}})
    tables = {}
    for field in ('kind', 'effect', 'timescale', 'speed'):
        t = defaultdict(Counter)
        for p in plays:
            if field != 'kind' and p['kind'] != 'audible':
                continue
            c = t[p[field]]
            c['plays'] += 1
            for n in SYSTEMS:
                c[n] += p[n]
            for a, b in PAIRS:
                c[f'{a} not {b}'] += p[a] and not p[b]
                c[f'{b} not {a}'] += p[b] and not p[a]
        tables[field] = {k: dict(v) for k, v in sorted(t.items())}
    audible = [p for p in plays if p['kind'] == 'audible']
    out = {'plays': len(plays), 'mixes': len({p['mix'] for p in plays}), 'tables': tables,
           'wrong entries': {n: len(w) for n, w in wrong.items()},
           'P2 wrong': wrong['P2'],
           'recordings': {f'{x} not {y}': len({p['asset'] for p in audible if p[x] and not p[y]})
                          for a, b in PAIRS for x, y in ((a, b), (b, a))},
           'P2 lost against R': [p for p in audible if p['R'] and not p['P2']],
           'P2 lost against L': [p for p in audible if p['L'] and not p['P2']]}
    if args.check:
        # R and the ladder here must equal session 128's reading (0705).
        theirs = ur.ql_read(args.check)['tables']['kind']['audible']
        mine = tables['kind']['audible']
        if (theirs['R'], theirs['ladder'], theirs['only R'], theirs['only the ladder']) != \
                (mine['R'], mine['L'], mine['R not L'], mine['L not R']):
            sys.exit(f'R and the ladder differ from {args.check}: {theirs} against {mine}')
        out['checked_against'] = args.check
    write(out, args.out)
    for field, t in tables.items():
        for k, c in t.items():
            print(f'{field:9} {k:22}', {n: c.get(n, 0) for n in ['plays'] + SYSTEMS},
                  {p: c.get(p, 0) for p in ('P2 not L', 'L not P2', 'P2 not R', 'R not P2')})
    print('wrong entries', out['wrong entries'])


# --- cost --------------------------------------------------------------------

TIME_FIELDS = {'User time (seconds)': 'user_seconds', 'System time (seconds)': 'system_seconds',
               'Maximum resident set size (kbytes)': 'max_rss_kib',
               'Elapsed (wall clock) time (h:mm:ss or m:ss)': 'wall'}


def time_of(path):
    """The figures `/usr/bin/time -v` wrote to a run's log, and its exit line."""
    out = {}
    with open(path, errors='replace') as f:
        lines = f.read().splitlines()
    for line in lines:
        line = line.strip()
        for label, key in TIME_FIELDS.items():
            if line.startswith(label + ':'):
                out[key] = line.split(': ', 1)[1]
    if 'user_seconds' not in out:
        sys.exit(f'{path}: no figures of /usr/bin/time -v')
    out['cpu_seconds'] = round(float(out.pop('user_seconds')) + float(out.pop('system_seconds')), 1)
    out['max_rss_gib'] = round(int(out.pop('max_rss_kib')) / 1024 ** 2, 2)
    out['exit'] = lines[-1] if lines else None
    return out


def cmd_cost(args):
    out = {}
    for spec in args.logs:
        name, path = spec.split('=', 1)
        out[name] = {'log': path, **time_of(path)}
        print(name, out[name])
    write(out, args.out)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    sub = parser.add_subparsers(dest='command', required=True)
    p = sub.add_parser('panel')
    p.add_argument('panel')
    for name in ('--p2', '--r', '--ladder'):
        p.add_argument(name, action='append', required=True)
    p.add_argument('--digests', required=True)
    p.add_argument('--verdicts', required=True)
    p.add_argument('--same-titles', required=True)
    p.add_argument('--trial-verdicts')
    p.add_argument('--trial-same-titles')
    p.add_argument('--check', help="session 127's score of R and the ladder (needed unless --partial)")
    p.add_argument('--partial', action='store_true', help='an interim score of the lengths searched so far')
    p.add_argument('out')
    p = sub.add_parser('pieces')
    p.add_argument('plan')
    for name in ('--p2', '--r', '--ladder'):
        p.add_argument(name, required=True)
    p.add_argument('out')
    p = sub.add_parser('mixes')
    p.add_argument('--system', nargs=4, action='append', required=True,
                   metavar=('NAME', 'REPORT', 'CHAINS', 'PREFIX'))
    p.add_argument('--ladder', required=True)
    p.add_argument('--renders', nargs=2, required=True, help="R's (or the source's) and P2's copies of the mixes")
    p.add_argument('--seed', type=int, required=True)
    p.add_argument('out')
    p = sub.add_parser('scans')
    p.add_argument('--system', nargs=2, action='append', required=True, metavar=('NAME', 'REPORT'))
    p.add_argument('out')
    p = sub.add_parser('unmixdb')
    p.add_argument('truth')
    p.add_argument('--p2', nargs=2, required=True, metavar=('REPORT', 'CHAINS'))
    p.add_argument('--r', nargs=2, required=True, metavar=('REPORT', 'CHAINS'))
    p.add_argument('--ladder', required=True)
    p.add_argument('--silent', required=True)
    p.add_argument('--check', help="session 128's unmixdb_r.py output")
    p.add_argument('out')
    p = sub.add_parser('cost')
    p.add_argument('logs', nargs='+', metavar='NAME=LOG')
    p.add_argument('out')
    args = parser.parse_args(argv)
    if args.command == 'panel' and bool(args.trial_verdicts) != bool(args.trial_same_titles):
        sys.exit('--trial-verdicts and --trial-same-titles go together')
    {'panel': cmd_panel, 'pieces': cmd_pieces, 'mixes': cmd_mixes, 'scans': cmd_scans,
     'unmixdb': cmd_unmixdb, 'cost': cmd_cost}[args.command](args)


if __name__ == '__main__':
    main()
