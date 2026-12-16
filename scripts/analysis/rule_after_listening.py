#!/usr/bin/env python3
"""Session 122: the invariant engine's acceptance rule derived again after
the listening of 2026-12-15 (docs/brief-122.md).

    rule_after_listening.py pool CONFIG.json OUT.json
    rule_after_listening.py strangers OUT.json [--top N]
    rule_after_listening.py curve OUT.json RULE...
    rule_after_listening.py classed WINDOW_RULE_CONFIG.json [--top N]
    rule_after_listening.py protocol WINDOW_RULE_CONFIG.json RULE...
    rule_after_listening.py registered OUT.json

CONFIG lists saved NAS-scale panel runs: {"sources": [{"name", "panel",
"report", "chains" (a `--chain-windows` file, or null when the report's
`counted` field is all there is), "quota", "ladder" (the ladder's report
on the same renders, or null)}]}. Paths are relative to GUNFINGER_ROOT
(default: the working directory).

`pool` joins every detection to its chain and labels it with the present
files (`docs/pair-verdicts.txt`, `docs/same-titles.txt` and the cluster
files of `query_ledger.CLUSTER_FILES`), by `nas_panel.group_of`: (a) the
played cluster, (b) a same-title credit, (c) a `different` verdict,
(d) unresolved, `partner` on a blend. Beside the group it records whether
session 86's measured pairs link the two clusters (`measured`) and the
ladder's hits on the same file and query (`ladder`). Per detection it
keeps the scaled hits of each window when the chain is known, else the
report's counted windows and their hits (hits x 4 >= quota).

`strangers` prints, per quota, the strongest group (d) detections by each
statistic, by counted windows, with their pairs; each query's strongest
(d) by T3 (counted windows of at least 5 scaled hits, their sum) and an
exponential fit to the tail of those per-query maxima, giving the level
that chance reaches once per query and once per 10,000 queries.

`curve` counts, per quota and rule, the present arms' right queries and
the queries with a confident group (c) or (d) detection. A RULE is
`NAME:A=58,T=44` (A58 or T3-44 at a counted floor of 5 scaled hits),
`NAME:A=58,T=36,F=5,K=3` or `NAME:A=58,T=0` (no second clause).

`classed` reads the calibration sets of a `window_rule.py` configuration
(session 108's `work/s108/m.json`: sweeps and scans with the ladder's
witness), classes their detections with the present verdicts (session
96's classes) and prints the strongest class (iii) detections per
configuration by A (3 windows), T3 (counted windows of at least 5) and
the second-strongest window, with their windows.

`protocol` evaluates RULEs (as for `curve`) on the 262-track protocol of
a `window_rule.py` configuration (session 105's `work/s105/stage1.json`:
sweeps, `robust`, generated mixes, scans and the shared panels'
development halves with the played file left out), by `window_rule`'s
own counting with its candidate `G`: right answers per panel, wrong
detections, and the shared panels' queries naming a related version.

`registered` scores the registered run of brief 122 (experiment 0642) on
a pool of its panel: quota 40 under the frozen rule A40T36 against the
union U (A58T44) on the same renders, bars B1-B4, with version 1 under U
beside. Every number it prints was fixed in the registration.

Standard library only; reads reports, writes OUT.
"""
import argparse
import hashlib
import json
import math
import os
import sys
from fractions import Fraction

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import engines_panel as ep  # noqa: E402
import nas_panel as np_  # noqa: E402
import query_ledger as ql  # noqa: E402

ROOT = np_.ROOT
FLOOR = 5


def path(p):
    return p if os.path.isabs(p) else os.path.join(ROOT, p)


def labels():
    of, _ = ql.load_clusters([path(p) for p in ql.CLUSTER_FILES])
    titles = np_.cluster_links(np_.same_title_pairs(np_.SAME_TITLES), of)
    documented = np_.cluster_links([(a, b) for label, a, b, _ in ql.verdict_lines(np_.VERDICTS)
                                    if label == 'different'], of)
    pairs = ql.read_json(np_.LIBRARY_WIDE_PAIRS)['pairs']
    related = np_.relations(ql.verdict_lines(np_.VERDICTS), pairs, of)
    shared = {}
    for pr in pairs:
        if pr.get('same_recording'):
            continue
        ca, cb = ql.cluster_of(of, pr['query']), ql.cluster_of(of, pr['found'])
        for k in ((ca, cb), (cb, ca)):
            shared[k] = max(shared.get(k, 0.0), pr.get('coverage', 0.0))
    return of, titles, documented, related, shared


