"""1220. Regenerate and observe only group 6 of 1210, without reading outcomes."""

from concurrent.futures import ProcessPoolExecutor
from itertools import product
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cue_placement as cue
from boundary_trace import scratch
from cue_placement import (ARMS, SEEDS, SIDES, SLOTS, checked, data, digest, previous,
                           require, safe, synth, write)

GROUP = 6
PINS = {
    'run/inputs.json': '699b330b12037a645fa5961d3587c4bd38a8bc8664c8fe6eac4b435b6bc697ee',
    'run/frozen.json': '4243e527c4fe05d32c4afb638bdf9b9c2428a6f683236550186b0af2024ed395',
    'result.json': '5f26468f97674dc3b949fd5072055a3f60f218de3f3560514631d3a8f79338c1',
}


def key(seed, side):
    return f'{seed}/{SIDES.index(side)}/{GROUP}'


def scope(dest):
    base = scratch()
    require(dest.parent == base and dest.name.startswith('run'), 'expected session 199 run')
    safe(dest)
    require(cue.GROUPS[GROUP] == (36, (187, 188)) and SEEDS == range(192000, 192024),
            'edge design')
    return base


def inputs(work):
    historical = checked(work / 's198/run/inputs.json', PINS['run/inputs.json'])['inputs']
    return {key(s, side): historical[key(s, side)] for s, side in product(SEEDS, SIDES)}


def prepare(task):
    seed, side, plan, old, expected, root = task
    require(seed in SEEDS and plan['seed'] == seed and plan['queries'] == list(synth.design())
            and plan['starts'] == synth.START and plan['shared'] == synth.SHARED, '1150 design')
    refs = synth.references(seed)
    bed = synth.signal(seed, 'bed', 24)
    negative = synth.signal(seed, 'n', 26)
    files = {}
    cues = {(q['kind'], q['join']): q for q in previous.cues(side)
            if q['onset'] == synth.ONSETS[0]}
    for role in 'bc':
        original = refs[role]
        own = synth.signal(seed, role, 84)
        refs[role] = previous.shorten(original, own, role, side, 12)
        for join in synth.JOINS:
            q = cues[side, join]
            start = q['start']
            previous.verify(refs[role], original, own, role, refs['a'][start:start + 24*cue.HZ],
                            q, 12, bed)
    for arm, members in ARMS.items():
        for j, role in enumerate(members):
            name = f'{SLOTS[arm]}/{j}.wav'
            files[name] = synth.wav(refs[role])
            require(digest(files[name]) == old[name], '1200 reference')
    for j, (kind, join, phase) in enumerate(cue.queries(side, GROUP)):
        q = cues[kind, join]
        signal = negative if q['source'] == 'n' else refs['a']
        clip = signal[q['start']:q['start'] + 24*cue.HZ]
        files[f'queries/{j:02}.wav'] = cue.place(synth.render(clip, bed, join), phase)
    require({k: digest(v) for k, v in files.items()} == expected, '1210 input mismatch')
    for name, wav in files.items():
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        with (root / name).open('xb') as f:
            f.write(wav)


def observe(task):
    reports = previous.search(task)
    reports['cli.log'] = digest(data(task[1] / 'cli.log'))
    return reports


def registered(base):
    head = subprocess.check_output(['git', 'rev-parse', 'HEAD'])
    require(data(base / 'REGISTERED') == head, 'registration')
    helpers = ('boundary_run', 'boundary_trace', 'boundary_hits', 'boundary_score',
               'cue_placement', 'cue_placement_score', 'shared_length', 'shared_length_score',
               'shared_search', 'shared_signals', 'shared_score', 'space')
    for name in helpers:
        path = f'scripts/analysis/{name}.py'
        saved = subprocess.check_output(['git', 'show', head.decode().strip() + ':' + path])
        require(data(Path(__file__).parent / (name + '.py')) == saved, 'unregistered helper')
    return head


def run(dest):
    base = scope(dest)
    head = registered(base)
    binary = base / 'target/release/gunfinger'
    version = digest(data(binary))
    work = base.parent
    plans = previous.plans(work / 's192')
    old = checked(work / 's197/run/inputs.json', cue.PINS['run/inputs.json'])['inputs']
    expected = inputs(work)
    cue.require_space(dest, 90 * 2**30)
    dest.mkdir()
    with ProcessPoolExecutor(max_workers=16) as pool:
        tasks = [(s, side, plans[s], old[cue.old_key(s, side)], expected[key(s, side)],
                  dest / key(s, side)) for s, side in product(SEEDS, SIDES)]
        list(pool.map(prepare, tasks))
        record = dict(registration=head.decode().strip(), binary=version, inputs=expected,
                      probe=digest(data(base / 'src/probe.diff')))
        write(dest / 'inputs.json', record)
        pin = digest(data(dest / 'inputs.json'))
        print('Frozen inputs', pin, flush=True)
        results = pool.map(observe, [(binary, dest / k, v) for k, v in expected.items()])
        outputs = dict(zip(expected, results, strict=True))
    require(registered(base) == head and digest(data(binary)) == version
            and checked(dest / 'inputs.json', pin) == record,
            'observation changed')
    write(dest / 'frozen.json', dict(inputs=pin, outputs=outputs))
    print('Frozen evidence', digest(data(dest / 'frozen.json')), flush=True)


if __name__ == '__main__':
    run(Path(sys.argv[1]))
