#!/usr/bin/env python3
"""Session 105: candidate rules on the invariant engine's windows, from
saved reports and the lines `--chain-windows` wrote beside them
(docs/brief-105.md, "The candidates").

    window_rule.py check CONFIG.json            joins, and each own rule
    window_rule.py derive CONFIG.json           pooled settings
    window_rule.py table CONFIG.json [RULES]    counts per configuration

CONFIG has session 102's form (work/s102/stage1.json) with the chain
lines beside each report: calibration `sweeps` and `scans` as [report,
ladder witness, chains]; evaluation `protocol` (a work directory) with
`chains` (the directory of its chain files, named as the reports), NAS
`sweeps` and `scans` as in calibration, `mixes` as [report, chains],
`robust` as [report, chains] with `run_rule`, or `external` (UnmixDB's
report) with `chains` and `truth`.
RULES is `NAME=V,...` (frozen settings; `U` takes those of T3 and W2,
`AT` that of T3).
A CONFIG marked `"fresh": true` is evaluated only under its registered
settings. Standard library only; reads reports, writes nothing.

Scaled hits a_i = h_i x 20 / quota per line of the chain, A their sum,
P = end_seconds - start_seconds. A58 and T3 (and so AT) are decided in
exact arithmetic, as the harness's `--invariant-rule a58-or-t3-44`
decides them: a window counts when 4 x h_i >= quota, and a sum of hits
H reaches S scaled hits when 20 x H >= S x quota.
  B    hits >= the configuration's own rule, in 3 windows
  A58  A >= 58, in 3 windows
  W3   the third-strongest window's a_i >= w
  T3   at least 3 windows with a_i >= 5, their sum >= T
  W2   the second-strongest window's a_i >= w, and P >= 15 s
  U    T3 or W2
  AT   A58 or T3 (session 108)
  G    A or T3 with free settings (session 122, `general`; used by
       `rule_after_listening.py protocol`, not by this script's commands)

What a replay can certify. Sweeps, `robust`, generated mixes and UnmixDB
keep every detection with its chain, so a rule is replayed on all of
them: a play or query is right when any of its detections passes, so a
lower-total chain that passes beside a higher one that fails is counted
(test `test_a_lower_chain_that_passes_beside_a_higher_that_fails`). For
a track, a scan replay reads only the strongest credited detection by
hits (`strongest_credited`), though the invariant engine's scan report
keeps every detection: a weaker credited detection that passes is not
seen, and the strongest may lack the windows a rule asks for, so its
identified tracks are a lower bound under every rule. Its wrong entries
are replayed on `false_candidates`, which for the invariant engine holds
every detection that matches no track.

A protocol row's `related` counts the shared panels' queries with the
played file left out on which some detection of a related version
passes, each query once; `related_by_panel` splits it by panel and
`shared_queries` gives each panel's number of such queries.

Under AT the rows of classed sweeps and scans and of the protocol and
`robust` also list `newly`: the detections it makes confident that A58
does not, other than right answers (class (ii) and (iii) with the
query's start, speed and the ladder's hits on the same pair; `robust`'s
detections of role same title with the query's condition, number and
speed). Mixes rows have no such list.
"""
import json
import math
from fractions import Fraction
import os
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rule_candidates as rc  # noqa: E402

ROOT = rc.ROOT
DERIVED = ['W3', 'T3', 'W2']
COUNTED = 5
MIN_SPAN = 15.0
BRIEF = 40.0
SHARED = rc.SHARED


def load(p):
    return rc.load(p)


def chains(p):
    with open(p if os.path.isabs(p) else os.path.join(ROOT, p)) as f:
        return [json.loads(line) for line in f]


def key(d):
    return (d['asset'], d['hits'], d['windows'], d['start_seconds'], d['end_seconds'])


def det_of(d, line):
    """A detection with its chain's hits per window and its span."""
    if sum(x[1] for x in line['lines']) != d['hits'] or len(line['lines']) != d['windows']:
        sys.exit(f'{d["asset"]}: the chain does not hold the reported hits and windows')
    if any(a[0] >= b[0] for a, b in zip(line['lines'], line['lines'][1:])):
        sys.exit(f'{d["asset"]}: the chain\'s windows are not strictly increasing')
    return dict(asset=d['asset'], hits=d['hits'], windows=d['windows'],
                lines=[x[1] for x in line['lines']],
                span=line['end_seconds'] - line['start_seconds'])