def joined(report, chains_path):
    """Each query's detections with their windows' hits when the chain
    file exists, else the report's counted windows only."""
    if chains_path:
        lines = [json.loads(x) for x in open(path(chains_path))]
        return np_.joined(report, lines)
    out = []
    for q in report['queries']:
        dets = []
        for d in q['detections']:
            c = d.get('counted')
            if c is None:
                sys.exit(f'{q["render"]}: no chain file and no counted windows')
            dets.append(dict(asset=d['asset'], hits=d['hits'], windows=d['windows'], lines=None,
                             counted=c, confident=d['confident'], speed_percent=d['speed_percent']))
        out.append(dict(q, dets=dets))
    return out


def present_clusters(e, of):
    """The excerpt with its played and partner clusters taken from the
    present cluster files: a panel records the cluster ids of its draw,
    and the listening joined clusters since (Relic's and Pathogen's)."""
    e = dict(e, cluster=ql.cluster_of(of, e['asset']))
    if e.get('partner'):
        e['partner'] = dict(e['partner'], cluster=ql.cluster_of(of, e['partner']['asset']))
    return e


def check_removal(panel, queries, name):
    """Stops on any detection of a file the panel left out: its
    `excluded` list, and the members recorded at the draw (the clusters
    have joined since) of the played cluster off the present arm and of
    the partner's when its own `arm` (session 120's panels) or the
    excerpt's says it is left out."""
    excluded = set(panel.get('excluded', ()))
    for q in queries:
        e = panel['excerpts'][q['number']]
        gone = set(excluded)
        if e['arm'] != 'present':
            gone.update(e['cluster_members'])
        partner = e.get('partner')
        if partner and partner.get('arm', e['arm']) != 'present':
            gone.update(partner.get('cluster_members') or [partner['asset']])
        for d in q['dets']:
            if d['asset'] in gone:
                sys.exit(f'{name}: {q["render"]} detects {d["asset"]}, which the panel leaves out')


def pool(args):
    config = ql.read_json(args.config)
    of, titles, documented, related, shared = labels()
    rows = []
    for src in config['sources']:
        panel = ql.read_json(path(src['panel']))
        report = ql.read_json(path(src['report']))
        if report['panel'] != panel['name']:
            sys.exit(f'{src["name"]}: the report is of panel {report["panel"]}')
        if f"quota={src['quota']}/s" not in report['configuration']:
            sys.exit(f'{src["name"]}: the report is not of quota {src["quota"]}')
        with open(path(src['panel']), 'rb') as f:
            digest = hashlib.sha256(f.read()).hexdigest()
        if report.get('panel_sha256') != digest:
            sys.exit(f'{src["name"]}: the report is not of this panel file')
        if src.get('sha256') and src['sha256'] != digest:
            sys.exit(f'{src["name"]}: the panel file is not the registered one')
        if src.get('rule') and not report['rule'].startswith(src['rule']):
            sys.exit(f'{src["name"]}: the report\'s run rule is not {src["rule"]}')
        if src.get('complete'):
            expected = [(e['number'], c, v) for e in panel['excerpts']
                        for c, v in np_.query_plan(panel['conditions'], panel['speeds_percent'])]
            found = [(q['number'], q['condition'], q['speed_percent']) for q in report['queries']]
            if found != expected:
                sys.exit(f'{src["name"]}: the report does not hold the panel\'s {len(expected)} queries in order')
        queries = joined(report, src.get('chains'))
        check_removal(panel, queries, src['name'])
        witness = {}
        if src.get('ladder'):
            lr = ql.read_json(path(src['ladder']))
            if not {q['render'] for q in report['queries']} <= {q['render'] for q in lr['queries']}:
                sys.exit(f'{src["name"]}: the ladder did not search every render')
            for q in lr['queries']:
                for d in q['detections']:
                    k = (q['render'], d['asset'])
                    witness[k] = max(witness.get(k, 0), d['hits'])
        for q in queries:
            e = present_clusters(panel['excerpts'][q['number']], of)
            blend = ep.is_blend(q['condition'])
            dets = []
            for d in q['dets']:
                group, via = np_.group_of(d['asset'], e, blend, of, titles, documented)
                found = ql.cluster_of(of, d['asset'])
                rel = related.get(e['cluster'], {}).get(found, ())
                if blend and not rel:
                    rel = related.get(e['partner']['cluster'], {}).get(found, ())
                cover = shared.get((e['cluster'], found), 0.0)
                if blend:
                    cover = max(cover, shared.get((e['partner']['cluster'], found), 0.0))
                dets.append(dict(asset=d['asset'], found_cluster=found, group=group, via_partner=via,
                                 measured='measured' in rel, shared86=round(cover, 3), hits=d['hits'], windows=d['windows'],
                                 lines=d['lines'], counted=d.get('counted'),
                                 confident=d['confident'],
                                 ladder=witness.get((q['render'], d['asset'])) if witness else None))
            drawn = panel['excerpts'][q['number']].get('relations', {})
            rows.append(dict(source=src['name'], quota=src['quota'], panel=panel['name'],
                             render=q['render'], relations=sorted({ql.cluster_of(of, r) for r in drawn}),
                             arm=q['arm'], cluster=e['cluster'], asset=e['asset'],
                             partner=(e.get('partner') or {}).get('cluster') if blend else None,
                             condition=q['condition'], speed_percent=q['speed_percent'],
                             dets=dets))
    with open(args.out, 'w') as f:
        json.dump({'sources': config['sources'], 'queries': rows}, f, ensure_ascii=False)
        f.write('\n')
    print(f'{len(rows)} queries from {len(config["sources"])} sources')


