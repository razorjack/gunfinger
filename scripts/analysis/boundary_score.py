"""1220. Verify the frozen edge group before joining hits to the design."""

from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import boundary_hits as trace
import boundary_run as study
import cue_placement_score as prior
from boundary_run import (ARMS, SEEDS, SIDES, SLOTS, GROUP, PINS, checked, cue, data, digest,
                          key, previous, require, safe, synth, write)


def frozen(base, dest, pin):
    old = base.parent / 's198'
    expected = ''.join(f'{sha}  {old / name}\n' for name, sha in PINS.items())
    require(data(old / 'results.sha256').decode() == expected, '1210 digest list')
    saved = checked(old / 'run/frozen.json', PINS['run/frozen.json'])
    require(saved['inputs'] == PINS['run/inputs.json'], '1210 provenance')
    evidence = checked(dest / 'frozen.json', pin)
    record = checked(dest / 'inputs.json', evidence['inputs'])
    inputs = study.inputs(base.parent)
    require(record['registration'] + '\n' == data(base / 'REGISTERED').decode()
            and record['inputs'] == inputs and set(evidence['outputs']) == set(inputs),
            'observation provenance')
    for k in inputs:
        hashes = previous.reports(dest / k)
        hashes['cli.log'] = digest(data(dest / k / 'cli.log'))
        require(hashes == evidence['outputs'][k], 'changed observation')
    return old, saved['outputs'], evidence['outputs']


def normalized(report, revision, root, slot, j):
    require(report.pop('library') == str(root / slot)
            and report['query'].pop('path') == str(root / 'queries' / f'{j:02}.wav')
            and report['search'].pop('library_revision') == revision, 'report identity')
    del report['query']['source']['modified_nanos']
    return report


def replay(root, hashes, old, historical, side, settings, stats):
    raw = data(root / 'cli.log')
    require(digest(raw) == hashes['cli.log'], 'trace digest')
    stream = trace.events(raw)
    for arm, members in ARMS.items():
        slot = SLOTS[arm]
        name = slot + '.json'
        rev = prior.catalogue(root, arm, hashes)
        old_rev = prior.catalogue(old, arm, historical)
        require(checked(root / name, hashes[name])['stats'] ==
                checked(old / name, historical[name])['stats'], 'catalogue statistics')
        for rule in prior.RULES:
            for j in range(18):
                path = f'{slot}-{rule}/{j:02}.json'
                report = checked(root / path, hashes[path])
                saved = checked(old / path, historical[path])
                fits = trace.query(stream, root / 'queries' / f'{j:02}.wav', rule == 'shifted',
                                   report['plays'], stats[rule])
                require(normalized(report, rev, root, slot, j) ==
                        normalized(saved, old_rev, old, slot, j), '1210 report mismatch')
                if rule == 'shifted':
                    kind, join, phase = list(cue.queries(side, GROUP))[j]
                    row = prior.read_pair(root, hashes, arm, j, 36, kind, rev, settings)
                    by_role = {m: fits.get(f'{i}.wav', []) for i, m in enumerate(members)}
                    yield (kind, join, phase, arm), row, by_role
    require(next(stream, None) is None, 'extra trace')


def collect(dest, pin):
    base = study.scope(dest)
    old, historical, frozen_groups = frozen(base, dest, pin)
    first = key(SEEDS[0], SIDES[0])
    path = '1-default/00.json'
    settings = checked(old / 'run' / first / path, historical[first][path])['search']
    settings.pop('confidence')
    settings.pop('library_revision')
    rows, fits = {}, {}
    stats = {r: Counter() for r in prior.RULES}
    for seed, side in product(SEEDS, SIDES):
        k = key(seed, side)
        for suffix, row, by_role in replay(dest / k, frozen_groups[k], old / 'run' / k,
                                           historical[k], side, settings, stats):
            case = (seed, side, *suffix)
            require(case not in rows, 'duplicate case')
            rows[case], fits[case] = row, by_role
    require(len(rows) == 24*2*18*2, 'case count')
    original = checked(old / 'result.json', PINS['result.json'])
    comparison = prior.summarize(rows)
    require(all(v == original[k] for k, v in comparison.items()), '1212 totals')
    for side, hop, rule in product(SIDES, (187, 188), prior.RULES):
        require(sum(rows[s, side, 'private', 'cut', (36, hop), 'present'][rule]['credit']
                    for s in SEEDS) >= 23, 'positive control')
    stats['historical_cells'] = len(comparison)
    return rows, fits, stats