# The statistics.

def scaled(det, quota):
    return [h * 20 / quota for h in det['lines']]


def statistic(cand, det, quota):
    a = scaled(det, quota)
    s = sorted(a, reverse=True)
    if cand == 'A58':
        return sum(a) if len(a) >= 3 else 0
    if cand == 'W3':
        return s[2] if len(s) >= 3 else 0
    if cand == 'T3':
        counted = [x for x in a if x >= COUNTED]
        return sum(counted) if len(counted) >= 3 else 0
    if cand == 'W2':
        return s[1] if len(s) >= 2 and det['span'] >= MIN_SPAN else 0
    raise ValueError(cand)


def reaches(hits, setting, quota):
    """Whether hits x 20 / quota reaches `setting` scaled hits, by
    cross-multiplication in exact rationals (the harness's `Union`)."""
    return 20 * hits >= Fraction(setting) * quota


def passes(cand, setting, det, quota, own):
    if cand == 'B':
        return det['windows'] >= 3 and det['hits'] >= own
    if cand == 'U':
        return passes('T3', setting['T3'], det, quota, own) or passes('W2', setting['W2'], det, quota, own)
    if cand == 'AT':
        return passes('A58', 58, det, quota, own) or passes('T3', setting, det, quota, own)
    if cand == 'G':
        return general(setting, det, quota)
    if cand == 'A58':
        return len(det['lines']) >= 3 and reaches(sum(det['lines']), setting, quota)
    if cand == 'T3':
        counted = [h for h in det['lines'] if 4 * h >= quota]
        return len(counted) >= 3 and reaches(sum(counted), setting, quota)
    s = statistic(cand, det, quota)
    return s > 0 and s >= setting - 1e-9


def general(setting, det, quota):
    """Session 122's two clauses with free settings, `setting` a dict:
    at least 3 windows whose hits sum to A scaled hits, or at least K
    windows (default 3) of at least F scaled hits each (default 5) whose
    sum reaches T (T of 0 drops the clause). Exact, as `passes`."""
    lines = det['lines']
    if len(lines) >= 3 and reaches(sum(lines), setting['A'], quota):
        return True
    if not setting.get('T'):
        return False
    counted = [h for h in lines if 20 * h >= Fraction(setting.get('F', COUNTED)) * quota]
    return len(counted) >= setting.get('K', 3) and reaches(sum(counted), setting['T'], quota)


def derive(cand, strongest, weakest):
    """0304's idea on the candidate's statistic: twice the strongest
    false, rounded up (a whole scaled hit; 5 for T3); on a collision, the
    geometric mean with the weakest identifying, rounded (0391)."""
    step = 5 if cand == 'T3' else 1
    t = math.ceil(2 * strongest / step - 1e-9) * step
    if t >= weakest:
        return round(math.sqrt(weakest * strongest)), 'collision: the geometric mean'
    return t, ''


# Joins: a report's queries to the chain lines written beside it.

SWEEP_LABEL = re.compile(r'/(\d{3})-([^/]*?)\.[A-Za-z0-9]+$')


