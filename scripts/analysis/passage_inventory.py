"""1050. Offline inventory of detector-selected leads. No default data access."""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
import math
from pathlib import Path
import subprocess
import unicodedata

import query_ledger as ledger

WORK = Path('/home/razorjack/Projects/opensource/gunfinger/work')
OUT = WORK / 's174'
SMALL = 'reports/duplicate-clusters.json'
LARGE = 'reports/library-nas-dnb-peaks/duplicate-clusters.json'
WIDE = 's86/clusters/library-wide.json'
RAW = 's86/clusters/library-wide.pairs.json'
EXT = 's153/panels/s153-ledger-extension.json'

# Map digests from 1040, arms from 0940. Pin the remaining local snapshots here.
DIGESTS = {
    SMALL: '2500e14c9cda4569137486849ef0d6ed0b9382218af34cb57c53963cf1c2d948',
    LARGE: '4c2c8d4f4336063c9fff9fb6da00e4cbf20add540da14aca52c47e1c9e8998e4',
    WIDE: '5a9cd75bc9314c42cdfea306ab91a18814e9f18d18ef41b79d97ceeb578f6176',
    RAW: 'fe2a3ba9b8a4c992b93a2cc764f4bb655cad9ec8ea8bab0daca0b912aa1931c8',
    's151/ledger/ledger.json': 'bed5e3be8cc928adfeb4fe95bb18357e5a0db60bfdc5ee28de7d359a03834811',
    's151/ledger/summary.json': '33b51dcaa159349fdc5c1f00092cefbee217a1f886c8231e0def1e6958d1eb89',
    's153/ledger/ledger.json': '752047ad5969d6f720ea41ab1948c9aa94830d3c41c2cc7280f44af7fb1de0d4',
    's153/ledger/summary.json': 'ec8cedc439e1ac79665dac0ecfe7dfcc3b167dba780014b0298ecfd12b2fb926',
    EXT: '509c9b05a212da09290d3239f316706884b3079d42b0d08f84f4529631b351a2',
    's153/panels/s153-panel-seed-1532-c1-absent.json': 'e9fde6dfcb32633c9a714ea90f088a79fc519100e48faa1530e7c8c813768c01',
    's153/panels/s153-panel-seed-1532-c1-present.json': 'f3bb9426e155028ee72ee761e9ebac0be42949dfa94c37ec352d527396e721c2',
    's153/panels/s153-panel-seed-1532-c2-absent.json': 'f007363431b966c53d681f76a0f4a52c6d22b572ced848e845fbf42e647da887',
    's153/panels/s153-panel-seed-1532-c2-present.json': '15ad3483ab3d3bc6875670ad5c3c4d0ec38bbd631ff72c573e2324e11eb5b188',
    's153/panels/s153-panel-seed-1532-c3-absent.json': 'ca6bced119537f81ede6a776c647380a9c83e3409377b0bda737c4af860dee7d',
    's153/panels/s153-panel-seed-1532-c3-present.json': 'e9e5c9c923b00b7b7e04c40d66e7947e68eda9315bb1690fa57de2dbaeeeca5b',
    's153/panels/s153-panel-seed-1532-c4-absent.json': '15fab2c1484dd3afdf35151c651e16bd2ecc35ca216bfe237d2d9b8c0310b0f3',
    's153/panels/s153-panel-seed-1532-c4-present.json': '222130b97063390529b66157734ddaab22af27458aa8d48d29ace5d9371c23f9',
    's153/panels/s153-panel-seed-1532-c5-absent.json': 'e38ba78868cba370486fba86f6e55f8e43ec737b0f108939da82ff6fa0aca71b',
    's153/panels/s153-panel-seed-1532-c5-present.json': 'bcb8921aab6b2c44cd5fabe33c6ea648e40243ed6bab52a9ecba3d8534bf0415',
    's153/panels/s153-panel-seed-1532-c6-absent.json': 'a0d55532e04d17f6914ccc58ae362c2009f2c2858cfaaa72622cce7c41422b65',
    's153/panels/s153-panel-seed-1532-c6-present.json': 'cbde853598ba4f617a1c88d1d78c026e28cfb87ff5b917e617d35fbf412491b6',
    's153/panels/s153-panel-seed-1532-c7-absent.json': 'a01875cf74ddbfc08607fd77951bd2a13bb4a6fe9dafd225bd6186897237f249',
    's153/panels/s153-panel-seed-1532-c7-present.json': 'e145334ee52bb9964702c45f64076f1f95aae7cef3474e0fd57ac21fffff2c21',
}


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def read(name):
    expected = DIGESTS[name]
    data = (WORK / name).read_bytes()
    require(hashlib.sha256(data).hexdigest() == expected, f'check snapshot {name}')
    return json.loads(data)