# The statistics, in exact arithmetic where a rule is decided.

LADDER_SUPPORT = 60


def recorded(det):
    """A measured shared passage: session 86's pairs at any coverage, or
    the ladder at 60 hits or more on the same file and query (session
    96's class (ii))."""
    return bool(det['measured'] or det.get('shared86') or (det['ladder'] or 0) >= LADDER_SUPPORT)


def windows_of(det, quota):
    """(windows, total hits, [(counted windows, their hits)] at the floor
    of 5 scaled hits): from the chain when known."""
    if det['lines'] is not None:
        counted = [h for h in det['lines'] if 4 * h >= quota]
        return det['windows'], det['hits'], len(counted), sum(counted)
    c = det['counted']
    return det['windows'], det['hits'], c['windows'], c['hits']


def scaled(hits, quota):
    return hits * 20 / quota


def t3(det, quota, floor=FLOOR):
    """Counted windows (scaled hits >= floor) and their scaled sum."""
    if floor == FLOOR or det['lines'] is None:
        if floor != FLOOR:
            return None
        _, _, k, h = windows_of(det, quota)
        return k, scaled(h, quota)
    counted = [h for h in det['lines'] if 20 * h >= floor * quota]
    return len(counted), scaled(sum(counted), quota)


def reaches(hits, setting, quota):
    return 20 * hits >= Fraction(setting) * quota


def parse_rule(text):
    name, _, spec = text.partition(':')
    s = {'A': 58, 'T': 44, 'F': FLOOR, 'K': 3}
    for part in filter(None, spec.split(',')):
        k, _, v = part.partition('=')
        s[k] = Fraction(v)
    return name, s


def passes(rule, det, quota):
    w, hits, _, _ = windows_of(det, quota)
    if w >= 3 and reaches(hits, rule['A'], quota):
        return True
    if not rule['T']:
        return False
    if det['lines'] is None:
        if rule['F'] != FLOOR:
            sys.exit('a counted floor other than 5 needs the chain')
        _, _, k, h = windows_of(det, quota)
    else:
        counted = [x for x in det['lines'] if 20 * x >= rule['F'] * quota]
        k, h = len(counted), sum(counted)
    return k >= rule['K'] and reaches(h, rule['T'], quota)


def load_pool(p):
    return ql.read_json(p)