def sweep_lines(report, lines):
    """Per report query, in order, its chain line: by the render's label
    (the seed's directory, the draw's number and the speed), the
    detections and their speeds checked."""
    by = {}
    for line in lines:
        m = SWEEP_LABEL.search(line['label'] or '')
        if not m:
            sys.exit(f'a sweep line without a render label: {line["label"]}')
        if 'seed' in report and f'/seed-{report["seed"]}/' not in line['label']:
            sys.exit(f'a sweep line of another seed: {line["label"]}')
        speed = re.match(r'[+-]?\d+(\.\d+)?', m.group(2))
        by.setdefault(int(m.group(1)), []).append((float(speed.group(0)), line))
    draws = []
    out = []
    for q in report['queries']:
        ident = (q['asset'], q['start_seconds'])
        if ident not in draws:
            draws.append(ident)
        found = [line for s, line in by.get(draws.index(ident), []) if abs(s - q['speed_percent']) < 1e-6]
        if len(found) != 1:
            sys.exit(f'{q["asset"]} at {q["speed_percent"]}: {len(found)} chain lines')
        line = found[0]
        got = [(d['asset'], d['hits'], d['windows']) for d in line['detections']]
        want = [(d['asset'], d['hits'], d['windows']) for d in q['detections']]
        speeds = all(abs((t['speed'] - 1) * 100 - d['speed_percent']) < 1e-6
                     for t, d in zip(line['detections'], q['detections']) if 'speed_percent' in d)
        if got != want or not speeds:
            sys.exit(f'{q["asset"]} at {q["speed_percent"]}: the chain line holds other detections')
        out.append(line)
    return out


def by_key(line):
    return {key(d): d for d in line['detections']}


def scan_line(report, lines, where):
    """The one chain line of a scan, holding every detection it reports."""
    if len(lines) != 1:
        sys.exit(f'{where}: {len(lines)} chain lines for one scan')
    dets = by_key(lines[0])
    reported = report['detections'] + report['false_candidates'] + [
        t['strongest_credited'] for t in report['tracks'] if t.get('strongest_credited')]
    if any(key(d) not in dets for d in reported):
        sys.exit(f'{where}: the chain line lacks a reported detection')
    return dets


def content_line(dets, lines, used=None):
    """The chain line whose detections are exactly `dets` (with spans)."""
    want = sorted(key(d) for d in dets)
    found = [i for i, line in enumerate(lines) if sorted(key(d) for d in line['detections']) == want]
    if not found:
        sys.exit('no chain line holds a report query\'s detections')
    distinct = {json.dumps(lines[i]['detections'], sort_keys=True) for i in found}
    if len(distinct) > 1:
        sys.exit('two chain lines with the same detections differ in their windows')
    return lines[found[0]]


# Calibration and NAS evaluation, with classes.

def classed_sweep(rel, path, ladder, chain_path):
    c = rc.classes_module()
    report = load(path)
    lq = c.sweep_queries(os.path.join(ROOT, ladder))
    out = []
    for q, line in zip(report['queries'], sweep_lines(report, chains(chain_path))):
        k = (q['asset'], round(q['start_seconds'], 3), round(q['speed_percent'], 3))
        rights, others = [], []
        for d, t in zip(q['detections'], line['detections']):
            det = det_of(d | dict(start_seconds=t['start_seconds'], end_seconds=t['end_seconds']), t)
            if rc.is_right(d):
                rights.append(det)
                continue
            kk = rel.key(d['asset'])
            w = max((x['hits'] for x in lq[k]['detections'] if rel.key(x['asset']) == kk), default=0)
            det['cls'] = c.classify(rel, 'invariant', [q['asset']], d['asset'], w)[0]
            det['query'] = q['asset']
            det['query_start'] = q['start_seconds']
            det['query_speed'] = q['speed_percent']
            det['ladder'] = w
            others.append(det)
        out.append(dict(kind='sweep', run=os.path.basename(path), held_out=q['held_out'],
                        rights=rights, others=others))
    return out


def classed_scan(rel, path, ladder, chain_path):
    c = rc.classes_module()
    r = load(path)
    dets = scan_line(r, chains(chain_path), chain_path)
    run = c.scan_run(rel, 'invariant', os.path.join(ROOT, path), os.path.join(ROOT, ladder))
    tracks = []
    for t in r['tracks']:
        if not t['referenced']:
            continue
        s = t.get('strongest_credited')
        tracks.append(det_of(s, dets[key(s)]) if s else None)
    others = []
    for d in run.items[0]['others']:
        det = det_of(d, dets[key(d)])
        det['cls'] = d['cls']
        others.append(det)
    return [dict(kind='scan', held_out=False, tracks=tracks, others=others)]


def classed_runs(rel, spec):
    out = []
    for path, ladder, chain_path in spec.get('sweeps', []):
        out += classed_sweep(rel, path, ladder, chain_path)
    for path, ladder, chain_path in spec.get('scans', []):
        out += classed_scan(rel, path, ladder, chain_path)
    return out


