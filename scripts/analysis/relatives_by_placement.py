#!/usr/bin/env python3
"""Session 153: wrong versions by the placement of the windows, on new
recordings with an indexed relative, registered (docs/brief-153.md;
experiments 0940-0949).

    relatives_by_placement.py draw --seed S --recordings N --exposed LEDGER [--pilot] [--chunk C] OUTDIR
    relatives_by_placement.py cutoff RUN_LOG K_FILE
    relatives_by_placement.py ledger-extension OUT PANEL...
    relatives_by_placement.py product-check OUT --evidence PANEL,REPORT,EVIDENCE --product REPORT [--registered]
    relatives_by_placement.py score OUT (--present PANEL,REPORT,EVIDENCE)... (--absent PANEL,REPORT,EVIDENCE)... [--registered]

`draw` takes N clusters that the ledger does not list (with `--pilot`,
clusters it lists as a NAS panel's only), each with at least one indexed
file of another cluster related by name (`name_relatives`: the same
artist key and the same title key by `stranger_tail`'s name rule), none of
them a relative of another drawn one. The frozen snapshot relates no
cluster new to the ledger (brief 153, D2). From each, one passage start
drawn uniformly over [0, duration - TAIL_ROOM], played at `SPEED` for each
of `LENGTHS` seconds (`amid<n>s-cut`), between passages of a surrounding
recording: one cluster per played recording, new to the ledger, with no
name relative indexed, left out of the index on both arms. The harness
places the play at 5 s plus an offset drawn uniformly over 0-10 s on a
1 ms grid (`brief_offset`, seeded per excerpt), so the play's start falls
continuously against the 10 s window grid. Two panel files from the same
excerpts: `present` (the played recording indexed) and `absent` (it left
out with its whole cluster); the renders of the two are byte-identical.

`score` replays every rule from one search's evidence
(`window_rules.file_strengths`, settled as `fresh_strangers.settle`) and
classes each file named on a play: (a) the played cluster, (b) same title
(ADR 0022, credited right), (c) a documented relation, (r) a name relative
fixed by the draw, split into `version` (the two names carry different
version words) and `same-name` (the same version words: possibly the same
audio in another cluster, counted apart and never as a wrong version),
(d1) and (d2) as `stranger_tail.classify`. A wrong version is a file of
(c) or (r, version) named while the played recording is not. Counts per
rule and arm, as plays and recordings, with 95% intervals from resampling
recordings (`BOOT` draws, seed `BOOT_SEED`); the registered readings are
`READINGS`, tested only when `bite` reaches `TESTED`.
Standard library only.
"""

import argparse
import hashlib
import json
import os
import random
import re
import sys
from collections import Counter, defaultdict

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nas_panel as npl  # noqa: E402
import query_ledger as ql  # noqa: E402
import stranger_tail as st  # noqa: E402
import fresh_strangers as fs  # noqa: E402

PREFIX = 's153'
SPEED = -3.0
LENGTHS = (10, 15, 20)
CONDITIONS = [f'amid{n}s-cut' for n in LENGTHS]
TAIL_ROOM = 22.0  # a 20 s play at -3% reads 19.4 s of the source
MIN_LENGTH = 60.0
# The six rules of 0920, registered; beside them, not registered, the
# matched thresholds of 0794 for the shifted and two-window decisions.
BESIDE = {'shifted-198': (('L2r', 198),), 'two-windows-187': (('W2', 187),)}
RULES = dict(fs.RULES, **BESIDE)
BASE = fs.BASE
BITE_HITS = 60
TESTED = 5
BOOT = 10000
BOOT_SEED = 1531
KEYS = ('L', 'L+S', 'L2r', 'W2', 'V3')
WRONG = ('c', 'r-version')
FLAG_KEYS = ('played', 'wrong', 'beside', 'relative', 'same_name', 'title', 'd1', 'd2')
RELATIVE = ('c', 'r-version', 'r-same-name')
NOISE = {'drum', 'and', 'bass', 'n', 'dnb', 'drumnbass', 'hd', 'hq', 'official', 'audio', 'video',
         'full', 'free', 'download', 'music', 'records', 'recordings', 'the', 'a', 'of', 'mp3'}
