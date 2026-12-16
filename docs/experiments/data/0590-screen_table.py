#!/usr/bin/env python3
"""Session 117: the screening's tables (brief 117, S0-S5).

1. The decomposition of the reference's candidates before the quota (D5),
   per second of query, by group, for each profile; the bound (quota
   rejected plus kept and alike) against kept and alike.
2. True hits per second of query by group against the base
   `query-dense+quota-40`, with S1-S4.
3. True hits per 10 s window of query time, windows without a hit counted.
Standard library only. Usage: screen_table.py WORK [NAMES]."""
import json, os, statistics, sys

W = sys.argv[1]
R = os.path.join(W, 'reports', 'engine-invariant')
B = 'query-dense+quota-40'
NAMES = sys.argv[2].split(',') if len(sys.argv) > 2 else [
    'query-dense', B, 'upper-zone+' + B, 'upper-reserve-8+' + B, 'upper-zone+upper-reserve-8+' + B]
CANDIDATES = [n for n in NAMES if n not in ('query-dense', B)]
CLEAN = ('whole-bin', 'half-bin', 'key-lock')
HIGH_PASS = 'high-pass-1khz'
OTHER = ('broadcast', 'blend-0db', 'bass-boost-12db', 'clipping-12db', 'bass-kill-26db', 'low-pass-2khz')
GROUPS = CLEAN + (HIGH_PASS,) + OTHER
STEPS = ('anchor_gone', 'partner_gone', 'partners_changed', 'field_changed', 'quota_rejected', 'kept_and_alike')
# A58 at quota 40: 116 hits in 3 windows, about 39 a window.
WINDOW_MARK = 39
# What each name must change in the design's text (the report's `hashes`).
TOKENS = {'query-dense': ['query-quota=none'], 'quota-40': ['quota=40/s'],
          'upper-zone': ['partners-upper-zone>=3oct'], 'upper-reserve-8': ['upper-reserve=8/s>=3oct']}


def group(c):
    if c.get('damage'):
        return c['damage']
    if c['key_lock']:
        return 'key-lock'
    frac = abs(c['bins_shifted']) % 1.0
    return 'half-bin' if abs(frac - 0.5) < 0.02 else 'whole-bin'


def summary(profile):
    g = {}
    for c in profile['conditions']:
        a = g.setdefault(group(c), dict(meet=0, before=0, sec=0.0, hashes=0, windows=[[], [], []],
                                        steps={s: 0 for s in STEPS + ('candidates', 'anchor_crossed_zone')},
                                        upper={s: 0 for s in STEPS + ('candidates',)},
                                        reserved=0, bound_seconds=0))
        n = c['counts']
        a['before'] += n['query_hashes_meeting_before_quota']
        a['meet'] += n['query_hashes_meeting']; a['sec'] += n['query_seconds']; a['hashes'] += n['query_hashes']
        for octave, e in enumerate(n['eligible']):
            for s in a['steps']:
                a['steps'][s] += e[s]
            if octave >= 3:
                for s in a['upper']:
                    a['upper'][s] += e[s]
        a['reserved'] += n['reserved_in_place']; a['bound_seconds'] += n['seconds_reserve_binds']
        for w in c['window_hits_per_file']:
            for position, hits in enumerate(w):
                a['windows'][position].append(hits)
    return g


rep = json.load(open(os.path.join(R, 'event-survival-seed-2026-variants.json')))
assert len(rep['profiles']) == len(NAMES), (len(rep['profiles']), NAMES)
for n, p in zip(NAMES, rep['profiles']):
    parts = n.split('+')
    for name, tokens in TOKENS.items():
        for token in tokens:
            assert (token in p['hashes']) == (name in parts), (n, p['hashes'])
    print(f"<!-- {n}: {p['hashes']} -->")
sums = dict(zip(NAMES, (summary(p) for p in rep['profiles'])))
stats = {}
for n in NAMES:
    p = os.path.join(R, f'variant-{n}', 'index-stats.json')
    if os.path.exists(p):
        stats[n] = json.load(open(p))
missing = [n for n in [B] + CANDIDATES if n not in stats]
if missing:
    print(f"<!-- no index statistics for {missing}: S4 cannot be read -->")

print('\n## 1. Candidates before the quota, per second of query (all octaves; upper = anchors at bin 216 or above)\n')
print('| profile | group | candidates | anchor gone | partner gone | choice changed | field changed | quota rejected | kept and alike | bound / kept | upper: candidates | upper: kept and alike | upper: bound / kept | anchors crossing 216 | reserve in place |')
print('|---|---|' + '--:|' * 13)
for n in NAMES:
    for gname in GROUPS:
        a = sums[n][gname]; sec = a['sec']; st = a['steps']; up = a['upper']
        ps = lambda x: f"{x / sec:.2f}"
        bound = (st['quota_rejected'] + st['kept_and_alike']) / max(st['kept_and_alike'], 1)
        ubound = (up['quota_rejected'] + up['kept_and_alike']) / max(up['kept_and_alike'], 1)
        print(f"| {n} | {gname} | {ps(st['candidates'])} | " + ' | '.join(ps(st[s]) for s in STEPS)
              + f" | {bound:.3f} | {ps(up['candidates'])} | {ps(up['kept_and_alike'])} | {ubound:.3f} | {ps(st['anchor_crossed_zone'])} | {ps(a['reserved'])} |")

