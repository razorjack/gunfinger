#!/usr/bin/env python3
"""Session 120's panel of blends for the second pass (brief 120, step 3):
the draw (`draw`, `pilot`) and the scoring of the panel reports that
`gunfinger-eval invariant-nas panel --second-record` writes (`score`).

The draw takes `nas_panel.draw`'s clusters (present, absent, relatives;
the ledger decides which are new) and pairs them into five arms of
blends, each excerpt the louder record and its partner the quieter:

- `both-indexed`: the present excerpts, each over the next one;
- `louder-out`: an absent cluster's excerpt over a present excerpt;
- `quieter-out`: a present excerpt over an absent cluster's excerpt;
- `both-out`: absent excerpts, each over the next of the same third;
- `relatives`: the relatives arm's excerpts, each over the next (both
  clusters left out, their documented relatives kept).

    second_record_panel.py draw --seed 2200 --exposed EXPOSED OUT
    second_record_panel.py pilot --seed 2209 OUT
    second_record_panel.py score PANEL REPORT OUT
"""

import argparse
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nas_panel as np_  # noqa: E402
import query_ledger as ql  # noqa: E402

CONDITIONS = ['blend-0db', 'blend--6db', 'blend--10db',
              'beatmatched-0db', 'beatmatched--6db', 'beatmatched--10db']
SPEEDS = [-5.0]
ARMS = ['both-indexed', 'louder-out', 'quieter-out', 'both-out', 'relatives']
SIZES = {'panel': {'present': 100, 'absent': 300, 'relatives': 40},
         'pilot': {'present': 4, 'absent': 12, 'relatives': 3}}


def partner_of(excerpt):
    """The excerpt as a partner, with its own arm and cluster, which the
    harness checks as an excerpt's."""
    return {'asset': excerpt['asset'], 'start_seconds': excerpt['start_seconds'],
            'cluster': excerpt['cluster'], 'arm': excerpt['arm'],
            'cluster_members': excerpt['cluster_members']}


def pair(drawn):
    """The blends of `nas_panel.draw`'s excerpts, numbered in arm order."""
    by_arm = {arm: [e for e in drawn if e['arm'] == arm]
              for arm in ('present', 'absent', 'relatives')}
    present, absent, relatives = by_arm['present'], by_arm['absent'], by_arm['relatives']
    third = len(absent) // 3
    if len(absent) != 3 * third or third != len(present):
        sys.exit('the absent clusters must be three times the present ones')
    louder_out, quieter_out, both_out = absent[:third], absent[third:2 * third], absent[2 * third:]
    blends = []

    def add(blend_arm, louder, partner):
        excerpt = {k: v for k, v in louder.items() if k not in ('number', 'partner')}
        excerpt['blend_arm'] = blend_arm
        excerpt['partner'] = partner
        blends.append(excerpt)

    def cycle(blend_arm, excerpts):
        for i, e in enumerate(excerpts):
            add(blend_arm, e, partner_of(excerpts[(i + 1) % len(excerpts)]))

    cycle('both-indexed', present)
    for louder, quiet in zip(louder_out, present):
        add('louder-out', louder, partner_of(quiet))
    for louder, quiet in zip(present, quieter_out):
        add('quieter-out', louder, partner_of(quiet))
    cycle('both-out', both_out)
    cycle('relatives', relatives)
    for number, e in enumerate(blends):
        e['number'] = number
    return blends