def identifying(cand, query, quota):
    if query['kind'] == 'sweep':
        if query['held_out']:
            return []
        vals = [statistic(cand, d, quota) for d in query['rights']]
        vals = [v for v in vals if v > 0]
        return [max(vals)] if vals else []
    vals = [statistic(cand, d, quota) for d in query['tracks'] if d]
    return [v for v in vals if v > 0]


def calibrate(cand, configs, data):
    strongest, weakest, where_s, where_w = 0.0, math.inf, None, None
    for name, cfg in configs.items():
        q = cfg['quota']
        for query in data[name]['calibration']:
            for d in query['others']:
                s = statistic(cand, d, q)
                if d['cls'] == 'iii' and s > strongest:
                    strongest, where_s = s, (name, d['asset'], d['hits'], d['lines'], round(d['span'], 1))
            for s in identifying(cand, query, q):
                if s < weakest:
                    weakest, where_w = s, name
    if strongest == 0 or weakest == math.inf:
        sys.exit(f'{cand}: the calibration holds no class (iii) detection or no identifying one under the statistic')
    t, note = derive(cand, strongest, weakest)
    return dict(setting=t, strongest=strongest, weakest=weakest, note=note,
                strongest_at=where_s, weakest_at=where_w)


def compare(cand, setting, dets, quota, own, counts):
    a = any(passes(cand, setting, d, quota, own) for d in dets)
    for base, b_set in (('own', None), ('A58', 58)):
        b = any(passes('B' if base == 'own' else 'A58', b_set, d, quota, own) for d in dets)
        counts[f'lost_{base}'] += b and not a
        counts[f'gained_{base}'] += a and not b
    counts['right'] += a


def fresh_counts():
    return dict(right=0, lost_own=0, gained_own=0, lost_A58=0, gained_A58=0)


def with_kept(counts):
    """`kept` against each baseline: the right answers it also gives."""
    for base in ('own', 'A58'):
        counts[f'kept_{base}'] = counts['right'] - counts[f'gained_{base}']
    return counts


def newly(cand, setting, det, quota, own):
    return cand == 'AT' and passes(cand, setting, det, quota, own) and not passes('A58', 58, det, quota, own)


def named(det, quota, **extra):
    return dict(asset=det['asset'], hits=det['hits'], windows=det['windows'], lines=det['lines'],
                T3=statistic('T3', det, quota), **extra)


def eval_classed(cand, setting, queries, quota, own):
    counts = fresh_counts() | dict(iii=0, ii=0)
    new = []
    by_run = {}
    for query in queries:
        if query['kind'] == 'sweep':
            run = by_run.setdefault(query['run'], fresh_counts() | dict(iii=0))
            run['iii'] += sum(1 for d in query['others'] if d['cls'] == 'iii' and passes(cand, setting, d, quota, own))
            if not query['held_out']:
                compare(cand, setting, query['rights'], quota, own, counts)
                compare(cand, setting, query['rights'], quota, own, run)
        else:
            for d in query['tracks']:
                if d is not None:
                    compare(cand, setting, [d], quota, own, counts)
        for d in query['others']:
            if passes(cand, setting, d, quota, own):
                counts['iii' if d['cls'] == 'iii' else 'ii'] += 1
            if newly(cand, setting, d, quota, own):
                new.append(named(d, quota, cls=d['cls'], query=d.get('query'), start=d.get('query_start'),
                                 speed=d.get('query_speed'), ladder=d.get('ladder'), run=query.get('run')))
    out = with_kept(counts) | dict(by_run={k: with_kept(v) for k, v in by_run.items()})
    return out | dict(newly=new) if cand == 'AT' else out


# The 262-track protocol and generated mixes.

