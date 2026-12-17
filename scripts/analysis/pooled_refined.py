#!/usr/bin/env python3
"""Session 126: refined places on pooled-3 (the pair, P2) and pooled-3
alone (P3) against the research base R (quota 40 under A40 or T3-36) at
the NAS collection's size (docs/brief-126.md; experiments 0680-0684).

`rules` derives each candidate's own rule on seen data: on the shared
panels' development halves with the played file left out, R's count of
queries naming a related version under A40 or T3-36 is the cost; both of
R's thresholds are raised together by k whole hits (A 80 + k hits in 3
windows, or at least 3 windows of at least 10 hits summing to 72 + k),
and the candidate's rule is the smallest k naming no more than R. The
same is done with each of the nine families left out; when a family
left out asks for a larger k, the larger k is taken (one family alone
set the lower one). `robust` (seed 2026, seen) is counted under each
rule beside it.

`draw` draws the registered panel (session 109's rules,
`nas_panel.draw`) with this session's conditions. `score` compares the
three systems' `invariant-nas panel` reports, each with its chain lines
and under its own rule: R against P2 (primary), R against P3, P3
against P2, paired query by query, with intervals from 2,000 draws of
clusters, and judges the bars B1-B6 (`bars`).

    pooled_refined.py rules --system R REPORTS CHAINS --system P2 ... --system P3 ... OUT
    pooled_refined.py draw --seed 2260 --present 200 --absent 300 --relatives 40 --exposed EXPOSED OUT
    pooled_refined.py score PANEL --system R REPORT CHAINS --system P2 ... [--system P3 ...]
        [--verdicts PATH --same-titles PATH] [--registered] OUT

Hits rules are decided in whole hits at quota 40: a window counts in T3
when its hits reach 5 scaled hits (10 hits). Standard library only.
"""

import argparse
import hashlib
import json
import math
import os
import random
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nas_panel as np_  # noqa: E402
import query_ledger as ql  # noqa: E402
import rule_candidates as rc  # noqa: E402
import window_rule as wr  # noqa: E402

QUOTA = 40
FLOOR = 5
# R's rule, A40 or T3-36, in hits at quota 40.
R_RULE = (80, 72)
SYSTEMS = ('R', 'P2', 'P3')
# The frozen rules (experiment 0680), (A, T) in hits; filled in before the
# registration is committed and never changed after the draw.
FROZEN = {'R': R_RULE, 'P2': (80, 72), 'P3': (81, 73)}
COMPARISONS = (('R', 'P2'), ('R', 'P3'), ('P3', 'P2'))
PRIMARY = ('R', 'P2')

CONDITIONS = ['control', 'speed+3pct', 'high-pass-1khz', 'bass-kill-26db', 'broadcast', 'clipping-12db',
              'beatmatched-0db', 'beatmatched--6db', 'pink-noise-snr-6db', 'key-lock-5pct', 'key-lock+5pct']
SPEEDS = [-3.31]
CLEAN = ('control', 'speed+3pct')
HIGH_PASS = 'high-pass-1khz'
REGISTERED_SHA256 = '1a4a150df81d862afeb86da704fb9fa2a7ac71addffa5ac37a7e4919cc40b3f2'
DRAWS = 2000
BOOTSTRAP_SEED = 2260
B2_SHARE = 0.05
B3_LEAST = -2
B5_ALLOWANCE = 2
# The night's frozen snapshot (common rules): the primary reading must
# read these files; any other verdicts or same-title file gives a
# secondary reading, labelled so.
SNAPSHOT = {
    'docs/pair-verdicts.txt': '100bc83de7a691414102c4732a4669b7174b45562ca75ef245453ad4e3b4d1d0',
    'docs/same-titles.txt': 'b5e49fe1ebd108e7aca3b01d56676ee1b19620055de0f775b4f0746f853456a9',
}
CLUSTERS = {
    'work/reports/duplicate-clusters.json': '2500e14c9cda4569137486849ef0d6ed0b9382218af34cb57c53963cf1c2d948',
    'work/reports/library-nas-dnb-peaks/duplicate-clusters.json':
        '4c2c8d4f4336063c9fff9fb6da00e4cbf20add540da14aca52c47e1c9e8998e4',
    'work/s86/clusters/library-wide.json': '5a9cd75bc9314c42cdfea306ab91a18814e9f18d18ef41b79d97ceeb578f6176',
}
# Each system's stores (the corpus's 262 tracks, the NAS collection): the
# record names must be the same sets for every system scored together.
STORES = {
    'R': ('work/invariant/peaks-262', 'work/invariant/peaks-nas'),
    'P2': ('work/invariant/peaks-262-pooled-3-refined', 'work/invariant/peaks-nas-pooled-3-refined'),
    'P3': ('work/invariant/peaks-262-pooled-3-refined', 'work/invariant/peaks-nas-pooled-3-refined'),
}