def strangers(args):
    data = load_pool(args.pool)
    for quota in sorted({q['quota'] for q in data['queries']}):
        qs = [q for q in data['queries'] if q['quota'] == quota]
        print(f'== quota {quota}: {len(qs)} queries, sources '
              f'{sorted({q["source"] for q in qs})}')
        dets = []
        for q in qs:
            for d in q['dets']:
                if d['group'] != 'd':
                    continue
                w, hits, k, h = windows_of(d, quota)
                ws = sorted(d['lines'] or [], reverse=True)
                dets.append(dict(q=q, d=d, A=scaled(hits, quota) if w >= 3 else 0, k=k,
                                 T=scaled(h, quota), windows=w, total=scaled(hits, quota),
                                 w2=scaled(ws[1], quota) if len(ws) >= 2 else 0))
        for label, key, measured in (
                ('T3 (k >= 3), no record', lambda x: x['T'] if x['k'] >= 3 else 0, False),
                ('A (3 windows), no record', lambda x: x['A'], False),
                ('second-strongest window, no record', lambda x: x['w2'], False),
                ('total, any windows, no record', lambda x: x['total'], False),
                ('T3 (k >= 3), a recorded shared passage', lambda x: x['T'] if x['k'] >= 3 else 0, True)):
            print(f'-- strongest (d) by {label}')
            seen = set()
            for x in sorted((x for x in dets if recorded(x['d']) == measured), key=key, reverse=True):
                pair = (x['q']['cluster'], x['d']['asset'])
                if pair in seen or key(x) <= 0:
                    continue
                seen.add(pair)
                d, q = x['d'], x['q']
                lines = [round(scaled(h, quota), 1) for h in d['lines']] if d['lines'] else None
                print(f'  {key(x):6.1f}  k={x["k"]} w={x["windows"]} lines={lines} '
                      f'measured={d["measured"]} s86={d["shared86"]} ladder={d["ladder"]} conf={d["confident"]} '
                      f'{q["source"]} {q["arm"]} {q["condition"]} {q["speed_percent"]:+.1f}\n'
                      f'          played {q["asset"]}\n          found  {d["asset"]}')
                if len(seen) >= args.top:
                    break
        print('-- strongest (d) T3 sum by counted windows k (all; without a record)')
        for k in range(0, 6):
            xs = [x for x in dets if (x['k'] == k if k < 5 else x['k'] >= 5)]
            un = [x for x in xs if not recorded(x['d'])]
            print(f'  k={k}{"+" if k == 5 else ""}: {len(xs)} detections; max {max((x["T"] for x in xs), default=0):.1f};'
                  f' without a record max {max((x["T"] for x in un), default=0):.1f}')
        tail(qs, quota, unmeasured=False)
        tail(qs, quota, unmeasured=True)
        distribution(qs, quota)


def kind_of(d):
    if d['group'] in ('a', 'b'):
        return 'right'
    if d['group'] == 'c':
        return '(c)'
    if d['group'] == 'd':
        return '(d) recorded' if recorded(d) else '(d) no record'
    return None


def distribution(qs, quota):
    """Per query and kind, the strongest detection by T3 (counted windows
    of at least 5 scaled hits, their sum), grouped by its counted
    windows: queries, played clusters, median and maximum."""
    best = {}
    for i, q in enumerate(qs):
        for d in q['dets']:
            kind = kind_of(d)
            if kind is None:
                continue
            k, t = t3(d, quota)
            if (i, kind) not in best or (k, t) > best[(i, kind)][:2]:
                best[(i, kind)] = (k, t, q['cluster'])
    print('-- strongest per query by counted windows k: queries (played clusters), median, max of the counted sum')
    for kind in ('right', '(c)', '(d) recorded', '(d) no record'):
        cells = []
        for k in range(0, 4):
            vals = sorted(t for (i, kd), (kk, t, c) in best.items() if kd == kind and min(kk, 3) == k)
            cl = {c for (i, kd), (kk, t, c) in best.items() if kd == kind and min(kk, 3) == k}
            if vals:
                cells.append(f'k={k}{"+" if k == 3 else ""}: {len(vals)} ({len(cl)}), {vals[len(vals) // 2]:.1f}, {vals[-1]:.1f}')
            else:
                cells.append(f'k={k}: 0')
        print(f'  {kind:14s} ' + '; '.join(cells))


