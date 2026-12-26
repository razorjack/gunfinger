"""1310. Validate scoped historical inputs. Collect paired, unlabelled release traces."""
from collections import Counter
import concurrent.futures
from itertools import product
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'frame_support'))
import study
from study import S, W, digest, read, require, require_space, write
import chain_evidence
import chain_probe
import compatible_run as short
import period_run
import period_score
import short_score
from short_timing import ARMS, BATCHES, RULES, SEEDS, SLOTS, checked

RUN = S / 'run'
PRIOR = W / 's208'
OLD = W / 's202'
BINARY = S / 'registered-probe'
PERIOD = {
    'run/inputs.json': 'bc1e64c62fa17b9c30bb7f4fd5efc04ebc480e81f7bbf89824fdb2b4bb525dae',
    'run/frozen.json': 'ae263f1383ee87baec08c5d20ba248dbdbf0b6389e79b1685fc3359103103bda',
    'result.json': 'cabb4af9b5d221a40801fe0d4bf0075d3712c2aedb62e2e31c026853ee9530d6',
}
MUSIC = {
    'run/frozen.json': '5b0d4943d4a8ef3682ef6d17aaf99ba89f462ff11b4e0d5c7beb1ec3b2a9d33c',
    'result.json': 'a971afe156fb9d28c0069c62fad4594b024658695e990a9abad78cd671926c32',
}


def checks(root, pins):
    lines = (root / 'results.sha256').read_text().splitlines()
    require(sorted(lines) == sorted(f'{p}  {root / k}' for k, p in pins.items()), 'pin list')
    for k, p in pins.items():
        require(digest(root / k) == p, 'historical digest')


def six():
    checks(OLD, PERIOD)
    frozen = read(OLD / 'run/frozen.json')
    record = read(OLD / 'run/inputs.json')
    require(record['registration'] == '664afb30d75d346ce60439a1051835bf671cc376'
            and frozen['inputs'] == PERIOD['run/inputs.json'], '1250 registration')
    short.old.pins(OLD, record)
    run = period_run
    cases = {}
    for seed, side, group in product(SEEDS, run.SIDES, run.GROUPS):
        key = run.key(seed, side, group)
        folder = OLD / 'run' / key
        stream = chain_evidence.trace(folder, frozen['outputs'][key])
        for arm, rule in product(ARMS, RULES):
            for j, (kind, join, (_, hop)) in enumerate(run.cue.queries(side, group)):
                lines = next(stream)
                chain_evidence.query(lines, folder, j, rule)
                if kind != side or hop not in run.CYCLE:
                    continue
                rungs = chain_evidence.parse(lines, False).rungs
                cases[seed, side, join, arm, rule, hop] = {k: v for k, v in rungs.items() if k[1] == 1}
        require(next(stream, None) is None, 'extra trace')
    result = {}
    for arm, rule in product(ARMS, RULES):
        counts = Counter()
        flags = set()
        for seed, side, join in product(SEEDS, run.SIDES, run.synth.JOINS):
            a, b = [cases[seed, side, join, arm, rule, h] for h in run.CYCLE]
            for rung, (_, bins) in a.items():
                other = b[rung][1]
                require(other[2] == bins[2], 'translated flag')
                if bins[2]:
                    flags.add((seed, side, join))
                    counts['pairs_moved'] += bins[2]
            for _, row in period_score.ladder(a, b):
                counts.update(row)
        require(counts['n'] == 288 and counts['reversal'] == 6 and
                counts['peaks'] == counts['pairs'] == counts['bins'] == 0, '1253 replay')
        counts.update(cues=len(flags), families=len({f[0] for f in flags}))
        result[arm+'/'+rule] = counts
    return result


def music_inputs(metadata):
    checks(PRIOR, MUSIC)
    require((PRIOR / 'REGISTERED').read_text().strip() == 'c151d25d52c77ef2e09d4997800b34f8d3d6e6dd'
            and (PRIOR / 'WORK-DONE').read_text().strip() == '0e6a6b3aead29da9ebcdaeaa81c470c718546ec5'
            and digest(PRIOR / 'inputs.json') == study.PIN, '1300 registration')
    pins = {k: v for k, v in read(PRIOR / 'inputs.json').items()
            if k.startswith(('s184/', 's194/'))}
    roots = [study.MIX, study.PILOT, study.CONTROL / 'Q', study.CONTROL / 'R']
    roots += [study.CONTROL / 'L' / arm / 'library' for arm in study.mixing.mc.ARMS]
    files = [study.CONTROL / 'summary.json', study.MIX.parent / 'result.json']
    for root in roots:
        require(root.resolve(strict=True) == root, 'directory link')
        for path in root.rglob('*'):
            require(not path.is_symlink(), 'input link')
            if not path.is_dir():
                require(path.is_file(), 'special input')
                files.append(path)
    verify_members(W, files, pins, metadata)
    return read(PRIOR / 'run/frozen.json')


def verify_members(root, paths, pins, metadata):
    require({str(p.relative_to(root)) for p in paths} == pins.keys(), 'music membership')
    for key, pin in pins.items():
        if not metadata or not key.endswith(('.wav', '.mp3')):
            require(digest(root / key) == pin, 'changed music input')


