"""Bound transfer opportunities on the verified 1050 frame. No candidate output."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys

import passage_inventory as inv


def capacity(rows, of, members, graph):
    edges = defaultdict(set)
    observed = defaultdict(set)
    for row in rows:
        a, b = inv.ends(row, of)
        edges[graph.find(a)].add(frozenset((a, b)))
        observed[a].add(row['query'])
        observed[b].add(row['found'])
    counts = Counter()
    for pairs in edges.values():
        endpoints = set.union(*(set(pair) for pair in pairs))
        counts['families'] += 1
        counts['multi_edge'] += len(pairs) > 1
        counts['represented_multiple'] += any(len(observed[a]) > 1 for a in endpoints)
        counts['linked_multiple'] += any(len(members.get(a, [a])) > 1 for a in endpoints)
        counts['both_multiple'] += any(all(len(members.get(a, [a])) > 1 for a in pair)
                                       for pair in pairs)
        counts['linked_files'] += sum(len(members.get(a, [a])) for a in endpoints)
    return dict(counts)


def inventory(work):
    inv.require(work == inv.WORK and len(inv.DIGESTS) == 23, 'wrong inventory')
    maps = [inv.read(name) for name in (inv.SMALL, inv.LARGE, inv.WIDE)]
    of, members = inv.cluster_map(maps)
    stages, _, kinds, checks = inv.exposure(of, members)
    raw = inv.read(inv.RAW)['pairs']
    replay = inv.inventory(raw, maps, of, stages, kinds)
    latest = stages['relatives']
    inv.require(len(raw) == 17120 and len(latest) == 16117, 'wrong inputs')
    graph = inv.links(maps, of)['all']
    ids = set(graph.parent) | set(of.values()) | latest
    outside = {of.get(p, p) for p in ids | set(of) if not p.startswith(inv.ledger.NAS_PREFIX)}
    blocked = inv.blocked_by(graph, latest | outside | inv.alias_blocks(graph, of, ids))
    counts = {}
    for duration in (20, 30, 35):
        rows = inv.candidates(raw, of, blocked, duration, floor=30)
        seen = {(r['query'], r['found']) for r in rows}
        reciprocal = [r for r in rows if (r['found'], r['query']) in seen]
        for label, selection, n in [('hits30', rows, 10), ('both', reciprocal, 6)]:
            units = inv.units(selection, of, graph)
            inv.require(units == replay['durations'][str(duration)][label]
                        and units['components'] == units['edges'] == n, '1052 mismatch')
            counts[f'{duration}-{label}'] = capacity(selection, of, members, graph)
    return dict(capacity=counts, checks=checks, replay=replay)


if __name__ == '__main__':
    print(json.dumps(inventory(Path(sys.argv[1])), sort_keys=True, indent=2))