def per_query_max(qs, quota, unmeasured, clusters=False):
    out = []
    for q in qs:
        best = 0.0
        for d in q['dets']:
            if d['group'] != 'd' or (unmeasured and recorded(d)):
                continue
            k, t = t3(d, quota)
            if k >= 3:
                best = max(best, t)
        out.append((best, q['cluster']) if clusters else best)
    return out


def tail(qs, quota, unmeasured):
    """Peaks over a threshold u, exponential: the per-query maxima above
    u (the 99th percentile of all queries, at least one exceedance less
    than all) give the mean excess beta; the level exceeded with
    probability p is u + beta x ln(rate / p), rate = exceedances / n,
    and no level is given below u. Each query counts once, so the fit
    describes the pooled panels as they are: several queries of one
    recording, whole-index and left-out queries together."""
    m = sorted(per_query_max(qs, quota, unmeasured))
    n = len(m)
    pos = [x for x in m if x > 0]
    label = '(d) without a record' if unmeasured else 'all (d)'
    if len(pos) < 10:
        print(f'-- tail of per-query maxima, {label}: {len(pos)} queries with k >= 3, too few to fit;'
              f' max {max(m, default=0):.1f}')
        return
    u = m[int(0.99 * n)] if m[int(0.99 * n)] > 0 else min(pos)
    exc = [x - u for x in m if x > u]
    if len(exc) < 5:
        u = sorted(pos)[max(0, len(pos) - 20)]
        exc = [x - u for x in m if x > u]
    if not exc:
        print(f'-- tail of per-query maxima, {label}: no maximum above u {u:.1f}; max {m[-1]:.1f}')
        return
    beta = sum(exc) / len(exc)
    if beta <= 0:
        print(f'-- tail of per-query maxima, {label}: no spread above u {u:.1f}; max {m[-1]:.1f}')
        return
    from_clusters = len({c for x, c in per_query_max(qs, quota, unmeasured, True) if x > u})
    rate = len(exc) / n
    lv = lambda p: max(u, u + beta * math.log(rate / p))  # noqa: E731
    print(f'-- tail of per-query maxima, {label}: n {n}, with k >= 3 {len(pos)}, max {m[-1]:.1f};'
          f' u {u:.1f}, exceedances {len(exc)} (of {from_clusters} played clusters), mean excess {beta:.2f};'
          f' level once per query-hundred {lv(1e-2):.1f}, per 1,000 {lv(1e-3):.1f},'
          f' per 10,000 {lv(1e-4):.1f}, per 100,000 {lv(1e-5):.1f}')


