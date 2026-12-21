"""Offline-only checks for 1040. Run in the registered checkout, redirect stdout privately."""

import hashlib
import json
import random
import subprocess
from collections import Counter, defaultdict
from pathlib import Path

import equal_cost as ec
import evidence_bundle as bundle
import nas_panel
import query_ledger as ql
import shared_outcomes as so
import shifted_safety as ss
import window_rules as wr
import window_vote as vote

ROOT = Path(ql.ROOT)
REPO = Path(ql.REPO)
PLANS = ['shared-material-seed-2026-development', 'shared-material-2-seed-2026-development']
BASE = 'work/s142/ws/reports/library-other'
INDEXES = ('everything', 'played left out', 'source left out')
LENGTHS = (11, 15, 20, 22.1, 25, 30, 44.1)
RULES = ('L', 'S', 'D', 'W240', 'V240', 'W187', 'V200')
# Keep the raw second search and recount separate from their unions with L.
ORIGINS = ('second', 'recount')
MAPS = {
    'work/reports/duplicate-clusters.json': '2500e14c9cda4569137486849ef0d6ed0b9382218af34cb57c53963cf1c2d948',
    ec.NAS_CLUSTERS[0]: ec.NAS_CLUSTERS[1],
    'work/s86/clusters/library-wide.json': '5a9cd75bc9314c42cdfea306ab91a18814e9f18d18ef41b79d97ceeb578f6176',
    f'{BASE}/duplicate-clusters.json': 'c4d3da2e7e3720cbf4e79e4f7cf86d71493fc6349af639b323d814656a8b9e4f',
}


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def snapshot():
    require(ql.CLUSTER_FILES == list(MAPS)[:3] and wr.rc.SHARED == PLANS, 'input list changed')
    for path, digest in MAPS.items():
        require(bundle.sha256_file(ROOT / path) == digest, 'duplicate map changed')
    of, _ = ql.load_clusters([ROOT / p for p in ql.CLUSTER_FILES])
    links = {}
    for path, label in [('docs/pair-verdicts.txt', 'different'), ('docs/same-titles.txt', 'same-title')]:
        raw = subprocess.check_output(['git', 'show', 'fa91108f80310f872c931437e9efd4537160db57:' + path],
                                      cwd=REPO)
        require(hashlib.sha256(raw).hexdigest() == ec.SNAPSHOT[path], 'historical label mismatch')
        pairs = []
        for line in raw.decode().splitlines():
            if line.strip() and not line.startswith('#'):
                verdict, a, b = line.split('\t')
                if verdict == label:
                    pairs.append((a, b))
        links[label] = nas_panel.cluster_links(pairs, of)
    return of, links['same-title'], links['different']


def calibration():
    path = ROOT / 'work/s137/cost.json'
    require(bundle.sha256_file(path) == '521fd594e6ebc7e9411abf5c453c49ba7140458570d25c8fb0a431647eda960d',
            'unregistered costs')
    cost = ql.read_json(path)
    families = ec.families()
    require(set(families.values()) == set(cost['family_sizes']), 'different calibration families')
    out = dict(queries=cost['queries'], family_sizes=sorted(cost['family_sizes'].values()))
    for r in ('L', 'L+S', 'L2r', 'W2', 'V3'):
        out[r] = dict(at240=cost['at_240'][r])
        if r != 'L+S':
            m = cost['matched'][r]
            out[r].update(h=m['full'], related=m['cost'], ceiling=m['target'], spread=m['spread'],
                          other=cost['other_at_matched'][r])
    return out, families


def signature(detections, fields):
    return Counter(tuple(d[k] for k in fields) for d in detections)


