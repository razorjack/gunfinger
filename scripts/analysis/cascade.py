#!/usr/bin/env python3
"""The candidate's confident answers first, the ladder on what they leave
(brief 119, step 5), estimated from saved reports: no new machinery.

The cascade accepts every confident entry of the candidate (C: quota 40,
A40 or T3-36 from the chains, pooling across one break, each pooled play
with its two supported spans) and keeps a confident entry of the
ladder's full search only for its time outside C's entries, piece by
piece, when a piece lasts at least 30 s. The cut is a heuristic of this
estimate: the ladder's rule asks for three windows of 10 s, but a
shorter piece can touch three windows and a longer one may have lost the
hits that made the whole entry confident. A ladder search restricted to
the time C leaves was not run (session 113 measured the reverse order,
`--stretches`). Compared with the ladder alone:

- `scan`: a development mix: tracklist lines identified (a credited
  entry of a file credited to the line, overlapping the line's stretch
  widened by 60 s), credited seconds, and the entries the scan does not
  credit (wrong or related), by name;
- `mixes`: generated mixes: plays of indexed files found (cluster
  credit; same-title credit apart), their confident seconds, the plays
  gained and lost, and wrong entries by name;
- `panel`: a registered panel's queries of the ladder's arm: C's files
  where C names any, the ladder's otherwise.

The cost charged is session 118's (0600): the ladder 701 CPU s per hour
of mix at NAS scale, the invariant search at quota 40 215 s; the
cascade pays the invariant search and the ladder on the share left.
"""

import argparse
import json
import os
import re
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import breaks as bk  # noqa: E402
import composed as cp  # noqa: E402
import nas_panel as npn  # noqa: E402
import query_ledger as ql  # noqa: E402

LADDER_SECONDS = 701.0
INVARIANT_SECONDS = 215.0
SHORTEST = 30.0


def merge(spans):
    out = []
    for a, b in sorted(spans):
        if out and a <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], b))
        else:
            out.append((a, b))
    return out


def outside(span, covered):
    """The pieces of `span` outside the merged spans `covered`."""
    a, b = span
    out = []
    for x, y in covered:
        if y <= a or x >= b:
            continue
        if x > a:
            out.append((a, x))
        a = max(a, y)
    if a < b:
        out.append((a, b))
    return out


def length(spans):
    return sum(b - a for a, b in merge(spans))


def cascade_rows(c_rows, l_rows):
    """C's entries (asset, spans, how[, credited]) and the ladder's pieces
    outside them that last SHORTEST or more, each keeping its entry's
    credit, with the merged time C covers."""
    covered = merge([s for row in c_rows for s in row[1]])
    kept = []
    for asset, spans, _, *rest in l_rows:
        for span in spans:
            for piece in outside(span, covered):
                if piece[1] - piece[0] >= SHORTEST:
                    kept.append((asset, [piece], 'ladder', *rest))
    return c_rows + kept, covered


def cost(share_left):
    cascade = INVARIANT_SECONDS + LADDER_SECONDS * share_left
    return {'ladder alone': LADDER_SECONDS, 'cascade': cascade, 'share of the ladder': cascade / LADDER_SECONDS}


# Development mixes (scan reports).

