"""1160. Read saved summaries only. Redirect the entire output to private scratch."""

import argparse
import ast
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import random
import re


CHOICES = ('same', 'same-title', 'different-version', 'shared', 'chance', 'unsure')
RULES = {
    'today': ('L', 240), 'second-grid': ('L+S', 240), 'shifted-240': ('L2r', 240),
    'two-windows-240': ('W2', 240), 'overlapping-200': ('V3', 200),
    'overlapping-242': ('V3', 242),
}


def check(condition, message):
    if not condition:
        raise ValueError(message)


def edge(a, b):
    check(a and b and a != b, 'invalid pair')
    return tuple(sorted((a, b)))


def question_id(files):
    h = 0xcbf29ce484222325
    for part in ('relation', *edge(*files)):
        for byte in part.encode() + b'\0':
            h = ((h ^ byte) * 0x100000001b3) & 0xffffffffffffffff
    return f'relation-{h:016x}'


def questions(packs):
    index = {}
    for pack, rows in packs.items():
        for number, q in enumerate(rows, 1):
            ident = q['id']
            check(ident == question_id(q['files']) and ident not in index, 'question identity')
            check(q['title'].startswith(f'{number}. ') and q['kind'] == 'relation'
                  and q['effect'] == {'type': 'log'}, 'number, kind or effect')
            check(tuple(c['value'] for c in q['choices']) == CHOICES, 'unexpected choices')
            for name, lane in zip(q['files'], q['lanes'], strict=True):
                suffix = '/' + name.removeprefix('second-library/')
                check(lane['pieces'] and all(p['file'].endswith(suffix)
                      for k in ('pieces', 'main', 'from_start') for p in lane.get(k, [])),
                      'lane does not match file')
            index[ident] = (pack, number, q)
    return index


def replay(raw, checkpoint, index):
    size, digest, last = re.search(
        r'^log prefix (\d+) ([0-9a-f]{64}) last seq (\d+)$', checkpoint, re.M).groups()
    prefix = raw[:int(size)]
    check(len(prefix) == int(size) and hashlib.sha256(prefix).hexdigest() == digest
          and prefix.endswith(b'\n') and prefix.count(b'\n') == int(last), 'log prefix')
    active = []
    histories = defaultdict(list)
    later = []
    frozen = None
    for seq, line in enumerate(raw.split(b'\n'), 1):
        # Only decode a record after matching the question field.
        key = re.search(rb'"question"\s*:\s*"([^"]+)"', line)
        if not key or key[1].decode() not in index:
            continue
        row = json.loads(line)
        ident = row['question']
        pack, number, q = index[ident]
        check(row['seq'] == seq and all(row[k] == q[k] for k in ('kind', 'files', 'title'))
              and row['choice'] in CHOICES and 'verdict_line' not in row, 'log correspondence')
        event = (seq, row['action'], row['choice'], row.get('undoes'), row['time'])
        if seq > int(last):
            later.append((pack, number, event))
            if frozen is None:
                frozen = active.copy()
        else:
            histories[ident].append(event)
        if row['action'] == 'answer':
            active.append((seq, ident, row['choice']))
        else:
            check(row['action'] == 'undo' and row['verdicts'] == 'none' and active
                  and active.pop() == (row['undoes'], ident, row['choice']), 'invalid undo')
    latest = {i: v for _, i, v in (active if frozen is None else frozen)}
    current = {i: v for _, i, v in active}
    effective = [(p, n, current.get(i)) for i, (p, n, _) in index.items()
                 if latest.get(i) != current.get(i)]
    check(latest.keys() == index.keys(), 'incomplete listening')
    approval = [(p, n, latest[i], histories[i]) for i, (p, n, _) in index.items()]
    return {edge(*q['files']): latest[i] for i, (_, _, q) in index.items()}, approval, dict(events=later, effective=effective)


def decisions(paths):
    rows = []
    for path in paths:
        for line in path.read_text().splitlines():
            if line.strip() and not line.startswith('#'):
                verdict, a, b = line.split('\t')
                check(verdict in ('same', 'different', 'same-title'), 'unknown decision')
                rows.append((edge(a, b), verdict))
    return rows