def passes(rule, det):
    """A hits in at least 3 windows, or at least 3 windows of at least
    FLOOR scaled hits each summing to T hits."""
    a, t = rule
    lines = det['lines']
    if len(lines) >= 3 and sum(lines) >= a:
        return True
    counted = [h for h in lines if 20 * h >= FLOOR * QUOTA]
    return len(counted) >= 3 and sum(counted) >= t


def raised(k):
    return (R_RULE[0] + k, R_RULE[1] + k)


# Step 1: the rules on seen data.

def families():
    """Scenario name -> family: the connected sets of files over each
    scenario's played and related recordings (nine on the two panels)."""
    parent = {}

    def find(x):
        while parent.setdefault(x, x) != x:
            x = parent[x]
        return x

    scenarios = []
    for name in rc.SHARED:
        for s in ql.read_json(os.path.join(ql.REPO, 'docs/panels', name + '.json'))['scenarios']:
            files = s['played_recording'] + s['related_recording']
            for f in files[1:]:
                parent[find(f)] = find(files[0])
            scenarios.append((s['name'], files[0]))
    roots = {}
    out = {}
    for name, f in scenarios:
        out[name] = roots.setdefault(find(f), min(n for n, g in scenarios if find(g) == find(f)))
    return out


def shared_queries(reports, chains):
    """The shared panels' queries with the played file left out, each with
    every detection's hits per window, its role and its family."""
    fam = families()
    out = []
    for name in rc.SHARED:
        report = rc.load(os.path.join(reports, 'library-other', name + '.json'))
        lines = {}
        for line in wr.chains(os.path.join(chains, name + '.jsonl')):
            stem = os.path.splitext(os.path.basename(line['label']))[0]
            lines.setdefault(stem, []).append(line)
        for q in report['results']:
            if q['index'] != 'played left out':
                continue
            # The query's own render's lines (one per index searched), then
            # the one holding exactly its detections: renders of other
            # queries can hold the same detections with other windows.
            dk = wr.by_key(wr.content_line(q['detections'], lines.get(q['query'], [])))
            dets = [wr.det_of(d, dk[wr.key(d)]) | dict(role=d['role']) for d in q['detections']]
            out.append(dict(panel=name, query=q['query'], family=fam[q['scenario']], dets=dets))
    return out


def related(queries, rule, without=None):
    return sum(any(passes(rule, d) for d in q['dets'] if d['role'] == 'related')
               for q in queries if q['family'] != without)


def derive(base, cand, without=None, most=400):
    """The smallest k whose raised rule names no more related versions on
    the candidate's queries than R's rule on R's."""
    cost = related(base, R_RULE, without)
    for k in range(most + 1):
        n = related(cand, raised(k), without)
        if n <= cost:
            return {'k': k, 'rule_hits': raised(k), 'related': n, 'cost': cost}
    sys.exit(f'no k up to {most} names no more than {cost}')