def passing(record):
    """Sets of files, never pooling hits across candidates or searches."""
    files = {r: set() for r in RULES + ORIGINS}
    for d in record['second']:
        if d['confident']:
            files['second'].add(d['asset'])
    for d in record['first']:
        a = d['asset']
        if d['confident']:
            files['L'].add(a)
        if not d.get('measured'):
            continue
        c = wr.Candidate(d, record)
        if c.today(5) >= 240:
            files['recount'].add(a)
        pooled = c.at(0) + c.at(5)
        distinct = len({i for _, indices in pooled for i in indices})
        for h in (200, 240):
            if len(pooled) >= 3 and distinct >= h:
                files[f'V{h}'].add(a)
        for h in (187, 240):
            if d['windows'] >= 2 and d['hits'] >= h:
                files[f'W{h}'].add(a)
    files['S'] = files['L'] | files['second']
    files['D'] = files['L'] | files['recount']
    return files


def credit(files, groups, first, allowed):
    right = {a for a, group in groups.items() if group in allowed}
    hits = {r: assets & right for r, assets in files.items()}
    detections = [d for d in first if d['asset'] in right]
    reason = 'found'
    if not hits['L']:
        reason = ('none' if not detections else 'hits' if max(d['hits'] for d in detections) < 240
                  else 'windows')
    return dict(found={r for r in hits if hits[r]}, reason=reason,
                saved=any(d.get('measured') for d in detections),
                same_file=bool(hits['second'] & hits['recount']))


def play_rows(context):
    of, titles, different = context
    panel_path, report_path, evidence = (ROOT / p for p in bundle.S137_FRESH)
    digest = bundle.sha256_file(panel_path)
    require(digest == bundle.S137_FRESH_PANEL_SHA256, 'unregistered panel')
    panel, report = ql.read_json(panel_path), ql.read_json(report_path)
    # Check the panel in design order even if the report was reordered.
    order = {c: i for i, c in enumerate(panel['conditions'])}
    queries = report['queries']
    queries.sort(key=lambda q: (q['number'], order[q['condition']]))
    wr.check_report(report, panel, digest)
    remaining = {q['render']: q for q in queries}
    require(len(remaining) == len(queries) == 9000, 'query coverage')
    forbidden = {ql.cluster_of(of, a) for a in panel['excluded']}
    for e in panel['excerpts']:
        for source in (e, e['partner']):
            require(ql.cluster_of(of, source['asset']) == source['cluster'], 'cluster drift')
            if (source.get('arm') or e['arm']) != 'present':
                forbidden.add(source['cluster'])
    rows, checks = {}, Counter()
    with evidence.open() as stream:
        for line in stream:
            rec = json.loads(line)
            q = remaining.pop(rec['label'], None)
            require(q and rec['floor_hits'] == 40, 'missing, repeated or unexpected evidence')
            fields = ('asset', 'hits', 'windows', 'confident')
            require(signature(rec['first'], fields) == signature(q['detections'], fields), 'report mismatch')
            for d in rec['first'] + rec['second']:
                require(d['confident'] == (wr.search_strength(d) >= 240), 'confidence mismatch')
                require(ql.cluster_of(of, d['asset']) not in forbidden, 'excluded detection')
                require(d.get('measured') or d['hits'] < 40, 'missing evidence above floor')
                checks['clamps'] += bool(d.get('clamped'))
                if d.get('measured'):
                    m = d['measured']
                    require(len(m['hit_frames']) == len(m['hit_deviations']), 'incomplete hit list')
            n, bad = wr.check_record(rec)
            require(not bad, 'own-grid replay mismatch')
            checks['replayed'] += n
            if q['arm'] != 'present' or q['condition'] == 'control':
                continue
            e = panel['excerpts'][q['number']]
            match = wr.AMID.fullmatch(q['condition'])
            key = e['cluster'], float(match[1]), match[2]
            require(key not in rows, 'duplicate play')
            groups = {d['asset']: nas_panel.group_of(d['asset'], e, True, of, titles, different)[0]
                      for d in rec['first'] + rec['second']}
            files = passing(rec)
            rows[key] = {mode: credit(files, groups, rec['first'], allowed)
                         for mode, allowed in [('inclusive', 'ab'), ('exact', 'a')]}
    units = {u for u, _, _ in rows}
    require(not remaining and len(units) == 400 and
            set(rows) == {(u, l, edge) for u in units for l in LENGTHS for edge in ('cut', 'fade')},
            'incomplete panel')
    return rows, checks


