"""1150. Replay file outcomes from paired identify reports, with no audio access."""

import argparse
import json
from collections import defaultdict
from pathlib import Path
from statistics import median

from shared_search import ARMS, RULES, write
from shared_signals import BANDS, HZ, SHARED, SPLITS, START, design, digest, require

PARTIAL = ('before', 'after')


def read(path, expected=None):
    raw = path.read_bytes()
    require(expected is None or digest(raw) == expected, f'digest mismatch: {path}')
    return json.loads(raw)


def evidence(report, rule, members):
    """Expand same_audio and check confidence on segments, never summed play hits."""
    files = defaultdict(list)
    for play in report['plays']:
        assets = [play['asset'], *play['same_audio']]
        require(len(set(assets)) == len(assets) and
                set(assets) <= {f'{m}.wav' for m in members}, 'unexpected file')
        levels = []
        for seg in play['segments']:
            hits, windows = seg['hits'], seg['windows']
            shifted = seg.get('overlapping')
            require((shifted is not None) == (rule == 'shifted'), 'wrong placement')
            strong = hits >= 240 and windows >= 3
            if shifted:
                strong |= shifted['shifted_hits'] >= 240 and shifted['shifted_windows'] >= 3
            require(strong or hits >= 60, 'weak segment')
            require(seg['confidence'] == ('confident' if strong else 'possible'), 'segment level')
            levels.append(strong)
            for asset in assets:
                files[asset[0]].append(seg)
        require(levels and play['confidence'] == ('confident' if any(levels) else 'possible'),
                'play level')
    return files


def original(files):
    return sorted((role, *(s[k] for k in ('start_seconds', 'end_seconds', 'track_start_seconds',
                                          'track_end_seconds', 'speed', 'playback', 'hits', 'windows')))
                  for role, segments in files.items() for s in segments if s['hits'] >= 60)


def outcome(q, arm, files):
    names = {m for m, segments in files.items() if any(
        s['confidence'] == 'confident' for s in segments)}
    target = arm == 'present' and q['source'] == 'a'
    credit = target and 'a' in names
    relatives = names & {'b', 'c'} if q['source'] == 'a' else set()
    other = names - relatives - ({'a'} if credit else set())
    return dict(eligible=target, credit=credit, miss=target and not credit, blank=not names,
                related=sorted(relatives), other=sorted(other), beside=bool(relatives and credit),
                relative_without_source=bool(relatives and target and not credit))


def check_report(report, root, q, arm, rule):
    query = report['query']
    require(report['schema_version'] == 3 and report['library'] == str(root / arm)
            and query['path'] == str(root / 'queries' / (q['key'] + '.wav'))
            and query['duration_seconds'] == q['length'] + 8 and query['start_seconds'] == 0
            and query['playback'] == 'both' and 'under' not in report, 'query or library')
    settings = report['search'].copy()
    phase = ' starting at 0 s or at 5 s' if rule == 'shifted' else ''
    require(settings.pop('confidence') ==
            f'confident: 240 hits in 3 windows{phase}; possible: 60 hits; play=max-segment',
            'search rule')
    return settings


