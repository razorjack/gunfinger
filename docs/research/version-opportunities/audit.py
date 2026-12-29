"""Recount nomination by enumerating intervals and eliminating ties in stages."""
from collections import Counter
import math

from capture import check


def intervals(c, a):
    common = set(c['windows']).intersection(a['windows'])
    for start in sorted(common):
        end = start
        while end in common:
            end += 1
        if end - start >= 2:
            yield end - start, start


def recount(lines, samples):
    result = {}
    for i, c in enumerate(lines):
        if c['hits'] < 240 or len(c['windows']) < 3:
            continue
        pool = [(n, a['hits'], -start, -a['file'], -j)
                for j, a in enumerate(lines) if c['file'] != a['file'] and a['hits'] >= 60
                for n, start in intervals(c, a)]
        if not pool:
            result[str(i)] = None
            continue
        ties = []
        for field in range(5):
            best = max(item[field] for item in pool)
            pool = [item for item in pool if item[field] == best]
            if field < 4:
                ties.append(len({item[-1] for item in pool}) > 1)
        n, _, neg, _, idx = pool[0]
        a = lines[-idx]
        left, right = -neg * 80000, min((n - neg) * 80000, samples)
        for d in (a, c):
            left = max(left, math.ceil(-d['offset'] * 8000 / d['speed']))
            right = min(right, math.floor((d['duration'] - d['offset'] * 8000) / d['speed']))
        result[str(i)] = dict(order=-idx, first=left, steps=len(range(left + 256,
                                min(left + 960 * 256, right) + 1, 256)),
                              start=-neg, length=n, ties=ties,
                              coupled=all(d['coupled'] for d in (a, c)))
    return result


def verify_stages(obs, c, a, counts):
    files, lines = obs['members'], obs['lines']
    candidates = [d for d in lines if files[d['file']] == c]
    pool = [d for d in candidates if d['hits'] >= 240 and len(d['windows']) >= 3]
    expected = Counter(indexed=c in files, returned=bool(candidates),
                       possible_up=any(d['hits'] >= 60 for d in candidates), confident=bool(pool))
    if pool:
        def key(d):
            runs = list(intervals(d, d))
            first = min((-n, start) for n, start in runs)[1] if runs else min(d['windows'])
            return -d['hits'], first, d['order']
        top = min(pool, key=key)
        alternates = [d for d in lines if files[d['file']] == a]
        graded = [d for d in alternates if d['hits'] >= 60]
        expected.update(alternate_indexed=a in files, alternate_returned=bool(alternates),
                        alternate_grade=bool(graded),
                        eligible=any(list(intervals(top, d)) for d in graded))
        win = obs['nominations'][str(top['order'])]
        if win:
            other = lines[win['order']]
            exact = files[other['file']] == a
            coupled = exact and top['coupled'] and other['coupled']
            expected.update(nominated=True, exact=exact, online=exact, coupled=coupled,
                            adequate=coupled and win['steps'] >= 480)
    fields = ('indexed returned possible_up confident alternate_indexed alternate_returned '
              'alternate_grade eligible nominated exact online coupled adequate')
    check(all(counts[k] == expected[k] for k in fields.split()), 'stage mismatch')
    return bool(expected['adequate'])


def joint(support):
    # Intersect the two playback sets without relying on adjacent plan positions.
    return support['source'] & support['relative']