def cluster_map(maps):
    uf = ledger.Clusters()
    for data in maps:
        for group in data['duplicates']:
            for path in group:
                uf.union(group[0], path)
    members = uf.groups()
    return {path: c for c, group in members.items() for path in group}, members


def snapshot(session, expected, of, members):
    data = read(f's{session}/ledger/ledger.json')
    summary = read(f's{session}/ledger/summary.json')
    require(len(data) == summary['exposed_clusters'] == expected
            and set(summary['exposed_cluster_ids']) == data.keys(), 'ledger mismatch')
    require(all(of.get(c, c) == c and e['members'] == len(members.get(c, [c]))
                for c, e in data.items()), 'cluster identifiers changed')
    # Never retain examples, split assignments, answers or file lists from the ledger.
    by_kind = defaultdict(set)
    draws = defaultdict(set)
    for c, entry in data.items():
        for e in entry['exposures']:
            by_kind[e['kind']].add(c)
            if e['kind'] == 'nas panel' and e['key'] == 'excerpts':
                for n in (137, 146, 151):
                    if e['source'].startswith(f'work/s{n}/panels/'):
                        draws[n].add(c)
    require({k: len(v) for k, v in by_kind.items()} == summary['by_kind']
            and all(by_kind[k] for k in ('shared panel', 'recall panel', 'dev manifest',
                                         'corpus', 'same-title', 'verdict', 'nas panel')),
            'missing exposure sources')
    return set(data), by_kind, draws


def roles(panel, of, members):
    def checked(e):
        c = e['cluster']
        require(of.get(e['asset'], e['asset']) == c
                and e['cluster_members'] == members.get(c, [c]), 'stale draw map')
        return c

    return [(checked(e), checked(e['partner']), frozenset(e['relatives']))
            for e in panel['excerpts']]


def check_extension(rows, extension, of):
    expected = Counter()
    for c, partner, relatives in rows:
        expected['present', c, relatives] += 1
        expected['surrounding', partner, frozenset()] += 1
    actual = Counter()
    for e in extension['excerpts']:
        c = e['cluster']
        require(of.get(e['asset'], e['asset']) == c, 'stale extension')
        actual[e['arm'], c, frozenset(e['relations'])] += 1
    require(actual == expected, 'extension does not cover the draw')


def exposure(of, members):
    old, _, prior = snapshot(151, 9388, of, members)
    new, kinds, draws = snapshot(153, 12388, of, members)
    require(old <= new and new - old == draws[151] and len(prior[137]) >= 600
            and len(prior[146]) >= 300 and prior[137] == draws[137]
            and prior[146] == draws[146], 'check earlier panel coverage')
    rows = []
    for chunk in range(1, 8):
        stem = f's153/panels/s153-panel-seed-1532-c{chunk}'
        present = roles(read(stem + '-present.json'), of, members)
        require(len(present) == 200 and present == roles(read(stem + '-absent.json'), of, members),
                'inconsistent draw')
        rows.extend(present)
    check_extension(rows, read(EXT), of)
    played = {c for c, _, _ in rows}
    partners = {s for _, s, _ in rows}
    relatives = {r for _, _, rs in rows for r in rs}
    require(len(played) == len(partners) == 1400 and len(relatives) == 1898
            and sum(len(rs) for _, _, rs in rows) == 1905 and all(rs for _, _, rs in rows)
            and all(of.get(c, c) == c for c in relatives)
            and not (played & partners or (played | partners) & (new | relatives)),
            'unexpected role counts or overlap')
    stages = {'151': old, '153': new, 'played': new | played,
              'partners': new | played | partners, 'relatives': new | played | partners | relatives}
    overlay = {'played': sorted(played), 'partners': sorted(partners), 'relatives': sorted(relatives)}
    checks = {'137': len(prior[137]), '146': len(prior[146]), '151': len(draws[151]),
              'prior_relatives': len(relatives & new), 'links': sum(len(rs) for _, _, rs in rows),
              'roles': {k: len(v) for k, v in overlay.items()},
              'skipped_paths': [len(read(f's{n}/ledger/summary.json')['not_library_paths_skipped'])
                                for n in (151, 153)]}
    return stages, overlay, kinds, checks


def ends(p, of):
    return tuple(of.get(p[k], p[k]) for k in ('query', 'found'))


def measured(p):
    return not p['same_recording'] and p['coverage'] >= .40


