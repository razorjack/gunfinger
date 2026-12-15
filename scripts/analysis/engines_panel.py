#!/usr/bin/env python3
"""Session 114: where each engine wins on new recordings, against a ladder
of the same range (docs/brief-114.md, "The registration").

Scores the reports of `gunfinger-eval invariant-nas panel` on one panel of
present recordings, by family of conditions and system:

- `inv`: version 1 on the default range (the inside conditions), its
  chain lines beside, under R50, A58 and U ("A58 or T3-44");
- `wide`: version 1 on 0.80..1.30 (every condition), the same rules;
- `ladder`: the ladder's default matcher (82 rungs);
- `x55`: the ladder with 55 extra rungs past either end (0.70..1.30,
  302 rungs), on the conditions its report lists.

A query is right under a system when it makes a confident detection of
group (a) or (b) (session 109's groups, `nas_panel.group_of`; on a
blend the partner's recording is `partner`, neither right nor wrong).

    engines_panel.py PANEL --inv REPORT CHAINS --wide REPORT CHAINS \\
        --ladder REPORT --x55 REPORT [--x55-inside REPORT] [--pilot] OUT

Without `--pilot` the panel must be the registered one (its SHA-256).
"""

import argparse
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nas_panel as np_  # noqa: E402
import query_ledger as ql  # noqa: E402
import window_rule as wr  # noqa: E402

RULES = ['R50', 'A58', 'U']
INSIDE = ['control', 'pitch-ride-2pct', 'pink-noise-snr-0db', 'beatmatched-0db',
          'beatmatched--6db', 'needle-skip-2s', 'key-lock-5pct', 'key-lock+5pct']
BEYOND_TURNTABLE = ['speed-15pct', 'speed-10pct', 'speed+10pct', 'speed+15pct']
BEYOND_KEY_LOCK = ['key-lock-15pct', 'key-lock-10pct', 'key-lock+10pct', 'key-lock+15pct']
FAMILIES = {
    'control': ['control'],
    'pitch ride': ['pitch-ride-2pct'],
    'noise 0 dB': ['pink-noise-snr-0db'],
    'blend 0 dB': ['beatmatched-0db'],
    'blend -6 dB': ['beatmatched--6db'],
    'key lock inside': ['key-lock-5pct', 'key-lock+5pct'],
    'needle skip': ['needle-skip-2s'],
    'turntable beyond': BEYOND_TURNTABLE,
    'key lock beyond': BEYOND_KEY_LOCK,
}
BEYOND = BEYOND_TURNTABLE + BEYOND_KEY_LOCK
# The registration (brief 114): per family, the predicted direction of
# U against the ladder of the same range, from the record. `level`
# predicts a difference under the margin.
PREDICTIONS = {
    'control': 'level',
    'pitch ride': 'invariant',
    'noise 0 dB': 'invariant',
    'blend 0 dB': 'ladder',
    'blend -6 dB': 'invariant',
    'key lock inside': 'level',
    'needle skip': 'ladder',
    'turntable beyond': 'ladder',
    'key lock beyond': 'level',
}
COMPARISONS_INSIDE = [('inv:U', 'ladder'), ('wide:U', 'x55')]
COMPARISONS_BEYOND = [('wide:U', 'x55'), ('wide:U', 'ladder')]
MARGIN = 2.0
REGISTERED_SHA256 = 'a8b0886f1694320c99cd5504cc17c1eb51126fa2fc35e927931296645448a79a'
RULES_TEXT = {'invariant': 'confident: 50 hits in 3 windows; possible: 45 hits',
              'ladder': 'confident: 240 hits in 3 windows; possible: 60 hits'}
# The secondary search of D7: the extended ladder on these inside
# conditions, in a report of its own.
X55_INSIDE = ['pitch-ride-2pct', 'pink-noise-snr-0db', 'beatmatched-0db', 'beatmatched--6db']
X55_RUNGS = ('ladder=0.92..1.08/0.004; extra-rungs=55 (past either end); '
             'turntable 151 rungs 0.700..1.300; key lock 151 rungs 0.700..1.300')


def is_blend(condition):
    return condition.startswith(('blend', 'beatmatched'))


def plan(panel):
    """(number, condition, speed) of every query of the panel, in render
    order."""
    queries = np_.query_plan(panel['conditions'], panel['speeds_percent'])
    return [(e['number'], c, v) for e in panel['excerpts'] for c, v in queries]


