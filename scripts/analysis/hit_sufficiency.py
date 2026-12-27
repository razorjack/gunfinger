"""1070. Aggregate checks on saved development outputs only."""

import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fixed_hit_replay as fh
import reproduce_public as runner
from fixed_hit_replay import pr, require, sc, wr

SCORE = runner.REFERENCES[runner.ORIGINAL].score
PAIRS = (('W240', 'V240'), ('W187', 'V200'))
PUBLIC = dict(W240='W2@240', V240='V3@240', W187='W2@187', V200='V3@200', D='L2r@240')


def paired(plays):
    """Count targets within each outcome, allowing overlap between outcomes."""
    tables = {}
    for w, v in PAIRS:
        cells = defaultdict(lambda: defaultdict(list))
        for (target, length, join), found in plays.items():
            side = {(True, True): 'both', (True, False): 'W', (False, True): 'V',
                    (False, False): 'neither'}[w in found, v in found]
            for key in ('all', f'{length:g} {join}', f'{length:g}', join):
                cells[key][side].append(target)
                for rule in (w, v):
                    if rule in found:
                        cells[key][rule].append(target)
        tables[w + '/' + v] = {
            k: {s: [len(c[s]), len(set(c[s]))] for s in ('both', 'W', 'V', 'neither', w, v)}
            for k, c in cells.items()}
    return tables


def inclusion(record, counts):
    accepted = {k: set() for k in PUBLIC}
    require((record['frames_per_second'], record['window_frames'], record['reach_frames'],
             record['floor_hits']) == (62.5, 625, 24, 40), 'geometry changed')
    for d in record['first']:
        if not d.get('measured'):
            require(d['hits'] < 40, 'missing replay above floor')
            counts['unmeasured'] += 1
            continue
        c = wr.Candidate(d, record)
        zero, shifted = c.at(0), c.at(5)
        ids = {i for _, group in zero + shifted for i in group}
        pooled = len(ids) if len(zero) + len(shifted) >= 3 else 0
        two = d['hits'] if d['windows'] >= 2 else 0
        recount = max(c.today(0), c.today(5))
        strengths = dict(W240=two, W187=two, V240=pooled, V200=pooled, D=recount)
        passed = {k for k, strength in strengths.items()
                  if strength >= (240 if k == 'D' else int(k[1:]))}
        require(not passed.intersection(('W240', 'D')) or 'V240' in passed,
                'candidate containment failed')
        counts['measured'] += 1
        counts.update('fits ' + k for k in passed)
        for k in passed:
            accepted[k].add(d['asset'])
    require(accepted['W240'] | accepted['D'] <= accepted['V240'], 'file containment failed')
    counts.update({'files ' + k: len(v) for k, v in accepted.items()})
    return accepted


def verify_public(root):
    version = runner.matching(root)
    q, runs = root / 'Q', root / 'R'
    require(sc.sha256_file(q / 'digests.txt') == runner.DIGESTS
            and sc.sha256_file(root / 'score.json') == runner.REFERENCES[version].score,
            'audio or score digest differs for ' + version)
    design, score, previous, fixed, summary, versions = [
        json.loads((root / (name + '.json')).read_text())
        for name in ('Q/plays', 'score', 'rescues', 'aggregate', 'summary', 'versions')]
    checks = runner.compare(score, previous, fixed, version)
    require(summary['checks'] == checks and summary['versions'] == versions
            and summary['audio_digests'] == 843 and summary['design_sha256'] == pr.DESIGN,
            '1062 summary mismatch')
    rows, present, native = pr.read(q, runs)
    for fold in runner.FOLDS:
        for record in wr.read_evidence(runs / fold / 'evidence.jsonl').values():
            fh.validate(record)
    report = runs / 'present/reports/external-mixes-truth-present.json'
    fh.check_native_spans(json.loads(report.read_text()), present)
    old = fh.historical(rows, present, native, score, previous, version)
    continuous = {r['name']: r['one'] for r in score['continuous']['plays_each']}
    early = []
    results, old['diagnostics'] = fh.audit(rows, present, continuous, early)
    old['early'] = fh.early_summary(early)
    old['overlap_differences'] = sum(f['any'] != f['event'] for r, f in results)
    for method in fh.SCORES:
        old[method] = fh.summarize(results, method, design)
    require(json.loads(json.dumps(old)) == fixed, '1031 mismatch')
    require(not old['diagnostics']['classification_changes'], 'continuous classification changed')
    return results, present, continuous, previous, score, len(checks)


