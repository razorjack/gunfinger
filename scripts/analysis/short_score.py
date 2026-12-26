"""1260. Check frozen evidence and compare confident files before and after the delay."""

from array import array
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from itertools import product
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import shared_score as old
import shared_length_score as length
import short_fits as fits
import short_timing as study
from short_timing import (ARMS, BATCHES, HISTORY, PHASES, RULES, SEEDS, SHORT, SLOTS,
                          batch, checked, data, digest, require, safe, write)


def placed_digest(raw, phase, period):
    # Rebuild from the full historical PCM independently of the runner's clip slicing.
    samples = array('h')
    samples.frombytes(study.pcm(raw, 23))
    if sys.byteorder == 'big':
        samples.byteswap()
    delay = phase + period*80000
    silence = array('h', [0])
    padded = silence*delay + samples + silence*80000
    require(not any(padded[264000:]), 'lost cue samples')
    return digest(study.synth.wav(padded[:264000]))


def verify_slots(seed):
    require(seed in SEEDS, 'wrong family')
    original = dict(study.synth.fixtures(seed))
    return {(q['key'], phase, period):
            placed_digest(original[f"queries/{q['key']}.wav"], phase, period)
            for q, phase, period in product(SHORT, PHASES, (0, 1))}


def frozen(base, dest, pin):
    plans = study.archive(base)
    frozen = checked(dest / 'frozen.json', pin)
    record = checked(dest / 'inputs.json', frozen['inputs'])
    study.pins(base, record)
    outputs = frozen['outputs']
    expected = {f'{s}/{i}' for s in SEEDS for i in range(len(BATCHES))}
    require(set(record['inputs']) == set(outputs) == expected, 'batch inventory')
    with ProcessPoolExecutor(max_workers=16) as pool:
        slots = dict(zip(SEEDS, pool.map(verify_slots, SEEDS), strict=True))
    seen = set()
    for s in SEEDS:
        hashes = plans[s]['hashes']
        for i, cases in enumerate(BATCHES):
            key = f'{s}/{i}'
            inputs = record['inputs'][key].copy()
            for arm, members in ARMS.items():
                for j, role in enumerate(members):
                    require(inputs.pop(f'{SLOTS[arm]}/{j}.wav') == hashes[f'{arm}/{role}.wav'],
                            'reference digest')
            for j, (q, phase, period) in enumerate(cases):
                sha = inputs.pop(f'queries/{j:02}.wav')
                if phase is None:
                    require(sha == hashes[f"queries/{q['key']}.wav"], 'query digest')
                else:
                    require(sha == slots[s][q['key'], phase, period], 'placement digest')
                require(len(bytes.fromhex(sha)) == 32 and sha not in seen, 'query collision')
                seen.add(sha)
            require(not inputs, 'extra input')
            reports = batch.reports(dest / key)
            reports['cli.log'] = digest(data(dest / key / 'cli.log'))
            require(outputs[key] == reports, 'changed observation')
    return outputs


def names(files, kind):
    result = frozenset(r for r, segments in files.items()
                       if any(s['confidence'] == 'confident' for s in segments))
    allowed = {'negative': set(), 'private': {'a'}}.get(kind, set('abc'))
    require(result <= allowed, 'unrelated answer')
    return result


def reports(root, hashes, cases, original, settings):
    for arm, members in ARMS.items():
        slot = SLOTS[arm]
        name = slot + '.json'
        meta = checked(root / name, hashes[name])
        stats = meta['stats']
        require(meta['names'] == [f'{i}.wav' for i in range(len(members))]
                and stats == original[arm] and stats['assets'] == len(members)
                and stats['audio_seconds'] == 84*len(members) and stats['index']['postings'] > 0,
                'catalogue mismatch')
        first = {}
        for rule in RULES:
            for j, (q, phase, period) in enumerate(cases):
                path = f'{slot}-{rule}/{j:02}.json'
                report = checked(root / path, hashes[path])
                duration = q['length']+8 if phase is None else 33
                files = length.decode(report, root, arm, dict(q, length=duration-8), j, rule,
                                      meta['revision'], settings)
                found = names(files, q['kind'])
                if phase is None:
                    prior = original[arm, rule, q['key']]
                    require(files == prior, '1150 segment replay')
                require(first.setdefault(j, old.original(files)) == old.original(files),
                        'first grid changed')
                yield (q['key'], phase, period, arm, rule), (found, dict(files))


