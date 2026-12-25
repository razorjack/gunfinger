"""Local UnmixDB development stress test. See experiment 1090 before running."""

import argparse
from array import array
from concurrent.futures import ProcessPoolExecutor
import hashlib
import json
import math
from pathlib import Path
import random
import shutil
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import reproduce_public as public
from space import require_space
import stability_score as score
from stability_score import dump, require
import unmixdb_window_plays as plays

RATE = 8000
GRADES = [None, *range(24, -7, -2)]
SHAPES = {'long': (6, 20, 'default'), 'short': (2, 17, 'shifted')}
VARIANTS = ('delay', 'codec', 'redraw')
SHARES = {'less': '0.005', 'more': '0.02'}


def digest(path):
    with path.open('rb') as stream:
        return public.digest(stream)


def run(args, **kwargs):
    return subprocess.run(args, check=True, **kwargs)


def audio(data, args):
    return run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-threads', '1',
                '-filter_threads', '1', *args], input=data, stdout=subprocess.PIPE).stdout


def floats(data):
    samples = array('f')
    samples.frombytes(data)
    if sys.byteorder != 'little':
        samples.byteswap()
    return samples


def clip(data, length):
    raw = audio(data, ['-f', 'f32le', '-ar', str(plays.RATE), '-ac', '1', '-i', '-',
                       '-ar', str(RATE), '-f', 'f32le', '-'])
    require(len(raw) == length * RATE * 4, 'wrong clip length')
    return floats(raw)


def damage(signal, seed, grade, lead):
    count = len(signal)
    rms = math.sqrt(sum(x * x for x in signal) / count)
    require(rms > 0, 'silent source')
    rng = random.Random(seed)
    scale = 0 if grade is None else math.sqrt(3) * rms * 10 ** (-grade / 20)
    mixed = array('f', (x + scale * (2 * rng.random() - 1) for x in signal))
    # Constant level across grades for a given excerpt, with room for the codec.
    peak = max(map(abs, signal)) + math.sqrt(3) * rms * 10 ** .3
    return (bytes(lead * RATE * 4) + plays.le_bytes(array('f', (.8 * x / peak for x in mixed)))
            + bytes(RATE * 4))


def encode(path):
    encoded = path.with_suffix('.mp3')
    audio(path.read_bytes(), ['-f', 'f32le', '-ar', str(RATE), '-ac', '1', '-i', '-',
                              '-c:a', 'libmp3lame', '-b:a', '32k', '-threads', '1', str(encoded)])
    decoded = audio(None, ['-i', str(encoded), '-f', 'f32le', '-'])
    require(len(decoded) == path.stat().st_size, 'codec altered query duration')
    return decoded


def write_query(path, data):
    with path.open('xb') as f:
        f.write(data)
    return hashlib.sha256(data).hexdigest()


def render(job):
    root, target, original, start, expected, chosen = job
    source = plays.le_bytes(plays.decode(original))
    require(hashlib.sha256(source).hexdigest() == expected, 'source decode differs')
    hashes = {}
    for shape, (lead, length, _) in SHAPES.items():
        signal = clip(source[4 * start:4 * (start + length * plays.RATE)], length)
        for i, grade in enumerate(GRADES):
            name = f'{target}-{shape}-{i:02}'
            if chosen is not None and name not in chosen:
                continue
            path = root / 'queries' / name
            seed = f'18501-{target}-{shape}'
            if chosen is None:
                hashes[name] = write_query(path, damage(signal, seed, grade, lead))
            else:
                hashes[name + '-delay'] = write_query(path.with_name(name + '-delay'),
                                                       bytes(40 * 4) + path.read_bytes())
                hashes[name + '-codec'] = write_query(path.with_name(name + '-codec'), encode(path))
                hashes[name + '-redraw'] = write_query(path.with_name(name + '-redraw'),
                                                       damage(signal, seed + '-repeat', grade, lead))
    return hashes


