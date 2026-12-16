#!/usr/bin/env python3
"""Session 115: refined event points registered again on new recordings
(docs/brief-115.md, "The registration").

`draw` draws one NAS-scale panel of the collection's own recordings by
session 109's rules (`nas_panel.draw`: clusters, eligibility, one 30 s
excerpt per cluster, the absent arm's whole cluster left out), with
this session's conditions and speeds (`CONDITIONS`, `SPEEDS`). `score`
compares two invariant reports of `gunfinger-eval invariant-nas panel`
on that panel, each with its chain lines (`--chain-windows`): the base
and the candidate, paired query by query, under the union "A58 or
T3-44" (`U`, the primary rule), A58 and the hit threshold supplied
with `--own` (`R<own>`), all from the same detections.

    refined_panel.py draw --seed 2150 --present 200 --absent 300 \\
        --exposed EXPOSED.json OUT
    refined_panel.py draw --pilot --seed 2159 --present 6 --absent 6 \\
        --exposed LEDGER.json OUT
    refined_panel.py score PANEL --quota 40 --own 128 \\
        --base REPORT CHAINS --candidate REPORT CHAINS [--registered] OUT
    refined_panel.py shared WORK CHAIN_DIR --variant NAME --quota 40 --own 100

`shared` counts, on the shared panels' development halves with the
played file left out, the queries on which a detection of a related
version is confident under each rule, as `window_rule.py`'s protocol
rows count them (0542), from a work directory's two shared reports and
the chain lines beside them.

With `--registered` the panel must be the registered file (its SHA-256)
and the bars of the registration are judged; without it every count is
printed and no bar is judged (pilots and the secondary comparison).
"""

import argparse
import hashlib
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nas_panel as np_  # noqa: E402
import query_ledger as ql  # noqa: E402
import window_rule as wr  # noqa: E402

# Brief 115, D4: `robust`'s recipes under their names. Every condition but
# key lock is played at each panel speed: -3.31% shifts the spectrum by
# 3.50 bins (a half-bin speed, `survival::HALF_BIN_SHIFTS`), +3% by 3.07
# bins (nearly whole); key lock keeps the pitch and sets its own speed.
CONDITIONS = ['control', 'clipping-12db', 'high-pass-1khz', 'broadcast', 'blend-0db',
              'blend--6db', 'pink-noise-snr-6db', 'needle-skip-2s', 'pitch-ride-2pct',
              'key-lock-5pct', 'key-lock+5pct']
SPEEDS = [-3.31, 3.0]
HALF_BIN_SPEED = -3.31
RULES = ['U', 'A58', 'own']
# The registration's numbers (brief 115, "The registration").
REGISTERED_SHA256 = '839872ce1ae56b4e75389d6688aebead3d5ad567331ef65f6fda0f1bd9770842'
REGISTERED = {'quota': 40, 'own': 128,
              'rule': 'confident: 128 hits in 3 windows; possible: 123 hits'}
# The shared panels' development halves: queries with the played file
# left out, per panel (0542).
SHARED_QUERIES = {'shared-material-seed-2026-development': 250,
                  'shared-material-2-seed-2026-development': 169}
P1_POINTS = 1.0
P1_ALPHA = 0.05
C_ALLOWANCE_SHARE = 0.10
C_ALLOWANCE_LEAST = 2


def configuration(quota, refined):
    """The configuration text a report of this profile records (session
    112's `<design>; <profile>`), on the default range of speeds."""
    design, profile = np_.PRIMARY_CONFIGURATION.split('; ')
    design = design.replace('quota=20/s', f'quota={quota}/s')
    profile = profile.replace('quota=20/s', f'quota={quota}/s')
    if refined:
        profile = profile.replace('blur=3x3 ', 'blur=3x3 refine=parabola ')
    return f'{design}; {profile}'


def is_blend(condition):
    return condition.startswith(('blend', 'beatmatched'))


def passes(rule, det, quota, own):
    if rule == 'own':
        return det['windows'] >= 3 and det['hits'] >= own
    if rule == 'A58':
        return wr.passes('A58', 58, det, quota, None)
    if rule == 'U':
        return wr.passes('AT', 44, det, quota, None)
    raise ValueError(rule)


