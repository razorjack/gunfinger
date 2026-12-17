#!/usr/bin/env python3
"""Session 130: how many seconds of a real mix each engine needs to name
the track (docs/brief-130.md).

`plan` cuts the three development mixes into pieces of 10, 15, 20, 30,
45, 60 and 90 s at one start every STEP seconds, the same starts for
every length, from a phase drawn per mix by the seed. `gunfinger-eval
invariant-nas pieces --plan` searches each piece as a query of its own.

`score` judges each piece against what the tracklist has playing in it:

- `one`: the piece lies inside one referenced track's core, which is its
  span less MARGIN seconds at each transition (and less the stretches
  the manifest's notes give as blends or teases, extended by MARGIN);
- `transition`: the piece reaches a transition's margin; the tracks
  playing are those whose span, extended by MARGIN, it overlaps;
- `unannotated`: no referenced track plays in it (the tracklist's ID).

A confident detection is right when its file's cluster is that of a
reference of a track playing, or a `same-title` file of one (group b);
otherwise it is `neighbour` (another track of the mix, adjacent in the
tracklist to a track playing), `mix` (another track of the mix, not
adjacent), (c) a documented relation of a track playing (a `different`
verdict, a manifest's `related:` or `unclear:` line) or (d) unresolved.
Errors are the (d) and `mix` detections; (c) is counted beside them.

The primary reading (registered before the scored runs): the share of
`one` pieces of 30 s answered right by each engine, paired by piece; the
difference R - L with a 95% interval from resampling tracks (BOOT
resamples, seed BOOT_SEED). `levels` describes the audio of pieces where
the engines disagree, and `unmixdb` bins 0705's UnmixDB plays by their
length without fades.

    mix_pieces.py plan --seed 2300 OUT
    mix_pieces.py score PLAN --r REPORT --ladder REPORT [--v1 REPORT] OUT
    mix_pieces.py levels PLAN SCORE OUT
    mix_pieces.py unmixdb TRUTH LADDER REPORT CHAINS SILENT OUT
"""

import argparse
import hashlib
import json
import math
import os
import random
import re
import subprocess
import sys
import tomllib
from array import array
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import query_ledger as ql  # noqa: E402

ROOT = ql.ROOT
SETS = ql.DEV_SETS
LENGTHS = [10, 15, 20, 30, 45, 60, 90]
STEP = 30.0
MARGIN = 30.0
PRIMARY_LENGTH = 30
# The registered plan (0720): `plan --seed 2300`,
# work/s130/plan/mix-pieces-seed-2300.json.
REGISTERED = '9db5cad9e2103aa2243acd2c5faf1d0e6906d8b1d55836c4a60dd9524f6fed06'
BOOT = 10000
BOOT_SEED = 2301
# The bars (brief 130, step 3), in points of the share of `one` pieces of
# 30 s: R is the more sensitive engine when R - L >= BAR with the
# interval's lower end above 0; the ladder when R - L <= -BAR with the
# upper end below 0; no difference when the whole interval lies within
# [-BAR, BAR]; otherwise inconclusive.
BAR = 5.0
# Each system's report must name these in its configuration or rule.
EXPECTED = {
    'R': ['quota=40/s', 'query-quota=none', 'A40 or T3-36 at quota 40'],
    'L': ['default', '240 hits in 3 windows'],
    'V1': ['quota=20/s', 'query-quota=none'],
}
# The readings of a piece: `right` (primary: a confident detection of a
# track playing), `possible` (the same at the possible level or above)
# and `top` (the strongest detection, at any level, is of a track
# playing). Both engines' confident rules need 3 windows of 10 s, so
# below 30 s the secondary readings show what the rule leaves out.
READINGS = ['right', 'possible', 'top']
SHORT = {'stakka-skynet-knowledge': 'stakka', 'razorjack-2003-03-29': 'razorjack',
         'nocny-trans-vertical-2002-08-23': 'nocny'}
# Stretches the manifests' notes give as blends or teases between two
# tracks (positions), in mix seconds; a piece reaching one, extended by
# MARGIN, is a transition between those tracks.
NOTED = {
    'razorjack-2003-03-29': [
        (647.0, 710.0, (3, 4)),    # Phantom Force blended in from 10:47, solo from 11:50
        (1043.0, 1204.0, (5, 6)),  # Kinetic teased at 17:23; Two Faced until 20:04
    ],
    'nocny-trans-vertical-2002-08-23': [
        (2280.0, 2435.0, (9, 10)),   # Blindside teased from 38:00, in full from 40:35
        (2680.0, 2813.0, (11, 12)),  # Stab 2 Def blended in from 44:40
    ],
}
VERDICTS = os.path.join(ql.REPO, 'docs/pair-verdicts.txt')
SAME_TITLES = os.path.join(ql.REPO, 'docs/same-titles.txt')
TRIAL = os.path.join(ROOT, 'work/listening-2026-12-17')


