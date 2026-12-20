#!/usr/bin/env python3
"""Session 137: the continuous grid start (D5) of `window_rules.py`, on
several processes. It reads a panel as `window_rules.py panel` does and
calls the same `found_shares` and `continuous` arithmetic per play,
unchanged; only the work is shared out (fork, so that the rows are read
once).

    window_rules_continuous.py --panel P --report R --evidence E --jobs N OUT

Standard library only.
"""

import argparse
import json
import multiprocessing
import os
import sys
from collections import defaultdict

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nas_panel as npl  # noqa: E402
import window_rules as wr  # noqa: E402

ROWS = []


def shares(i):
    r = ROWS[i]
    one, either = wr.found_shares(r['right_first'])
    integer = sum(any(c.today(g) >= wr.LADDER_RULE for c in r['right_first']) for g in wr.STARTS) / 10
    integer_either = sum(any(c.today(g) >= wr.LADDER_RULE or c.today((g + 5) % 10) >= wr.LADDER_RULE
                             for c in r['right_first']) for g in wr.STARTS) / 10
    return i, one, either, integer, integer_either


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--panel', required=True)
    p.add_argument('--report', required=True)
    p.add_argument('--evidence', required=True)
    p.add_argument('--verdicts', default=npl.VERDICTS)
    p.add_argument('--same-titles', default=npl.SAME_TITLES)
    p.add_argument('--jobs', type=int, default=4)
    p.add_argument('out')
    args = p.parse_args(argv)
    _, digest, rows = wr.panel_rows(args)
    ROWS.extend(wr.plays(rows))
    with multiprocessing.get_context('fork').Pool(args.jobs) as pool:
        results = sorted(pool.map(shares, range(len(ROWS)), chunksize=4))
    by = defaultdict(lambda: {'plays': 0, 'one': 0.0, 'either': 0.0, 'integer': 0.0, 'integer_either': 0.0})
    each = []
    for i, one, either, integer, integer_either in results:
        r = ROWS[i]
        cell = by[f'{r["seconds"]:g} {r["edge"]}']
        cell['plays'] += 1
        cell['one'] += one
        cell['either'] += either
        cell['integer'] += integer
        cell['integer_either'] += integer_either
        each.append({'render': r['render'], 'cluster': r['cluster'], 'seconds': r['seconds'], 'edge': r['edge'],
                     'one': one, 'either': either, 'integer': integer, 'integer_either': integer_either})
    out = {k: {kk: (round(vv, 3) if isinstance(vv, float) else vv) for kk, vv in v.items()}
           for k, v in sorted(by.items())}
    keys = ('plays', 'one', 'either', 'integer', 'integer_either')
    out['all'] = {k: round(sum(v[k] for v in by.values()), 3) for k in keys}
    with open(args.out, 'w') as f:
        json.dump({'panel_sha256': digest, 'continuous': out, 'plays_each': each}, f, indent=1, sort_keys=True)
        f.write('\n')
    print(json.dumps(out['all']))


if __name__ == '__main__':
    main()
