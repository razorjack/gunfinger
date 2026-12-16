#!/usr/bin/env python3
"""Session 121: pooled steps (`--invariant-front-end pooled-3`) on new
recordings at NAS scale (docs/brief-121.md, "The NAS panel's
registration"; experiment 0634). Adapted from session 115's
`refined_panel.py` (its branch `s115-refined-new-recordings`).

`draw` draws one NAS-scale panel of the collection's own recordings by
session 109's rules (`nas_panel.draw`: clusters, eligibility, one 30 s
excerpt per cluster; the absent arm's whole cluster left out; the
relatives arm's cluster left out with its documented relatives kept),
with this session's conditions and speeds (`CONDITIONS`, `SPEEDS`).
`score` compares two invariant reports of `gunfinger-eval invariant-nas
panel` on that panel, each with its chain lines (`--chain-windows`): the
base and pooled-3, paired query by query, under the union "A58 or T3-44"
(`U`, primary), session 122's rule for quota 40 "A40 or T3-36" (`G40`)
and the run's own rule (`own`), all from the same detections.

    upper_panel.py draw --seed 2216 --present 150 --absent 300 \\
        --relatives 40 --exposed EXPOSED.json OUT
    upper_panel.py score PANEL --quota 40 --own 128 \\
        --base REPORT CHAINS --candidate REPORT CHAINS [--registered] OUT

With `--registered` the panel must be the registered file (its SHA-256)
and the bars of the registration are judged; without it every count is
printed and no bar is judged.
"""

import argparse
import hashlib
import json
import math
import os
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nas_panel as np_  # noqa: E402
import query_ledger as ql  # noqa: E402
import window_rule as wr  # noqa: E402

# Brief 121, "The NAS panel's registration": every condition but the two
# that set their own speed is played at -3.31%, which shifts the spectrum
# by 3.50 bins (a half-bin speed, `survival::HALF_BIN_SHIFTS`); `speed+3pct`
# is a clean play 3.07 bins up, key lock keeps the pitch at +5%.
CONDITIONS = ['control', 'high-pass-1khz', 'bass-kill-26db', 'low-pass-2khz', 'broadcast',
              'clipping-12db', 'beatmatched-0db', 'beatmatched--6db', 'pink-noise-snr-6db',
              'speed+3pct', 'key-lock+5pct']
SPEEDS = [-3.31]
CLEAN = ('control', 'speed+3pct')
RULES = ['U', 'G40', 'own']
# The registration's numbers (brief 121, "The NAS panel's registration").
REGISTERED_SHA256 = 'cd1dad9a5d88514798963638cdc93b435955d5c18e596fc31403af6a8811e621'
REGISTERED = {'quota': 40, 'own': 128,
              'rule': 'confident: 128 hits in 3 windows; possible: 123 hits'}
N1_POINTS = 1.0
N1_ALPHA = 0.05
N2_HIGH_PASS = 8
C_ALLOWANCE_SHARE = 0.10
C_ALLOWANCE_LEAST = 2
# Session 122's rule for quota 40 (0642): 3 windows summing to A scaled
# hits, or 3 windows of at least F scaled hits each summing to T.
G40 = {'A': 40, 'T': 36, 'F': 5, 'K': 3}


def configuration(quota, pooled):
    """The configuration text a report of this profile records (session
    112's `<design>; <profile>`), on the default range of speeds."""
    design, profile = np_.PRIMARY_CONFIGURATION.split('; ')
    design = design.replace('quota=20/s', f'quota={quota}/s')
    profile = profile.replace('quota=20/s', f'quota={quota}/s')
    if pooled:
        profile = profile.replace('q=brown/36 ', 'q=brown/36 upper=pooled-3 ')
    return f'{design}; {profile}'


def general(setting, det, quota):
    """Session 122's two clauses (its `window_rule.general`): at least 3
    windows whose hits reach A scaled hits, or at least K windows of at
    least F scaled hits each whose sum reaches T. H hits reach S scaled
    hits when 20 H >= S quota."""
    lines = det['lines']
    reaches = lambda hits, scaled: 20 * hits >= scaled * quota
    if len(lines) >= 3 and reaches(sum(lines), setting['A']):
        return True
    counted = [h for h in lines if 20 * h >= setting['F'] * quota]
    return len(counted) >= setting['K'] and reaches(sum(counted), setting['T'])