def robust_rows(reports, chains):
    """`robust` seed 2026's indexed queries, each with its detections of
    the played recording's cluster (right) and of other recordings
    (same-title credits and blend partners set aside, as
    `window_rule.robust_queries`); the report's best and strongest wrong
    hits are checked, and its confident flag against R's rule when the
    run measured under it."""
    report = rc.load(os.path.join(reports, 'robust-seed-2026.json'))
    clusters = rc.Clusters([os.path.join(ql.ROOT, 'work/reports/duplicate-clusters.json')])
    pairs = wr.same_titles()
    by = {}
    for line in wr.chains(os.path.join(chains, 'robust-seed-2026.jsonl')):
        m = wr.ROBUST_LABEL.search(line['label'] or '')
        by[(m.group(1), int(m.group(2)), m.group(3))] = line
    asset_of = {q['number']: q['asset'] for q in report['queries'] if q['condition'] == 'control'}
    out = []
    for q in report['queries']:
        line = by[(q['condition'], q['number'], f'{q["speed"]:.3f}')]
        own = wr.members(clusters, q['asset'])
        title = wr.credited(pairs, clusters, own)
        partner = set()
        if q['condition'].startswith(('blend', 'beatmatched', 'combined')):
            p = wr.members(clusters, asset_of[(q['number'] + 1) % 40])
            partner = p | wr.credited(pairs, clusters, p)
        rights, best, wrong = [], 0, 0
        for t in line['detections']:
            det = wr.det_of(t, t)
            if t['asset'] in own:
                rights.append(det)
                best = max(best, t['hits'])
            elif t['asset'] not in title and t['asset'] not in partner:
                wrong = max(wrong, t['hits'])
        if best != q['best_hits'] or wrong != q['strongest_wrong_hits']:
            sys.exit(f'robust {q["condition"]} {q["number"]}: the roles do not reproduce the report')
        if 'a40-or-t3-36' in report.get('rule', '') or 'A40' in report.get('rule', ''):
            if any(passes(R_RULE, d) for d in rights) != q['confident']:
                sys.exit(f'robust {q["condition"]} {q["number"]}: R\'s rule does not reproduce the report')
        if not q['held_out']:
            out.append(dict(condition=q['condition'], number=q['number'], speed=q['speed'], rights=rights))
    return out


def robust_counts(rows, rule):
    by = {}
    for r in rows:
        ok = any(passes(rule, d) for d in r['rights'])
        c = by.setdefault(r['condition'], [0, 0])
        c[0] += ok
        c[1] += 1
    return {'right': sum(v[0] for v in by.values()), 'queries': len(rows),
            'by_condition': {k: v[0] for k, v in sorted(by.items())}}


def cmd_rules(args):
    systems = {name: (reports, chains) for name, reports, chains in args.system}
    shared = {name: shared_queries(*v) for name, v in systems.items()}
    robust = {name: robust_rows(*v) for name, v in systems.items()}
    fams = sorted({q['family'] for q in shared['R']})
    out = {'cost': related(shared['R'], R_RULE), 'queries': len(shared['R']),
           'cost_by_family': {f: related([q for q in shared['R'] if q['family'] == f], R_RULE) for f in fams},
           'robust': {'R': robust_counts(robust['R'], R_RULE)}, 'candidates': {}}
    for name in systems:
        if name == 'R':
            continue
        if [q['query'] for q in shared[name]] != [q['query'] for q in shared['R']]:
            sys.exit(f'{name}: the shared queries differ from R\'s')
        full = derive(shared['R'], shared[name])
        left = {f: derive(shared['R'], shared[name], without=f) for f in fams}
        k = max([full['k']] + [v['k'] for v in left.values()])
        curve = {kk: related(shared[name], raised(kk)) for kk in range(0, max(k, full['k']) + 11)}
        out['candidates'][name] = {
            'at_R_rule': related(shared[name], R_RULE),
            'full': full, 'families_left_out': left, 'k': k, 'rule_hits': raised(k),
            'set_by_one_family': k > full['k'],
            'related_at_rule': related(shared[name], raised(k)),
            'curve': curve,
            'robust_at_R_rule': robust_counts(robust[name], R_RULE),
            'robust_at_own_rule': robust_counts(robust[name], raised(k)),
        }
    with open(args.out, 'w') as f:
        json.dump(out, f, indent=1)
        f.write('\n')
    print(f"R: {out['cost']} of {out['queries']} shared queries name a related version; by family {out['cost_by_family']}")
    print(f"R robust: {out['robust']['R']['right']} of {out['robust']['R']['queries']}, "
          f"high-pass {out['robust']['R']['by_condition'].get(HIGH_PASS)}")
    for name, c in out['candidates'].items():
        print(f"{name}: at R's rule {c['at_R_rule']}; derived k {c['full']['k']} ({c['full']['related']}); "
              f"families left out {[(f, v['k'], v['cost'], v['related']) for f, v in c['families_left_out'].items()]}; "
              f"taken k {c['k']} = A {c['rule_hits'][0]} hits, T {c['rule_hits'][1]} hits"
              f"{' (set by one family)' if c['set_by_one_family'] else ''}")
        print(f"  robust at R's rule {c['robust_at_R_rule']['right']}, at its own {c['robust_at_own_rule']['right']}; "
              f"high-pass {c['robust_at_R_rule']['by_condition'].get(HIGH_PASS)} and "
              f"{c['robust_at_own_rule']['by_condition'].get(HIGH_PASS)}")