def curve(args):
    data = load_pool(args.pool)
    rules = [parse_rule(r) for r in args.rules]
    for quota in sorted({q['quota'] for q in data['queries']}):
        qs = [q for q in data['queries'] if q['quota'] == quota]
        print(f'== quota {quota}')
        base = None
        for name, rule in rules:
            if rule['F'] != FLOOR and any(d['lines'] is None for q in qs for d in q['dets']):
                print(f'  {name}: skipped (a floor other than 5 needs chains on every source)')
                continue
            right = {}
            wrong = {'c': set(), 'd': set(), 'rel': set(), 'stranger': set()}
            wrong_clusters = {k: set() for k in wrong}
            strangers_named = set()
            d_pairs = set()
            for i, q in enumerate(qs):
                found = [d for d in q['dets'] if passes(rule, d, quota)]
                for d in found:
                    if d['group'] == 'd':
                        d_pairs.add((q['arm'], q['cluster'], d['asset'], recorded(d), i))
                right[i] = any(d['group'] in ('a', 'b') for d in found)
                kinds = {'c': [d for d in found if d['group'] == 'c'],
                         'd': [d for d in found if d['group'] == 'd']}
                kinds['rel'] = kinds['c'] + [d for d in kinds['d'] if recorded(d)]
                kinds['stranger'] = [d for d in kinds['d'] if not recorded(d)]
                for g, ds in kinds.items():
                    if ds:
                        wrong[g].add(i)
                        wrong_clusters[g].add(q['cluster'])
                for d in kinds['stranger']:
                    strangers_named.add((q['cluster'], d['asset']))
            present = [i for i, q in enumerate(qs) if q['arm'] == 'present']
            damaged = [i for i in present if qs[i]['condition'] != 'control']
            line = (f'  {name:10s} present right {sum(right[i] for i in present)} of {len(present)}'
                    f' (damaged {sum(right[i] for i in damaged)} of {len(damaged)});'
                    f' queries naming a relative ((c), or (d) with a record) {len(wrong["rel"])}'
                    f' in {len(wrong_clusters["rel"])} clusters;'
                    f' a stranger ((d), no record) {len(wrong["stranger"])} in'
                    f' {len(wrong_clusters["stranger"])} clusters;'
                    f' relatives arms {sum(1 for i in wrong["rel"] if qs[i]["arm"] == "relatives")}'
                    f' of {sum(1 for q in qs if q["arm"] == "relatives")}')
            if base is None:
                base = right
                base_d = d_pairs
            else:
                new_d = d_pairs - base_d
                by_arm = {}
                for arm, c, a, rec, i in new_d:
                    by_arm.setdefault((arm, rec), set()).add((c, a))
                line += '; new (d) pairs (arm, recorded): ' + ', '.join(
                    f'{arm}/{"rec" if rec else "none"} {len(v)}' for (arm, rec), v in sorted(by_arm.items()))
                if args.names:
                    for (arm, rec), v in sorted(by_arm.items()):
                        for c, a in sorted(v):
                            line += f'\n      new (d) {arm} {"recorded" if rec else "no record"}: {c}\n          -> {a}'
                gains = [i for i in present if right[i] and not base[i]]
                losses = [i for i in present if base[i] and not right[i]]
                line += (f'; against {rules[0][0]}: +{len(gains)} -{len(losses)}'
                         f' ({len({qs[i]["cluster"] for i in gains})} clusters gained)')
                by_cond = {}
                for i in present:
                    key = (qs[i]['source'], qs[i]['condition'])
                    n, g = by_cond.get(key, (0, 0))
                    by_cond[key] = (n + 1, g + (i in gains))
                line += '\n      gains by source and condition: ' + ', '.join(
                    f'{src}:{c} {g}/{n}' for (src, c), (n, g) in sorted(by_cond.items()) if g)
            print(line)
            if args.names:
                for c, a in sorted(strangers_named):
                    print(f'      stranger: played {c}\n                found  {a}')


def classed(args):
    import window_rule as wr
    c, configs, data = wr.build(args.config)
    for name, cfg in configs.items():
        quota = cfg['quota']
        others = [d for query in data[name]['calibration'] for d in query['others']]
        print(f'== {name} (quota {quota}): {len(others)} detections of another recording;'
              f' class (iii) {sum(d["cls"] == "iii" for d in others)}')
        for label, cand in (('A (3 windows)', 'A58'), ('T3 (k >= 3)', 'T3'),
                            ('second-strongest window, span >= 15 s', 'W2')):
            print(f'-- strongest class (iii) by {label}')
            top = sorted((d for d in others if d['cls'] == 'iii'),
                         key=lambda d: wr.statistic(cand, d, quota), reverse=True)[:args.top]
            for d in top:
                v = wr.statistic(cand, d, quota)
                if v <= 0:
                    break
                print(f'  {v:6.1f}  scaled windows {[round(x, 1) for x in wr.scaled(d, quota)]}'
                      f' span {d["span"]:.1f} ladder {d.get("ladder")}\n'
                      f'          played {d.get("query")}\n          found  {d["asset"]}')


def protocol(args):
    import window_rule as wr
    c = wr.load(args.config)
    rules = [parse_rule(r) for r in args.rules]
    for name, cfg in c['configurations'].items():
        ev = cfg.get('evaluation', {})
        if 'protocol' not in ev:
            continue
        quota, own = cfg['quota'], cfg['own_rule']
        queries = wr.protocol_queries(ev['protocol'], ev['chains'], ev['clusters'], ev['run_rule'])
        print(f'== {name} (quota {quota})')
        for rname, rule in rules:
            setting = {k: v for k, v in rule.items()}
            r = wr.eval_protocol('G', setting, queries, quota, own)
            bp = r['by_panel']
            print(f'  {rname:10s} right {r["right"]}; robust {bp.get("robust", {}).get("right")};'
                  f' sweeps {bp.get("sweeps", {}).get("right")}; mixes plays {r["plays"]}'
                  f' (brief {r["brief"]}); wrong {r["wrong"]}, robust wrong {r["robust_wrong"]};'
                  f' related {r["related"]} {r.get("related_by_panel")}')