def mix_queries(report, lines, clusters, pairs=None):
    """Per play of each mix the detections overlapping it of its cluster or
    of a file judged to carry its title (ADR 0022, as the harness's mix
    scoring credits them; brief when the truth spans under 40 s), and per
    mix the detections overlapping no play they match. `pairs` are the
    same-title judgments (`same_titles()` when not given)."""
    pairs = same_titles() if pairs is None else pairs
    out = []
    by_stem = {}
    for line in lines:
        stem = os.path.splitext(os.path.basename(line['label'] or ''))[0]
        by_stem.setdefault(stem, []).append(line)
    for mm in report['mixes']:
        named = by_stem.get(mm['mix']['name'], [])
        if len(named) == 1:
            line = named[0]
            if sorted(key(d) for d in line['detections']) != sorted(key(d) for d in mm['detections']):
                sys.exit(f'{mm["mix"]["name"]}: its chain line holds other detections')
        elif named:
            sys.exit(f'{mm["mix"]["name"]}: {len(named)} chain lines')
        else:
            line = content_line(mm['detections'], lines)
        dets = by_key(line)
        unique = {key(d): d for d in mm['detections'] + mm['score']['false_candidates']}
        if any(k not in dets for k in unique):
            sys.exit(f'{mm["mix"]["name"]}: the chain line lacks a reported detection')
        pool = [det_of(d, dets[k]) | dict(start_seconds=d['start_seconds'], end_seconds=d['end_seconds'])
                for k, d in unique.items()]
        truths = [p['truth'] for p in mm['score']['plays']]
        accepted = []
        for t in truths:
            recording = members(clusters, t['asset'])
            accepted.append(recording | credited(pairs, clusters, recording))
        for position, (t, files) in enumerate(zip(truths, accepted), 1):
            mine = [dict(d, right=True) for d in pool if d['asset'] in files and rc.overlaps(d, t)]
            out.append(dict(panel='mixes', held_out=t['held_out'], dets=mine, mix=mm['mix']['name'],
                            position=position, asset=t['asset'],
                            brief=t['end_seconds'] - t['start_seconds'] < BRIEF))
        wrong = [dict(d, right=False) for d in pool
                 if not any(d['asset'] in files and rc.overlaps(d, t) for t, files in zip(truths, accepted))]
        out.append(dict(panel='mixes-wrong', held_out=True, dets=wrong, mix=mm['mix']['name'], position=None))
    return out


def external_queries(report, lines, truth_path):
    """UnmixDB's `external-mixes` report with its chain lines: whole plays
    only, by unmixdb_tables's truth, every file its own cluster (brief 97,
    D2), as session 102 joined them; every wrong-entry list kept."""
    import unmixdb_tables
    truth = unmixdb_tables.load_truth(truth_path if os.path.isabs(truth_path) else os.path.join(ROOT, truth_path))
    out, seen = [], set()
    for q in mix_queries(report, lines, rc.Clusters([])):
        if q['position'] is not None:
            k = (q['mix'], q['position'])
            if k not in truth or truth[k]['asset'] != q['asset'] or k in seen:
                sys.exit(f'{k}: not in the truth, of another file, or twice in the report')
            seen.add(k)
            if not truth[k]['whole']:
                continue
        out.append(q)
    missing = sorted({k[0] for k in truth} - {mm['mix']['name'] for mm in report['mixes']})
    if missing:
        sys.exit(f'the report lacks {len(missing)} mixes of the truth, the first {missing[0]}')
    absent = sorted(set(truth) - seen)
    if absent:
        sys.exit(f'the report lacks {len(absent)} plays of the truth, the first {absent[0]}')
    return out


def same_titles(path=None):
    """The same-title judgments of `docs/same-titles.txt` (or `path`), read
    as `titles.rs` reads them: a line that is neither blank, a comment nor
    a judgment of two different files, each judged once, is an error."""
    path = path or os.path.join(ROOT, 'docs', 'same-titles.txt')
    if not os.path.exists(path):
        sys.exit(f'{path}: no same-title judgments; run from the main checkout or set GUNFINGER_ROOT')
    return parse_same_titles(open(path).read(), path)


def parse_same_titles(text, where):
    pairs, seen = [], {}
    for number, line in enumerate(text.splitlines(), 1):
        if not line.strip() or line.startswith('#'):
            continue
        parts = line.split('\t')
        if parts[0].strip() != 'same-title' or len(parts) != 3:
            sys.exit(f'{where}, line {number}: `same-title` and two files, separated by tabs')
        a, b = parts[1], parts[2]
        if a == b or tuple(sorted((a, b))) in seen:
            sys.exit(f'{where}, line {number}: {a} and {b} are the same file or judged already')
        seen[tuple(sorted((a, b)))] = number
        pairs.append((a, b))
    return pairs


