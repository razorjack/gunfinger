"""1350. Compare original (v2) and corrected (v3) window reports, in that order. Keep output private."""

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mixing_score as ms
import reproduce_mixing as runner
import window_statistics as ws
from public_rescues import require, sc, wr


def read(path):
    return json.loads(path.read_text())


def load_arm(base, rows, arm, members, control):
    directory = base / 'Q' if control else base
    runs = base / 'R' / arm
    expected = ms.mc.truth(directory, rows, arm)['mixes']
    truth = read(directory / f'truth-{arm}.json')['mixes']
    report = read(runs / 'reports' / f'external-mixes-truth-{arm}.json')
    records = wr.read_evidence(runs / 'evidence.jsonl')
    require(report['indexed_assets'] == len(members) and len(records) == len(expected),
            'index size or query count differs')
    results = {}
    audit = Counter()
    for planned, saved, item in zip(expected, truth, report['mixes'], strict=True):
        # The absolute scratch root can differ, including after moving a saved run.
        require(planned['mix'] == saved['mix'] and
                Path(saved['audio']).parts[-2:] == Path(planned['audio']).parts[-2:],
                'unexpected truth')
        mix = item['mix']
        key = planned['mix']['name']
        require(key == mix['name'] and abs(mix['seconds'] - planned['mix']['seconds']) < 1e-9,
                'wrong report order or duration')
        for label, actual in zip(planned['mix']['plays'], mix['plays'], strict=True):
            for k, v in label.items():
                value = actual.get(k, False if k == 'key_locked' else None)
                require(abs(value - v) < 1e-9 if isinstance(v, float) else value == v,
                        'wrong report label')
        rec = records.pop(key)
        ms.validate_record(rec, item, members, audit)
        results[key] = rec, item
    require(not records, 'unpaired records')
    return results, audit


def decisions(q, rec, present, control):
    calls = sc.Record(rec)
    target = q['target']
    label = q['start_seconds'], q['end_seconds']
    systems = sc.SYSTEMS if control else [(rule, 240) for rule in (*ms.RULES, 'L@0', 'L@5')]
    events = {f'{r}@{h}': calls.events(r, h) for r, h in systems}
    second = defaultdict(list)
    for d in rec['second']:
        if d['confident']:
            second[d['asset']].append((d['start_seconds'], d['end_seconds']))
    events['second@240'] = {a: sc.merge(spans) for a, spans in second.items()}
    result = {}
    for key, spans in events.items():
        score = sc.score_play(spans, target, label) if present else {}
        result[key] = dict(events=spans, **score)
    if present:
        result['witness'] = {}
        for m in ('any', 'event'):
            if not result['L@240'][m] and result['L+S@240'][m]:
                counts = ws.witness(calls.target_first[target], label, m)
                counts['rescued'] = 1
                counts['disagreement'] = counts['A'] != result['L2r@240'][m]
                result['witness'][m] = counts
            else:
                result['witness'][m] = Counter()
    return result


def check_credit(item, decision):
    credit, = item['score']['plays']
    require((credit['level'] == 'confident') == decision['L@240']['any'], 'report credit differs')


def event_delta(old, new):
    before, after = old['events'], new['events']
    result = Counter(added=len(after.keys() - before.keys()), removed=len(before.keys() - after.keys()),
                     files=before.keys() != after.keys(), events=before != after,
                     old_files=len(before), new_files=len(after),
                     old_events=sum(map(len, before.values())), new_events=sum(map(len, after.values())))
    for key in ('any', 'event', 'false_events', 'others', 'iou', 'right_seconds', 'wrong_seconds'):
        if key in old:
            result[key] = old[key] != new[key]
            if key in ('any', 'event'):
                result[key + '_gain'] = new[key] and not old[key]
                result[key + '_loss'] = old[key] and not new[key]
    # A unique merged event on both sides needs no matching convention.
    changes = []
    for asset in before.keys() & after.keys():
        if len(before[asset]) == len(after[asset]) == 1:
            changes.append(max(abs(a - b) for a, b in zip(before[asset][0], after[asset][0], strict=True)))
        else:
            result['ambiguous'] += 1
    largest = max(changes, default=0)
    result.update(paired=len(changes), moved=largest > 0, over_ms=largest > .001,
                  over_100ms=largest > .1)
    return result, largest


