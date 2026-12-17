#!/usr/bin/env python3
"""Where an answer is first lost, on the true mapping (brief 128, step 1).

For every query on which exactly one of R (quota 40 under A40 or T3-36,
without pooling) and the ladder names a source of the excerpt confidently,
the engine that does not is followed on the recipe's mapping of that
source, and the loss gets the first of these classes that fits:

- `under the rule`: a chain (detection) on the true mapping holds 3
  windows or more, and the rule still rejects it;
- `lines do not link`: lines on the true mapping lie in 3 windows or more,
  but no chain on it holds 3;
- `too few windows`: the true mapping's evidence lies in at most 2
  windows, and its hits reach the rule's total (R: 80 raw hits at quota 40,
  A40; the ladder: 240);
- `missing`: the true mapping's evidence lies in at most 2 windows and
  falls short of that total, or there is none.

The class depends on where the hits on the recipe's mapping lie, never on
which file the engine named instead. A blend has two sources, the played
excerpt and its partner, each scored and classed apart: a source counts as
named when a confident detection of its cluster exists.

Evidence on the true mapping. R: its chains (`--chain-windows`; every
detection with its hits per window) and its lines (`--break-lines`; the
lines of at least a quarter of the quota in hits, of every file that has
such lines in 2 windows or more). A chain is on the true mapping when one
of its windows is a kept line on it; a chain with no kept line has no
known reference position and is not used (those of 3 windows at the
recipe's speed are counted beside the class). Each file of the source's
cluster is classed on its own evidence, and the source takes the class of
the file whose evidence goes furthest. The ladder: its report's detections
of the source (hits, windows, speed, no reference position) and its lines
(`--ladder-lines`, 5 hits or more); with its lines, a detection counts
only when its file has lines on the mapping; without them, only the
played excerpt's detections at its speed count (`ladder_class`). In the
generated mixes the ladder's detections hold their reference position. A
line is on the true
mapping as `breaks.side_of` decides (the reference time at its centre
within 0.25 s, its slope within 0.006). A blend's partner is beatmatched:
its speed is not in the panel, and its start lies up to a beat and a half
second after the panel's (`robust::beatmatched_partner`), so its lines
are on the true mapping when their slope is within 10% of 1 and their
reference time at query 0 within -0.25 to +1.5 s of the panel's start.

`panel` reads session 119's registered panel (or a seen copy of it), `mixes`
the fresh generated mixes; both write the rows and a table of counts.
"""

import argparse
import json
import os
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import breaks as bk  # noqa: E402
import composed as cp  # noqa: E402
import nas_panel as npn  # noqa: E402
import query_ledger as ql  # noqa: E402

CLASSES = ['under the rule', 'lines do not link', 'too few windows', 'missing']
# The rules' totals in raw hits: A40 at quota 40 (40 x 40 / 20), the ladder's 240.
R_TOTAL = 80
LADDER_TOTAL = 240
LADDER_WINDOWS = 3
# A beatmatched partner's mapping (`robust::beatmatched_partner`).
PARTNER_SLOPE = 0.10
PARTNER_LATE = 1.5
CONDITIONS = ['broadcast', 'beatmatched-0db', 'beatmatched--6db', 'clipping-12db']


def on_mapping(line, mapping):
    """Whether a line (`bk.Line`) follows a source's mapping: ('played',
    r0, v, lo, hi) or ('partner', start)."""
    if mapping[0] == 'played':
        _, r0, v, lo, hi = mapping
        return bk.side_of(line, [(lo, hi, r0)], v) is not None
    _, start = mapping
    if abs(line.speed - 1) > PARTNER_SLOPE:
        return False
    at_zero = line.ref(line.centre()) - line.speed * line.centre()
    return start - bk.TRUE_SECONDS <= at_zero <= start + PARTNER_LATE


def chain_on_mapping(chain, kept, mapping):
    """Whether a window of the chain is a kept line on the mapping. `kept`
    maps (window, hits, first, last) to the kept lines with those values
    (two lines can share them). A chain none of whose windows is a kept
    line has no known reference position and is never placed."""
    for w, h, a, b in chain['lines']:
        if any(on_mapping(x, mapping) for x in kept.get((w, h, round(a, 6), round(b, 6)), ())):
            return True
    return False


def unplaced(chain, kept, mapping):
    """A chain of 3 windows or more none of whose windows is a kept line,
    at the played excerpt's speed: reported beside the class, never
    used for it."""
    if len(chain['lines']) < 3 or mapping[0] != 'played':
        return False
    if any((w, h, round(a, 6), round(b, 6)) in kept for w, h, a, b in chain['lines']):
        return False
    return abs(chain['speed'] - mapping[2]) <= bk.TRUE_SLOPE