def check(report, panel, digest, engine, configuration, conditions, rungs=None):
    """Refuses a report of another panel file, engine, configuration,
    rungs or set of conditions, or one whose queries are not the panel's
    queries of those conditions, each once, in render order."""
    name = f'{engine} {configuration}'
    if report.get('panel_sha256') != digest or report['panel'] != panel['name']:
        sys.exit(f'{name}: the report is not of this panel file')
    if report['engine'] != engine or report['configuration'] != configuration:
        sys.exit(f'{name}: the report is of {report["engine"]} {report["configuration"]}')
    if report['rule'] != RULES_TEXT[engine]:
        sys.exit(f'{name}: rule {report["rule"]}')
    audit = report['audit']
    if (audit['left_out'] != 0 or audit['collection_loaded'] != audit['collection_expected']
            or report['indexed_assets'] != audit['collection_loaded'] + audit['corpus_loaded']):
        sys.exit(f'{name}: the index audit does not match a whole index: {audit}')
    if report.get('rungs') != rungs:
        sys.exit(f'{name}: rungs {report.get("rungs")}, not {rungs}')
    searched = report.get('conditions_searched')
    if (searched or panel['conditions']) != conditions:
        sys.exit(f'{name}: searched {searched}, not {conditions}')
    expected = [q for q in plan(panel) if q[1] in conditions]
    found = [(q['number'], q['condition'], q['speed_percent']) for q in report['queries']]
    if found != expected:
        sys.exit(f'{name}: the queries are not the panel\'s {len(expected)} in order')
    excerpts = panel['excerpts']
    if any(q['arm'] != 'present' or q['asset'] != excerpts[q['number']]['asset']
           for q in report['queries']):
        sys.exit(f'{name}: a query of another arm or file')
    if any(q.get('search_seconds') is None for q in report['queries']):
        sys.exit(f'{name}: a query without its seconds')


def invariant_rows(report, chains):
    queries = np_.joined(report, wr.chains(chains))
    for q in queries:
        for d in q['dets']:
            if d['confident'] != np_.passes('R50', d):
                sys.exit(f'{q["render"]}: the report\'s confidence differs from 50 hits in 3 windows')
    return queries


def judged(panel, queries, rule, ctx, witness=None):
    """Per query (number, condition, speed): right, and the confident
    detections of another recording by group."""
    excerpts = panel['excerpts']
    out = {}
    for q in queries:
        e = excerpts[q['number']]
        found = []
        for d in q['dets']:
            if not rule(d):
                continue
            group, via_partner = np_.group_of(d['asset'], e, is_blend(q['condition']),
                                              ctx['of'], ctx['titles'], ctx['documented'])
            found.append(dict(asset=d['asset'], group=group, via_partner=via_partner,
                              hits=d['hits'], windows=d['windows'],
                              ladder=(witness or {}).get((q['render'], d['asset']))))
        out[(q['number'], q['condition'], q['speed_percent'])] = dict(
            cluster=e['cluster'], asset=e['asset'], render=q['render'],
            seconds=q.get('search_seconds'),
            right=any(f['group'] in ('a', 'b') for f in found), found=found)
    return out


def family_of(condition):
    for family, conditions in FAMILIES.items():
        if condition in conditions:
            return family
    raise ValueError(condition)


def tally(rows, keys):
    """Right answers and clusters with at least one right answer, of the
    queries `keys` that the system searched (None when it searched none)."""
    have = [k for k in keys if k in rows]
    if not have:
        return None
    if len(have) != len(keys):
        sys.exit(f'a system searched part of a family ({len(have)} of {len(keys)} queries)')
    right = [k for k in have if rows[k]['right']]
    per_cluster = {}
    for k in have:
        per_cluster.setdefault(rows[k]['cluster'], [0, 0])
        per_cluster[rows[k]['cluster']][0] += rows[k]['right']
        per_cluster[rows[k]['cluster']][1] += 1
    spread = {}
    for got, of in per_cluster.values():
        spread[f'{got} of {of}'] = spread.get(f'{got} of {of}', 0) + 1
    return {'queries': len(have), 'right': len(right),
            'clusters': len(per_cluster),
            'clusters_right': len({rows[k]['cluster'] for k in right}),
            'clusters_by_right_answers': dict(sorted(spread.items()))}