def regroup(c, frozen, seconds):
    """Independently check the first winning band, keeping IDs through ties."""
    groups = defaultdict(list)
    for i in frozen:
        groups[int((c.frames[i] + seconds * c.fps) / c.window)].append(i)
    selected, ties = set(), 0
    for group in groups.values():
        ordered = sorted(group, key=c.devs.__getitem__)
        best = (0, 0)
        tied = False
        end = 0
        for start, i in enumerate(ordered):
            while end < len(ordered) and c.devs[ordered[end]] - c.devs[i] <= 2:
                end += 1
            if end - start > best[1] - best[0]:
                best = (start, end)
                tied = False
            elif end - start == best[1] - best[0]:
                tied = True
        if best[1] - best[0] >= 3:
            selected.update(ordered[best[0]:best[1]])
            ties += tied
    return groups, selected, ties


def diagnostic(c, label):
    f = fh.replay(c, label)
    frozen = f['frozen']
    s = f['C']  # The selection, without 1030's additional no-loss requirement.
    zero = fh.select(c, frozen, fh.grid(c, 0))
    groups, kept, ties = regroup(c, frozen, 5)
    require(frozen == {i for i in f['zero'].ids
                       if label[0] * c.fps <= c.frames[i] <= label[1] * c.fps},
            'frozen IDs differ')
    require(kept == s.ids <= frozen and not f['period_moves']
            and fh.select(c, frozen, fh.grid(c, 15)) == s, 'frozen selection changed')
    result = Counter(plays=1, ties=ties, repeated=len(frozen) - len({
        (c.frames[i], c.devs[i]) for i in frozen}))
    for k in ('A', 'B'):
        result[k + ' equals survivors'] += f[k].ids == kept
        result[k + ' includes survivors'] += kept <= f[k].ids
        result[k + ' restores lost'] += bool((frozen - kept) & f[k].ids)
        result[k + ' drops'] += bool(frozen - f[k].ids)
        result[k + ' adds'] += bool(f[k].ids - frozen)
    result[f"equal F={f['A'].ids == frozen}, Z={f['A'].ids == f['zero'].ids}"] += 1
    lost = frozen - kept
    if lost:
        result[f'lost {len(lost)}'] += 1
        bins = fh.grid(c, 0)
        for rank, (_, group) in enumerate(sorted(groups.items()), 1):
            if len(group) < 3:
                result['small bins'] += 1
            if lost.intersection(group):
                result[f'loss bin {rank}/{len(groups)}'] += 1
                source = {bins[i] for i in group}
                ds = [c.devs[i] for i in group]
                result['adjacent wide'] += (len(source) == 2 and max(source) - min(source) == 1
                                            and max(ds) - min(ds) > 2)
    result['full zero fail'] += not f['zero'].passes()
    result['frozen zero fail'] += not zero.passes()
    result['enough windows'] += s.windows >= 3
    result['enough hits'] += len(s.ids) >= 240
    result['numerical'] += s.passes()
    spans = [s.span] if s.passes() and s.span else []
    result['emitted'] += bool(spans)
    merged = sc.merge(spans)
    result['merged'] += bool(merged)
    scored = sc.score_play({'target': merged}, 'target', label)
    for method in fh.SCORES:
        span_ok = bool(spans) and fh.credited(s.span, label, method)
        result[method + ' span'] += span_ok
        result[method + ' event'] += scored[method]
        stages = [('original', not f['zero'].passes()), ('restricted', not zero.passes()),
                  ('windows', s.windows >= 3), ('hits', len(s.ids) >= 240),
                  ('emission', spans), ('span', span_ok), ('merge', merged),
                  ('credit', scored[method])]
        first = next((name for name, ok in stages if not ok), 'pass')
        result[method + ' first ' + first] += 1
    return result