def seconds_of(text):
    parts = [float(p) for p in text.split(':')]
    total = 0.0
    for p in parts:
        total = total * 60 + p
    return total


def manifest(set_name):
    path = os.path.join(ROOT, 'corpus/sets', set_name, 'tracklist.toml')
    with open(path, 'rb') as f:
        data = tomllib.load(f)
    with open(path) as f:
        text = f.read()
    # `# related:` and `# unclear:` comment lines, by the track block they
    # stand in.
    related = {}
    for block in text.split('[[track]]')[1:]:
        m = re.search(r'^position\s*=\s*(\d+)', block, re.M)
        if not m:
            continue
        lines = re.findall(r'^#\s*(?:related|unclear):\s*(.+?)\s*$', block, re.M)
        # A trailing note in brackets, such as "(the original)", is not
        # part of the path.
        related[int(m.group(1))] = [re.sub(r'\s*\([^()]*\)$', '', x) for x in lines]
    tracks = []
    for t in data['track']:
        tracks.append({'position': t['position'], 'title': t['title'], 'artist': t.get('artist', ''),
                       'start': seconds_of(t['start']), 'reference': t.get('reference', []),
                       'related': related.get(t['position'], [])})
    tracks.sort(key=lambda t: t['start'])
    return os.path.join(ROOT, 'corpus/sets', set_name, data['audio']), tracks


def duration_of(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                          '-of', 'csv=p=0', path], capture_output=True, text=True, check=True)
    return float(out.stdout.strip())


