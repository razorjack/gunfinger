#!/usr/bin/env python3
"""Session 151: the one-search window rules on new absent recordings,
registered (docs/brief-151.md; experiments 0920-0929).

    fresh_strangers.py draw --seed S --recordings N --exposed LEDGER OUTDIR
    fresh_strangers.py cutoff RUN_LOG K_FILE
    fresh_strangers.py score OUT CHUNK...
        CHUNK is PANEL,REPORT,EVIDENCE: a chunk file of the draw, the
        ladder's default report of it and its `--ladder-evidence`
    fresh_strangers.py select --seed S --random N OUTDIR CHUNK...
    fresh_strangers.py product-check --selection SEL OUT RUN... --evidence CHUNK...
        RUN is PANEL,REPORT of the selection searched with
        `--window-rule shifted-240`

`draw` is `stranger_tail.py draw` (session 135's design: one intact 30 s
excerpt per recording at native speed, a registered third of each block of
250 also as the equal-level blend, chunks of two blocks, every file leaving
out all N clusters) with this session's file names.

`score` replays every rule from one search's evidence
(`window_rules.file_strengths`) and counts, per rule and condition, the
recordings on which a file of group (c), (d1) or (d2) is named, those named
beyond today's rule, the pairs, the strongest file of each group with its
margin, and the one-sided 95% upper bound on each share (Clopper-Pearson,
`stranger_tail.upper_bound`; recordings, not queries). The registered
readings are computed on control (`READINGS`). The evidence keeps the
hits of candidates with 40 collected hits or more, so L2r, W2 and V3 are
0 for a file with fewer collected hits (a margin equal to the threshold
then says only that it was not measured); every named file is measured.

`cutoff` writes K, the last chunk of the scored panel (every chunk up to
it searched, both files, by `CUTOFF`, from the run log), once.

`select` draws the product check's sample from the scored evidence: every
query on which a file of group (c), (d1) or (d2) holds `SELECT_HITS` or
more under any rule's strength, and N other queries drawn at random.
`product-check` compares the product's counts (`--window-rule`) with the
replay, file by file, from `window_vote.EVIDENCE_FLOOR` hits up.

Standard library only.
"""

import argparse
import hashlib
import json
import os
import random
import re
import sys
from collections import Counter

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nas_panel as npl  # noqa: E402
import query_ledger as ql  # noqa: E402
import stranger_tail as st  # noqa: E402

PREFIX = 's151'
GROUPS = ('c', 'd1', 'd2')
CONDITIONS = (st.CONTROL, st.BLEND)
SELECT_HITS = 150
FLOOR = 40  # window_vote.EVIDENCE_FLOOR: the evidence keeps the hits of candidates from 40 collected hits
VERDICTS = os.path.join(ql.ROOT, 'docs', 'pair-verdicts.txt')
SAME_TITLES = os.path.join(ql.ROOT, 'docs', 'same-titles.txt')

# Each rule as (strength key, threshold) terms; a file is named when one
# term holds (strength at or above its threshold). `today` is 240 hits in
# 3 windows of the first grid; `L+S` the second grid's search (two
# searches, ADR 0027); `L2r` `--window-rule shifted` (240 in 3 windows of
# either grid, one search); `W2` `two-windows` (240 in 2 first-grid
# windows); `V3` windows every 5 s (distinct hits in 3 counted windows of
# both grids); `overlapping-242` is the product's value, V3 at 242 or
# today's rule.
RULES = {
    'today': (('L', 240),),
    'second-grid': (('L+S', 240),),
    'shifted-240': (('L2r', 240),),
    'two-windows-240': (('W2', 240),),
    'overlapping-200': (('V3', 200),),
    'overlapping-242': (('V3', 242), ('L', 240)),
}
BASE = 'today'

# The registered readings (0920), on control: (name, rule, relation, rule).
# `beyond` counts recordings with a (c), (d1) or (d2) file named by the rule
# and not by today's rule.
READINGS = (
    ('shifted names no more beyond today than the second grid', 'shifted-240', '<=', 'second-grid'),
    ('overlapping at 200 names more beyond today than the second grid', 'overlapping-200', '>',
     'second-grid'),
)