def history(base):
    old_root = base.parent / 's192'
    rows = length.history(old_root)
    root = old_root / 'run'
    outputs = checked(root / 'outputs.json', batch.PINS['run/outputs.json'])
    settings = None
    saved = {}
    for seed in SEEDS:
        folder = root / str(seed)
        hashes = checked(folder / 'reports.json', outputs[str(seed)])
        record = {}
        for arm, members in ARMS.items():
            raw = data(folder / (arm + '.json'))
            record[arm] = json.loads(raw)
            for rule, q in product(RULES, HISTORY):
                name = f"{arm}-{rule}/{q['key']}.json"
                report = checked(folder / name, hashes[name])
                options = old.check_report(report, folder, q, arm, rule)
                options.pop('library_revision')
                if settings is None:
                    settings = options
                require(options == settings, '1150 settings')
                files = old.evidence(report, rule, members)
                require(old.outcome(q, arm, files) == rows[seed, arm, q['key']][rule], '1150 level')
                record[arm, rule, q['key']] = dict(files)
        saved[seed] = record
    return saved, settings


def check_family(task):
    seed, dest, outputs, saved, settings = task
    rows = {}
    for i, cases in enumerate(BATCHES):
        key = f'{seed}/{i}'
        for k, row in reports(dest / key, outputs[key], cases, saved, settings):
            require(k not in rows, 'duplicate observation')
            rows[k] = row
    require(len(rows) == 720, 'missing observation')
    return rows


def traced(dest, outputs, seed, rows, audit):
    observations = {}
    for i, cases in enumerate(BATCHES):
        k = f'{seed}/{i}'
        root = dest / k
        raw = data(root / 'cli.log')
        require(digest(raw) == outputs[k]['cli.log'], 'changed trace')
        stream = fits.trace.edge.events(raw)
        for arm, rule in product(ARMS, RULES):
            shifted = rule == 'shifted'
            for j, (q, phase, period) in enumerate(cases):
                query = root / 'queries' / f'{j:02}.wav'
                require(fits.trace.read(stream, '@query') == [str(query), shifted], 'query order')
                path = f'{SLOTS[arm]}-{rule}/{j:02}.json'
                plays = checked(root / path, outputs[k][path])['plays']
                duration = q['length'] + 8 if phase is None else 33
                files = fits.query(stream, shifted, duration, ARMS[arm], plays)
                case = q['key'], phase, period, arm, rule
                found = {r for r, file in files.items()
                         if any(fits.strong(f, shifted) for f in file.reported)}
                require(found == rows[case][0], 'trace decisions')
                label = 'history' if phase is None else f'{old.group(q)}/{phase}/{period}'
                stats = audit[f'{label}/{arm}/{rule}']
                stats.update(queries=1, grouped=sum(bool(p['same_audio']) for p in plays),
                             multiple=sum(len(file.reported) > 1 for file in files.values()))
                for r, file in files.items():
                    audit[f'{label}/{arm}/{rule}/{r}'].update(file.counts())
                if phase is not None:
                    observations[case] = files
        require(next(stream, None) is None, 'extra trace')
    return observations


def transition(a, b, kind):
    matrix = 'sets/' + (''.join(sorted(a)) or '-') + '/' + (''.join(sorted(b)) or '-')
    if kind == 'identical':
        return Counter({matrix: 1, 'n': 1, 'changed': a != b,
                        'early/compatible': len(a), 'late/compatible': len(b),
                        'early/blank': not a, 'late/blank': not b,
                        'compatible_added': len(b-a), 'compatible_dropped': len(a-b),
                        'new_blank': bool(a and not b), 'filled': bool(b and not a)})
    x, y = a & set('bc'), b & set('bc')
    c = Counter(n=1, changed=a != b, gain='a' in b-a, loss='a' in a-b,
                added=len(y-x), dropped=len(x-y), new=bool(y and not x),
                cleared=bool(x and not y), swap=bool(x-y and y-x),
                new_blank=bool(a and not b), filled=bool(b and not a),
                mixed=('a' in a) != ('a' in b) and x != y, copies_changed=x != y)
    for prefix, files in [('early', a), ('late', b)]:
        c.update({prefix+'/'+k: v for k, v in dict(
            source='a' in files, blank=not files, files=len(files), copies=len(files & set('bc')),
            affected=bool(files & set('bc')), alone=files == {'a'}, beside='a' in files and len(files)>1,
            only_copies=bool(files and 'a' not in files)).items()})
    c[matrix] += 1
    return c


