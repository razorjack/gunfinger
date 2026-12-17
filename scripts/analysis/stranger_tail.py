#!/usr/bin/env python3
"""Session 135: the strongest stranger among many new absent recordings
(docs/brief-135.md).

`draw` draws an absent arm of N clusters with `nas_panel.draw` (each
cluster left out of the index whole), in blocks of BLOCK recordings in the
draw's order, and a registered random third of each block for the
equal-level blend. It writes the panel files in chunks of whole blocks:
per chunk one file of intact 30 s excerpts at native speed (`control`)
and one of the chunk's blend third (`beatmatched-0db`, each partner the
next blend excerpt of the same chunk). Every file leaves out the files of
all N clusters, so every query searches the same index.

    stranger_tail.py draw --seed S --recordings N --exposed LEDGER [--pilot] OUTDIR
    stranger_tail.py score --chunk PANEL,LADDER_REPORT,LADDER_GRID,R_REPORT,CHAINS,LINES ... OUT

`score` reads, per panel file, the ladder's report with its grid lines
(`--ladder-second-grid`) and R's report (quota 40 under A40 or T3-36) with
its chains and break lines (`--second-grid`), and finds every detection of
another recording on each grid, for four systems: L (the ladder's first
grid), L+2 (either grid), R and R+2. A detection's level is the ladder's
hits in at least 3 windows, or R's T3-equivalent level: 72 + the largest k
at which it passes A80+k or T72+k (`equal_cost.r_reach`). Groups are
`nas_panel.group_of`'s; group (d) is split by `name_link` into (d1), the
detected file shares an artist or a title with a played recording, and
(d2), neither.
"""

import argparse
import hashlib
import json
import math
import os
import random
import re
import sys
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nas_panel as npl  # noqa: E402
import query_ledger as ql  # noqa: E402

BLOCK = 250
CHUNK_BLOCKS = 2
BLEND_SHARE = 3
CONTROL = 'control'
BLEND = 'beatmatched-0db'
SPEEDS = [0.0]


# --- the draw -----------------------------------------------------------------

def blocks(excerpts, size=BLOCK):
    return [excerpts[i:i + size] for i in range(0, len(excerpts), size)]


def blend_third(seed, block_index, block):
    """The block's blend excerpts: round(len / 3) of them, drawn by a
    generator of the seed and the block, in the draw's order."""
    rng = random.Random(f'blend-{seed}-{block_index}')
    k = round(len(block) / BLEND_SHARE)
    chosen = set(rng.sample(range(len(block)), k))
    return [e for i, e in enumerate(block) if i in chosen]


def panel_file(name, seed, excerpts, condition, excluded, sizes, exposed, pilot, partners):
    out = []
    for i, e in enumerate(excerpts):
        x = {k: v for k, v in e.items() if k != 'partner'}
        x['draw_number'] = e['number']
        x['number'] = i
        if partners:
            p = excerpts[(i + 1) % len(excerpts)]
            x['partner'] = {'asset': p['asset'], 'start_seconds': p['start_seconds'],
                            'cluster': p['cluster']}
        out.append(x)
    return {
        'name': name,
        'seed': seed,
        'drawn_by': 'scripts/analysis/stranger_tail.py draw' + (' --pilot' if pilot else ''),
        'sizes': sizes,
        'conditions': [condition],
        'speeds_percent': SPEEDS,
        'excluded': excluded,
        'excerpts': out,
        'design': 's135',
        'exposed_from': os.path.relpath(os.path.abspath(exposed), ql.ROOT),
    }


def chunk_files(seed, excerpts, excluded, sizes, exposed, pilot):
    """(file name, panel) of every chunk, control then blend."""
    kind = 'pilot' if pilot else 'panel'
    bl = blocks(excerpts)
    out = []
    for c in range(0, len(bl), CHUNK_BLOCKS):
        chunk = [e for b in bl[c:c + CHUNK_BLOCKS] for e in b]
        third = [e for j, b in enumerate(bl[c:c + CHUNK_BLOCKS]) for e in blend_third(seed, c + j, b)]
        n = c // CHUNK_BLOCKS + 1
        base = f's135-{kind}-seed-{seed}-c{n}'
        out.append((base + '-control', panel_file(base + '-control', seed, chunk, CONTROL, excluded,
                                                  sizes, exposed, pilot, partners=False)))
        if len(third) >= 2:
            out.append((base + '-blend', panel_file(base + '-blend', seed, third, BLEND, excluded,
                                                    sizes, exposed, pilot, partners=True)))
    return out