def cmd_draw(args):
    lengths, of, members, exposed, related = np_.load_inputs(args.exposed)
    ineligible = np_.ineligible_paths(ql.read_json(np_.CANDIDATES_0065))
    sizes = {'present': args.present, 'absent': args.absent, 'relatives': 0}
    excerpts, excluded = np_.draw(args.seed, sizes, lengths, of, members, exposed, related,
                                  ineligible, set(lengths), pilot=args.pilot)
    name = f"s115-{'pilot' if args.pilot else 'panel'}-seed-{args.seed}"
    panel = {
        'name': name,
        'seed': args.seed,
        'drawn_by': 'scripts/analysis/refined_panel.py draw' + (' --pilot' if args.pilot else ''),
        'sizes': sizes,
        'conditions': CONDITIONS,
        'speeds_percent': SPEEDS,
        'excluded': excluded,
        'excerpts': excerpts,
        'design': 's115',
        'exposed_from': os.path.relpath(os.path.abspath(args.exposed), ql.ROOT),
    }
    with open(args.out, 'w') as f:
        json.dump(panel, f, indent=1, ensure_ascii=False)
        f.write('\n')
    plan = np_.query_plan(CONDITIONS, SPEEDS)
    counts = {arm: sum(1 for e in excerpts if e['arm'] == arm) for arm in ('present', 'absent')}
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
        strongest = {'right': 0, 'other': 0}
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
    return max(C_ALLOWANCE_LEAST, math.ceil(C_ALLOWANCE_SHARE * base_pairs))


def bars(base, cand, keys_by, rule='U'):
    """The registration's bars P1, P2, A1 and A2 under `rule` (brief 115);
    S1 is judged from the shared panels' replay, outside this program."""
    p1 = compare(base, cand, keys_by['present_damaged'], rule)
    need = math.ceil(P1_POINTS / 100.0 * p1['queries'] - 1e-9)
    p1_net = p1['candidate_right'] - p1['base_right']
    p2 = compare(base, cand, keys_by['present_clean'], rule)
    every = keys_by['present'] + keys_by['absent']
    e = errors(base, cand, every, rule)
    c_net = e['c']['candidate'] - e['c']['base']
    return {
        'P1_damaged_net_and_clusters': {
            'value': {'net': p1_net, 'needed': need, 'sign_test_p': p1['sign_test_p'],
                      'clusters_up': p1['clusters_up'], 'clusters_down': p1['clusters_down']},
            'bar': f'net >= {need} ({P1_POINTS} point of {p1["queries"]}) and p <= {P1_ALPHA}',
            'holds': p1_net >= need and p1['sign_test_p'] <= P1_ALPHA},
        'P2_clean_net': {'value': p2['candidate_right'] - p2['base_right'], 'bar': '>= 0',
                         'holds': p2['candidate_right'] >= p2['base_right']},
        'A1_new_unresolved_pairs': {'value': len(e['d']['candidate_only']), 'bar': '0',
                                    'holds': not e['d']['candidate_only'],
                                    'named': e['d']['candidate_only']},
        'A2_related_pairs_net': {'value': c_net, 'bar': f'<= {c_allowance(e["c"]["base"])}',
                                 'holds': c_net <= c_allowance(e['c']['base'])},
    }