def cmd_plan(args):
    rng = random.Random(args.seed)
    mixes = []
    for s in SETS:
        audio, _ = manifest(s)
        length = duration_of(audio)
        phase = round(rng.uniform(0.0, 10.0), 3)
        starts = []
        k = 0
        # A second spare at the end, against a decoder's shorter count.
        while phase + k * args.step + max(LENGTHS) <= length - 1.0:
            starts.append(round(phase + k * args.step, 3))
            k += 1
        if args.limit:
            starts = starts[:args.limit]
        pieces = [{'id': f'{SHORT[s]}-{n:03d}-{L:02d}', 'start': st, 'seconds': float(L)}
                  for n, st in enumerate(starts) for L in LENGTHS]
        mixes.append({'set': s, 'audio': audio, 'phase': phase, 'duration_seconds': length,
                      'pieces': pieces})
    plan = {'name': args.name or f'mix-pieces-seed-{args.seed}', 'seed': args.seed,
            'step': args.step, 'lengths': LENGTHS, 'mixes': mixes}
    with open(args.out, 'w') as f:
        json.dump(plan, f, indent=1, ensure_ascii=False)
        f.write('\n')
    print(plan['name'], {m['set']: (m['phase'], len(m['pieces']) // len(LENGTHS)) for m in mixes})


# --- truth -----------------------------------------------------------------

def spans(tracks, length, noted):
    """Per track position: (audible from, audible to, core from, core to).
    A transition at a track's start is the point of its start, or the
    noted stretch that ends or starts the pair, widened by MARGIN."""
    if tracks[0]['start'] != 0.0:
        sys.exit('the first track does not start at 0:00')
    order = [t['position'] for t in tracks]
    for a, b, pair in noted:
        if not (a < b and pair[0] in order and order.index(pair[1]) == order.index(pair[0]) + 1):
            sys.exit(f'a noted stretch names tracks that are not adjacent: {pair}')
    out = {}
    for i, t in enumerate(tracks):
        lo = t['start']
        hi = tracks[i + 1]['start'] if i + 1 < len(tracks) else length
        # The transition into this track and out of it, as stretches.
        into = (lo, lo)
        out_of = (hi, hi)
        for a, b, pair in noted:
            if pair[1] == t['position']:
                into = (min(a, lo), max(b, lo))
            if pair[0] == t['position'] and i + 1 < len(tracks):
                out_of = (min(a, hi), max(b, hi))
        aud_lo = 0.0 if i == 0 else into[0] - MARGIN
        aud_hi = length if i + 1 == len(tracks) else out_of[1] + MARGIN
        core_lo = 0.0 if i == 0 else into[1] + MARGIN
        core_hi = length if i + 1 == len(tracks) else out_of[0] - MARGIN
        out[t['position']] = (aud_lo, aud_hi, core_lo, core_hi)
    return out


def judge(start, seconds, tracks, sp):
    """(class, positions playing) of a piece."""
    end = start + seconds
    by_pos = {t['position']: t for t in tracks}
    for pos, (_, _, clo, chi) in sp.items():
        if clo <= start and end <= chi:
            return ('one' if by_pos[pos]['reference'] else 'unannotated'), [pos]
    playing = sorted(pos for pos, (alo, ahi, _, _) in sp.items() if start < ahi and alo < end)
    if not any(by_pos[p]['reference'] for p in playing):
        return 'unannotated', playing
    return 'transition', playing


# --- groups ----------------------------------------------------------------

class Groups:
    def __init__(self, verdicts=VERDICTS, same_titles=SAME_TITLES):
        self.of, _ = ql.load_clusters([os.path.join(ROOT, p) for p in ql.CLUSTER_FILES])
        self.titles = defaultdict(set)
        for label, a, b, _ in ql.verdict_lines(same_titles):
            if label == 'same-title':
                ca, cb = self.c(a), self.c(b)
                self.titles[ca].add(cb)
                self.titles[cb].add(ca)
        self.different = defaultdict(set)
        for label, a, b, _ in ql.verdict_lines(verdicts):
            if label == 'different':
                ca, cb = self.c(a), self.c(b)
                self.different[ca].add(cb)
                self.different[cb].add(ca)

    def c(self, path):
        return ql.cluster_of(self.of, path)

    def track_sets(self, tracks):
        """Per position: (reference clusters, same-title clusters, documented
        relation clusters, the manifest's relation lines as path ends: a
        line may name a file by its name or folder and name only)."""
        out = {}
        for t in tracks:
            refs = {self.c(p) for p in t['reference']}
            titles = set().union(*(self.titles.get(c, set()) for c in refs)) - refs if refs else set()
            rel = set()
            for line in t['related']:
                for p in (line, ql.NAS_PREFIX + line):
                    rel.add(self.c(p))
            for c in refs:
                rel |= self.different.get(c, set())
            ends = tuple('/' + line.lstrip('/') for line in t['related'])
            out[t['position']] = (refs, titles, rel - refs - titles, ends)
        return out


def group_of(asset, playing, positions, sets, groups):
    """The group of a confident detection of `asset` on a piece where the
    tracks `playing` play; `positions` lists the mix's positions in order."""
    c = groups.c(asset)
    for p in playing:
        if c in sets[p][0]:
            return 'a'
    for p in playing:
        if c in sets[p][1]:
            return 'b'
    adjacent = set()
    for p in playing:
        i = positions.index(p)
        adjacent |= {positions[j] for j in (i - 1, i + 1) if 0 <= j < len(positions)}
    others = [p for p, (refs, titles, _, _) in sets.items()
              if p not in playing and (c in refs or c in titles)]
    if any(p in adjacent for p in others):
        return 'neighbour'
    if others:
        return 'mix'
    for p in playing:
        if c in sets[p][2] or ('/' + asset).endswith(sets[p][3]):
            return 'c'
    return 'd'


# --- scoring ---------------------------------------------------------------

def sha256_of(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def load_report(path, plan, plan_sha, engine):
    with open(path) as f:
        report = json.load(f)
    if report['plan_sha256'] != plan_sha or report['plan'] != plan['name']:
        sys.exit(f'{path}: another plan')
    if report['engine'] != engine:
        sys.exit(f"{path}: engine {report['engine']}, expected {engine}")
    if report.get('missing'):
        sys.exit(f"{path}: {len(report['missing'])} files without a record")
    ids = [p['id'] for m in plan['mixes'] for p in m['pieces']]
    if [p['id'] for p in report['pieces']] != ids:
        sys.exit(f'{path}: the pieces differ from the plan')
    return report


def judged(plan, report, groups):
    """Per piece id: its class, tracks playing, right or not, and its
    confident detections of other files with their group."""
    out = {}
    by_id = {p['id']: p for p in report['pieces']}
    for m in plan['mixes']:
        _, tracks = manifest(m['set'])
        sp = spans(tracks, m['duration_seconds'], NOTED.get(m['set'], []))
        sets = groups.track_sets(tracks)
        positions = [t['position'] for t in tracks]
        for piece in m['pieces']:
            klass, playing = judge(piece['start'], piece['seconds'], tracks, sp)
            rec = by_id[piece['id']]
            right, others, right_tracks = False, [], set()
            possible = any(group_of(d['asset'], playing, positions, sets, groups) in ('a', 'b')
                           for d in rec['detections'] if d['confident'] or d['possible'])
            top = bool(rec['detections']) and group_of(
                max(rec['detections'], key=lambda d: d['hits'])['asset'],
                playing, positions, sets, groups) in ('a', 'b')
            seen = set()
            for d in rec['detections']:
                if not d['confident'] or d['asset'] in seen:
                    continue
                seen.add(d['asset'])
                g = group_of(d['asset'], playing, positions, sets, groups)
                if g in ('a', 'b'):
                    right = True
                    right_tracks |= {p for p in playing
                                     if groups.c(d['asset']) in sets[p][0] | sets[p][1]}
                else:
                    others.append({'asset': d['asset'], 'group': g, 'hits': d['hits']})
            out[piece['id']] = {'set': m['set'], 'start': piece['start'], 'seconds': int(piece['seconds']),
                                'class': klass, 'playing': playing, 'right': right,
                                'possible': possible, 'top': top,
                                'right_tracks': sorted(right_tracks), 'others': others,
                                'sha': rec['samples_sha256']}
    return out


def boot_diff(rows, a, b, seed=BOOT_SEED, n=BOOT):
    """R - L in points over `rows` (piece dicts with `track`, and the two
    systems' booleans), with a 95% interval from resampling tracks."""
    by_track = defaultdict(list)
    for r in rows:
        by_track[r['track']].append((r[a], r[b]))
    tracks = sorted(by_track)
    if not tracks:
        return None

    def diff(sample):
        pairs = [x for t in sample for x in by_track[t]]
        return 100.0 * sum(x - y for x, y in pairs) / len(pairs)
    point = diff(tracks)
    rng = random.Random(seed)
    stats = sorted(diff([rng.choice(tracks) for _ in tracks]) for _ in range(n))
    # The 2.5th and 97.5th percentiles, the same count of resamples cut
    # from each end.
    cut = int(0.025 * n)
    low, high = stats[cut], stats[n - 1 - cut]
    return {'difference': round(point, 2), 'low': round(low, 2), 'high': round(high, 2),
            'tracks': len(tracks), 'pieces': len(rows), 'verdict': verdict(point, low, high)}


def verdict(point, low, high):
    """The registered reading of a difference (this system less the
    ladder), at full precision."""
    if point >= BAR and low > 0:
        return 'this system more sensitive'
    if point <= -BAR and high < 0:
        return 'the ladder more sensitive'
    if low >= -BAR and high <= BAR:
        return 'no difference'
    return 'inconclusive'


def crossing(curve, level):
    """Seconds at which a share curve (length -> share) first reaches
    `level`, by linear interpolation between lengths."""
    if not curve:
        return 'no pieces'
    prev = None
    for L in LENGTHS:
        s = curve.get(L)
        if s is None:
            continue
        if s >= level:
            if prev is None:
                return f'<={L}'
            pl, ps = prev
            return round(pl + (L - pl) * (level - ps) / (s - ps), 1)
        prev = (L, s)
    return f'>{LENGTHS[-1]}'


def key_track(set_name, pos):
    return f'{SHORT[set_name]}:{pos}'


def summarise(systems, plan):
    """The tables of the score from the judged pieces of each system."""
    names = list(systems)
    first = systems[names[0]]
    for n in names[1:]:
        for pid, row in systems[n].items():
            if row['sha'] != first[pid]['sha']:
                sys.exit(f'piece {pid}: different samples for {names[0]} and {n}')
    classes = Counter((r['class'], r['seconds']) for r in first.values())
    plan_seconds = {m['set']: m['duration_seconds'] for m in plan['mixes']}
    # The share of each mix that no piece of 30 s can be judged in as one
    # track: time outside every referenced track's core.
    unjudged = {}
    for m in plan['mixes']:
        _, tracks = manifest(m['set'])
        sp = spans(tracks, m['duration_seconds'], NOTED.get(m['set'], []))
        refd = {t['position'] for t in tracks if t['reference']}
        core = sum(max(0.0, chi - clo) for p, (_, _, clo, chi) in sp.items() if p in refd)
        unjudged[m['set']] = round(1 - core / m['duration_seconds'], 3)
    # Matched starts: the starts whose 90 s piece is `one`, so that every
    # shorter piece there is `one` too and each length has the same starts.
    matched_ids = set()
    for pid, r in first.items():
        if r['seconds'] == LENGTHS[-1] and r['class'] == 'one':
            stem = pid.rsplit('-', 1)[0]
            matched_ids |= {f'{stem}-{L:02d}' for L in LENGTHS}
    curves = {}
    for n in names:
        rows = systems[n]
        c = {}
        for scope in ['all'] + SETS:
            for name, matched, reading in [('every start', False, 'right'), ('matched starts', True, 'right')] + [
                    (f'matched starts, {x}', True, x) for x in READINGS[1:]]:
                share, counts = {}, {}
                for L in LENGTHS:
                    sel = [r for pid, r in rows.items() if r['class'] == 'one' and r['seconds'] == L
                           and (scope == 'all' or r['set'] == scope)
                           and (not matched or pid in matched_ids)]
                    if sel:
                        right = sum(r[reading] for r in sel)
                        share[L] = round(right / len(sel), 4)
                        counts[L] = [right, len(sel)]
                c.setdefault(scope, {})[name] = {'share': share, 'right of pieces': counts,
                                                 'half': crossing(share, 0.5),
                                                 'ninety': crossing(share, 0.9)}
        trans = {}
        for L in LENGTHS:
            sel = [r for r in rows.values() if r['class'] == 'transition' and r['seconds'] == L]
            trans[L] = {'pieces': len(sel), 'right': sum(r['right'] for r in sel),
                        'both tracks': sum(len(r['right_tracks']) >= 2 for r in sel)}
        c['transition'] = trans
        curves[n] = c
    # Per track: the shortest length at which a `one` piece of it is
    # right, and at which half or more of its `one` pieces are.
    per_track = defaultdict(dict)
    for n in names:
        by = defaultdict(lambda: defaultdict(list))
        for m in plan['mixes']:
            for t in manifest(m['set'])[1]:
                if t['reference']:
                    by[key_track(m['set'], t['position'])]
        for r in systems[n].values():
            if r['class'] == 'one':
                by[key_track(r['set'], r['playing'][0])][r['seconds']].append(r['right'])
        for t, lengths in by.items():
            any_ = next((L for L in LENGTHS if any(lengths.get(L, []))), None)
            half = next((L for L in LENGTHS if lengths.get(L) and
                         sum(lengths[L]) * 2 >= len(lengths[L])), None)
            per_track[t][n] = {'shortest any': any_, 'shortest half': half,
                               'pieces': {L: len(v) for L, v in sorted(lengths.items())}}
    out = {'classes': {f'{k} {L}': v for (k, L), v in sorted(classes.items())},
           'unjudged share of each mix': unjudged, 'plan seconds': plan_seconds,
           'curves': curves, 'per track': dict(sorted(per_track.items()))}
    # Paired comparisons of each system with the ladder, by length.
    paired = {}
    if 'L' in names:
        for n in names:
            if n == 'L':
                continue
            by_len = {}
            for L in LENGTHS:
                rows = []
                for pid, r in systems[n].items():
                    lr = systems['L'][pid]
                    if r['class'] == 'one' and r['seconds'] == L:
                        rows.append({'track': key_track(r['set'], r['playing'][0]),
                                     'x': r['right'], 'L': lr['right'], 'id': pid})
                b = boot_diff(rows, 'x', 'L') or {'verdict': 'no pieces'}
                by_len[L] = {**b, 'this system': n,
                             'only this': sorted(r['id'] for r in rows if r['x'] and not r['L']),
                             'only the ladder': sorted(r['id'] for r in rows if r['L'] and not r['x'])}
            paired[n] = by_len
    out['paired with the ladder'] = paired
    if 'R' in paired:
        p = paired['R'][PRIMARY_LENGTH]
        per_mix = {}
        for s in SETS:
            rows = [{'track': key_track(r['set'], r['playing'][0]), 'R': r['right'],
                     'L': systems['L'][pid]['right']}
                    for pid, r in systems['R'].items()
                    if r['class'] == 'one' and r['seconds'] == PRIMARY_LENGTH and r['set'] == s]
            per_mix[s] = {'pieces': len(rows), 'R': sum(r['R'] for r in rows),
                          'L': sum(r['L'] for r in rows)}
        out['primary'] = {'length': PRIMARY_LENGTH, 'bar points': BAR, **p, 'by mix': per_mix}
    # Errors: confident files of groups (c), (d) and `mix`, per hour of
    # pieces, by system and length; every such file named.
    errors = {}
    for n in names:
        by_len = {}
        for L in LENGTHS:
            sel = [r for r in systems[n].values() if r['seconds'] == L]
            hours = sum(r['seconds'] for r in sel) / 3600.0
            counts = Counter(o['group'] for r in sel for o in r['others'] if r['class'] != 'unannotated')
            wrong = counts['d'] + counts['mix']
            by_len[L] = {'hours': round(hours, 3), 'counts': dict(counts),
                         'on unannotated pieces': sum(len(r['others']) for r in sel
                                                      if r['class'] == 'unannotated'),
                         'wrong per hour': round(wrong / hours, 2) if hours else None,
                         'c per hour': round(counts['c'] / hours, 2) if hours else None}
        named = defaultdict(list)
        for pid, r in sorted(systems[n].items()):
            for o in r['others']:
                if o['group'] in ('c', 'd', 'mix'):
                    named[o['asset']].append({'piece': pid, 'group': o['group'], 'hits': o['hits'],
                                              'class': r['class'], 'playing': r['playing']})
        neighbours = sum(1 for r in systems[n].values() for o in r['others'] if o['group'] == 'neighbour')
        errors[n] = {'by length': by_len, 'files': dict(sorted(named.items())),
                     'neighbour detections': neighbours}
    out['errors'] = errors
    return out


def cmd_score(args):
    with open(args.plan) as f:
        plan = json.load(f)
    plan_sha = sha256_of(args.plan)
    if not args.pilot and plan_sha != args.registered:
        sys.exit(f'the plan is not the registered one: {plan_sha}')
    reports = {'R': (args.r, 'invariant'), 'L': (args.ladder, 'ladder')}
    if args.v1:
        reports['V1'] = (args.v1, 'invariant')
    readings = {'present files': (VERDICTS, SAME_TITLES),
                'proposed lines (secondary)': (os.path.join(TRIAL, 'trial-pair-verdicts.txt'),
                                               os.path.join(TRIAL, 'trial-same-titles.txt'))}
    out = {'plan': args.plan, 'plan_sha256': plan_sha,
           'reports': {n: p for n, (p, _) in reports.items()},
           'inputs sha256': {os.path.relpath(p, ROOT) if p.startswith(ROOT) else p: sha256_of(p)
                             for v, s in readings.values() for p in (v, s)}}
    loaded = {n: load_report(p, plan, plan_sha, e) for n, (p, e) in reports.items()}
    for n, rep in loaded.items():
        want = EXPECTED[n]
        if not all(w in rep['configuration'] + ' | ' + rep['rule'] for w in want):
            sys.exit(f"{n}: configuration {rep['configuration']!r}, rule {rep['rule']!r}; expected {want}")
    if 'V1' in loaded and loaded['V1']['indexed_assets'] != loaded['R']['indexed_assets']:
        sys.exit('R and version 1 searched indexes of different sizes')
    for n, rep in loaded.items():
        out.setdefault('configuration', {})[n] = {'configuration': rep['configuration'], 'rule': rep['rule'],
                                                 'indexed_assets': rep['indexed_assets']}
    for reading, (v, s) in readings.items():
        groups = Groups(v, s)
        systems = {n: judged(plan, rep, groups) for n, rep in loaded.items()}
        out[reading] = summarise(systems, plan)
        if reading == 'present files':
            out['pieces'] = {pid: {n: {k: systems[n][pid][k] for k in ('right', 'possible', 'top', 'others')}
                                   for n in systems} | {k: systems['L'][pid][k]
                                                        for k in ('set', 'start', 'seconds', 'class', 'playing')}
                             for pid in systems['L']}
    with open(args.out, 'w') as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
        f.write('\n')
    print_summary(out)


def print_summary(out):
    s = out['present files']
    print('classes', s['classes'])
    print('unjudged share', s['unjudged share of each mix'])
    for n, c in s['curves'].items():
        for curve in c['all']:
            print(n, curve, 'all', c['all'][curve])
            for m in SETS:
                x = c[m][curve]
                print('  ', m, x['half'], x['ninety'], x['right of pieces'])
    if 'primary' in s:
        p = s['primary']
        print('primary', {k: p.get(k) for k in ('difference', 'low', 'high', 'tracks', 'pieces', 'verdict', 'by mix')})
    for n, by_len in s['paired with the ladder'].items():
        for L, b in by_len.items():
            print('  ', n, L, {k: b.get(k) for k in ('difference', 'low', 'high', 'verdict')},
                  len(b['only this']), len(b['only the ladder']))
    for n, e in s['errors'].items():
        print('errors', n, {L: (v['counts'], v['wrong per hour']) for L, v in e['by length'].items()})
        for f, xs in e['files'].items():
            print('    ', f, len(xs), sorted({x['group'] for x in xs}))
    sec = out['proposed lines (secondary)']
    if 'primary' in sec:
        print('secondary primary', {k: sec['primary'].get(k) for k in ('difference', 'low', 'high', 'verdict')})


# --- levels ----------------------------------------------------------------

def decoded(path, rate=8000):
    out = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-map', '0:a:0', '-ac', '1', '-ar', str(rate),
                          '-f', 'f32le', '-'], capture_output=True, check=True)
    a = array('f')
    a.frombytes(out.stdout)
    return a


def per_second(a, rate=8000, start=0, count=None):
    """Per second of audio from sample `start`: RMS in dBFS, and the RMS
    of the first difference less the RMS (dB), a coarse measure of the
    share of high frequencies."""
    rows = []
    count = (len(a) - start) // rate if count is None else count
    for k in range(count):
        seg = a[start + k * rate:start + (k + 1) * rate]
        if len(seg) < rate:
            break
        e = sum(x * x for x in seg) / rate
        d = sum((seg[i] - seg[i - 1]) ** 2 for i in range(1, rate)) / (rate - 1)
        rms = 10 * math.log10(e) if e > 0 else -120.0
        bright = 10 * math.log10(d / e) if e > 0 and d > 0 else 0.0
        rows.append((rms, bright))
    return rows


def median(xs):
    xs = sorted(xs)
    n = len(xs)
    return xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2


def cmd_levels(args):
    """For each `one` piece where R and the ladder disagree, and for a
    control of agreeing pieces of the same length: the piece's level and
    brightness against its mix's medians, the quietest second's level,
    and the tracks playing. Descriptive only."""
    with open(args.plan) as f:
        plan = json.load(f)
    with open(args.score) as f:
        score = json.load(f)
    if score['plan_sha256'] != sha256_of(args.plan):
        sys.exit('the score is of another plan')
    pieces = score['pieces']
    out = {'pieces': {}, 'mixes': {}}
    for m in plan['mixes']:
        audio = decoded(m['audio'])
        rows = per_second(audio)
        med_rms = median([r[0] for r in rows])
        med_bright = median([r[1] for r in rows])
        out['mixes'][m['set']] = {'median dBFS': round(med_rms, 2), 'median brightness': round(med_bright, 2)}
        for p in m['pieces']:
            pr = pieces[p['id']]
            if pr['class'] != 'one':
                continue
            # The piece's samples as the harness cuts them (`pieces.rs`).
            seg = per_second(audio, start=round(p['start'] * 8000), count=int(p['seconds']))
            if not seg:
                continue
            kind = ('only R' if pr['R']['right'] and not pr['L']['right'] else
                    'only the ladder' if pr['L']['right'] and not pr['R']['right'] else
                    'both' if pr['R']['right'] else 'neither')
            out['pieces'][p['id']] = {
                'kind': kind, 'seconds': int(p['seconds']), 'playing': pr['playing'],
                'level vs mix dB': round(median([r[0] for r in seg]) - med_rms, 2),
                'quietest second vs mix dB': round(min(r[0] for r in seg) - med_rms, 2),
                'brightness vs mix dB': round(median([r[1] for r in seg]) - med_bright, 2)}
    summary = defaultdict(lambda: defaultdict(list))
    for v in out['pieces'].values():
        for k in ('level vs mix dB', 'quietest second vs mix dB', 'brightness vs mix dB'):
            summary[(v['seconds'], v['kind'])][k].append(v[k])
    out['summary'] = {f'{L} {kind}': {'pieces': len(d['level vs mix dB']),
                                      **{k: round(median(xs), 2) for k, xs in d.items()}}
                      for (L, kind), d in sorted(summary.items())}
    with open(args.out, 'w') as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
        f.write('\n')
    for k, v in out['summary'].items():
        print(k, v)


# --- UnmixDB (step 7) ------------------------------------------------------

KEPT_SETS = ('123', '230', '275')
AUDIBLE_BINS = [(0, 15), (15, 20), (20, 22), (22, 24), (24, 26), (26, 28), (28, 30), (30, 35), (35, 1000)]


def cmd_unmixdb(args):
    """0705's plays of UnmixDB's open half, found or not by each engine,
    binned by the play's length less its fades (the labels' fade-in and
    fade-out). R is read from the chains as A40 or T3-36, as 0705 read
    it; the ladder from its report's confident level."""
    import composed as cp
    import rule_candidates as rc
    import unmixdb_tables as ut
    import window_rule as wr
    truth = ut.load_truth(args.truth)
    if any(f['set'] in KEPT_SETS for f in truth.values()):
        sys.exit('the truth names a mix of the kept half')
    with open(args.truth) as f:
        fades = {}
        for given in json.load(f)['mixes']:
            for i, p in enumerate(given['mix']['plays'], 1):
                fades[(given['mix']['name'], i)] = (p['end_seconds'] - p['start_seconds']
                                                    - p['fade_in_seconds'] - p['fade_out_seconds'])
    with open(args.ladder) as f:
        lreport = json.load(f)
    levels = {(m['mix']['name'], i): s['level']
              for m in lreport['mixes'] for i, s in enumerate(m['score']['plays'], 1)}
    with open(args.report) as f:
        report = json.load(f)
    made = report.get('invariant')
    if report.get('ladder') != 'invariant' or not made or made.get('quota') != 40:
        sys.exit(f'not a report of quota 40: {made}')
    for m in lreport['mixes']:
        for i, scored in enumerate(m['score']['plays'], 1):
            if scored['truth']['asset'] != truth[(m['mix']['name'], i)]['asset']:
                sys.exit(f"{m['mix']['name']}: play {i} is of another file in the ladder's report")
    found = {}
    for q in wr.mix_queries(report, wr.chains(args.chains), rc.Clusters([]), pairs=[]):
        if q['position'] is not None:
            found[(q['mix'], q['position'])] = any(cp.confident('A40T36', d['lines'], 40) for d in q['dets'])
    with open(args.silent) as f:
        silent = {tuple(x) for x in json.load(f)}
    if set(levels) != set(truth) or set(found) != set(truth):
        sys.exit("the reports do not hold exactly the truth's plays")
    # Length without fades goes with speed (a slower play lasts longer), so
    # the bins are also given for plays at native speed (within 0.5%).
    bins = defaultdict(Counter)
    native = defaultdict(Counter)
    total = Counter()
    for key, facts in truth.items():
        mix, position = key
        if not facts['whole'] or (mix, position - 1) in silent:
            continue
        a = fades[key]
        b = next(f'{lo}-{hi}' if hi < 1000 else f'{lo}+' for lo, hi in AUDIBLE_BINS if lo <= a < hi)
        lad, r = levels[key] == 'confident', found[key]
        counters = [bins[b], total] + ([native[b]] if abs(facts['speed'] - 1) <= 0.005 else [])
        for c in counters:
            c['plays'] += 1
            c['ladder'] += lad
            c['R'] += r
            c['only R'] += r and not lad
            c['only the ladder'] += lad and not r
    out = {'truth': args.truth, 'ladder': args.ladder, 'report': args.report, 'chains': args.chains,
           'audible plays': dict(total),
           'by seconds without fades': {k: dict(bins[k]) for k in
                                        [f'{lo}-{hi}' if hi < 1000 else f'{lo}+' for lo, hi in AUDIBLE_BINS]
                                        if k in bins},
           'native speed, by seconds without fades': {k: dict(native[k]) for k in
                                                      [f'{lo}-{hi}' if hi < 1000 else f'{lo}+'
                                                       for lo, hi in AUDIBLE_BINS] if k in native}}
    with open(args.out, 'w') as f:
        json.dump(out, f, indent=1)
        f.write('\n')
    print(out['audible plays'])
    for table in ('by seconds without fades', 'native speed, by seconds without fades'):
        print(table)
        for k, v in out[table].items():
            print('  ', k, v)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('plan')
    p.add_argument('--seed', type=int, required=True)
    p.add_argument('--step', type=float, default=STEP)
    p.add_argument('--limit', type=int, help='at most this many starts per mix (a pilot)')
    p.add_argument('--name')
    p.add_argument('out')
    p = sub.add_parser('score')
    p.add_argument('plan')
    p.add_argument('--r', required=True)
    p.add_argument('--ladder', required=True)
    p.add_argument('--v1')
    p.add_argument('--registered', default=REGISTERED, help="the registered plan's SHA-256")
    p.add_argument('--pilot', action='store_true')
    p.add_argument('out')
    p = sub.add_parser('levels')
    p.add_argument('plan')
    p.add_argument('score')
    p.add_argument('out')
    p = sub.add_parser('unmixdb')
    for name in ('truth', 'ladder', 'report', 'chains', 'silent', 'out'):
        p.add_argument(name)
    args = ap.parse_args(argv)
    {'plan': cmd_plan, 'score': cmd_score, 'levels': cmd_levels, 'unmixdb': cmd_unmixdb}[args.cmd](args)


if __name__ == '__main__':
    main()