def rescue(found):
    if 'L' in found:
        return 'ineligible'
    if 'S' in found:
        return 'shared' if 'D' in found else 'search'
    return 'recount' if 'D' in found else 'neither'


def pair(found, a, b):
    if a in found:
        return 'both' if b in found else 'first'
    return 'second' if b in found else 'neither'


def support(events):
    return {name: [len(units), len(set(units))] for name, units in sorted(events.items())}


def bootstrap(by, scale=1, n=10000):
    """Resample whole recording contributions to a ratio of sums."""
    units = [by[k] for k in sorted(by)]
    rng = random.Random(2360)
    values = []
    for _ in range(n):
        num = den = 0
        for _ in units:
            a, b = rng.choice(units)
            num += a
            den += b
        if den:
            values.append(scale * num / den)
    values.sort()
    cut = int(0.025 * len(values))
    return dict(interval=[values[cut], values[-1-cut]] if values else None,
                skipped=n-len(values), targets=len(units))


def sensitivity(by):
    estimates = {}
    for name, lengths in [('primary', LENGTHS[:5]), ('15-25', LENGTHS[1:5]),
                          ('20-25', LENGTHS[2:5]), ('all', LENGTHS)]:
        units = {u: (sum(v[l] for l in lengths), 2 * len(lengths)) for u, v in by.items()}
        diff, count = map(sum, zip(*units.values()))
        estimates[name] = dict(net=diff, plays=count, points=100 * diff / count,
                               **bootstrap(units, scale=100))
    return estimates


def summarize(rows, mode):
    events, cells, origins = defaultdict(list), defaultdict(Counter), defaultdict(list)
    by = defaultdict(Counter)
    paired = defaultdict(list)
    for (unit, length, edge), scores in rows.items():
        score = scores[mode]
        found = score['found']
        outcome = rescue(found)
        events[outcome].append(unit)
        by[unit][outcome] += 1
        by[unit][length] += ('S' in found) - ('V200' in found)
        if outcome != 'ineligible':
            events['miss ' + score['reason']].append(unit)
            if not score['saved']:
                events['unsaved'].append(unit)
            if outcome == 'shared' and score['same_file']:
                events['shared file'].append(unit)
        for rule in found:
            cells[f'{length:g} {edge}'][rule] += 1
            events['all ' + rule].append(unit)
            if length <= 25:
                events['short ' + rule].append(unit)
        if length <= 25:
            by[unit][pair(found, 'S', 'V200')] += 1
            for other in ('V200', 'W187', 'V240', 'W240', 'D'):
                side = pair(found, 'S', other)
                paired[other + ' ' + side].append(unit)
                if other == 'V200':
                    paired[f'{length:g} {side}'].append(unit)
        inc, exact = scores['inclusive']['found'], scores['exact']['found']
        require(exact <= inc, 'exact credit outside inclusive')
        for rule in inc - exact:
            if length <= 25:
                origins[f'{rule} short title only'].append(unit)
            origins[f'{rule} title only'].append(unit)
        origins[rescue(inc) + ' to ' + rescue(exact)].append(unit)
        if length <= 25:
            origins['primary ' + pair(inc, 'S', 'V200') + ' to ' + pair(exact, 'S', 'V200')].append(unit)
    misses = {u: (v['shared'], v['shared'] + v['search']) for u, v in by.items()
              if v['ineligible'] < 14}
    shared = len(events['shared'])
    total = shared + len(events['search'])
    hist = Counter(tuple(v[k] for k in ('shared', 'search', 'recount', 'first', 'second')) for v in by.values())
    result = dict(events=support(events), paired=support(paired), cells=cells,
                  rescued=total, targets=sum(t > 0 for _, t in misses.values()),
                  share=shared / total if total else None, share_boot=bootstrap(misses),
                  differences=sensitivity(by))
    return result, sorted(hist.items()), support(origins)


POLICIES = ('L', 'D', 'W240', 'W187', 'V242+L', 'V242', 'V240', 'V200+L', 'V200')