def conflicts(prior, answers, no_credit=None):
    """Collapse explicit copies only for contradiction checks, never for a score join."""
    parent = {}

    def root(a):
        while a in parent:
            a = parent[a]
        return a

    rows = prior + list(answers.items())
    for (a, b), v in rows:
        if v == 'same' and root(a) != root(b):
            parent[root(a)] = root(b)
    labels = defaultdict(set)
    for (a, b), v in rows:
        if v not in ('same', 'unsure'):
            labels[tuple(sorted((root(a), root(b))))].add(v)
    excluded = tuple(sorted(map(root, no_credit))) if no_credit else None
    return [(pair, sorted(v)) for pair, v in labels.items()
            if pair[0] == pair[1] or len(v - {'different'}) > 1
            or (pair == excluded and 'same-title' in v)]


def selection(source, coverage, maker, rows):
    """Read string constants and concatenations in the producer as text. Never import it."""
    strings = {}

    def literal(node):
        if isinstance(node, ast.Name):
            return strings[node.id]
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
            return literal(node.left) + literal(node.right)
        return ast.literal_eval(node)

    for node in ast.parse(source).body:
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name):
            name = node.targets[0].id
            if name in ('L', 'Y', 'S', 'P1', 'P2', 'P3'):
                strings[name] = literal(node.value)
            if name == 'CANDIDATES':
                candidates = [tuple(map(literal, item.elts)) for item in node.value.elts]
    kept = []
    for (key, a, b), line in zip(candidates, coverage.splitlines(), strict=True):
        token, state = line.split('\t')
        check(token == key, 'coverage order')
        if state == 'open':
            kept.append([a, b])
    check(kept == [q['files'] for q in rows], 'pack selection')
    why = next(n.value for n in ast.parse(maker).body
               if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name)
               and n.targets[0].id == 'WHY')
    for (a, b), item in zip(kept, why.elts, strict=True):
        check(literal(item.elts[0]) in a and literal(item.elts[1]) in b, 'producer order')


def response(answers, a, b):
    return answers.get(edge(a, b), 'unlinked')


def by_pair(rows, answers):
    return Counter(response(answers, a, b) for a, b in rows)


def band_share(sizes, counts):
    total = sum(sizes)
    return {key: round(sum(n * c[key] / c.total() for n, c in zip(sizes, counts, strict=True))
                       / total, 6) for key in (*CHOICES, 'missing')}


def verify_order(draw, deliberate, delivered, ordered):
    check([edge(r['played'], r['named']) for r in draw] == ordered, 'registered positions')
    positions = list(range(len(draw) + len(deliberate)))
    random.Random(2382).shuffle(positions)
    rows = draw + deliberate
    check([[rows[i]['played'], rows[i]['named']] for i in positions if rows[i]['delivered']]
          == [q['files'] for q in delivered], 'delivery order')


def sample_audit(sample, strongest, delivered, answers):
    deliberate = sample['on_purpose']
    drawn = sample['sampled']
    def key(r):
        return edge(r['played'], r['named'])

    exclude = set(map(key, deliberate))
    check(len(exclude) == len(deliberate) == 10 and len(set(map(key, drawn + deliberate))) == 62,
          'sample uniqueness')
    check(all(r['delivered'] and r['probability'] == 1 for r in deliberate)
          and {(r['played'], r['named']) for r in drawn + deliberate if r['delivered']}
          == {tuple(q['files']) for q in delivered}, 'delivery')
    frame = {}
    for r in strongest:
        check(round(r['level'] / {'L': 240, 'R': 72}[r['engine']], 4) == r['strength'],
              'strength scale')
        if r['cls'] in ('f', 'd1', 'd2') and key(r) not in exclude:
            if key(r) not in frame or r['strength'] > frame[key(r)]['strength']:
                frame[key(r)] = r
    bands = [[.25, .5], [.5, .75], [.75, 1.], [1., None]]
    check(sample['bands'] == bands and sample['per_band'] == 13 and sample['seed'] == 2381,
          'sampling plan')
    counts, sizes, ordered = [], [], []
    rng = random.Random(2381)
    classes = defaultdict(Counter)
    for i, (lo, hi) in enumerate(bands):
        members = {k: v for k, v in frame.items() if lo <= v['strength'] and
                   (hi is None or v['strength'] < hi)}
        n = len(members)
        sizes.append(n)
        # Reconstruct only the original positions. No new sample or alternative seed.
        keys = sorted(members)
        ordered.extend(keys[j] for j in sorted(rng.sample(range(n), 13)))
        check(n == sample['frame_by_band'][str(i)], 'band size')
        counts.append(Counter())
        for r in drawn:
            if r['band'] != i:
                continue
            check(r['band_size'] == n and r['probability'] == round(13 / n, 6)
                  and all(r[k] == v for k, v in members[key(r)].items()), 'sample evidence')
            value = answers[key(r)] if r['delivered'] else 'missing'
            counts[i][value] += 1
            classes[r['cls']][value] += 1
    check(sizes == [169, 46, 16, 103] and len(frame) == 4284
          and [c.total() for c in counts] == [13] * 4, 'sampling frame')
    verify_order(drawn, deliberate, delivered, ordered)
    shares = band_share(sizes, counts)
    return dict(sizes=sizes, bands=counts, classes=classes, weighted=shares,
                upper={k: round(shares[k] + shares['missing'], 6) for k in CHOICES},
                deliberate=by_pair(exclude, answers))


