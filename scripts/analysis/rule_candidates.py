#!/usr/bin/env python3
"""Session 102: candidate statements of the invariant engine's acceptance
rule, computed from saved reports (docs/brief-102.md, "The candidates").

    rule_candidates.py derive CONFIG.json          pooled thresholds
    rule_candidates.py table CONFIG.json [RULES]   counts per configuration
    rule_candidates.py baseline CONFIG.json        B alone (reproduction)

A configuration's evaluation is the 262-track protocol (`protocol`), sweeps
and scans with classes (`sweeps`, `scans`), generated-mix reports
(`mixes`) or one UnmixDB report with its truth (`external`, `truth`). A
CONFIG marked `"fresh": true` is evaluated only under frozen thresholds.

CONFIG names, per configuration, its quota, its own rule (hits), its
calibration runs and its evaluation runs (see work/s102/stage1.json).
RULES is `NAME=T,...` to evaluate frozen thresholds instead of deriving
them. The classes of other detections are session 96's
(`relation_classes.py`, moved from `work/s96/classes.py` in session 112).
Relative paths in CONFIG, and the relations the classes read, resolve
against the data root: `GUNFINGER_ROOT`, or the current directory (run it
from the main checkout, where `work/` lives). Standard library only;
reads reports, writes nothing.

Every candidate keeps the window condition: a detection can be confident
only with hits in 3 windows or more.
  B   raw hits against the configuration's own rule
  B1  raw hits against one threshold
  A   hits x 20 / quota
  D   hits / max(R, 10 x quota / 20), R the strongest other-cluster
      detection of the same query, any windows
  DA  D, and A of at least 25
"""
import json
import math
import os
import sys

ROOT = os.environ.get('GUNFINGER_ROOT', os.getcwd())
CANDIDATES = ['B', 'B1', 'A', 'D', 'DA']
RATIOS = {'D', 'DA'}
FLOOR_A = 25
MIN_WINDOWS = 3
SHARED = ['shared-material-seed-2026-development', 'shared-material-2-seed-2026-development']


def load(p):
    with open(p if os.path.isabs(p) else os.path.join(ROOT, p)) as f:
        return json.load(f)


# The statistics.

def scaled(hits, quota):
    return hits * 20 / quota


def floor_hits(quota):
    return 10 * quota / 20


def statistic(cand, hits, runner_up, quota):
    if cand in ('B', 'B1'):
        return hits
    if cand == 'A':
        return scaled(hits, quota)
    return hits / max(runner_up, floor_hits(quota))


def floor_ok(cand, hits, quota):
    return cand != 'DA' or scaled(hits, quota) >= FLOOR_A


def passes(cand, threshold, det, quota, own):
    """det: dict with hits, windows, R."""
    if det['windows'] < MIN_WINDOWS:
        return False
    if cand == 'B':
        return det['hits'] >= own
    if not floor_ok(cand, det['hits'], quota):
        return False
    return statistic(cand, det['hits'], det['R'], quota) >= threshold


def round_up(value, step):
    return round(math.ceil(value / step - 1e-9) * step, 10)


def derive(cand, strongest, weakest):
    """0304's procedure: twice the strongest false, rounded up (5 hits or
    0.1 for ratios); on a collision with the weakest identifying, their
    geometric mean (0391)."""
    ratio = cand in RATIOS
    t = round_up(2 * strongest, 0.1 if ratio else 5)
    note = ''
    if t >= weakest:
        g = math.sqrt(weakest * strongest)
        t = round(g, 2) if ratio else round(g)
        note = 'collision: the geometric mean'
    return t, note


# Clusters and the runner-up.

class Clusters:
    def __init__(self, paths):
        self.of = {}
        n = 0
        for p in paths:
            for members in load(p)['duplicates']:
                keys = {self.of[m] for m in members if m in self.of}
                k = min(keys) if keys else n
                n += 1
                for m in members:
                    self.of[m] = k
                for other in keys - {k}:
                    for a, v in list(self.of.items()):
                        if v == other:
                            self.of[a] = k

    def key(self, asset):
        return self.of.get(asset, asset)


