#!/usr/bin/env python3
"""Session 121: the screening of front ends (brief 121, bars S1-S6).

Reads one `event-survival --before-quota --lost-points --variants ...`
report: the base `query-dense+quota-40` and candidates
`query-dense+quota-40@FRONT-END`, on the same renders. Prints per group
the true hits per second of query against the base, postings per second
of reference, event points per second of query (whole-bin), the bars, a
bootstrap over recordings of each candidate's high-pass gain (selection
among candidates), and the top octave's lost share half a step off the
grid. Standard library only.
Usage: screen_table.py REPORT.json NAMES FILES (FILES: the registered
number of recordings, checked against the report)"""
import json, random, sys

REPORT, NAMES, FILES = sys.argv[1], sys.argv[2].split(','), int(sys.argv[3])
B = 'query-dense+quota-40'
CANDIDATES = [n for n in NAMES if n != B]
CLEAN = ('whole-bin', 'half-bin', 'key-lock')
HIGH_PASS = 'high-pass-1khz'
BASS_KILL = 'bass-kill-26db'
OTHER = ('broadcast', 'blend-0db', 'bass-boost-12db', 'clipping-12db', 'low-pass-2khz')
GROUPS = CLEAN + (HIGH_PASS, BASS_KILL) + OTHER
# What each front-end name puts in the profile's identifier, in full.
TOKENS = {'atoms-': 'upper=atoms-as-bin-', 'pooled-': 'upper=pooled-', 'smoothed-': 'upper=3-steps-from-bin-'}
BASE_ID = 'events-v0 rate=8000 step=64 cq=72/oct from=110Hz bins=360 q=brown/36 tile=11x12 floor=-60 blur=3x3'
EPS = 1e-12


def expected_id(front):
    upper, tile = '', 11
    for part in front.split('+') if front else []:
        if part.startswith('tile-'):
            tile = int(part[5:])
        else:
            prefix = next(k for k in TOKENS if part.startswith(k))
            upper = f" {TOKENS[prefix]}{part[len(prefix):]}"
    return BASE_ID.replace('q=brown/36', 'q=brown/36' + upper).replace('tile=11x12', f'tile={tile}x12')


def group(c):
    if c.get('start'):
        return c['start']
    if c.get('damage'):
        return c['damage']
    if c['key_lock']:
        return 'key-lock'
    frac = abs(c['bins_shifted']) % 1.0
    return 'half-bin' if abs(frac - 0.5) < 0.02 else 'whole-bin'


def summary(profile):
    g = {}
    for c in profile['conditions']:
        n = c['counts']
        a = g.setdefault(group(c), dict(meet=0, sec=0.0, postings=0, ref_sec=0.0, qpoints=0,
                                        per_file=None, top_points=0, top_lost=0))
        a['meet'] += n['query_hashes_meeting']; a['sec'] += n['query_seconds']
        a['postings'] += n['reference_postings']; a['ref_sec'] += n['reference_seconds']
        a['qpoints'] += n['query_points']
        files = [sum(w) for w in c['window_hits_per_file']]
        a['per_file'] = files if a['per_file'] is None else [x + y for x, y in zip(a['per_file'], files)]
        if n.get('lost'):
            a['top_points'] += n['lost'][4]['points']; a['top_lost'] += n['lost'][4]['lost']
    return g


rep = json.load(open(REPORT))
assert len(rep['profiles']) == len(NAMES), (len(rep['profiles']), NAMES)
for n, p in zip(NAMES, rep['profiles']):
    front = n.split('@')[1] if '@' in n else ''
    assert 'quota=40/s' in p['hashes'] and 'query-quota=none' in p['hashes'], (n, p['hashes'])
    assert p['profile'] == expected_id(front), (n, p['profile'], expected_id(front))
    print(f"<!-- {n}: {p['profile']} | {p['hashes']} -->")