def cmd_draw(args):
    lengths, of, members, exposed, related = npl.load_inputs(args.exposed)
    ineligible = npl.ineligible_paths(ql.read_json(npl.CANDIDATES_0065))
    sizes = {'present': 0, 'absent': args.recordings, 'relatives': 0}
    excerpts, excluded = npl.draw(args.seed, sizes, lengths, of, members, exposed, related,
                                  ineligible, set(lengths), pilot=args.pilot)
    os.makedirs(args.out, exist_ok=True)
    for name, panel in chunk_files(args.seed, excerpts, excluded, sizes, args.exposed, args.pilot):
        path = os.path.join(args.out, name + '.json')
        with open(path, 'w') as f:
            json.dump(panel, f, indent=1, ensure_ascii=False)
            f.write('\n')
        print(f'{name}: {len(panel["excerpts"])} excerpts, {len(excluded)} files left out; wrote {path}')


# --- names: the (d1)/(d2) rule --------------------------------------------------

# Words a title may end in that name a version of it.
VERSION_WORDS = {'vip', 'remix', 'rmx', 'mix', 'edit', 'dub', 'bootleg', 'refix', 'version',
                 'original', 'remaster', 'remastered', 'remake', 'instrumental', 'vocal',
                 'extended', 'radio', 'club', 're', 'mixed', 'master', 'refx', 'rework'}
ARTIST_SPLIT = re.compile(r'\s*(?:&|,|\+|\bfeat\b\.?|\bft\b\.?|\bfeaturing\b|\bvs\b\.?|\bx\b|\band\b|\bpres\b\.?|\bmeets\b)\s*')
BRACKETS = re.compile(r'[\(\[\{][^\)\]\}]*[\)\]\}]')
MIN_KEY = 3
# Keys that name no artist or title.
STOP_KEYS = {'various', 'variousartists', 'va', 'unknown', 'unknownartist', 'untitled',
             'intro', 'outro'}


def plain(text):
    text = unicodedata.normalize('NFKD', text)
    text = ''.join(c for c in text if not unicodedata.combining(c))
    text = re.sub('[\u2010-\u2015\u2212]', '-', text)
    return text.lower().replace('_', ' ')


def key(text):
    return re.sub(r'[^a-z0-9]', '', text)


def artist_title(path):
    """(artist part, title part) of a file name, its bracketed parts
    removed first: split at ' - ', dropping leading parts of digits only
    (track numbers), the artist the first part left and the title the
    next; a name without ' - ' (a scene name) is split at '-', dropping a
    leading track or side marker (digits, or up to 2 characters) and, from
    3 parts on, the trailing group. A name whose artist and title lie
    inside brackets yields neither, so it links by neither."""
    stem = plain(os.path.splitext(os.path.basename(path))[0])
    stem = re.sub(r'\s+', ' ', BRACKETS.sub(' ', stem)).strip()
    if ' - ' in stem:
        parts = [p.strip() for p in stem.split(' - ')]
        while len(parts) > 1 and re.fullmatch(r'[\d\s.]*', parts[0]):
            parts = parts[1:]
        if len(parts) >= 2:
            return re.sub(r'^\d+[\s.]+', '', parts[0]), parts[1]
        return '', parts[0]
    parts = [p.strip() for p in stem.split('-') if p.strip()]
    if parts and (parts[0].isdigit() or len(parts[0]) <= 2):
        parts = parts[1:]
    if len(parts) >= 3:
        parts = parts[:-1]
    if len(parts) < 2:
        return '', ' '.join(parts)
    return parts[0], ' '.join(parts[1:])


