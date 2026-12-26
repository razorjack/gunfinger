"""1250. Require exact replay before examining the paired cycle traces."""

from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cue_placement_score as prior
import period_hits as trace
import period_run as study
from boundary_score import normalized
from period_run import (ARMS, CYCLE, GROUPS, PINS, SEEDS, SHIFT, SIDES, SLOTS, checked, cue,
                        data, digest, key, previous, require, safe, synth, write)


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
            and record['probe'] == digest(data(base / 'src/probe.diff'))
            and record['inputs'] == inputs and set(evidence['outputs']) == set(inputs),
            'observation provenance')
    study.check_build(base, record['binary'], record['probe'])
    for k in inputs:
        hashes = previous.reports(dest / k)
        hashes['cli.log'] = digest(data(dest / k / 'cli.log'))
        require(hashes == evidence['outputs'][k], 'changed observation')
    return old, saved['outputs'], evidence['outputs']


def replay(root, hashes, old, historical, side, group, settings):
    for arm in ARMS:
        slot = SLOTS[arm]
        name = slot + '.json'
        rev = prior.catalogue(root, arm, hashes)
        old_rev = prior.catalogue(old, arm, historical)
        require(checked(root / name, hashes[name])['stats'] ==
                checked(old / name, historical[name])['stats'], 'catalogue statistics')
        for j, (kind, join, phase) in enumerate(cue.queries(side, group)):
            for rule in prior.RULES:
                path = f'{slot}-{rule}/{j:02}.json'
                report = checked(root / path, hashes[path])
                saved = checked(old / path, historical[path])
                require(normalized(report, rev, root, slot, j) ==
                        normalized(saved, old_rev, old, slot, j), '1210 report mismatch')
            if phase[1] in CYCLE:
                row = prior.read_pair(root, hashes, arm, j, 36, kind, rev, settings)
                yield (kind, join, phase, arm), row


def verify(base, dest, pin):
    old, historical, outputs = frozen(base, dest, pin)
    first = key(SEEDS[0], SIDES[0], GROUPS[0])
    path = '1-default/00.json'
    settings = checked(old / 'run' / first / path, historical[first][path])['search']
    settings.pop('confidence')
    settings.pop('library_revision')
    rows = {}
    for seed, side, g in product(SEEDS, SIDES, GROUPS):
        k = key(seed, side, g)
        for suffix, row in replay(dest / k, outputs[k], old / 'run' / k,
                                  historical[k], side, g, settings):
            case = (seed, side, *suffix)
            require(case not in rows, 'duplicate case')
            rows[case] = row
    require(len(rows) == 24*2*18*2, 'case count')
    original = checked(old / 'result.json', PINS['result.json'])
    comparison = prior.summarize(rows)
    require(all(v == original[k] for k, v in comparison.items()), '1212 totals')
    for side, hop, rule in product(SIDES, CYCLE, prior.RULES):
        require(sum(rows[s, side, 'private', 'cut', (36, hop), 'present'][rule]['credit']
                    for s in SEEDS) >= 23, 'positive control')
    for arm, rule in product(ARMS, prior.RULES):
        changes = 0
        for s, side, join in product(SEEDS, SIDES, synth.JOINS):
            a, b = [rows[s, side, side, join, (36, h), arm] for h in CYCLE]
            require(a[rule] == b[rule] and a[rule]['credit'] == (arm == 'present'),
                    'partial decisions')
            field = 'original' if rule == 'default' else 'files'
            changes += (prior.signatures(a[field], (36, CYCLE[0]), rule)[1] !=
                        prior.signatures(b[field], (36, CYCLE[1]), rule)[1])
        require(changes == (142 if arm == 'present' else 131), 'cycle discrepancy')
    print('Verified historical reports, controls and summary cells', len(comparison), flush=True)
    return outputs


