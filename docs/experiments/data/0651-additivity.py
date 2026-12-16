#!/usr/bin/env python3
"""Session 123: do refined places and pooled steps add up? (brief 123,
step 2; bars AU1-AU4 registered in docs/brief-123.md before the run).

Reads two `event-survival --before-quota --lost-points` reports, set S
(seed 2026) and set C (seed 2210), each holding the four profiles in the
order of NAMES on the same renders: the base `query-dense+quota-40`,
refined `refined+query-dense+quota-40`, pooled-3
`query-dense+quota-40@pooled-3` and the pair
`refined+query-dense+quota-40@pooled-3`. Each profile's full identifier
is checked against its name, and each report against the registered
number of recordings. The two sets must share no recording.

Per group, true hits per second against the base: r_R, r_P, r_RP, as
ratios of hits pooled over both sets (the renders are the same for the
four profiles, so the ratio of hits is the ratio of hits per second),
and each set alone. s = (r_RP - 1) / (r_R r_P - 1), q = r_RP / max(r_R,
r_P). The joint bootstrap resamples recordings within each set (2,000
draws, seed 123) and recomputes every ratio on the same draw, so that the
noise r_R, r_P and r_RP share is in the intervals. Standard library only.

Usage: additivity.py REPORT_S.json REPORT_C.json FILES_PER_SET
(the reports' seeds must be the registered 2026 and 2210)
"""
import json
import random
import sys

NAMES = ['query-dense+quota-40', 'refined+query-dense+quota-40',
         'query-dense+quota-40@pooled-3', 'refined+query-dense+quota-40@pooled-3']
BASE, R, P, RP = NAMES
BASE_ID = 'events-v0 rate=8000 step=64 cq=72/oct from=110Hz bins=360 q=brown/36 tile=11x12 floor=-60 blur=3x3'
IDS = {
    BASE: BASE_ID,
    R: BASE_ID + ' refine=parabola',
    P: BASE_ID.replace('q=brown/36', 'q=brown/36 upper=pooled-3'),
    RP: BASE_ID.replace('q=brown/36', 'q=brown/36 upper=pooled-3') + ' refine=parabola',
}
HALF_BIN, HIGH_PASS = 'half-bin', 'high-pass-1khz'
OTHERS = ('whole-bin', 'key-lock', 'bass-kill-26db', 'broadcast', 'blend-0db', 'bass-boost-12db',
          'clipping-12db', 'low-pass-2khz')
GROUPS = (HALF_BIN, HIGH_PASS) + OTHERS
SHARE, KEEP, POSTINGS, UNSTABLE = 0.80, 0.98, 0.05, 0.05
EPS = 1e-12


def group(c):
    """As session 121's screening groups a condition (0632)."""
    if c.get('start'):
        return c['start']
    if c.get('damage'):
        return c['damage']
    if c['key_lock']:
        return 'key-lock'
    frac = abs(c['bins_shifted']) % 1.0
    return 'half-bin' if abs(frac - 0.5) < 0.02 else 'whole-bin'


def per_file(profile, files):
    """Per group: true hits per recording; and the whole-bin postings and
    reference seconds, summed."""
    hits, postings, ref_sec = {}, 0, 0.0
    for c in profile['conditions']:
        g = group(c)
        n = c['counts']
        per = [sum(w) for w in c['window_hits_per_file']]
        assert len(per) == files, (g, len(per), files)
        # The per-recording hits must add up to the condition's total.
        assert sum(per) == n['query_hashes_meeting'], (g, sum(per), n['query_hashes_meeting'])
        hits[g] = [x + y for x, y in zip(hits.get(g, [0] * files), per)]
        if g == 'whole-bin':
            postings += n['reference_postings']
            ref_sec += n['reference_seconds']
    return hits, (postings, ref_sec)


def load(path, files, seed):
    rep = json.load(open(path))
    assert rep['seed'] == seed, f"{path}: seed {rep['seed']}, {seed} registered"
    assert len(rep['profiles']) == len(NAMES), (path, len(rep['profiles']))
    for name, p in zip(NAMES, rep['profiles']):
        assert p['profile'] == IDS[name], (path, name, p['profile'])
        assert 'quota=40/s' in p['hashes'] and 'query-quota=none' in p['hashes'], (name, p['hashes'])
    assert len(rep['files']) == files, f"{path}: {len(rep['files'])} recordings, {files} registered"
    assets = [f['asset'] for f in rep['files']]
    return assets, {name: per_file(p, files) for name, p in zip(NAMES, rep['profiles'])}


def ratios(sets, draws=None):
    """Per group the ratios against the base, hits pooled over the sets
    (each set's recordings `draws[k]`, all of them when None)."""
    out = {}
    for g in GROUPS:
        total = {}
        for k, (_, data) in enumerate(sets):
            pick = draws[k] if draws else range(len(data[BASE][0][g]))
            for name in NAMES:
                total[name] = total.get(name, 0) + sum(data[name][0][g][i] for i in pick)
        out[g] = {name: total[name] / max(total[BASE], 1) for name in NAMES}
    return out