def paired_rows(base, split):
    inputs, outputs = (read(base / name) for name in ('inputs.json', 'outputs.json'))
    require(set(inputs) == set(outputs) == set(map(str, SPLITS[split])), 'wrong split')
    queries = list(design())
    seen = set()
    common = None
    for seed in SPLITS[split]:
        root = base / str(seed)
        plan = read(root / 'design.json', inputs[root.name])
        require(plan['seed'] == seed and plan['queries'] == queries and plan['starts'] == START
                and plan['shared'] == SHARED and plan['band'] == list(BANDS[seed % 3]), 'design')
        hashes = plan['hashes']
        for role in 'bcd':
            require(hashes[f'present/{role}.wav'] == hashes[f'missing/{role}.wav'], 'arm inputs')
        unique = set(hashes.values())
        require(len(unique) == len(queries) + 4 and seen.isdisjoint(unique), 'repeated signal')
        seen.update(unique)
        reports = read(root / 'reports.json', outputs[root.name])
        revisions = {}
        for arm, members in ARMS.items():
            for q in queries:
                pair = {}
                for rule in RULES:
                    name = f"{arm}-{rule}/{q['key']}.json"
                    report = read(root / name, reports.pop(name))
                    settings = check_report(report, root, q, arm, rule)
                    revision = settings.pop('library_revision')
                    require(revisions.setdefault(arm, revision) == revision, 'index changed')
                    if common is None:
                        common = settings
                    require(common == settings, 'search changed')
                    pair[rule] = evidence(report, rule, members)
                require(original(pair['default']) == original(pair['shifted']), 'first grid changed')
                yield dict(seed=seed, arm=arm, spectrum=seed % 3, **q, files=pair['shifted'],
                           **{rule: outcome(q, arm, files) for rule, files in pair.items()})
        require(not reports and len(set(revisions.values())) == 2, 'report count or arm revision')


def group(q):
    return 'partial' if q['kind'] in PARTIAL else q['kind']


def counts(rows, rule):
    outcomes = [r[rule] for r in rows]
    affected = [r for r in rows if r[rule]['related']]
    result = dict(queries=len(rows), families=len({r['seed'] for r in rows}),
                affected=len(affected), affected_families=len({r['seed'] for r in affected}),
                relative_files=sum(len(o['related']) for o in outcomes),
                other_files=sum(len(o['other']) for o in outcomes),
                **{k: sum(o[k] for o in outcomes) for k in
                   ('eligible', 'credit', 'miss', 'blank', 'beside', 'relative_without_source')})
    if rows and rows[0]['kind'] == 'identical':
        result['compatible_files'] = result['relative_files'] + result['credit']
        result['compatible_queries'] = sum(bool(o['credit'] or o['related']) for o in outcomes)
    return result


def changes(rows, left, right):
    gained = lost = added = dropped = newly_affected = 0
    families = set()
    for r in rows:
        a, b = r[left], r[right]
        gained += b['credit'] and not a['credit']
        lost += a['credit'] and not b['credit']
        extra = set(b['related']) - set(a['related'])
        added += len(extra)
        dropped += len(set(a['related']) - set(b['related']))
        newly_affected += bool(b['related']) and not a['related']
        if extra:
            families.add(r['seed'])
    return dict(gained=gained, lost=lost, added=added, dropped=dropped,
                newly_affected=newly_affected, added_families=len(families))


def hits(rows, roles, rule=None):
    values = []
    for r in rows:
        for role in roles:
            segments = [s for s in r['files'].get(role, []) if rule is None
                        or (rule == 'shifted' and s['confidence'] == 'confident')
                        or (s['hits'] >= 240 and s['windows'] >= 3)]
            if segments:
                values.append(max(s['hits'] for s in segments))
    return dict(files=len(values), median=median(values) if values else None,
                maximum=max(values, default=None))


def table(rows):
    return dict(**{rule: counts(rows, rule) for rule in RULES},
                change=changes(rows, 'default', 'shifted'),
                **diagnostics(rows))


def strongest(rows, rule):
    """First maximal original hit count among confident relatives, plus shifted-only gains."""
    best = None
    for row in rows:
        for role in 'bc':
            for seg in row['files'].get(role, []):
                if seg['confidence'] != 'confident':
                    continue
                default = seg['hits'] >= 240 and seg['windows'] >= 3
                if rule == 'default' and not default:
                    continue
                if rule == 'added' and role in row['default']['related']:
                    continue
                if best is None or seg['hits'] > best['segment']['hits']:
                    shared = row['shared_start'] / HZ
                    expected = (row['start'] + START[role] - START['a'] - row['onset']) / HZ
                    best = dict(seed=row['seed'], key=row['key'], arm=row['arm'], role=role,
                                segment=seg, start_from_shared=seg['start_seconds'] - shared,
                                end_from_shared=seg['end_seconds'] - shared,
                                shared_seconds=row['shared_samples'] / HZ,
                                start_error=seg['track_start_seconds'] - seg['start_seconds'] - expected)
    return best