ORDER = {c: i for i, c in enumerate(CLASSES)}


def classify(chains, lines, total, windows_needed=3):
    """The class of a loss in one file from the chains on its true mapping
    (each {'windows': {w: hits}}) and the lines on it ({w: hits},
    strongest per window), with the evidence it rests on."""
    evidence = dict(lines)
    for c in chains:
        for w, h in c['windows'].items():
            evidence[w] = max(evidence.get(w, 0), h)
    hits = sum(evidence.values())
    long_chains = [c for c in chains if len(c['windows']) >= windows_needed]
    if long_chains:
        cls = 'under the rule'
    elif len(evidence) >= windows_needed:
        cls = 'lines do not link'
    elif hits >= total:
        cls = 'too few windows'
    else:
        cls = 'missing'
    best = max(long_chains or chains, key=lambda c: sum(c['windows'].values()), default=None)
    return cls, {'best chain': None if best is None else {str(w): h for w, h in sorted(best['windows'].items())},
                 'evidence': {str(w): h for w, h in sorted(evidence.items())}, 'hits': hits}


def first_class(per_file):
    """The class of the file whose evidence goes furthest, each file of
    the cluster classed on its own (no file's windows lend to another's)."""
    if not per_file:
        return 'missing', {'files': {}}
    # Of the files in the furthest class, the one with the most hits.
    asset, (cls, ev) = min(per_file.items(), key=lambda kv: (ORDER[kv[1][0]], -kv[1][1].get('hits', 0)))
    return cls, dict(ev, asset=asset)


def r_evidence(chain_line, kept_lines, assets, mapping):
    """R's class on a source's mapping, each file of its cluster
    (`assets`) on its own, and the unplaced chains of 3 windows."""
    per_file, loose = {}, 0
    for asset in assets:
        rows = [bk.Line(r) for r in kept_lines.get(asset, [])]
        kept = defaultdict(list)
        for x in rows:
            kept[(x.window, x.hits, round(x.first, 6), round(x.last, 6))].append(x)
        lines = {}
        for x in rows:
            if on_mapping(x, mapping):
                lines[x.window] = max(lines.get(x.window, 0), x.hits)
        chains = []
        for d in chain_line['detections']:
            if d['asset'] != asset:
                continue
            if chain_on_mapping(d, kept, mapping):
                chains.append({'windows': {w: h for w, h, _, _ in d['lines']}})
            elif unplaced(d, kept, mapping):
                loose += 1
        if chains or lines:
            per_file[asset] = classify(chains, lines, R_TOTAL)
    cls, ev = first_class(per_file)
    ev['unplaced chains of 3 windows at the speed'] = loose
    return cls, ev


def ladder_class(detections, ladder_lines, assets, mapping, speed_percent):
    """The ladder's class on a source's mapping, each file of its cluster
    on its own. Its report gives a detection's hits and windows but no
    reference position, so with its lines (`--ladder-lines`) a detection
    counts only when its file has lines on the mapping, and its windows
    and hits stand for a chain there; without lines (`ladder_lines` None)
    a detection of the played excerpt counts at its speed (within 0.6
    points), and a partner's is not placed at all."""
    per_file = {}
    for asset in assets:
        lines = {}
        if ladder_lines is not None:
            for row in ladder_lines.get(asset, []):
                x = bk.Line(row[:6])
                if on_mapping(x, mapping):
                    lines[x.window] = max(lines.get(x.window, 0), x.hits)
        dets = [d for d in detections if d['asset'] == asset
                and (mapping[0] != 'played' or abs(d['speed_percent'] - speed_percent) <= 100 * bk.TRUE_SLOPE)]
        if ladder_lines is not None:
            dets = dets if lines else []
        elif mapping[0] != 'played':
            dets = []
        if not dets and not lines:
            continue
        best = max(dets, key=lambda d: d['hits'], default=None)
        windows = max((d['windows'] for d in dets), default=0)
        det_hits = best['hits'] if best else 0
        if windows >= LADDER_WINDOWS:
            cls = 'under the rule'
        elif len(lines) >= LADDER_WINDOWS:
            cls = 'lines do not link'
        elif max(det_hits, sum(lines.values())) >= LADDER_TOTAL:
            cls = 'too few windows'
        else:
            cls = 'missing'
        per_file[asset] = (cls, {'best detection': None if best is None else
                                 {'windows': best['windows'], 'hits': best['hits']},
                                 'lines': {str(w): h for w, h in sorted(lines.items())}})
    return first_class(per_file)


def cluster_members(of, cluster):
    return {a for a, c in of.items() if c == cluster} | {cluster}


