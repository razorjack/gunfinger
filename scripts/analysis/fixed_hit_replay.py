#!/usr/bin/env python3
"""Experiment 1030. Replay saved 0850 recipe outputs, without audio."""

import argparse
import json
import math
import random
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import public_rescues as pr
import reproduce_public as recipe
from public_rescues import require, sc, wr

SCORES = ('any', 'event')
STAGES = ('A', 'B', 'C')


@dataclass(frozen=True)
class Selection:
    ids: frozenset
    windows: int
    span: tuple | None

    def passes(self):
        return self.windows >= 3 and len(self.ids) >= 240


def select(c, ids, bins):
    """IDs are positions in one original hit vector, including repeated coordinates."""
    groups = defaultdict(set)
    for i in ids:
        if abs(c.devs[i]) <= c.reach:
            groups[bins[i]].add(i)
    chosen = set()
    windows = 0
    for group in groups.values():
        group = sorted(group, key=c.devs.__getitem__)
        lo, hi = wr.densest([c.devs[i] for i in group])
        if hi - lo >= 3:
            chosen.update(group[lo:hi])
            windows += 1
    times = [c.frames[i] for i in chosen]
    span = (min(times) / c.fps, max(times) / c.fps) if times else None
    return Selection(frozenset(chosen), windows, span)


def inside(c, label):
    lo, hi = (t * c.fps for t in label)
    return frozenset(i for i, t in enumerate(c.frames) if lo <= t <= hi)


def grid(c, seconds):
    return [int((t + seconds * c.fps) / c.window) for t in c.frames]


def replay(c, label):
    """One alignment throughout. C must retain every frozen ID, even in edge bins."""
    raw = range(len(c.frames))
    clipped = inside(c, label)
    shifted = grid(c, 5)
    original = grid(c, 0)
    period = grid(c, 10)
    zero = select(c, raw, original)
    a = select(c, raw, shifted)
    moved = sum(b != a + 1 for a, b in zip(original, period))
    require(select(c, raw, period) == zero, 'adding 625 frames changed the selection')
    for start, selection in ((0, zero), (5, a)):
        require(selection.ids == {i for _, ids in c.at(start) for i in ids}
                and selection.windows == len(c.at(start)), 'selected hits differ')
    frozen = zero.ids & clipped
    return dict(zero=zero, A=a, B=select(c, clipped, shifted), C=select(c, frozen, shifted),
                frozen=frozen, period_moves=moved, clipped_zero=select(c, clipped, original))


def passes(fit, key):
    return fit[key].passes() and (key != 'C' or fit[key].ids == fit['frozen'])


def events(fits, keys):
    return sc.merge([f[k].span for f in fits for k in keys if passes(f, k)])


def credited(span, label, score):
    if score == 'any':
        return span[0] < label[1] and span[1] > label[0]
    return sc.iou(span, label) >= sc.IOU


def witnesses(fits, label, score):
    """Count once per play. Require the candidate itself and its merged event to pass."""
    flags = set()
    eligible = [f for f in fits if not passes(f, 'zero')]
    for stage in STAGES:
        merged = events(fits, (stage,))
        if merged:
            flags.add(stage + '_emitted')
        accepted = [s for s in merged if credited(s, label, score)]
        if accepted:
            flags.add(stage + '_credited')
        eligible = [f for f in eligible if passes(f, stage)]
        if eligible:
            flags.add(stage + '_count')
        eligible = [f for f in eligible if credited(f[stage].span, label, score)
                    and any(a <= f[stage].span[0] and b >= f[stage].span[1] for a, b in accepted)]
        if eligible:
            flags.add(stage)
        if stage == 'A':
            for f in eligible:
                if f['A'].ids == f['zero'].ids:
                    flags.add('A_same_as_zero')
                if f['A'].ids == f['frozen']:
                    flags.add('A_same_as_frozen')
                if f['zero'].windows >= 3:
                    flags.add('A_enough_windows_at_zero')
                if len(f['zero'].ids) >= 240:
                    flags.add('A_enough_hits_at_zero')
        if stage == 'B':
            for f in eligible:
                if f['B'].ids == f['frozen']:
                    flags.add('B_same_as_frozen')
                if len(f['frozen']) < 240:
                    flags.add('C_short')
                if f['C'].ids != f['frozen']:
                    flags.add('C_lost')
                if f['C'].windows < 3:
                    flags.add('C_few_windows')
        if stage == 'C':
            for f in eligible:
                for k in ('A', 'B'):
                    if f[k].ids == f['frozen']:
                        flags.add('C_exact_' + k)
                    if f['frozen'] <= f[k].ids:
                        flags.add('C_contained_' + k)
    return flags


