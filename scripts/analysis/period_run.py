"""1250. Replay 1210 groups 4 and 5 with numbered queries and freeze traces."""

from concurrent.futures import ProcessPoolExecutor
from itertools import product
from pathlib import Path
import subprocess
import sys
import wave

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cue_placement as cue
import period_probe as probe
from boundary_run import PINS, observe
from cue_placement import (ARMS, HOP, HZ, SEEDS, SIDES, SLOTS, checked, data, digest, previous,
                           require, safe, synth, write)

GROUPS = (4, 5)
CYCLE = (62, 687)
SHIFT = 80000


def key(seed, side, group):
    return f'{seed}/{SIDES.index(side)}/{group}'


def scope(dest):
    base = probe.scratch()
    require(dest.parent == base and dest.name.startswith('run'), 'expected session 202 run')
    safe(dest)
    require(tuple(cue.GROUPS[g] for g in GROUPS) == ((36, (62, 312)), (36, (375, 687)))
            and SEEDS == range(192000, 192024) and (CYCLE[1] - CYCLE[0])*HOP == SHIFT,
            'cycle design')
    return base


def inputs(work):
    historical = checked(work / 's198/run/inputs.json', PINS['run/inputs.json'])['inputs']
    keys = [key(s, side, g) for s, side, g in product(SEEDS, SIDES, GROUPS)]
    return {k: historical[k] for k in keys}


def samples(path, hop):
    with wave.open(str(safe(path)), 'rb') as wav:
        require(wav.getparams()[:5] == (1, 2, HZ, 36*HZ, 'NONE'), 'wave format')
        raw = wav.readframes(36*HZ)
    start = hop*HOP*2
    require(len(raw) == 72*HZ and not any(raw[:start]) and not any(raw[start + 48*HZ:]),
            'wave padding')
    return raw


def translated(a, b):
    require(len(a) == len(b) == 72*HZ and not any(b[:2*SHIFT]) and not any(a[-2*SHIFT:])
            and a[:-2*SHIFT] == b[2*SHIFT:], 'shifted samples')


def prepare(task):
    s, side, plan, old, expected, dest = task
    require(s in SEEDS and plan['seed'] == s and plan['queries'] == list(synth.design())
            and plan['starts'] == synth.START and plan['shared'] == synth.SHARED, '1150 design')
    refs = synth.references(s)
    bed = synth.signal(s, 'bed', 24)
    negative = synth.signal(s, 'n', 26)
    cues = {(q['kind'], q['join']): q for q in previous.cues(side)
            if q['onset'] == synth.ONSETS[0]}
    for role in 'bc':
        original = refs[role]
        own = synth.signal(s, role, 84)
        refs[role] = previous.shorten(original, own, role, side, 12)
        for join in synth.JOINS:
            q = cues[side, join]
            start = q['start']
            previous.verify(refs[role], original, own, role, refs['a'][start:start + 24*HZ],
                            q, 12, bed)
    files = {}
    for arm, members in ARMS.items():
        for j, role in enumerate(members):
            name = f'{SLOTS[arm]}/{j}.wav'
            files[name] = synth.wav(refs[role])
            require(digest(files[name]) == old[name], '1200 reference')
    pcm = {}
    for g in GROUPS:
        k = key(s, side, g)
        root = dest / k
        for j, (kind, join, phase) in enumerate(cue.queries(side, g)):
            q = cues[kind, join]
            signal = negative if q['source'] == 'n' else refs['a']
            clip = signal[q['start']:q['start'] + 24*HZ]
            files[f'queries/{j:02}.wav'] = cue.place(synth.render(clip, bed, join), phase)
        require({name: digest(raw) for name, raw in files.items()} == expected[k], '1210 inputs')
        for name, raw in files.items():
            (root / name).parent.mkdir(parents=True, exist_ok=True)
            with (root / name).open('xb') as f:
                f.write(raw)
        for j, (kind, join, (_, hop)) in enumerate(cue.queries(side, g)):
            raw = samples(root / 'queries' / f'{j:02}.wav', hop)
            if hop in CYCLE:
                pcm[kind, join, hop] = raw
    for kind, join in cues:
        translated(*(pcm[kind, join, h] for h in CYCLE))


def registered(base):
    head = subprocess.check_output(['git', 'rev-parse', 'HEAD'])
    require(data(base / 'REGISTERED') == head, 'registration')
    helpers = ('period_run', 'period_probe', 'period_hits', 'period_score', 'boundary_score',
               'boundary_run', 'boundary_trace', 'boundary_hits', 'cue_placement',
               'cue_placement_score', 'shared_length', 'shared_length_score',
               'shared_search', 'shared_signals', 'shared_score', 'space')
    for name in helpers:
        path = f'scripts/analysis/{name}.py'
        saved = subprocess.check_output(['git', 'show', head.decode().strip() + ':' + path])
        require(data(Path(__file__).parent / (name + '.py')) == saved, 'unregistered helper')
    probe.prepare()
    return head


def check_build(base, binary, probe_digest):
    expected = (f'{binary}  {base}/target/release/gunfinger\n'
                f'{probe_digest}  {base}/src/probe.diff\n')
    require(data(base / 'pinned').decode() == expected, 'release build pins')


def run(dest):
    base = scope(dest)
    head = registered(base)
    binary = base / 'target/release/gunfinger'
    version = digest(data(binary))
    check_build(base, version, digest(data(base / 'src/probe.diff')))
    work = base.parent
    plans = previous.plans(work / 's192')
    old, _ = cue.archive(work)
    expected = inputs(work)
    cue.require_space(dest, 90 * 2**30)
    dest.mkdir()
    with ProcessPoolExecutor(max_workers=16) as pool:
        tasks = [(s, side, plans[s], old[cue.old_key(s, side)], expected, dest)
                 for s, side in product(SEEDS, SIDES)]
        list(pool.map(prepare, tasks))
        record = dict(registration=head.decode().strip(), binary=version, inputs=expected,
                      probe=digest(data(base / 'src/probe.diff')))
        write(dest / 'inputs.json', record)
        pin = digest(data(dest / 'inputs.json'))
        print('Frozen inputs', pin, flush=True)
        results = pool.map(observe, [(binary, dest / k, v) for k, v in expected.items()])
        outputs = dict(zip(expected, results, strict=True))
    require(registered(base) == head and digest(data(binary)) == version
            and checked(dest / 'inputs.json', pin) == record, 'observation changed')
    write(dest / 'frozen.json', dict(inputs=pin, outputs=outputs))
    print('Frozen evidence', digest(data(dest / 'frozen.json')), flush=True)


if __name__ == '__main__':
    run(Path(sys.argv[1]))
