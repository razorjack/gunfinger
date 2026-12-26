"""1260. Replay 1150 and delay the same short observations in fixed padding."""

from array import array
from concurrent.futures import ProcessPoolExecutor
import io
from itertools import product
from pathlib import Path
import subprocess
import sys
import wave

sys.path.insert(0, str(Path(__file__).resolve().parent))
import period_probe
import shared_length as batch
from shared_length import (ARMS, HZ, RULES, SEEDS, SLOTS, checked, data, digest, require,
                           safe, synth, write)

BASE = '18e6dd16ae57d30751ea05bfd8e3204552af9948'
VERSION = '42caad9aa78bda5094f4b3e97fe28c71085b2a959c6ea9ff4a6bb795a6a1fbfb'
HOP = 128
DELAY = 10*HZ
PHASES = (0, 64)
HISTORY = list(synth.design())
SHORT = [q for q in HISTORY if q['length'] == 15]
# Keep the original numbered 18-query batch runner and its membership checks.
CASES = [(q, None, None) for q in HISTORY] + list(product(SHORT, PHASES, (0, 1)))
BATCHES = [CASES[i:i+18] for i in range(0, len(CASES), 18)]


def git(*args):
    return subprocess.check_output(['git', *args], cwd=Path(__file__).resolve().parent)


def scratch():
    common = git('rev-parse', '--path-format=absolute', '--git-common-dir').decode().strip()
    return safe(Path(common).parent / 'work/s203')


def probe(create=False):
    # The 1250 generator reads its pinned revision. Check the entire input tree.
    paths = ['Cargo.toml', 'Cargo.lock', 'crates/gunfinger-eval/Cargo.toml',
             'crates/gunfinger', 'crates/gunfinger-core']
    require(not git('diff', '--name-only', period_probe.BASE, BASE, '--',
                    *[':/' + p for p in paths]), 'product changed since 1250')
    dest = safe(scratch() / 'src')
    if create:
        dest.mkdir()
    files = dict(period_probe.sources())
    for name, text in files.items():
        path = safe(dest / name)
        if create:
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open('x') as out:
                out.write(text)
        require(data(path) == text.encode(), 'probe mismatch')
    require({str(p.relative_to(dest)) for p in dest.rglob('*') if p.is_file()} == set(files),
            'unexpected source')


def archive(base):
    old = base.parent / 's192'
    pins = dict(batch.PINS, **{'run/versions.json': VERSION})
    expected = {f'{sha}  {old / name}' for name, sha in pins.items()}
    lines = data(old / 'results.sha256').decode().splitlines()
    require(len(lines) == len(expected) and set(lines) == expected, '1150 pins')
    require(checked(old / 'run/versions.json', VERSION)['split'] == 'calibration', 'split')
    require(SEEDS == range(192000, 192024) and len(HISTORY) == 60 and len(SHORT) == 30
            and len(BATCHES) == 10 and DELAY == 625*HOP and synth.ONSETS == (16000, 55936),
            'calibration design')
    return batch.plans(old)


def residues(q, phase):
    return tuple((q['start'] + synth.START[r] - synth.START['a'] - q['onset'] - phase) % HOP
                 for r in 'abc')


def pcm(raw, seconds):
    with wave.open(io.BytesIO(raw)) as f:
        require(f.getparams()[:5] == (1, 2, HZ, seconds*HZ, 'NONE'), 'wave format')
        samples = f.readframes(seconds*HZ)
    require(len(samples) == seconds*HZ*2, 'truncated samples')
    return samples


def placements(raw, q):
    original = pcm(raw, 23)
    n = 2*q['onset']
    clip = original[n:n+30*HZ]
    require(not any(original[:n]) and not any(original[n+len(clip):]), 'original padding')
    for phase in PHASES:
        if q['kind'] in batch.SIDES:
            first = (64 if q['kind'] == 'before' else 0) ^ phase
            require(residues(q, phase) == (first, first+32, first), 'reference alignment')
        for period in (0, 1):
            start = n + 2*(phase + period*DELAY)
            moved = bytes(start) + clip + bytes(66*HZ - start - len(clip))
            samples = array('h')
            samples.frombytes(moved)
            if sys.byteorder == 'big':
                samples.byteswap()
            result = synth.wav(samples)
            shift = 2*(phase + period*DELAY)
            # At the latest +64 placement only the original silent tail may be truncated.
            expected = bytes(shift) + original
            require(not any(expected[66*HZ:]) and pcm(result, 33) ==
                    expected[:66*HZ].ljust(66*HZ, b'\0'), 'translation or padding')
            yield (q['key'], phase, period), result