# Step 2: the draw.

def cmd_draw(args):
    lengths, of, members, exposed, rel = np_.load_inputs(args.exposed)
    ineligible = np_.ineligible_paths(ql.read_json(np_.CANDIDATES_0065))
    sizes = {'present': args.present, 'absent': args.absent, 'relatives': args.relatives}
    excerpts, excluded = np_.draw(args.seed, sizes, lengths, of, members, exposed, rel,
                                  ineligible, set(lengths))
    name = f's126-panel-seed-{args.seed}'
    panel = {
        'name': name, 'seed': args.seed, 'drawn_by': 'scripts/analysis/pooled_refined.py draw',
        'sizes': sizes, 'conditions': CONDITIONS, 'speeds_percent': SPEEDS,
        'excluded': excluded, 'excerpts': excerpts, 'design': 's126',
        'exposed_from': os.path.relpath(os.path.abspath(args.exposed), ql.ROOT),
    }
    with open(args.out, 'w') as f:
        json.dump(panel, f, indent=1, ensure_ascii=False)
        f.write('\n')
    counts = {arm: sum(1 for e in excerpts if e['arm'] == arm) for arm in sizes}
    plan = np_.query_plan(CONDITIONS, SPEEDS)
    print(f'{name}: {counts}, {len(excluded)} files left out, {len(excerpts) * len(plan)} queries; wrote {args.out}')


# Step 3: the panel.

def front_end(configuration):
    """The front end a report's configuration records: R (version 0's
    points), P2 (pooled-3 with refined places) or P3 (pooled-3)."""
    pooled = 'upper=pooled-3' in configuration
    refined = 'refine=parabola' in configuration
    if 'quota=40/s' not in configuration:
        return None
    return 'P2' if pooled and refined else 'P3' if pooled else None if refined else 'R'