def compare(a_rows, b_rows, keys):
    """Paired, per query and per cluster: gains of `a` over `b` (right
    under a, not under b), losses, and the difference in points of the
    family's queries; clusters where a answers more of the family's
    queries, fewer, or as many."""
    if not all(k in a_rows and k in b_rows for k in keys):
        return None
    gains = [k for k in keys if a_rows[k]['right'] and not b_rows[k]['right']]
    losses = [k for k in keys if b_rows[k]['right'] and not a_rows[k]['right']]
    per_cluster = {}
    for k in keys:
        c = a_rows[k]['cluster']
        x = per_cluster.setdefault(c, [0, 0])
        x[0] += a_rows[k]['right']
        x[1] += b_rows[k]['right']
    either = [k for k in keys if a_rows[k]['right'] or b_rows[k]['right']]
    return {
        'queries': len(keys),
        'gains': len(gains), 'losses': len(losses),
        'ceiling': len(either),
        'ceiling_clusters': len({a_rows[k]['cluster'] for k in either}),
        'points': 100.0 * (len(gains) - len(losses)) / len(keys),
        'gain_clusters': len({a_rows[k]['cluster'] for k in gains}),
        'loss_clusters': len({a_rows[k]['cluster'] for k in losses}),
        'clusters_ahead': sum(1 for x in per_cluster.values() if x[0] > x[1]),
        'clusters_behind': sum(1 for x in per_cluster.values() if x[0] < x[1]),
        'clusters_level': sum(1 for x in per_cluster.values() if x[0] == x[1]),
        'gained': [list(k) for k in gains], 'lost': [list(k) for k in losses],
    }


def verdict(prediction, points):
    """Confirmed, not shown or reversed, by the registered margin."""
    if prediction == 'level':
        if abs(points) < MARGIN:
            return 'confirmed (no difference shown, as predicted)'
        return 'reversed (invariant ahead)' if points > 0 else 'reversed (ladder ahead)'
    sign = 1 if prediction == 'invariant' else -1
    if sign * points >= MARGIN:
        return 'confirmed'
    if sign * points <= -MARGIN:
        return 'reversed'
    return 'not shown (no difference shown)'


def errors(rows):
    """Confident detections of another recording by group, with queries
    and clusters, and every group (c) and (d) detection by name."""
    out = {}
    for g in ('a', 'b', 'c', 'd', 'partner'):
        hits = [(k, r, f) for k, r in rows.items() for f in r['found'] if f['group'] == g]
        out[g] = {'detections': len(hits), 'queries': len({k for k, _, _ in hits}),
                  'clusters': len({r['cluster'] for _, r, _ in hits})}
    out['named'] = [dict(number=k[0], condition=k[1], speed_percent=k[2], played=r['asset'],
                         **f)
                    for k, r in rows.items() for f in r['found'] if f['group'] in ('c', 'd')]
    return out


def seconds(rows, keys=None):
    xs = [r['seconds'] for k, r in rows.items() if keys is None or k in keys]
    if any(x is None for x in xs):
        sys.exit('a query without its seconds')
    return {'queries': len(xs), 'mean': sum(xs) / len(xs) if xs else None}


