#!/usr/bin/env python3
"""1080. Generate and search paired plays after a successful local 1062 repeat."""

import argparse
from array import array
from concurrent.futures import ProcessPoolExecutor
import itertools
import json
import math
import os
from pathlib import Path
import random
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import reproduce_public as recipe
import unmixdb_window_plays as gp
from public_rescues import require
from space import require_space

HZ = gp.RATE
LENGTHS = (15, 20, 25)
SPEEDS = (97, 100, 103)
JOINS = {'cut': (0, 0), 'fade': (3, 0), 'long': (7, 0), 'loud': (7, 6)}
FLANK = 5 * HZ
ARMS = ['present', *recipe.FOLDS]


def schedule(n=117):
    """Randomise separately so a context redraw never changes timing or treatment."""
    phases = gp.fisher_yates(range(n), random.Random(18401))
    jitter = random.Random(18402)
    source = random.Random(18403)
    speeds = gp.fisher_yates(SPEEDS * (n // 3), random.Random(18404))
    for i, phase in enumerate(phases):
        pad = int((phase + jitter.random()) * FLANK / n)
        # Both speed numerators divide this reference index exactly.
        start = (27 + int(source.random() * 35)) * 97 * 103
        shift = SPEEDS.index(speeds[i])
        yield i, pad, start, SPEEDS[shift:] + SPEEDS[:shift]


def decode(path, speed):
    chain = f'aresample={HZ},asetrate={HZ * speed // 100},aresample={HZ}'
    cmd = ['ffmpeg', '-nostdin', '-v', 'error', '-threads', '1', '-filter_threads', '1',
           '-i', path, '-map', '0:a:0', '-ac', '1', '-af', chain, '-f', 'f32le', 'pipe:1']
    audio = array('f')
    audio.frombytes(subprocess.check_output(cmd))
    if sys.byteorder != 'little':
        audio.byteswap()
    require(all(map(math.isfinite, audio)), 'nonfinite audio')
    return audio


def rms(audio):
    return math.sqrt(sum(x * x for x in audio) / len(audio))


def context_ok(audio):
    # Check each entry, exit and flank before applying the envelopes.
    return all(rms(audio[a * HZ:b * HZ]) >= .003
               for a, b in [(0, 5), (5, 8)] +
               [(t + 2, t + 5) for t in LENGTHS] + [(t + 5, t + 10) for t in LENGTHS])


def contexts(i, names, files):
    rng = random.Random(1840500 + i)
    width = (max(LENGTHS) + 10) * HZ
    for name in gp.fisher_yates(names, rng):
        audio = decode(files[name], 100)
        require(len(audio) >= width, 'short context')
        for attempt in range(16):
            start = int(rng.random() * (len(audio) - width + 1))
            clip = audio[start:start + width]
            if context_ok(clip):
                yield name, start, attempt, clip
                break


def scaled(audio, gain):
    return array('f', (x * gain for x in audio))


def peak(audio):
    return max(abs(min(audio)), abs(max(audio)))


def mix_block(play, bed, flank):
    """The same headroom for every join, including the louder bed."""
    n = len(play)
    require(n >= 14 * HZ and len(bed) == n + 2 * flank, 'short passage')
    level = rms(play)
    edges = bed[flank:flank + 7 * HZ] + bed[flank + n - 7 * HZ:flank + n]
    edge_level = rms(edges)
    require(level > 0 and edge_level > 0, 'silent passage')
    relative = level / edge_level
    gain = .9 / max(peak(play), peak(bed) * relative * 10**.3)
    target = scaled(play, gain)
    for db in (0, 6):
        context = scaled(bed, gain * relative * 10**(db / 20))
        for join, (seconds, boost) in JOINS.items():
            if boost != db:
                continue
            fade = seconds * HZ
            head = context[:flank + fade]
            tail = context[flank + n - fade:]
            clip = gp.assemble(head, target, tail, flank, fade)
            maximum = peak(clip)
            require(len(clip) == len(bed) and maximum <= .901, 'bad mix length or level')
            levels = []
            target_edges = []
            if fade:
                # Actual contribution of each competing flank after the ramp.
                levels = [rms(array('f', (x * (1 - j / fade) for j, x in enumerate(head[flank:])))),
                          rms(array('f', (x * j / fade for j, x in enumerate(tail[:fade]))))]
                target_edges = [rms(array('f', (x * j / fade for j, x in enumerate(target[:fade])))),
                                rms(array('f', (x * (1 - j / fade) for j, x in enumerate(target[-fade:]))))]
                require(min(levels) > 0, 'silent overlap')
            yield join, clip, dict(peak=maximum, target_rms=rms(target), context_rms=levels,
                                   target_edges=target_edges, target_gain=gain, context_gain=gain * relative * 10**(db / 20))


def phases(clip, pad):
    require(0 <= pad < FLANK, 'phase outside stratum')
    for prefix in (pad, pad + FLANK):
        audio = array('f', [0]) * prefix
        audio.extend(clip)
        audio.extend(array('f', [0]) * (2 * FLANK - prefix))
        yield prefix + FLANK, audio


def render(job):
    out, design, files, plan = job
    i, pad, start, speeds = plan
    target = design['targets'][i]
    beds = list(itertools.islice(contexts(i, design['surroundings'], files), 2))
    require(len(beds) == 2, 'missing eligible contexts')
    rows = []
    for length, speed in zip(LENGTHS, speeds, strict=True):
        offset, remainder = divmod(start * 100, speed)
        audio = decode(files[target], speed)
        n = length * HZ
        require(not remainder and offset + n <= len(audio), 'invalid target span')
        for slot, (name, pos, attempt, bed) in enumerate(beds):
            block = mix_block(audio[offset:offset + n], bed[:n + 2 * FLANK], FLANK)
            for join, clip, levels in block:
                for onset, samples in phases(clip, pad):
                    half = (onset // FLANK) % 2
                    key = f'p{i:03}-{length}-{slot}-{join}-{half}'
                    data = gp.wav_bytes(samples)
                    (out / 'queries' / f'{key}.wav').write_bytes(data)
                    rows.append(dict(name=key, target=target, fold=design['fold_of'][target],
                                     length_seconds=length, speed=speed / 100, join=join,
                                     fade_seconds=JOINS[join][0], surroundings=name, slot=slot,
                                     context_sample=pos, attempt=attempt, start_sample=onset,
                                     reference_start_seconds=start / HZ, start_seconds=onset / HZ,
                                     end_seconds=(onset + n) / HZ, phase_seconds=onset % (10 * HZ) / HZ,
                                     seconds=len(samples) / HZ, sha256=gp.sha256(data), **levels))
    return rows


def truth(out, rows, arm):
    mixes = []
    for q in rows:
        plays = []
        if arm == 'present':
            plays = [dict(gp.truth_play(q), speed=q.get('speed', gp.SPEED))]
        elif arm != f"fold-{q['fold']}":
            continue
        path = out / 'queries' / (q['name'] + '.wav')
        mixes.append(dict(audio=str(path), mix=dict(name=q['name'], seconds=q['seconds'], plays=plays)))
    return dict(mixes=mixes)


def search(root, out, arm, jobs):
    info = json.loads((root / 'versions.json').read_text())
    binary = root / 'target' / info['host'] / 'release/gunfinger-eval'
    work = out / 'R' / arm
    reports = work / 'reports'
    reports.mkdir(parents=True)
    (reports / 'duplicate-clusters.json').write_text(json.dumps(
        dict(criterion='every file its own cluster', duplicates=[], pairs=[])))
    env = {k: v for k, v in os.environ.items() if not k.startswith('GUNFINGER_')}
    with (work / 'search.log').open('x') as log:
        subprocess.run([binary, '--jobs', str(jobs), '--corpus', f'L/{arm}',
                        '--peaks-dir', f'L/{arm}/ladder', '--verdicts', 'L/verdicts.txt',
                        '--same-titles', 'L/titles.txt', '--work', work,
                        '--ladder-evidence', work / 'evidence.jsonl', 'external-mixes',
                        '--truth', out / f'truth-{arm}.json'], stdin=subprocess.DEVNULL,
                       stdout=log, stderr=log, check=True, cwd=root, env=env)


def control(root):
    recipe.verify_generated(root / 'Q')
    design = json.loads((root / 'Q/plays.json').read_text())
    summary = json.loads((root / 'summary.json').read_text())
    require(len(summary['checks']) == 34 and all(v['observed'] == v['expected']
            for v in summary['checks'].values()), 'control failed')
    for arm, members in gp.library_members(design):
        require(gp.listed(root / 'L' / arm / 'library') == set(members), 'wrong library')
    return design


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('control', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('--jobs', type=int, choices=range(1, 9), default=4)
    args = parser.parse_args()
    root, dest = args.control.resolve(), args.out.resolve()
    design = control(root)
    files, played = gp.excerpts([root / f'mixotic-set{k}-excerpts' for k in gp.OPEN_SETS])
    require(sorted(played) == design['targets'] and set(files) == set(design['excerpts']),
            'unexpected excerpt membership')
    for name, path in files.items():
        require(gp.sha256(path.read_bytes()) == design['excerpts'][name]['mp3_sha256'],
                'wrong source digest')
    del design['queries']
    for batch in range(3):
        require_space(dest, 45 * 2**30)
        out = dest / str(batch)
        (out / 'queries').mkdir(parents=True)
        plans = list(schedule())[39 * batch:39 * (batch + 1)]
        print('Render', batch, flush=True)
        with ProcessPoolExecutor(max_workers=args.jobs) as pool:
            groups = pool.map(render, [(out, design, files, plan) for plan in plans])
            rows = [q for group in groups for q in group]
        require(len({q['name'] for q in rows}) == len(rows) == 1872, 'incomplete batch')
        (out / 'plays.json').write_text(json.dumps(rows, indent=1))
        for arm in ARMS:
            print('Search', batch, arm, flush=True)
            (out / f'truth-{arm}.json').write_text(json.dumps(truth(out, rows, arm)))
            search(root, out, arm, args.jobs)


if __name__ == '__main__':
    main()
