"""1270. Repeat only the partial 1260 searches with A, one command per batch."""

from concurrent.futures import ProcessPoolExecutor
from difflib import unified_diff
import json
import os
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import period_probe as probe
import short_timing as old
from short_timing import (BATCHES, SEEDS, batch, checked, data, digest, git, require, safe, write)

BASE = '21946fba9acc421a3715df078e7fc7fa3fe54e81'
REGISTRATION = '1eb8d44f5b7d0e668d751869c47cff7d26766dff'
PINS = {
    'run/inputs.json': '346d2f53ca185c69a55c74dad37ff3a0912a577b63a5f232600f4094cfe8b4fd',
    'run/frozen.json': 'd24cb53098a43caee8b78b589f5b0e2c3d1706c4c1d698a2a3befafb9f0b03dd',
    'result.json': '981fad9f4a1107f208bb3cee176b60f7fef7160ada19714afed933c196016c75',
}
GROUPS = {i: [j for j, (q, phase, _) in enumerate(cases)
              if phase is not None and q['kind'] in batch.SIDES]
          for i, cases in enumerate(BATCHES)}
GROUPS = {i: slots for i, slots in GROUPS.items() if slots}


def scratch():
    return safe(old.scratch().parent / 's204')


def instrument(text):
    text = probe.insert(text, '                if same_asset.len() < MIN_LINE_HITS', '''
                if asset == 0 && !same_asset.is_empty() {
                    let hits: Vec<_> = same_asset.iter().map(|h| {
                        (h.anchor, points[h.anchor as usize].frame, h.frame(&self.phases.of_points))
                    }).collect();
                    let mut row = String::new();
                    for (n, (anchor, frame, posting)) in hits.iter().enumerate() {
                        use std::fmt::Write;
                        if n > 0 { row.push(','); }
                        assert!(write!(row, "[{anchor},{frame:?},{posting}]").is_ok());
                    }
                    eprintln!("@post [{window},[{row}]]");
                }''')
    return probe.insert(text, '    eprintln!("@bins [', '''
    for l in &lines {
        eprintln!("@raw [{},{},{:?},{},{:?},{:?}]",
            l.asset.0, l.window, l.offset, l.hits, l.first, l.last);
    }''')


def sources(create=False):
    paths = ['Cargo.toml', 'Cargo.lock', 'crates/gunfinger-eval/Cargo.toml',
             'crates/gunfinger', 'crates/gunfinger-core']
    require(not git('diff', '--name-only', probe.BASE, BASE, '--',
                    *[':/' + p for p in paths]), 'product change')
    files = dict(probe.sources())
    require(files['probe.diff'].encode() == data(old.scratch() / 'src/probe.diff'),
            '1260 probe')
    files[probe.LINES] = instrument(files[probe.LINES])
    diff = []
    for path in (probe.CLI, probe.SEARCH, probe.REFINE, probe.LINES):
        original = git('show', BASE + ':' + path).decode()
        diff.extend(unified_diff(original.splitlines(True), files[path].splitlines(True), path, path))
    require(sum(line.startswith('--- ') for line in diff) == 4 and
            not any(line.startswith('-') and not line.startswith('--- ') for line in diff),
            'expected insertions only')
    files['probe.diff'] = ''.join(diff)
    dest = safe(scratch() / 'src')
    if create:
        dest.mkdir()
    for name, text in files.items():
        path = safe(dest / name)
        if create:
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open('x') as out:
                out.write(text)
        require(data(path) == text.encode(), 'probe mismatch')
    require({str(p.relative_to(dest)) for p in dest.rglob('*') if p.is_file()} == set(files),
            'unexpected source')


def archive():
    base = old.scratch()
    pins = data(base / 'results.sha256').decode().splitlines()
    require(len(pins) == len(PINS) and set(pins) == {f'{v}  {base / k}' for k, v in PINS.items()},
            '1260 pins')
    log = data(base / 'search.log').decode().splitlines()
    frozen = checked(base / 'run/frozen.json', PINS['run/frozen.json'])
    record = checked(base / 'run/inputs.json', PINS['run/inputs.json'])
    require(frozen['inputs'] == PINS['run/inputs.json'] and record['registration'] == REGISTRATION
            and log[-1] == 'EXIT=0' and 'Frozen evidence ' + PINS['run/frozen.json'] in log
            and 'Frozen inputs ' + frozen['inputs'] in log, '1260 provenance')
    old.pins(base, record)
    return record['inputs'], frozen['outputs'], checked(base / 'result.json', PINS['result.json'])


def expected(inputs):
    require(sum(map(len, GROUPS.values())) == 48, 'partial design')
    groups = {}
    for seed in SEEDS:
        for i, slots in GROUPS.items():
            key = f'{seed}/{i}'
            names = [f'1/{n}.wav' for n in range(4)] + [f'queries/{j:02}.wav' for j in slots]
            groups[key] = {n: inputs[key][n] for n in names}
    return groups