def public(root):
    results, present, continuous, previous, score, checks = verify_public(root)
    counts, opportunities = Counter(), Counter()
    groups = defaultdict(Counter)
    plays = {s: {} for s in fh.SCORES}
    targets = defaultdict(set)
    cells = defaultdict(Counter)
    for row, flags in results:
        rec, t = present[row['name']], row['target']
        files = inclusion(rec, counts)
        replay = sc.Record(rec)
        for k, rule in PUBLIC.items():
            name, h = rule.split('@')
            require(files[k] == set(replay.events(name, int(h))), 'public file discrepancy')
        key = t, row['length'], row['join']
        for method in fh.SCORES:
            plays[method][key] = {k for k, rule in PUBLIC.items() if row['present'][rule][method]}
            for rule in pr.RULES:
                if row['present'][rule][method]:
                    targets[rule, method].add(t)
        group = pr.group(row, 'any')
        require(group == pr.group(row, 'event'), 'rescue groups differ')
        cell = cells[sc.cell(row)]
        cell[group] += 1
        if group != 'default':
            opportunities[f'{group} feasible={bool(continuous[row["name"]])}'] += 1
        if group not in ('both', 'second_only'):
            continue
        candidates = replay.target_first[t]
        require(len(candidates) == 1, 'expected one measured target fit per rescue')
        result = diagnostic(candidates[0], row['label'])
        stage = 'strict' if 'C' in flags['any'] else 'loss' if 'B' in flags['any'] else 'outside B'
        for name in ('all', group, stage):
            groups[name].update(result)
            targets[name].add(t)
        cell[stage] += 1
        for method in fh.SCORES:
            if result[method + ' first pass']:
                cell[method] += 1
                targets[method].add(t)
    return dict(checks=checks, inclusion=counts, opportunities=opportunities, groups=groups,
                targets={k: len(v) for k, v in targets.items() if isinstance(k, str)},
                same_targets=all(v == targets[pr.RULES[0], 'any'] for k, v in targets.items()
                                 if isinstance(k, tuple)), ever=len(targets[pr.RULES[0], 'any']),
                cells=cells, uncertainty=previous['any']['uncertainty'],
                coverage={k: score['found'][k]['all'] for k in pr.RULES},
                pairs={k: paired(v) for k, v in plays.items()})


def private():
    import scoring_audit as sa

    rows, native = sa.play_rows(sa.snapshot())
    require(native == Counter(replayed=18485, clamps=2), '1040 replay changed')
    expected = dict(L=2418, S=2894, D=2897, W240=3643, V240=3647, W187=3792, V200=3772)
    counts = Counter()
    with (sa.ROOT / sa.bundle.S137_FRESH[2]).open() as stream:
        for line in stream:
            rec = json.loads(line)
            require(not any(d.get('clamped') and (d.get('measured') or d['hits'] >= 40)
                            for d in rec['first'] + rec['second']), 'unexpected clamp')
            accepted = inclusion(rec, counts)
            historical = sa.passing(rec)
            require(all(files == historical[k] for k, files in accepted.items()),
                    'private file discrepancy')
    out = dict(native=native, inclusion=counts)
    for mode in ('inclusive', 'exact'):
        all_plays = {key: pair[mode]['found'] for key, pair in rows.items()}
        short = {key: found for key, found in all_plays.items() if key[1] <= 25}
        for data, extra in ((short, 0), (all_plays, 1600)):
            totals = Counter(k for found in data.values() for k in found)
            require(all(totals[k] == n + extra for k, n in expected.items()), '0794 margins changed')
        rescues = Counter(sa.rescue(f) for f in all_plays.values())
        require([rescues[k] for k in ('shared', 'search', 'recount')] == [469, 7, 10],
                '1042 rescue counts changed')
        causes = Counter()
        for key, found in short.items():
            if 'L' not in found:
                causes[rows[key][mode]['reason'] + ' W=' + str('W240' in found)
                       + ' V=' + str('V240' in found)] += 1
        out[mode] = dict(short=paired(short), overall=paired(all_plays),
                         misses=causes, rescues=rescues)
    out['credit_changes'] = sum(r['inclusive']['found'] != r['exact']['found'] for r in rows.values())
    return out


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    branches = parser.add_subparsers(dest='branch', required=True)
    branches.add_parser('public').add_argument('root', type=Path)
    branches.add_parser('private')
    args = parser.parse_args()
    output = public(args.root) if args.branch == 'public' else private()
    print(json.dumps(output, indent=2, sort_keys=True))
