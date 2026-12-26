"""1140. Generate new paired offsets and run a pinned refinement probe offline."""
import argparse
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path
import random
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import blend_diagnosis as bd
from blend_diagnosis import mc, ms, require, write, wr

JOINS = ('cut', 'long', 'loud', 'ramp')
HZ = mc.HZ
WIDTH = 25 * HZ
LENGTH = 15 * HZ


def history(design, batches):
    spans = defaultdict(set)
    contexts = defaultdict(set)
    for q in design['queries']:
        if q['length_seconds'] != 25 or q['join'] != 'fade':
            continue
        target, bed = q['target'], q['surroundings']
        contexts[target].add(bed)
        for name, start, duration in [
            (target, q['reference_start_seconds'], 25),
            (bed, q['surroundings_lead_from_seconds'], q['start_seconds'] + 3),
            (bed, q['surroundings_tail_from_seconds'], 8),
        ]:
            spans[name].add((round(start * HZ), round((start + duration * design['speed']) * HZ)))
    for batch in batches:
        for q in batch:
            target, bed = q['target'], q['surroundings']
            contexts[target].add(bed)
            a = round(q['reference_start_seconds'] * HZ)
            spans[target].add((a, a + round(q['length_seconds'] * q['speed'] * HZ)))
            a = q['context_sample']
            spans[bed].add((a, a + 35 * HZ))
    return {k: sorted(v) for k, v in spans.items()}, contexts


def reuse(start, length, old):
    end = start + length
    intervals = [(max(a, start), min(b, end)) for a, b in old if a < end and b > start]
    return sum(b - a for a, b in ms.sc.merge(intervals))


def fresh_start(rng, size, speed, old):
    # Choose the least reused of 128 jittered strata on the resampled timeline.
    room = size - LENGTH - HZ + 1
    require(room >= 128, 'short target')
    # Hundredths of a native sample keep full-overlap ties exact.
    prior = [(a * 100, b * 100) for a, b in old]
    candidates = []
    for i in range(128):
        offset = HZ // 2 + int((i + rng.random()) * room / 128)
        start = offset * speed
        if all(abs(a - start) >= 100 for a, _ in prior):
            overlap = reuse(start, LENGTH * speed, prior)
            candidates.append((overlap, rng.random(), offset))
    require(candidates, 'no fresh target start')
    overlap, _, offset = min(candidates)
    return offset, overlap / (LENGTH * speed)


def beds(rng, names, files, spans):
    for name in mc.gp.fisher_yates(names, rng):
        audio = mc.decode(files[name], 100)
        require(len(audio) >= WIDTH, 'short context')
        candidates = []
        for i in range(16):
            start = int((i + rng.random()) * (len(audio) - WIDTH + 1) / 16)
            old = spans.get(name, [])
            if any(start == a for a, _ in old):
                continue
            candidates.append((reuse(start, WIDTH, old), rng.random(), start))
        for overlap, _, start in sorted(candidates):
            clip = audio[start:start + WIDTH]
            if all(mc.rms(clip[a * HZ:b * HZ]) >= .003 for a, b in [(0, 5), (5, 8), (17, 20), (20, 25)]):
                yield name, start, overlap / WIDTH, clip
                break


def schedule():
    phases = mc.gp.fisher_yates(range(117), random.Random(19101))
    jitter = random.Random(19102)
    speeds = mc.gp.fisher_yates(mc.SPEEDS * 39, random.Random(19103))
    for i, (phase, speed) in enumerate(zip(phases, speeds, strict=True)):
        yield i, int((phase + jitter.random()) * mc.FLANK / 117), speed


def render(job):
    files, design, spans, excluded, folder, plan = job
    i, pad, speed = plan
    target = design['targets'][i]
    audio = mc.decode(files[target], speed)
    offset, fraction = fresh_start(random.Random(1910400 + i), len(audio), speed, spans[target])
    play = audio[offset:offset + LENGTH]
    names = sorted(set(design['surroundings']) - excluded[target])
    contexts = beds(random.Random(1910500 + i), names, files, spans)
    rows = []
    for slot in range(2):
        choice = next(contexts, None)
        require(choice is not None, 'missing eligible context')
        name, pos, used, bed = choice
        clips = {k: (clip, levels) for k, clip, levels in mc.mix_block(play, bed, mc.FLANK) if k != 'fade'}
        _, scale = clips['long']
        isolated, _ = bd.components(play, bed, 7 * HZ, scale['target_gain'], 0)
        clips['ramp'] = isolated, dict(target_gain=scale['target_gain'], context_gain=0)
        for join in JOINS:
            clip, levels = clips[join]
            require(levels['target_gain'] == scale['target_gain'], 'target scale differs')
            for half, (onset, samples) in enumerate(mc.phases(clip, pad)):
                key = f'g{i:03}-{slot}-{join}-{half}'
                path = folder / f'{key}.wav'
                data = mc.gp.wav_bytes(samples)
                with path.open('xb') as f:
                    f.write(data)
                rows.append(dict(name=key, path=str(path), sha256=mc.gp.sha256(data),
                                 target=target, slot=slot, context=name, context_sample=pos,
                                 context_reuse=used, target_reuse=fraction, offset=offset,
                                 speed=speed / 100, reference_start_seconds=offset * speed / (100 * HZ),
                                 half=half, join=join, start_seconds=onset / HZ,
                                 end_seconds=(onset + LENGTH) / HZ, **levels))
    return rows