def window_errors(errors, answers):
    result = {}
    for rule, groups in errors.items():
        result[rule] = {}
        for arm in ('present', 'absent'):
            g = groups[arm + ' d']
            pairs = set(map(tuple, g['pairs']))
            queries = set(map(tuple, g['query_pairs']))
            check(len(pairs) == g['recording_file'] and len(queries) == g['query_file']
                  and {b for _, b in pairs} == {b for _, b in queries}, '0794 units')
            names = defaultdict(set)
            for a, b in pairs:
                names[b].add(a)
            counts = Counter()
            brief = Counter()
            for q, b in queries:
                value = response(answers, next(iter(names[b])), b) if len(names[b]) == 1 else 'ambiguous'
                counts[value] += 1
                condition = Path(q).parent.name
                if condition.startswith(('amid11s-', 'amid15s-', 'amid20s-', 'amid22.1s-', 'amid25s-')):
                    brief[value] += 1
            base = groups if rule == 'L@240' else errors['L@240']
            added = pairs - set(map(tuple, base[arm + ' d']['pairs']))
            previous = set(map(tuple, base[arm + ' d']['query_pairs']))
            affected = {q for q, _ in queries}
            new_queries = affected - {q for q, _ in previous}
            result[rule][arm] = dict(pairs=by_pair(pairs, answers), queries=counts, brief=brief,
                                     extra=by_pair(added, answers), affected=len(affected),
                                     extra_query_files=len(queries - previous), newly_affected=len(new_queries),
                                     new_controls=sum(Path(q).parent.name == 'control' for q in new_queries),
                                     sources=len({a for a, _ in pairs}))
    return result


def control_errors(score, answers):
    out = {}
    for condition, table in score['counts'].items():
        rows = [r for r in score['named'] if r['condition'] == condition]
        check(len({r['query'] for r in rows}) == len({r['played'] for r in rows})
              == len({(r['query'], r['played']) for r in rows}), '0921 query mapping')
        for r in rows:
            v = r['strengths']
            check({rule for rule, (k, h) in RULES.items() if v[k] >= h
                   or (rule == 'overlapping-242' and v['L'] >= 240)} == set(r['rules']),
                  '0921 rule')
        out[condition] = {}
        for rule, totals in table.items():
            named = [r for r in rows if rule in r['rules']]
            extra = [r for r in named if 'today' not in r['rules']]
            def units(items):
                return {(r['query'], r['file']) for r in items}
            def labels(items):
                return by_pair([(r['played'], r['file']) for r in items], answers)
            check(len(units(named)) == len(named) == totals['query_file_pairs'] == totals['recording_file_pairs']
                  and len({r['query'] for r in named}) == totals['named']
                  and len({r['query'] for r in extra}) == totals['beyond_today']
                  == len(set(totals['beyond_today_recordings'])), '0921 units')
            other = [r for r in extra if 'second-grid' not in r['rules']]
            per_query = defaultdict(list)
            for r in named:
                per_query[r['query']].append(response(answers, r['played'], r['file']))
            combinations = Counter('+'.join(sorted(v)) for v in per_query.values())
            out[condition][rule] = dict(named=labels(named), extra=labels(extra),
                                        beyond_second=labels(other), combinations=combinations,
                                        groups=Counter(r['group'] for r in named))
    for comparison in score['readings']:
        a, b = comparison['rule'], comparison['against']
        table = score['counts']['control']
        sets = [set(table[r]['beyond_today_recordings']) for r in (a, b)]
        queries = [{x['query'] for x in score['named'] if x['condition'] == 'control'
                    and r in x['rules'] and 'today' not in x['rules']} for r in (a, b)]
        for i, field in enumerate(('only_rule', 'only_against')):
            diff = sets[i] - sets[1-i]
            check(diff == set(comparison[field]) and len(diff) == len(queries[i] - queries[1-i]),
                  '0921 paired additions')
    return out