def render_digests(renders):
    """SHA-256 of every render searched, as found when scoring, and one
    digest over them all in render order."""
    root = np_.ROOT
    each = {}
    for k, path in sorted(renders.items()):
        with open(os.path.join(root, path), 'rb') as f:
            each['|'.join(map(str, k))] = hashlib.sha256(f.read()).hexdigest()
    whole = hashlib.sha256(''.join(each.values()).encode()).hexdigest()
    return {'renders': len(each), 'over_all': whole}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('panel')
    parser.add_argument('--inv', nargs=2, required=True, metavar=('REPORT', 'CHAINS'))
    parser.add_argument('--wide', nargs=2, required=True, metavar=('REPORT', 'CHAINS'))
    parser.add_argument('--ladder', required=True)
    parser.add_argument('--x55', required=True)
    parser.add_argument('--x55-conditions', default='all', choices=['all', 'beyond'],
                        help='the conditions the extended ladder searched (the cut)')
    parser.add_argument('--x55-inside', help="D7's secondary report of the extended ladder")
    parser.add_argument('--pilot', action='store_true',
                        help='score another panel of the same design (no registered digest)')
    parser.add_argument('out')
    args = parser.parse_args(argv)

    panel = ql.read_json(args.panel)
    with open(args.panel, 'rb') as f:
        digest = hashlib.sha256(f.read()).hexdigest()
    if not args.pilot and digest != REGISTERED_SHA256:
        sys.exit('the panel is not the registered one; --pilot scores another')
    if panel['conditions'] != INSIDE + BEYOND or panel['speeds_percent'] != [-5.0, 3.0]:
        sys.exit('the panel is not of session 114\'s design')
    if any(e['arm'] != 'present' for e in panel['excerpts']) or panel['excluded']:
        sys.exit('the panel holds an arm other than present')
    of, _ = ql.load_clusters([os.path.join(np_.ROOT, p) for p in ql.CLUSTER_FILES])
    ctx = {'of': of,
           'titles': np_.cluster_links(np_.same_title_pairs(np_.SAME_TITLES), of),
           'documented': np_.cluster_links([(a, b) for label, a, b, _ in
                                            ql.verdict_lines(np_.VERDICTS)
                                            if label == 'different'], of)}

    np_.CONFIG.update(np_.PRIMARY)
    default_text = np_.expected_configuration()
    np_.CONFIG['speeds'] = '0.80..1.30'
    wide_text = np_.expected_configuration()
    np_.CONFIG.update(np_.PRIMARY)

    reports = {}
    inv = ql.read_json(args.inv[0])
    check(inv, panel, digest, 'invariant', default_text, INSIDE)
    wide = ql.read_json(args.wide[0])
    check(wide, panel, digest, 'invariant', wide_text, panel['conditions'])
    lad = ql.read_json(args.ladder)
    check(lad, panel, digest, 'ladder', 'default', panel['conditions'])
    x55 = ql.read_json(args.x55)
    x55_conditions = panel['conditions'] if args.x55_conditions == 'all' else BEYOND
    check(x55, panel, digest, 'ladder', 'default', x55_conditions, rungs=X55_RUNGS)
    named = [('inv', inv), ('wide', wide), ('ladder', lad), ('x55', x55)]
    if args.x55_inside:
        if args.x55_conditions != 'beyond':
            sys.exit('--x55-inside goes with --x55-conditions beyond')
        x55_inside = ql.read_json(args.x55_inside)
        check(x55_inside, panel, digest, 'ladder', 'default', X55_INSIDE, rungs=X55_RUNGS)
        named.append(('x55-inside', x55_inside))

    renders = {}
    for name, report in named:
        for q in report['queries']:
            k = (q['number'], q['condition'], q['speed_percent'])
            if renders.setdefault(k, q['render']) != q['render']:
                sys.exit(f'{name} searched another render for {k}')
        reports[name] = report

    lad_rows = np_.ladder_queries(lad)
    x55_rows = np_.ladder_queries(x55)
    if args.x55_inside:
        x55_rows += np_.ladder_queries(reports['x55-inside'])
    witness = {}
    for q in lad_rows:
        for d in q['dets']:
            key = (q['render'], d['asset'])
            witness[key] = max(witness.get(key, 0), d['hits'])
    systems = {}
    for name, (report, chains) in (('inv', (inv, args.inv[1])), ('wide', (wide, args.wide[1]))):
        rows = invariant_rows(report, chains)
        for r in RULES:
            systems[f'{name}:{r}'] = judged(panel, rows, lambda d, r=r: np_.passes(r, d), ctx, witness)
    systems['ladder'] = judged(panel, lad_rows, lambda d: d['confident'], ctx)
    systems['x55'] = judged(panel, x55_rows, lambda d: d['confident'], ctx)

    all_keys = plan(panel)
    by_family = {f: [k for k in all_keys if k[1] in cs] for f, cs in FAMILIES.items()}
    table = {f: {s: tally(rows, keys) for s, rows in systems.items()}
             for f, keys in by_family.items()}

    # Pooled over whichever systems searched the query: the invariant
    # engine's answers under U on either range, the ladder's under either
    # ladder. The judged pairs carry their own gains, losses and ceiling.
    only = {}
    for f, keys in by_family.items():
        inv_right = {k for k in keys for s in ('inv:U', 'wide:U')
                     if k in systems[s] and systems[s][k]['right']}
        lad_right = {k for k in keys for s in ('ladder', 'x55')
                     if k in systems[s] and systems[s][k]['right']}
        cluster = {k: systems['ladder'][k]['cluster'] for k in keys}
        only[f] = {
            'queries': len(keys),
            'invariant_only': len(inv_right - lad_right),
            'invariant_only_clusters': len({cluster[k] for k in inv_right - lad_right}),
            'ladder_only': len(lad_right - inv_right),
            'ladder_only_clusters': len({cluster[k] for k in lad_right - inv_right}),
            'ceiling': len(inv_right | lad_right),
            'ceiling_clusters': len({cluster[k] for k in inv_right | lad_right}),
        }

    judgements = {}
    for f, keys in by_family.items():
        pairs = COMPARISONS_BEYOND if f.endswith('beyond') else COMPARISONS_INSIDE
        judgements[f] = []
        for i, (a, b) in enumerate(pairs):
            c = compare(systems[a], systems[b], keys)
            if c is None:
                judgements[f].append({'invariant': a, 'ladder': b, 'searched': False})
                continue
            prediction = 'invariant' if (f.endswith('beyond') and b == 'ladder') else PREDICTIONS[f]
            judgements[f].append(dict(invariant=a, ladder=b, searched=True, prediction=prediction,
                                      primary=(i == 0), verdict=verdict(prediction, c['points']),
                                      secondary_run=(b == 'x55' and f in ('pitch ride', 'noise 0 dB',
                                                                          'blend 0 dB', 'blend -6 dB')),
                                      **c))

    out = {
        'panel': panel['name'],
        'panel_sha256': digest,
        'excerpts': len(panel['excerpts']),
        'clusters': len({e['cluster'] for e in panel['excerpts']}),
        'searched': {name: {'configuration': r['configuration'], 'rule': r['rule'],
                            'rungs': r.get('rungs'),
                            'conditions': r.get('conditions_searched') or panel['conditions'],
                            'queries': len(r['queries']), 'indexed_assets': r['indexed_assets'],
                            'index_build_seconds': r['index_build_seconds'],
                            'mean_search_seconds': r['mean_search_seconds'],
                            'audit': r['audit']}
                     for name, r in reports.items()},
        'table': table,
        'judgements': judgements,
        'only_one_engine_pooled': only,
        'render_sha256': render_digests(renders),
        'errors': {s: errors(rows) for s, rows in systems.items()},
        'seconds': {s: {'all': seconds(systems[s]),
                        'inside': seconds(systems[s], {k for k in all_keys if k[1] in INSIDE}),
                        'beyond': seconds(systems[s], {k for k in all_keys if k[1] in BEYOND})}
                    for s in ('inv:U', 'wide:U', 'ladder', 'x55')},
    }
    with open(args.out, 'w') as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
        f.write('\n')
    print_summary(out)