def observations(root, hashes, side, g, stats):
    raw = data(root / 'cli.log')
    require(digest(raw) == hashes['cli.log'], 'changed trace')
    stream = trace.edge.events(raw)
    for arm, rule in product(ARMS, prior.RULES):
        for j, (kind, join, (_, hop)) in enumerate(cue.queries(side, g)):
            path = root / 'queries' / f'{j:02}.wav'
            require(trace.read(stream, '@query') == [str(path), rule == 'shifted'], 'order')
            if hop not in CYCLE:
                while next(stream)[0] != '@end':
                    pass
                continue
            name = f'{SLOTS[arm]}-{rule}/{j:02}.json'
            plays = checked(root / name, hashes[name])['plays']
            label = kind if kind != side else 'partial'
            totals = stats[f'{label}/{arm}/{rule}/{hop}']
            totals['queries'] += 1
            totals['grouped'] += sum(bool(p['same_audio']) for p in plays)
            totals['multi_segment'] += sum(len(p['segments']) > 1 for p in plays)
            totals['multiple_plays'] += len(plays) > len({p['asset'] for p in plays})
            yield (label, join, arm, rule), trace.query(stream, rule == 'shifted', plays, totals)
    require(next(stream, None) is None, 'extra trace')


def ladder(a, b):
    require(a.keys() == b.keys(), 'different rung lists')
    for rung, (left, bins) in a.items():
        right, other = b[rung]
        label = 'unit' if rung[1] == 1 else 'divides' if SHIFT % left[0] == 0 else 'remainder'
        (pa, ha), (pb, hb) = trace.fingerprint(left, 0, 0), trace.fingerprint(right, 0, 1)
        yield label, dict(n=1, peaks=pa != pb, pairs=ha != hb,
                          bins=(bins[0]+1, bins[1]) != tuple(other[:2]),
                          reversal=bool(bins[2] or other[2]), line_count=bins[3] != other[3])


def signature(fits, grids, field):
    return sorted(tuple(trace.totals((f.first, f.second)[g])[field] for g in grids) for f in fits)


def differences(a, b, grids):
    return dict(hits=signature(a, grids, 1) != signature(b, grids, 1),
                windows=signature(a, grids, 0) != signature(b, grids, 0),
                counts=signature(a, grids, slice(None)) != signature(b, grids, slice(None)))


def normalized_chain(chain, p):
    return tuple(line.normalized(p) for line in chain)


def different_phase(a, b):
    return a.hop != b.hop or (b.start-a.start-SHIFT) % a.hop != 0


def fit_metrics(a, b):
    ca, cb = normalized_chain(a.chain, 0), normalized_chain(b.chain, 1)
    return dict(chain=ca != cb, nonunit=any(l.speed != 1 for l in a.chain + b.chain),
                strongest_tie=any(sum(l.hits == max(x.hits for x in f.chain
                                                    if x.playback == f.playback)
                                      for l in f.chain if l.playback == f.playback) > 1
                                  for f in (a, b)),
                fit=trace.geometry(a, 0) != trace.geometry(b, 1),
                speed=a.speed != b.speed, alignment=not trace.aligned(a, b),
                hop=a.hop != b.hop, phase=different_phase(a, b),
                start=b.start-a.start != SHIFT, end=b.end-a.end != SHIFT,
                clipped=a.start == 0 and b.start > 0)