def scan_rows(report, chains, lines, rule, pool):
    """(asset, spans, how, credited) of a scan's confident entries: with
    chains, the rule read from them (the report's union confidence
    checked) and pooled plays added outside the rule's confident spans;
    without, the report's own confidence (the ladder). An entry is
    credited as the scan credits it (the harness credits by file: not
    among the false candidates or wrong identifications); a pooled play
    when a credited entry of the same file overlaps one of its spans."""
    score = report.get('score', report)
    false = {(d['asset'], d['start_seconds'], d['end_seconds'])
             for d in score['false_candidates'] + score['wrong_identifications']}

    def ok(d):
        return (d['asset'], d['start_seconds'], d['end_seconds']) not in false
    if chains is None:
        return [(d['asset'], [(d['start_seconds'], d['end_seconds'])], 'ladder', ok(d))
                for d in report['detections'] if d['confident']]
    m = re.match(r'confident: A58 or T3-44 at quota (\d+) ', report['rule'])
    if not m:
        sys.exit('the scan is not under the union')
    quota = int(m.group(1))
    (chain,) = bk.read_lines(chains)
    if len(chain['detections']) != len(report['detections']):
        sys.exit('the chain line does not hold the scan\'s detections')
    rows, spans = [], defaultdict(list)
    for d, t in zip(report['detections'], chain['detections']):
        if ((t['asset'], t['hits'], t['windows'], t['start_seconds'], t['end_seconds'])
                != (d['asset'], d['hits'], d['windows'], d['start_seconds'], d['end_seconds'])):
            sys.exit(f'the chain names {t["asset"]}, the scan {d["asset"]}')
        hits = [x[1] for x in t['lines']]
        if cp.confident('U', hits, quota) != d['confident']:
            sys.exit(f'the scan\'s confidence of {d["asset"]} is not the union\'s')
        if cp.confident(rule, hits, quota):
            span = (d['start_seconds'], d['end_seconds'])
            rows.append((d['asset'], [span], 'rule', ok(d)))
            spans[d['asset']].append(span)
    if pool:
        (lined,) = bk.read_lines(lines)
        if lined['label'] != chain['label'] or lined['quota'] != quota:
            sys.exit('the break line is not of the chain line\'s search at this quota')
        for asset, ls in lined['lines'].items():
            stage, info = bk.pooled([bk.Line(r) for r in ls], quota, bk.RULE, spans.get(asset, ()))
            if stage == 'pass':
                pair = [tuple(x) for x in info['spans']]
                credited = any(r[0] == asset and r[3] and any(a < y and x < b for a, b in r[1] for x, y in pair)
                               for r in rows)
                rows.append((asset, pair, 'pool', credited))
    return rows


def slots(l_report, c_report, duration):
    """Each tracklist line's stretch of the mix (from its start to the
    next line's) and the files either scan credits to it."""
    tracks = l_report['score']['tracks']
    starts = [t['start_seconds'] for t in tracks]
    files = defaultdict(set)
    for t in tracks:
        files[t['label']] |= {d['asset'] for d in t.get('credited', [])}
    for t in c_report.get('tracks', []):
        if t.get('strongest_credited'):
            files[t['label']].add(t['strongest_credited']['asset'])
    out = []
    for i, t in enumerate(tracks):
        end = starts[i + 1] if i + 1 < len(tracks) else duration
        out.append((t['label'], (t['start_seconds'], end), files[t['label']], t.get('referenced', True)))
    return out


# Tracklist times are approximate: a line's stretch is widened by this
# much on either side when a credited entry is matched to it.
SLACK = 60.0


def credit(rows, lines):
    """Lines identified (a credited entry of a file the line credits,
    within the line's widened stretch), credited seconds, and the entries
    the scan does not credit."""
    found, time, uncredited = set(), [], []
    for asset, spans, how, ok in rows:
        if not ok:
            uncredited.append((asset, [(round(a, 1), round(b, 1)) for a, b in spans], how))
            continue
        time += spans
        for label, (lo, hi), files, referenced in lines:
            if asset in files and any(min(b, hi + SLACK) > max(a, lo - SLACK) for a, b in spans):
                found.add(label)
    return found, length(time), uncredited


def cmd_scan(args):
    c_report = ql.read_json(args.candidate)
    l_report = ql.read_json(args.ladder)
    if c_report['set'] != l_report['set'] or c_report.get('duration_seconds') != l_report['duration_seconds']:
        sys.exit('the two scans are not of the same mix')
    c_rows = scan_rows(c_report, args.chains, args.lines, args.rule, True)
    l_rows = scan_rows(l_report, None, None, None, False)
    both, covered = cascade_rows(c_rows, l_rows)
    duration = l_report['duration_seconds']
    lines = slots(l_report, c_report, duration)
    out = {'set': c_report['set'], 'duration': duration, 'rule': args.rule}
    for name, rows in (('ladder alone', l_rows), ('candidate alone', c_rows), ('cascade', both)):
        found, seconds, uncredited = credit(rows, lines)
        out[name] = {'lines identified': sorted(found), 'credited seconds': seconds,
                     'entries no line credits': uncredited}
    left = 1 - length(covered) / duration
    out['share left to the ladder'] = left
    out['cost per hour'] = cost(left)
    lad, cas = set(out['ladder alone']['lines identified']), set(out['cascade']['lines identified'])
    out['lines gained'] = sorted(cas - lad)
    out['lines lost'] = sorted(lad - cas)
    with open(args.out, 'w') as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
        f.write('\n')
    print(out['set'], 'left to the ladder', round(left, 3),
          'cost', {k: round(v, 3) for k, v in out['cost per hour'].items()})
    for name in ('ladder alone', 'candidate alone', 'cascade'):
        o = out[name]
        print(f"  {name:16} lines {len(o['lines identified'])} seconds {o['credited seconds']:.1f} "
              f"uncredited {o['entries no line credits']}")
    print('  gained', out['lines gained'], 'lost', out['lines lost'])