def credited(pairs, clusters, recording):
    out = set()
    for a, b in pairs:
        partner = b if a in recording else a if b in recording else None
        if partner:
            out |= {f for f, k in clusters.of.items() if k == clusters.key(partner)} | {partner}
    return out - recording


def members(clusters, asset):
    k = clusters.key(asset)
    return {f for f, kk in clusters.of.items() if kk == k} | {asset}


ROBUST_LABEL = re.compile(r'/([^/]+)/(\d{3})-(\d+\.\d{3})\.[A-Za-z0-9]+$')


def robust_queries(report, lines, clusters, rule, pairs=None):
    """`robust`'s queries with every detection, by role as the harness
    gives them (own, same title, the blend's partner, other); every own
    detection is kept. The report's best and strongest wrong figures, and
    its confident flag under the run's rule (hits in 3 windows), are
    checked. `pairs` are the same-title judgments (`same_titles()` when
    not given)."""
    pairs = same_titles() if pairs is None else pairs
    by = {}
    for line in lines:
        m = ROBUST_LABEL.search(line['label'] or '')
        if not m:
            sys.exit(f'a robust line without a query label: {line["label"]}')
        k = (m.group(1), int(m.group(2)), m.group(3))
        if k in by:
            sys.exit(f'two robust lines for {k}')
        if f'/seed-{report["seed"]}/' not in line['label']:
            sys.exit(f'a robust line of another seed: {line["label"]}')
        by[k] = line
    asset_of = {q['number']: q['asset'] for q in report['queries'] if q['condition'] == 'control'}
    out = []
    for q in report['queries']:
        line = by[(q['condition'], q['number'], f'{q["speed"]:.3f}')]
        own = members(clusters, q['asset'])
        title = credited(pairs, clusters, own)
        partner = set()
        if q['condition'].startswith(('blend', 'beatmatched', 'combined')):
            p = members(clusters, asset_of[(q['number'] + 1) % 40])
            partner = p | credited(pairs, clusters, p)
        dets, best, wrong, titled = [], (0, 0), 0, []
        for t in line['detections']:
            det = det_of(t, t)
            if t['asset'] in own:
                det['right'] = True
                if t['hits'] > best[0]:
                    best = (t['hits'], t['windows'])
            elif t['asset'] in title:
                titled.append(det | dict(query=q['asset']))
                continue
            elif t['asset'] in partner:
                continue
            else:
                det['right'] = False
                wrong = max(wrong, t['hits'])
            dets.append(det)
        confident = any(d['right'] and d['windows'] >= 3 and d['hits'] >= rule for d in dets)
        if best[0] != q['best_hits'] or wrong != q['strongest_wrong_hits'] or confident != q['confident']:
            sys.exit(f'robust {q["condition"]} {q["number"]} {q["speed"]}: the roles do not reproduce the report')
        out.append(dict(panel='robust', condition=q['condition'], number=q['number'], speed=q['speed'],
                        held_out=q['held_out'], dets=dets, title=titled))
    return out