def file_pair(left, right, name, grids, add):
    la, pa, sa, a = trace.discovery(left, name, 0)
    lb, pb, sb, b = trace.discovery(right, name, 1)
    changed = differences(a, b, grids)
    add('files', dict(n=1, distinct=la != lb, proposed=pa != pb, selected=sa != sb,
                      early=len(a), late=len(b), neither=not a and not b,
                      only_early=bool(a and not b), only_late=bool(b and not a),
                      multiple=max(len(a), len(b)) > 1, size=len(a) != len(b), **changed))
    if len(a) != 1 or len(b) != 1:
        return changed
    x, y = a[0], b[0]
    metrics = fit_metrics(x, y)
    realigned = metrics['phase'] and not different_phase(x.control, y.control)
    add('single', dict(n=1, **metrics, **changed))
    if changed['counts']:
        add('changed', dict(n=1, **metrics))
    for grid in grids:
        actual = trace.compare(x, y, grid)
        control = trace.compare(x.control, y.control, grid)
        status = 'different' if metrics['alignment'] else 'phase' if metrics['phase'] else 'same'
        for category in ('all', status):
            add(f'g{grid}/{category}', dict(
                n=1, **actual, control=control['counts'], control_winners=control['winners'],
                hits_restored=actual['hits'] and not control['hits'],
                hit_change_same_chain=actual['hits'] and not metrics['chain'],
                hit_change_same_fit=actual['hits'] and not metrics['fit'],
                clipped_hit_change=actual['hits'] and metrics['clipped'],
                control_equal_hits_changed=control['equal_changed'],
                restored=actual['counts'] and not control['counts'],
                introduced=not actual['counts'] and control['counts'],
                both=actual['counts'] and control['counts'],
                restored_ids=actual['winners'] and not control['winners'],
                peak_to_count=actual['peaks'] and actual['counts'],
                hit_path=actual['hits'] and actual['peaks'] and actual['pairs'] and actual['near'],
                same_points_change=not actual['peaks'] and actual['counts'],
                same_near_change=not actual['near'] and actual['counts'],
                realigned=realigned, phase_restored=realigned and actual['hits'] and not control['hits'],
                unit_chain_hits=not metrics['nonunit'] and actual['hits'],
                exact_chain_phase=not metrics['chain'] and realigned and actual['hits'],
                exact_chain_recovery=not metrics['chain'] and realigned and actual['hits']
                                     and not control['hits'] and not control['winners'],
                control_peaks=control['peaks'], control_pairs=control['pairs'],
                control_near=control['near'], control_hits=control['hits'],
                control_windows=control['windows'], absolute=abs(actual['delta']),
                increase=actual['delta'] > 0, decrease=actual['delta'] < 0))
        add(f'g{grid}/deltas', {str(actual['delta']): 1})
    return changed


def summarize(dest, outputs):
    stats = defaultdict(Counter)
    tables = defaultdict(Counter)
    families = defaultdict(set)
    for seed, side in product(SEEDS, SIDES):
        groups = []
        for g in GROUPS:
            k = key(seed, side, g)
            groups.append(dict(observations(dest / k, outputs[k], side, g, stats)))
        require(len(groups[0]) == 36 and groups[0].keys() == groups[1].keys(), 'unpaired query')
        for case, left in groups[0].items():
            right = groups[1][case]
            kind, join, arm, rule = case
            grids = range(2 if rule == 'shifted' else 1)

            def record(label, values):
                for part in ('all', side):
                    row = f'{kind}/{arm}/{rule}/{part}/{label}'
                    tables[row].update(values)
                    for metric, value in values.items():
                        if value and not label.endswith('/deltas'):
                            families[row, metric].add(seed)

            for group, values in ladder(left[0], right[0]):
                record('ladder/' + group, values)
            results = {}
            for i, role in enumerate(ARMS[arm]):
                def add(label, values):
                    record(role + '/' + label, values)
                    if role in 'bc':
                        record('bc/' + label, values)
                results[role] = file_pair(left, right, f'{i}.wav', grids, add)
            q = {m: any(r[m] for r in results.values()) for m in ('counts', 'hits', 'windows')}
            source = results.get('a', {}).get('counts', False)
            copies = any(results[r]['counts'] for r in 'bc')
            record('queries', dict(n=1, **q, source_only=source and not copies,
                                   copies_only=copies and not source, both=source and copies))
    for (row, metric), seeds in families.items():
        tables[row][metric + '_families'] = len(seeds)
    for arm, rule in product(ARMS, prior.RULES):
        q = tables[f'partial/{arm}/{rule}/all/queries']
        require(q['n'] == 144 and q['counts'] == (142 if arm == 'present' else 131),
                'trace count discrepancy')
    return dict(stats=stats, tables=tables)


def main(dest, pin, output):
    base = study.scope(dest)
    require(safe(output).parent == base and output.suffix == '.json' and not output.exists(),
            'expected new session 202 score')
    outputs = verify(base, dest, pin)
    write(output, summarize(dest, outputs))


if __name__ == '__main__':
    main(Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]))