def span(p, clocks):
    values = []
    for side in clocks:
        start, end = (p.get(f'{side}_{key}_seconds') for key in ('start', 'end'))
        if not all(isinstance(t, (int, float)) and math.isfinite(t) for t in (start, end)) or end <= start:
            return None
        values.append(end - start)
    return min(values)


BOTH = ('query', 'found')
DURATIONS = (10, 15, 20, 25, 30, 31.2, 35)


def links(maps, of):
    """Build components before excluding endpoints, even through non-candidates."""
    graphs = {name: ledger.Clusters() for name in ('measured', '0297', 'all')}
    for data in maps:
        for p in data['pairs']:
            a, b = ends(p, of)
            if a == b:
                continue
            if data is maps[-1] and measured(p):
                graphs['measured'].union(a, b)
            if p['coverage'] >= .20 and p['hits'] >= 30:
                graphs['0297'].union(a, b)
            graphs['all'].union(a, b)
    return graphs


def alias_blocks(graph, of, ids):
    # Also block possible corpus/NAS copies with matching basenames. Never give credit.
    names = {}
    collisions = set()
    for path in sorted(set(of) | ids):
        key = unicodedata.normalize('NFC', path.rsplit('/', 1)[-1].casefold())
        c = of.get(path, path)
        other = names.setdefault(key, c)
        if c != other:
            collisions.update((c, other))
            graph.union(c, other)
    return collisions


def candidates(raw, of, blocked, seconds=20, clocks=BOTH, floor=0):
    out = []
    for p in raw:
        a, b = ends(p, of)
        if a == b or a in blocked or b in blocked or p['same_recording'] or p['hits'] < floor:
            continue
        length = span(p, clocks)
        if length is not None and length >= seconds:
            out.append(p)
    return out


def units(rows, of, graph):
    files, clusters, pairs, edges, components = set(), set(), set(), set(), set()
    for p in rows:
        files.update((p['query'], p['found']))
        pairs.add(frozenset((p['query'], p['found'])))
        a, b = ends(p, of)
        clusters.update((a, b))
        edges.add(frozenset((a, b)))
        require(graph.find(a) == graph.find(b), 'unconnected candidate')
        components.add(graph.find(a))
    return dict(rows=len(rows), files=len(files), file_pairs=len(pairs), clusters=len(clusters),
                edges=len(edges), components=len(components))


def blocked_by(graph, exposed):
    roots = {graph.find(c) for c in exposed}
    return {c for c in graph.parent if graph.find(c) in roots}


def signature(p):
    def time(key):
        value = p.get(key)
        return value if isinstance(value, (int, float)) and math.isfinite(value) else None

    return (p['query'], p['found'], p['hits'], p['coverage'], p['speed'],
            *(time(f'{side}_{key}_seconds') for side in BOTH for key in ('start', 'end')))


def check_measurements(raw, wide):
    by_key = {(p['query'], p['found']): p for p in raw}
    require(len(by_key) == len(raw) == len(wide), 'repeated or missing raw direction')
    changes = Counter()
    for clustered in wide:
        source = by_key.pop((clustered['query'], clustered['found']), None)
        require(source is not None and source['hits'] == clustered['hits'], '0295 direction or hits')
        require(all(type(v) in (float, int) and math.isfinite(v)
                    for row in (source, clustered) for v in (row['coverage'], row['speed'])),
                'invalid coverage or speed')
        # 0295 reloaded and serialized the pairs. Permit adjacent doubles only
        # when both representations give exactly the same eligibility decisions.
        for key, x, y in zip(('coverage', 'speed', 'q_start', 'q_end', 'f_start', 'f_end'),
                             signature(source)[3:], signature(clustered)[3:], strict=True):
            if x != y:
                require(x is not None and y is not None and math.isfinite(x) and math.isfinite(y)
                        and math.nextafter(x, y) == y, '0295 measurements disagree')
                changes[key] += 1
        for threshold in (.20, .40, .80):
            require((source['coverage'] >= threshold) == (clustered['coverage'] >= threshold),
                    '0295 coverage crosses a threshold')
        for clocks in (BOTH, ['query'], ['found']):
            left, right = span(source, clocks), span(clustered, clocks)
            require((left is None) == (right is None), '0295 validity changed')
            if left is not None:
                require(all((left >= t) == (right >= t) for t in DURATIONS),
                        '0295 duration crosses a threshold')
    return dict(changes)