def share(r):
    expected = r[R] * r[P] - 1
    return (r[RP] - 1) / expected if expected >= UNSTABLE - EPS else None


def better(r):
    return r[RP] / max(r[R], r[P])


def verdicts(rs, pps):
    v = {}
    for g, label in ((HALF_BIN, 'AU1'), (HIGH_PASS, 'AU2')):
        s = share(rs[g])
        v[label] = (s >= SHARE - EPS) if s is not None else (better(rs[g]) >= KEEP - EPS)
    v['AU3'] = all(better(rs[g]) >= KEEP - EPS for g in OTHERS)
    v['AU4'] = abs(pps[RP] / pps[BASE] - 1) <= POSTINGS + EPS
    return v


def table(title, sets):
    rs = ratios(sets)
    # Postings per second of reference pooled over the sets: total postings
    # over total reference seconds.
    pps = {name: sum(data[name][1][0] for _, data in sets) / sum(data[name][1][1] for _, data in sets)
           for name in NAMES}
    print(f'\n### {title}\n')
    print('| group | base hits | refined | pooled-3 | pair | product | s | q |')
    print('|---|--:|--:|--:|--:|--:|--:|--:|')
    for g in GROUPS:
        r = rs[g]
        base_hits = sum(sum(data[BASE][0][g]) for _, data in sets)
        s = share(r)
        print(f'| {g} | {base_hits} | {r[R] - 1:+.1%} | {r[P] - 1:+.1%} | {r[RP] - 1:+.1%} | '
              f'{r[R] * r[P] - 1:+.1%} | {"-" if s is None else f"{s:.2f}"} | {better(r):.3f} |')
    print(f'| postings/s (whole-bin) | {pps[BASE]:.2f} | {pps[R] / pps[BASE] - 1:+.1%} | '
          f'{pps[P] / pps[BASE] - 1:+.1%} | {pps[RP] / pps[BASE] - 1:+.1%} | | | |')
    v = verdicts(rs, pps)
    print('\n' + ', '.join(f'{k} {"holds" if ok else "fails"}' for k, ok in v.items())
          + f' -> {"the two add up" if all(v.values()) else "they do not add up by the registration"}')
    return rs, v


def main():
    path_s, path_c, files = sys.argv[1], sys.argv[2], int(sys.argv[3])
    s_assets, s_data = load(path_s, files, 2026)
    c_assets, c_data = load(path_c, files, 2210)
    common = set(s_assets) & set(c_assets)
    assert not common, f'the sets share {sorted(common)}'
    sets = [(s_assets, s_data), (c_assets, c_data)]
    print(f'<!-- set S: {", ".join(s_assets)} -->\n<!-- set C: {", ".join(c_assets)} -->')
    rs, v = table(f'Both sets, {2 * files} recordings (the registered decision)', sets)
    table(f'Set S alone (seed 2026, {files} recordings)', sets[:1])
    table(f'Set C alone (seed 2210, {files} recordings)', sets[1:])

    rng = random.Random(123)
    boot = {g: dict(s=[], q=[]) for g in (HALF_BIN, HIGH_PASS)}
    for _ in range(2000):
        draws = [[rng.randrange(files) for _ in range(files)] for _ in sets]
        b = ratios(sets, draws)
        for g in boot:
            s = share(b[g])
            boot[g]['s'].append(float('nan') if s is None else s)
            boot[g]['q'].append(better(b[g]))
    print('\nJoint bootstrap over recordings within each set (2,000 draws, seed 123): 2.5%, 50%, 97.5%')
    for g, d in boot.items():
        for stat in ('s', 'q'):
            xs = sorted(x for x in d[stat] if x == x)
            missing = len(d[stat]) - len(xs)
            if not xs:
                print(f'- {g} {stat}: no draw with a stable product')
                continue
            q = lambda f: xs[min(len(xs) - 1, int(f * len(xs)))]  # noqa: E731
            print(f'- {g} {stat}: {q(0.025):.3f}, {q(0.5):.3f}, {q(0.975):.3f}'
                  + (f' ({missing} draws without a stable product)' if missing else ''))
    q_half = sorted(boot[HALF_BIN]['q'])
    w = q_half[int(0.025 * len(q_half))] > 1
    print(f'\nW (the second change worth adding at the half-bin speeds, q 2.5% above 1): {"yes" if w else "no"}')
    per_set_up = {g: [sum(1 for i in range(files) if data[RP][0][g][i] > max(data[R][0][g][i], data[P][0][g][i]))
                      for _, data in sets] for g in (HALF_BIN, HIGH_PASS)}
    print('Recordings where the pair beats both singles (set S, set C): '
          + '; '.join(f'{g} {u}' for g, u in per_set_up.items()))


if __name__ == '__main__':
    main()