def accepted(d):
    return {'L': vote.confident_under(d, 'today'),
            'D': vote.confident_under(d, 'shifted-240'),
            'W240': vote.confident_under(d, 'two-windows-240'),
            'W187': d['hits'] >= 187 and d['windows'] >= 2,
            'V242+L': vote.confident_under(d, 'overlapping-242'),
            'V242': vote.p_strength(d) >= 242,
            'V240': vote.p_strength(d) >= 240,
            'V200+L': vote.confident_under(d, 'overlapping-200'),
            'V200': vote.p_strength(d) >= 200}


def result_map(report, plan, index=None):
    scenarios = {s['name']: s for s in plan['scenarios']}
    require(report['blend_partner'] == plan['blend_partner'] and
            {s['name']: s for s in report['scenarios']} == scenarios, 'scenario mismatch')
    results = {}
    for r in report['results']:
        m = ss.NAME.fullmatch(r['query'])
        require(m and m['scenario'] == r['scenario'] and not r.get('error')
                and r['kind'] == 'silence-led' and (not index or r['index'] == index), 'invalid result')
        key = r['scenario'], int(m['length']), r['index'], int(m['offset'])
        require(key not in results, 'duplicate result')
        results[key] = r
    return results


def expected_keys(plan, baseline, run_cluster):
    # The reports witness which alternative copies were indexed. We cannot inspect the index.
    alternates = {s for s, _, index, _ in baseline if index == 'source left out'}
    expected = {}
    for s in plan['scenarios']:
        name = s['name']
        played = set(run_cluster(s['played'])) | set(s['played_recording'])
        indexes = {'everything': set(), 'played left out': played}
        if name in alternates:
            require(played - {s['played']}, 'alternate without another copy')
            indexes['source left out'] = {s['played']}
        start = s['passage_start_seconds']
        cuts = {min(length, s['passage_end_seconds'] - start) for length in (10, 20, 30)}
        for cut in cuts:
            for index, omitted in indexes.items():
                for offset in range(10):
                    key = name, round(cut), index, offset
                    require(key not in expected, 'ambiguous cut label')
                    expected[key] = start, cut + offset, omitted
    return expected


def development_versions(scenarios, family):
    """Prove membership only from recordings in the development directions (1041)."""
    members = defaultdict(set)
    origins = defaultdict(set)
    own = {}
    for s in scenarios:
        name = s['name']
        # shared_panel.freeze appends a direction number to the family name.
        source, suffix = name.rsplit('-', 1)
        require(suffix.isdigit(), 'unexpected direction name')
        origins[family[name]].add(source)
        own[name] = set(s['played_recording']) | set(s['related_recording'])
        members[family[name]].update(own[name])
    require(all(len(sources) == 1 for sources in origins.values()), 'component crosses families')
    return {name: members[family[name]] - files for name, files in own.items()}


def stress_rows(plan, base, runs, cluster, run_cluster, family):
    baseline = result_map(base, plan)
    expected = expected_keys(plan, baseline, run_cluster)
    require(expected.keys() == baseline.keys(), 'offset or index coverage')
    roles = ss.Roles(base, plan if 'families' in plan else {'families': []}, cluster, run_cluster)
    scenarios = {s['name']: s for s in plan['scenarios']}
    versions = {} if roles.panel else development_versions(plan['scenarios'], family)
    selected = {name: set() for name in POLICIES}
    labels = {}
    fields = ('asset', 'hits', 'windows', 'start_seconds', 'end_seconds', 'speed', 'role')
    require(Counter(i for i, _ in runs) == Counter(INDEXES), 'missing or repeated index')
    for index, report in runs:
        current = result_map(report, plan, index)
        require(current.keys() == {k for k in baseline if k[2] == index}, 'run coverage')
        for k, r in current.items():
            old = baseline[k]
            start, seconds, omitted = expected[k]
            for row in (old, r):
                require(row['start_seconds'] == start and abs(row['seconds'] - seconds) < 1e-8 and
                        set(row['left_out']) == omitted, 'cut or leave-out mismatch')
            require(signature(old['detections'], fields) == signature(r['detections'], fields),
                    'changed first grid')
            require(all((d['level'] == 'confident') == (wr.search_strength(d) >= 240)
                        for d in old['detections']), 'baseline level mismatch')
            for d in r['detections']:
                a = d['asset']
                require(a not in omitted, 'excluded file detected')
                require(roles.harness(scenarios[k[0]], a) == d['role'], 'role mismatch')
                role = (roles.of(k[0], d) if roles.panel else so.reroled(d, roles.recordings[k[0]]))
                if role == 'other' and not roles.panel:
                    role = 'version' if a in versions[k[0]] else 'unknown'
                labels[k, a] = role
                passes = accepted(d)
                require(passes['D'] == (d['level'] == 'confident'), 'run level mismatch')
                for rule, ok in passes.items():
                    if ok:
                        selected[rule].add((k, a))
    return selected, labels, baseline