files = len(rep['files'])
assert files == FILES, f"{files} recordings in the report, {FILES} registered"
print(f"<!-- {files} recordings: {', '.join(f['asset'] for f in rep['files'])} -->")
sums = dict(zip(NAMES, (summary(p) for p in rep['profiles'])))
base = sums[B]
hits = lambda s, g: s[g]['meet'] / s[g]['sec']

print('\n| profile | ' + ' | '.join(GROUPS) + ' | postings/s | points/s (whole-bin) | top octave lost: half step, on grid | S1 | S2 | S3 | S4 | S5 |')
print('|---|' + '--:|' * (len(GROUPS) + 8))
verdicts = {}
for n in NAMES:
    s = sums[n]
    ratio = {g: hits(s, g) / hits(base, g) for g in GROUPS}
    rel = {g: ratio[g] - 1 for g in GROUPS}
    cells = [f"{hits(s, g):.2f}" + ('' if n == B else f" ({rel[g]:+.1%})") for g in GROUPS]
    pps = s['whole-bin']['postings'] / s['whole-bin']['ref_sec']
    ppsb = base['whole-bin']['postings'] / base['whole-bin']['ref_sec']
    dens = s['whole-bin']['qpoints'] / s['whole-bin']['sec']
    densb = base['whole-bin']['qpoints'] / base['whole-bin']['sec']
    lost = f"{s['half-step']['top_lost'] / s['half-step']['top_points']:.1%}, {s['on-grid']['top_lost'] / s['on-grid']['top_points']:.1%}"
    v = (ratio[HIGH_PASS] >= 1.25 - EPS, ratio[BASS_KILL] > 1 + EPS,
         all(ratio[g] >= 0.98 - EPS for g in CLEAN), all(ratio[g] >= 0.95 - EPS for g in OTHER),
         0.95 - EPS <= pps / ppsb <= 1.05 + EPS)
    mark = lambda ok: '-' if n == B else ('pass' if ok else 'fail')
    if n != B:
        verdicts[n] = v
    print(f"| {n} | " + ' | '.join(cells) + f" | {pps:.2f}" + ('' if n == B else f" ({pps / ppsb - 1:+.1%})")
          + f" | {dens:.1f}" + ('' if n == B else f" ({dens / densb - 1:+.1%})") + f" | {lost} | "
          + ' | '.join(mark(x) for x in v) + ' |')

print('\nBootstrap over recordings (2,000 resamples, seed 121): the high-pass gain of each candidate, pooled hits against the base')
rng = random.Random(121)
bf = base[HIGH_PASS]['per_file']
draws = [[rng.randrange(files) for _ in range(files)] for _ in range(2000)]
for n in CANDIDATES:
    cf = sums[n][HIGH_PASS]['per_file']
    gains = sorted(sum(cf[i] for i in d) / max(sum(bf[i] for i in d), 1) - 1 for d in draws)
    mean = sum(gains) / len(gains)
    sd = (sum((x - mean) ** 2 for x in gains) / (len(gains) - 1)) ** 0.5
    wins = sum(1 for i in range(files) if cf[i] > bf[i]); losses = sum(1 for i in range(files) if cf[i] < bf[i])
    print(f"- {n}: gain {sum(cf) / max(sum(bf), 1) - 1:+.1%}, bootstrap SD {sd:.1%}, 2.5-97.5% {gains[50]:+.1%} to {gains[1949]:+.1%}; recordings up {wins}, down {losses}")
passing = [n for n, v in verdicts.items() if all(v)]
for n, v in verdicts.items():
    print(f"{n}: S1 {v[0]}, S2 {v[1]}, S3 {v[2]}, S4 {v[3]}, S5 {v[4]}" + (' -> passes' if all(v) else ''))
chosen = max(passing, key=lambda n: hits(sums[n], HIGH_PASS)) if passing else None
print(f"S6: {chosen if chosen else 'no candidate passes'}")
