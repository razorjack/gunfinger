#!/usr/bin/env python3
"""1110. Reconcile 1081, reconstruct the components and probe the frozen searches."""

import argparse
from array import array
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
import itertools
import json
from pathlib import Path
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mixing_conditions as mc
import mixing_score as ms
from public_rescues import require, wr

RESULT = '84b7dae1a36e0708ffad644ba59ef832881825ab923875852ae0a1c250d454ec'


def write(path, data):
    with path.open('x') as out:
        json.dump(data, out, allow_nan=False, sort_keys=True)
        out.write('\n')


def heavy(q):
    return q['length_seconds'] == 15 and q['fade_seconds'] == 7


def baseline(root, design):
    saved = (root / 'result.json').read_bytes()
    require(mc.gp.sha256(saved) == RESULT, '1081 result changed')
    expected = json.loads(saved)
    control = ms.verify_control(design, root / 'control')
    require(control == expected['control'] == json.loads((root / 'control-check.json').read_text())['control'],
            'control changed')
    audit = defaultdict(Counter)
    pairs = []
    batches = []
    for batch in range(3):
        folder = root / 'study' / str(batch)
        rows = ms.check_design(folder, design, batch)
        scored = ms.score_batch(folder, folder / 'R', rows, design, audit)
        records = wr.read_evidence(folder / 'R/present/evidence.jsonl')
        for q, pair in zip(rows, scored, strict=True):
            q['baseline'] = pair['any']
            require(pair['event'] == pair['any'], 'overlap scores differ')
            if heavy(q):
                q['saved'] = [records[q['name']][k] for k in ('first', 'second')]
        batches.append(rows)
        pairs.extend(scored)
    require(audit == expected['audit'], 'replay audit differs')
    for score in ms.fh.SCORES:
        for name, cell in ms.table(pairs, score).items():
            require(cell == expected[score][name], '1081 cell differs')
    short = [q['baseline'] for rows in batches for q in rows if heavy(q)]
    require([sum(p[k] for p in short) for k in ('n', *ms.RULES, 'neither')] ==
            [936, 10, 19, 19, 916], 'wrong diagnosis population')
    return batches


def components(play, bed, fade, target_gain, context_gain):
    flank = mc.FLANK
    target = mc.scaled(play, target_gain)
    context = mc.scaled(bed, context_gain)
    silence = array('f', [0]) * (flank + fade)
    faded = mc.gp.assemble(silence, target, silence, flank, fade)
    background = mc.gp.assemble(context[:flank + fade], array('f', [0]) * len(play),
                                context[-flank - fade:], flank, fade)
    return faded, background


def dominant_seconds(target, context):
    step = mc.HZ // 4
    require(len(target) == len(context) and len(target) % step == 0, 'short level block')
    return sum(mc.rms(target[i:i + step]) > mc.rms(context[i:i + step])
               for i in range(0, len(target), step)) / 4


def render(job):
    files, directory, source, plan, rows, job_dir = job
    i, pad, sample, speeds = plan
    target = rows[0]['target']
    by_name = {q['name']: q for q in rows}
    beds = list(itertools.islice(mc.contexts(i, sorted(set(files) - set(source)), files), 2))
    require(len(beds) == 2, 'missing contexts')
    probes = {}
    for length, speed in zip(mc.LENGTHS, speeds, strict=True):
        offset, remainder = divmod(100 * sample, speed)
        audio = mc.decode(files[target], speed)
        n = length * mc.HZ
        require(not remainder and offset + n <= len(audio), 'bad resampling origin')
        play = audio[offset:offset + n]
        for slot, (name, pos, attempt, clip) in enumerate(beds):
            bed = clip[:n + 2 * mc.FLANK]
            for join, mix, levels in mc.mix_block(play, bed, mc.FLANK):
                fade = mc.JOINS[join][0]
                ramp, background = components(play, bed, fade * mc.HZ,
                                              levels['target_gain'], levels['context_gain'])
                dominant = dominant_seconds(ramp[mc.FLANK:-mc.FLANK], background[mc.FLANK:-mc.FLANK])
                for (start, samples), (other, isolated) in zip(mc.phases(mix, pad), mc.phases(ramp, pad), strict=True):
                    half = start // mc.FLANK % 2
                    key = f'p{i:03}-{length}-{slot}-{join}-{half}'
                    q = by_name.pop(key)
                    require(q['target'] == target and q['surroundings'] == name and q['context_sample'] == pos
                            and q['attempt'] == attempt and all(q[k] == v for k, v in levels.items())
                            and start == other == q['start_sample'] and q['sha256'] == mc.gp.sha256(mc.gp.wav_bytes(samples)),
                            'reconstruction differs')
                    stem = f'p{i:03}-{length}-{slot}-{half}-'
                    shared = {k: q[k] for k in ('target', 'speed', 'seconds', 'start_seconds',
                                                 'end_seconds', 'reference_start_seconds')}
                    probes[key] = dict(shared, name=key, mixture=True, deep=heavy(q), sha256=q['sha256'],
                                       path=str(directory / 'queries' / (key + '.wav')), dominant=dominant,
                                       flat=stem + '0', ramp=stem + str(fade))
                    if heavy(q):
                        outside = samples[:start] + isolated[start:start + n] + samples[start + n:]
                        for variant in ('flank', 'taper'):
                            if variant == 'taper':
                                width = mc.HZ // 4
                                for j in range(width):
                                    outside[start - 1 - j] *= j / width
                                    outside[start + n + j] *= j / width
                            label = key + '-' + variant
                            data = mc.gp.wav_bytes(outside)
                            path = job_dir / (label + '.wav')
                            path.write_bytes(data)
                            probes[label] = dict(shared, name=label, mixture=False, deep=True,
                                                 sha256=mc.gp.sha256(data), path=str(path))
                            probes[key][variant] = label
                    control = stem + str(fade)
                    data = mc.gp.wav_bytes(isolated)
                    digest = mc.gp.sha256(data)
                    if control in probes:
                        require(probes[control]['sha256'] == digest, 'gain changed across backgrounds')
                    else:
                        path = job_dir / (control + '.wav')
                        path.write_bytes(data)
                        probes[control] = dict(shared, name=control, mixture=False, sha256=digest,
                                               path=str(path), deep=length == 15 and fade in (0, 7))
    require(not by_name and len(probes) == 100, 'incomplete reconstruction')
    return list(probes.values())