def cmd_draw(args, kind):
    if kind == 'panel' and args.exposed is None:
        sys.exit('draw needs --exposed: the ledger of this session')
    lengths, of, members, exposed, related = np_.load_inputs(args.exposed or np_.EXPOSED)
    ineligible = np_.ineligible_paths(ql.read_json(np_.CANDIDATES_0065))
    sizes = SIZES[kind]
    drawn, excluded = np_.draw(args.seed, sizes, lengths, of, members, exposed, related,
                               ineligible, set(lengths), pilot=kind == 'pilot')
    excerpts = pair(drawn)
    titles = np_.cluster_links(np_.same_title_pairs(np_.SAME_TITLES), of)
    documented = np_.cluster_links([(a, b) for label, a, b, _ in ql.verdict_lines(np_.VERDICTS)
                                    if label == 'different'], of)
    linked = [e['number'] for e in excerpts
              if e['partner']['cluster'] in titles.get(e['cluster'], set())
              | documented.get(e['cluster'], set()) | set(related.get(e['cluster'], {}))]
    if linked:
        sys.exit(f'{len(linked)} blends pair two related recordings, such as {linked[0]}')
    name = f's120-{kind}-seed-{args.seed}'
    panel = {
        'name': name,
        'seed': args.seed,
        'drawn_by': f'scripts/analysis/second_record_panel.py {kind if kind == "pilot" else "draw"}',
        'sizes': sizes,
        'conditions': CONDITIONS,
        'speeds_percent': SPEEDS,
        'excluded': excluded,
        'excerpts': excerpts,
        'design': 's120',
        'exposed_from': os.path.relpath(os.path.abspath(args.exposed or np_.EXPOSED), np_.ROOT),
    }
    with open(args.out, 'w') as f:
        json.dump(panel, f, indent=1, ensure_ascii=False)
        f.write('\n')
    counts = {arm: sum(1 for e in excerpts if e['blend_arm'] == arm) for arm in ARMS}
    print(f'{name}: {counts}, {len(excluded)} files left out, '
          f'{len(excerpts) * len(CONDITIONS) * len(SPEEDS)} queries; wrote {args.out}')


# Scoring (brief 120, step 3; registered in experiment 0621).

GAIN_ARM = 'both-indexed'
RIGHT = ('louder', 'quieter')
# The registered panel (experiment 0621): its file is scored only by this digest.
REGISTERED = {'s120-panel-seed-2200':
              'a039c7b9cb296ed5cdf73155f8ab130824718b87a1423a919b3933645bb8cb33'}
SECOND_PART = '; second pass: each confident detection\'s record taken out (brief 120)'
# What each registered system's report records of its configuration.
SYSTEMS = {'base': 'quota=40/s', 'v1': 'quota=20/s'}


def level_of(condition):
    return int(condition.split('-', 1)[1][:-2].replace('--', '-'))


def role_of(asset, excerpt, of, titles, documented):
    """A detection's role on a blend of `excerpt`, from the clusters, the
    same-title judgments and the documented relations only: `louder` or
    `quieter` for the record's cluster or a same-title file of it (each a
    right answer in this session), `c` for a documented relative of either
    record, `d` for anything else."""
    c = ql.cluster_of(of, asset)
    louder, quieter = excerpt['cluster'], excerpt['partner']['cluster']
    for role, played in (('louder', louder), ('quieter', quieter)):
        if c == played or c in titles.get(played, ()):
            return role
    if c in documented.get(louder, ()) or c in documented.get(quieter, ()):
        return 'c'
    return 'd'


def check_report(report, panel, digest, second, system):
    if report.get('panel') != panel['name'] or report.get('panel_sha256') != digest:
        sys.exit(f"{report.get('panel')}: not the report of this panel file")
    if report.get('engine') != 'invariant' or 'A58 or T3-44' not in report.get('rule', ''):
        sys.exit(f"the report's rule is not the union: {report.get('rule')}")
    configuration = report['configuration']
    if f'triplets-v0 partners=2/loudest box=128x63 span>=16 {SYSTEMS[system]}' not in configuration \
            or 'query-quota=none' not in configuration or f"at quota {SYSTEMS[system][6:8]}" not in report['rule']:
        sys.exit(f'the report is not of the registered system {system}: {configuration}')
    if second != ('second pass' in configuration):
        sys.exit('the report was made ' + ('without' if second else 'with') + ' --second-record')
    plan = [(e['number'], e['asset'], c, v) for e in panel['excerpts'] for c in panel['conditions']
            for v in panel['speeds_percent']]
    got = [(q['number'], q['asset'], q['condition'], q['speed_percent']) for q in report['queries']]
    if got != plan:
        sys.exit('the report does not search every query of the panel once, in order')
    if second:
        for q in report['queries']:
            confident = [d['asset'] for d in q['detections'] if d['confident']]
            if [p['first'] for p in q.get('second_passes', [])] != confident:
                sys.exit(f"{q['render']}: not one second pass for each confident detection")


