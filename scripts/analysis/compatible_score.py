"""1280. Paired file, query and repeated-family counts, including stable answers."""

from collections import Counter, defaultdict
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import compatible_evidence as evidence
from compatible_evidence import prior, require, safe, scratch, write

MODES = ('base', 'pair')



def compare(left, right, kind):
    a, b = set(left), set(right)
    result = Counter(n=1, changed=a != b, added=len(b-a), dropped=len(a-b),
                     filled=not a and bool(b), emptied=bool(a) and not b)
    result[f'sets/{left or "-"}/{right or "-"}'] += 1
    for role in 'abcd':
        result['added/'+role] = int(role in b-a)
        result['dropped/'+role] = int(role in a-b)
    for label, files in zip(MODES, (a, b), strict=True):
        result[label+'/files'] = len(files)
        result[label+'/blank'] = int(not files)
    if kind == 'identical':
        result['incompatible'] = len(b - set('abc'))
        return result

    allowed = set() if kind == 'negative' else {'a'}
    x, y = a - allowed, b - allowed
    result.update(wrong_added=len(y-x), wrong_dropped=len(x-y), new=bool(y and not x),
                  cleared=bool(x and not y), swap=bool(x-y and y-x),
                  wrong_more=bool(y-x), wrong_less=bool(x-y))
    if kind != 'negative':
        result.update(gain='a' in b-a, loss='a' in a-b,
                      clean_gain=b == {'a'} and a != b, clean_loss=a == {'a'} and a != b)
    for label, files, wrong in zip(MODES, (a, b), (x, y), strict=True):
        result[label+'/affected'] = int(bool(wrong))
        result[label+'/wrong'] = len(wrong)
        if kind != 'negative':
            result[label+'/source'] = int('a' in files)
            result[label+'/clean'] = int(files == {'a'})
            result[label+'/beside'] = int('a' in files and bool(wrong))
            result[label+'/substitute'] = int('a' not in files and bool(wrong))
    return result


def timing(early, late):
    result = Counter(n=1)
    for outcome, test in [('source', lambda n: 'a' in n), ('clean', lambda n: n == 'a')]:
        before, after = [tuple(test(row[m]['names']) for row in (early, late)) for m in MODES]
        old = sum(before) == 1
        new = sum(after) == 1
        result.update({outcome+'/'+k: v for k, v in dict(
            before=old, after=new, recovered=old and all(after), lost=old and not any(after),
            reversed=old and new and before != after, newly_split=not old and new,
            both_gained=not any(before) and all(after), both_lost=all(before) and not any(after)
        ).items()})
    x, y = [tuple(row[m]['names'] for row in (early, late)) for m in MODES]
    result.update(sets_before=x[0] != x[1], sets_after=y[0] != y[1])
    return result


def work(row, role):
    result = Counter()
    for m in MODES:
        f = row[m]['roles'][role]
        result.update({m+'/'+k: v for k, v in f.items()})
        result[m+'/proposals_present'] = int(f['proposed'] > 0)
        result[m+'/fit_present'] = int(f['fits'] > 0)
    added = result['pair/lines'] - result['base/lines']
    require(0 <= added <= 2 and (not added or not result['base/proposed']), 'interference')
    result[f'added/{added}'] += 1
    return result


class Tables:
    def __init__(self):
        self.counts = defaultdict(Counter)
        self.families = defaultdict(set)

    def add(self, key, seed, counts):
        self.counts[key].update(counts)
        for k, v in counts.items():
            if v:
                self.families[key, k].add(seed)

    def totals(self):
        return {key: {k: [int(v), len(self.families[key, k])] for k, v in c.items()}
                for key, c in self.counts.items()}


def cohort(tables, seed, key, early, late):
    if ('a' in early['base']['names']) == ('a' in late['base']['names']):
        return
    hit, miss = (early, late) if 'a' in early['base']['names'] else (late, early)
    require(hit['base']['roles']['a']['fits'], 'source fit')
    if miss['base']['roles']['a']['proposed']:
        return
    source = miss['base']['roles']['a']
    require(source['raw_links'] and not source['distinct_links'], 'cohort link loss')
    for side, row in [('hit', hit), ('miss', miss)]:
        counts = compare(row['base']['names'], row['pair']['names'], 'partial')
        counts.update(work(row, 'a'))
        counts['early'] = int(row is early)
        tables.add(key+'/cohort/'+side, seed, counts)


def summarize(rows):
    tables = Tables()
    starts = {}
    for row in rows:
        seed, q, phase, arm, rule = (row[k] for k in ('seed', 'q', 'phase', 'arm', 'rule'))
        kind = prior.old.group(q)
        prefix = f'{kind}/{arm}/{rule}/{phase}'
        counts = compare(row['base']['names'], row['pair']['names'], kind)
        for cut in ('all', str(row['period']), q['kind'], q['join'], str(q['onset'])):
            tables.add(prefix+'/'+cut, seed, counts)
        for role in row['base']['roles']:
            effort = work(row, role)
            tables.add(prefix+'/work/'+role, seed, effort)
            tables.add(f'work/{arm}/{rule}/{phase}', seed, effort)
        pair = seed, q['key'], phase, arm, rule
        if not row['period']:
            starts[pair] = row
        else:
            early = starts.pop(pair)
            if kind in ('partial', 'private') and arm == 'present':
                tables.add(prefix+'/timing', seed, timing(early, row))
                if kind == 'partial' and rule == 'shifted':
                    cohort(tables, seed, prefix, early, row)
    require(not starts, 'unpaired')
    return tables.totals()


def criteria(t):
    primary = 'partial/present/shifted/0/'
    for phase, n in [(0, 28), (64, 39)]:
        for side in ('hit', 'miss'):
            require(t[f'partial/present/shifted/{phase}/cohort/{side}']['n'] == [n, 19],
                    '1271 cohort')
    main = t[primary+'all']
    miss = t[primary+'cohort/miss']
    return dict(useful=main['clean_gain'][0]-main['clean_loss'][0] >= 15
                and main['clean_gain'][1] >= 8,
                recovered=miss['pair/clean'][0] >= 15,
                no_harm=not any(row.get(k, [0])[0] for key, row in t.items() if key.endswith('/all')
                                for k in ('wrong_added', 'loss', 'clean_loss', 'incompatible')))


def score(args):
    a, log_a, b, log_b, output = map(Path, args)
    require(safe(output).parent == scratch() and output.suffix == '.json' and not output.exists(),
            'new session score required')
    tables = summarize(evidence.paired(*evidence.verify([('baseline', a, log_a), ('pair', b, log_b)])))
    write(output, dict(tests=criteria(tables), tables=tables))


if __name__ == '__main__':
    score(sys.argv[1:])
