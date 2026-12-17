#!/usr/bin/env python3
"""The product's second grid against the harness's, on one panel (brief 136,
step 3).

    shifted_grid.py HARNESS_SCORE HARNESS_GRID PRODUCT_SCORE PRODUCT_GRID OUT

Both inputs are `short_plays.py panel` outputs of the same panel file: the
harness's, whose ladder second grid searched each render after 5 s of
silence (`--ladder-second-grid`, session 129), and the product's, whose
second grid is the same samples with the windows shifted by 5 s
(`--ladder-second-grid --ladder-grid-shifted`, `identify
--shifted-windows`). The two ladder-grid files (`--ladder-second-grid`
output) are read only to check each one's mode: every line of the
harness's led by 5 s, every line of the product's shifted. Queries are
matched by excerpt number and condition, and the first grid (L) must name
the same confident files on every query, or the script stops. For L,
L+2 harness and L+2 product it counts the queries right per arm and
condition, the queries each L+2 alone gets right (all queries, with
their recordings, and the present arm's brief plays apart), and the
confident files of groups (b), (c) and (d) each names, as query-file
and recording-file pairs, listing the pairs only one of them names.
"""

import json
import sys
from collections import Counter

GROUPS = ('b', 'c', 'd')


def rows_of(path):
    with open(path) as f:
        score = json.load(f)
    rows = {(r['number'], r['condition']): r for r in score['rows']}
    if len(rows) != len(score['rows']):
        sys.exit(f'{path}: two rows of one excerpt and condition')
    return score, rows


def wrong(row, system):
    """The query's confident files of groups (b), (c) and (d), each with
    its group."""
    return {(f['asset'], f['group']) for f in row['systems'][system]['found']
            if f['group'] in GROUPS}


def check_mode(path, shifted):
    with open(path) as f:
        for line in f:
            row = json.loads(line)
            if shifted != (row['lead_seconds'] == 0.0 and row.get('shifted') is True) or \
                    not shifted and row['lead_seconds'] != 5.0:
                sys.exit(f'{path}: {row["label"]} is not the {"product" if shifted else "harness"}\'s grid')


def named(row, system):
    return {f['asset'] for f in row['systems'][system]['found']}


def main(harness_path, harness_grid, product_path, product_grid, out_path):
    check_mode(harness_grid, False)
    check_mode(product_grid, True)
    harness, h = rows_of(harness_path)
    product, p = rows_of(product_path)
    if harness['panel_sha256'] != product['panel_sha256'] or set(h) != set(p):
        sys.exit('the two scores are not of the same panel and queries')
    for key in h:
        if (h[key]['cluster'], h[key]['arm']) != (p[key]['cluster'], p[key]['arm']):
            sys.exit(f'{key}: another excerpt')
    first_differs = sorted(k for k in h if named(h[k], 'L') != named(p[k], 'L')
                           or h[k]['systems']['L']['right'] != p[k]['systems']['L']['right'])
    if first_differs:
        sys.exit(f'the first grids name other files on {len(first_differs)} queries, '
                 f'the first {first_differs[:5]}')
    table = {}
    for key in sorted(h):
        r = h[key]
        t = table.setdefault(f'{r["arm"]} {r["condition"]}', Counter())
        t['queries'] += 1
        t['L'] += r['systems']['L']['right']
        t['L+2 harness'] += r['systems']['L+2']['right']
        t['L+2 product'] += p[key]['systems']['L+2']['right']
    brief = [k for k in h if h[k]['arm'] == 'present' and h[k]['condition'] != 'control']
    only = {}
    for name, a, b in (('harness', h, p), ('product', p, h)):
        for scope, keys in (('all', sorted(h)), ('brief plays', brief)):
            right = sorted(k for k in keys
                           if a[k]['systems']['L+2']['right'] and not b[k]['systems']['L+2']['right'])
            only[f'{name}, {scope}'] = {'queries': len(right), 'recordings': len({h[k]['cluster'] for k in right}),
                                        'which': [[k[0], k[1]] for k in right]}
    errors = {}
    for name, rows in (('L', None), ('L+2 harness', h), ('L+2 product', p)):
        source, system = (h, 'L') if rows is None else (rows, 'L+2')
        query_pairs = {(k, asset, group) for k in source for asset, group in wrong(source[k], system)}
        errors[name] = {
            g: {'query-file pairs': sum(1 for _, _, gg in query_pairs if gg == g),
                'recording-file pairs': len({(source[k]['cluster'], asset)
                                             for k, asset, gg in query_pairs if gg == g})}
            for g in GROUPS}
        errors[name]['pairs'] = query_pairs
    differing = {}
    for a, b in (('L+2 harness', 'L+2 product'), ('L+2 product', 'L+2 harness')):
        extra = errors[a]['pairs'] - errors[b]['pairs']
        differing[f'only {a}'] = sorted([[k[0], k[1], asset, g, h[k]['arm']] for k, asset, g in extra])
        recordings = lambda pairs: {(h[k]['cluster'], asset, g) for k, asset, g in pairs}  # noqa: E731
        differing[f'recording-file pairs only {a}'] = sorted(
            map(list, recordings(errors[a]['pairs']) - recordings(errors[b]['pairs'])))
    for e in errors.values():
        del e['pairs']
    out = {'harness': harness_path, 'product': product_path, 'panel_sha256': harness['panel_sha256'],
           'first grid differs': [],
           'table': {k: dict(v) for k, v in table.items()},
           'brief plays': {'queries': len(brief),
                           'L': sum(h[k]['systems']['L']['right'] for k in brief),
                           'L+2 harness': sum(h[k]['systems']['L+2']['right'] for k in brief),
                           'L+2 product': sum(p[k]['systems']['L+2']['right'] for k in brief)},
           'only': only, 'errors': errors, 'error pairs only one names': differing}
    with open(out_path, 'w') as f:
        json.dump(out, f, indent=1)
    print(json.dumps({k: out[k] for k in ('brief plays', 'errors')}, indent=1))
    for k, v in only.items():
        print('only', k, v['queries'], 'queries,', v['recordings'], 'recordings')
    for k, v in differing.items():
        print(k, len(v))


if __name__ == '__main__':
    if len(sys.argv) != 6:
        sys.exit(__doc__)
    main(*sys.argv[1:])