def is_blend(condition):
    return condition.startswith(('blend', 'beatmatched'))


def passes(rule, det, quota, own):
    if rule == 'own':
        return det['windows'] >= 3 and det['hits'] >= own
    if rule == 'G40':
        return general(G40, det, quota)
    if rule == 'U':
        return wr.passes('AT', 44, det, quota, None)
    raise ValueError(rule)


def cmd_draw(args):
    lengths, of, members, exposed, related = np_.load_inputs(args.exposed)
    ineligible = np_.ineligible_paths(ql.read_json(np_.CANDIDATES_0065))
    sizes = {'present': args.present, 'absent': args.absent, 'relatives': args.relatives}
    excerpts, excluded = np_.draw(args.seed, sizes, lengths, of, members, exposed, related,
                                  ineligible, set(lengths), pilot=args.pilot)
    name = f"s121-{'pilot' if args.pilot else 'panel'}-seed-{args.seed}"
    panel = {
        'name': name,
        'seed': args.seed,
        'drawn_by': 'scripts/analysis/upper_panel.py draw' + (' --pilot' if args.pilot else ''),
        'sizes': sizes,
        'conditions': CONDITIONS,
        'speeds_percent': SPEEDS,
        'excluded': excluded,
        'excerpts': excerpts,
        'design': 's121',
        'exposed_from': os.path.relpath(os.path.abspath(args.exposed), ql.ROOT),
    }
    with open(args.out, 'w') as f:
        json.dump(panel, f, indent=1, ensure_ascii=False)
        f.write('\n')
    plan = np_.query_plan(CONDITIONS, SPEEDS)
    counts = {arm: sum(1 for e in excerpts if e['arm'] == arm) for arm in ('present', 'absent', 'relatives')}
    print(f'{name}: {counts}, {len(excluded)} files left out, '
          f'{len(excerpts) * len(plan)} queries; wrote {args.out}')


def check(report, panel, digest, text, own, rule=None):
    """Refuses a report of another panel file, engine, configuration or
    rule, an index that fails the panel's audit, or queries that are not
    the panel's, each once, in render order."""
    if report.get('panel_sha256') != digest or report['panel'] != panel['name']:
        sys.exit('a report is not of this panel file')
    if report['engine'] != 'invariant' or report['configuration'] != text:
        sys.exit(f'a report is of {report["engine"]} {report["configuration"]}, not {text}')
    if not report['rule'].startswith(f'confident: {own} hits in 3 windows;'):
        sys.exit(f'a report is under {report["rule"]}, not {own} hits in 3 windows')
    if rule is not None and report['rule'] != rule:
        sys.exit(f'a report is under {report["rule"]}, not the registered {rule}')
    if report.get('conditions_searched') not in (None, panel['conditions']):
        sys.exit('a report searched part of the panel')
    audit = report['audit']
    if (audit['left_out'] != len(panel['excluded'])
            or audit['collection_loaded'] != audit['collection_expected']
            or report['indexed_assets'] != audit['collection_loaded'] + audit['corpus_loaded']):
        sys.exit(f'the index audit does not match the panel: {audit}')
    plan = np_.query_plan(panel['conditions'], panel['speeds_percent'])
    expected = [(e['number'], e['arm'], e['asset'], c, v) for e in panel['excerpts'] for c, v in plan]
    found = [(q['number'], q['arm'], q['asset'], q['condition'], q['speed_percent'])
             for q in report['queries']]
    if found != expected:
        sys.exit(f'a report does not hold the panel\'s {len(expected)} queries in order')


