#!/usr/bin/env python3
"""Replay 0790 D4 on the generated 0850 plays. See experiment 1010."""

import argparse
import json
import math
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import unmixdb_window_score as sc  # noqa: E402
import window_rules as wr  # noqa: E402

DESIGN = '32a59ce829a076e3c7ae03c8574cf251c06ca11a9a099b86947104d0a9eae4fb'
DIGESTS = 'e5d415694c7b49e39e8c3c21fb4a9f1c68796fd41dc8352e29990231a08b1d3b'
RULES = ('L@240', 'L+S@240', 'L2r@240')
GROUPS = ('default', 'both', 'second_only', 'shifted_only', 'neither')


def require(ok, message):
    if not ok:
        raise ValueError(message)


def check_labels(queries, report):
    labels = {q['name']: (q['target'], q['start_seconds'], q['end_seconds']) for q in queries}
    for item in report['mixes']:
        mix = item['mix']
        play, = mix['plays']
        expected = labels.pop(mix['name'], None)
        require(expected and not play['held_out'] and expected[0] == play['asset']
                and abs(expected[1] - play['start_seconds']) < 1e-9
                and abs(expected[2] - play['end_seconds']) < 1e-9,
                'duplicate, unexpected or mismatched play in present report')
    require(not labels, 'missing plays in present report')


def read(plays, runs):
    require(sc.sha256_file(plays / 'digests.txt') == DIGESTS, 'expected 0854 digests')
    report = runs / 'present/reports/external-mixes-truth-present.json'
    args = argparse.Namespace(plays=plays / 'plays.json', plays_sha256=DESIGN,
                              present=runs / 'present/evidence.jsonl', present_report=report,
                              held_out=[runs / f'fold-{i}/evidence.jsonl' for i in range(5)],
                              cost=None)
    design, present, held, check = sc.read_inputs(args)
    check_labels(design['queries'], json.loads(report.read_text()))
    require(check == dict(mixes=702, first_grid_differs=0, confident_play_differs_from_L240=0),
            'first grid differs from report')
    replay = sc.replay_check(present, held)
    require(not replay['present_differ'] and not replay['held_differ'], 'native replay differs')
    for records in (present, held):
        for rec in records.values():
            for d in rec['first'] + rec['second']:
                require(d['confident'] == (wr.search_strength(d) >= 240), 'confidence differs')
    rows = sc.rows_of(design, present, held)
    require(not any(any(r['held'].values()) for r in rows), 'held-out file named')
    require(not any(s['others'] for r in rows for s in r['present'].values()), 'other file named')
    controls = {k: max(r['strongest']['held'][k][0] for r in rows) for k in ('L', 'L+S')}
    return rows, present, dict(report=check, replay=replay, held_max=controls,
                               held_queries=len(held), held_names=0, other_names=0)


def group(row, score):
    default, second, shifted = (row['present'][rule][score] for rule in RULES)
    if default:
        require(second and shifted, 'default play lost')
        return 'default'
    if score == 'any':
        require(shifted == row['present']['L@5@240']['any'], 'shifted rescue differs at 5 s')
    if second:
        return 'both' if shifted else 'second_only'
    return 'shifted_only' if shifted else 'neither'


def wilson(successes, n):
    if not n:
        return None
    z = 1.959963984540054
    centre = successes + z*z/2
    radius = z * math.sqrt(successes * (1 - successes/n) + z*z/4)
    return [0 if not successes else (centre - radius) / (n + z*z),
            1 if successes == n else (centre + radius) / (n + z*z)]


def uncertainty(misses, draws=10000):
    by = defaultdict(Counter)
    for target, outcome in misses:
        by[target][outcome] += 1
    counts = [(c['both'], c['both'] + c['second_only']) for _, c in sorted(by.items())]
    n = sum(b > 0 for a, b in counts)
    complete = sum(a == b > 0 for a, b in counts)
    total = sum(b for a, b in counts)
    rng = random.Random(2360)
    samples = []
    for _ in range(draws):
        both = rescues = 0
        for _ in counts:
            a, b = rng.choice(counts)
            both += a
            rescues += b
        if rescues:
            samples.append(both / rescues)
    samples.sort()
    tail = int(0.025 * len(samples))
    limits = [samples[tail], samples[-1-tail]] if samples else None
    return dict(recordings_resampled=len(counts), draws=draws, empty=draws-len(samples),
                share=sum(a for a, b in counts) / total if total else None,
                percentile95=limits, degenerate=bool(limits and limits[0] == limits[1]),
                rescue_recordings=n, complete_recordings=complete,
                complete_share=complete / n if n else None, wilson95=wilson(complete, n))