def cmd_panel(args):
    panel = ql.read_json(args.panel)
    with open(args.panel, 'rb') as f:
        import hashlib
        digest = hashlib.sha256(f.read()).hexdigest()
    of, titles, documented = cp.labels()
    system = cp.read_system(f'R={args.report},{args.chains},{args.lines}:A40T36')
    queries, quota, _ = cp.panel_queries(system, panel, digest, args.free_rule)
    if quota != 40:
        sys.exit(f'R is quota 40, not {quota}')
    chain = cp.by_label(bk.read_lines(args.chains), 'chain')
    lined = cp.by_label(bk.read_lines(args.lines), 'break')
    lreport = ql.read_json(args.ladder)
    if lreport['engine'] != 'ladder' or not lreport['rule'].startswith('confident: 240 hits in 3 windows'):
        sys.exit('the ladder report is not of the default matcher')
    lq = {q['render']: q for q in lreport['queries']}
    llines = cp.by_label(bk.read_lines(args.ladder_lines), 'ladder line') if args.ladder_lines else {}
    rows = []
    for q in queries:
        e = panel['excerpts'][q['number']]
        if q['condition'] not in args.conditions or e['arm'] != 'present':
            continue
        lqr = lq.get(q['render'])
        if lqr is None:
            sys.exit(f'{q["render"]}: the ladder did not search this query')
        if args.ladder_lines and q['render'] not in llines:
            sys.exit(f'{q["render"]}: no ladder line')
        if lqr['number'] != q['number'] or lqr['condition'] != q['condition']:
            sys.exit(f'{q["render"]}: the ladder searched another query')
        v = 1 + lqr['speed_percent'] / 100
        sources = [('played', e['cluster'], ('played', e['start_seconds'], v, 0.0, bk.EXCERPT))]
        if cp.is_blend(q['condition']):
            sources.append(('partner', e['partner']['cluster'], ('partner', e['partner']['start_seconds'])))
        r_named = {a for a in cp.files_of(q, quota, False)}
        l_named = {d['asset'] for d in lqr['detections'] if d['confident']}
        for role, cluster, mapping in sources:
            members = cluster_members(of, cluster)
            if role == 'played':
                def credited(named):
                    return any(npn.group_of(a, e, cp.is_blend(q['condition']), of, titles, documented)[0]
                               in ('a', 'b') for a in named)
            else:
                def credited(named):
                    return any(ql.cluster_of(of, a) == cluster for a in named)
            r_ok, l_ok = credited(r_named), credited(l_named)
            if r_ok == l_ok:
                rows.append({'render': q['render'], 'condition': q['condition'], 'source': role,
                             'cluster': cluster, 'R': r_ok, 'ladder': l_ok})
                continue
            if l_ok:
                cls, ev = r_evidence(chain[q['render']], lined[q['render']]['lines'], members, mapping)
                lost_by = 'R'
            else:
                ll = llines.get(q['render'])
                cls, ev = ladder_class(lqr['detections'], ll['lines'] if ll else None, members,
                                       mapping, lqr['speed_percent'])
                lost_by = 'ladder'
            rows.append({'render': q['render'], 'condition': q['condition'], 'source': role,
                         'cluster': cluster, 'R': r_ok, 'ladder': l_ok, 'lost by': lost_by,
                         'class': cls, 'evidence': ev})
    write(args.out, rows, ['condition', 'source'], 'panel', bool(args.ladder_lines))