def control_links(rows, answers, pending):
    """Check links absent from the pack-only target table, keeping the listener source."""
    titles = {p for p, label in pending if label == 'same-title'}
    earlier = Counter()
    blends = {}
    for r in rows:
        if r['condition'] == 'control':
            if edge(r['played'], r['file']) in titles:
                earlier.update(r['rules'])
        else:
            chunk, n = r['query'].rsplit('#', 1)
            blends[chunk, int(n)] = r['played']
    linked = Counter()
    for r in rows:
        if r['condition'] == 'control':
            continue
        chunk, n = r['query'].rsplit('#', 1)
        # 0920 uses the next blend excerpt within each 166-query chunk.
        partner = blends.get((chunk, (int(n) + 1) % 166))
        target = response(answers, r['played'], r['file'])
        other = response(answers, partner, r['file']) if partner else 'unavailable'
        linked[f'{target} / {other}'] += 1
    return dict(pending_titles=earlier, target_and_partner=linked)


def placement_links(score, maker, questions14, answers, markers):
    """Cross-check the case described in 0941 and count distinct source keys."""
    why = next(n.value for n in ast.parse(maker).body
               if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name)
               and n.targets[0].id == 'WHY')
    # Keep the link between the historical account and the producer text private.
    cases = [edge(*q['files']) for q, item in zip(questions14, why.elts, strict=True)
             if all(word in ast.unparse(item.elts[2]) for word in markers)]
    present = score['tables']['present']
    check(len(cases) == 1 and present['today']['wrong']['plays'] == 1
          and sum(edge(a, b) == cases[0] for a, b, g in present['today']['pairs']
                  if g == 'r-version') == 1, '0941 account and question')
    out = {}
    for rule, row in present.items():
        check(row['pairs'] == score['tables']['absent'][rule]['pairs'], '0941 paired file sets')
        sources = defaultdict(set)
        copies = set()
        for a, b, g in row['pairs']:
            sources[g].add(a)
            if response(answers, a, b) == 'same':
                copies.add(a)
        check(sources['r-version'].isdisjoint(sources['r-same-name'])
              and len(sources['r-version']) == row['relative']['recordings']
              and len(sources['r-same-name']) == row['same_name']['recordings'], '0941 sources')
        for table in score['tables'].values():
            t = table[rule]
            check(sorted(q for q, _ in t['added_relative_pairs']) == sorted(t['added_relative']['labels']),
                  '0941 play and file additions')
        out[rule] = dict(copies=len(copies), version_sources=len(sources['r-version']),
                         same_name_sources=len(sources['r-same-name']))
    return dict(alone=answers[cases[0]], counts=out)


def placement_errors(score, answers):
    out = {}
    for reading in score['readings']:
        arm = reading['arm']
        key = 'added_wrong' if arm == 'present' else 'added_relative'
        a, b = [score['tables'][arm][reading[k]][key] for k in ('rule', 'against')]
        n = len(set(a['clusters']) | set(b['clusters']))
        check(n == reading['recordings_with_an_addition'] and (n >= 5) == reading['tested']
              and [a['plays'], b['plays']] == [reading['value'], reading['against_value']],
              '0941 floor')
    for arm, table in score['tables'].items():
        out[arm] = {}
        for rule, row in table.items():
            groups = defaultdict(list)
            for a, b, g in row['pairs']:
                groups[g].append((a, b))
            check(row['wrong']['plays'] + row['beside']['plays'] == row['relative']['plays']
                  and len(row['added_relative']['labels']) == row['added_relative']['plays'],
                  '0941 flags')
            additions = Counter()
            for _, b in row['added_relative_pairs']:
                sources = {a for a, name, g in row['pairs'] if name == b and g in ('r-version', 'c')}
                additions[response(answers, next(iter(sources)), b)
                          if len(sources) == 1 else 'ambiguous'] += 1
            base = set(map(tuple, table['today']['pairs']))
            new = [(a, b) for a, b, g in row['pairs'] if (a, b, g) not in base]
            out[arm][rule] = dict(new=by_pair(new, answers), pairs={g: by_pair(p, answers) for g, p in groups.items()},
                                   additions=additions, plays={k: row[k]['plays'] for k in
                                   ('same_name', 'wrong', 'beside', 'added_wrong', 'added_relative')})
    return out