def rows_of(panel, report, chains, quota, own, ctx):
    """Per query key (number, condition, speed): the query's arm,
    cluster and seconds, and per rule whether it is right and its
    confident detections of another recording, by group."""
    queries = np_.joined(report, wr.chains(chains))
    np_.check_removal(panel, queries, ctx['of'], 'invariant')
    out = {}
    for q in queries:
        e = panel['excerpts'][q['number']]
        row = {'arm': q['arm'], 'cluster': e['cluster'], 'asset': e['asset'],
               'condition': q['condition'], 'speed_percent': q['speed_percent'],
               'seconds': q.get('search_seconds'), 'rules': {}}
        strongest = {'right': 0, 'other': 0, 'stranger': 0}
        for d in q['dets']:
            if d['confident'] != passes('own', d, quota, own):
                sys.exit(f'{q["render"]}: the report\'s confidence differs from {own} hits in 3 windows')
            group, via = np_.group_of(d['asset'], e, is_blend(q['condition']),
                                      ctx['of'], ctx['titles'], ctx['documented'])
            d['group'], d['via_partner'] = group, via
            if d['windows'] >= 3:
                side = 'right' if group in ('a', 'b') else 'other' if group in ('c', 'd') else None
                if side:
                    strongest[side] = max(strongest[side], d['hits'])
                if group == 'd':
                    strongest['stranger'] = max(strongest['stranger'], d['hits'])
        row['strongest'] = strongest
        for rule in RULES:
            found = [d for d in q['dets'] if passes(rule, d, quota, own)]
            row['rules'][rule] = {
                'right': any(d['group'] in ('a', 'b') for d in found),
                'other': [dict(asset=d['asset'], group=d['group'], via_partner=d['via_partner'],
                               hits=d['hits'], windows=d['windows'], lines=d['lines'])
                          for d in found if d['group'] in ('c', 'd')],
            }
        out[(q['number'], q['condition'], q['speed_percent'])] = row
    return out


def sign_test(plus, minus):
    """One-sided exact sign test: the probability of at least `plus`
    clusters of `plus + minus` moving up when each moves up or down with
    probability one half. Nominal: it treats clusters as independent,
    though a blend plays another cluster's recording as its partner."""
    n = plus + minus
    if n == 0:
        return 1.0
    return sum(math.comb(n, k) for k in range(plus, n + 1)) / 2 ** n


def compare(base, cand, keys, rule):
    """Paired over `keys`: right under each, gains (right under the
    candidate only), losses, and per cluster the net of gains less losses."""
    gains = [k for k in keys if cand[k]['rules'][rule]['right'] and not base[k]['rules'][rule]['right']]
    losses = [k for k in keys if base[k]['rules'][rule]['right'] and not cand[k]['rules'][rule]['right']]
    net = {}
    for k in gains:
        net[base[k]['cluster']] = net.get(base[k]['cluster'], 0) + 1
    for k in losses:
        net[base[k]['cluster']] = net.get(base[k]['cluster'], 0) - 1
    plus = sum(1 for v in net.values() if v > 0)
    minus = sum(1 for v in net.values() if v < 0)
    return {'queries': len(keys),
            'base_right': sum(base[k]['rules'][rule]['right'] for k in keys),
            'candidate_right': sum(cand[k]['rules'][rule]['right'] for k in keys),
            'gains': len(gains), 'losses': len(losses),
            'clusters_up': plus, 'clusters_down': minus,
            'sign_test_p': sign_test(plus, minus),
            'clusters': len({base[k]['cluster'] for k in keys})}


def pairs_of(rows, keys, rule, group):
    """The (query key, file) pairs confident under `rule` in `group`."""
    return {(k, d['asset']) for k in keys for d in rows[k]['rules'][rule]['other'] if d['group'] == group}


def errors(base, cand, keys, rule):
    """Per group (c) and (d): each system's confident query-file pairs,
    and those the candidate makes and the base does not (and the reverse)."""
    out = {}
    for g in ('c', 'd'):
        b, c = pairs_of(base, keys, rule, g), pairs_of(cand, keys, rule, g)
        out[g] = {'base': len(b), 'candidate': len(c),
                  'candidate_only': sorted(c - b), 'base_only': sorted(b - c),
                  'queries_base': len({k for k, _ in b}), 'queries_candidate': len({k for k, _ in c})}
    return out


def c_allowance(base_pairs):
    """max(2, 10% of the base's pairs), not rounded (0634)."""
    return max(C_ALLOWANCE_LEAST, C_ALLOWANCE_SHARE * base_pairs)


def nearest_rank(values, share):
    """The nearest-rank quantile of `values` at `share` (0 when empty)."""
    values = sorted(values)
    return values[max(0, math.ceil(share * len(values)) - 1)] if values else 0