def print_summary(out):
    print(f"panel {out['panel']}: {out['excerpts']} excerpts in {out['clusters']} clusters")
    for name, s in out['searched'].items():
        print(f"  {name}: {s['queries']} queries, {s['mean_search_seconds']:.2f} s each; "
              f"{s['rungs'] or s['configuration'][-60:]}")
    systems = ['inv:R50', 'inv:A58', 'inv:U', 'wide:R50', 'wide:A58', 'wide:U', 'ladder', 'x55']
    print('family'.ljust(18) + ''.join(s.rjust(10) for s in systems))
    for f, row in out['table'].items():
        cells = []
        for s in systems:
            t = row[s]
            cells.append('-'.rjust(10) if t is None else f"{t['right']}/{t['queries']}".rjust(10))
        print(f.ljust(18) + ''.join(cells))
    for f, js in out['judgements'].items():
        for j in js:
            if not j['searched']:
                print(f"  {f}: {j['invariant']} against {j['ladder']}: not searched")
                continue
            print(f"  {f}: {j['invariant']} against {j['ladder']}: +{j['gains']} -{j['losses']} "
                  f"({j['points']:+.2f} points; clusters ahead {j['clusters_ahead']}, behind "
                  f"{j['clusters_behind']}; ceiling {j['ceiling']}); predicted {j['prediction']}: "
                  f"{j['verdict']}{' (secondary run)' if j['secondary_run'] else ''}")
    for f, o in out['only_one_engine_pooled'].items():
        print(f"  {f}: invariant only {o['invariant_only']} ({o['invariant_only_clusters']} clusters), "
              f"ladder only {o['ladder_only']} ({o['ladder_only_clusters']}), ceiling {o['ceiling']} of {o['queries']}")
    for s, e in out['errors'].items():
        print(f"  {s}: a {e['a']['detections']}, b {e['b']['detections']}, c {e['c']['detections']}, d {e['d']['detections']} "
              f"({e['d']['clusters']} clusters), partner {e['partner']['detections']}")
    for s, x in out['seconds'].items():
        print(f"  {s}: " + ', '.join(f"{k} {v['mean']:.2f} s of {v['queries']}" for k, v in x.items()
                                      if v['mean'] is not None))


if __name__ == '__main__':
    main()