REGISTERED = {'U': 'U:A=58,T=44', 'new': 'A40T36:A=40,T=36'}
REGISTERED_PANEL = '9559ccee4e403fbad6417783bb879152e56d72508f70993c2cf6e704c8f1aec0'
PREDICTED_GAIN = 66
RELATIVES_ALLOWANCE = 20


def registered(args):
    data = load_pool(args.pool)
    _, u = parse_rule(REGISTERED['U'])
    _, new = parse_rule(REGISTERED['new'])
    for src in data['sources']:
        if not (src.get('complete') and src.get('sha256') == REGISTERED_PANEL):
            sys.exit(f'{src["name"]}: the pool was not made with the registered panel and its completeness check')
    out = {}
    for quota in (20, 40):
        qs = [q for q in data['queries'] if q['quota'] == quota]
        if len({q['source'] for q in qs}) != 1:
            sys.exit(f'quota {quota}: expected one source')
        rows = []
        for q in qs:
            row = {}
            for name, rule in (('U', u), ('new', new)):
                ok = [i for i, d in enumerate(q['dets']) if passes(rule, d, quota)]
                found = [q['dets'][i] for i in ok]
                row[name] = dict(right=any(d['group'] in ('a', 'b') for d in found),
                                 d={i for i in ok if q['dets'][i]['group'] == 'd'},
                                 rel=any(d['group'] == 'c' or (d['group'] == 'd' and recorded(d))
                                         for d in found),
                                 found=found)
            rows.append((q, row))
        out[quota] = rows
    if [q['render'] for q, _ in out[20]] != [q['render'] for q, _ in out[40]]:
        sys.exit('the two configurations did not search the same renders in the same order')
    print(f'registered run: {sorted({q["source"] for q in data["queries"]})}, '
          f'{len(out[40])} queries per configuration')
    rows = out[40]
    present = [(q, r) for q, r in rows if q['arm'] == 'present']
    # B1: every chain of group (d) the frozen rule accepts and the union
    # does not, compared chain by chain; on the relatives arm a detection
    # of one of the played cluster's relations at the draw goes to B4.
    b1, kept_relatives = [], []
    for q, r in rows:
        for i in sorted(r['new']['d'] - r['U']['d']):
            d = q['dets'][i]
            item = (q['arm'], q['cluster'], q['condition'], d['asset'], recorded(d))
            if q['arm'] == 'relatives' and d['found_cluster'] in q['relations']:
                kept_relatives.append(item)
            else:
                b1.append(item)
    print(f'B1 (no confident group (d) the union does not make, but for the relatives arm\'s own relations):'
          f' {len(b1)} -> {"holds" if not b1 else "FAILS"}')
    for arm, c, cond, a, rec in b1:
        print(f'    {arm} {cond} {"recorded" if rec else "no record"}: {c}\n        -> {a}')
    print(f'    relatives arm, new confident detections of the played cluster\'s relations (to B4): {len(kept_relatives)}')
    for arm, c, cond, a, rec in kept_relatives:
        print(f'    {arm} {cond}: {c}\n        -> {a}')
    lost = [(q, r) for q, r in present if r['U']['right'] and not r['new']['right']]
    print(f'B2 (no right answer of the union lost): {len(lost)} -> {"holds" if not lost else "FAILS"}')
    gains = [(q, r) for q, r in present if r['new']['right'] and not r['U']['right']]
    need = math.ceil(PREDICTED_GAIN / 2)
    print(f'B3 (present gain at least {need}, half of {PREDICTED_GAIN}): {len(gains)} in'
          f' {len({q["cluster"] for q, _ in gains})} clusters -> {"holds" if len(gains) >= need else "FAILS"}')
    rel_u = sum(r['U']['rel'] for q, r in rows)
    rel_n = sum(r['new']['rel'] for q, r in rows)
    print(f'B4 (queries naming a relative, all arms: at most {RELATIVES_ALLOWANCE} more than the union):'
          f' {rel_u} -> {rel_n} (+{rel_n - rel_u}) -> {"holds" if rel_n - rel_u <= RELATIVES_ALLOWANCE else "FAILS"}')
    for arm in ('present', 'absent', 'relatives'):
        a = [(q, r) for q, r in rows if q['arm'] == arm]
        print(f'    {arm}: queries {len(a)} of {len({q["cluster"] for q, _ in a})} clusters;'
              f' naming a relative {sum(r["U"]["rel"] for q, r in a)} -> {sum(r["new"]["rel"] for q, r in a)}')
    print('quota 40, present arm by condition: union right, frozen right, gains, losses')
    for cond in sorted({q['condition'] for q, _ in present}):
        c = [(q, r) for q, r in present if q['condition'] == cond]
        print(f'    {cond:20s} {sum(r["U"]["right"] for q, r in c)} {sum(r["new"]["right"] for q, r in c)}'
              f' +{sum(r["new"]["right"] and not r["U"]["right"] for q, r in c)}'
              f' -{sum(r["U"]["right"] and not r["new"]["right"] for q, r in c)} of {len(c)}')
    v1p = {q['render']: r for q, r in out[20] if q['arm'] == 'present'}
    print('version 1 (union) beside quota 40 (union; frozen), present arm by condition:')
    for cond in sorted({q['condition'] for q, _ in present}):
        c = [(q, r) for q, r in present if q['condition'] == cond]
        print(f'    {cond:20s} v1 {sum(v1p[q["render"]]["U"]["right"] for q, _ in c)};'
              f' q40 {sum(r["U"]["right"] for q, r in c)}; {sum(r["new"]["right"] for q, r in c)} of {len(c)}')
    for quota, label in ((20, 'version 1 under the union'), (40, 'quota 40 under the frozen rule'),
                         (40, 'quota 40 under the union')):
        key = 'new' if label.endswith('frozen rule') else 'U'
        conf = [(q, d) for q, r in out[quota] for d in r[key]['found'] if d['group'] in ('c', 'd')]
        print(f'{label}: confident (c) or (d) detections {len(conf)}')
        for q, d in conf:
            k, t = t3(d, quota)
            print(f'    {q["arm"]} {q["condition"]} group {d["group"]} {"recorded" if recorded(d) else "no record"}'
                  f' T3 {t:.1f} (k {k}): {q["cluster"]}\n        -> {d["asset"]}')
    for quota in (20, 40):
        near = []
        for q, r in out[quota]:
            for d in q['dets']:
                if d['group'] == 'd' and not recorded(d):
                    k, t = t3(d, quota)
                    if k >= 3:
                        near.append((t, q['arm'], q['condition'], q['cluster'], d['asset']))
        near.sort(reverse=True)
        print(f'strongest strangers with 3 counted windows, quota {quota}:')
        for t, arm, cond, c, a in near[:5]:
            print(f'    {t:.1f} {arm} {cond}: {c}\n        -> {a}')


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    sub = p.add_subparsers(dest='cmd', required=True)
    a = sub.add_parser('pool')
    a.add_argument('config')
    a.add_argument('out')
    a = sub.add_parser('strangers')
    a.add_argument('pool')
    a.add_argument('--top', type=int, default=12)
    a = sub.add_parser('curve')
    a.add_argument('pool')
    a.add_argument('--names', action='store_true')
    a.add_argument('rules', nargs='+')
    a = sub.add_parser('classed')
    a.add_argument('config')
    a.add_argument('--top', type=int, default=5)
    a = sub.add_parser('protocol')
    a.add_argument('config')
    a.add_argument('rules', nargs='+')
    a = sub.add_parser('registered')
    a.add_argument('pool')
    args = p.parse_args(argv)
    {'pool': pool, 'strangers': strangers, 'curve': curve, 'classed': classed,
     'protocol': protocol, 'registered': registered}[args.cmd](args)


if __name__ == '__main__':
    main()