def strangers(rows, keys_by):
    """N5's two numbers for one system: the 99th percentile over absent
    queries of the strongest group (d) detection's hits in 3 windows or
    more (0 when none), and the median over present clean queries of the
    strongest right detection's hits in 3 windows or more (0 when none)."""
    clean = [rows[k]['strongest']['right'] for k in keys_by['present_clean']]
    return (nearest_rank([rows[k]['strongest']['stranger'] for k in keys_by['absent']], 0.99),
            statistics.median(clean) if clean else 0)


def bars(base, cand, keys_by, rule='U'):
    """The registration's bars N1-N6 under `rule` (brief 121)."""
    n1 = compare(base, cand, keys_by['present_damaged'], rule)
    need = math.ceil(N1_POINTS / 100.0 * n1['queries'] - 1e-9)
    n1_net = n1['candidate_right'] - n1['base_right']
    n2 = compare(base, cand, [k for k in keys_by['present'] if k[1] == 'high-pass-1khz'], rule)
    n2_net = n2['candidate_right'] - n2['base_right']
    n3 = compare(base, cand, keys_by['present_clean'], rule)
    every = keys_by['present'] + keys_by['absent'] + keys_by['relatives']
    e = errors(base, cand, every, rule)
    c_net = e['c']['candidate'] - e['c']['base']
    (sb, tb), (sc, tc) = strangers(base, keys_by), strangers(cand, keys_by)
    return {
        'N1_damaged_net_and_clusters': {
            'value': {'net': n1_net, 'needed': need, 'sign_test_p': n1['sign_test_p'],
                      'clusters_up': n1['clusters_up'], 'clusters_down': n1['clusters_down']},
            'bar': f'net >= {need} ({N1_POINTS} point of {n1["queries"]}) and p <= {N1_ALPHA}',
            'holds': n1_net >= need and n1['sign_test_p'] <= N1_ALPHA},
        'N2_high_pass_net': {'value': n2_net, 'bar': f'>= {N2_HIGH_PASS}', 'holds': n2_net >= N2_HIGH_PASS},
        'N3_clean_net': {'value': n3['candidate_right'] - n3['base_right'], 'bar': '>= 0',
                         'holds': n3['candidate_right'] >= n3['base_right']},
        'N4_new_unresolved_pairs': {'value': len(e['d']['candidate_only']), 'bar': '0',
                                    'holds': not e['d']['candidate_only'],
                                    'named': e['d']['candidate_only']},
        'N5_strangers_rise_no_more_than_answers': {
            'value': {'strangers_p99': {'base': sb, 'candidate': sc},
                      'clean_right_median': {'base': tb, 'candidate': tc}},
            'bar': 'candidate p99 / base p99 <= candidate median / base median, or p99 not above the base\'s',
            'holds': sc <= sb or (tb > 0 and sc * tb <= sb * tc)},
        'N6_related_pairs_net': {'value': c_net, 'bar': f'<= {c_allowance(e["c"]["base"])}',
                                 'holds': c_net <= c_allowance(e['c']['base'])},
    }


def keys_by_part(rows):
    keys = sorted(rows, key=lambda k: (k[0], CONDITIONS.index(k[1]) if k[1] in CONDITIONS else 99, k[2]))
    present = [k for k in keys if rows[k]['arm'] == 'present']
    return {
        'present': present,
        'absent': [k for k in keys if rows[k]['arm'] == 'absent'],
        'relatives': [k for k in keys if rows[k]['arm'] == 'relatives'],
        'present_damaged': [k for k in present if rows[k]['condition'] not in CLEAN],
        'present_clean': [k for k in present if rows[k]['condition'] in CLEAN],
    }


def ratio(rows, present, every):
    """Reported only (the session's file): the weakest right answer (the
    smallest, over present queries with one, of the strongest right
    detection's hits in 3 windows), the strongest detection of another
    recording (groups c and d, 3 windows) over every query, their ratio,
    both queries, and the present queries without a right detection in 3
    windows."""
    rights = [(rows[k]['strongest']['right'], k) for k in present if rows[k]['strongest']['right']]
    others = [(rows[k]['strongest']['other'], k) for k in every if rows[k]['strongest']['other']]
    weakest = min(rights) if rights else None
    strongest = max(others) if others else None
    return {'weakest_right': weakest, 'strongest_other': strongest,
            'ratio': weakest[0] / strongest[0] if weakest and strongest else None,
            'present_without_a_right_detection': len(present) - len(rights)}