# The registered panel files, by name (filled in after the draw, before
# any search): a scored chunk must be one.
REGISTERED = {
    's151-panel-seed-2511-c1-blend': 'e5e73e8df2e85e0114770b978bc73d091c79ca3d928bf8dd209591b4cbd1883d',
    's151-panel-seed-2511-c1-control': '4df296f52c2ccb41124223cbd67a3fbe6bfb170a14a0da6725fd5f37beaae1f0',
    's151-panel-seed-2511-c2-blend': '7dfac60bf300991df6e65f779bf4a9c5359b0cc84401690092b1bd3e41b01d36',
    's151-panel-seed-2511-c2-control': 'd1633135b3318c270b45f687e1fa5ac53dc87151d6260e165993b3163633349c',
    's151-panel-seed-2511-c3-blend': '905ed9dde69e94f3d7f66c8059bd4308dc77e5eed65d4b7f003feabc3434a10d',
    's151-panel-seed-2511-c3-control': 'd82cf4366976e8a2d9dffee55081e8758082d11079b04498cd4ef299da3035ce',
    's151-panel-seed-2511-c4-blend': 'e689dbe9368b7a3b73a7f08b06dd0055cc0aa5a5423e326345e7bbf8c3e2f11e',
    's151-panel-seed-2511-c4-control': 'b275eb61a4b24e434bf828ea790a2f4b32c0d226eab3a03a9bf4b6f2ac908116',
    's151-panel-seed-2511-c5-blend': 'f52ce852a739a3518e9c37daaed771bc9b292ca63d934c3fc14b431192e8862c',
    's151-panel-seed-2511-c5-control': '6310e7e8de92611c99b2187c96a45d87235366be1927e4274ec4882c381d5022',
    's151-panel-seed-2511-c6-blend': 'e09619d89c31567411e0bdd618ba1bfd067fcdd5c4d95b662f128c0fe7735742',
    's151-panel-seed-2511-c6-control': '3295adfa9d34b0f843fa0d6c42acbc2e5813ab99c7698da3c55ff7a4ec94fcaf',
}

CHUNK_NAME = re.compile(rf'^{PREFIX}-panel-seed-(\d+)-c(\d+)-(control|blend)$')