def design(root, archives, plan):
    require(digest(plan) == public.DESIGN, 'wrong public design')
    data = json.loads(plan.read_text())
    folders = public.prepare(root, archives)[1::2]
    files, played = plays.excerpts([root / folder for folder in folders])
    require(sorted(played) == data['targets'] and set(files) == set(data['excerpts']),
            'wrong source population')
    (root / 'library').mkdir()
    (root / 'queries').mkdir()
    targets, jobs = {}, []
    copies = set(random.Random(18502).sample(range(117), 39))
    for i, key in enumerate(data['targets'] + data['surroundings']):
        row = data['excerpts'][key]
        require(digest(files[key]) == row['mp3_sha256'], 'source digest mismatch')
        target = f'r{i:03}'
        path = root / 'library' / (target + '.mp3')
        shutil.copyfile(files[key], path)
        if i in copies:
            for j in (1, 2):
                shutil.copyfile(path, path.with_suffix(f'.{j}.mp3'))
        if i < 117:
            targets[target] = data['fold_of'][key]
            jobs.append((root, target, path, data['draws'][key]['play_from'], row['decoded_sha256']))
    return targets, jobs


def libraries(targets):
    extra = [f'r{i:03}.mp3' for i in range(117, 141)]
    random.Random(18503).shuffle(extra)
    original = [t + '.mp3' for t in targets]
    copies = [f'r{i:03}.{j}.mp3' for i in random.Random(18502).sample(range(117), 39)
              for j in (1, 2)]
    base = original + extra[:12]
    return dict(base=base, add=original + extra, remove=original, copies=base + copies)


def select(targets, screened):
    groups = {}
    rng = random.Random(18504)
    for shape, (_, _, rule) in SHAPES.items():
        chosen, controls = {}, {}
        for target in targets:
            keys = [f'{target}-{shape}-{i:02}' for i in range(len(GRADES))]
            controls[target] = rng.choice(keys)
            name = score.choose({k: screened[k] for k in keys}, target, rule)
            if name:
                chosen[target] = name
        groups[shape] = chosen
        groups[shape + '_control'] = controls
    return groups


def search(root, helper, jobs, folder, arm, queries, hashes, check=False):
    require_space(root, 32 * 2**30)
    key = arm.removesuffix('_fixed')
    members = folder / ((key if key in ('remove', 'add', 'copies') else 'base') + '.json')
    allowed = set(json.loads(members.read_text()))
    setting = 'fixed' if arm.endswith('_fixed') else SHARES.get(arm, 'default')
    inputs = [q + '-' + arm if arm in VARIANTS else q for q in queries]
    for name in inputs:
        require(digest(root / 'queries' / name) == hashes[name], 'query changed')
    batch = folder / (arm + '.txt')
    batch.write_text(''.join(f'{name}\n' for name in inputs))
    output = batch.with_suffix('.jsonl')
    partial = output.with_suffix('.partial')
    source = output if output.exists() else partial
    if source == partial:
        with partial.open('w') as stream:
            run([helper, members, setting, batch, str(jobs), 'check' if check else 'single'],
                cwd=root, stdout=stream)
    with source.open() as stream:
        index = json.loads(next(stream))
        require(index['files'] == len(allowed), 'index size differs')
        if setting == 'fixed' or (setting == 'default' and key not in ('remove', 'add', 'copies')):
            require(index['moved'] == 0, 'base filter changed')
        result = {}
        for q, name, line in zip(queries, inputs, stream, strict=True):
            row = json.loads(line)
            require(name == row['query'] and 4 * row['samples'] == (root / 'queries' / name).stat().st_size,
                    'mismatched queries')
            score.validate(row, allowed)
            result[q] = row
    if source == partial:
        partial.replace(output)
    print(folder.name, arm, len(result), flush=True)
    return index, result


def save_or_check(path, value):
    if path.exists():
        require(json.loads(path.read_text()) == value, 'batch design changed')
    else:
        dump(path, value)


def measure(root, helper, jobs, targets, hashes):
    members = libraries(targets)
    save_or_check(root / 'base.json', members['base'])
    _, screened = search(root, helper, jobs, root, 'screen', sorted(hashes), hashes)
    groups = select(targets, screened)
    save_or_check(root / 'selection.json', groups)
    names = sorted({q for group in groups.values() for q in group.values()})
    return members, screened, groups, names


