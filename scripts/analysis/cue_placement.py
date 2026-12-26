"""1210. Reposition 1200's fixed 24 s cues without changing the catalogues."""

from array import array
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import shared_length as previous
from shared_length import (ARMS, HZ, SEEDS, SIDES, SLOTS, checked, data, digest, require,
                           require_space, safe, synth, write)

# Each group of two onsets uses the unchanged 18-query runner from 1200.
# Total seconds, then onset in 128-sample hops.
GROUPS = ((32, (125, 250)), (32, (437, 312)),
          (36, (437, 562)), (36, (125, 250)), (36, (62, 312)),
          (36, (375, 687)), (36, (187, 188)))
PHASES = tuple((length, hop) for length, hops in GROUPS for hop in hops)
HOP = 128
PINS = {
    'run/inputs.json': '78254493cc4a3c9cab16d1711ff2ad3cc8b62f83a730a2a8d5e086a9efecbb6a',
    'run/frozen.json': '0329c2a1fb54b5e43bf6a1c5f861e5a955bf4c666ffa3251f7ca70ca36244c25',
    'result.json': '577efb41a469e0e65dec6fb7b7d0ec18bae2bb1fc4a646f7602060fc3adf774f',
}


def scope(dest, *, output=None):
    common = subprocess.check_output(
        ['git', 'rev-parse', '--path-format=absolute', '--git-common-dir'],
        cwd=Path(__file__).resolve().parent, text=True).strip()
    work = Path(common).parent / 'work'
    scratch = work / 's198'
    require(dest.parent == scratch and dest.name.startswith('run'), 'expected session 198 run')
    safe(dest)
    if output is not None:
        require(output.parent == scratch and output.suffix == '.json' and not output.exists(),
                'expected new session 198 score')
        safe(output)
    return work


def archive(work):
    base = work / 's197'
    expected = ''.join(f'{pin}  {base / name}\n' for name, pin in PINS.items())
    require(data(base / 'results.sha256').decode() == expected, '1200 digest list')
    saved = {name: checked(base / name, pin) for name, pin in PINS.items()}
    frozen = saved['run/frozen.json']
    require(frozen['inputs'] == PINS['run/inputs.json'], '1200 provenance')
    return saved['run/inputs.json']['inputs'], frozen['outputs']


def old_key(seed, side):
    return f'{seed}/{SIDES.index(side) * len(previous.LENGTHS) + previous.LENGTHS.index(12)}'


def queries(side, group):
    length, hops = GROUPS[group]
    for kind, join, hop in product((side, 'private', 'negative'), synth.JOINS, hops):
        yield kind, join, (length, hop)


def place(clip, phase):
    length, hop = phase
    require(phase in PHASES and len(clip) == 24*HZ, 'unknown placement or short cue')
    start = hop * HOP
    pad = array('h', [0]) * ((length - 24)*HZ)
    require(0 < start < len(pad), 'padding')
    return synth.wav(pad[:start] + clip + pad[start:])


def material(seed, plan, side, expected):
    require(seed in SEEDS and plan['seed'] == seed and plan['queries'] == list(synth.design())
            and plan['starts'] == synth.START and plan['shared'] == 30*HZ, '1150 design')
    original = synth.references(seed)
    bed = synth.signal(seed, 'bed', 24)
    negative = synth.signal(seed, 'n', 26)
    files = {}
    refs = original.copy()
    for role in 'bc':
        own = synth.signal(seed, role, 84)
        refs[role] = previous.shorten(original[role], own, role, side, 12)
        for q in previous.cues(side):
            if q['kind'] == side and q['onset'] == synth.ONSETS[0]:
                source = original['a'][q['start']:q['start'] + 24*HZ]
                previous.verify(refs[role], original[role], own, role, source, q, 12, bed)
    for arm, members in ARMS.items():
        for j, role in enumerate(members):
            require(digest(synth.wav(original[role])) == plan['hashes'][f'{arm}/{role}.wav'],
                    '1150 reference')
            files[f'{SLOTS[arm]}/{j}.wav'] = synth.wav(refs[role])
    clips = {}
    for j, q in enumerate(previous.cues(side)):
        source = negative if q['source'] == 'n' else original['a']
        clip = synth.render(source[q['start']:q['start'] + 24*HZ], bed, q['join'])
        n = q['onset']
        wav = place(clip, (32, n // HOP))
        require(digest(wav) == plan['hashes'][f"queries/{q['key']}.wav"], '1150 query')
        files[f'queries/{j:02}.wav'] = wav
        key = q['kind'], q['join']
        require(clips.setdefault(key, clip) == clip, 'historical cue changed')
    require({k: digest(v) for k, v in files.items()} == expected, '1200 inputs')
    for group in range(len(GROUPS)):
        for j, (kind, join, phase) in enumerate(queries(side, group)):
            files[f'queries/{j:02}.wav'] = place(clips[kind, join], phase)
        yield group, files.copy()


def prepare(task):
    seed, plan, side, expected, dest = task
    hashes = {}
    for group, files in material(seed, plan, side, expected):
        key = f'{seed}/{SIDES.index(side)}/{group}'
        if dest:
            root = dest / key
            for part in ('queries', *SLOTS.values()):
                (root / part).mkdir(parents=True)
            for name, wav in files.items():
                with (root / name).open('xb') as f:
                    f.write(wav)
        hashes[key] = {name: digest(raw) for name, raw in files.items()}
    return hashes


def generate(pool, work, dest=None):
    plans = previous.plans(work / 's192')
    inputs, _ = archive(work)
    tasks = [(s, plans[s], side, inputs[old_key(s, side)], dest)
             for s, side in product(SEEDS, SIDES)]
    return {k: v for group in pool.map(prepare, tasks) for k, v in group.items()}


def study(dest):
    work = scope(dest)
    binary = work / 's198/target/release/gunfinger'
    require_space(dest, 90 * 2**30)
    version = digest(data(binary))
    dest.mkdir()
    with ProcessPoolExecutor(max_workers=16) as pool:
        inputs = generate(pool, work, dest)
        write(dest / 'inputs.json', dict(binary=version, inputs=inputs))
        pin = digest(data(dest / 'inputs.json'))
        print('Frozen inputs', pin, flush=True)
        results = pool.map(previous.search, [(binary, dest / k, v) for k, v in inputs.items()])
        outputs = {}
        for k, hashes in zip(inputs, results, strict=True):
            outputs[k] = hashes
            if len(outputs) % 16 == 0:
                print(len(outputs), 'of', len(inputs), flush=True)
    require(digest(data(binary)) == version, 'binary changed')
    checked(dest / 'inputs.json', pin)
    write(dest / 'frozen.json', dict(inputs=pin, outputs=outputs))
    print('Frozen reports', digest(data(dest / 'frozen.json')), flush=True)


if __name__ == '__main__':
    study(Path(sys.argv[1]))