# Generated mixes.

def cmd_mixes(args):
    of, _ = ql.load_clusters([os.path.join(ql.ROOT, ql.CORPUS_CLUSTERS)])
    titles = npn.cluster_links(npn.same_title_pairs(npn.SAME_TITLES), of)
    lr = ql.read_json(args.ladder)
    s = cp.read_system(args.candidate)
    cr = ql.read_json(s['report'])
    if [m['mix']['plays'] for m in cr['mixes']] != [m['mix']['plays'] for m in lr['mixes']]:
        sys.exit('the two reports hold other mixes')
    c_named, _ = cp.mix_rows(s['name'], cr, s['chains'], s['lines'], s['rule'], s['pool'], args.prefix)
    l_named, _ = cp.mix_rows('ladder', lr, None, None, None, False, args.prefix)
    totals = defaultdict(Counter)
    found = defaultdict(set)
    wrong = defaultdict(list)
    covered_all = duration = 0.0
    for m in cr['mixes']:
        name = m['mix']['name']
        both, covered = cascade_rows(c_named[name], l_named[name])
        duration += m['mix']['seconds']
        covered_all += length(covered)
        plays = m['mix']['plays']
        for system, rows in (('ladder alone', l_named[name]), ('candidate alone', c_named[name]),
                             ('cascade', both)):
            t = totals[system]
            for n, p in enumerate(plays):
                if p.get('held_out'):
                    continue
                c = ql.cluster_of(of, p['asset'])
                window = (p['start_seconds'], p['end_seconds'])
                t['plays'] += 1
                for kind in ('cluster', 'title'):
                    cover = [(max(a, window[0]), min(b, window[1])) for asset, spans, _ in rows
                             if ql.cluster_of(of, asset) == c
                             or (kind == 'title' and ql.cluster_of(of, asset) in titles.get(c, ()))
                             for a, b in spans]
                    cover = [(a, b) for a, b in cover if b > a]
                    if cover and kind == 'cluster':
                        t['plays found'] += 1
                        t['confident seconds'] += length(cover)
                        found[system].add((name, n))
                    elif cover:
                        t['plays found, same titles credited'] += 1
            for asset, spans, how in rows:
                c = ql.cluster_of(of, asset)
                hit = [p for p in plays if any(min(b, p['end_seconds']) > max(a, p['start_seconds'])
                                               for a, b in spans)]
                if any(ql.cluster_of(of, p['asset']) == c for p in hit):
                    continue
                if any(c in titles.get(ql.cluster_of(of, p['asset']), ()) for p in hit):
                    t['same-title entries'] += 1
                    continue
                t['wrong entries'] += 1
                wrong[system].append({'mix': name, 'asset': asset, 'spans': spans, 'how': how})
    left = 1 - covered_all / duration
    plays_of = {(m['mix']['name'], n): p['asset'] for m in cr['mixes'] for n, p in enumerate(m['mix']['plays'])}
    out = {'systems': {k: dict(v) for k, v in totals.items()}, 'wrong entries': wrong,
           'plays gained by the cascade': sorted(f'{k[0]} {plays_of[k]}' for k in found['cascade'] - found['ladder alone']),
           'plays lost by the cascade': sorted(f'{k[0]} {plays_of[k]}' for k in found['ladder alone'] - found['cascade']),
           'share left to the ladder': left,
           'cost per hour (charged at 0600 NAS-scale figures)': cost(left)}
    with open(args.out, 'w') as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
        f.write('\n')
    print('left to the ladder', round(left, 3))
    for k, v in out['systems'].items():
        print(f'  {k:16}', {x: round(y, 1) for x, y in v.items()})
    print('  gained', out['plays gained by the cascade'])
    print('  lost', out['plays lost by the cascade'])
    for system, ws in wrong.items():
        for w in ws:
            print('  wrong', system, w)


