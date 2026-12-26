"""1270. Count discovery once per catalogue. Compare rules only for reported names."""

from collections import Counter, defaultdict
from itertools import combinations, product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chain_evidence as evidence
import chain_model as m
from chain_probe import batch, old, require, safe, scratch, write
from period_score import ladder
from short_timing import ARMS, RULES, PHASES, SHORT


def state(a, b):
    if a:
        return 'both' if b else 'loss'
    return 'gain' if b else 'neither'


def absence(lines):
    if not lines:
        return 'empty'
    if len({x.window for x in lines}) == 1:
        return 'single'
    return 'unlinked' if not m.edges(lines) else 'linked'


def barrier(raw, kept):
    stage = absence(raw)
    if stage == 'linked':
        return 'distinct' if not m.edges(kept) else 'chaining'
    return stage


def obstacles(lines):
    return {'+'.join(m.failures(a, b)) for a, b in combinations(
        sorted(lines, key=lambda x: x.window), 2) if a.window != b.window}


def displaced(raw, counts):
    kept, lost = m.distinct(raw)
    for x, y in lost.items():
        counts['removed'] += 1
        counts['removed_tie'] += x.hits == y.hits
    for a, b in m.edges(raw):
        counts['raw_edges'] += 1
        if a in lost or b in lost:
            counts['removed_edges'] += 1
            counts['tie_edges'] += any(x in lost and x.hits == lost[x].hits for x in (a, b))
            x, y = lost.get(a, a), lost.get(b, b)
            counts['blocker/' + ('+'.join(m.failures(x, y)) or 'still_linked')] += 1
    return kept


def graph(lines):
    order = sorted(range(len(lines)), key=lambda i: lines[i].window)
    return {(i, j) for i, j in combinations(order, 2)
            if lines[i].name == lines[j].name and not m.failures(lines[i], lines[j])}


def check_translation(item, direction):
    lines = [m.translate(x, direction) for x in item.raw]
    kept, _ = m.distinct(lines)
    require(kept == [m.translate(x, direction) for x in item.search.lines],
            'translation changed line selection')
    require(graph(lines) == graph(item.raw) and graph(kept) == graph(item.search.lines),
            'translation changed link graph')
    m.verify(kept, item.search.proposed, item.search.selected)


def rungs(a, b):
    counts = Counter()
    for (rung, _), (kind, checks) in zip(a.rungs.items(), ladder(a.rungs, b.rungs), strict=True):
        require(kind == m.group(rung[1]), 'hop class')
        counts.update({kind+'/'+k: int(v) for k, v in checks.items()})
        for role in ('all', 'source'):
            def matches(x):
                return m.rung(x) == rung and (role == 'all' or x.name == '0.wav')

            x = [l for l in a.raw if matches(l)]
            y = [m.translate(l, -1) for l in b.raw if matches(l)]
            counts[kind+'/'+role+'_exact_diff'] += x != y
            counts[kind+'/'+role+'_diff'] += not m.equivalent(x, y)
        if kind != 'remainder':
            def postings(item, period):
                return {(w-period, n): (anchor, frame-period*625*rung[1], ref)
                        for (p, s, w), hits in item.posts.items() if (p, s) == rung
                        for n, (anchor, frame, ref) in enumerate(hits)}
            x, y = postings(a, 0), postings(b, 1)
            same = x.keys() == y.keys() and all(i == j and r == t and abs(f-g) <= 1e-8
                                                 for k, (i, f, r) in x.items()
                                                 for j, g, t in [y[k]])
            counts[kind+'/posting_diff'] += not same
    return counts


def role_lines(lines, name):
    return [x for x in lines if x.name == name]


def history(a, b, name):
    left, right = [item.search.chains(name) for item in (a, b)]
    result = Counter(n=1)
    result[state(left, right)] += 1
    lines = [role_lines(item.search.lines, name) for item in (a, b)]
    result['lines_changed'] += not m.equivalent(lines[0], [m.translate(x, -1) for x in lines[1]])
    if left and right:
        result['chains_changed'] += (len(left) != len(right) or any(
            not m.equivalent(x, [m.translate(l, -1) for l in y]) for x, y in zip(left, right)))
    if not left or not right:
        for i, chains in enumerate((left, right)):
            if not chains:
                result['absent/'+absence(lines[i])] += 1
    return result


