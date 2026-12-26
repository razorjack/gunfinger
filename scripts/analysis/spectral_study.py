"""1170. Generate the fixed development batch and keep labels out of the probe."""
from concurrent.futures import ProcessPoolExecutor
import argparse
import json
from pathlib import Path
import random
import re
import shutil
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import refinement_gain as rg
from refinement_gain import HZ, LENGTH, mc, require, write

gp = mc.gp
CORES = (8, 10, 12, 15)
ARMS = ('source', 'absent', *(f'{role}{n}' for n in CORES for role in ('both', 'only')))


def read(path):
    return json.loads(path.read_text())


def digest(path):
    return gp.sha256(path.read_bytes())


def inputs(work):
    root = work / 's184/control'
    design = read(root / 'Q/plays.json')
    require(len(design['targets']) == 117 and len(design['surroundings']) == 24
            and set(design['targets'] + design['surroundings']) == set(design['excerpts']),
            'wrong source inventory')
    files = {}
    for key, entry in design['excerpts'].items():
        folder, name = key.split('/')
        require(folder in ('set044', 'set222', 'set281') and name.endswith('.mp3'), 'bad source')
        path = root / f'mixotic-{folder}-excerpts' / 'refsongs' / name
        require(path.resolve().is_relative_to(root) and digest(path) == entry['mp3_sha256'], 'source changed')
        files[key] = path
    for field in ('mp3_sha256', 'decoded_sha256'):
        require(len({x[field] for x in design['excerpts'].values()}) == 141, 'duplicate source')
    return design, files


def historical(work, out, design, files):
    library = out / 'library'
    library.mkdir()
    for i, key in enumerate(sorted(design['targets'])):
        shutil.copyfile(files[key], library / f'{i:03}.mp3')
    queries = out / 'queries'
    queries.mkdir()
    truth = []
    for batch in range(3):
        base = work / 's184/study' / str(batch)
        original = {q['name']: q for q in read(base / 'plays.json')}
        for row in read(work / 's188/run' / str(batch) / 'rows.json'):
            if not rg.bd.heavy(row):
                continue
            name = row['name']
            require(re.fullmatch(r'p[0-9]{3}-15-[01]-(long|loud)-[01]', name)
                    and all(row[k] == v for k, v in original[name].items()), 'historical play differs')
            path = base / 'queries' / (name + '.wav')
            require(path.resolve().is_relative_to(base) and digest(path) == row['sha256'], 'query changed')
            query = f'{len(truth):04}.wav'
            shutil.copyfile(path, queries / query)
            truth.append(dict(row, query=query, file=sorted(design['targets']).index(row['target'])))
    require(len(truth) == len({q['name'] for q in truth}) == 936, 'wrong historical denominator')
    write(out / 'truth.json', truth)


def history(work, design):
    batches = [read(work / 's184/study' / str(i) / 'plays.json') for i in range(3)]
    old, contexts = rg.history(design, batches)
    for i in range(3):
        rows = read(work / 's191/run' / str(i) / 'plan.json')
        require(len(rows) == 624, 'missing recent plan')
        for q in rows:
            a = round(q['reference_start_seconds'] * HZ)
            old[q['target']].append((a, a + round(q['speed'] * LENGTH)))
            b = q['context_sample']
            old.setdefault(q['context'], []).append((b, b + rg.WIDTH))
            contexts[q['target']].add(q['context'])
    return old, contexts


def start(size, speed, old, rng):
    # All starts for which the resampled and native timelines meet at a sample.
    width = LENGTH * speed // 100
    first = (10 * HZ + speed - 1) // speed
    last = (size - width - 10 * HZ) // speed
    candidates = [(rg.reuse(i * speed, width, old), i) for i in range(first, last + 1)
                  if all(abs(i * speed - a) > 1 for a, _ in old)]
    minimum = min(candidates)[0]
    tied = [i for amount, i in candidates if amount == minimum]
    return rng.choice(tied) * 100, minimum / width