def artists(path):
    a, _ = artist_title(path)
    a = BRACKETS.sub(' ', a)
    return {key(x) for x in ARTIST_SPLIT.split(a)
            if len(key(x)) >= MIN_KEY and key(x) not in STOP_KEYS}


def title_key(path):
    _, t = artist_title(path)
    t = BRACKETS.sub(' ', t)
    t = re.split(r'\s(?:feat|ft|featuring)\b', t)[0]
    words = [w for w in re.split(r'[^a-z0-9]+', t) if w]
    while words and words[-1] in VERSION_WORDS:
        words.pop()
    k = ''.join(words)
    return k if len(k) >= MIN_KEY and k not in STOP_KEYS else None


def name_link(detected, played_paths):
    """'artist' or 'title' when the detected file shares an artist or a
    title with one of the played files, else None."""
    da, dt = artists(detected), title_key(detected)
    for p in played_paths:
        if da & artists(p):
            return 'artist'
        if dt is not None and dt == title_key(p):
            return 'title'
    return None


# --- levels and bounds ----------------------------------------------------------

SYSTEMS = ['L', 'L+2', 'R', 'R+2']
LADDER_LEVELS = [60, 100, 120, 131, 155, 200, 240]
R_LEVELS = [48, 60, 72, 80]
# Brief 135, step 4: pairs read by name from these levels on.
READ_FROM = {'L': 100, 'R': 60}
# The candidate second levels of the ladder judged by the registered
# criterion, and the margin it asks below each.
CANDIDATES = [131, 155, 200]
MARGIN = 0.8
R_FLOOR = 10  # quota 40: a window of 10 hits or more counts in T3
R_RULE = (80, 72)
R_QUOTA = 40
# The lowest R level at which R+2 is complete: the second grid's lines
# are written from 40 raw hits, and a chain of 39 raw hits reaches 39.
R_OBSERVABLE = 40
GROUPS = ['c', 'd1', 'd2']


def engine_of(system):
    return system[0]


def ladder_level(det):
    """The ladder's level: hits, when in 3 windows or more."""
    return det['hits'] if det['windows'] >= 3 else None


def r_level(hits):
    """R's T3-equivalent level of a chain's hits per window: 72 + the
    largest k at which A80+k or T72+k passes; None below 3 windows."""
    counted = [h for h in hits if h >= R_FLOOR]
    ks = ([sum(hits) - R_RULE[0]] if len(hits) >= 3 else []) \
        + ([sum(counted) - R_RULE[1]] if len(counted) >= 3 else [])
    return R_RULE[1] + max(ks) if ks else None


def binomial_cdf(k, n, p):
    if p <= 0.0:
        return 1.0
    if p >= 1.0:
        return 0.0 if k < n else 1.0
    lp, lq = math.log(p), math.log1p(-p)
    return min(1.0, sum(math.exp(math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1)
                                 + i * lp + (n - i) * lq) for i in range(k + 1)))


def upper_bound(k, n, confidence=0.95):
    """The exact one-sided upper bound (Clopper-Pearson) on a share after
    k events among n recordings."""
    if n == 0:
        return None
    if k >= n:
        return 1.0
    if k == 0:
        return 1 - (1 - confidence) ** (1 / n)
    lo, hi = k / n, 1.0
    for _ in range(100):
        mid = (lo + hi) / 2
        if binomial_cdf(k, n, mid) > 1 - confidence:
            lo = mid
        else:
            hi = mid
    return hi


# --- the score ------------------------------------------------------------------