def support(success, failure, delta, counts):
    chain, = success.search.chains('0.wav')
    keep = role_lines(failure.search.lines, '0.wav')
    raw = role_lines(failure.raw, '0.wav')
    counts['success_length/'+str(len(chain))] += 1
    counts['minimum_hits/'+str(min(l.hits for l in chain))] += 1
    counts['any_three'] += any(l.hits == 3 for l in chain)
    counts['any_neighbour'] += any(m.neighbour(l.speed) for l in chain)
    counts['any_unit'] += any(l.speed == 1 for l in chain)
    counts['any_remainder'] += any(m.group(l.speed) == 'remainder' for l in chain)
    counts['success_steps/' + ','.join(str(round((l.speed-1)/.004)) for l in chain)] += 1
    for line in chain:
        other = m.translate(line, delta)
        key = (*m.rung(line), other.window)
        best = failure.maxima.get(key, 0)
        kind = m.group(line.speed)
        counts[f'endpoint/{kind}'] += 1
        counts[f'endpoint/{line.playback}/{round((line.speed-1)/.004)}'] += 1
        counts[f'best/{kind}/{min(best, 3)}'] += 1
        counts[f'hits/{kind}/{line.hits}'] += 1
        counts[f'posts/{kind}/success'] += len(success.posts[*m.rung(line), line.window])
        counts[f'posts/{kind}/failure'] += len(failure.posts.get(key, []))
        t = m.centre(other)

        def similar(lines):
            return any((*m.rung(x), x.window) == key and abs(m.at(x, t)-m.at(other, t)) <= 4
                       for x in lines)

        label = ('below_three' if best < 3 else 'no_matching_raw_line' if not similar(raw)
                 else 'removed' if not similar(keep) else 'retained')
        counts[f'counterpart/{kind}/{label}'] += 1


def diagnose(a, b):
    counts = Counter(n=1)
    raw = [role_lines(item.raw, '0.wav') for item in (a, b)]
    chains = [item.search.chains('0.wav') for item in (a, b)]
    for item, lines, found in zip((a, b), raw, chains, strict=True):
        kept = displaced(lines, counts)
        search = m.discover(kept)
        require(search.chains('0.wav') == found and len(found) <= 1, 'source multiplicity')
        counts.update(search.ties)
        counts['edges'] += len(m.edges(kept))
        counts['used_edges'] += sum(len(c)-1 for c in found)
        counts['unit_windows/'+str(len({l.window for l in lines if l.speed == 1}))] += 1
        counts['units_link'] += bool(m.edges([l for l in lines if l.speed == 1]))
        if not found:
            reason = barrier(lines, kept)
            counts['barrier/'+reason] += 1
            counts['kept/'+absence(kept)] += 1
            for stage, group in [('raw', lines), ('kept', kept)]:
                if absence(group) == 'unlinked':
                    counts[stage+'/failures/' + '|'.join(sorted(obstacles(group)))] += 1
    swapped = [m.transplant(raw[0], raw[1], -1), m.transplant(raw[1], raw[0], 1)]
    for label, item in zip(('early', 'late'), swapped, strict=True):
        counts[label+'/proposal'] += bool(item.proposed)
        counts[label+'/selected'] += bool(item.selected)
        counts[label+'/eligible'] += any(m.weight(item.lines, ids) >= 10 for ids in item.selected)
    status = state(*chains)
    counts['swap/'+state(*(x.proposed for x in swapped))] += 1
    if status in ('gain', 'loss'):
        i = int(status == 'gain')
        success, failure = (a, b)[i], (a, b)[1-i]
        support(success, failure, 1-2*i, counts)
        counts['restored'] += bool(swapped[1-i].proposed)
        counts['removed_reverse'] += not swapped[i].proposed
        counts['both_directions'] += bool(swapped[1-i].proposed and not swapped[i].proposed)
        forward, reverse = ('early', 'late') if i else ('late', 'early')
        counts['eligible_restored'] += counts[forward+'/eligible']
        counts['eligible_removed'] += not counts[reverse+'/eligible']
        counts['eligible_both'] += bool(counts[forward+'/eligible'] and not counts[reverse+'/eligible'])
        counts['same_restored'] += any(m.equivalent(chains[i][0], [m.translate(l, 2*i-1) for l in c])
                                      for c in swapped[1-i].chains('0.wav'))
    return counts


