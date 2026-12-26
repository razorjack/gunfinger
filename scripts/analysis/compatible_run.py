"""1280. Repeat only the 33 s searches, retaining 1260 batch and slot numbers."""

from concurrent.futures import ProcessPoolExecutor
import json
import os
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chain_evidence
from compatible_probe import BASE, scratch, sources, prior, old, git, data, require, safe
from short_timing import (ARMS, BATCHES, RULES, SEEDS, SLOTS, batch, checked, digest, write)

GROUPS = {i: [j for j, (_, phase, _) in enumerate(cases) if phase is not None]
          for i, cases in enumerate(BATCHES) if any(p is not None for _, p, _ in cases)}


def expected(inputs):
    require(sum(map(len, GROUPS.values())) == 120, 'short query count')
    result = {}
    for seed in SEEDS:
        for i, slots in GROUPS.items():
            key = f'{seed}/{i}'
            names = [f'{SLOTS[arm]}/{j}.wav' for arm, roles in ARMS.items()
                     for j in range(len(roles))] + [f'queries/{j:02}.wav' for j in slots]
            result[key] = {n: inputs[key][n] for n in names}
    return result


def material(task):
    seed, plan, dest, groups = task
    require(seed in SEEDS and plan['seed'] == seed, 'family')
    raw = dict(old.synth.fixtures(seed))
    require({k: digest(v) for k, v in raw.items()} == plan['hashes'], '1150 material')
    refs = {f'{SLOTS[arm]}/{j}.wav': raw[f'{arm}/{r}.wav']
            for arm, roles in ARMS.items() for j, r in enumerate(roles)}
    placements = {}
    for q in old.SHORT:
        placements.update(old.placements(raw[f"queries/{q['key']}.wav"], q))
    for i, slots in GROUPS.items():
        key = f'{seed}/{i}'
        files = refs.copy()
        for j in slots:
            q, phase, period = BATCHES[i][j]
            files[f'queries/{j:02}.wav'] = placements[q['key'], phase, period]
        require({k: digest(v) for k, v in files.items()} == groups[key], '1260 inputs')
        for name, wav in files.items():
            path = dest / key / name
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open('xb') as f:
                f.write(wav)


def inventory(root):
    result = {'cli.log': digest(data(root / 'cli.log'))}
    for slot in SLOTS.values():
        name = slot + '.json'
        result[name] = digest(data(root / name))
        for rule in RULES:
            name = f'{slot}-{rule}'
            group = batch.inventory(root / name)
            require(set(group) == {f'{j:02}.json' for j in GROUPS[int(root.name)]}, 'reports')
            result.update({name + '/' + k: v for k, v in group.items()})
    return result


def search(task):
    binary, mode, root, inputs = task
    batch.verify_inputs(root, inputs)
    config = root / 'empty.toml'
    config.touch(exist_ok=False)
    env = {k: v for k, v in os.environ.items() if not k.startswith('GUNFINGER_')}
    env.update(XDG_CACHE_HOME=str(root / 'cache'), STUDY_1280=mode)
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
            names = sorted(batch.member(data(p)) for p in safe(peaks).glob('*.peaks'))
            require(names == [f'{j}.wav' for j in range(len(members))], 'membership')
            catalog = ['--library', library, '--saved-index', 'off']
            stats = json.loads(run('stats', *catalog, '-f', 'json', output=subprocess.PIPE))
            write(root / (slot + '.json'), dict(names=names, stats=stats,
                                                revision=batch.revision(library, names)))
            for rule, options in RULES.items():
                run('identify', *catalog, '--playback', 'both', *options,
                    '--save-dir', root / f'{slot}-{rule}', *queries)
    require(data(config) == b'', 'configuration changed')
    batch.verify_inputs(root, inputs)
    return inventory(root)


def pins(record):
    old.pins(scratch(), record)
    require(git('rev-parse', record['registration'] + '^').decode().strip() == BASE
            and not git('diff', '--name-only', record['registration'], '--', ':/scripts/analysis'),
            'registration changed')


def version(binary):
    sources()
    record = dict(registration=git('rev-parse', 'HEAD').decode().strip(),
                  binary=digest(data(binary)), probe=digest(data(scratch() / 'src/probe.diff')))
    pins(record)
    return record


def observe(mode, dest, replay):
    base = scratch()
    require(safe(dest).parent == base and dest.name.startswith('run') and safe(replay).parent == base
            and mode in ('baseline', 'pair'), 'session scope')
    binary = base / 'target/release/gunfinger'
    build = version(binary)
    inputs, _, result = prior.archive()
    require(checked(replay, prior.PINS['result.json']) == result, '1260 replay required')
    groups = expected(inputs)
    plans = old.archive(base)
    batch.require_space(dest, 90 * 2**30)
    dest.mkdir()
    with ProcessPoolExecutor(max_workers=16) as pool:
        list(pool.map(material, [(s, plans[s], dest, groups) for s in SEEDS]))
        record = dict(build, inputs=groups, mode=mode)
        write(dest / 'inputs.json', record)
        pin = digest(data(dest / 'inputs.json'))
        print('Frozen inputs', pin, flush=True)
        outputs = dict(zip(groups, pool.map(search, [(binary, mode, dest / k, v)
                                                     for k, v in groups.items()]), strict=True))
    require(version(binary) == build and checked(dest / 'inputs.json', pin) == record,
            'changed observation')
    write(dest / 'frozen.json', dict(inputs=pin, outputs=outputs))
    print('Frozen evidence', digest(data(dest / 'frozen.json')), flush=True)


def replay(path):
    require(safe(path).parent == scratch() and not path.exists(), 'new session score required')
    write(path, chain_evidence.baseline())
    require(digest(data(path)) == prior.PINS['result.json'], '1260 byte replay')


if __name__ == '__main__':
    if sys.argv[1] == 'prior':
        version(scratch() / 'target/release/gunfinger')
        replay(Path(sys.argv[2]))
    else:
        observe(sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]))