base = sums[B]; bst = stats.get(B)
print('\n## 2. True hits per second of query against the base\n')
print('| profile | ' + ' | '.join(GROUPS) + ' | postings/s | lookup reads | query hashes/s (whole-bin) | reads per query second | S1 | S2 | S3 | S4 |')
print('|---|' + '--:|' * (len(GROUPS) + 8))
verdicts = {}
for n in NAMES:
    s = sums[n]
    h = {g: s[g]['meet'] / s[g]['sec'] for g in GROUPS}
    hb = {g: base[g]['meet'] / base[g]['sec'] for g in GROUPS}
    rel = {g: h[g] / hb[g] - 1 for g in GROUPS}
    cells = [f"{h[g]:.2f}" + ('' if n == B else f" ({rel[g]:+.1%})") for g in GROUPS]
    st = stats.get(n)
    qh = s['whole-bin']['hashes'] / s['whole-bin']['sec']
    qhb = base['whole-bin']['hashes'] / base['whole-bin']['sec']
    if st and bst:
        pps = st['postings_per_second']; reads = st['mean_postings_per_query_lookup']
        rps = qh * reads; rpsb = qhb * bst['mean_postings_per_query_lookup']
        s4 = abs(pps / bst['postings_per_second'] - 1) <= 0.05 and rps / rpsb <= 1.15
        extra = [f"{pps:.2f} ({pps / bst['postings_per_second'] - 1:+.1%})", f"{reads:.1f}", f"{qh:.1f}",
                 f"{rps:.0f} ({rps / rpsb:.2f}x)"]
    else:
        s4 = None; extra = ['-', '-', f"{qh:.1f}", '-']
    s1 = rel[HIGH_PASS] >= 0.15
    s2 = all(rel[g] >= -0.03 for g in CLEAN)
    s3 = all(rel[g] >= -0.05 for g in OTHER)
    mark = lambda ok: '-' if n == B or ok is None else ('pass' if ok else 'fail')
    if n in CANDIDATES:
        verdicts[n] = (s1, s2, s3, s4)
    print(f"| {n} | " + ' | '.join(cells) + ' | ' + ' | '.join(extra) + f" | {mark(s1)} | {mark(s2)} | {mark(s3)} | {mark(s4)} |")

print('\nTrue hits per second against an index of every candidate (the bound, same query hashes, same test):')
for n in NAMES:
    print(f"- {n}: " + ', '.join(f"{g} {sums[n][g]['meet'] / sums[n][g]['sec']:.2f} of {sums[n][g]['before'] / sums[n][g]['sec']:.2f} ({sums[n][g]['before'] / max(sums[n][g]['meet'], 1):.3f}x)" for g in GROUPS))
hp = base[HIGH_PASS]
s0 = hp['before'] / max(hp['meet'], 1)
print(f"\nS0: under the high-pass the base's true hits in an index of every candidate are {s0:.3f} times its true hits; "
      + ('the reserve-only arm stays.' if s0 >= 1.10 else 'below 1.10: the reserve-only arm is dropped.'))
passing = []
for n, v in verdicts.items():
    dropped = s0 < 1.10 and n.split('+')[0].startswith('upper-reserve-')
    ok = all(x is True for x in v) and not dropped
    print(f"{n}: S1 {v[0]}, S2 {v[1]}, S3 {v[2]}, S4 {v[3]}" + (' (dropped by S0)' if dropped else '')
          + (' -> passes' if ok else ''))
    if ok:
        passing.append(n)
singles = [n for n in passing if n.count('+') == 2]
hp_gain = lambda n: sums[n][HIGH_PASS]['meet'] / sums[n][HIGH_PASS]['sec']
chosen = max(singles, key=hp_gain) if singles else (passing[0] if passing else None)
print(f"S5: {chosen if chosen else 'no arm passes'}")

print('\n## 3. True hits per 10 s window of query time, zeros counted (windows 1 and 3 hold 8 s of interior, window 2 holds 10 s)\n')
print(f'| profile | group | windows per position | with none (1, 2, 3) | median (1, 2, 3) | middle window at {WINDOW_MARK} or more |')
print('|---|---|--:|--:|--:|--:|')
for n in NAMES:
    for gname in GROUPS:
        w = sums[n][gname]['windows']
        none = ', '.join(f"{sum(1 for x in p if x == 0) / len(p):.0%}" for p in w)
        med = ', '.join(f"{statistics.median(p):.0f}" for p in w)
        print(f"| {n} | {gname} | {len(w[1])} | {none} | {med} | {sum(1 for x in w[1] if x >= WINDOW_MARK) / len(w[1]):.1%} |")