def registration():
    head = (S / 'REGISTERED').read_text().strip()
    require(short.old.git('rev-parse', head).decode().strip() == head
            and not short.old.git('diff', '--name-only', head, '--', ':/scripts')
            and not short.old.git('status', '--porcelain', '--', ':/scripts'), 'registered code')
    return head


def sources(root):
    return {str(p.relative_to(root)): digest(p) for p in root.rglob('*') if p.is_file()}


def build():
    import generate
    head = registration()
    root = S / 'registered-src'
    target = S / 'registered-target'
    require(not BINARY.exists() and not target.exists(), 'fresh registered build')
    generate.generate(root)
    pins = sources(root)
    require(pins == sources(S / 'src'), 'fixture source mismatch')
    subprocess.run(['cargo', 'build', '--frozen', '--release', '--no-default-features',
                    '-p', 'gunfinger'], cwd=root, env=dict(os.environ, CARGO_TARGET_DIR=str(target)),
                   check=True)
    require(sources(root) == pins and registration() == head, 'build source changed')
    shutil.copy2(target / 'release/gunfinger', BINARY)
    write(S / 'build.json', dict(registration=head, sources=pins, binary=digest(BINARY)))


def provenance():
    expected = read(S / 'build.json')
    require(expected == dict(registration=registration(), sources=sources(S / 'registered-src'),
                             binary=digest(BINARY)), 'registered probe changed')
    return expected


def pool(max_workers):
    require(max_workers == 16, 'unexpected pool')
    return concurrent.futures.ProcessPoolExecutor(max_workers=12)


def previous():
    music_inputs(False)
    subprocess.run([sys.executable, '-IB', study.A / 'mixing_score.py', study.CONTROL,
                    '--study', study.MIX, '--output', S / 'previous.json'], check=True)
    require(digest(S / 'previous.json') == digest(study.MIX.parent / 'result.json'), '1080 replay')
    chain_evidence.ProcessPoolExecutor = short_score.ProcessPoolExecutor = pool
    short.old.write(S / 'short.json', chain_evidence.baseline())
    require(digest(S / 'short.json') == chain_probe.PINS['result.json'], '1260 replay')
    write(S / 'period.json', six())


def material():
    groups = short.expected(chain_probe.archive()[0])
    plans = short.old.archive(S)
    dest = S / 'synthetic'
    dest.mkdir()
    with concurrent.futures.ProcessPoolExecutor(max_workers=12) as workers:
        list(workers.map(short.material, [(s, plans[s], dest, groups) for s in SEEDS]))
    return groups


def search():
    require_space(S, 90 * 2**30)
    require(digest(S / 'previous.json') == digest(study.MIX.parent / 'result.json')
            and digest(S / 'short.json') == chain_probe.PINS['result.json']
            and read(S / 'period.json') == six(), 'previous results')
    music_inputs(False)
    study.references(S / 'refs')
    groups = material()
    RUN.mkdir()
    build_record = provenance()
    traces = {}
    remaining = 30 * 2**30

    def batch(name, library, folder, files, queries):
        nonlocal remaining
        require_space(S, 60 * 2**30)
        require(study.passage.inventory(folder) == queries, 'query membership')
        path = RUN / (name+'.jsonl')
        with path.open('xb') as stream, subprocess.Popen(
                [BINARY, library, folder, '12'], stdout=subprocess.PIPE,
                stdin=subprocess.DEVNULL) as job:
            try:
                remaining -= study.copy_trace(job.stdout, stream, min(remaining, 2**30))
            except BaseException:
                job.kill()
                raise
            require(job.wait() == 0, 'probe exit')
        with path.open() as stream:
            study.header(stream, files)
            require([json.loads(s)['query'] for s in stream] == list(queries), 'query order')
        traces[path.name] = digest(path)
        require(study.passage.inventory(folder) == queries, 'query changed')
        print(len(traces), len(queries), flush=True)

    for seed in SEEDS:
        for i, slots in short.GROUPS.items():
            key = f'{seed}/{i}'
            root = S / 'synthetic' / key
            inputs = groups[key]
            short.batch.verify_inputs(root, inputs)
            queries = {f'{j:02}.wav': inputs[f'queries/{j:02}.wav'] for j in slots}
            for arm, members in ARMS.items():
                files = [f'{n}.wav' for n in range(len(members))]
                batch(f'{seed}-{i}-{arm}', root / SLOTS[arm], root / 'queries', files, queries)
            short.batch.verify_inputs(root, inputs)

    for kind, i, arm, library, files, source, queries in study.plan(searching=True):
        folder = S / 'batch'
        folder.mkdir()
        for q, expected in queries.items():
            require(Path(q).name == q and digest(source / q) == expected, 'query digest')
            shutil.copyfile(source / q, folder / q)
        batch(f'{kind}-{i}-{arm}', library, folder, files, queries)
        shutil.rmtree(folder)
    require(len(traces) == 48 + len(groups)*2 and build_record == provenance(), 'incomplete run')
    music_inputs(False)
    write(RUN / 'frozen.json', dict(build=build_record, inputs=groups, traces=traces))
    print('Frozen', digest(RUN / 'frozen.json'))


if __name__ == '__main__':
    {'build': build, 'previous': previous, 'search': search}[sys.argv[1]]()