def inventory(raw, maps, of, stages, kinds):
    wide = maps[-1]['pairs']
    changes = check_measurements(raw, wide)
    require(all(p['coverage'] >= .20 and p['same_recording'] == (p['coverage'] >= .80)
                for p in raw), 'unexpected raw coverage')
    graphs = links(maps, of)
    graph = graphs['all']
    latest = stages['relatives']
    ids = set(graph.parent) | set(of.values()) | latest
    cross = [p for p in raw if len(set(ends(p, of))) == 2]
    control = {'adjacent': changes, 'rows': len(raw), 'within': len(raw) - len(cross), 'cross': len(cross),
               'cross_same': sum(p['same_recording'] for p in cross),
               'missing': sum(span(p, BOTH) is None for p in cross)}
    measured_edges = {frozenset(ends(p, of)) for p in wide if measured(p)
                      and len(set(ends(p, of))) == 2}
    linked = set(graphs['measured'].parent)
    # Exposure kinds give an envelope without decoding any judgments.
    envelope = linked | kinds['same-title'] | kinds['verdict']
    control.update(measured=len(linked), envelope=len(envelope),
                   title_provenance=len(kinds['same-title']), verdict_provenance=len(kinds['verdict']))
    result = {'control': control, 'stages': {}, 'durations': {}, 'variants': {}}
    for key, exposed in stages.items():
        rows = candidates(cross, of, exposed)
        edges = {frozenset(ends(p, of)) for p in rows}
        overlap = dict(measured_edges=len(edges & measured_edges),
                       touch_measured=sum(bool(e & linked) for e in edges),
                       outside_envelope=sum(not e & envelope for e in edges))
        family = blocked_by(graph, exposed)
        result['stages'][key] = dict(exposed=len(exposed), linked_outside=len(linked - exposed),
                                     envelope_outside=len(envelope - exposed),
                                     overlap=overlap, direct=units(rows, of, graph),
                                     whole=units(candidates(cross, of, family), of, graph))
    for key in ('151', 'relatives'):
        exposed = stages[key]
        variants = result['variants'][key] = {}
        for side in BOTH:
            variants[side] = units(candidates(cross, of, exposed, clocks=[side]), of, graph)
        rows = candidates(cross, of, exposed)
        variants['coverage40'] = units([p for p in rows if measured(p)], of, graph)
        variants['hits30'] = units(candidates(cross, of, exposed, floor=30), of, graph)
        for name, g in graphs.items():
            variants[name] = units(candidates(cross, of, blocked_by(g, exposed)), of, graph)
    # Any member lacking an unambiguous library-only key disqualifies its component.
    unknown = {of.get(path, path) for path in ids | set(of) if not path.startswith(ledger.NAS_PREFIX)}
    eligible = candidates(cross, of, blocked_by(graph, latest))
    outside = blocked_by(graph, unknown)
    collisions = alias_blocks(graph, of, ids)
    aliases = blocked_by(graph, collisions)
    blocked = blocked_by(graph, latest | collisions | unknown)
    result['quarantine'] = {
        label: units([p for p in eligible if ends(p, of)[0] in affected], of, graph)
        for label, affected in [('namespace', outside), ('alias', aliases), ('both', outside & aliases)]
    }
    control.update(alias_clusters=len(collisions), outside_namespace=len(unknown - latest))
    for seconds in DURATIONS:
        rows = candidates(cross, of, blocked, seconds)
        strong = candidates(cross, of, blocked, seconds, floor=30)
        directions = {(p['query'], p['found']) for p in strong}
        reciprocal = [p for p in strong if (p['found'], p['query']) in directions]
        result['durations'][str(seconds)] = {k: units(v, of, graph) for k, v in
                                             [('all', rows), ('hits30', strong), ('both', reciprocal)]}
    return result


def check_registration(marker, head):
    require(marker.read_text().strip() == head, 'check out the registered revision')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--inventory', action='store_true', required=True)
    parser.parse_args()
    head = subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()
    check_registration(OUT / 'REGISTERED', head)
    subprocess.run(['git', 'diff', '--quiet', 'HEAD', '--', 'scripts/analysis/passage_inventory.py',
                    'scripts/analysis/query_ledger.py', 'docs/experiments/1050-passage-inventory.md',
                    'docs/experiments/1051-passage-measurements.md'],
                   check=True)
    maps = [read(name) for name in (SMALL, LARGE, WIDE)]
    of, members = cluster_map(maps)
    stages, overlay, kinds, checks = exposure(of, members)
    raw = read(RAW)['pairs']
    require(len(raw) == 17120, 'wrong 0295 row count')
    result = inventory(raw, maps, of, stages, kinds)
    result['checks'] = checks
    for name, value in [('exclusions', {'inputs': DIGESTS, 'add_to_153': overlay}),
                        ('aggregate', result)]:
        with (OUT / f'{name}.json').open('x') as out:
            json.dump(value, out, sort_keys=True, indent=2)
            out.write('\n')


if __name__ == '__main__':
    main()