def first_pass(query):
    """The first pass's detections as the report lists them, timings left out."""
    return json.dumps(query['detections'], sort_keys=True)


def score_query(query, excerpt, of, titles, documented):
    def roles(detections):
        return [(d['asset'], role_of(d['asset'], excerpt, of, titles, documented))
                for d in detections if d['confident']]
    first = roles(query['detections'])
    first_assets = {asset for asset, _ in first}
    passes = []
    for p in query.get('second_passes', []):
        trigger = p['first']
        trigger_role = role_of(trigger, excerpt, of, titles, documented)
        again, records, errors = 0, [], []
        for asset, role in roles(p['detections']):
            # The first record again (D4): its own cluster, or, for a right
            # trigger, its record's role (the cluster or a same-title file).
            if ql.cluster_of(of, asset) == ql.cluster_of(of, trigger) or \
                    (role in RIGHT and role == trigger_role):
                again += 1
            elif role in RIGHT:
                records.append((asset, role))
            elif asset not in first_assets:
                errors.append((asset, role, trigger, trigger_role))
        passes.append({'first': trigger, 'first_role': trigger_role, 'again': again,
                       'records': records, 'errors': errors})
    # In the primary comparison, a second record counts only from a pass
    # whose first record is one of the two played (a right trigger); one
    # found after a wrong or related trigger is reported apart.
    second_records = {role for p in passes if p['first_role'] in RIGHT
                      for _, role in p['records']}
    return {
        'render': query['render'], 'number': query['number'], 'condition': query['condition'],
        'first_roles': sorted({role for _, role in first}),
        'second_records': sorted(second_records),
        'records_after_wrong_trigger': [(asset, role, p['first'], p['first_role'])
                                        for p in passes if p['first_role'] not in RIGHT
                                        for asset, role in p['records']],
        'first_again': sum(p['again'] for p in passes),
        'passes': len(passes),
        'new_errors': [e for p in passes for e in p['errors']],
        'first_errors': [(asset, role) for asset, role in first if role in ('c', 'd')],
        'seconds': query['search_seconds'],
        'second_seconds': query.get('second_record_seconds'),
        'fingerprints_second': sum(p['fingerprints'] for p in query.get('second_passes', [])),
    }


def both(roles):
    return 'louder' in roles and 'quieter' in roles


def summarise(scored, panel):
    arm_of = {e['number']: e['blend_arm'] for e in panel['excerpts']}
    out = {}
    for arm in ARMS:
        rows = [r for r in scored if arm_of[r['number']] == arm]
        by_condition = {}
        for c in panel['conditions']:
            sub = [r for r in rows if r['condition'] == c]
            union = lambda r: set(r['first_roles']) | set(r['second_records'])  # noqa: E731
            by_condition[c] = {
                'queries': len(sub),
                'louder_first': sum('louder' in r['first_roles'] for r in sub),
                'quieter_first': sum('quieter' in r['first_roles'] for r in sub),
                'quieter_union': sum('quieter' in union(r) for r in sub),
                'louder_union': sum('louder' in union(r) for r in sub),
                'both_first': sum(both(r['first_roles']) for r in sub),
                'both_union': sum(both(union(r)) for r in sub),
                'gained': [r['render'] for r in sub
                           if both(union(r)) and not both(r['first_roles'])],
                'clusters_gained': len({r['number'] for r in sub
                                        if both(union(r)) and not both(r['first_roles'])}),
                'first_again': sum(r['first_again'] for r in sub),
                'passes': sum(r['passes'] for r in sub),
                'new_errors': [e for r in sub for e in r['new_errors']],
                'first_errors': sum(len(r['first_errors']) for r in sub),
                'records_after_wrong_trigger': [x for r in sub
                                                for x in r['records_after_wrong_trigger']],
            }
        out[arm] = by_condition
    return out