def stress_counts(selected, labels, baseline, family, played):
    results = set(baseline)
    held = {k for k in results if k[2] in ss.HOLDS_PLAYED}
    wrong, right, partners = {}, {}, {}
    for name, keys in selected.items():
        wrong[name] = {p for p in keys if labels[p] not in ('played', 'partner')}
        right[name] = {k for k, f in keys if labels[k, f] == 'played' and k in held}
        partners[name] = {p for p in keys if labels[p] == 'partner'}

    def coverage(keys):
        return len({family[k[0]] for k, _ in keys})

    def passage_files(keys):
        return {(k[:3], f) for k, f in keys}

    def passages(keys):
        return {k[:3] for k, _ in keys}

    counts, opportunities = {}, {}
    for name, keys in wrong.items():
        added = keys - wrong['L']
        new = passages(keys) - passages(wrong['L'])
        new_files = passage_files(keys) - passage_files(wrong['L'])
        roles = {labels[k, f] for k, f in added if (k[:3], f) in new_files}
        n2 = not (partners[name] - partners['L'] or 'other' in roles)
        if n2 and 'unknown' in roles:
            n2 = None
        errors = {k for k, _ in keys}
        counts[name] = dict(pairs=len(keys), results_wrong=len(errors), passages=len(passages(keys)),
                            passage_files=len(passage_files(keys)), new_files=len(new_files),
                            recording_files=len({(played[k[0]], f) for k, f in keys}),
                            families=coverage(keys), additions=len(added), added_families=coverage(added),
                            added_roles=Counter(labels[p] for p in added), drops=len(wrong['L'] - keys),
                            new_passages=len(new), new_cuts=len({p[:2] for p in new}),
                            new_lengths=Counter(p[1] for p in new), new_families=len({family[p[0]] for p in new}),
                            partner=len(partners[name]), right=len(right[name]),
                            gained=len(right[name]-right['L']), lost=len(right['L']-right[name]),
                            N=[not new, n2, len(added) * 50 <= len(results)])
        cells = defaultdict(Counter)
        for k in results:
            event = ('both' if k in errors else 'true') if k in right[name] else (
                'wrong' if k in errors else 'neither')
            cells[f'{k[1]} {k[2]}'][event] += 1
        opportunities[name] = cells
    comparisons = {}
    for a, b in [('L', 'D'), ('L', 'W240'), ('L', 'V242+L'), ('W240', 'V242+L'),
                 ('W240', 'W187'), ('V242', 'V242+L'), ('V242+L', 'V240'),
                 ('V240', 'V200'), ('V242+L', 'V200'), ('V200', 'V200+L'), ('W187', 'V200')]:
        comparisons[f'{a} {b}'] = [[len(table[a]-table[b]), len(table[b]-table[a])]
                                    for table in (selected, wrong, right)]
    summary = dict(results=len(results), held=len(held), families=len(set(family[k[0]] for k in results)),
                   recordings=len(set(played[k[0]] for k in results)),
                   cuts=Counter(f'{l} {i}' for _, l, i, o in results if o == 0),
                   counts=counts, differences=comparisons)
    return summary, opportunities