def keys_by_part(rows):
    keys = sorted(rows, key=lambda k: (k[0], CONDITIONS.index(k[1]) if k[1] in CONDITIONS else 99, k[2]))
    present = [k for k in keys if rows[k]['arm'] == 'present']
    return {
        'present': present,
        'absent': [k for k in keys if rows[k]['arm'] == 'absent'],
        'present_damaged': [k for k in present if rows[k]['condition'] != 'control'],
        'present_clean': [k for k in present if rows[k]['condition'] == 'control'],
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
        half = compare(base, cand, [k for k in keys_by['present'] if k[2] == HALF_BIN_SPEED], rule)
        whole = compare(base, cand, [k for k in keys_by['present'] if k[2] == SPEEDS[1]], rule)
        out[rule] = {'by_condition': by_condition, 'damaged': damaged, 'clean': clean,
                     'half_bin_speed': half, 'whole_bin_speed': whole,
                     'errors': errors(base, cand, keys_by['present'] + keys_by['absent'], rule),
                     'errors_present': errors(base, cand, keys_by['present'], rule),
                     'errors_absent': errors(base, cand, keys_by['absent'], rule)}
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
    for name, (report_path, chains), refined in (('base', args.base, False),
                                                 ('candidate', args.candidate, True)):
        report = ql.read_json(report_path)
        check(report, panel, digest, configuration(args.quota, refined), args.own,
              REGISTERED['rule'] if args.registered else None)
        systems[name] = rows_of(panel, report, chains, args.quota, args.own, ctx)
        reports[name] = report
    base, cand = systems['base'], systems['candidate']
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
        'clusters': {arm: len({base[k]['cluster'] for k in keys_by[arm]}) for arm in ('present', 'absent')},
        'queries': {part: len(keys) for part, keys in keys_by.items()},
        'audit': {name: r['audit'] for name, r in reports.items()},
        'tables': tables(base, cand, keys_by, RULES),
        'bars': {rule: bars(base, cand, keys_by, rule) for rule in RULES} if args.registered else None,
        'seconds_per_query': {name: {arm: seconds(rows, keys_by[arm]) for arm in ('present', 'absent')}
                              for name, rows in systems.items()},
        'index_build_seconds': {name: r.get('index_build_seconds') for name, r in reports.items()},
        'ratio_reported_only': {name: ratio(rows, keys_by['present'], keys_by['present'] + keys_by['absent'])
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
        for name, c in list(t['by_condition'].items()) + [('damaged', t['damaged']), ('clean', t['clean']),
                                                         ('half-bin speed', t['half_bin_speed']),
                                                         ('whole-bin speed', t['whole_bin_speed'])]:
            print(f"  {name:28} {c['base_right']:5} {c['candidate_right']:5} +{c['gains']:<4} -{c['losses']:<4} "
                  f"{c['clusters_up']}/{c['clusters_down']} (p {c['sign_test_p']:.4f}) of {c['queries']}")
        for part in ('errors_present', 'errors_absent'):
            e = t[part]
            print(f"  {part}: (c) base {e['c']['base']} candidate {e['c']['candidate']} "
                  f"(candidate only {len(e['c']['candidate_only'])}, base only {len(e['c']['base_only'])}); "
                  f"(d) base {e['d']['base']} candidate {e['d']['candidate']} "
                  f"(candidate only {len(e['d']['candidate_only'])}, base only {len(e['d']['base_only'])})")
    for rule, b in (out['bars'] or {}).items():
        label = f"R{out['own']}" if rule == 'own' else rule
        for k, v in b.items():
            print(f"  {label} bar {k}: {v['value']} ({v['bar']}): {'holds' if v['holds'] else 'FAILS'}"
                  f"{'' if rule == 'U' else ' (counted, decides nothing)'}")
    print(f"seconds per query {out['seconds_per_query']}; index build {out['index_build_seconds']}")
    for rule, c in out['without_blends_reported_only'].items():
        print(f"  without the blends, {rule}: base {c['base_right']} candidate {c['candidate_right']} "
              f"+{c['gains']} -{c['losses']}, clusters {c['clusters_up']}/{c['clusters_down']} "
              f"(nominal p {c['sign_test_p']:.4f}) of {c['queries']}")
    print(f"ratio, reported only: {out['ratio_reported_only']}")


def shared_line(query, lines):
    """The chain line of a shared query. A render is searched under each
    index, and two renders may share a weak detection with other windows,
    so the join takes the render's label first, then the detections."""
    own = [line for line in lines if line['label'].endswith(f"/{query['query']}.mp3")]
    return wr.content_line(query['detections'], own)


def cmd_shared(args):
    base = os.path.join(ql.ROOT, args.work, 'reports', 'engine-invariant', f'variant-{args.variant}')
    out = {}
    for name in wr.SHARED:
        report = wr.load(f'{base}/library-other/{name}.json')
        lines = wr.chains(os.path.join(args.chain_dir, f'{name}.jsonl'))
        counts = {rule: 0 for rule in RULES}
        queries = 0
        for q in report['results']:
            if q['index'] != 'played left out':
                continue
            queries += 1
            keyed = wr.by_key(shared_line(q, lines))
            dets = [wr.det_of(d, keyed[wr.key(d)]) | dict(role=d['role']) for d in q['detections']]
            for rule in RULES:
                counts[rule] += any(passes(rule, d, args.quota, args.own) for d in dets
                                    if d['role'] == 'related')
        if queries != SHARED_QUERIES[name]:
            sys.exit(f'{name}: {queries} queries with the played file left out, not {SHARED_QUERIES[name]}')
        out[name] = dict(queries=queries, **counts)
    total = {k: sum(v[k] for v in out.values()) for k in ['queries'] + RULES}
    print(json.dumps({'variant': args.variant, 'panels': out, 'both': total, 'quota': args.quota,
                      'own': args.own}, indent=1))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest='command', required=True)
    p = sub.add_parser('draw')
    p.add_argument('--seed', type=int, required=True)
    p.add_argument('--present', type=int, required=True)
    p.add_argument('--absent', type=int, required=True)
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
    p = sub.add_parser('shared')
    p.add_argument('work')
    p.add_argument('chain_dir')
    p.add_argument('--variant', required=True, help='the reports\' directory, such as refined+query-dense+quota-40')
    p.add_argument('--quota', type=int, required=True)
    p.add_argument('--own', type=int, required=True)
    args = parser.parse_args(argv)
    {'draw': cmd_draw, 'score': cmd_score, 'shared': cmd_shared}[args.command](args)


if __name__ == '__main__':
    main()