# A registered panel.

def cmd_panel(args):
    """Per query of the ladder's arm: the cascade names C's confident
    files when C names any, the ladder's otherwise."""
    panel = ql.read_json(args.panel)
    lpanel = ql.read_json(args.ladder_panel)
    with open(args.panel, 'rb') as f:
        digest = __import__('hashlib').sha256(f.read()).hexdigest()
    with open(args.ladder_panel, 'rb') as f:
        ldigest = __import__('hashlib').sha256(f.read()).hexdigest()
    s = cp.read_system(args.candidate)
    queries, quota, _ = cp.panel_queries(s, panel, digest)
    lreport = ql.read_json(args.ladder)
    if lreport.get('panel_sha256') != ldigest or lpanel['name'] != panel['name']:
        sys.exit('the ladder report is not of the given ladder panel')
    numbers = {x['number'] for x in lpanel['excerpts']}
    lq = {}
    for q in lreport['queries']:
        if q['render'] in lq:
            sys.exit(f'the ladder searched a render twice: {q["render"]}')
        lq[q['render']] = {d['asset'] for d in q['detections'] if d['confident']}
    want = {q['render'] for q in queries if q['number'] in numbers}
    if set(lq) != want:
        sys.exit('the ladder report does not hold every query of its panel')
    of, titles, documented = cp.labels()
    table = defaultdict(Counter)
    brought = []
    for q in queries:
        if q['render'] not in want:
            continue
        e = panel['excerpts'][q['number']]
        blend = cp.is_blend(q['condition'])
        cfiles = set(cp.files_of(q, quota, s['pool']))
        lfiles = lq[q['render']]
        cascade = cfiles if cfiles else lfiles
        group = {a: npn.group_of(a, e, blend, of, titles, documented)[0] for a in cfiles | lfiles}
        l_ok = any(group[a] in ('a', 'b') for a in lfiles)
        c_ok = any(group[a] in ('a', 'b') for a in cascade)
        t = table[q['condition']]
        t['queries'] += 1
        t['ladder right'] += l_ok
        t['cascade right'] += c_ok
        t['gains'] += c_ok and not l_ok
        t['losses'] += l_ok and not c_ok
        t['ladder searched'] += not cfiles
        t['ladder wrong or related'] += any(group[a] in ('c', 'd') for a in lfiles)
        t['cascade wrong or related'] += any(group[a] in ('c', 'd') for a in cascade)
        for a in cascade - lfiles:
            if group[a] in ('c', 'd'):
                brought.append({'render': q['render'], 'asset': a, 'group': group[a]})
    out = {'by condition': {c: dict(v) for c, v in sorted(table.items())},
           'wrong or related brought in': brought}
    with open(args.out, 'w') as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
        f.write('\n')
    for c, v in out['by condition'].items():
        print(f'{c:22}', dict(v))
    for b in brought:
        print('  brought in', b)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    sub = parser.add_subparsers(dest='command', required=True)
    p = sub.add_parser('scan')
    p.add_argument('candidate', help="the invariant scan report (quota 40, run under the union)")
    p.add_argument('chains')
    p.add_argument('lines')
    p.add_argument('ladder', help="the ladder's scan report")
    p.add_argument('out')
    p.add_argument('--rule', default='A40T36', choices=cp.RULES)
    p = sub.add_parser('mixes')
    p.add_argument('candidate', help='NAME=REPORT,CHAINS,LINES:RULE+pool')
    p.add_argument('ladder')
    p.add_argument('out')
    p.add_argument('--prefix', required=True)
    p = sub.add_parser('panel')
    p.add_argument('panel')
    p.add_argument('candidate', help='NAME=REPORT,CHAINS,LINES:RULE+pool')
    p.add_argument('ladder')
    p.add_argument('ladder_panel')
    p.add_argument('out')
    args = parser.parse_args(argv)
    {'scan': cmd_scan, 'mixes': cmd_mixes, 'panel': cmd_panel}[args.command](args)


if __name__ == '__main__':
    main()