def tables(base, cand, keys_by, rules):
    out = {}
    for rule in rules:
        by_condition = {}
        for condition in CONDITIONS:
            for speed in sorted({k[2] for k in keys_by['present'] if k[1] == condition}):
                keys = [k for k in keys_by['present'] if k[1] == condition and k[2] == speed]
                by_condition[f'{condition} {speed:+g}%'] = compare(base, cand, keys, rule)
        damaged = compare(base, cand, keys_by['present_damaged'], rule)
        clean = compare(base, cand, keys_by['present_clean'], rule)
        every = keys_by['present'] + keys_by['absent'] + keys_by['relatives']
        out[rule] = {'by_condition': by_condition, 'damaged': damaged, 'clean': clean,
                     'errors': errors(base, cand, every, rule),
                     'errors_present': errors(base, cand, keys_by['present'], rule),
                     'errors_absent': errors(base, cand, keys_by['absent'], rule),
                     'errors_relatives': errors(base, cand, keys_by['relatives'], rule)}
    return out


def seconds(rows, keys):
    values = [rows[k]['seconds'] for k in keys if rows[k]['seconds'] is not None]
    return sum(values) / len(values) if values else None


def cmd_score(args):
    panel = ql.read_json(args.panel)
    with open(args.panel, 'rb') as f:
        digest = hashlib.sha256(f.read()).hexdigest()
    if args.registered and digest != REGISTERED_SHA256:
        sys.exit(f'{args.panel} is not the registered panel (SHA-256 {digest})')
    if args.registered and (args.quota, args.own) != (REGISTERED['quota'], REGISTERED['own']):
        sys.exit(f'the registered comparison is at quota {REGISTERED["quota"]} under {REGISTERED["own"]} hits')
    of, _ = ql.load_clusters([os.path.join(ql.ROOT, p) for p in ql.CLUSTER_FILES])
    ctx = {'of': of,
           'titles': np_.cluster_links(np_.same_title_pairs(np_.SAME_TITLES), of),
           'documented': np_.cluster_links([(a, b) for label, a, b, _ in ql.verdict_lines(np_.VERDICTS)
                                            if label == 'different'], of)}
    systems = {}
    reports = {}
    for name, (report_path, chains), pooled in (('base', args.base, False),
                                                ('candidate', args.candidate, True)):
        report = ql.read_json(report_path)
        check(report, panel, digest, configuration(args.quota, pooled), args.own,
              REGISTERED['rule'] if args.registered else None)
        systems[name] = rows_of(panel, report, chains, args.quota, args.own, ctx)
        reports[name] = report
    base, cand = systems['base'], systems['candidate']
    # A collection limited with --collection-files writes below
    # collection-files-<count>-<digest of the paths> (brief 121): both
    # reports must come from one list, or both from the whole collection.
    limits = [[part for part in os.path.normpath(path).split(os.sep) if part.startswith('collection-files-')]
              for path, _ in (args.base, args.candidate)]
    if limits[0] != limits[1]:
        sys.exit(f'the two reports index other lists of files: {limits[0]} against {limits[1]}')
    if sorted(base) != sorted(cand):
        sys.exit('the two reports hold other queries')
    if (reports['base']['audit'] != reports['candidate']['audit']
            or reports['base']['indexed_assets'] != reports['candidate']['indexed_assets']):
        sys.exit('the two indexes hold other files: '
                 f'{reports["base"]["audit"]} against {reports["candidate"]["audit"]}')
    renders = [{(q['number'], q['condition'], q['speed_percent']): q['render'] for q in r['queries']}
               for r in (reports['base'], reports['candidate'])]
    other = [k for k in renders[0] if renders[0][k] != renders[1].get(k)]
    if other:
        sys.exit(f'the two reports searched other renders, first for query {other[0]}')
    keys_by = keys_by_part(base)
    out = {
        'panel': panel['name'], 'panel_sha256': digest,
        'quota': args.quota, 'own': args.own,
        'clusters': {arm: len({base[k]['cluster'] for k in keys_by[arm]})
                     for arm in ('present', 'absent', 'relatives')},
        'queries': {part: len(keys) for part, keys in keys_by.items()},
        'audit': {name: r['audit'] for name, r in reports.items()},
        'collection_files': limits[0][0] if limits[0] else None,
        'tables': tables(base, cand, keys_by, RULES),
        'bars': {rule: bars(base, cand, keys_by, rule) for rule in RULES} if args.registered else None,
        'seconds_per_query': {name: {arm: seconds(rows, keys_by[arm]) for arm in ('present', 'absent', 'relatives')}
                              for name, rows in systems.items()},
        'index_build_seconds': {name: r.get('index_build_seconds') for name, r in reports.items()},
        'ratio_reported_only': {name: ratio(rows, keys_by['present'],
                                            keys_by['present'] + keys_by['absent'] + keys_by['relatives'])
                                for name, rows in systems.items()},
        'without_blends_reported_only': {
            rule: compare(base, cand, [k for k in keys_by['present_damaged'] if not is_blend(k[1])], rule)
            for rule in RULES},
    }
    with open(args.out, 'w') as f:
        json.dump(out, f, indent=1, ensure_ascii=False, default=list)
        f.write('\n')
    print_summary(out)


