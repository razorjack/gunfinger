"""1180. Verify the two fixed inventories, then run one blind matrix."""
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import shared_search as signals
from shared_signals import design, digest, require
from shared_score import read
from spectral_study import ARMS, catalogue
from space import require_space

SEEDS = range(192000, 192024)
GROUPS = range(3)
PIN = 'b980cae58640d89b5b38e968e62c066bb07f2dc5c5c193da257c28ffdf0e87b8'


def checked(path):
    require(path.is_absolute() and not any(p.is_symlink() for p in reversed(path.parents))
            and not path.is_symlink() and path.is_file(), 'unexpected input link')
    return digest(path.read_bytes())


def original(work):
    base = work / 's192/run'
    pilot = work / 's194/pilot'
    paths = [base / name for name in ('inputs.json', 'outputs.json', 'versions.json')]
    paths += [work / 's192/score' / name for name in ('rows.json', 'tables.json')]
    paths += [base / str(seed) / f'{arm}.json' for seed in SEEDS for arm in signals.ARMS]
    for seed in SEEDS:
        root = base / str(seed)
        paths.extend([root / 'design.json', root / 'reports.json'])
        paths.extend(root / f'{arm}-{rule}' / (q['key']+'.json') for arm in signals.ARMS
                     for rule in signals.RULES for q in design())
    paths.append(pilot / 'result.json')
    for group in GROUPS:
        root = pilot / str(group)
        paths.extend([root / 'queries.json', root / 'truth.json'])
        paths.extend(root / f'{arm}.{ext}' for arm in ARMS for ext in ('json', 'jsonl'))
    return digest(''.join(map(checked, paths)).encode())


def inventory(root):
    require(root.resolve(strict=True) == root, 'unexpected directory link')
    return {p.name: checked(p) for p in sorted(root.iterdir())}


def calibration(task):
    base, dest = task
    require(int(dest.name) in SEEDS, 'outside calibration')
    signals.generate(dest)
    signals.verify_audio(dest)
    plan = checked(dest / 'design.json')
    require(plan == read(base / 'inputs.json')[dest.name] ==
            checked(base / dest.name / 'design.json'), 'design or WAV mismatch')
    blind = dest / '0'
    blind.mkdir()
    for i, q in enumerate(design()):
        (blind / f'{i:04}.wav').hardlink_to(dest / 'queries' / (q['key'] + '.wav'))
    for i, (arm, members) in enumerate(signals.ARMS.items(), 1):
        library = dest / str(i)
        library.mkdir()
        for j, member in enumerate(members):
            (library / f'{j:03}.wav').hardlink_to(dest / arm / f'{member}.wav')


def pilot_inputs(root, group, arm):
    queries = read(root / 'queries.json')
    require(list(queries) == [f'{i:04}.wav' for i in range(80*group, 80*(group+1))], 'query order')
    expected = {}
    for i in range(57):
        file = root / catalogue(arm, i, 20*group)
        expected[f'{i:03}{file.suffix}'] = checked(file)
    require(expected == read(root / f'{arm}.json') and len(set(expected.values())) == 57,
            'catalogue identity')
    return expected, queries


def header(stream, library):
    meta = json.loads(next(stream))
    require([name for name, _ in meta['files']] == list(library) and meta['postings'] > 0,
            'index membership or posting count')
    return meta


def search(binary, library, queries, inputs, path, previous=None):
    members, names = inputs

    def verify():
        require(inventory(library) == members and inventory(queries) == names, 'inventory changed')

    verify()
    with path.open('x') as out:
        subprocess.run([binary, library, queries, '16'], check=True, stdout=out, stdin=subprocess.DEVNULL)
    with path.open() as stream:
        meta = header(stream, members)
        if previous:
            with previous.open() as old:
                require(meta == header(old, members), 'historical index changed')
        require([json.loads(line)['query'] for line in stream] == list(names), 'blind order')
    verify()
    print('verified', path.stem, flush=True)


def run(work, dest, binary):
    require_space(dest, 55 * 2**30)
    require(original(work) == PIN, 'historical inputs changed')
    probe = checked(binary)
    dest.mkdir()
    base = work / 's192/run'
    with ProcessPoolExecutor(max_workers=16) as pool:
        list(pool.map(calibration, [(base, dest / str(seed)) for seed in SEEDS]))
    for seed in SEEDS:
        folder = dest / str(seed)
        hashes = read(folder / 'design.json')['hashes']
        queries = {f'{i:04}.wav': hashes[f"queries/{q['key']}.wav"] for i, q in enumerate(design())}
        for i, (arm, members) in enumerate(signals.ARMS.items(), 1):
            files = {f'{j:03}.wav': hashes[f'{arm}/{m}.wav'] for j, m in enumerate(members)}
            search(binary, folder / str(i), folder / '0', (files, queries), dest / f'{seed}-{arm}.jsonl')
    for group in GROUPS:
        root = work / 's194/pilot' / str(group)
        for arm in ARMS:
            search(binary, root / arm, root / 'queries', pilot_inputs(root, group, arm),
                   dest / f'{group}-{arm}.jsonl', root / f'{arm}.jsonl')
    require(original(work) == PIN and checked(binary) == probe, 'source changed')
    signals.write(dest / 'frozen.json', {p.name: checked(p) for p in dest.glob('*.jsonl')})


if __name__ == '__main__':
    run(*map(Path, sys.argv[1:]))