def overlaps(a, b):
    return a['start_seconds'] < b['end_seconds'] and b['start_seconds'] < a['end_seconds']


def runner_up(det, pool, clusters, by_span):
    """The hits of the strongest detection in pool of an asset outside
    det's cluster (by_span: only those whose span overlaps det's)."""
    k = clusters.key(det['asset'])
    return max((x['hits'] for x in pool if clusters.key(x['asset']) != k
                and (not by_span or overlaps(x, det))), default=0)


def is_right(d):
    return bool(d.get('correct') or d.get('same_title'))


def classes_module():
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import relation_classes
    return relation_classes


# Runs with classes: (calibration and NAS evaluation). A query is
# dict(held_out, rights=[det], others=[det with cls]).

def classed_sweep(rel, path, ladder, clusters):
    c = classes_module()
    lq = c.sweep_queries(os.path.join(ROOT, ladder))
    out = []
    for k, q in c.sweep_queries(os.path.join(ROOT, path)).items():
        rights, others = [], []
        for d in q['detections']:
            det = dict(asset=d['asset'], hits=d['hits'], windows=d['windows'],
                       R=runner_up(d, q['detections'], clusters, False))
            if is_right(d):
                rights.append(det)
                continue
            key = rel.key(d['asset'])
            w = max((x['hits'] for x in lq[k]['detections'] if rel.key(x['asset']) == key), default=0)
            det['cls'] = c.classify(rel, 'invariant', [q['asset']], d['asset'], w)[0]
            others.append(det)
        out.append(dict(kind='sweep', run=os.path.basename(path), held_out=q['held_out'],
                        rights=rights, others=others))
    return out


def classed_scan(rel, path, ladder, clusters):
    c = classes_module()
    r = load(path)
    everything = r['detections'] + r['false_candidates']
    run = c.scan_run(rel, 'invariant', os.path.join(ROOT, path), os.path.join(ROOT, ladder))
    tracks = []
    for t in r['tracks']:
        if not t['referenced']:
            continue
        s = t.get('strongest_credited')
        if s:
            tracks.append(dict(asset=s['asset'], hits=s['hits'], windows=s['windows'],
                               R=runner_up(s, everything, clusters, True)))
        else:
            tracks.append(None)
    others = [dict(asset=d['asset'], hits=d['hits'], windows=d['windows'], cls=d['cls'],
                   R=runner_up(d, everything, clusters, True)) for d in run.items[0]['others']]
    return [dict(kind='scan', held_out=False, tracks=tracks, others=others)]


def classed_runs(rel, spec):
    clusters = Clusters(spec['clusters'])
    out = []
    for path, ladder in spec.get('sweeps', []):
        out += classed_sweep(rel, path, ladder, clusters)
    for path, ladder in spec.get('scans', []):
        out += classed_scan(rel, path, ladder, clusters)
    return out


def identifying(cand, query, quota):
    """The statistic of the query's identifying detections in 3 windows or
    more (sweep: one, the best by the statistic; scan: one per track)."""
    def ok(d):
        return d and d['windows'] >= MIN_WINDOWS and floor_ok(cand, d['hits'], quota)
    if query['kind'] == 'sweep':
        if query['held_out']:
            return []
        vals = [statistic(cand, d['hits'], d['R'], quota) for d in query['rights'] if ok(d)]
        return [max(vals)] if vals else []
    return [statistic(cand, d['hits'], d['R'], quota) for d in query['tracks'] if ok(d)]


def calibrate(cand, configs, data):
    strongest, weakest, where_s, where_w = 0.0, math.inf, None, None
    for name, cfg in configs.items():
        q = cfg['quota']
        for query in data[name]['calibration']:
            for d in query['others']:
                if d['cls'] == 'iii' and floor_ok(cand, d['hits'], q):
                    s = statistic(cand, d['hits'], d['R'], q)
                    if s > strongest:
                        strongest, where_s = s, (name, d['asset'], d['hits'], d['windows'], d['R'])
            for s in identifying(cand, query, q):
                if s < weakest:
                    weakest, where_w = s, name
    t, note = derive(cand, strongest, weakest)
    return dict(threshold=t, strongest=strongest, weakest=weakest, note=note,
                strongest_at=where_s, weakest_at=where_w)