def print_summary(out):
    print(f"panel {out['panel']}; quota {out['quota']}, own rule {out['own']}; clusters {out['clusters']}; "
          f"queries {out['queries']}")
    for rule, t in out['tables'].items():
        label = f"R{out['own']}" if rule == 'own' else rule
        print(f'{label}: condition, base right, candidate right, gains, losses, clusters up/down')
        for name, c in list(t['by_condition'].items()) + [('damaged', t['damaged']), ('clean', t['clean'])]:
            print(f"  {name:28} {c['base_right']:5} {c['candidate_right']:5} +{c['gains']:<4} -{c['losses']:<4} "
                  f"{c['clusters_up']}/{c['clusters_down']} (p {c['sign_test_p']:.4f}) of {c['queries']}")
        for part in ('errors_present', 'errors_absent', 'errors_relatives'):
            e = t[part]
            print(f"  {part}: (c) base {e['c']['base']} candidate {e['c']['candidate']} "
                  f"(candidate only {len(e['c']['candidate_only'])}, base only {len(e['c']['base_only'])}); "
                  f"(d) base {e['d']['base']} candidate {e['d']['candidate']} "
                  f"(candidate only {len(e['d']['candidate_only'])}, base only {len(e['d']['base_only'])})")
    for rule, b in (out['bars'] or {}).items():
        label = f"R{out['own']}" if rule == 'own' else rule
        for k, v in b.items():
            print(f"  {label} bar {k}: {v['value']} ({v['bar']}): {'holds' if v['holds'] else 'FAILS'}"
                  f"{' (primary)' if rule == 'U' else ' (G40: judged beside)' if rule == 'G40' else ' (counted, decides nothing)'}")
    print(f"seconds per query {out['seconds_per_query']}; index build {out['index_build_seconds']}")
    for rule, c in out['without_blends_reported_only'].items():
        print(f"  without the blends, {rule}: base {c['base_right']} candidate {c['candidate_right']} "
              f"+{c['gains']} -{c['losses']}, clusters {c['clusters_up']}/{c['clusters_down']} "
              f"(nominal p {c['sign_test_p']:.4f}) of {c['queries']}")
    print(f"ratio, reported only: {out['ratio_reported_only']}")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest='command', required=True)
    p = sub.add_parser('draw')
    p.add_argument('--seed', type=int, required=True)
    p.add_argument('--present', type=int, required=True)
    p.add_argument('--absent', type=int, required=True)
    p.add_argument('--relatives', type=int, required=True)
    p.add_argument('--exposed', required=True)
    p.add_argument('--pilot', action='store_true')
    p.add_argument('out')
    p = sub.add_parser('score')
    p.add_argument('panel')
    p.add_argument('--quota', type=int, required=True)
    p.add_argument('--own', type=int, required=True)
    p.add_argument('--base', nargs=2, required=True, metavar=('REPORT', 'CHAINS'))
    p.add_argument('--candidate', nargs=2, required=True, metavar=('REPORT', 'CHAINS'))
    p.add_argument('--registered', action='store_true')
    p.add_argument('out')
    args = parser.parse_args(argv)
    {'draw': cmd_draw, 'score': cmd_score}[args.command](args)


if __name__ == '__main__':
    main()