def placement(candidates, label, clip):
    """Exact in saved binary frame units. Each crossing belongs to the interval on its right."""
    scale = max((q.as_integer_ratio()[1] for c in candidates for q in c.frames), default=1)
    period = 625 * scale
    cuts = {0, period}
    banks = []
    for c in candidates:
        ids = inside(c, label) if clip else range(len(c.frames))
        ticks = [int(q * scale) for q in c.frames]
        cuts.update(-ticks[i] % period for i in ids if abs(c.devs[i]) <= c.reach)
        banks.append((c, ids, ticks))
    edges = sorted(cuts)
    width = 0
    scores = set()
    for a, b in zip(edges, edges[1:]):
        spans = []
        for c, ids, ticks in banks:
            s = select(c, ids, [(q + a) // period for q in ticks])
            if s.passes():
                spans.append(s.span)
        if spans:
            width += b - a
            scores.update(k for k in SCORES if any(credited(s, label, k) for s in sc.merge(spans)))
    return width / period, scores


def early_case(row, candidates):
    label = row['label']
    fits = []
    for c in candidates:
        f = replay(c, label)
        if not passes(f, 'zero') or not credited(f['zero'].span, label, 'any'):
            continue
        bins = grid(c, 0)
        outside = sorted(f['zero'].ids - f['frozen'])
        fits.append(dict(span=f['zero'].span, clipped_windows=f['clipped_zero'].windows,
                         counts=Counter(bins[i] for i in f['zero'].ids),
                         inside_bins=Counter(bins[i] for i in f['frozen']),
                         outside=[c.frames[i] / c.fps for i in outside],
                         outside_bins=Counter(bins[i] for i in outside)))
    require(fits, 'early case lacks a measured detection')
    return dict(target=row['target'], join=row['join'], label=label, phase=row['phase'], fits=fits)


def early_summary(early):
    fits = [f for r in early for f in r['fits']]
    before = [r['label'][0] - t for r in early for f in r['fits']
              for t in f['outside'] if t < r['label'][0]]
    after = [t - r['label'][1] for r in early for f in r['fits']
             for t in f['outside'] if t > r['label'][1]]

    def bounds(values):
        return [min(values), max(values)] if values else None

    return dict(plays=len(early), targets=len({r['target'] for r in early}),
                joins=Counter(r['join'] for r in early), fits=len(fits),
                phase_bins=Counter(int(r['phase']) for r in early),
                clipped_windows=Counter(f['clipped_windows'] for f in fits),
                before_count=len(before), before_seconds=bounds(before),
                after_count=len(after), after_seconds=bounds(after),
                outside_bins=sum((f['outside_bins'] for f in fits), Counter()),
                outside_per_fit=bounds([len(f['outside']) for f in fits]),
                outside_only=Counter(w for f in fits for w, n in f['counts'].items()
                                     if f['outside_bins'][w] == n))


def validate(record):
    require((record['frames_per_second'], record['window_frames'], record['reach_frames'],
             record['floor_hits']) == (62.5, 625, 24, 40), 'unexpected geometry')
    for d in record['first'] + record['second']:
        if not d.get('measured'):
            require(not d.get('clamped') and d['hits'] < 40, 'unverifiable detection')
            continue
        c = wr.Candidate(d, record)
        m = d['measured']
        require(len(c.frames) == len(c.devs) >= 40 and all(math.isfinite(x) for x in
                (m['query'], m['reference'], d['speed'])) and d['speed'] > 0
                and all(math.isfinite(q) and q >= 0 for q in c.frames)
                and all(abs(x) <= 25 for x in c.devs), 'invalid fit or hit vector')


def check_native_spans(report, present):
    for item in report['mixes']:
        first = present[item['mix']['name']]['first']
        for d, e in zip(item['detections'], first, strict=True):
            require((d['start_seconds'], d['end_seconds']) ==
                    (e['start_seconds'], e['end_seconds']), 'first grid differs from report span')


def check_events(row, record, fits):
    original = sc.Record(record)
    merged = events(fits, ('zero', 'A'))
    require(merged == events(fits[::-1], ('A', 'zero')), 'grid order matters')
    require(merged == original.events('L2r', 240).get(row['target'], []), 'recount spans differ')
    for grids, rule in [(('first',), 'L'), (('first', 'second'), 'L+S')]:
        spans = sc.merge([(d['start_seconds'], d['end_seconds']) for g in grids
                          for d in record[g] if d['asset'] == row['target'] and d['confident']])
        require(spans == original.events(rule, 240).get(row['target'], []), 'search spans differ')
    for score in SCORES:
        require(any(credited(s, row['label'], score) for s in merged)
                == row['present']['L2r@240'][score], 'recount credit differs')


def audit(rows, present, continuous, early):
    results = []
    diagnostic = Counter()
    for row in rows:
        rec = present[row['name']]
        validate(rec)
        candidates = [wr.Candidate(d, rec) for d in rec['first']
                      if d['asset'] == row['target'] and d.get('measured')]
        label = row['label']
        fits = [replay(c, label) for c in candidates]
        check_events(row, rec, fits)
        diagnostic['period_moves'] += sum(f['period_moves'] for f in fits)
        groups = {k: pr.group(row, k) for k in SCORES}
        if groups['any'] == 'default' and row['length'] == 15 and row['phase'] < 5:
            early.append(early_case(row, candidates))
        if groups['any'] != 'default':
            diagnostic['measured' if fits else 'below_floor' if row['detected'] else 'absent'] += 1
            full, scored = placement(candidates, label, False)
            clipped, restricted = placement(candidates, label, True)
            require(full >= clipped, 'clipping raised placement share')
            saved = continuous[row['name']]
            require(abs(clipped - saved) <= 0.000001, '0851 placement share differs')
            diagnostic['historical_clipped'] += bool(saved)
            diagnostic['classification_changes'] += bool(clipped) != bool(saved)
            diagnostic[f'full={bool(full)}, clipped={bool(clipped)}'] += 1
            for key in SCORES:
                diagnostic['full_' + key] += key in scored
                diagnostic['clipped_' + key] += key in restricted
            if not clipped:
                diagnostic['never_measured' if fits else 'never_unmeasured'] += 1
                if fits:
                    diagnostic['never_240_in_reach'] += any(
                        sum(abs(c.devs[i]) <= c.reach for i in inside(c, label)) >= 240
                        for c in candidates)
            if groups['any'] in ('both', 'second_only'):
                diagnostic['rescued_clipped'] += bool(clipped)
        flags = {}
        for score, group in groups.items():
            selected = witnesses(fits, label, score)
            if group != 'default':
                require(('A_credited' in selected) == row['present']['L2r@240'][score],
                        'shifted-only credit differs from merged recount on an L miss')
                diagnostic['zero_count_' + score] += any(passes(f, 'zero') for f in fits)
                diagnostic['clipped_zero_count_' + score] += any(passes(f, 'clipped_zero') for f in fits)
                diagnostic['five_' + score] += 'A_credited' in selected
                diagnostic['five_clipped_' + score] += 'B_credited' in selected
            if group in ('both', 'second_only'):
                selected.add('denominator')
                if group == 'both':
                    selected.add('intersection')
                if len(fits) == 1:
                    selected.add('single_fit')
                if not fits:
                    selected.add('missing')
                flags[score] = selected
            else:
                flags[score] = set()
        results.append((row, flags))
    require(diagnostic['historical_clipped'] == 165, 'unexpected placement total')
    return results, diagnostic


def limits(counts, draws=10000):
    """Paired ratio of sums. A target with no rescues still occupies a draw."""
    rng = random.Random(171)
    samples = []
    for _ in range(draws):
        sample = [rng.choice(counts) for _ in counts]
        total = [sum(column) for column in zip(*sample)]
        if total[0]:
            samples.append([v / total[0] for v in total[1:]])
    empty = draws - len(samples)
    tail = int(.025 * len(samples))
    intervals = []
    if empty <= .01 * draws:
        for column in zip(*samples):
            ordered = sorted(column)
            intervals.append([ordered[tail], ordered[-1-tail]])
    return dict(draws=draws, empty=empty, intervals=intervals or None)


def summarize(results, score, design):
    by_target = {t: Counter() for t in sorted(design['targets'])}
    by_cell = defaultdict(Counter)
    partners = {q['target']: q['surroundings'] for q in design['queries']}
    for row, flags in results:
        by_target[row['target']].update(flags[score])
        by_cell[sc.cell(row)].update(flags[score])
    total = sum(by_target.values(), Counter())
    recordings = Counter(k for c in by_target.values() for k in c)
    keys = ('intersection', *STAGES)
    counts = [tuple(c[k] for k in ('denominator', *keys)) for c in by_target.values()]
    sensitivity = []
    for partner in design['surroundings']:
        keep = sum((c for t, c in by_target.items() if partners[t] != partner), Counter())
        sensitivity.append([keep[k] / keep['denominator'] if keep['denominator'] else None
                            for k in keys])
    ranges = [[min(v), max(v)] if None not in v else None for v in zip(*sensitivity)]
    return dict(plays=total, targets=recordings, cells=by_cell, columns=keys,
                histogram=Counter(str(c) for c in counts), bootstrap=limits(counts),
                omitted=len(sensitivity), leave_one_out=ranges)


def historical(rows, present, checks, saved, previous, version):
    ref = recipe.REFERENCES[version]
    require(saved['plays_sha256'] == pr.DESIGN and saved['found'] == sc.found_table(rows)
            and saved['figure'] == sc.by_phase(rows)[1], 'recipe scores differ')
    checks['false_events'] = {k: sum(r['present'][k]['false_events'] for r in rows) for k in pr.RULES}
    checks['overlap_changes'] = {k: sum(r['present'][k]['any'] != r['present'][k]['event']
                                        for r in rows) for k in pr.RULES}
    old = {s: pr.analyse(rows, present, s) for s in SCORES}
    require(dict(old, checks=checks) == previous, '1011 differs')
    for s in SCORES:
        t = old[s]['total']
        require([t[k]['plays'] for k in (*pr.GROUPS, 'L+S', 'L2r')] ==
                [463, *ref.misses.values(), 559, ref.totals['L2r@240']], 'paired margins differ')
    return dict(checks=checks, paired=old['any']['total'], historical=old['any']['uncertainty'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path, help='directory containing Q, R and score.json')
    parser.add_argument('rescues', type=Path, help='1010 aggregate output')
    parser.add_argument('--early', type=Path, help='new private file for four early cases')
    parser.add_argument('--matching', choices=recipe.REFERENCES, help='matcher for manual runs')
    args = parser.parse_args()
    version = args.matching or recipe.ORIGINAL
    if (args.root / 'versions.json').exists():
        version = recipe.matching(args.root)
        require(not args.matching or args.matching == version, 'matcher differs from versions.json')
    q = args.root / 'Q'
    rows, present, checks = pr.read(q, args.root / 'R')
    report = args.root / 'R/present/reports/external-mixes-truth-present.json'
    check_native_spans(json.loads(report.read_text()), present)
    design = json.loads((q / 'plays.json').read_text())
    saved = json.loads((args.root / 'score.json').read_text())
    result = historical(rows, present, checks, saved, json.loads(args.rescues.read_text()), version)
    continuous = {r['name']: r['one'] for r in saved['continuous']['plays_each']}
    early = []
    results, result['diagnostics'] = audit(rows, present, continuous, early)
    require(len(early) == 4, 'early cases differ')
    if args.early:
        with args.early.open('x') as out:
            json.dump(early, out, indent=2)
    result['early'] = early_summary(early)
    result['overlap_differences'] = sum(f['any'] != f['event'] for r, f in results)
    for score in SCORES:
        result[score] = summarize(results, score, design)
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