def summarize_family(record):
    observations, answers = record
    rows = defaultdict(Counter)
    for q, phase, arm in product(SHORT, PHASES, ARMS):
        kind = 'partial' if q['kind'] in batch.SIDES else q['kind']
        cases = [(q['key'], phase, p, arm) for p in (0, 1)]
        a, b = [observations[c] for c in cases]
        prefix = f'{kind}/{arm}/{phase}'
        reports = {r: [answers[c, r] for c in cases] for r in RULES}
        for rule, (left, right) in reports.items():
            rows[prefix+'/'+rule].update(evidence.prior.transition(left, right, q['kind']))
        copy_changes = 0
        for n, role in enumerate(ARMS[arm]):
            name = f'{n}.wav'
            counts = history(a, b, name)
            stage = state(a.search.chains(name), b.search.chains(name))
            for rule, (left, right) in reports.items():
                answer = state(role in left, role in right)
                counts[f'{rule}/{stage}/{answer}'] += 1
            rows[prefix+'/'+role].update(counts)
            if role in 'bc':
                copy_changes += stage in ('gain', 'loss')
        rows[prefix].update(n=1, copy_files=copy_changes, copy_queries=bool(copy_changes))
        if kind != 'partial' or arm != 'present':
            continue
        rows[f'rungs/{phase}'].update(rungs(a, b))
        stage = state(a.search.chains('0.wav'), b.search.chains('0.wav'))
        change = state(*('a' in names for names in reports['shifted']))
        category = 'flip' if change in ('gain', 'loss') else 'stable'
        result = diagnose(a, b)
        alignment = 'offset' if old.residues(q, phase)[0] else 'aligned'
        fit_state = state(*[any(item.search.lines[ids[0]].name == '0.wav' for ids in item.fits)
                            for item in (a, b)])
        require(stage == fit_state, 'source fit transition')
        if stage in ('gain', 'loss') and category == 'flip':
            require(alignment == 'offset' and stage == change, 'source cohort')
        for label in ('all', alignment, q['kind'], q['join'], str(q['onset']), stage,
                      stage+'/'+category, category, alignment+'/'+stage):
            rows[f'source/{phase}/{label}'].update(result)
        if stage in ('gain', 'loss'):
            rows[f'one/{phase}/{category}'].update(result)
            for label in (q['join'], q['onset'], stage):
                rows[f'one/{phase}/{category}/{label}'].update(result)
            rows['one/all/'+category].update(result)
    return rows


def summarize(records):
    rows = defaultdict(Counter)
    for record in records:
        for key, counts in summarize_family(record).items():
            rows[key].update(counts)
            rows[key].update({k+'_families': 1 for k, n in counts.items() if n})
    tests = {}
    for phase, gains, losses in ((0, 11, 17), (64, 20, 19)):
        c = rows[f'one/{phase}/flip']
        require(c['n'] == gains+losses and rows[f'one/{phase}/flip/gain']['n'] == gains
                and rows[f'source/{phase}/all']['n'] == 288, '1262 reconciliation')
        tests[str(phase)] = dict(distinct=2*c['barrier/distinct'] > c['n'],
                                 swap=2*c['both_directions'] > c['n'])
        r = rows[f'rungs/{phase}']
        tests[str(phase)]['translates'] = all(
            r[group+'/'+k] == 0 for group in ('unit', 'divides')
            for k in ('peaks', 'pairs', 'bins', 'source_diff', 'posting_diff'))
        tests[str(phase)]['remainder'] = r['remainder/peaks'] == 288*74
    return dict(tests=tests, rows=rows)


def main(dest, pin, output):
    evidence.output(output)
    require(safe(dest).parent == scratch() and dest.name.startswith('run'), 'session run')
    evidence.run.sources()
    evidence.baseline()
    records = evidence.verified(dest, pin)
    for observations, _ in records:
        for (_, _, period, _), item in observations.items():
            if item.raw:
                check_translation(item, 1-2*period)
    print('Reports, postings, original and translated discovery verified', flush=True)
    result = summarize(records)
    write(output, result)
    print(result['tests'])


if __name__ == '__main__':
    main(Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]))