def check_block(rows):
    require(len(rows) == 16 and len({q['context'] for q in rows}) == 2, 'missing context')
    for early, late in zip(rows[::2], rows[1::2], strict=True):
        samples = []
        for q in (early, late):
            data = Path(q['path']).read_bytes()
            require(mc.gp.sha256(data) == q['sha256'], 'render changed')
            a = 4 * (round(q['start_seconds'] * HZ) - mc.FLANK)
            b = a + 4 * WIDTH
            audio = data[58:]
            require(len(audio) == 4 * 35 * HZ and audio[:a] == bytes(a)
                    and audio[b:] == bytes(len(audio) - b), 'padding differs')
            samples.append(audio[a:b])
        require(samples[0] == samples[1] and abs(late['start_seconds'] - early['start_seconds'] - 5) < 1e-10,
                'phase pair differs')


def probe(binary, library, folds, dest, rows, jobs, mode):
    plan = dest / 'plan.json'
    write(plan, rows)
    traces = dest / 'traces.jsonl'
    with traces.open('x') as out:
        subprocess.run([binary, library, folds, plan, str(jobs), mode], stdin=subprocess.DEVNULL,
                       stdout=out, check=True)
    with traces.open() as stream:
        for q, line in zip(rows, stream, strict=True):
            result = json.loads(line)
            require(q['name'] == result['name'], 'wrong trace order')
            yield q, result


def compare(q, row, expected):
    for arm in ('present', 'held'):
        for grid, key in zip(row[arm], ('first', 'second'), strict=True):
            for d, e in zip(grid['base'], expected[arm][key], strict=True):
                require(all(d[k] == e[k] for k in ('asset', 'hits', 'windows', 'key_locked', 'confident'))
                        and all(abs(d[k] - e[k]) < 1e-10 for k in ('start_seconds', 'end_seconds', 'speed')),
                        'historical detection changed')
                if key == 'first' and e.get('measured'):
                    c = wr.Candidate(e, expected[arm])
                    require(d['shift'] == list(wr.summary(c.at(5), c.frames)[:2]), 'historical recount changed')
    record = dict(first=row['present'][0]['base'], second=row['present'][1]['base'])
    label = q['start_seconds'], q['end_seconds']
    for rule in ('L', 'L+S'):
        events = ms.sc.Record(record).events(rule, 240)
        require(ms.sc.score_play(events, q['target'], label)['any'] == q['baseline'][rule],
                'historical credit changed')


def run(source, out, binary, jobs):
    mc.require_space(out, 50 * 2**30)
    out.mkdir()
    control = source / 'control'
    design = mc.control(control)
    files, targets = mc.gp.excerpts([control / f'mixotic-set{k}-excerpts' for k in mc.gp.OPEN_SETS])
    library = control / 'L/present/library'
    require(sorted(targets) == design['targets'] and sorted(set(files) - set(targets)) == design['surroundings'],
            'wrong sources')
    for name, path in files.items():
        require(mc.gp.sha256(path.read_bytes()) == design['excerpts'][name]['mp3_sha256'], 'source changed')
        if name in targets:
            require((library / name).samefile(path), 'reference changed')
    folds = out / 'folds.json'
    write(folds, design['fold_of'])
    print('Check both 1081 scores', flush=True)
    batches = bd.baseline(source, design)
    spans, excluded = history(design, batches)
    rows, expected = [], {}
    for batch, items in enumerate(batches):
        root = source / 'study' / str(batch)
        selected = [q for q in items if q['name'].endswith('-15-0-long-1')]
        require(len(selected) == 39, 'missing control')
        for q in selected:
            rows.append(dict(q, path=str(root / 'queries' / (q['name'] + '.wav'))))
            expected[q['name']] = {}
        for arm in mc.ARMS:
            records = wr.read_evidence(root / 'R' / arm / 'evidence.jsonl')
            for q in selected:
                if q['name'] in records:
                    expected[q['name']]['present' if arm == 'present' else 'held'] = records[q['name']]
    print('Native replay on 117 historical controls', flush=True)
    for q, row in probe(binary, library, folds, out, rows, jobs, 'control'):
        compare(q, row, expected[q['name']])
    for batch in range(3):
        mc.require_space(out, 50 * 2**30)
        dest = out / str(batch)
        dest.mkdir()
        with tempfile.TemporaryDirectory(dir=dest) as tmp:
            plans = list(schedule())[39 * batch:39 * (batch + 1)]
            print('Render', batch, flush=True)
            jobs_in = [(files, design, spans, excluded, Path(tmp), plan) for plan in plans]
            with ProcessPoolExecutor(max_workers=jobs) as pool:
                rows = []
                for block in pool.map(render, jobs_in):
                    check_block(block)
                    rows.extend(block)
            print('Paired searches', batch, flush=True)
            for _ in probe(binary, library, folds, dest, rows, jobs, 'paired'):
                pass
            print('Verified', batch, flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('binary', type=Path)
    parser.add_argument('--jobs', type=int, choices=range(1, 9), default=4)
    args = parser.parse_args()
    run(args.source.resolve(), args.out.resolve(), args.binary.resolve(), args.jobs)