def risk_errors(score, answers, pending=()):
    titles = {p for p, label in pending if label == 'same-title'}
    strict = next(e for e in score['budgets'] if e['reading'] == 'strict' and e['budget'] == [4, .5])
    check(strict['rule'] == {'L': 75, 'R': 17}, '0802 primary rules')
    out = {}
    for label, rules, pairs, events in [
            ('own', {'L': 240, 'R': 72}, score['own_rules']['pairs'], score['own_rules']['per_opportunity']),
            ('B4', strict['rule'], strict['pairs_test'], strict['per_opportunity_test'])]:
        for engine, h in rules.items():
            p = pairs[engine]
            named = p['d2_named']
            check(len(named) == p['recording_file'].get('d2', 0)
                  and all(r['level'] >= h for r in named), '0802 d2 pairs')
            classes = defaultdict(Counter)
            links = set()
            earlier = 0
            for r in score['strongest_wrong']:
                if r['side'] == 'test' and r['engine'] == engine and r['level'] >= h:
                    pair = edge(r['played'], r['named'])
                    classes[r['cls']][answers.get(pair, 'unlinked')] += 1
                    if pair in answers:
                        links.add(pair)
                    earlier += pair in titles
            check(classes['d2'].total() <= events[engine]['other_events'], '0802 events')
            # Each surplus query-file pair can preserve at most one affected query.
            excess = p['query_file'].get('d2', 0) - events[engine]['other_events']
            check(excess >= 0, '0802 query files')
            chance = classes['d2']['chance']
            out[label + engine] = dict(strongest=classes, other=events[engine]['other_events'],
                                       distinct_links=len(links), pending_titles=earlier,
                                       chance_loss=[max(0, chance - excess), chance],
                                       d2=by_pair([(r['played'], r['named']) for r in named], answers),
                                       d2_query_files=p['query_file'].get('d2', 0))
    return out


def read(path):
    return json.loads(path.read_bytes())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('pack13', 'pack14', 'sample', 'answers', 'checkpoint', 'pairs', 'titles',
                 'pending_pairs', 'pending_titles', 'producer', 'coverage', 'maker',
                 'windows', 'risk', 'controls', 'placement'):
        parser.add_argument('--' + name, type=Path, required=True)
    parser.add_argument('--case-markers', nargs=2, required=True)
    parser.add_argument('--no-credit-row', type=int, required=True)
    args = parser.parse_args()
    packs = {13: read(args.pack13)['questions'], 14: read(args.pack14)['questions']}
    check([len(v) for v in packs.values()] == [58, 29], 'pack sizes')
    index = questions(packs)
    selection(args.producer.read_text(), args.coverage.read_text(), args.maker.read_text(), packs[14])
    answers, approval, later = replay(args.answers.read_bytes(), args.checkpoint.read_text(), index)
    prior = decisions([args.pairs, args.titles])
    pending = decisions([args.pending_pairs, args.pending_titles])
    check(Counter(v for _, v in pending) == {'different': 12, 'same': 1, 'same-title': 7},
          'pending decisions')
    check(1 <= args.no_credit_row <= 13, 'decision index')
    exception, label = pending[args.no_credit_row - 1]
    check(label == 'different' and (exception, 'same-title') not in prior + pending,
          'explicit no-credit decision')
    overlaps = [p for p, _ in prior + pending if p in answers]
    check(not conflicts(prior + pending, answers, no_credit=exception)
          and not overlaps, 'review earlier edges')
    inputs = {k: hashlib.sha256(path.read_bytes()).hexdigest() for k, path in vars(args).items()
              if isinstance(path, Path) and k != 'answers'}
    check(inputs['controls'].startswith('d627c7c5') and inputs['placement'].startswith('c5c42bb0'),
          'historical score digest')
    windows = read(args.windows)
    check(windows['panel_sha256'].startswith('831fd0c6') and windows['brief_plays'] == 4000
          and [windows['primary'][k] for k in ('found_a', 'found_b')] == [3772, 2894],
          '0794 panel')
    risk = read(args.risk)
    check(risk['reading_files'] == 'snapshot' and risk['sides']['test']['queries'] == 9777, '0802 comparison side')
    controls, placement = read(args.controls), read(args.placement)
    out = dict(inputs=inputs, approval=approval, amendments=later, overlaps=len(overlaps),
               packs={p: Counter(v for k, _, v, _ in approval if k == p) for p in packs},
               sample=sample_audit(read(args.sample), risk['strongest_wrong'], packs[13], answers),
               windows=window_errors(windows['errors'], answers),
               controls=control_errors(controls, answers),
               control_links=control_links(controls['named'], answers, pending),
               placement=placement_errors(placement, answers),
               placement_links=placement_links(placement, args.maker.read_text(), packs[14], answers,
                                               args.case_markers),
               risk=risk_errors(risk, answers, pending))
    print(json.dumps(out, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
