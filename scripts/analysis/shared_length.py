"""1200. Change the two references, leaving every 24 s observation fixed."""

from array import array
from concurrent.futures import ProcessPoolExecutor
from itertools import product
import json
import os
from pathlib import Path
import struct
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import shared_signals as synth
from shared_signals import HZ, START, digest, require
from shared_search import ARMS, RULES, write
from space import require_space

SEEDS = range(192000, 192024)
SIDES = ('before', 'after')
LENGTHS = (18, 12, 15, 9)
SLOTS = {'present': '1', 'missing': '2'}
PINS = {
    'run/inputs.json': '252cf8856f0a20ea712660101beee41e692bd9471d713485a7875a8a20b6d795',
    'run/outputs.json': '01eb2af2c9a98665468c5199df26fbb85106e55e9060d99eda64e3bb0e544361',
    'score/rows.json': '27d3f62c8ad65d7023137f6a052f6707ea7968691e338aefc7aee6e1aa36965b',
    'score/tables.json': '7504eba5a85d5189f867cc9e9efb03c4e52c16f763634c47f31cd3f7499c89b4',
}


def safe(path):
    require(path.is_absolute() and '..' not in path.parts
            and not any(p.is_symlink() for p in reversed(path.parents))
            and not path.is_symlink(), 'unsafe path')
    return path


def scope(old, dest, *, binary=None, output=None):
    common = subprocess.check_output(
        ['git', 'rev-parse', '--path-format=absolute', '--git-common-dir'],
        cwd=Path(__file__).resolve().parent, text=True).strip()
    work = Path(common).parent / 'work'
    scratch = work / 's197'
    require(old == work / 's192' and dest.parent == scratch and dest.name.startswith('run'),
            'expected the 1150 archive and a session 197 run directory')
    if binary is not None:
        require(binary == scratch / 'target/release/gunfinger', 'unexpected release binary')
        safe(binary)
    if output is not None:
        require(output.parent == scratch and output.suffix == '.json', 'unexpected score path')
        safe(output)
    safe(old)
    safe(dest)


def data(path):
    require(safe(path).is_file(), 'missing file')
    return path.read_bytes()


def checked(path, expected):
    raw = data(path)
    require(digest(raw) == expected, 'changed record')
    return json.loads(raw)


def plans(old):
    inputs = checked(old / 'run/inputs.json', PINS['run/inputs.json'])
    require(set(inputs) == set(map(str, SEEDS)), 'wrong families')
    return {seed: checked(old / 'run' / str(seed) / 'design.json', inputs[str(seed)])
            for seed in SEEDS}


def cues(side):
    return [q for q in synth.design() if q['length'] == 24 and
            q['kind'] in (side, 'private', 'negative')]


def bounds(side, seconds):
    require(side in SIDES and seconds in LENGTHS, 'unknown condition')
    return (24 - seconds, 24) if side == 'before' else (0, seconds)


def shorten(original, own, role, side, seconds):
    # The 1150 copy extends 12 s past the cue. Never edit that context.
    ref = original[:]
    start = START[role]
    a, b = (0, 18 - seconds) if side == 'before' else (12 + seconds, 30)
    removed = slice(start + a * HZ, start + b * HZ)
    ref[removed] = own[removed]
    return ref


def verify(ref, original, own, role, source, q, seconds, bed):
    """Check the entire mapping independently in cue coordinates."""
    start = q['start'] + START[role] - START['a']
    end = start + 24 * HZ
    lo, hi = (s * HZ for s in bounds(q['kind'], seconds))
    expected = own[start:end]
    expected[lo:hi] = source[lo:hi]
    require(ref[:start] == original[:start] and ref[end:] == original[end:]
            and ref[start:end] == expected, 'wrong edit or context')
    clip = synth.render(source, bed, q['join'])
    other = synth.render(ref[start:end], bed, q['join'])
    require(clip[lo:hi] == other[lo:hi] and clip != other, 'wrong substitution')
    if seconds < 18:
        baseline = synth.render(original[start:end], bed, q['join'])
        require(other != baseline, 'restoration made no difference')


def material(seed, plan):
    require(seed in SEEDS and plan['seed'] == seed and plan['queries'] == list(synth.design())
            and plan['starts'] == START and plan['shared'] == 30 * HZ, 'wrong design')
    hashes = plan['hashes']
    original = synth.references(seed)
    own = {m: synth.signal(seed, m, 84) for m in 'bc'}
    for arm, members in ARMS.items():
        for m in members:
            require(digest(synth.wav(original[m])) == hashes[f'{arm}/{m}.wav'], '1150 reference')
    negative = synth.signal(seed, 'n', 26)
    bed = synth.signal(seed, 'bed', 24)
    pad = array('h', [0]) * (8 * HZ)
    for i, (side, seconds) in enumerate(product(SIDES, LENGTHS)):
        refs = original.copy()
        for m in 'bc':
            refs[m] = shorten(original[m], own[m], m, side, seconds)
        files = {}
        for j, q in enumerate(cues(side)):
            signal = negative if q['kind'] == 'negative' else original['a']
            source = signal[q['start']:q['start'] + 24 * HZ]
            if q['kind'] == side:
                for m in 'bc':
                    verify(refs[m], original[m], own[m], m, source, q, seconds, bed)
            n = q['onset']
            wav = synth.wav(pad[:n] + synth.render(source, bed, q['join']) + pad[n:])
            require(digest(wav) == hashes[f"queries/{q['key']}.wav"], '1150 query')
            files[f'queries/{j:02}.wav'] = wav
        for arm, members in ARMS.items():
            for j, m in enumerate(members):
                files[f'{SLOTS[arm]}/{j}.wav'] = synth.wav(refs[m])
        yield str(i), files