def diagnostics(rows):
    if not rows or rows[0]['kind'] == 'negative':
        return dict(unrelated_hits=hits(rows, 'abcd'))
    details = {}
    if group(rows[0]) == 'partial':
        details = {rule: strongest(rows, rule) for rule in ('default', 'shifted', 'added')}
    return dict(strongest=details, target_hits=hits(rows, 'a'), relative_hits=hits(rows, 'bc'),
                default_relative_hits=hits(rows, 'bc', 'default'),
                shifted_relative_hits=hits(rows, 'bc', 'shifted'))


def paired_changes(rows, arm, rule, factor, first, second):
    fields = ['seed', 'arm', 'length', 'kind', 'join', 'onset']
    fields.remove(factor)
    pairs = defaultdict(dict)
    for row in rows:
        if group(row) == 'partial' and (factor == 'arm' or row['arm'] == arm):
            pair = pairs[tuple(row[k] for k in fields)]
            pair['seed'] = row['seed']
            pair[row[factor]] = row[rule]
    if factor == 'arm':
        # The missing arm has no credit opportunity.
        return {k: v for k, v in changes(pairs.values(), first, second).items()
                if k not in ('gained', 'lost')}
    return changes(pairs.values(), first, second)


def summarize(rows):
    checks = {}
    for rule in RULES:
        positives = [r for r in rows if r['arm'] == 'present' and r['kind'] == 'private'
                     and r['length'] == 24 and r['join'] == 'cut']
        checks[rule + '_positive'] = sum(r[rule]['credit'] for r in positives) >= 46
        checks[rule + '_negative'] = all(not r[rule]['other'] and
            (r['kind'] != 'private' or not r[rule]['related']) for r in rows)
    result = dict(controls=checks)
    controls_pass = all(checks.values())
    for arm in ARMS:
        subset = [r for r in rows if r['arm'] == arm]
        result[arm] = {kind: table([r for r in subset if group(r) == kind])
                       for kind in ('private', 'negative')}
        if controls_pass:
            result[arm]['identical'] = table([r for r in subset if group(r) == 'identical'])
            partial = [r for r in subset if group(r) == 'partial']
            result[arm]['partial'] = table(partial)
            checks[arm + '_informative'] = result[arm]['partial']['default']['affected_families'] >= 8
    if all(checks.values()):
        for arm in ARMS:
            partial = [r for r in rows if r['arm'] == arm and group(r) == 'partial']
            for key in ('kind', 'join', 'length', 'onset', 'spectrum'):
                for value in sorted({r[key] for r in partial}):
                    result[arm][f'{key}-{value}'] = table([r for r in partial if r[key] == value])
            for rule in RULES:
                for factor, first, second in [('join', 'cut', 'fade'), ('join', 'fade', 'blend'),
                                              ('onset', 16000, 55936)]:
                    result[arm][f'{rule}-{first}-{second}'] = paired_changes(
                        rows, arm, rule, factor, first, second)
        result['removal'] = {rule: paired_changes(rows, None, rule, 'arm', 'present', 'missing')
                             for rule in RULES}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('run', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--split', required=True, choices=SPLITS)
    args = parser.parse_args()
    base = args.run.resolve()
    require(read(base / 'versions.json')['split'] == args.split, 'wrong run')
    rows = list(paired_rows(base, args.split))
    result = summarize(rows)
    args.output.mkdir()
    write(args.output / 'rows.json', rows)
    write(args.output / 'tables.json', result)
    print(result['controls'])
    require(all(result['controls'].values()), 'stop: control or informativeness failure')


if __name__ == '__main__':
    main()