def grid_delta(old, new):
    result = Counter(changed=old != new, old=len(old), new=len(new))
    groups = []
    for ds in (old, new):
        files = defaultdict(list)
        for d in ds:
            files[d['asset']].append(d)
        groups.append(files)
    before, after = groups
    result['order_only'] = old != new and before == after
    for asset in before.keys() | after.keys():
        left, right = before[asset], after[asset]
        if not left or not right:
            result['removed'] += len(left)
            result['added'] += len(right)
        elif len(left) != 1 or len(right) != 1:
            result['ambiguous'] += 1
        else:
            result['paired'] += 1
            a, b = left[0], right[0]
            for k in ('hits', 'windows', 'speed', 'confident', 'start_seconds', 'end_seconds',
                      'key_locked', 'clamped', 'measured'):
                result[k] |= a.get(k) != b.get(k)
            for k in ('query', 'reference', 'span_seconds', 'hit_frames', 'hit_deviations'):
                result[k] |= a.get('measured', {}).get(k) != b.get('measured', {}).get(k)
    for side, ds in [('old', old), ('new', new)]:
        result[side + '_measured'] = sum('measured' in d for d in ds)
        result[side + '_confident'] = sum(d['confident'] for d in ds)
    return result


def compare(rows, old, new, arm, control, totals, output):
    present = arm == 'present'
    for q in rows:
        if not present and arm != f"fold-{q['fold']}":
            continue
        key = q['name']
        a, b = old[key], new[key]
        totals['report'].update(queries=1, changed=a[1] != b[1], score=a[1]['score'] != b[1]['score'],
                                detections=a[1]['detections'] != b[1]['detections'])
        grid = {k: grid_delta(a[0][k], b[0][k]) for k in ('first', 'second')}
        for k, counts in grid.items():
            totals[k].update(counts)
        left, right = [decisions(q, rec, present, control) for rec, _ in (a, b)]
        if present:
            check_credit(a[1], left)
            check_credit(b[1], right)
        for rule in left:
            if rule == 'witness':
                for m in ('any', 'event'):
                    x, y = left[rule][m], right[rule][m]
                    totals[m].update({k: x[k] != y[k] for k in x.keys() | y.keys()})
                continue
            counts, maximum = event_delta(left[rule], right[rule])
            totals[rule].update(counts)
            totals[rule]['max_seconds'] = max(totals[rule]['max_seconds'], maximum)
        print(json.dumps(dict(study='control' if control else 'extension', arm=arm, design=q,
                              grid=grid, before=left, after=right), sort_keys=True, allow_nan=False),
              file=output)


def audit(before, after, out):
    # The design digests are identical under both matchers.
    recipe = runner.recipe
    for root, version in ((before, recipe.ORIGINAL), (after, recipe.CURRENT)):
        runner.verify(root / 'control/score.json', recipe.REFERENCES[version].score)
    out.mkdir(mode=0o700)
    summary = defaultdict(lambda: defaultdict(Counter))
    with (out / 'pairs.jsonl').open('x') as stream:
        for i, pin in enumerate((runner.recipe.DESIGN, *runner.BATCHES)):
            control = i == 0
            name = 'control' if control else f'study/{i-1}'
            for root in (before, after):
                runner.verify(root / name / ('Q' if control else '') / 'plays.json', pin)
            if control:
                design = read(before / name / 'Q/plays.json')
                rows = design['queries']
            else:
                rows = read(before / name / 'plays.json')
            for arm, members in ms.mc.gp.library_members(design):
                totals = summary[('control' if control else 'extension') +
                                 (' present' if arm == 'present' else ' omitted')]
                sides = []
                for key, root in [('before', before), ('after', after)]:
                    records, counts = load_arm(root / name, rows, arm, set(members), control)
                    totals[key].update(counts)
                    sides.append(records)
                compare(rows, *sides, arm, control, totals, stream)
    (out / 'summary.json').write_text(json.dumps(summary, indent=1, sort_keys=True, allow_nan=False) + '\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('before', 'after', 'out'):
        parser.add_argument(name, type=Path)
    audit(**vars(parser.parse_args()))