def sha256(path):
    with open(path, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()


def records(store):
    return {n[:-6] for n in os.listdir(os.path.join(ql.ROOT, store)) if n.endswith('.peaks')}


def same_files(names):
    """The systems' stores hold records of the same files, so that with
    the same ladder store, panel and complete audits (`check`) their
    indexes hold the same files."""
    for part in (0, 1):
        sets = {n: records(STORES[n][part]) for n in names}
        first = sets[names[0]]
        for n in names[1:]:
            if sets[n] != first:
                sys.exit(f'{n}: its store {STORES[n][part]} holds records of other files than {STORES[names[0]][part]}')


def reading(verdicts, same_titles):
    """'primary' when the snapshot files are the frozen ones, else
    'secondary'; the cluster files must always be the frozen ones."""
    for path, want in CLUSTERS.items():
        if sha256(os.path.join(ql.ROOT, path)) != want:
            sys.exit(f'{path} is not the frozen cluster file')
    frozen = all(sha256(p) == SNAPSHOT[k] for k, p in (('docs/pair-verdicts.txt', verdicts),
                                                       ('docs/same-titles.txt', same_titles)))
    return 'primary' if frozen else 'secondary'


def check(name, report, panel, digest):
    if report.get('panel_sha256') != digest or report['panel'] != panel['name']:
        sys.exit(f'{name}: the report is not of this panel file')
    if report['engine'] != 'invariant' or front_end(report['configuration']) != name:
        sys.exit(f'{name}: the report is of {report["engine"]} {report["configuration"]}')
    if report.get('conditions_searched') not in (None, panel['conditions']):
        sys.exit(f'{name}: the report searched part of the panel')
    audit = report['audit']
    if (audit['left_out'] != len(panel['excluded']) or audit['collection_loaded'] != audit['collection_expected']
            or report['indexed_assets'] != audit['collection_loaded'] + audit['corpus_loaded']):
        sys.exit(f'{name}: the index audit does not match the panel: {audit}')
    plan = np_.query_plan(panel['conditions'], panel['speeds_percent'])
    expected = [(e['number'], e['arm'], e['asset'], c, v) for e in panel['excerpts'] for c, v in plan]
    found = [(q['number'], q['arm'], q['asset'], q['condition'], q['speed_percent']) for q in report['queries']]
    if found != expected:
        sys.exit(f'{name}: the report does not hold the panel\'s {len(expected)} queries in order')


NAME = re.compile(r'\s*[\(\[].*?[\)\]]\s*')
ARTISTS = re.compile(r'\s*(?:&|,|\bfeat\.?|\bft\.?|\bvs\.?|\bx\b|\band\b|\bpresents\b)\s*')


def artist_title(path):
    """A file name's artists (a set) and title, lower case, the title
    without bracketed parts. 'Artist - Title' first; else the scene form
    'artist_name-title-group' (underscores for spaces), split at '-'."""
    stem = os.path.splitext(os.path.basename(path))[0].lower()
    stem = re.sub(r'^[a-z]?\d+[\s._-]+', '', stem)
    if ' - ' in stem:
        artist, title = stem.replace('_', ' ').split(' - ', 1)
    elif '-' in stem:
        artist, title = (stem.split('-') + [''])[:2]
        artist, title = artist.replace('_', ' '), title.replace('_', ' ')
    else:
        return set(), NAME.sub(' ', stem.replace('_', ' ')).strip()
    return {a.strip() for a in ARTISTS.split(artist) if a.strip()}, NAME.sub(' ', title).strip()


class Context:
    """The groups' inputs (frozen snapshot, or the trial files) and the
    records B6 reads: session 86's measured pairs at any coverage and
    every verdict line, by cluster."""

    def __init__(self, verdicts, same_titles):
        self.of, self.members = ql.load_clusters([os.path.join(ql.ROOT, p) for p in ql.CLUSTER_FILES])
        lines = ql.verdict_lines(verdicts)
        self.titles = np_.cluster_links(np_.same_title_pairs(same_titles), self.of)
        self.documented = np_.cluster_links([(a, b) for label, a, b, _ in lines if label == 'different'], self.of)
        self.records = set()
        for _, a, b, _ in lines:
            self.records.add(frozenset((ql.cluster_of(self.of, a), ql.cluster_of(self.of, b))))
        for p in ql.read_json(np_.LIBRARY_WIDE_PAIRS)['pairs']:
            self.records.add(frozenset((ql.cluster_of(self.of, p['query']), ql.cluster_of(self.of, p['found']))))

    def stranger(self, excerpt, asset):
        """No record of shared audio and no common title or artist
        between the played recording's cluster and the file."""
        found = ql.cluster_of(self.of, asset)
        if frozenset((excerpt['cluster'], found)) in self.records:
            return False
        names = [artist_title(m) for m in excerpt['cluster_members']] or [artist_title(excerpt['asset'])]
        artists, title = artist_title(asset)
        return not any((t and t == title) or (a & artists) for a, t in names)


def rows_of(name, panel, report, chains, rule, ctx):
    queries = np_.joined(report, wr.chains(chains))
    np_.check_removal(panel, queries, ctx.of, name)
    out = {}
    for q in queries:
        e = panel['excerpts'][q['number']]
        blend = q['condition'].startswith(('blend', 'beatmatched'))
        right, other = False, []
        for d in q['dets']:
            if not passes(rule, d):
                continue
            group, via = np_.group_of(d['asset'], e, blend, ctx.of, ctx.titles, ctx.documented)
            if group in ('a', 'b'):
                right = True
            elif group in ('c', 'd'):
                other.append(dict(asset=d['asset'], group=group, via_partner=via, hits=d['hits'],
                                  windows=d['windows'], lines=d['lines'],
                                  stranger=group == 'd' and ctx.stranger(e, d['asset'])))
        out[(q['number'], q['condition'], q['speed_percent'])] = dict(
            arm=q['arm'], cluster=e['cluster'], condition=q['condition'], speed=q['speed_percent'],
            right=right, other=other, seconds=q.get('search_seconds'))
    return out


def interval(per_cluster, clusters, seed=BOOTSTRAP_SEED, draws=DRAWS):
    """The 2.5% and 97.5% points of the summed net over clusters drawn
    with replacement (`draws` draws; nearest rank)."""
    if not clusters:
        return [0, 0]
    rng = random.Random(seed)
    sums = sorted(sum(per_cluster.get(rng.choice(clusters), 0) for _ in clusters) for _ in range(draws))
    return [sums[math.ceil(0.025 * draws) - 1], sums[math.ceil(0.975 * draws) - 1]]


def paired(base, cand, keys):
    gains = [k for k in keys if cand[k]['right'] and not base[k]['right']]
    losses = [k for k in keys if base[k]['right'] and not cand[k]['right']]
    net = {}
    for k in gains:
        net[base[k]['cluster']] = net.get(base[k]['cluster'], 0) + 1
    for k in losses:
        net[base[k]['cluster']] = net.get(base[k]['cluster'], 0) - 1
    clusters = sorted({base[k]['cluster'] for k in keys})
    return {'queries': len(keys), 'base': sum(base[k]['right'] for k in keys),
            'candidate': sum(cand[k]['right'] for k in keys), 'gains': len(gains), 'losses': len(losses),
            'net': len(gains) - len(losses), 'interval': interval(net, clusters),
            'clusters': len(clusters), 'clusters_up': sum(v > 0 for v in net.values()),
            'clusters_down': sum(v < 0 for v in net.values()),
            'per_cluster': {c: v for c, v in sorted(net.items()) if v},
            'gained': [list(k) for k in gains], 'lost': [list(k) for k in losses]}


def pairs(rows, keys, group, stranger=False):
    """Confident (recording, file) pairs and (query, file) pairs of a group."""
    rec, qf = set(), set()
    for k in keys:
        for d in rows[k]['other']:
            if d['group'] == group and (not stranger or d['stranger']):
                rec.add((rows[k]['cluster'], d['asset']))
                qf.add((k, d['asset']))
    return rec, qf


def errors(base, cand, keys, group, stranger=False):
    (rb, qb), (rc_, qc) = pairs(base, keys, group, stranger), pairs(cand, keys, group, stranger)
    net = {}
    for c, _ in rc_ - rb:
        net[c] = net.get(c, 0) + 1
    for c, _ in rb - rc_:
        net[c] = net.get(c, 0) - 1
    clusters = sorted({base[k]['cluster'] for k in keys})
    return {'base': len(rb), 'candidate': len(rc_), 'added': sorted(rc_ - rb), 'dropped': sorted(rb - rc_),
            'interval_added_less_dropped': interval(net, clusters),
            'query_file': {'base': len(qb), 'candidate': len(qc),
                           'added': sorted([list(k), f] for k, f in qc - qb),
                           'dropped': sorted([list(k), f] for k, f in qb - qc)}}


def parts(rows):
    keys = sorted(rows, key=lambda k: (k[0], CONDITIONS.index(k[1]) if k[1] in CONDITIONS else 99, k[2]))
    present = [k for k in keys if rows[k]['arm'] == 'present']
    return {
        'present': present,
        'absent': [k for k in keys if rows[k]['arm'] == 'absent'],
        'relatives': [k for k in keys if rows[k]['arm'] == 'relatives'],
        'clean_and_key_lock': [k for k in present if k[1] in CLEAN or k[1].startswith('key-lock')],
        'high_pass': [k for k in present if k[1] == HIGH_PASS],
        'other_damage': [k for k in present
                         if k[1] not in CLEAN and not k[1].startswith('key-lock') and k[1] != HIGH_PASS],
    }


def bars(base, cand, p):
    """B1-B6, each candidate against R (brief 126, step 3; experiment 0681)."""
    b1 = paired(base, cand, p['other_damage'])
    b2 = paired(base, cand, p['high_pass'])
    need = -(-int(B2_SHARE * 1000) * b2['queries'] // 1000)
    b3 = paired(base, cand, p['clean_and_key_lock'])
    negative = p['absent'] + p['relatives']
    d = errors(base, cand, negative, 'd')
    c = errors(base, cand, negative, 'c')
    s = errors(base, cand, p['absent'], 'd', stranger=True)
    return {
        'B1_other_damage': {'value': b1, 'bar': 'interval lower end >= 0', 'holds': b1['interval'][0] >= 0},
        'B2_high_pass': {'value': b2, 'bar': f'net >= {need} and interval lower end > 0',
                         'holds': b2['net'] >= need and b2['interval'][0] > 0},
        'B3_clean_and_key_lock': {'value': b3, 'bar': f'net >= {B3_LEAST}', 'holds': b3['net'] >= B3_LEAST},
        'B4_unresolved_pairs': {'value': d, 'bar': 'recording-file pairs added <= dropped (absent and relatives)',
                                'holds': len(d['added']) <= len(d['dropped'])},
        'B5_documented_pairs': {'value': c, 'bar': f'candidate <= R + {B5_ALLOWANCE} (absent and relatives)',
                                'holds': c['candidate'] <= c['base'] + B5_ALLOWANCE},
        'B6_strangers_absent': {'value': s, 'bar': 'no stranger pair added on the absent arm',
                                'holds': not s['added']},
    }


def tables(base, cand, p):
    by = {}
    for k in p['present']:
        by.setdefault(f'{k[1]} {k[2]:+g}%', []).append(k)
    out = {'by_condition': {name: paired(base, cand, keys) for name, keys in by.items()},
           'present': paired(base, cand, p['present'])}
    for arm in ('present', 'absent', 'relatives'):
        out[f'errors_{arm}'] = {g: errors(base, cand, p[arm], g) for g in ('c', 'd')}
    return out


def seconds(rows, keys):
    v = [rows[k]['seconds'] for k in keys if rows[k]['seconds'] is not None]
    return sum(v) / len(v) if v else None


def cmd_score(args):
    panel = ql.read_json(args.panel)
    with open(args.panel, 'rb') as f:
        digest = hashlib.sha256(f.read()).hexdigest()
    if args.registered and (REGISTERED_SHA256 is None or digest != REGISTERED_SHA256):
        sys.exit(f'{args.panel} is not the registered panel (SHA-256 {digest})')
    rules = {name: FROZEN[name] for name in SYSTEMS}
    for name, a, t in args.rule or []:
        if args.registered:
            sys.exit('a registered score uses the frozen rules')
        rules[name] = (int(a), int(t))
    label = reading(args.verdicts, args.same_titles)
    if args.registered and label != 'primary' and not args.secondary:
        sys.exit('a registered score with other verdicts or same titles needs --secondary')
    if args.secondary and label != 'secondary':
        sys.exit('--secondary needs other verdicts or same titles than the frozen snapshot')
    ctx = Context(args.verdicts, args.same_titles)
    systems, reports, paths = {}, {}, {}
    for name, report_path, chains in args.system:
        if rules[name] is None:
            sys.exit(f'{name} has no rule: give --rule {name} A T')
        report = ql.read_json(report_path)
        check(name, report, panel, digest)
        systems[name] = rows_of(name, panel, report, chains, rules[name], ctx)
        reports[name] = report
        paths[name] = report_path
    names = list(systems)
    same_files(names)
    first = reports[names[0]]
    for name in names[1:]:
        r = reports[name]
        if sorted(systems[name]) != sorted(systems[names[0]]):
            sys.exit(f'{name} holds other queries than {names[0]}')
        if r['audit'] != first['audit'] or r['indexed_assets'] != first['indexed_assets']:
            sys.exit(f'the indexes hold other files: {name} {r["audit"]} against {first["audit"]}')
        if r['rule'] != first['rule']:
            sys.exit(f'{name} ran under {r["rule"]}, {names[0]} under {first["rule"]}')
        renders = {(q['number'], q['condition'], q['speed_percent']): q['render'] for q in r['queries']}
        if any(renders[(q['number'], q['condition'], q['speed_percent'])] != q['render'] for q in first['queries']):
            sys.exit(f'{name} searched other renders than {names[0]}')
    p = parts(systems[names[0]])
    out = {'reading': label, 'panel': panel['name'], 'panel_sha256': digest, 'rules_hits': {n: rules[n] for n in names},
           'verdicts': os.path.relpath(args.verdicts, ql.REPO), 'same_titles': os.path.relpath(args.same_titles, ql.REPO),
           'queries': {k: len(v) for k, v in p.items()},
           'clusters': {arm: len({systems[names[0]][k]['cluster'] for k in p[arm]})
                        for arm in ('present', 'absent', 'relatives')},
           'right': {n: {arm: sum(systems[n][k]['right'] for k in p[arm]) for arm in ('present',)} for n in names},
           'audit': first['audit'], 'comparisons': {}, 'bars': {},
           'seconds_per_query': {n: {arm: seconds(systems[n], p[arm]) for arm in ('present', 'absent', 'relatives')}
                                 for n in names},
           'index_build_seconds': {n: reports[n].get('index_build_seconds') for n in names}}
    for b, c in COMPARISONS:
        if b in systems and c in systems:
            out['comparisons'][f'{b} vs {c}'] = tables(systems[b], systems[c], p)
            if b == 'R':
                out['bars'][c] = bars(systems[b], systems[c], p)
    with open(args.out, 'w') as f:
        json.dump(out, f, indent=1, ensure_ascii=False, default=list)
        f.write('\n')
    summary(out)


def summary(out):
    print(f"READING: {out['reading'].upper()}")
    print(f"panel {out['panel']}; rules (hits) {out['rules_hits']}; clusters {out['clusters']}; queries {out['queries']}")
    print(f"present right {out['right']}")
    for name, t in out['comparisons'].items():
        print(f'{name}: condition, base, candidate, +gains -losses, net [interval], clusters up/down')
        for cond, c in list(t['by_condition'].items()) + [('present', t['present'])]:
            print(f"  {cond:28} {c['base']:5} {c['candidate']:5} +{c['gains']:<4} -{c['losses']:<4} "
                  f"{c['net']:+4} {c['interval']} {c['clusters_up']}/{c['clusters_down']} of {c['queries']}")
        for arm in ('present', 'absent', 'relatives'):
            e = t[f'errors_{arm}']
            print(f"  {arm}: " + '; '.join(
                f"({g}) pairs {e[g]['base']} -> {e[g]['candidate']} (+{len(e[g]['added'])} -{len(e[g]['dropped'])}), "
                f"query-file {e[g]['query_file']['base']} -> {e[g]['query_file']['candidate']}" for g in ('c', 'd')))
    for name, b in out['bars'].items():
        for k, v in b.items():
            val = v['value']
            shown = ({'net': val['net'], 'interval': val['interval']} if 'net' in val else
                     {'base': val['base'], 'candidate': val['candidate'], 'added': val['added'],
                      'dropped': val['dropped']})
            print(f"  {name} {k}: {shown} ({v['bar']}): {'holds' if v['holds'] else 'FAILS'}")
    print(f"seconds per query {out['seconds_per_query']}; index build {out['index_build_seconds']}")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest='command', required=True)
    p = sub.add_parser('rules')
    p.add_argument('--system', nargs=3, action='append', required=True, metavar=('NAME', 'REPORTS', 'CHAINS'))
    p.add_argument('out')
    p = sub.add_parser('draw')
    p.add_argument('--seed', type=int, required=True)
    p.add_argument('--present', type=int, required=True)
    p.add_argument('--absent', type=int, required=True)
    p.add_argument('--relatives', type=int, required=True)
    p.add_argument('--exposed', required=True)
    p.add_argument('out')
    p = sub.add_parser('score')
    p.add_argument('panel')
    p.add_argument('--system', nargs=3, action='append', required=True, metavar=('NAME', 'REPORT', 'CHAINS'))
    p.add_argument('--rule', nargs=3, action='append', metavar=('NAME', 'A', 'T'),
                   help='a rule in hits for a system without a frozen one (seen data only)')
    p.add_argument('--verdicts', default=np_.VERDICTS)
    p.add_argument('--same-titles', default=np_.SAME_TITLES)
    p.add_argument('--registered', action='store_true')
    p.add_argument('--secondary', action='store_true',
                   help='the labelled secondary reading with the trial verdicts or same titles')
    p.add_argument('out')
    args = parser.parse_args(argv)
    if args.command != 'draw' and any(s[0] not in SYSTEMS for s in args.system):
        sys.exit(f'systems are {SYSTEMS}')
    {'rules': cmd_rules, 'draw': cmd_draw, 'score': cmd_score}[args.command](args)


if __name__ == '__main__':
    main()