GENERIC = {'remix', 'rmx', 'mix', 'version', 'original', 'edit', 'extended', 'radio', 'club',
           'dub', 'remaster', 'remastered', 'rework', 'refix', 'bootleg', 'vocal', 'instrumental',
           'mixed', 'by', 'feat', 'ft', 're', 'track', 'side', 'part', 'pt', 'cut', 'take'}
# The registered readings: (name, arm, rule, relation, rule); each compares
# the plays newly wrong over today's rule (`added`).
READINGS = (
    ('1: shifted adds no more wrong versions over today than the second grid',
     'present', 'shifted-240', '<=', 'second-grid'),
    ('2: two windows add more wrong versions over today than the second grid',
     'present', 'two-windows-240', '>', 'second-grid'),
    ('3a: shifted adds no more relatives named (left out) over today than the second grid',
     'absent', 'shifted-240', '<=', 'second-grid'),
    ('3b: two windows add more relatives named (left out) over today than the second grid',
     'absent', 'two-windows-240', '>', 'second-grid'),
)
# The registered panel files (filled in after the draw, before any search).
REGISTERED = {
    's153-panel-seed-1532-c1-absent': 'e9fde6dfcb32633c9a714ea90f088a79fc519100e48faa1530e7c8c813768c01',
    's153-panel-seed-1532-c1-present': 'f3bb9426e155028ee72ee761e9ebac0be42949dfa94c37ec352d527396e721c2',
    's153-panel-seed-1532-c2-absent': 'f007363431b966c53d681f76a0f4a52c6d22b572ced848e845fbf42e647da887',
    's153-panel-seed-1532-c2-present': '15ad3483ab3d3bc6875670ad5c3c4d0ec38bbd631ff72c573e2324e11eb5b188',
    's153-panel-seed-1532-c3-absent': 'ca6bced119537f81ede6a776c647380a9c83e3409377b0bda737c4af860dee7d',
    's153-panel-seed-1532-c3-present': 'e9e5c9c923b00b7b7e04c40d66e7947e68eda9315bb1690fa57de2dbaeeeca5b',
    's153-panel-seed-1532-c4-absent': '15fab2c1484dd3afdf35151c651e16bd2ecc35ca216bfe237d2d9b8c0310b0f3',
    's153-panel-seed-1532-c4-present': '222130b97063390529b66157734ddaab22af27458aa8d48d29ace5d9371c23f9',
    's153-panel-seed-1532-c5-absent': 'e38ba78868cba370486fba86f6e55f8e43ec737b0f108939da82ff6fa0aca71b',
    's153-panel-seed-1532-c5-present': 'bcb8921aab6b2c44cd5fabe33c6ea648e40243ed6bab52a9ecba3d8534bf0415',
    's153-panel-seed-1532-c6-absent': 'a0d55532e04d17f6914ccc58ae362c2009f2c2858cfaaa72622cce7c41422b65',
    's153-panel-seed-1532-c6-present': 'cbde853598ba4f617a1c88d1d78c026e28cfb87ff5b917e617d35fbf412491b6',
    's153-panel-seed-1532-c7-absent': 'a01875cf74ddbfc08607fd77951bd2a13bb4a6fe9dafd225bd6186897237f249',
    's153-panel-seed-1532-c7-present': 'e145334ee52bb9964702c45f64076f1f95aae7cef3474e0fd57ac21fffff2c21',
}


def named(rule, v):
    return min(h - v[k] for k, h in RULES[rule]) <= 0