def verify_search(q, row):
    for index, (grid, saved, initial) in enumerate(zip(row['base'], q['saved'], row['initial'], strict=True)):
        require((grid['lines'], grid['aligned_windows']) == (initial['lines'], initial['aligned_windows']),
                'first pass lines changed')
        for d, e in zip(grid['found'], saved, strict=True):
            require(all(d[k] == e[k] for k in ('asset', 'hits', 'windows', 'key_locked'))
                    and all(abs(d[k] - e[k]) < 1e-10 for k in ('start_seconds', 'end_seconds', 'speed')),
                    '1081 search changed')
            if index == 0 and e.get('measured'):
                c = wr.Candidate(e, dict(window_frames=625, frames_per_second=62.5, reach_frames=24))
                require(list(wr.summary(c.at(5), c.frames)[:2]) == d['shift'], 'recount changed')
    require(len(row['near']) == (1 if q['speed'] == 1 else 2), 'unexpected rung spacing')
    if q['speed'] == 1:
        require(row['added'] == row['base'] and row['near'][0] == row['oracle'], 'unity control changed')


def run(root, out, probe, jobs):
    out.mkdir()
    control = root / 'control'
    design = mc.control(control)
    files, played = mc.gp.excerpts([control / f'mixotic-set{k}-excerpts' for k in mc.gp.OPEN_SETS])
    require(sorted(played) == design['targets'] and set(files) == set(design['excerpts'])
            and sorted(set(files) - set(played)) == design['surroundings'], 'wrong development inputs')
    library = control / 'L/present/library'
    for name, path in files.items():
        require(mc.gp.sha256(path.read_bytes()) == design['excerpts'][name]['mp3_sha256'], 'source changed')
        if name in played:
            require((library / name).samefile(path), 'reference changed')
    print('Reconcile 1081', flush=True)
    batches = baseline(root, design)
    write(out / 'folds.json', design['fold_of'])
    for batch, rows in enumerate(batches):
        mc.require_space(out, 70 * 2**30)
        dest = out / str(batch)
        dest.mkdir()
        write(dest / 'rows.json', rows)
        print('Reconstruct', batch, flush=True)
        with tempfile.TemporaryDirectory(dir=dest) as tmp:
            inputs = root / 'study' / str(batch)
            plans = list(mc.schedule())[39 * batch:39 * (batch + 1)]
            groups = ms.groups(rows, 'target')
            jobs_in = [(files, inputs, played, plan, groups[design['targets'][plan[0]]], Path(tmp))
                       for plan in plans]
            with ProcessPoolExecutor(max_workers=jobs) as pool:
                probes = list(itertools.chain.from_iterable(pool.map(render, jobs_in)))
            write(dest / 'plan.json', probes)
            print('Probe', batch, flush=True)
            with (dest / 'traces.jsonl').open('x') as trace:
                subprocess.run([probe, library, out / 'folds.json', dest / 'plan.json', str(jobs)],
                               check=True, stdout=trace, stdin=subprocess.DEVNULL)
            by_name = {q['name']: q for q in rows}
            with (dest / 'traces.jsonl').open() as trace:
                for p, line in zip(probes, trace, strict=True):
                    row = json.loads(line)
                    require(row['name'] == p['name'], 'wrong trace order')
                    if p['deep'] and p['mixture']:
                        verify_search(by_name[p['name']], row)
            print('Verified', batch, flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('probe', type=Path)
    parser.add_argument('--jobs', type=int, choices=range(1, 9), default=4)
    args = parser.parse_args()
    run(args.source.resolve(), args.out.resolve(), args.probe.resolve(), args.jobs)