# Evaluation.

def eval_classed(cand, t, queries, quota, own):
    right = lost = gained = iii = ii = 0
    by_run = {}
    for query in queries:
        if query['kind'] == 'sweep':
            if not query['held_out']:
                a = any(passes(cand, t, d, quota, own) for d in query['rights'])
                b = any(passes('B', t, d, quota, own) for d in query['rights'])
                right += a
                lost += b and not a
                gained += a and not b
                run = by_run.setdefault(query['run'], dict(right=0, lost=0, gained=0, iii=0))
                run['right'] += a
                run['lost'] += b and not a
                run['gained'] += a and not b
                run['iii'] += sum(1 for d in query['others'] if d['cls'] == 'iii' and passes(cand, t, d, quota, own))
        else:
            for d in query['tracks']:
                if d is None:
                    continue
                a = passes(cand, t, d, quota, own)
                b = passes('B', t, d, quota, own)
                right += a
                lost += b and not a
                gained += a and not b
        for d in query['others']:
            if passes(cand, t, d, quota, own):
                if d['cls'] == 'iii':
                    iii += 1
                else:
                    ii += 1
    return dict(right=right, kept=right - gained, lost=lost, gained=gained, iii=iii, ii=ii, by_run=by_run)


def mix_queries(report, clusters):
    """A generated-mix or `external-mixes` report: per play the detections
    of its file's cluster whose spans overlap the play's, and per mix every
    detection that overlaps no play of its cluster (a wrong entry if it
    passes). Detections are the mix's whole list with the score's false
    candidates (a shortlist) joined in."""
    out = []
    for mm in report['mixes']:
        pool = {(d['asset'], d['start_seconds'], d['end_seconds'], d['hits'], d['windows']): d
                for d in mm['detections'] + mm['score']['false_candidates']}
        pool = list(pool.values())
        truths = [p['truth'] for p in mm['score']['plays']]
        for position, t in enumerate(truths, 1):
            k = clusters.key(t['asset'])
            dets = [dict(hits=d['hits'], windows=d['windows'], right=True,
                         R=runner_up(d, pool, clusters, True))
                    for d in pool if clusters.key(d['asset']) == k and overlaps(d, t)]
            out.append(dict(panel='mixes', held_out=t['held_out'], dets=dets,
                            mix=mm['mix']['name'], position=position, asset=t['asset']))
        wrong = [dict(hits=d['hits'], windows=d['windows'], right=False,
                      R=runner_up(d, pool, clusters, True))
                 for d in pool
                 if not any(clusters.key(t['asset']) == clusters.key(d['asset']) and overlaps(d, t)
                            for t in truths)]
        out.append(dict(panel='mixes-wrong', held_out=True, dets=wrong, mix=mm['mix']['name'], position=None))
    return out