def bars(summary, identical):
    gain = summary[GAIN_ARM]
    at_0 = sum(len(gain[c]['gained']) for c in gain if level_of(c) == 0)
    pooled = sum(len(gain[c]['gained']) for c in gain)
    errors = [e for arm in summary.values() for c in arm.values() for e in c['new_errors']]
    d = [e for e in errors if e[1] == 'd']
    c = [e for e in errors if e[1] == 'c']
    return {
        'B1 both records found, gained at 0 dB (>= 8 of 200)': (at_0, at_0 >= 8),
        'B2 both records found, gained over all six conditions (>= 10)': (pooled, pooled >= 10),
        'B3 first pass unchanged against the run without the option': (identical, identical),
        'B4 new confident group (d) detections (0)': (len(d), len(d) == 0),
        'B5 new confident group (c) detections (<= 2)': (len(c), len(c) <= 2),
    }


def cmd_score(args):
    panel = ql.read_json(args.panel)
    of, _ = ql.load_clusters([os.path.join(np_.ROOT, p) for p in ql.CLUSTER_FILES])
    titles = np_.cluster_links(np_.same_title_pairs(np_.SAME_TITLES), of)
    documented = np_.cluster_links([(a, b) for label, a, b, _ in ql.verdict_lines(np_.VERDICTS)
                                    if label == 'different'], of)
    with open(args.panel, 'rb') as f:
        digest = hashlib.sha256(f.read()).hexdigest()
    if REGISTERED.get(panel['name'], digest) != digest:
        sys.exit(f"{args.panel} is not the registered panel {panel['name']}")
    report = ql.read_json(args.report)
    check_report(report, panel, digest, True, args.system)
    without = ql.read_json(args.without)
    check_report(without, panel, digest, False, args.system)
    if without['configuration'] + SECOND_PART != report['configuration']:
        sys.exit('the two reports were not made by the same system')
    identical = all(first_pass(a) == first_pass(b)
                    for a, b in zip(report['queries'], without['queries']))
    excerpts = {e['number']: e for e in panel['excerpts']}
    scored = [score_query(q, excerpts[q['number']], of, titles, documented)
              for q in report['queries']]
    summary = summarise(scored, panel)
    out = {'panel': panel['name'], 'configuration': report['configuration'],
           'rule': report['rule'], 'summary': summary,
           'bars': {k: list(v) for k, v in bars(summary, identical).items()},
           'mean_search_seconds': report['mean_search_seconds'],
           'mean_second_seconds': sum(r['second_seconds'] or 0 for r in scored) / len(scored),
           'index_build_seconds': report['index_build_seconds'],
           'queries': scored}
    with open(args.out, 'w') as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
        f.write('\n')
    for arm, by_condition in summary.items():
        print(arm)
        for c, x in by_condition.items():
            print(f"  {c:>18} n {x['queries']:3d} louder {x['louder_first']:3d}->{x['louder_union']:3d} "
                  f"quieter {x['quieter_first']:3d}->{x['quieter_union']:3d} "
                  f"both {x['both_first']:3d}->{x['both_union']:3d} "
                  f"(+{len(x['gained'])} in {x['clusters_gained']} pairs) again {x['first_again']} "
                  f"passes {x['passes']} new errors {len(x['new_errors'])} first-pass errors {x['first_errors']}")
            for e in x['new_errors']:
                print(f'      new {e[1]}: {e[0]} (pass of {e[2]}, {e[3]})')
            for e in x['records_after_wrong_trigger']:
                print(f'      {e[1]} found after a {e[3]} trigger: {e[0]} (pass of {e[2]})')
    for k, (value, ok) in out['bars'].items():
        print(f"{'pass' if ok else 'FAIL'}: {k}: {value}")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    sub = ap.add_subparsers(dest='command', required=True)
    for name in ('draw', 'pilot'):
        p = sub.add_parser(name)
        p.add_argument('--seed', type=int, required=True)
        p.add_argument('--exposed', default=None)
        p.add_argument('out')
    p = sub.add_parser('score')
    p.add_argument('panel')
    p.add_argument('report', help='the panel report made with --second-record')
    p.add_argument('out')
    p.add_argument('--without', required=True,
                   help='the report of the same panel and system made without the option')
    p.add_argument('--system', required=True, choices=sorted(SYSTEMS))
    args = ap.parse_args(argv)
    if args.command in ('draw', 'pilot'):
        cmd_draw(args, 'panel' if args.command == 'draw' else 'pilot')
    else:
        cmd_score(args)


if __name__ == '__main__':
    main()