def sha256(path):
    with open(path, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()


# The registered panel files (0770), by name: a scored chunk must be one.
REGISTERED = {
    's135-panel-seed-2351-c1-blend': '82a54aeca260c277961dd82c72f3c3753b8ea3ca3774f4e4cc0ec33096c28384',
    's135-panel-seed-2351-c1-control': '3a38bab65b97d76f1bba19a11a7975be6c3ef77b25c93be953de96a1fcb0e7c8',
    's135-panel-seed-2351-c2-blend': 'a3e20a4aba73ba6a6095c5f0d159470bcc183f3ac7e2eea83bff53164b267b26',
    's135-panel-seed-2351-c2-control': 'a5750fc330ce4fc23457253c6c5d2b4c888eae566f773a09dd241e7f9ac5dcd4',
    's135-panel-seed-2351-c3-blend': '3ec2d72de00d2fd2e5dd7edc758c81ae309cf0e6c5248088be1cf41ae6e655b1',
    's135-panel-seed-2351-c3-control': '4886a7dcc491b158bc76dbb6abe733a6d36307606c4aaa05559ffc8e735d2d46',
    's135-panel-seed-2351-c4-blend': '1db1da637678a67f64a6b7cef55ec9fee2f9c5e78766f58a39394d16f2d22892',
    's135-panel-seed-2351-c4-control': 'b2484272d4392095441381e5859ccd710219d74e7f4ee9e8ace6697928e74e2c',
    's135-panel-seed-2351-c5-blend': '90ff2b1c0d573c0bf48c260916edb6c696ed13b75d3f4dca96db088d3ab6553a',
    's135-panel-seed-2351-c5-control': '8a722a1f18f45f4272e6e6feb48453f0424b15e0045229a3247162639c721e89',
    's135-panel-seed-2351-c6-blend': '89d222ba5d03f2c1a2f748e92173700e417c7b7f27f77d5681607d3d31a01f55',
    's135-panel-seed-2351-c6-control': 'd8083031f00086cd5b2bd6620c107bffd1ac31e09305ca115da687c0be3266c5',}

CHUNK_NAME = re.compile(r'^s135-(panel|pilot)-seed-(\d+)-c(\d+)-(control|blend)$')


def check_chunks(panels):
    """The panel files form whole chunks c1..ck of one draw, in order:
    every control file of the chunks and each chunk's blend file, the same
    left-out files throughout."""
    names = [CHUNK_NAME.match(p['name']) for p in panels]
    if not all(names):
        sys.exit('a panel file not written by stranger_tail.py draw')
    kinds = {(m.group(1), m.group(2)) for m in names}
    if len(kinds) != 1:
        sys.exit(f'panel files of more than one draw: {sorted(kinds)}')
    control = sorted(int(m.group(3)) for m in names if m.group(4) == 'control')
    blend = sorted(int(m.group(3)) for m in names if m.group(4) == 'blend')
    if control != list(range(1, len(control) + 1)) or blend != control:
        sys.exit(f'chunks not whole and in order: control {control}, blend {blend}')
    if len({tuple(p['excluded']) for p in panels}) != 1:
        sys.exit('the panel files leave out different files')
    for p in panels:
        expected = [CONTROL] if p['name'].endswith('-control') else [BLEND]
        if p['conditions'] != expected or p['speeds_percent'] != SPEEDS:
            sys.exit(f'{p["name"]}: conditions {p["conditions"]} at {p["speeds_percent"]}')
        if any(e['arm'] != 'absent' for e in p['excerpts']):
            sys.exit(f'{p["name"]}: an excerpt outside the absent arm')
    played = [e['cluster'] for p in panels if p['name'].endswith('-control') for e in p['excerpts']]
    if len(played) != len(set(played)):
        sys.exit('a cluster played twice on control')
    for p in panels:
        if p['name'].endswith('-blend') and not {e['cluster'] for e in p['excerpts']} <= set(played):
            sys.exit(f'{p["name"]}: a blend of a recording not on control')


def detections(lq, iq, lgrid, chain, lined):
    """Every detection of one render: (system's grid, asset, hits, windows,
    level), grid 1 then grid 2 for each engine, after checking that the
    lines hold the reports' detections."""
    import composed as cp
    if lgrid['lead_seconds'] != 5.0:
        sys.exit(f'{lq["render"]}: the ladder\'s second grid is not led by 5 s')
    if [(d['asset'], d['hits'], d['windows'], d['confident']) for d in lgrid['first']] != \
            [(d['asset'], d['hits'], d['windows'], d['confident']) for d in lq['detections']]:
        sys.exit(f'{lq["render"]}: the ladder\'s grid line does not hold its report\'s detections')
    if len(chain['detections']) != len(iq['detections']):
        sys.exit(f'{iq["render"]}: the chain line does not hold the report\'s detections')
    for d, t in zip(iq['detections'], chain['detections']):
        if (d['asset'], d['hits'], d['windows']) != (t['asset'], t['hits'], t['windows']):
            sys.exit(f'{iq["render"]}: the chain names {t["asset"]}, the report {d["asset"]}')
    second = lined.get('second_grid')
    if second is None or second['offset_seconds'] != 5.0 or lined['quota'] != R_QUOTA:
        sys.exit(f'{iq["render"]}: no second grid moved 5 s at quota {R_QUOTA} in the break line')
    out = []
    for grid, dets in ((1, lgrid['first']), (2, lgrid['second'])):
        for d in dets:
            level = ladder_level(d)
            if level is not None and (level >= 240) != d['confident']:
                sys.exit(f'{lq["render"]}: {d["asset"]} at {level} hits, confident {d["confident"]}')
            out.append(dict(engine='L', grid=grid, asset=d['asset'], hits=d['hits'],
                            windows=d['windows'], level=level,
                            span=(d['start_seconds'], d['end_seconds'])))
    for grid, dets in ((1, chain['detections']), (2, second['detections'])):
        for t in dets:
            hits = [x[1] for x in t['lines']]
            level = r_level(hits)
            if (level is not None and level >= R_RULE[1]) != cp.confident('A40T36', hits, R_QUOTA):
                sys.exit(f'{iq["render"]}: R\'s level of {t["asset"]} differs from A40 or T3-36')
            out.append(dict(engine='R', grid=grid, asset=t['asset'], hits=t['hits'],
                            windows=t['windows'], level=level, lines=hits,
                            span=(t['start_seconds'], t['end_seconds'])))
    return out


def in_system(det, system):
    return det['engine'] == engine_of(system) and (det['grid'] == 1 or system.endswith('+2'))


class Context:
    def __init__(self, verdicts, same_titles):
        self.of, self.members = ql.load_clusters([os.path.join(ql.ROOT, p) for p in ql.CLUSTER_FILES])
        self.titles = npl.cluster_links(npl.same_title_pairs(same_titles), self.of)
        verdict_lines = ql.verdict_lines(verdicts)
        self.documented = npl.cluster_links([(a, b) for label, a, b, _ in verdict_lines
                                             if label == 'different'], self.of)
        self.related = npl.relations(verdict_lines, ql.read_json(npl.LIBRARY_WIDE_PAIRS)['pairs'],
                                     self.of)
        self.pairs = {}
        for p in ql.read_json(npl.LIBRARY_WIDE_PAIRS)['pairs']:
            if p.get('same_recording'):
                continue
            k = frozenset((ql.cluster_of(self.of, p['query']), ql.cluster_of(self.of, p['found'])))
            best = self.pairs.get(k)
            if best is None or p.get('coverage', 0) > best['coverage']:
                self.pairs[k] = dict(query=p['query'], found=p['found'],
                                     coverage=p.get('coverage', 0), hits=p.get('hits'),
                                     speed=p.get('speed'))


def classify(det, e, blend, ctx):
    """(group, name link): (b), partner, (c), (d1) or (d2)."""
    group, _ = npl.group_of(det['asset'], e, blend, ctx.of, ctx.titles, ctx.documented)
    if group != 'd':
        return group, None
    played = list(ql.members_of(ctx.members, e['cluster']))
    if blend:
        played += ql.members_of(ctx.members, e['partner']['cluster'])
    link = name_link(det['asset'], played)
    return ('d1' if link else 'd2'), link


def score_chunk(paths, ctx, forbidden):
    panel_path, ladder_path, grid_path, report_path, chains_path, lines_path = paths
    import breaks as bk
    import short_plays as sp
    import window_rule as wr
    panel = ql.read_json(panel_path)
    digest = sha256(panel_path)
    lr, ir = ql.read_json(ladder_path), ql.read_json(report_path)
    sp.check_queries(lr, panel, digest, 'ladder')
    sp.check_queries(ir, panel, digest, 'invariant')
    sp.check_ladder(lr)
    sp.check_r(ir)
    lgrid = sp.by_label(bk.read_lines(grid_path), 'ladder grid')
    chains = sp.by_label(wr.chains(chains_path), 'chain')
    lined = sp.by_label(bk.read_lines(lines_path), 'break')
    renders = [q['render'] for q in lr['queries']]
    if renders != [q['render'] for q in ir['queries']]:
        sys.exit(f'{panel["name"]}: the two reports searched other renders')
    for what, rows in (('ladder grid', lgrid), ('chain', chains), ('break', lined)):
        if set(rows) != set(renders):
            sys.exit(f'{panel["name"]}: the {what} lines are not one per render')
    blend = panel['conditions'] == [BLEND]
    rows = []
    for lq, iq in zip(lr['queries'], ir['queries']):
        e = panel['excerpts'][lq['number']]
        found = []
        for d in detections(lq, iq, lgrid[lq['render']], chains[lq['render']], lined[lq['render']]):
            if ql.cluster_of(ctx.of, d['asset']) in forbidden:
                sys.exit(f'{lq["render"]}: {d["engine"]} detects {d["asset"]}, which the panel leaves out')
            group, link = classify(d, e, blend, ctx)
            if group not in GROUPS or d['level'] is None:
                continue
            found.append(dict(d, group=group, link=link))
        rows.append(dict(panel=panel['name'], render=lq['render'], condition=lq['condition'],
                         cluster=e['cluster'], asset=e['asset'], start=e['start_seconds'],
                         partner=e['partner']['asset'] if blend else None,
                         partner_cluster=e['partner']['cluster'] if blend else None,
                         found=found))
    return panel, rows


def strongest_by(rows, system, group):
    """Recording -> its strongest detection of the group under the system
    (level, detection, row)."""
    out = {}
    for r in rows:
        for d in r['found']:
            if d['group'] != group or not in_system(d, system):
                continue
            best = out.get(r['cluster'])
            if best is None or d['level'] > best[0]:
                out[r['cluster']] = (d['level'], d, r)
    return out


def tail(rows, n, system, group):
    levels = LADDER_LEVELS if engine_of(system) == 'L' else R_LEVELS
    best = strongest_by(rows, system, group)
    pairs = {}
    for r in rows:
        for d in r['found']:
            if d['group'] == group and in_system(d, system):
                k = (r['cluster'], d['asset'])
                pairs[k] = max(pairs.get(k, -10**9), d['level'])
    out = {'recordings': n, 'levels': {}}
    if system == 'R+2':
        out['complete_from_level'] = R_OBSERVABLE
    for x in levels:
        k = sum(1 for v in best.values() if v[0] >= x)
        out['levels'][str(x)] = {
            'recordings': k,
            'upper_bound_95': upper_bound(k, n),
            'recording_file_pairs': sum(1 for v in pairs.values() if v >= x),
            'query_file_pairs': len({(r['render'], d['asset']) for r in rows for d in r['found']
                                     if d['group'] == group and in_system(d, system) and d['level'] >= x}),
        }
    top = sorted(best.values(), key=lambda v: (-v[0], v[1]['asset']))[:10]
    out['strongest'] = [dict(level=v[0], hits=v[1]['hits'], windows=v[1]['windows'], grid=v[1]['grid'],
                             detected=v[1]['asset'], played=v[2]['asset'], partner=v[2]['partner'],
                             condition=v[2]['condition'], render=v[2]['render'], link=v[1]['link'])
                        for v in top]
    return out


def second_grid_effect(rows, engine, group):
    """Paired by recording: the strongest level without and with the
    second grid."""
    first = strongest_by(rows, engine, group)
    both = strongest_by(rows, engine + '+2', group)
    if engine == 'R':
        # The second grid's lines are written from 40 raw hits, so a gain
        # is counted only where the level with it is R_OBSERVABLE or more.
        both = {c: v for c, v in both.items() if v[0] >= R_OBSERVABLE}
    raised = sorted(((both[c][0] - first.get(c, (0,))[0], c, first.get(c, (None,))[0], both[c][0])
                     for c in both if both[c][0] > first.get(c, (-10**9,))[0]), reverse=True)
    return {'recordings_raised': len(raised),
            'largest': [dict(cluster=c, without=a, with_grid=b) for _, c, a, b in raised[:5]]}


def criterion(t):
    """Brief 135's registered reading of a candidate ladder level H on
    control: safe enough to test on plays when, under L and L+2, no
    recording has a (d2) detection at H or above and the strongest (d2)
    detection is at most MARGIN x H."""
    out = {}
    for h in CANDIDATES:
        checks = {}
        for s in ('L', 'L+2'):
            d2 = t[s]['d2']
            strongest = d2['strongest'][0]['level'] if d2['strongest'] else None
            at = d2['levels'][str(h)]['recordings']
            checks[s] = {'recordings_at_or_above': at, 'strongest': strongest,
                         'within_margin': strongest is None or strongest <= MARGIN * h}
        out[str(h)] = {'checks': checks,
                       'safe_enough_to_test': all(c['recordings_at_or_above'] == 0 and c['within_margin']
                                                  for c in checks.values()),
                       'register_factor_2': all(c['strongest'] is None or 2 * c['strongest'] <= h
                                                for c in checks.values())}
    for s in ('L', 'L+2'):
        d2 = t[s]['d2']
        strongest = d2['strongest'][0]['level'] if d2['strongest'] else None
        out[f'240 over the strongest, {s}'] = 240 / strongest if strongest else None
    return out


def r_margin(t):
    out = {}
    for s in ('R', 'R+2'):
        d2 = t[s]['d2']
        strongest = d2['strongest'][0]['level'] if d2['strongest'] else None
        out[s] = {'strongest': strongest,
                  'recordings_at_rule': d2['levels'][str(R_RULE[1])]['recordings'],
                  'rule_over_strongest': R_RULE[1] / strongest if strongest else None,
                  'within_margin': strongest is None or strongest <= MARGIN * R_RULE[1]}
    return out


def read_pairs(rows, ctx):
    """Every (d2) recording-file pair at or above READ_FROM under either
    grid of an engine, with each system's level and session 86's measured
    passage between the clusters, if any."""
    pairs = {}
    for r in rows:
        for d in r['found']:
            if d['group'] != 'd2':
                continue
            k = (r['cluster'], d['asset'])
            p = pairs.setdefault(k, dict(played=r['asset'], detected=d['asset'], cluster=r['cluster'],
                                         levels={}, queries=set(), partners=set()))
            if r.get('partner_cluster'):
                p['partners'].add((r['partner'], r['partner_cluster']))
            for s in SYSTEMS:
                if in_system(d, s):
                    if d['level'] > p['levels'].get(s, (-10**9,))[0]:
                        p['levels'][s] = (d['level'], d['hits'], d['windows'], r['condition'], r['render'],
                                          r['start'], d['span'])
            p['queries'].add(r['render'])
    out = []
    for (c, asset), p in pairs.items():
        if not any(p['levels'].get(s, (-10**9,))[0] >= READ_FROM[engine_of(s)] for s in SYSTEMS):
            continue
        dc = ql.cluster_of(ctx.of, asset)
        sources = [c] + sorted(pc for _, pc in p['partners'])
        out.append(dict(played=p['played'], detected=p['detected'],
                        partners=sorted(a for a, _ in p['partners']),
                        levels={s: dict(zip(('level', 'hits', 'windows', 'condition', 'render',
                                     'played_start_seconds', 'span_in_render'), v))
                                for s, v in p['levels'].items()},
                        queries=len(p['queries']),
                        measured=any('measured' in ctx.related.get(x, {}).get(dc, ()) for x in sources),
                        passage=[ctx.pairs[frozenset((x, dc))] for x in sources
                                 if frozenset((x, dc)) in ctx.pairs]))
    out.sort(key=lambda p: (-max(p['levels'].get('L+2', {}).get('level', 0) / READ_FROM['L'],
                                 p['levels'].get('R+2', {}).get('level', 0) / READ_FROM['R']),
                            p['detected']))
    return out


def cmd_score(args):
    ctx = Context(args.verdicts, args.same_titles)
    specs = [c.split(',') for c in args.chunk]
    if any(len(s) != 6 for s in specs):
        sys.exit('a chunk is PANEL,LADDER_REPORT,LADDER_GRID,R_REPORT,CHAINS,LINES')
    panels = [ql.read_json(s[0]) for s in specs]
    check_chunks(panels)
    for spec, p in zip(specs, panels):
        if p['name'].startswith('s135-panel-') and REGISTERED.get(p['name']) != sha256(spec[0]):
            sys.exit(f'{p["name"]}: not the registered panel file')
    forbidden = {ql.cluster_of(ctx.of, p) for p in panels[0]['excluded']}
    for p in panels:
        for e in p['excerpts']:
            forbidden.add(e['cluster'])
            if 'partner' in e:
                forbidden.add(e['partner']['cluster'])
    rows = []
    for s in specs:
        _, r = score_chunk(s, ctx, forbidden)
        rows += r
    out = {'chunks': [os.path.basename(s[0]) for s in specs],
           'panel_sha256': {os.path.basename(s[0]): sha256(s[0]) for s in specs},
           'verdicts': args.verdicts, 'same_titles': args.same_titles,
           'verdicts_sha256': sha256(args.verdicts), 'same_titles_sha256': sha256(args.same_titles)}
    for cond in (CONTROL, BLEND):
        here = [r for r in rows if r['condition'] == cond]
        n = len({r['cluster'] for r in here})
        t = {s: {g: tail(here, n, s, g) for g in GROUPS} for s in SYSTEMS}
        out[cond] = {'recordings': n, 'queries': len(here), 'tail': t,
                     'second_grid': {e: {g: second_grid_effect(here, e, g) for g in GROUPS}
                                     for e in ('L', 'R')}}
        if cond == CONTROL:
            out[cond]['criterion'] = criterion(t)
            out[cond]['r_margin'] = r_margin(t)
    out['read'] = read_pairs(rows, ctx)
    with open(args.out, 'w') as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
        f.write('\n')
    print_summary(out)


def print_summary(out):
    for cond in (CONTROL, BLEND):
        o = out[cond]
        print(f'{cond}: {o["recordings"]} recordings, {o["queries"]} queries')
        for s in SYSTEMS:
            for g in GROUPS:
                t = o['tail'][s][g]
                lv = ', '.join(f'{x}: {v["recordings"]}' for x, v in t['levels'].items())
                top = t['strongest'][0] if t['strongest'] else None
                best = f'{top["level"]} ({os.path.basename(top["played"])} -> {os.path.basename(top["detected"])})' \
                    if top else 'none'
                print(f'  {s} ({g}): {lv}; strongest {best}')
        if cond == CONTROL:
            print('  criterion', json.dumps(o['criterion']))
            print('  R margin', json.dumps(o['r_margin']))
    print(f'pairs to read: {len(out["read"])}')


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    sub = ap.add_subparsers(dest='command', required=True)
    d = sub.add_parser('draw')
    d.add_argument('out')
    d.add_argument('--seed', type=int, required=True)
    d.add_argument('--recordings', type=int, required=True)
    d.add_argument('--exposed', required=True)
    d.add_argument('--pilot', action='store_true', help='draw from exposed clusters only')
    s = sub.add_parser('score')
    s.add_argument('out')
    s.add_argument('--chunk', action='append', required=True,
                   help='PANEL,LADDER_REPORT,LADDER_GRID,R_REPORT,CHAINS,LINES')
    s.add_argument('--verdicts', default=npl.VERDICTS)
    s.add_argument('--same-titles', default=npl.SAME_TITLES)
    args = ap.parse_args(argv)
    if args.command == 'draw':
        cmd_draw(args)
    else:
        cmd_score(args)


if __name__ == '__main__':
    main()