def external_queries(report, truth_path):
    """UnmixDB's `external-mixes` report: whole plays only, by
    unmixdb_tables's truth, every file its own cluster (brief 97, D2);
    every wrong-entry list kept."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import unmixdb_tables
    truth = unmixdb_tables.load_truth(truth_path if os.path.isabs(truth_path) else os.path.join(ROOT, truth_path))
    out, seen = [], set()
    for q in mix_queries(load(report), Clusters([])):
        if q['position'] is not None:
            key = (q['mix'], q['position'])
            if key not in truth or truth[key]['asset'] != q['asset'] or key in seen:
                sys.exit(f'{key}: not in the truth, of another file, or twice in the report')
            seen.add(key)
            if not truth[key]['whole']:
                continue
        out.append(q)
    mixes = {m for m, _ in seen}
    if seen != {k for k in truth if k[0] in mixes}:
        sys.exit('the report scores a mix without all of its plays')
    return out


def reports_base(work):
    prof_file = os.path.join(ROOT, work, 'profile.txt')
    base = os.path.join(ROOT, work, 'reports', 'engine-invariant')
    if os.path.exists(prof_file):
        variant = os.path.join(base, 'variant-' + open(prof_file).read().strip())
        if os.path.isdir(variant):  # the default profile's reports have no variant directory
            base = variant
    return base


def protocol_queries(work, cluster_files):
    """The 262-track protocol's panels as lists of detections labelled
    right or wrong (shared panels: by role); right answers counted as
    work/s101/at_rule.py counts them."""
    base = reports_base(work)
    clusters = Clusters(cluster_files)
    out = []
    for f in ['sweep-seed-2026', 'sweep-seed-2027', 'sweep-seed-2028', 'sweep-seed-2029',
              'sweep-seed-2026-half-bin', 'sweep-seed-2026-key-lock']:
        for q in load(f'{base}/{f}.json')['queries']:
            dets = [dict(asset=d['asset'], hits=d['hits'], windows=d['windows'], right=is_right(d),
                         R=runner_up(d, q['detections'], clusters, False)) for d in q['detections']]
            out.append(dict(panel='sweeps', held_out=q['held_out'], dets=dets))
    for q in load(f'{base}/robust-seed-2026.json')['queries']:
        dets = []
        if q['best_hits'] > 0:
            dets.append(dict(hits=q['best_hits'], windows=q['best_windows'], right=True,
                             R=q['strongest_wrong_hits']))
        if q['strongest_wrong_hits'] > 0:
            # robust keeps only the strongest wrong detection's hits, not its windows:
            # it is counted as if in 3 windows, apart from the other panels' wrong answers
            dets.append(dict(hits=q['strongest_wrong_hits'], windows=MIN_WINDOWS, right=False,
                             R=q['best_hits'], bound=True))
        out.append(dict(panel='robust', held_out=q['held_out'], dets=dets))
    out += mix_queries(load(f'{base}/mixes-seed-2026.json'), clusters)
    for name in ['stakka-skynet-knowledge', 'razorjack-2003-03-29', 'nocny-trans-vertical-2002-08-23']:
        sc = load(f'{base}/scan-{name}.json')
        everything = sc['detections'] + sc['false_candidates']
        for t in sc['tracks']:
            if not t['referenced']:
                continue
            s = t.get('strongest_credited')
            dets = [dict(hits=s['hits'], windows=s['windows'], right=True,
                         R=runner_up(s, everything, clusters, True))] if s else []
            out.append(dict(panel='scans', held_out=False, dets=dets))
        # the scorer's false candidates are every detection matching no track
        wrong = [dict(hits=d['hits'], windows=d['windows'], right=False,
                      R=runner_up(d, everything, clusters, True)) for d in sc['false_candidates']]
        out.append(dict(panel='scans-wrong', held_out=True, dets=wrong))
    shared_clusters = Clusters(cluster_files + [os.path.join(ROOT, work, 'reports', 'library-other', 'duplicate-clusters.json')])
    for name in SHARED:
        for q in load(f'{base}/library-other/{name}.json')['results']:
            if q['index'] != 'played left out':
                continue
            dets = [dict(hits=d['hits'], windows=d['windows'], right=False, role=d['role'],
                         R=runner_up(d, q['detections'], shared_clusters, False)) for d in q['detections']]
            out.append(dict(panel='shared-' + name.split('-seed')[0], held_out=True, dets=dets))
    return out


def eval_protocol(cand, t, queries, quota, own):
    """Right answers kept, lost and gained against the own rule; wrong
    answers (robust's bound apart); related versions named on the shared
    panels with the played file left out; also the shared panels' queries
    with a confident detection of role `other`."""
    right = lost = gained = wrong = bound = other = 0
    related = {}
    for query in queries:
        p = query['panel']
        if p.startswith('shared'):
            rel = [d for d in query['dets'] if d['role'] == 'related']
            related[p] = related.get(p, 0) + any(passes(cand, t, d, quota, own) for d in rel)
            other += any(passes(cand, t, d, quota, own) for d in query['dets'] if d['role'] == 'other')
            continue
        rights = [d for d in query['dets'] if d['right']]
        if not query['held_out']:
            a = any(passes(cand, t, d, quota, own) for d in rights)
            b = any(passes('B', t, d, quota, own) for d in rights)
            right += a
            lost += b and not a
            gained += a and not b
        for d in query['dets']:
            if not d['right'] and passes(cand, t, d, quota, own):
                if d.get('bound'):
                    bound += 1
                else:
                    wrong += 1
    return dict(right=right, kept=right - gained, lost=lost, gained=gained, wrong=wrong,
                robust_wrong_bound=bound, related=sum(related.values()), related_by_panel=related,
                shared_other=other)


def eval_mixes(cand, t, queries, quota, own):
    right = lost = gained = wrong = 0
    for query in queries:
        rights = [d for d in query['dets'] if d['right']]
        if query['position'] is not None and not query['held_out']:
            a = any(passes(cand, t, d, quota, own) for d in rights)
            b = any(passes('B', t, d, quota, own) for d in rights)
            right += a
            lost += b and not a
            gained += a and not b
        wrong += sum(1 for d in query['dets'] if not d['right'] and passes(cand, t, d, quota, own))
    return dict(right=right, kept=right - gained, lost=lost, gained=gained, wrong=wrong)


def build(config):
    c = load(config)
    configs = c['configurations']
    rel = classes_module().Relations.under(ROOT)
    data = {}
    for name, cfg in configs.items():
        data[name] = dict(calibration=classed_runs(rel, cfg['calibration']) if 'calibration' in cfg else [])
        ev = cfg['evaluation']
        if 'protocol' in ev:
            data[name]['protocol'] = protocol_queries(ev['protocol'], ev['clusters'])
        elif 'mixes' in ev:
            clusters = Clusters(ev['clusters'])
            data[name]['mixes'] = [q for p in ev['mixes'] for q in mix_queries(load(p), clusters)]
        elif 'external' in ev:
            data[name]['mixes'] = external_queries(ev['external'], ev['truth'])
        else:
            data[name]['classed'] = classed_runs(rel, ev)
    return c, configs, data


def thresholds(configs, data, frozen=None):
    out = {}
    for cand in CANDIDATES:
        if cand == 'B':
            out[cand] = dict(threshold=None, note='own rule per configuration')
        elif frozen and cand in frozen:
            out[cand] = dict(threshold=frozen[cand], note='frozen')
        elif frozen:
            continue
        else:
            out[cand] = calibrate(cand, configs, data)
    return out


def table(configs, data, ts):
    rows = []
    for cand, info in ts.items():
        for name, cfg in configs.items():
            q = cfg['quota']
            rules = [(cand, cfg['own_rule'])]
            label = 'B@{}' if cand == 'B' else cand + ' against {}'
            rules += [(label.format(r), r) for r in cfg.get('other_rules', [])]
            for label, own in rules:
                if 'protocol' in data[name]:
                    r = eval_protocol(cand, info['threshold'], data[name]['protocol'], q, own)
                elif 'mixes' in data[name]:
                    r = eval_mixes(cand, info['threshold'], data[name]['mixes'], q, own)
                else:
                    r = eval_classed(cand, info['threshold'], data[name]['classed'], q, own)
                rows.append(dict(candidate=label, configuration=name, threshold=info['threshold'], **r))
    return rows


def main():
    sys.dont_write_bytecode = True
    cmd, config = sys.argv[1], sys.argv[2]
    c, configs, data = build(config)
    frozen = None
    if len(sys.argv) > 3:
        frozen = {k: float(v) for k, v in (a.split('=') for a in sys.argv[3].split(','))}
    if cmd == 'baseline':
        ts = {'B': dict(threshold=None, note='own rule per configuration')}
        cmd = 'table'
    elif c.get('fresh') and frozen != c.get('registered'):
        sys.exit(f"a configuration marked fresh is evaluated only under its registered thresholds {c.get('registered')}")
    else:
        ts = thresholds(configs, data, frozen)
    for name, expected in c.get('baseline_expected', {}).items():
        got = table({name: configs[name]}, {name: data[name]}, {'B': dict(threshold=None)})[0]
        if any(got[k] != v for k, v in expected.items()):
            sys.exit(f'{name}: the own rule gives {got}, not the expected {expected}; fix the counting first')
    for cand, info in ts.items():
        print(f'{cand}: {json.dumps(info)}')
    if cmd == 'table':
        for r in table(configs, data, ts):
            print(json.dumps(r))


if __name__ == '__main__':
    main()