def material(task):
    seed, plan, dest, groups = task
    require(seed in SEEDS and plan['seed'] == seed, 'family')
    raw = dict(old.synth.fixtures(seed))
    require({k: digest(v) for k, v in raw.items()} == plan['hashes'], '1150 material')
    refs = {f'1/{i}.wav': raw[f'present/{r}.wav'] for i, r in enumerate('abcd')}
    placements = {}
    for q in old.SHORT:
        if q['kind'] in batch.SIDES:
            placements.update(old.placements(raw[f"queries/{q['key']}.wav"], q))
    for i, slots in GROUPS.items():
        key = f'{seed}/{i}'
        files = refs.copy()
        for j in slots:
            q, phase, period = BATCHES[i][j]
            files[f'queries/{j:02}.wav'] = placements[q['key'], phase, period]
        require({k: digest(v) for k, v in files.items()} == groups[key], '1260 material')
        for name, wav in files.items():
            path = dest / key / name
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open('xb') as f:
                f.write(wav)


def inventory(root, slots):
    files = batch.inventory(root / '1-shifted')
    require(set(files) == {f'{j:02}.json' for j in slots}, 'report inventory')
    return {**{'1-shifted/' + k: v for k, v in files.items()},
            **{k: digest(data(root / k)) for k in ('1.json', 'cli.log')}}


def search(task):
    binary, root, inputs = task

    def verify():
        require({d + '/' + n: v for d in ('1', 'queries')
                 for n, v in batch.inventory(root / d).items()} == inputs, 'changed inputs')

    verify()
    env = {k: v for k, v in os.environ.items() if not k.startswith('GUNFINGER_')}
    env['XDG_CACHE_HOME'] = str(root / 'cache')
    config, library, peaks = root / 'empty.toml', root / '1', root / '1-peaks'
    config.touch(exist_ok=False)
    command = [binary, '-q', '--config', config, '--jobs', '1', '--peaks-dir', peaks]
    catalog = ['--library', library, '--saved-index', 'off']
    with (root / 'cli.log').open('x') as log:
        def run(*args, output=log):
            return subprocess.run(command + list(args), cwd=root, env=env, check=True,
                                  stdin=subprocess.DEVNULL, stdout=output, stderr=log).stdout

        run('index', library)
        names = sorted(batch.member(data(p)) for p in safe(peaks).glob('*.peaks'))
        require(names == [f'{i}.wav' for i in range(4)], 'membership')
        stats = json.loads(run('stats', *catalog, '-f', 'json', output=subprocess.PIPE))
        write(root / '1.json', dict(names=names, stats=stats, revision=batch.revision(library, names)))
        run('identify', *catalog, '--playback', 'both', '--window-rule', 'shifted',
            '--save-dir', root / '1-shifted', *sorted((root / 'queries').iterdir()))
    verify()
    require(data(config) == b'', 'changed config')
    return inventory(root, GROUPS[int(root.name)])


def pins(record):
    base = scratch()
    old.pins(base, record)
    require(git('rev-parse', record['registration'] + '^').decode().strip() == BASE
            and not git('diff', '--name-only', record['registration'], '--', ':/scripts/analysis'),
            'registration changed')


def version(binary):
    sources()
    record = dict(registration=git('rev-parse', 'HEAD').decode().strip(),
                  binary=digest(data(binary)), probe=digest(data(scratch() / 'src/probe.diff')))
    pins(record)
    return record


def observe(dest, replay):
    base = scratch()
    require(safe(dest).parent == base and dest.name.startswith('run') and safe(replay).parent == base,
            'session scope')
    binary = base / 'target/release/gunfinger'
    build = version(binary)
    inputs, _, result = archive()
    require(checked(replay, PINS['result.json']) == result, '1260 replay required')
    groups = expected(inputs)
    plans = old.archive(base)
    batch.require_space(dest, 90 * 2**30)
    dest.mkdir()
    with ProcessPoolExecutor(max_workers=16) as pool:
        list(pool.map(material, [(s, plans[s], dest, groups) for s in SEEDS]))
        record = dict(build, inputs=groups)
        write(dest / 'inputs.json', record)
        pin = digest(data(dest / 'inputs.json'))
        print('Frozen inputs', pin, flush=True)
        outputs = dict(zip(groups, pool.map(search, [(binary, dest / k, v)
                                                     for k, v in groups.items()]), strict=True))
    require(version(binary) == build and checked(dest / 'inputs.json', pin) == record,
            'changed observation')
    write(dest / 'frozen.json', dict(inputs=pin, outputs=outputs))
    print('Frozen evidence', digest(data(dest / 'frozen.json')), flush=True)


if __name__ == '__main__':
    if sys.argv[1:] == ['prepare']:
        sources(True)
    else:
        observe(Path(sys.argv[1]), Path(sys.argv[2]))