def sha256(path):
    with open(path, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()


def dump(path, out):
    with open(path, 'w') as f:
        json.dump(out, f, indent=1, sort_keys=True, default=str)
        f.write('\n')


# --- names ----------------------------------------------------------------------

def version_words(path):
    """The words that name a version: those inside brackets and the
    trailing version words of the title, without format noise and
    numbers that are only a track or catalogue position."""
    stem = st.plain(os.path.splitext(os.path.basename(path))[0]).lower()
    inside = ' '.join(re.findall(r'[\(\[\{]([^\)\]\}]*)[\)\]\}]', stem))
    words = {w for w in re.split(r'[^a-z0-9]+', inside) if w and w not in NOISE}
    _, title = st.artist_title(path)
    tail = [w for w in re.split(r'[^a-z0-9]+', st.BRACKETS.sub(' ', title).lower()) if w]
    while tail and tail[-1] in st.VERSION_WORDS:
        words.add(tail.pop())
    return frozenset(words)


def specific_words(path):
    """The version words without the generic ones (remix, mix, version,
    original, ...): `(Remix - Switch)` and `(Switch)` carry the same, so
    a label word alone never makes two names another version."""
    return version_words(path) - GENERIC


def name_keys(path):
    t = st.title_key(path)
    return set() if t is None else {(a, t) for a in st.artists(path)}


def name_relatives(cid, members, by_key, of):
    """Related clusters of `cid` by name -> 'version' or 'same-name'
    ('same-name' when any member pair carries the same version words)."""
    out = {}
    for p in members(cid):
        for k in name_keys(p):
            for q in by_key.get(k, ()):
                c = ql.cluster_of(of, q)
                if c == cid:
                    continue
                kind = 'same-name' if specific_words(p) == specific_words(q) else 'version'
                if out.get(c) != 'same-name':
                    out[c] = kind
    return out


# --- draw -----------------------------------------------------------------------

def cmd_draw(args):
    lengths, of, members, exposed, _ = npl.load_inputs(args.exposed)
    files, folders = npl.ineligible_paths(ql.read_json(npl.CANDIDATES_0065))
    indexed = set(lengths)
    by_key = defaultdict(list)
    for p in sorted(indexed):
        for k in name_keys(p):
            by_key[k].append(p)
    by_cluster = {}
    for p in sorted(lengths):
        if npl.eligible(p, lengths[p], files, folders, MIN_LENGTH):
            by_cluster.setdefault(ql.cluster_of(of, p), []).append(p)

    def mem(c):
        return ql.members_of(members, c)

    def fresh(c):
        kinds = exposed.get(c)
        if args.pilot:
            return kinds == {'nas panel'}
        return kinds is None

    def removable(c):
        return all(m.startswith(npl.PREFIX) for m in mem(c))

    pool = sorted(c for c in by_cluster if fresh(c) and removable(c))
    rel = {c: name_relatives(c, mem, by_key, of) for c in pool}
    candidates = [c for c in pool if rel[c]]
    rng = random.Random(args.seed)
    rng.shuffle(candidates)
    drawn, touched = [], set()
    for c in candidates:
        if len(drawn) == args.recordings:
            break
        if c in touched or any(r in drawn for r in rel[c]) or set(rel[c]) & set(drawn):
            continue
        drawn.append(c)
        touched.update(rel[c])
        touched.add(c)
    if len(drawn) < args.recordings:
        sys.exit(f'only {len(drawn)} clusters with a name relative')
    plain_pool = [c for c in pool if not rel[c] and c not in touched]
    rng.shuffle(plain_pool)
    surroundings = plain_pool[:len(drawn)]
    excerpts = []
    for i, (c, s) in enumerate(zip(drawn, surroundings)):
        asset = rng.choice(by_cluster[c])
        start = round(rng.random() * (lengths[asset] - TAIL_ROOM), 3)
        sasset = rng.choice(by_cluster[s])
        excerpts.append({
            'number': i, 'arm': 'present', 'cluster': c, 'cluster_members': mem(c),
            'asset': asset, 'duration_seconds': lengths[asset], 'start_seconds': start,
            'relatives': dict(sorted(rel[c].items())),
            'partner': {'asset': sasset, 'start_seconds': npl.start_of(lengths[sasset], rng),
                        'cluster': s, 'arm': 'absent', 'cluster_members': mem(s)},
        })
    left = sorted({m for s in surroundings for m in mem(s) if m in indexed})
    played = sorted({m for c in drawn for m in mem(c) if m in indexed})
    kept = {m for e in excerpts for r in e['relatives'] for m in mem(r)}
    if kept & (set(left) | set(played)):
        sys.exit('a relative would be left out')
    kind = 'pilot' if args.pilot else 'panel'
    counts = Counter(k for e in excerpts for k in e['relatives'].values())
    os.makedirs(args.outdir, exist_ok=True)
    size = args.chunk or len(excerpts)
    for c in range(0, len(excerpts), size):
        chunk = c // size + 1
        part = [dict(e, number=i) for i, e in enumerate(excerpts[c:c + size])]
        for arm, excluded in (('present', left), ('absent', sorted(set(left) | set(played)))):
            name = f'{PREFIX}-{kind}-seed-{args.seed}-c{chunk}-{arm}'
            # Each chunk's own seed, so that the harness's play offsets
            # (seeded by panel seed and excerpt number) differ between chunks.
            panel = {'name': name, 'seed': args.seed * 100 + chunk,
                     'drawn_by': 'scripts/analysis/relatives_by_placement.py draw',
                     'conditions': CONDITIONS, 'speeds_percent': [SPEED], 'excluded': excluded,
                     'excerpts': [dict(e, arm=arm) for e in part],
                     'exposed_from': os.path.relpath(os.path.abspath(args.exposed), ql.ROOT),
                     'candidates': len(candidates), 'relatives_by_kind': dict(counts)}
            path = os.path.join(args.outdir, f'{name}.json')
            dump(path, panel)
            print(f'{name}: {len(part)} of {len(excerpts)} recordings ({len(candidates)} candidates), '
                  f'{len(excluded)} files left out, relatives {dict(counts)}; {sha256(path)}')
    with open(os.path.join(args.outdir, f'{PREFIX}-{kind}-seed-{args.seed}-surroundings.txt'), 'w') as f:
        f.write(''.join(f'{s}\n' for s in surroundings))


# --- score ----------------------------------------------------------------------

def group_of(asset, e, ctx):
    c = ql.cluster_of(ctx.of, asset)
    played = e['cluster']
    if c == played:
        return 'a'
    if c in ctx.titles.get(played, ()):
        return 'b'
    if c in ctx.documented.get(played, ()):
        return 'c'
    kind = e['relatives'].get(c)
    if kind:
        return f'r-{kind}'
    link = st.name_link(asset, ql.members_of(ctx.members, played))
    return 'd1' if link else 'd2'


def play_rows(panel, report, evidence, ctx, forbidden):
    import window_rules as wr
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
        fs.settle(strengths, r['first'])
        hits = defaultdict(int)
        clamped = defaultdict(int)
        for d in r['first'] + r['second']:
            hits[d['asset']] = max(hits[d['asset']], d['hits'])
            if d.get('clamped'):
                clamped[d['asset']] = max(clamped[d['asset']], d['hits'])
        files = {}
        for a, v in strengths.items():
            if ql.cluster_of(ctx.of, a) in forbidden:
                sys.exit(f'{q["render"]}: {a} is left out of the index')
            files[a] = dict({k: v[k] for k in KEYS}, group=group_of(a, e, ctx), hits=hits[a],
                            clamped_hits=clamped.get(a, 0))
        rows.append(dict(label=f'{panel["name"]}#{q["number"]}#{q["condition"]}', condition=q['condition'],
                         cluster=e['cluster'], number=q['number'], files=files))
    return rows


def play_flags(row, rule):
    """What `rule` names on one play."""
    nm = {a: v['group'] for a, v in row['files'].items() if named(rule, v)}
    groups = set(nm.values())
    played = 'a' in groups
    return {
        'played': played,
        'wrong': bool(groups & set(WRONG)) and not played,
        'beside': bool(groups & set(WRONG)) and played,
        'relative': bool(groups & set(WRONG)),
        'same_name': 'r-same-name' in groups,
        'title': 'b' in groups,
        'd1': 'd1' in groups, 'd2': 'd2' in groups,
        'files': {a: g for a, g in nm.items() if g != 'a'},
    }


def arm_table(rows):
    """Per rule, per play flags; counts as plays and recordings; plays newly
    wrong (present) or newly with a relative (absent) over today's rule."""
    flags = {rule: [play_flags(r, rule) for r in rows] for rule in RULES}
    out = {}
    for rule in RULES:
        f, b = flags[rule], flags[BASE]
        c = {}
        for key in FLAG_KEYS:
            c[key] = {'plays': sum(x[key] for x in f),
                      'recordings': len({r['cluster'] for r, x in zip(rows, f) if x[key]})}
        added_w = [i for i, (x, y) in enumerate(zip(f, b)) if x['wrong'] and not y['wrong']]
        added_r = [i for i, (x, y) in enumerate(zip(f, b)) if x['relative'] and not y['relative']]
        added_pairs = sorted((rows[i]['label'], a) for i, x in enumerate(f) for a, g in x['files'].items()
                             if g in WRONG and a not in b[i]['files'])
        c['added_wrong'] = {'plays': len(added_w), 'recordings': len({rows[i]['cluster'] for i in added_w}),
                            'labels': [rows[i]['label'] for i in added_w],
                            'clusters': sorted({rows[i]['cluster'] for i in added_w})}
        c['added_relative'] = {'plays': len(added_r), 'recordings': len({rows[i]['cluster'] for i in added_r}),
                               'labels': [rows[i]['label'] for i in added_r],
                               'clusters': sorted({rows[i]['cluster'] for i in added_r})}
        c['added_relative_pairs'] = added_pairs
        c['by_length_played'] = {cond: sum(x['played'] for r, x in zip(rows, f) if r['condition'] == cond)
                                 for cond in CONDITIONS}
        c['pairs'] = sorted({(r['cluster'], a, g) for r, x in zip(rows, f) for a, g in x['files'].items()
                             if g in RELATIVE + ('b', 'd1', 'd2')})
        out[rule] = c
    return out, flags


def boot(rows, values, n=BOOT, seed=BOOT_SEED):
    """95% interval of the sum of `values(plays of one recording)` over
    recordings resampled with replacement: each recording's plays move
    together."""
    by_rec = defaultdict(list)
    for i, r in enumerate(rows):
        by_rec[r['cluster']].append(i)
    per = [values(by_rec[c]) for c in sorted(by_rec)]
    rng = random.Random(seed)
    vals = sorted(sum(per[rng.randrange(len(per))] for _ in per) for _ in range(n))
    return [vals[int(0.025 * n)], vals[int(0.975 * n) - 1]]


def plays_of(f, key):
    return lambda idx: sum(1 for i in idx if f[i][key])


def recordings_of(f, key):
    return lambda idx: int(any(f[i][key] for i in idx))


def added_stat(flags, rule, key, unit='plays'):
    f, b = flags[rule], flags[BASE]
    if unit == 'recordings':
        return lambda idx: int(any(f[i][key] and not b[i][key] for i in idx))
    return lambda idx: sum(1 for i in idx if f[i][key] and not b[i][key])


def bite(rows_p, rows_a):
    """How often the test could bite: plays with a relative (c or r) of
    BITE_HITS collected hits or more, and recordings where any rule names a
    relative on either arm (registered rules only). Descriptive; each
    reading has its own floor (`readings`)."""
    def strong(rows):
        return [r for r in rows if any(v['group'] in RELATIVE and v['hits'] >= BITE_HITS
                                       for v in r['files'].values())]
    hit = {r['cluster'] for rows in (rows_p, rows_a) for r in rows for rule in fs.RULES
           for v in r['files'].values() if v['group'] in WRONG and named(rule, v)}
    sp, sa = strong(rows_p), strong(rows_a)
    return {'plays_relative_60_present': len(sp), 'recordings_relative_60_present': len({r['cluster'] for r in sp}),
            'plays_relative_60_absent': len(sa), 'recordings_relative_60_absent': len({r['cluster'] for r in sa}),
            'recordings_relative_named_any_rule': len(hit)}


def readings(tables, flags, rows):
    """Each registered reading on plays newly wrong (present) or newly with
    a relative (absent) over today's rule. A reading is tested only when
    its two rules together add on at least TESTED recordings of its arm;
    otherwise it says nothing about the difference between them."""
    ops = {'<=': lambda a, b: a <= b, '>': lambda a, b: a > b}
    out = []
    for name, arm, a, op, b in READINGS:
        key = 'added_wrong' if arm == 'present' else 'added_relative'
        fk = 'wrong' if arm == 'present' else 'relative'
        x, y = tables[arm][a][key]['plays'], tables[arm][b][key]['plays']
        la, lb = set(tables[arm][a][key]['labels']), set(tables[arm][b][key]['labels'])
        recs = set(tables[arm][a][key]['clusters']) | set(tables[arm][b][key]['clusters'])
        fa, fb = added_stat(flags[arm], a, fk), added_stat(flags[arm], b, fk)
        diff = boot(rows[arm], lambda idx: fa(idx) - fb(idx))
        tested = len(recs) >= TESTED
        holds = ops[op](x, y)
        out.append(dict(reading=name, arm=arm, rule=a, against=b, value=x, against_value=y,
                        recordings_with_an_addition=len(recs), only_rule=sorted(la - lb),
                        only_against=sorted(lb - la), difference_interval_95=diff, tested=tested,
                        outcome=('holds' if holds else 'fails') if tested else
                        'not tested: the two rules add on fewer than 5 recordings (' +
                        ('holds' if holds else 'fails') + ' as counted)'))
    return out


def verdict(reads):
    """0905 on each arm (reading 2 on present, 3b on absent): repeats when
    tested and holding, does not repeat when tested and failing, untested
    otherwise; overall `mixed` when the two tested arms disagree."""
    arm = {}
    for r in reads:
        if r['rule'] != 'two-windows-240':
            continue
        arm[r['arm']] = ('repeats' if r['outcome'] == 'holds' else 'does not repeat') if r['tested'] else 'untested'
    tested = {v for v in arm.values() if v != 'untested'}
    overall = 'untested' if not tested else tested.pop() if len(tested) == 1 else 'mixed'
    return dict(arm, overall=overall)


CHUNK_NAME = re.compile(rf'^{PREFIX}-(panel|pilot)-seed-(\d+)-c(\d+)-(present|absent)$')
END_LINE = re.compile(r'^end panel-ladder-c(\d+)-(present|absent) exit 0 (\S+)$')
CUTOFF = '2026-12-20T08:50:00+01:00'
CHUNKS = 7


def cutoff_k(lines, chunks=CHUNKS, cutoff=CUTOFF):
    """The largest K such that both arms of every chunk up to K ended
    their search with exit 0 by the cutoff (the run log's `end` lines)."""
    from datetime import datetime
    limit = datetime.fromisoformat(cutoff)
    done = set()
    for line in lines:
        m = END_LINE.match(line.strip())
        if m and datetime.fromisoformat(m.group(3)) <= limit:
            done.add((int(m.group(1)), m.group(2)))
    k = 0
    while k < chunks and {(k + 1, 'present'), (k + 1, 'absent')} <= done:
        k += 1
    return k


def cmd_cutoff(args):
    if os.path.exists(args.k_file):
        sys.exit(f'{args.k_file} exists: K is decided once')
    with open(args.log) as f:
        k = cutoff_k(f.readlines())
    if k == 0:
        sys.exit('no chunk searched by the cutoff')
    with open(args.k_file, 'w') as f:
        f.write(f'{k}\n')
    print(k)


def check_chunks(specs, registered):
    """Chunks c1..ck of one draw in order, each arm a registered file when
    `registered` is given."""
    names = []
    for arm, spec in specs:
        pp = spec.split(',')[0]
        name = ql.read_json(pp)['name']
        m = CHUNK_NAME.match(name)
        if not m or m.group(4) != arm:
            sys.exit(f'{name}: not a {arm} chunk of this session')
        if registered is not None and registered.get(name) != sha256(pp):
            sys.exit(f'{name}: not a registered panel file')
        names.append((m.group(1), m.group(2), int(m.group(3))))
    by_arm = {}
    for (arm, _), n in zip(specs, names):
        by_arm.setdefault(arm, []).append(n)
    if len({(k, s) for k, s, _ in names}) != 1 or by_arm.get('present') != by_arm.get('absent') \
            or [c for _, _, c in by_arm['present']] != list(range(1, len(by_arm['present']) + 1)):
        sys.exit('the chunks are not c1..ck of one draw in order, both arms')


def cmd_score(args):
    ctx = st.Context(fs.VERDICTS, fs.SAME_TITLES)
    fs.check_snapshot()
    specs = [('present', p) for p in args.present] + [('absent', p) for p in args.absent]
    check_chunks(specs, REGISTERED if args.registered else None)
    if args.registered:
        if not args.log:
            sys.exit('a registered score needs --log, the run log the cutoff reads')
        with open(args.log) as f:
            k = cutoff_k(f.readlines())
        if len(args.present) != k:
            sys.exit(f'the run log admits chunks c1..c{k}, not {len(args.present)}')
    rows, tables, flags = {'present': [], 'absent': []}, {}, {}
    excerpts = {'present': [], 'absent': []}
    meta = []
    for arm, spec in specs:
        pp, rpath, ep = spec.split(',')
        panel, report, evidence = fs.read_chunk(pp, rpath, ep, None)
        if any(e['arm'] != arm for e in panel['excerpts']):
            sys.exit(f'{pp}: not the {arm} arm')
        forbidden = {ql.cluster_of(ctx.of, p) for p in panel['excluded']}
        forbidden |= {e['partner']['cluster'] for e in panel['excerpts']}
        if arm == 'absent':
            forbidden |= {e['cluster'] for e in panel['excerpts']}
        rows[arm] += play_rows(panel, report, evidence, ctx, forbidden)
        excerpts[arm] += [(panel['seed'], dict((k, v) for k, v in e.items() if k != 'arm'))
                          for e in panel['excerpts']]
        meta.append({'arm': arm, 'name': panel['name'], 'sha256': sha256(pp),
                     'recordings': len(panel['excerpts']), 'plays': len(report['queries'])})
    if excerpts['present'] != excerpts['absent']:
        sys.exit('the two arms do not play the same excerpts')
    if len({r['cluster'] for r in rows['present']}) != len(excerpts['present']):
        sys.exit('a recording is played in two excerpts')
    for arm in rows:
        tables[arm], flags[arm] = arm_table(rows[arm])
        for rule in RULES:
            f = flags[arm][rule]
            for key in FLAG_KEYS:
                tables[arm][rule][key]['plays_interval_95'] = boot(rows[arm], plays_of(f, key))
                tables[arm][rule][key]['recordings_interval_95'] = boot(rows[arm], recordings_of(f, key))
            for key, fk in (('added_wrong', 'wrong'), ('added_relative', 'relative')):
                tables[arm][rule][key]['plays_interval_95'] = boot(rows[arm], added_stat(flags[arm], rule, fk))
                tables[arm][rule][key]['recordings_interval_95'] = boot(
                    rows[arm], added_stat(flags[arm], rule, fk, 'recordings'))
    b = bite(rows['present'], rows['absent'])
    reads = readings(tables, flags, rows)
    out = {'panels': meta, 'recordings': len(excerpts['present']),
           'rules': {k: list(v) for k, v in RULES.items()}, 'registered_rules': sorted(fs.RULES), 'bite': b,
           'tables': tables, 'readings': reads, 'verdict_0905': verdict(reads),
           'unsettled': [dict(play=r['label'], file=a, group=v['group'], hits=v['clamped_hits'])
                         for arm in rows for r in rows[arm] for a, v in r['files'].items()
                         if v['group'] != 'a' and v['clamped_hits'] >= fs.FLOOR],
           'registered': bool(args.registered)}
    dump(args.out, out)
    print_summary(out)


def print_summary(out):
    print(json.dumps(out['bite']))
    for arm in ('present', 'absent'):
        print(arm)
        for rule, c in out['tables'][arm].items():
            print(f'  {rule:16} played {c["played"]["plays"]:5} wrong {c["wrong"]["plays"]:4}/{c["wrong"]["recordings"]:3} '
                  f'beside {c["beside"]["plays"]:4} relative {c["relative"]["plays"]:4}/{c["relative"]["recordings"]:3} '
                  f'same-name {c["same_name"]["plays"]:4} d1 {c["d1"]["plays"]:3} d2 {c["d2"]["plays"]:3} '
                  f'added-wrong {c["added_wrong"]["plays"]:3} added-rel {c["added_relative"]["plays"]:3} '
                  f'by length {c["by_length_played"]}')
    for r in out['readings']:
        print(json.dumps(r))
    print(json.dumps(out['verdict_0905']))


def cmd_product_check(args):
    """The product's counts (`--window-rule shifted-240`) against the
    replay of the same panel's evidence, query by query (as 0922)."""
    import window_rules as wr
    import window_vote as wv
    fs.check_snapshot()
    pp, rpath, ep = args.evidence.split(',')
    panel, report, evidence = fs.read_chunk(pp, rpath, ep, REGISTERED if args.registered else None)
    product = ql.read_json(args.product)
    wv.check_panel_report(product, panel, sha256(pp), 'shifted-240')
    if [q['render'] for q in product['queries']] != [q['render'] for q in report['queries']]:
        sys.exit('the product run did not search the panel\'s renders in order')
    differing, diffs = 0, []
    named_counts = {k: [0, 0, 0] for k in fs.CHECK_LEVELS}
    for q in product['queries']:
        r = evidence[q['render']]
        if [(d['asset'], d['hits'], d['windows']) for d in r['first']] != \
                [(d['asset'], d['hits'], d['windows']) for d in q['detections']]:
            differing += 1
        theirs, _ = wr.file_strengths(r)
        fs.settle(theirs, r['first'])
        theirs = {a: {k: v[k] for k in ('L', 'L2r', 'W2', 'V3')} for a, v in theirs.items()}
        clamped = {d['asset'] for d in r['first'] if d.get('clamped')}
        d, c = fs.compare(q['render'], fs.product_files(q), theirs, clamped)
        diffs += d
        for k in named_counts:
            for i in range(3):
                named_counts[k][i] += c[k][i]
    unexempt = [d for d in diffs if not d['clamped']]
    out = {'panel': panel['name'], 'queries_compared': len(product['queries']), 'first_grid_differs': differing,
           'files_differing': len(diffs), 'files_differing_unexempt': len(unexempt), 'differences': diffs,
           'confident_files': {k: dict(product=v[0], replay=v[1], disagreeing_unexempt=v[2])
                               for k, v in named_counts.items()}}
    out['holds'] = not unexempt and not differing and not any(v[2] for v in named_counts.values())
    dump(args.out, out)
    print(json.dumps({k: out[k] for k in out if k != 'differences'}))
    if not out['holds']:
        sys.exit('the product check fails its bar')


def cmd_ledger_extension(args):
    """A file that `query_ledger.py ledger` reads as a NAS panel (it globs
    work/sNNN/panels/), naming what the panel files expose beyond each
    excerpt's own asset: the surroundings (partners) and the name
    relatives (as relations). It plays nothing."""
    seen, excerpts = set(), []
    for path in args.panels:
        for e in ql.read_json(path)['excerpts']:
            key = e['partner']['asset']
            if key in seen:
                continue
            seen.add(key)
            excerpts.append({'number': len(excerpts), 'arm': 'surrounding', 'asset': key,
                             'cluster': e['partner']['cluster'], 'relations': {}})
            excerpts.append({'number': len(excerpts), 'arm': 'present', 'asset': e['asset'],
                             'cluster': e['cluster'], 'relations': {r: [k] for r, k in e['relatives'].items()}})
    dump(args.out, {'name': f'{PREFIX}-ledger-extension', 'conditions': [], 'excluded': [],
                    'excerpts': excerpts, 'drawn_by': 'scripts/analysis/relatives_by_placement.py ledger-extension'})
    print(f'{len(excerpts)} entries; wrote {args.out}')


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    s = sub.add_parser('draw')
    s.add_argument('--seed', type=int, required=True)
    s.add_argument('--recordings', type=int, required=True)
    s.add_argument('--exposed', required=True)
    s.add_argument('--pilot', action='store_true')
    s.add_argument('--chunk', type=int, default=0)
    s.add_argument('outdir')
    s = sub.add_parser('score')
    s.add_argument('out')
    s.add_argument('--present', required=True, action='append')
    s.add_argument('--absent', required=True, action='append')
    s.add_argument('--registered', action='store_true')
    s.add_argument('--log')
    s = sub.add_parser('cutoff')
    s.add_argument('log')
    s.add_argument('k_file')
    s = sub.add_parser('product-check')
    s.add_argument('out')
    s.add_argument('--evidence', required=True, help='PANEL,REPORT,EVIDENCE of the registered search')
    s.add_argument('--product', required=True, help='the report of the same panel under --window-rule shifted-240')
    s.add_argument('--registered', action='store_true')
    s = sub.add_parser('ledger-extension')
    s.add_argument('out')
    s.add_argument('panels', nargs='+')
    args = ap.parse_args(argv)
    {'ledger-extension': cmd_ledger_extension, 'draw': cmd_draw, 'score': cmd_score, 'cutoff': cmd_cutoff,
     'product-check': cmd_product_check}[args.cmd](args)


if __name__ == '__main__':
    main()