def substitute(target, exterior, a, speed, length):
    middle = ((15 - length) * HZ * speed) // 200
    left = a + middle
    right = left + length * HZ * speed // 100
    # Cover the resampler support. Crossfade only outside that guard.
    lo, hi = left - 64, right + 64
    require(441 <= lo and hi + 441 <= min(len(target), len(exterior)), 'short exterior')
    result = exterior[:]
    result[lo:hi] = target[lo:hi]
    for i in range(441):
        for j in (lo - 1 - i, hi + i):
            result[j] = target[j] + (i + 1) / 441 * (exterior[j] - target[j])
    require(result[left:right] == target[left:right] and result != target, 'copy differs')
    return result


def save(path, audio):
    with path.open('xb') as f:
        f.write(gp.wav_bytes(audio))


def render(job):
    files, old, beds, target, donor, i, speed, pad, folder = job
    native = mc.decode(files[target], 100)
    exterior = mc.decode(files[donor], 100)
    offset, reuse = start(min(len(native), len(exterior)), speed, old[target], random.Random(71001 + 1000*i))
    a = offset * speed // 100
    source = folder / f't{i:02}.wav'
    save(source, native)
    play = mc.decode(source, speed)[offset:offset + LENGTH]
    require(len(play) == LENGTH and mc.rms(play) > 0, 'bad target')
    for n in CORES:
        path = folder / f'c{i:02}-{n}.wav'
        save(path, substitute(native, exterior, a, speed, n))
        b = (15 - n) * HZ // 2
        copied = mc.decode(path, speed)[offset:offset + LENGTH]
        require(copied[b:b+n*HZ] == play[b:b+n*HZ] and (copied == play) == (n == 15),
                'rendered substitution not as specified')
    bed, pos, fraction, clip = next(rg.beds(random.Random(71004 + 1000*i), beds, files, old))
    rows = []
    for join, music, levels in mc.mix_block(play, clip, mc.FLANK):
        if join not in ('long', 'loud'):
            continue
        require(min(levels['target_edges']) > 0 and 0 < levels['peak'] <= .901, 'bad mixture')
        for half, (onset, audio) in enumerate(mc.phases(music, pad)):
            query = f'{i*4+len(rows):04}.wav'
            path = folder / 'queries' / query
            save(path, audio)
            rows.append(dict(query=query, block=i, target=target, donor=donor, bed=bed, pos=pos,
                             reuse=reuse, bed_reuse=fraction, speed=speed, join=join, half=half,
                             onset=onset/HZ, a=a, levels=levels, sha256=digest(path)))
    require(len(rows) == 4 and len({q['levels']['target_gain'] for q in rows}) == 1, 'pair changed')
    for x, y in zip(rows[::2], rows[1::2], strict=True):
        def clip_bytes(q):
            data = (folder / 'queries' / q['query']).read_bytes()[58:]
            k = 4 * (round(q['onset'] * HZ) - mc.FLANK)
            require(len(data) == 35*4*HZ and not any(data[:k]) and not any(data[k+4*rg.WIDTH:]),
                    'padding differs')
            return data[k:k+4*rg.WIDTH]
        require(clip_bytes(x) == clip_bytes(y), 'phase pair differs')
    return rows


def catalogue(arm, slot, block):
    if slot < 20 and arm != 'absent' and not arm.startswith('only'):
        return f't{block+slot:02}.wav'
    if 20 <= slot < 40 and arm not in ('source', 'absent'):
        return f'c{block+slot-20:02}-{int(arm[4:])}.wav'
    return f'f{slot:02}.mp3'


def native_digest(path):
    return gp.sha256(gp.le_bytes(mc.decode(path, 100)))