def evaluate(root, helper, jobs, targets, hashes, members, screened, groups, names):
    results, stats = {}, {}
    for fold in [None, *range(5)]:
        side = 'present' if fold is None else 'absent'
        folder = root / ('present' if fold is None else f'absent{fold}')
        folder.mkdir(exist_ok=True)
        selected = [q for q in names if fold is None or targets[q.split('-')[0]] == fold]
        for key, files in members.items():
            kept = [f for f in files if fold is None or targets.get(score.recording(f)) != fold]
            require(all((q.split('-')[0] + '.mp3' in kept) == (fold is None) for q in selected),
                    'incorrect target membership')
            save_or_check(folder / (key + '.json'), kept)
        stats[folder.name] = {}
        for arm in ('base', *score.ARMS):
            index, rows = search(root, helper, jobs, folder, arm, selected, hashes, arm == 'base')
            stats[folder.name][arm] = index
            if arm == 'base' and fold is None:
                require(all(rows[q] == screened[q] for q in selected), 'screen repeat failed')
            results.setdefault((side, arm), {}).update(rows)
    require(all(sorted(rows) == names for rows in results.values()), 'incomplete paired search')
    save_or_check(root / 'indexes.json', stats)
    dump(root / 'summary.json', score.summary(groups, results))


def checkpoint(args):
    root = args.out
    paths = [root / name for name in ('digests.json', 'selection.json', 'screen.jsonl')]
    for directory in ('library', 'peaks'):
        paths.extend(p for p in (root / directory).rglob('*') if p.is_file())
    return dict(plan=digest(args.plan), helper=digest(args.helper), cli=digest(args.cli),
                inputs={str(p.relative_to(root)): digest(p) for p in paths})


def resume(args):
    root = args.out
    require(not (root / 'summary.json').exists(), 'run already complete')
    require(checkpoint(args) == json.loads((root / 'checkpoint.json').read_text()),
            'different study inputs')
    design = json.loads(args.plan.read_text())
    targets = {f'r{i:03}': design['fold_of'][key] for i, key in enumerate(design['targets'])}
    hashes = json.loads((root / 'digests.json').read_text())
    original = {k: v for k, v in hashes.items() if k.count('-') == 2}
    matrix = measure(root, args.helper, args.jobs, targets, original)
    evaluate(root, args.helper, args.jobs, targets, hashes, *matrix)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('archives', 'plan', 'cli', 'helper', 'out'):
        parser.add_argument('--' + key, type=lambda s: Path(s).resolve(), required=True)
    parser.add_argument('--jobs', type=int, choices=range(1, 7), default=6)
    parser.add_argument('--resume', action='store_true')
    args = parser.parse_args()
    root = args.out
    require_space(root, 50 * 2**30)
    if args.resume:
        return resume(args)
    root.mkdir()
    targets, jobs = design(root, args.archives, args.plan)
    config = root / 'empty.toml'
    config.touch()
    run([args.cli, '--config', config, 'index', root / 'library', '--peaks-dir', root / 'peaks',
         '--jobs', str(args.jobs)], cwd=root)
    hashes = {}
    with ProcessPoolExecutor(args.jobs) as pool:
        for batch in pool.map(render, [(*job, None) for job in jobs]):
            hashes.update(batch)
    require(len(hashes) == 117 * len(GRADES) * 2, 'missing screen queries')
    members, screened, groups, names = measure(root, args.helper, args.jobs, targets, hashes)
    with ProcessPoolExecutor(args.jobs) as pool:
        for batch in pool.map(render, [(*job, set(names)) for job in jobs]):
            hashes.update(batch)
    dump(root / 'digests.json', hashes)
    dump(root / 'checkpoint.json', checkpoint(args))
    evaluate(root, args.helper, args.jobs, targets, hashes, members, screened, groups, names)


if __name__ == '__main__':
    main()