def protocol_queries(work, chain_dir, cluster_files, rule):
    base = rc.reports_base(work)
    cd = chain_dir if os.path.isabs(chain_dir) else os.path.join(ROOT, chain_dir)
    clusters = rc.Clusters(cluster_files)
    out = []
    for f in ['sweep-seed-2026', 'sweep-seed-2027', 'sweep-seed-2028', 'sweep-seed-2029',
              'sweep-seed-2026-half-bin', 'sweep-seed-2026-key-lock']:
        report = load(f'{base}/{f}.json')
        for q, line in zip(report['queries'], sweep_lines(report, chains(f'{cd}/{f}.jsonl'))):
            dets = [det_of(d | dict(start_seconds=t['start_seconds'], end_seconds=t['end_seconds']), t)
                    | dict(right=rc.is_right(d)) for d, t in zip(q['detections'], line['detections'])]
            out.append(dict(panel='sweeps', held_out=q['held_out'], dets=dets))
    out += robust_queries(load(f'{base}/robust-seed-2026.json'), chains(f'{cd}/robust-seed-2026.jsonl'), clusters,
                          rule)
    out += mix_queries(load(f'{base}/mixes-seed-2026.json'), chains(f'{cd}/mixes-seed-2026.jsonl'), clusters)
    for name in ['stakka-skynet-knowledge', 'razorjack-2003-03-29', 'nocny-trans-vertical-2002-08-23']:
        sc = load(f'{base}/scan-{name}.json')
        dets = scan_line(sc, chains(f'{cd}/scan-{name}.jsonl'), name)
        for t in sc['tracks']:
            if not t['referenced']:
                continue
            s = t.get('strongest_credited')
            out.append(dict(panel='scans', held_out=False,
                            dets=[det_of(s, dets[key(s)]) | dict(right=True)] if s else []))
        out.append(dict(panel='scans-wrong', held_out=True,
                        dets=[det_of(d, dets[key(d)]) | dict(right=False) for d in sc['false_candidates']]))
    for name in SHARED:
        report = load(f'{base}/library-other/{name}.json')
        lines = chains(f'{cd}/{name}.jsonl')
        for q in report['results']:
            if q['index'] != 'played left out':
                continue
            line = content_line(q['detections'], lines)
            dk = by_key(line)
            dets = [det_of(d, dk[key(d)]) | dict(right=False, role=d['role']) for d in q['detections']]
            out.append(dict(panel='shared-' + name.split('-seed')[0], held_out=True, dets=dets))
    return out


def eval_protocol(cand, setting, queries, quota, own):
    counts = fresh_counts() | dict(wrong=0, robust_wrong=0, related=0, brief=0, brief_own=0, brief_A58=0, plays=0)
    panels, conditions, new, related, shared = {}, {}, [], {}, {}
    for query in queries:
        p = query['panel']
        ok = lambda d, c=cand, s=setting: passes(c, s, d, quota, own)  # noqa: E731
        for d in query.get('title', []):
            if newly(cand, setting, d, quota, own):
                new.append(named(d, quota, role='same title', query=d['query'], condition=query['condition'],
                                 number=query['number'], speed=query['speed']))
        if p.startswith('shared'):
            named_related = any(ok(d) for d in query['dets'] if d['role'] == 'related')
            counts['related'] += named_related
            related[p] = related.get(p, 0) + named_related
            shared[p] = shared.get(p, 0) + 1
            continue
        rights = [d for d in query['dets'] if d['right']]
        if not query['held_out']:
            compare(cand, setting, rights, quota, own, counts)
            pp = panels.setdefault(p, fresh_counts())
            compare(cand, setting, rights, quota, own, pp)
            if p == 'robust':
                compare(cand, setting, rights, quota, own, conditions.setdefault(query['condition'], fresh_counts()))
            if p == 'mixes':
                hit = any(ok(d) for d in rights)
                counts['plays'] += hit
                if query['brief']:
                    counts['brief'] += hit
                    counts['brief_own'] += any(passes('B', None, d, quota, own) for d in rights)
                    counts['brief_A58'] += any(passes('A58', 58, d, quota, own) for d in rights)
        wrong = sum(1 for d in query['dets'] if not d['right'] and ok(d))
        counts['robust_wrong' if p == 'robust' else 'wrong'] += wrong
    out = with_kept(counts) | (dict(related_by_panel=related, shared_queries=shared) if shared else {}) | dict(
        by_panel={k: with_kept(v) for k, v in panels.items()},
        robust_by_condition={k: with_kept(v) for k, v in conditions.items()})
    return out | dict(newly=new) if cand == 'AT' else out