def prepare(task):
    seed, plan, dest = task
    hashes = {}
    for slot, files in material(seed, plan):
        key = f'{seed}/{slot}'
        if dest:
            root = dest / key
            for part in ('queries', *SLOTS.values()):
                (root / part).mkdir(parents=True)
            for name, wav in files.items():
                with (root / name).open('xb') as f:
                    f.write(wav)
        hashes[key] = {name: digest(raw) for name, raw in files.items()}
    return hashes


def inventory(root):
    safe(root)
    return {p.name: digest(data(p)) for p in sorted(root.iterdir())}


def verify_inputs(root, expected):
    actual = {part + '/' + name: sha for part in ('queries', *SLOTS.values())
              for name, sha in inventory(root / part).items()}
    require(actual == expected, 'input inventory')


def member(raw):
    require(raw[:10] == b'GUNFPEAK\x02\x00', 'peak format')
    pos = 12 + int.from_bytes(raw[10:12], 'little')
    size = int.from_bytes(raw[pos:pos+2], 'little')
    name = raw[pos+2:pos+2+size].decode()
    length, duration, count = struct.unpack_from('<Q12xdI', raw, pos+2+size)
    require(duration == 84 and length == 44 + 84 * HZ * 2 and count > 0, 'peak source')
    return name


def revision(library, names):
    # Reproduce indexing::library_revision from the actual files in library order.
    result = 0xcbf29ce484222325
    for name in names:
        info = safe(library / name).stat()
        timestamp = divmod(info.st_mtime_ns, 10**9)
        for byte in name.encode() + b'\0' + struct.pack('<QqI', info.st_size, *timestamp):
            result = ((result ^ byte) * 0x100000001b3) % 2**64
    return f'{result:016x}'


def reports(root):
    result = {}
    for slot in SLOTS.values():
        stats = slot + '.json'
        result[stats] = digest(data(root / stats))
        for rule in RULES:
            name = f'{slot}-{rule}'
            group = inventory(root / name)
            require(set(group) == {f'{i:02}.json' for i in range(18)}, 'report inventory')
            result.update({name + '/' + k: v for k, v in group.items()})
    return result


def search(task):
    binary, root, inputs = task
    verify_inputs(root, inputs)
    config = root / 'empty.toml'
    config.touch(exist_ok=False)
    env = {k: v for k, v in os.environ.items() if not k.startswith('GUNFINGER_')}
    env['XDG_CACHE_HOME'] = str(root / 'cache')
    queries = sorted((root / 'queries').iterdir())
    with (root / 'cli.log').open('x') as log:
        for arm, members in ARMS.items():
            slot = SLOTS[arm]
            library = root / slot
            peaks = root / (slot + '-peaks')
            command = [binary, '-q', '--config', config, '--jobs', '1', '--peaks-dir', peaks]

            def run(*args, output=log):
                return subprocess.run(command + list(args), cwd=root, env=env, check=True,
                                      stdin=subprocess.DEVNULL, stdout=output, stderr=log).stdout

            run('index', library)
            names = sorted(member(data(p)) for p in safe(peaks).glob('*.peaks'))
            require(names == [f'{j}.wav' for j in range(len(members))], 'index membership')
            catalog = ['--library', library, '--saved-index', 'off']
            stats = json.loads(run('stats', *catalog, '-f', 'json', output=subprocess.PIPE))
            require(stats['assets'] == len(names) and stats['audio_seconds'] == 84 * len(names)
                    and stats['index']['postings'] > 0, 'incomplete catalogue')
            write(root / (slot + '.json'), dict(names=names, stats=stats, revision=revision(library, names)))
            for rule, options in RULES.items():
                run('identify', *catalog, '--playback', 'both', *options,
                    '--save-dir', root / f'{slot}-{rule}', *queries)
    require(data(config) == b'', 'configuration changed')
    verify_inputs(root, inputs)
    return reports(root)


def study(old, dest, binary):
    scope(old, dest, binary=binary)
    require_space(dest, 90 * 2**30)
    design = plans(old)
    version = digest(data(binary))
    dest.mkdir()
    with ProcessPoolExecutor(max_workers=16) as pool:
        groups = pool.map(prepare, [(s, design[s], dest) for s in SEEDS])
        inputs = {k: v for group in groups for k, v in group.items()}
        write(dest / 'inputs.json', dict(binary=version, inputs=inputs))
        pin = digest(data(dest / 'inputs.json'))
        print('Frozen inputs', pin, flush=True)
        results = pool.map(search, [(binary, dest / k, v) for k, v in inputs.items()])
        outputs = {}
        for k, hashes in zip(inputs, results, strict=True):
            outputs[k] = hashes
            if len(outputs) % 16 == 0:
                print(len(outputs), 'of', len(inputs), flush=True)
    require(digest(data(binary)) == version and plans(old) == design, 'inputs changed')
    checked(dest / 'inputs.json', pin)
    write(dest / 'frozen.json', dict(inputs=pin, outputs=outputs))
    print('Frozen reports', digest(data(dest / 'frozen.json')), flush=True)


if __name__ == '__main__':
    study(*map(Path, sys.argv[1:]))