def stress(name, family):
    plan = ql.read_json(REPO / 'docs/panels' / (name + '.json'))
    filename = name + '-silence-offsets.json'
    base = ql.read_json(ROOT / BASE / filename)
    runs = [(index, ql.read_json(ROOT / 'work/s148' / ('wv-' + index.replace(' ', '-')) /
                                 'reports/library-other/variant-shifted-240' / filename)) for index in INDEXES]
    rows = stress_rows(plan, base, runs, so.clusters_of(ROOT / ec.NAS_CLUSTERS[0]),
                       so.clusters_of(ROOT / BASE / 'duplicate-clusters.json'), family)
    return stress_counts(*rows, family, {s['name']: s['played'] for s in plan['scenarios']})


def historical_checks(report):
    """Keep the original comparison separate from the new readings."""
    inc = report['inclusive']
    primary = inc['differences']['primary']
    events = inc['events']
    checks = {
        '0794 misses': [events['miss ' + k][0] for k in ('none', 'hits', 'windows')] == [111, 246, 1225],
        '0794 D4': (inc['rescued'], inc['targets'], events['shared'][0], events['search'][0],
                    events['recount'][0], events['unsaved'][0]) == (476, 262, 469, 7, 10, 113),
        '0794 D4 interval': (inc['share_boot']['targets'] == 400 and not inc['share_boot']['skipped']
                             and [round(x, 3) for x in inc['share_boot']['interval']] == [.974, .996]),
        '0794 primary': (events['short S'][0] == 2894 and events['short V200'][0] == 3772
                         and inc['paired']['V200 first'][0] == 1 and inc['paired']['V200 second'] == [879, 397]
                         and primary['points'] == -21.95
                         and [round(x, 2) for x in primary['interval']] == [-22.68, -21.18]),
        '0794 net by duration': [sum(c.get('V200', 0) - c.get('S', 0) for k, c in inc['cells'].items()
                                     if k.startswith(l + ' ')) for l in ('11', '15')] == [558, 316],
    }
    for i, (n, held, cuts, alt) in enumerate([(1120, 660, 46, 20), (760, 470, 29, 18)]):
        p = report[f'panel{i+1}']
        checks[f'0830 panel {i+1}'] = (p['results'] == n and p['held'] == held and
            [sum(v for k, v in p['cuts'].items() if k.endswith(idx)) for idx in INDEXES] == [cuts, cuts, alt])
        for r, pairs, true, passages, files in [('L', 169, (388, 286), 18, 20), ('D', 175, (414, 306), 18, 20),
                                                ('W240', 204, (573, 389), 22, 24),
                                                ('V242+L', 204, (573, 389), 22, 24)]:
            row = p['counts'][r]
            ok = i == 1 or pairs < 204
            checks[f'0905 panel {i+1} {r}'] = (
                row['pairs'] == (0 if i else pairs) and row['right'] == true[i]
                and row['passages'] == (0 if i else passages) and row['passage_files'] == (0 if i else files)
                and not row['drops'] and not row['lost'] and row['N'] == [ok, True, ok])
    p = report['panel1']
    for high, low in [('W240', 'W187'), ('V242+L', 'V200')]:
        checks[f'floor {low}'] = (p['counts']['L']['pairs'] == 169 and p['counts'][high]['pairs'] == 204
                                  and p['differences'][high + ' ' + low][1][0] == 0)
    return checks


def main():
    context = snapshot()
    costs, family = calibration()
    rows, checks = play_rows(context)
    report = dict(costs=costs, checks=checks)
    private = {}
    for mode in ('inclusive', 'exact'):
        report[mode], private[mode], report['transitions'] = summarize(rows, mode)
    for i, name in enumerate(PLANS, 1):
        report[f'panel{i}'], private[f'panel{i}'] = stress(name, family)
    with (ROOT / 'work/s172/distributions.json').open('w') as stream:
        json.dump(private, stream, sort_keys=True)
    report['verification'] = historical_checks(report)
    print(json.dumps(report, sort_keys=True, indent=2))
    require(all(report['verification'].values()), 'historical or nesting discrepancy, inspect verification')


if __name__ == '__main__':
    main()