def eval_mixes(cand, setting, queries, quota, own):
    counts = fresh_counts() | dict(wrong=0, brief=0, brief_own=0, brief_A58=0, brief_plays=0)
    for query in queries:
        rights = [d for d in query['dets'] if d['right']]
        if query['position'] is not None and not query['held_out']:
            compare(cand, setting, rights, quota, own, counts)
            if query['brief']:
                counts['brief_plays'] += 1
                counts['brief'] += any(passes(cand, setting, d, quota, own) for d in rights)
                counts['brief_own'] += any(passes('B', None, d, quota, own) for d in rights)
                counts['brief_A58'] += any(passes('A58', 58, d, quota, own) for d in rights)
        counts['wrong'] += sum(1 for d in query['dets'] if not d['right'] and passes(cand, setting, d, quota, own))
    return with_kept(counts)


def build(config):
    c = load(config)
    configs = c['configurations']
    rel = rc.classes_module().Relations.under(ROOT)
    data = {}
    for name, cfg in configs.items():
        data[name] = dict(calibration=classed_runs(rel, cfg['calibration']) if 'calibration' in cfg else [])
        ev = cfg['evaluation']
        if 'protocol' in ev:
            data[name]['protocol'] = protocol_queries(ev['protocol'], ev['chains'], ev['clusters'], ev['run_rule'])
        elif 'mixes' in ev:
            clusters = rc.Clusters(ev['clusters'])
            data[name]['mixes'] = [q for p, ch in ev['mixes'] for q in mix_queries(load(p), chains(ch), clusters)]
        elif 'external' in ev:
            data[name]['mixes'] = external_queries(load(ev['external']), chains(ev['chains']), ev['truth'])
        elif 'robust' in ev:
            clusters = rc.Clusters(ev['clusters'])
            data[name]['protocol'] = robust_queries(load(ev['robust'][0]), chains(ev['robust'][1]), clusters,
                                                    ev['run_rule'])
        else:
            data[name]['classed'] = classed_runs(rel, ev)
    return c, configs, data


def settings(configs, data, frozen=None):
    if frozen:
        out = {'A58': dict(setting=58, note='registered in session 102')}
        out |= {k: dict(setting=v, note='frozen') for k, v in frozen.items() if k in DERIVED}
        if 'T3' in frozen and 'W2' in frozen:
            out['U'] = dict(setting=dict(T3=frozen['T3'], W2=frozen['W2']), note='frozen')
        if 'T3' in frozen:
            out['AT'] = dict(setting=frozen['T3'], note='A58 or T3, frozen')
        return out
    out = {'A58': dict(setting=58, note='registered in session 102')}
    for cand in DERIVED:
        out[cand] = calibrate(cand, configs, data)
    out['U'] = dict(setting=dict(T3=out['T3']['setting'], W2=out['W2']['setting']), note='T3 or W2')
    return out


def table(configs, data, ts):
    rows = []
    for cand, info in [('B', dict(setting=None))] + list(ts.items()):
        for name, cfg in configs.items():
            q = cfg['quota']
            for own in [cfg['own_rule']] + cfg.get('other_rules', []):
                if 'protocol' in data[name]:
                    r = eval_protocol(cand, info['setting'], data[name]['protocol'], q, own)
                elif 'mixes' in data[name]:
                    r = eval_mixes(cand, info['setting'], data[name]['mixes'], q, own)
                else:
                    r = eval_classed(cand, info['setting'], data[name]['classed'], q, own)
                rows.append(dict(candidate=cand, configuration=name, own=own, setting=info['setting'], **r))
    return rows


def main():
    cmd, config = sys.argv[1], sys.argv[2]
    c, configs, data = build(config)
    frozen = None
    if len(sys.argv) > 3:
        frozen = {k: float(v) for k, v in (a.split('=') for a in sys.argv[3].split(','))}
    if c.get('fresh') and (not c.get('registered') or frozen != c['registered']):
        sys.exit(f"a configuration marked fresh is evaluated only under its registered settings {c.get('registered')}")
    if frozen and frozen.get('A58', 58) != 58:
        sys.exit('A58 is 58')
    if cmd == 'check':
        for r in table(configs, data, {}):
            print(json.dumps(r))
        return
    ts = settings(configs, data, frozen)
    for cand, info in ts.items():
        print(f'{cand}: {json.dumps(info)}')
    if cmd == 'table':
        for r in table(configs, data, ts):
            print(json.dumps(r))


if __name__ == '__main__':
    main()