def cmd_mixes(args):
    """The fresh mixes: every play of an indexed file that one of R and
    the ladder finds and the other does not (a confident entry of its
    cluster overlapping it, as `composed.py mixes` counts), classed on the
    play's mapping in the windows it overlaps."""
    of, _ = ql.load_clusters([os.path.join(ql.ROOT, ql.CORPUS_CLUSTERS)])
    lreport = ql.read_json(args.ladder)
    rreport = ql.read_json(args.report)
    lnamed, _ = cp.mix_rows('ladder', lreport, None, None, None, False, args.prefix)
    rnamed, quota = cp.mix_rows('R', rreport, args.chains, args.lines, 'A40T36', False, args.prefix)
    chain = {cp.mix_label(c['label']): c for c in bk.read_lines(args.chains)}
    lined = {cp.mix_label(c['label']): c for c in bk.read_lines(args.lines)}
    if any(c['quota'] != quota for c in lined.values()):
        sys.exit(f'break lines at another quota than {quota}')
    ldets = {m['mix']['name']: m['detections'] + m['score']['false_candidates'] for m in lreport['mixes']}
    rows = []
    for m in rreport['mixes']:
        name = m['mix']['name']
        key = f"seed-{rreport['seed']}/{name}"
        for p in m['mix']['plays']:
            if p.get('held_out'):
                continue
            c = ql.cluster_of(of, p['asset'])
            members = cluster_members(of, c)
            span = (p['start_seconds'], p['end_seconds'])

            def found(named):
                return any(ql.cluster_of(of, a) == c and any(min(b, span[1]) > max(x, span[0]) for x, b in spans)
                           for a, spans, _ in named[name])
            r_ok, l_ok = found(rnamed), found(lnamed)
            v = p['speed']
            mapping = ('played', p['source_start_seconds'] - p['start_seconds'] * v, v, span[0], span[1])
            row = {'mix': name, 'asset': p['asset'], 'seconds': round(span[1] - span[0], 2),
                   'start': round(span[0], 2), 'phase': round(span[0] % 10, 2),
                   'in windows': {str(w): round(min(span[1], 10 * w + 10) - max(span[0], 10 * w), 2)
                                  for w in range(int(span[0] // 10), int(span[1] // 10) + 1)
                                  if min(span[1], 10 * w + 10) > max(span[0], 10 * w)},
                   'fades': [round(p['fade_in_seconds'], 2), round(p['fade_out_seconds'], 2)],
                   'R': r_ok, 'ladder': l_ok}
            if r_ok != l_ok:
                if l_ok:
                    row['class'], row['evidence'] = r_evidence(chain[key], lined[key]['lines'], members, mapping)
                    row['lost by'] = 'R'
                else:
                    # The ladder's mix detections give their reference
                    # position (`track_start_seconds` at `start_seconds`).
                    placed = [d for d in ldets[name] if d['asset'] in members
                              and abs(d['speed'] - v) <= bk.TRUE_SLOPE
                              and abs(d['track_start_seconds'] - (mapping[1] + v * d['start_seconds']))
                              <= bk.TRUE_SECONDS]
                    best = max(placed, key=lambda d: d['hits'], default=None)
                    if best is None:
                        row['class'] = 'missing'
                    elif best['windows'] >= LADDER_WINDOWS:
                        row['class'] = 'under the rule'
                    else:
                        row['class'] = 'too few windows' if best['hits'] >= LADDER_TOTAL else 'missing'
                    row['evidence'] = None if best is None else {'windows': best['windows'], 'hits': best['hits']}
                    row['lost by'] = 'ladder'
            rows.append(row)
    write(args.out, rows, ['seconds band'], 'mixes', False)


def band(seconds):
    return 'under 31 s' if seconds < 31 else '31 s or more'


def write(path, rows, keys, kind, ladder_lines):
    table = defaultdict(Counter)
    recordings = defaultdict(set)
    for r in rows:
        if kind == 'mixes':
            r['seconds band'] = band(r['seconds'])
        k = ' / '.join(str(r[x]) for x in keys)
        table[k]['queries' if kind == 'panel' else 'plays'] += 1
        table[k]['both'] += r['R'] and r['ladder']
        table[k]['neither'] += not r['R'] and not r['ladder']
        if 'lost by' in r:
            only = 'only the ladder' if r['lost by'] == 'R' else 'only R'
            table[k][only] += 1
            table[k][f'{only}: {r["class"]}'] += 1
            recordings[(k, only)].add(r.get('cluster') or r.get('asset'))
    out = {'kind': kind, 'ladder lines': ladder_lines, 'classes': CLASSES,
           'table': {k: dict(v) for k, v in sorted(table.items())},
           'recordings': {f'{k} {only}': len(v) for (k, only), v in sorted(recordings.items())},
           'rows': [r for r in rows if 'lost by' in r]}
    with open(path, 'w') as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
        f.write('\n')
    for k, v in out['table'].items():
        print(k, dict(v))
    for k, n in out['recordings'].items():
        print('  distinct recordings', k, n)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('panel')
    p.add_argument('panel')
    p.add_argument('out')
    p.add_argument('--report', required=True, help="quota 40's panel report")
    p.add_argument('--chains', required=True)
    p.add_argument('--lines', required=True)
    p.add_argument('--ladder', required=True, help="the ladder's panel report (present arm)")
    p.add_argument('--ladder-lines')
    p.add_argument('--conditions', nargs='+', default=CONDITIONS)
    p.add_argument('--free-rule', action='store_true',
                   help='quota 40 searched under another rule than the union (read from the chains)')
    p.set_defaults(func=cmd_panel)
    m = sub.add_parser('mixes')
    m.add_argument('out')
    m.add_argument('--report', required=True, help="quota 40's mixes report")
    m.add_argument('--chains', required=True)
    m.add_argument('--lines', required=True)
    m.add_argument('--ladder', required=True, help="the ladder's mixes report")
    m.add_argument('--prefix', required=True)
    m.set_defaults(func=cmd_mixes)
    args = ap.parse_args(argv)
    args.func(args)


if __name__ == '__main__':
    main()