def cuts(q):
    yield 'all'
    yield q['kind']
    yield q['join']
    yield str(q['onset'])
    yield f"{q['kind']}/{q['join']}/{q['onset']}"


def summarize_family(task):
    seed, dest, outputs, rows = task
    audit, counts = defaultdict(Counter), defaultdict(Counter)
    observations = traced(dest, outputs, seed, rows, audit)
    for q, arm, rule in product(SHORT, ARMS, RULES):
        prefix = f'{old.group(q)}/{arm}/{rule}'
        key = q['key']
        historical = rows[key, None, None, arm, rule]
        padded = rows[key, 0, 0, arm, rule]
        pad = counts[prefix + '/padding']
        pad.update(transition(historical[0], padded[0], q['kind']))
        pad['segments'] += historical[1] != padded[1]
        for phase in PHASES:
            cases = [(key, phase, p, arm, rule) for p in (0, 1)]
            a, b = [rows[k][0] for k in cases]
            labels = [f'{prefix}/{phase}/{cut}' for cut in cuts(q)]
            if q['kind'] in batch.SIDES:
                labels.append(f"{prefix}/aligned/{study.residues(q, phase)[0]}")
            for label in labels:
                counts[label].update(transition(a, b, q['kind']))
            for role in ARMS[arm]:
                x, y = [observations[k][role] for k in cases]
                diff = fits.compare(x, y, rule == 'shifted', role in a, role in b, q['onset']+phase)
                for label in labels:
                    counts[label + '/' + role].update(diff)
    return audit, counts


def summarize(groups):
    audit, tables = defaultdict(Counter), defaultdict(Counter)
    for stats, counts in groups:
        for key, c in stats.items():
            audit[key].update(c)
        for key, c in counts.items():
            tables[key].update(c)
            tables[key].update({k+'_families': 1 for k, n in c.items() if n})
    for arm, rule, phase in product(ARMS, RULES, PHASES):
        key = f'partial/{arm}/{rule}/{phase}/all'
        row = tables[key]
        require(row['n'] == 288 and row['n_families'] == 24
                and row['gain']+row['loss'] == tables[key+'/a']['changed']
                and row['added']+row['dropped'] == sum(tables[key+'/'+r]['changed'] for r in 'bc'),
                'file reconciliation')
    primary = 'partial/present/shifted'
    row = tables[primary+'/0/all']
    source = tables[primary+'/0/all/a']
    aligned, offset = [tables[f'{primary}/aligned/{r}'] for r in PHASES]
    tests = dict(source_change=row['gain']+row['loss'] > 0,
                 origin=2*source['changed_restored'] > row['gain']+row['loss'],
                 alignment=aligned['loss']-aligned['gain'] > offset['loss']-offset['gain'])
    return dict(audit=audit, tables={k: v for k, v in tables.items() if v}, tests=tests)


def main(dest, pin, output):
    base = study.scope(dest)
    require(safe(output).parent == base and output.suffix == '.json' and not output.exists(),
            'expected new score')
    outputs = frozen(base, dest, pin)
    saved, settings = history(base)
    with ProcessPoolExecutor(max_workers=16) as pool:
        tasks = [(s, dest, outputs, saved[s], settings) for s in SEEDS]
        rows = list(pool.map(check_family, tasks))
        for rule in RULES:
            positives = [q for q in HISTORY if q['length'] == 24 and q['kind'] == 'private'
                         and q['join'] == 'cut']
            require(sum(r[q['key'], None, None, 'present', rule][0] == {'a'}
                        for r in rows for q in positives) >= 46, 'positive control')
        print('Historical replay, controls and report checks passed', flush=True)
        result = summarize(pool.map(summarize_family, [(s, dest, outputs, r)
                                                       for s, r in zip(SEEDS, rows, strict=True)]))
    write(output, result)
    print(result['tests'])


if __name__ == '__main__':
    main(Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]))