def sha256(path):
    with open(path, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()


def dump(path, out):
    with open(path, 'w') as f:
        json.dump(out, f, indent=1, sort_keys=True, ensure_ascii=False, default=str)
        f.write('\n')


def check_snapshot():
    import equal_cost as ec
    for path in (VERDICTS, SAME_TITLES):
        if sha256(path) not in ec.SNAPSHOT.values():
            sys.exit(f'{path} is not the frozen snapshot')
    clusters, digest = ec.NAS_CLUSTERS
    if sha256(os.path.join(ql.ROOT, clusters)) != digest:
        sys.exit(f'{clusters} is not the frozen snapshot')


# --- draw -------------------------------------------------------------------------

def renamed(name, panel):
    new = name.replace('s135-', f'{PREFIX}-', 1)
    panel = dict(panel, name=new,
                 drawn_by=panel['drawn_by'].replace('stranger_tail.py', 'fresh_strangers.py'))
    return new, panel


def cmd_draw(args):
    lengths, of, members, exposed, related = npl.load_inputs(args.exposed)
    ineligible = npl.ineligible_paths(ql.read_json(npl.CANDIDATES_0065))
    sizes = {'present': 0, 'absent': args.recordings, 'relatives': 0}
    excerpts, excluded = npl.draw(args.seed, sizes, lengths, of, members, exposed, related,
                                  ineligible, set(lengths))
    os.makedirs(args.out, exist_ok=True)
    for name, panel in st.chunk_files(args.seed, excerpts, excluded, sizes, args.exposed, False):
        name, panel = renamed(name, panel)
        path = os.path.join(args.out, name + '.json')
        dump(path, panel)
        print(f'{name}: {len(panel["excerpts"])} excerpts, {len(excluded)} files left out; '
              f'{sha256(path)}')


# --- the replay --------------------------------------------------------------------

def margin(rule, v):
    """How far file strengths `v` stand below `rule`: the smallest
    threshold minus strength over its terms; named when 0 or less."""
    return min(h - v[k] for k, h in RULES[rule])


def named(rule, v):
    return margin(rule, v) <= 0


def check_chunks(panels, registered):
    """Whole chunks c1..ck of one draw in order, each a registered file:
    each chunk's control file, then its blend file."""
    seeds, expected = set(), []
    for p in panels:
        m = CHUNK_NAME.match(p['name'])
        if not m:
            sys.exit(f'{p["name"]}: not a chunk of this session\'s draw')
        seeds.add(m.group(1))
    k = len({CHUNK_NAME.match(p['name']).group(2) for p in panels})
    seed = seeds.pop() if len(seeds) == 1 else sys.exit('chunks of more than one draw')
    for c in range(1, k + 1):
        for cond in ('control', 'blend'):
            name = f'{PREFIX}-panel-seed-{seed}-c{c}-{cond}'
            if name in registered:
                expected.append(name)
    if [p['name'] for p in panels] != expected:
        sys.exit(f'the chunks are not c1..c{k} of the draw in order: {[p["name"] for p in panels]}')
    if any(p['excluded'] != panels[0]['excluded'] for p in panels):
        sys.exit('the chunks leave out different files')


def read_chunk(panel_path, report_path, evidence_path, registered):
    import short_plays as sp
    import window_rules as wr
    panel = ql.read_json(panel_path)
    if registered is not None and registered.get(panel['name']) != sha256(panel_path):
        sys.exit(f'{panel["name"]}: not a registered panel file')
    report = ql.read_json(report_path)
    sp.check_queries(report, panel, sha256(panel_path), 'ladder')
    sp.check_ladder(report)
    evidence = wr.read_evidence(evidence_path)
    return panel, report, evidence


def settle(strengths, first):
    """Raise the replayed strengths to what the first grid's own counts
    settle, for every detection (a clamped candidate has no hits to replay,
    so the replay leaves it at 0): two windows decide W2 (`hits`); three
    decide today's rule, which L2r contains, and V3, whose distinct hits in
    both grids' counted windows include the first grid's
    (`window_vote.check_detection`)."""
    for d in first:
        v = strengths[d['asset']]
        if d['windows'] >= 2:
            v['W2'] = max(v['W2'], d['hits'])
        if d['windows'] >= 3:
            v['L2r'] = max(v['L2r'], d['hits'])
            v['V3'] = max(v['V3'], d['hits'])


def unsettled(rows):
    """Files of group (c), (d1) or (d2) with a clamped candidate of 40 hits
    or more: their L2r, W2 or V3 above the first grid's counts is unknown."""
    return [dict(query=r['label'], condition=r['condition'], file=a, group=v['group'],
                 strengths={k: v[k] for k in ('L', 'L+S', 'L2r', 'W2', 'V3')}, hits=v['clamped_hits'])
            for r in rows for a, v in r['files'].items() if v['clamped'] and v['clamped_hits'] >= FLOOR]


def query_rows(panel, report, evidence, ctx, forbidden):
    """Per query: each file of another recording with its strengths under
    every rule, its group and whether a candidate of it was clamped."""
    import window_rules as wr
    blend = panel['conditions'] == [st.BLEND]
    rows = []
    for q in report['queries']:
        r = evidence.get(q['render'])
        if r is None:
            sys.exit(f'{q["render"]}: no evidence line')
        if [(d['asset'], d['hits'], d['windows']) for d in r['first']] != \
                [(d['asset'], d['hits'], d['windows']) for d in q['detections']]:
            sys.exit(f'{q["render"]}: the evidence is not the report\'s search')
        e = panel['excerpts'][q['number']]
        strengths, _ = wr.file_strengths(r)
        settle(strengths, r['first'])
        clamped = {}
        for d in r['first'] + r['second']:
            if d.get('clamped'):
                clamped[d['asset']] = max(clamped.get(d['asset'], 0), d['hits'])
        files = {}
        for a, v in strengths.items():
            if ql.cluster_of(ctx.of, a) in forbidden:
                sys.exit(f'{q["render"]}: {a} is left out of the index')
            group, link = st.classify({'asset': a}, e, blend, ctx)
            if group not in GROUPS:
                continue
            files[a] = dict({k: v[k] for k in ('L', 'L+S', 'L2r', 'W2', 'V3')}, group=group,
                            link=link, clamped=a in clamped, clamped_hits=clamped.get(a, 0))
        rows.append(dict(label=f'{panel["name"]}#{q["number"]}', condition=q['condition'],
                         cluster=e['cluster'], asset=e['asset'], files=files))
    return rows


def forbidden_of(panels, ctx):
    out = {ql.cluster_of(ctx.of, p) for p in panels[0]['excluded']}
    for p in panels:
        for e in p['excerpts']:
            out.add(e['cluster'])
            if 'partner' in e:
                out.add(e['partner']['cluster'])
    return out


def strongest_of(rows, rule, group, beyond):
    """The file of `group` nearest to (or furthest past) `rule`'s
    threshold, by margin; with `beyond`, among files today's rule does not
    name on that query."""
    best = min(((margin(rule, v), r['label'], a, v) for r in rows for a, v in r['files'].items()
                if v['group'] == group and not (beyond and named(BASE, v))),
               default=None, key=lambda x: (x[0], x[1], x[2]))
    return None if best is None else dict(
        margin=best[0], query=best[1], file=best[2],
        strengths={k: best[3][k] for k in ('L', 'L+S', 'L2r', 'W2', 'V3')})


def rule_counts(rows, rule):
    """One rule's counts on one condition's rows."""
    n = len({r['cluster'] for r in rows})
    by_group = {g: set() for g in GROUPS}
    beyond = {g: set() for g in GROUPS}
    pairs, rec_pairs = 0, set()
    for r in rows:
        for a, v in r['files'].items():
            if not named(rule, v):
                continue
            pairs += 1
            rec_pairs.add((r['cluster'], a))
            by_group[v['group']].add(r['cluster'])
            if not named(BASE, v):
                beyond[v['group']].add(r['cluster'])
    anyg = set().union(*by_group.values())
    anyb = set().union(*beyond.values())
    strongest = {g: strongest_of(rows, rule, g, False) for g in GROUPS}
    strongest_beyond = {g: strongest_of(rows, rule, g, True) for g in GROUPS}
    return {
        'recordings': n,
        'named': len(anyg), 'named_upper_95': st.upper_bound(len(anyg), n),
        'named_by_group': {g: len(s) for g, s in by_group.items()},
        'named_by_group_upper_95': {g: st.upper_bound(len(s), n) for g, s in by_group.items()},
        'beyond_today': len(anyb), 'beyond_today_upper_95': st.upper_bound(len(anyb), n),
        'beyond_today_by_group': {g: len(s) for g, s in beyond.items()},
        'beyond_today_by_group_upper_95': {g: st.upper_bound(len(s), n) for g, s in beyond.items()},
        'beyond_today_recordings': sorted(anyb),
        'query_file_pairs': pairs, 'recording_file_pairs': len(rec_pairs),
        'strongest': strongest, 'strongest_beyond_today': strongest_beyond,
    }


def readings(control):
    ops = {'<=': lambda a, b: a <= b, '>': lambda a, b: a > b}
    out = []
    for name, a, op, b in READINGS:
        x, y = control[a]['beyond_today'], control[b]['beyond_today']
        ra, rb = set(control[a]['beyond_today_recordings']), set(control[b]['beyond_today_recordings'])
        out.append(dict(reading=name, rule=a, against=b, value=x, against_value=y,
                        only_rule=sorted(ra - rb), only_against=sorted(rb - ra),
                        holds=ops[op](x, y)))
    return out


def named_list(rows):
    """Every file of group (c), (d1) or (d2) named by any rule, with the
    rules that name it: for the user's listening list."""
    out = []
    for r in rows:
        for a, v in r['files'].items():
            by = [k for k in RULES if named(k, v)]
            if by:
                out.append(dict(query=r['label'], condition=r['condition'], played=r['asset'],
                                file=a, group=v['group'], link=v['link'], clamped=v['clamped'],
                                rules=by, strengths={k: v[k] for k in ('L', 'L+S', 'L2r', 'W2', 'V3')}))
    return out


def all_rows(chunks, registered, ctx):
    read = [read_chunk(*c, registered) for c in chunks]
    panels = [x[0] for x in read]
    if registered is not None:
        check_chunks(panels, registered)
    forbidden = forbidden_of(panels, ctx)
    rows = []
    for panel, report, evidence in read:
        rows += query_rows(panel, report, evidence, ctx, forbidden)
    return panels, rows


def score(rows):
    out = {}
    for cond in CONDITIONS:
        sub = [r for r in rows if r['condition'] == cond]
        if sub:
            out[cond] = {k: rule_counts(sub, k) for k in RULES}
    return out


def cmd_score(args):
    check_snapshot()
    ctx = st.Context(VERDICTS, SAME_TITLES)
    chunks = [c.split(',') for c in args.chunk]
    if any(len(c) != 3 for c in chunks):
        sys.exit('a chunk is PANEL,REPORT,EVIDENCE')
    panels, rows = all_rows(chunks, None if args.unregistered else REGISTERED, ctx)
    by_cond = score(rows)
    out = {'chunks': [p['name'] for p in panels], 'registered': not args.unregistered,
           'chunk_sha256': {p['name']: sha256(c[0]) for p, c in zip(panels, chunks)},
           'queries': Counter(r['condition'] for r in rows),
           'unsettled_clamped': unsettled(rows),
           'counts': by_cond, 'readings': readings(by_cond[st.CONTROL]),
           'named': named_list(rows),
           'verdicts_sha256': sha256(VERDICTS), 'same_titles_sha256': sha256(SAME_TITLES)}
    dump(args.out, out)
    print_summary(out)


def print_summary(out):
    print('queries', dict(out['queries']))
    for cond, rules in out['counts'].items():
        print(f'== {cond}')
        for k, c in rules.items():
            s = {g: (v['margin'], os.path.basename(v['file'])[:40]) if v else None
                 for g, v in c['strongest_beyond_today'].items()}
            print(f'{k:16} named {c["named"]:3} (<= {c["named_upper_95"]:.4f}) {c["named_by_group"]}  '
                  f'beyond today {c["beyond_today"]:3} (<= {c["beyond_today_upper_95"]:.4f})  '
                  f'pairs {c["recording_file_pairs"]}/{c["query_file_pairs"]}  strongest beyond today {s}')
    for r in out['readings']:
        print(r)
    print('unsettled clamped files', len(out['unsettled_clamped']), out['unsettled_clamped'][:5])


# --- the stopping rule -----------------------------------------------------------

CUTOFF = '2026-12-20T08:15:00+01:00'
END_LINE = re.compile(r'^end ladder-c(\d+)-(control|blend) exit 0 (\S+)$')


def cutoff_k(lines, chunks=6, cutoff=CUTOFF):
    """The largest K such that every chunk up to K had both searches end
    with exit 0 by the cutoff (the run log's `end` lines)."""
    from datetime import datetime
    limit = datetime.fromisoformat(cutoff)
    done = set()
    for line in lines:
        m = END_LINE.match(line.strip())
        if m and datetime.fromisoformat(m.group(3)) <= limit:
            done.add((int(m.group(1)), m.group(2)))
    k = 0
    while k < chunks and {(k + 1, 'control'), (k + 1, 'blend')} <= done:
        k += 1
    return k


def cmd_cutoff(args):
    if os.path.exists(args.out):
        sys.exit(f'{args.out} exists: K is decided once')
    with open(args.log) as f:
        k = cutoff_k(f)
    if k == 0:
        sys.exit('no chunk finished by the cutoff')
    with open(args.out, 'w') as f:
        f.write(f'{k}\n')
    print(f'K = {k} (cutoff {CUTOFF})')


# --- the product check --------------------------------------------------------------

def chosen(rows, seed, n):
    over = sorted(r['label'] for r in rows
                  if any(max(v[k] for k in ('L', 'L2r', 'W2', 'V3')) >= SELECT_HITS
                         for v in r['files'].values()))
    rest = sorted(r['label'] for r in rows if r['label'] not in set(over))
    drawn = sorted(random.Random(seed).sample(rest, min(n, len(rest))))
    return over, drawn


def cmd_select(args):
    check_snapshot()
    ctx = st.Context(VERDICTS, SAME_TITLES)
    chunks = [c.split(',') for c in args.chunk]
    panels, rows = all_rows(chunks, REGISTERED, ctx)
    over, drawn = chosen(rows, args.seed, args.random)
    keep = set(over) | set(drawn)
    excerpts = {}
    for p in panels:
        for e in p['excerpts']:
            excerpts[f'{p["name"]}#{e["number"]}'] = e
    cond_of = {r['label']: r['condition'] for r in rows}
    os.makedirs(args.out, exist_ok=True)
    written = {}
    for cond, suffix in ((st.CONTROL, 'control'), (st.BLEND, 'blend')):
        labels = sorted(k for k in keep if cond_of[k] == cond)
        if not labels:
            continue
        name = f'{PREFIX}-check-seed-{args.seed}-{suffix}'
        panel = {'name': name, 'seed': panels[0]['seed'], 'drawn_by': 'scripts/analysis/fresh_strangers.py select',
                 'sizes': {'present': 0, 'absent': len(labels), 'relatives': 0},
                 'conditions': [cond], 'speeds_percent': list(st.SPEEDS),
                 'excluded': panels[0]['excluded'],
                 'excerpts': [dict(excerpts[k], number=i) for i, k in enumerate(labels)],
                 'design': panels[0].get('design'), 'exposed_from': panels[0].get('exposed_from'),
                 'from_queries': labels}
        path = os.path.join(args.out, name + '.json')
        dump(path, panel)
        written[name] = sha256(path)
    out = {'seed': args.seed, 'random': args.random, 'threshold': SELECT_HITS, 'queries': len(rows),
           'over': over, 'drawn': drawn, 'chunks': [p['name'] for p in panels], 'panels': written}
    dump(os.path.join(args.out, 'selection.json'), out)
    print(f'{len(rows)} queries; {len(over)} at {SELECT_HITS} or more, {len(drawn)} drawn; {written}')


def product_files(q):
    """The product's strengths per file of one query (`window_vote`)."""
    import window_vote as wv
    zero = {k: 0 for k in ('L', 'L2r', 'W2', 'V3')}
    mine = {}
    for d in q['detections']:
        if wv.confident_under(d, 'shifted-240') != d['confident']:
            sys.exit(f'{q["render"]}: {d["asset"]}: the level is not shifted-240\'s')
        v = wv.product_strengths(d)
        m = mine.setdefault(d['asset'], dict(zero))
        for k in zero:
            m[k] = max(m[k], v[k])
    return mine


CHECK_LEVELS = {'today': lambda v: v['L'] >= 240, 'shifted-240': lambda v: v['L2r'] >= 240,
                'two-windows-240': lambda v: v['W2'] >= 240, 'overlapping-200': lambda v: v['V3'] >= 200,
                'overlapping-242': lambda v: v['V3'] >= 242 or v['L'] >= 240}


def compare(label, mine, theirs, clamped):
    """File-by-file differences from FLOOR up, and each level's agreement."""
    keys = ('L', 'L2r', 'W2', 'V3')
    zero = {k: 0 for k in keys}
    diffs, named_counts = [], {k: [0, 0, 0] for k in CHECK_LEVELS}
    for a in sorted(set(mine) | set(theirs)):
        x, y = mine.get(a, zero), theirs.get(a, zero)
        d = {k: (x[k], y[k]) for k in keys if x[k] != y[k] and max(x[k], y[k]) >= FLOOR}
        if d:
            diffs.append(dict(query=label, file=a, clamped=a in clamped, product_replay=d))
        for k, passes in CHECK_LEVELS.items():
            p, e = passes(x), passes(y)
            named_counts[k][0] += p
            named_counts[k][1] += e
            named_counts[k][2] += p != e and a not in clamped
    return diffs, named_counts


def cmd_product_check(args):
    import window_rules as wr
    import window_vote as wv
    check_snapshot()
    selection = ql.read_json(args.selection)
    replay = {}
    for spec in args.evidence:
        panel, report, evidence = read_chunk(*spec.split(','), REGISTERED)
        for q in report['queries']:
            r = evidence[q['render']]
            if [(d['asset'], d['hits'], d['windows']) for d in r['first']] != \
                    [(d['asset'], d['hits'], d['windows']) for d in q['detections']]:
                sys.exit(f'{q["render"]}: the evidence is not the report\'s search')
            replay[f'{panel["name"]}#{q["number"]}'] = r
    seen, differing_queries, diffs = [], 0, []
    named_counts = {k: [0, 0, 0] for k in CHECK_LEVELS}
    for spec in args.run:
        panel_path, report_path = spec.split(',')
        panel = ql.read_json(panel_path)
        if selection['panels'].get(panel['name']) != sha256(panel_path):
            sys.exit(f'{panel["name"]}: not a panel of the selection')
        report = ql.read_json(report_path)
        wv.check_panel_report(report, panel, sha256(panel_path), 'shifted-240')
        for q, label in zip(report['queries'], panel['from_queries']):
            seen.append(label)
            r = replay.get(label)
            if r is None:
                sys.exit(f'{label}: no replay')
            if [(d['asset'], d['hits'], d['windows']) for d in r['first']] != \
                    [(d['asset'], d['hits'], d['windows']) for d in q['detections']]:
                differing_queries += 1
            theirs, _ = wr.file_strengths(r)
            settle(theirs, r['first'])
            theirs = {a: {k: v[k] for k in ('L', 'L2r', 'W2', 'V3')} for a, v in theirs.items()}
            clamped = {d['asset'] for d in r['first'] if d.get('clamped')}
            d, c = compare(label, product_files(q), theirs, clamped)
            diffs += d
            for k in named_counts:
                for i in range(3):
                    named_counts[k][i] += c[k][i]
    if sorted(seen) != sorted(selection['over'] + selection['drawn']):
        sys.exit('the runs do not hold the selection\'s queries once each')
    unexempt = [d for d in diffs if not d['clamped']]
    out = {'queries_compared': len(seen), 'first_grid_differs': differing_queries,
           'files_differing': len(diffs), 'files_differing_unexempt': len(unexempt), 'differences': diffs,
           'confident_files': {k: dict(product=v[0], replay=v[1], disagreeing_unexempt=v[2])
                               for k, v in named_counts.items()}}
    out['holds'] = not unexempt and not differing_queries and not any(v[2] for v in named_counts.values())
    dump(args.out, out)
    print(json.dumps({k: out[k] for k in out if k != 'differences'}))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    sub = ap.add_subparsers(dest='cmd', required=True)
    s = sub.add_parser('draw')
    s.add_argument('--seed', type=int, required=True)
    s.add_argument('--recordings', type=int, required=True)
    s.add_argument('--exposed', required=True)
    s.add_argument('out')
    s = sub.add_parser('score')
    s.add_argument('--unregistered', action='store_true',
                   help='seen panels (the pilot): no registration or chunk check')
    s.add_argument('out')
    s.add_argument('chunk', nargs='+')
    s = sub.add_parser('cutoff')
    s.add_argument('log')
    s.add_argument('out')
    s = sub.add_parser('select')
    s.add_argument('--seed', type=int, required=True)
    s.add_argument('--random', type=int, required=True)
    s.add_argument('out')
    s.add_argument('chunk', nargs='+')
    s = sub.add_parser('product-check')
    s.add_argument('--selection', required=True)
    s.add_argument('--evidence', nargs='+', required=True, help='PANEL,REPORT,EVIDENCE of the scored run')
    s.add_argument('out')
    s.add_argument('run', nargs='+', help='PANEL,REPORT of the --window-rule run')
    args = ap.parse_args(argv)
    {'draw': cmd_draw, 'score': cmd_score, 'cutoff': cmd_cutoff, 'select': cmd_select,
     'product-check': cmd_product_check}[args.cmd](args)


if __name__ == '__main__':
    main()