def generate(task):
    seed, plan, dest = task
    require(seed in SEEDS and plan['seed'] == seed and plan['queries'] == HISTORY
            and plan['starts'] == synth.START and plan['shared'] == synth.SHARED
            and plan['band'] == list(synth.BANDS[seed % 3]), '1150 plan')
    original = dict(synth.fixtures(seed))
    require({k: digest(v) for k, v in original.items()} == plan['hashes'], '1150 input')
    queries = {(q['key'], None, None): original[f"queries/{q['key']}.wav"] for q in HISTORY}
    for q in SHORT:
        queries.update(placements(queries[q['key'], None, None], q))
    require(len(set(map(digest, queries.values()))) == len(CASES), 'duplicate query')
    refs = {f'{SLOTS[arm]}/{j}.wav': original[f'{arm}/{role}.wav']
            for arm, members in ARMS.items() for j, role in enumerate(members)}
    inputs = {}
    for i, cases in enumerate(BATCHES):
        key = f'{seed}/{i}'
        files = dict(refs)
        for j, (q, phase, period) in enumerate(cases):
            files[f'queries/{j:02}.wav'] = queries[q['key'], phase, period]
        for name, raw in files.items():
            path = dest / key / name
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open('xb') as f:
                f.write(raw)
        inputs[key] = {k: digest(v) for k, v in files.items()}
    return inputs


def scope(dest):
    base = scratch()
    require(dest.parent == base and dest.name.startswith('run'), 'expected session 203 run')
    safe(dest)
    return base


def pins(base, record):
    require(data(base / 'REGISTERED').decode() == record['registration'] + '\n'
            and digest(data(base / 'src/probe.diff')) == record['probe'], 'registration or diff')
    expected = (f"{record['binary']}  {base}/target/release/gunfinger\n"
                f"{record['probe']}  {base}/src/probe.diff\n")
    require(data(base / 'pinned').decode() == expected, 'build pins')


def registered(base, binary):
    probe()
    head = git('rev-parse', 'HEAD').decode().strip()
    require(not git('status', '--porcelain', '--', ':/scripts/analysis'), 'uncommitted helper')
    record = dict(registration=head, binary=digest(data(binary)),
                  probe=digest(data(base / 'src/probe.diff')))
    pins(base, record)
    return record


def observe(task):
    reports = batch.search(task)
    reports['cli.log'] = digest(data(task[1] / 'cli.log'))
    return reports


def run(dest):
    base = scope(dest)
    binary = base / 'target/release/gunfinger'
    version = registered(base, binary)
    plans = archive(base)
    batch.require_space(dest, 90 * 2**30)
    dest.mkdir()
    with ProcessPoolExecutor(max_workers=16) as pool:
        groups = pool.map(generate, [(s, plans[s], dest) for s in SEEDS])
        inputs = {k: v for group in groups for k, v in group.items()}
        record = dict(version, inputs=inputs)
        write(dest / 'inputs.json', record)
        pin = digest(data(dest / 'inputs.json'))
        print('Frozen inputs', pin, flush=True)
        results = pool.map(observe, [(binary, dest / k, v) for k, v in inputs.items()])
        outputs = dict(zip(inputs, results, strict=True))
    require(registered(base, binary) == version and checked(dest / 'inputs.json', pin) == record,
            'observation changed')
    write(dest / 'frozen.json', dict(inputs=pin, outputs=outputs))
    print('Frozen evidence', digest(data(dest / 'frozen.json')), flush=True)


if __name__ == '__main__':
    if sys.argv[1:] == ['prepare']:
        probe(create=True)
    else:
        run(Path(sys.argv[1]))
