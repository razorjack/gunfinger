"""1150. Run the two product rules in isolated synthetic libraries."""

import argparse
import json
import os
import platform
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from shared_signals import SPLITS, START, SECONDS, BANDS, SHARED, design, digest, fixtures, require
from space import require_space

ARMS = {'present': 'abcd', 'missing': 'bcd'}
RULES = {'default': [], 'shifted': ['--window-rule', 'shifted']}


def write(path, data):
    with path.open('x') as out:
        json.dump(data, out, sort_keys=True, indent=1, allow_nan=False)
        out.write('\n')


def generate(root):
    seed = int(root.name)
    root.mkdir()
    for part in (*ARMS, 'queries'):
        (root / part).mkdir()
    hashes = {}
    for name, data in fixtures(seed):
        (root / name).write_bytes(data)
        hashes[name] = digest(data)
    write(root / 'design.json', dict(seed=seed, band=BANDS[seed % 3], starts=START,
                                     shared=SHARED, queries=list(design()), hashes=hashes))


def verify_audio(root):
    hashes = json.loads((root / 'design.json').read_text())['hashes']
    for part in (*ARMS, 'queries'):
        paths = {str(p.relative_to(root)) for p in (root / part).iterdir()}
        require(paths == {k for k in hashes if k.startswith(part + '/')}, 'input inventory')
        for path in paths:
            require(digest((root / path).read_bytes()) == hashes[path], 'audio changed')


def search(task):
    root, binary = task
    verify_audio(root)
    config = root / 'empty.toml'
    config.touch(exist_ok=False)
    env = {k: v for k, v in os.environ.items() if not k.startswith('GUNFINGER_')}
    env['XDG_CACHE_HOME'] = str(root / 'cache')
    queries = [root / 'queries' / (q['key'] + '.wav') for q in design()]
    hashes = {}
    for arm, members in ARMS.items():
        library = root / arm
        command = [binary, '-q', '--config', config, '--jobs', '1',
                   '--peaks-dir', root / (arm + '-peaks')]
        with (root / (arm + '.log')).open('x') as log:
            def run(*args, output=log):
                return subprocess.run(command + list(args), cwd=root, env=env, check=True,
                                      stdin=subprocess.DEVNULL, stdout=output, stderr=log).stdout

            run('index', library)
            catalog = ['--library', library, '--saved-index', 'off']
            stats = json.loads(run('stats', *catalog, '-f', 'json', output=subprocess.PIPE))
            require(stats['assets'] == len(members) and
                    stats['audio_seconds'] == len(members) * SECONDS, 'incomplete index')
            write(root / (arm + '.json'), stats)
            for rule, options in RULES.items():
                dest = root / f'{arm}-{rule}'
                run('identify', *catalog, *options, '--save-dir', dest, *queries)
                require({p.stem for p in dest.glob('*.json')} == {p.stem for p in queries},
                        'incomplete search')
                for path in dest.glob('*.json'):
                    hashes[str(path.relative_to(root))] = digest(path.read_bytes())
    verify_audio(root)
    write(root / 'reports.json', hashes)
    return root.name


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('binary', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('--split', choices=SPLITS, required=True)
    parser.add_argument('--jobs', type=int, choices=range(1, 6), default=1)
    args = parser.parse_args()
    base = args.out.resolve()
    binary = args.binary.resolve(strict=True)
    require_space(base, 4 * 2**30)
    base.mkdir()
    roots = [base / str(seed) for seed in SPLITS[args.split]]
    versions = {tool: subprocess.check_output([tool, '-version'], text=True).splitlines()[0]
                for tool in ('ffmpeg', 'ffprobe')}
    versions.update(python=sys.version, host=platform.system(), binary=digest(binary.read_bytes()),
                    split=args.split, jobs=args.jobs)
    write(base / 'versions.json', versions)
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        list(pool.map(generate, roots))
        write(base / 'inputs.json', {r.name: digest((r / 'design.json').read_bytes()) for r in roots})
        print('All labels and inputs frozen', flush=True)
        for name in pool.map(search, [(r, binary) for r in roots]):
            print('Searched', name, flush=True)
    require(digest(binary.read_bytes()) == versions['binary'], 'executable changed')
    write(base / 'outputs.json', {r.name: digest((r / 'reports.json').read_bytes()) for r in roots})


if __name__ == '__main__':
    main()