def table(pairs):
    groups = {g: [] for g in GROUPS}
    for r, g in pairs:
        groups[g].append(r['target'])
    groups['misses'] = [r['target'] for r, g in pairs if g != 'default']
    groups['rescues'] = groups['both'] + groups['second_only']
    groups['L+S'] = groups['default'] + groups['rescues']
    groups['L2r'] = groups['default'] + groups['both'] + groups['shifted_only']
    return {g: dict(plays=len(t), recordings=len(set(t))) for g, t in groups.items()}


def diagnostics(pairs, present):
    """Compare fitted lines only when each grid has one measured target."""
    stats = defaultdict(list)
    for row, outcome in pairs:
        if outcome not in ('second_only', 'shifted_only'):
            continue
        r = present[row['name']]
        values = stats[f"{outcome} {sc.cell(row)}"]
        item = {'phase_s': row['phase']}
        for rule in (*RULES, 'L@5@240'):
            item[rule + '_iou'] = row['present'][rule]['iou']
        values.append(item)
        fits = []
        for grid in ('first', 'second'):
            mine = [d for d in r[grid] if d['asset'] == row['target']]
            measured = [d for d in mine if d.get('measured')]
            item[grid + '_targets'] = len(mine)
            item[grid + '_measured'] = len(measured)
            item[grid + '_clamped'] = sum(bool(d.get('clamped')) for d in mine)
            item[grid + '_passing'] = sum(d['confident'] for d in mine)
            if mine:
                item[grid + '_max_native_hits'] = max(d['hits'] for d in mine)
                item[grid + '_max_native_windows'] = max(d['windows'] for d in mine)
            if len(measured) != 1:
                continue
            d, = measured
            c = wr.Candidate(d, r)
            m = d['measured']
            item[grid + '_saved'] = len(c.frames)
            for start in (0, 5):
                hits, windows, _, _ = wr.summary(c.at(start), c.frames)
                item[f'{grid}_{start}_hits'] = hits
                item[f'{grid}_{start}_windows'] = windows
            fits.append((d['speed'], m['reference'] - d['speed'] * m['query']))
        if len(fits) == 2:
            item['abs_speed_change'] = abs(fits[0][0] - fits[1][0])
            item['abs_intercept_change_frames'] = abs(fits[0][1] - fits[1][1])
    out = {}
    for key, items in stats.items():
        fields = defaultdict(list)
        for item in items:
            for field, value in item.items():
                fields[field].append(value)
        out[key] = {k: dict(n=len(v), low=min(v), high=max(v)) for k, v in fields.items()}
    return out


def analyse(rows, present, score):
    pairs = [(r, group(r, score)) for r in rows]
    cells = defaultdict(list)
    for r, g in pairs:
        cells[sc.cell(r)].append((r, g))
    misses = [(r['target'], g) for r, g in pairs if g != 'default']
    return dict(total=table(pairs), cells={k: table(v) for k, v in cells.items()},
                uncertainty=uncertainty(misses), disagreements=diagnostics(pairs, present))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('plays', type=Path)
    parser.add_argument('runs', type=Path)
    args = parser.parse_args()
    rows, present, checks = read(args.plays, args.runs)
    checks['false_events'] = {k: sum(r['present'][k]['false_events'] for r in rows) for k in RULES}
    checks['overlap_changes'] = {k: sum(r['present'][k]['any'] != r['present'][k]['event']
                                        for r in rows) for k in RULES}
    out = {s: analyse(rows, present, s) for s in ('any', 'event')}
    print(json.dumps(dict(out, checks=checks), indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
