"""Replay 1280 and 1290 from the numbered, frozen reports and trace events."""
from concurrent.futures import ProcessPoolExecutor
from itertools import product
import json

from archive import W, ce, study, require
import compatible_score as prior
import support
from windows import grid, passed, summarize


def describe(fit, shifted, label):
    raw = [(h.frame, h.deviation) for h in fit.hits]
    points = [(h.anchor.start, h.anchor.index, h.target.index, codes[2] >> 13)
              for h, codes in zip(fit.hits, fit.codes, strict=True)]
    return [grid(raw, points, i, label, expected)
            for i, expected in enumerate(ce.fits.grids(fit, shifted))]


def family(task):
    seed, mode, outputs = task
    states = {}
    calls = {}
    census = {}
    settings = None
    catalogues = {}
    for i, slots in ce.GROUPS.items():
        key = f'{seed}/{i}'
        root = W / 's206' / ('run-' + mode) / key
        pins = outputs[key]
        stream = ce.audit.trace(root, pins)
        for arm, members in ce.ARMS.items():
            slot = ce.SLOTS[arm]
            meta = ce.checked(root / (slot + '.json'), pins[slot + '.json'])
            stats = meta['stats']
            require(meta['names'] == [f'{j}.wav' for j in range(len(members))]
                    and stats['assets'] == len(members) and stats['audio_seconds'] == 84*len(members)
                    and stats['index']['postings'] > 0
                    and catalogues.setdefault(arm, stats) == stats, 'synthetic catalogue')
            common = {}
            for rule, j in product(ce.RULES, slots):
                name = f'{slot}-{rule}/{j:02}.json'
                report = ce.checked(root / name, pins[name])
                if settings is None:
                    settings = ce.prior.old.check_report(report, root, dict(key=f'{j:02}', length=25),
                                                         slot, rule)
                    settings.pop('library_revision')
                    require('lines-chains-v2' in json.dumps(settings), 'wrong search')
                state, search, lines = ce.decode(next(stream), root, pins, (arm, rule, j),
                                                  meta['revision'], settings,
                                                  'baseline' if mode == 'base' else 'pair')
                require(common.setdefault(j, search) == search, 'first pass changed')
                q, phase, period = ce.BATCHES[i][j]
                coords = q['key'], phase, period, arm, rule
                require(coords not in states, 'duplicate placement')
                states[coords] = state, ce.digest(repr(search[0]).encode())
                shifted = rule == 'shifted'
                partial = q['kind'] in ('before', 'after')
                if not partial and not state['names']:
                    continue
                events = ce.fits.trace.edge.events(b'\n'.join(lines[1:]))
                files = ce.fits.query(events, shifted, 33, members, report['plays'])
                require(next(events, None) is None, 'trace tail')
                onset = (q['onset'] + phase)/8000 + period*10
                for role, record in files.items():
                    k = (*coords, role)
                    if partial:
                        copy = support.passage(q, phase, period)
                        segments = [support.segment(f, shifted, copy) for f in record.reported]
                        census[k] = dict(seed=seed, side=q['kind'], join=q['join'], onset=q['onset'],
                                         phase=phase, period=period, arm=arm, rule=rule, file=role,
                                         edge=copy.edge, names=state['names'], segments=segments,
                                         **support.outcome(segments))
                    if role in state['names']:
                        segments = [describe(f, shifted, (onset, onset+15)) for f in record.reported]
                        calls[k] = dict(block=seed, side=q['kind'], join=q['join'], onset=q['onset'],
                                        phase=phase, period=period, arm=arm, rule=rule, file=role,
                                        **summarize(segments, 1 + shifted))
        require(next(stream, None) is None, 'unexpected trace')
    require(len(states) == 480, 'wrong family size')
    return states, calls, census, settings, catalogues


def replay():
    results = []
    for mode in ('base', 'pair'):
        hashes = study.read(W / f's206/run-{mode}/frozen.json')['outputs']
        with ProcessPoolExecutor(max_workers=8) as pool:
            result = dict(zip(ce.SEEDS, pool.map(family, [(s, mode, hashes) for s in ce.SEEDS]),
                              strict=True))
        results.append(result)
        print(mode, 'verified', flush=True)
    a, b = results
    states = [{s: row[0] for s, row in result.items()} for result in results]
    tables = prior.summarize(ce.paired(*states))
    original = dict(tables=tables, tests=prior.criteria(tables))
    require(json.dumps(original, sort_keys=True, indent=1, allow_nan=False) + '\n' ==
            (W / 's206/result.json').read_text(), '1280 replay')
    census = []
    calls = []
    for seed in ce.SEEDS:
        base, pair = a[seed], b[seed]
        require(base[3:] == pair[3:] and base[3] == a[192000][3], 'settings or catalogue')
        for k, row in pair[2].items():
            old = base[2][k]
            if old['passing']:
                require(row['segments'] == old['segments'], 'prior segment changed')
            census.append(dict(row, previous=old['names']))
        require(all(pair[1].get(k) == v for k, v in base[1].items()), 'changed prior assertion')
        for k, row in pair[1].items():
            calls.append(dict(row, added=k not in base[1],
                              crossing_loss=pair[2][k]['loss'] if k in pair[2] else None))
    require(census == study.read(W / 's207/result.json'), '1290 census')
    return calls