def describe(fit, side, hop):
    edge = hop * trace.HOP + 12*synth.HZ
    window = 1 if side == 'before' else 2
    ids = fit.second.get(window, set())
    hits = [fit.hits[i] for i in sorted(ids)]
    anchors = {h.anchor for h in hits}
    crossing = [h for h in hits if h.anchor.crosses(edge)]
    reduced = fit.select(1, exclude=edge)
    return dict(
        lines={w: len(run) for w, run in fit.second.items()},
        reduced_lines={w: len(run) for w, run in reduced.items()},
        original=list(trace.totals(fit.first)),
        shifted=list(trace.totals(fit.second)), kept=len(ids),
        anchors=len(anchors), frames=len({p.start for p in anchors}),
        pairs=len({(h.anchor.index, h.target.index) for h in hits}),
        targets=len({h.target.index for h in hits}),
        shared_ids=len(ids & trace.entries(fit.first)),
        crossing=len(crossing), crossing_anchors=len({h.anchor for h in crossing}),
        target_inside=sum(edge <= h.target.sample < edge + 12*synth.HZ
                          if side == 'before' else edge - 12*synth.HZ <= h.target.sample < edge
                          for h in hits),
        shifts_bin=sum(int((h.anchor.start + 5*synth.HZ)/(10*synth.HZ)) != window for h in hits),
        span=[fit.start, fit.end], speed=fit.speed, hop=fit.hop, playback=fit.playback,
        times=sorted({p.sample - edge for p in anchors}),
        supports=sorted({(p.start - edge, p.end - edge) for p in anchors}),
        reduced=list(trace.totals(reduced)), reduced_pass=trace.passes(reduced),
        reduced_line=len(reduced.get(window, set())))


def additional(row):
    return {role for role in 'bc' if prior.grid_status(row['files'].get(role, []), 1) == 'pass'}


def check_primary(rows):
    for arm in ARMS:
        cases = {(s, join): additional(rows[s, 'before', 'before', join, (36, 188), arm])
                 for s, join in product(SEEDS, synth.JOINS)}
        affected = [s for (s, join), roles in cases.items() if roles]
        require((sum(map(len, cases.values())), len(affected), len(set(affected))) == (9, 6, 2),
                '1212 additional-grid exceptions')


def summarize(rows, fits):
    check_primary(rows)
    groups = {}
    transitions = {}
    for arm, side in product(ARMS, SIDES):
        paired = {}
        for hop in (187, 188):
            counts, families, details = Counter(), set(), []
            for s, join in product(SEEDS, synth.JOINS):
                case = s, side, side, join, (36, hop), arm
                row = rows[case]
                names = additional(row)
                counts['queries'] += 1
                counts['affected'] += bool(names)
                counts['named'] += len(names)
                counts['default'] += len(row['default']['related'])
                if names:
                    families.add(s)
                for role in 'bc':
                    segments = row['files'].get(role, [])
                    status = prior.grid_status(segments, 1)
                    counts[status] += 1
                    counts['original_' + prior.grid_status(segments, 0)] += 1
                    paired[s, join, role, hop] = status
                    if status != 'pass':
                        continue
                    counts[role] += 1
                    counts[join] += 1
                    passing = [f for f in fits[case][role] if trace.passes(f.second)]
                    require(passing and role in row['shifted']['related'], 'additional-grid support')
                    summaries = [describe(f, side, hop) for f in passing]
                    details.extend(summaries)
                    counts['exactly_three'] += all(len(d['lines']) == 3 for d in summaries)
                    counts['floor_kept'] += all(d['reduced'][1] >= 240 for d in summaries)
                    counts['all_cross'] += all(d['crossing'] >= 3 for d in summaries)
                    counts['all_lost'] += all(not d['reduced_pass'] for d in summaries)
                    counts['all_lost_line'] += all(not d['reduced_line'] for d in summaries)
            groups[f'{arm}/{side}/{hop}'] = dict(counts, families=len(families), fits=details)
        transitions[f'{arm}/{side}'] = Counter(
            paired[s, j, r, 187] + '/' + paired[s, j, r, 188]
            for s, j, r in product(SEEDS, synth.JOINS, 'bc'))
    return dict(groups=groups, transitions=transitions)


if __name__ == '__main__':
    dest, pin, output = sys.argv[1:]
    base = study.scope(Path(dest))
    require(safe(Path(output)).parent == base and output.endswith('.json'), 'score location')
    rows, fits, stats = collect(Path(dest), pin)
    write(Path(output), dict(stats=stats, **summarize(rows, fits)))