def generate(work, out, design, files, jobs):
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        native = list(pool.map(native_digest, files.values()))
    require(len(set(native)) == 141, 'duplicate native PCM')
    write(out / 'native.json', dict(zip(files, native, strict=True)))
    old, contexts = history(work, design)
    names = gp.fisher_yates(sorted(design['targets']), random.Random(71000))
    targets, fillers = names[:60], names[60:]
    phases = random.Random(71002)
    strata = gp.fisher_yates(range(60), phases)
    speeds = gp.fisher_yates(mc.SPEEDS * 20, random.Random(71003))
    for group in range(3):
        folder = out / str(group)
        (folder / 'queries').mkdir(parents=True)
        for k, key in enumerate(fillers):
            shutil.copyfile(files[key], folder / f'f{k:02}.mp3')
        tasks = []
        for j in range(20):
            i = 20*group + j
            target = targets[i]
            beds = sorted(set(design['surroundings']) - contexts[target])
            pad = int((strata[i] + phases.random()) * mc.FLANK / 60)
            tasks.append((files, old, beds, target, fillers[20+j], i, speeds[i], pad, folder))
        with ProcessPoolExecutor(max_workers=jobs) as pool:
            rows = [q for block in pool.map(render, tasks) for q in block]
        write(folder / 'truth.json', rows)
        write(folder / 'fillers.json', fillers)
        for arm in ARMS:
            dest = folder / arm
            dest.mkdir()
            for k in range(57):
                path = folder / catalogue(arm, k, 20*group)
                (dest / f'{k:03}{path.suffix}').hardlink_to(path)


def inventory(folder):
    return {p.name: digest(p) for p in sorted(folder.iterdir())}


def search(out, binary, mode, jobs):
    folders = [out] if mode == 'reach' else [out / str(i) for i in range(3)]
    for folder in folders:
        queries = inventory(folder / 'queries')
        truth = read(folder / 'truth.json')
        require(queries == {q['query']: q['sha256'] for q in truth}, 'query inventory differs')
        write(folder / 'queries.json', queries)
        for arm in (['library'] if mode == 'reach' else ARMS):
            library = folder / arm
            members = inventory(library)
            require(len(set(members.values())) == (117 if mode == 'reach' else 57), 'wrong membership')
            if mode == 'pilot':
                expected = [digest(folder / catalogue(arm, k, 20*int(folder.name))) for k in range(57)]
                require(list(members.values()) == expected, 'wrong index')
                for j in range(20):
                    present = arm == 'source' or arm.startswith('both')
                    require((digest(folder / f't{20*int(folder.name)+j:02}.wav') in expected) == present,
                            'omission differs')
            write(folder / f'{arm}.json', members)
            trace = folder / f'{arm}.jsonl'
            with trace.open('x') as stream:
                subprocess.run([binary, library, folder / 'queries', mode, str(jobs)],
                               check=True, stdout=stream, stdin=subprocess.DEVNULL)
            with trace.open() as stream:
                header = json.loads(next(stream))
                require([name for name, _ in header['files']] == list(members)
                        and header['postings'] > 0 and header['excluded'], 'index differs')
                require([json.loads(line)['query'] for line in stream] == list(queries), 'missing query')
            require(inventory(library) == members and inventory(folder / 'queries') == queries, 'changed inputs')
            print('verified', folder.name, arm, flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=['reach', 'pilot'])
    parser.add_argument('work', type=Path)
    parser.add_argument('dest', type=Path)
    parser.add_argument('binary', type=Path)
    parser.add_argument('--jobs', type=int, choices=range(1, 17), default=16)
    args = parser.parse_args()
    mc.require_space(args.dest, 55 * 2**30)
    if args.mode == 'pilot':
        require(read(args.dest / 'reach/result.json')['pass'], 'reach failed')
    dest = args.dest / args.mode
    dest.mkdir()
    design, files = inputs(args.work)
    if args.mode == 'reach':
        historical(args.work, dest, design, files)
    else:
        generate(args.work, dest, design, files, args.jobs)
    search(dest, args.binary, args.mode, args.jobs)
