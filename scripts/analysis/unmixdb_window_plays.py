#!/usr/bin/env python3
"""Session 141: short plays generated from UnmixDB's open half, for the
window effect on data anyone can regenerate (docs/brief-141.md;
experiments 0850-0859; the recipe docs/publication/unmixdb-window-test.md).

From the open half's 141 reference excerpts (sets 044, 222 and 281; brief
97, D1), the 117 that a mix with audio plays are targets and the 24 that
none plays are surroundings, never indexed. For each target, in the
targets' sorted order, one generator (Python's `random.Random(seed)`)
draws four numbers in [0, 1): the play's start in the excerpt, its phase,
its surroundings excerpt and the place in the surroundings. Each target
gives 6 queries: plays of 15, 20 and 25 s, each joined to its
surroundings by hard cuts and by 3 s crossfades, all at -3% speed
(turntable: FFmpeg's `aresample=44100,asetrate=42777,aresample=44100`,
the harness's own chain). The 6 queries of one target share its start,
phase and surroundings, so they differ only in length and join.

**A query** (samples at 44,100 Hz, mono, after the speed change): the
surroundings from `lead_from` until the play starts (plus the crossfade),
the play, then the surroundings from `tail_from` (20 s of the
surroundings' source time later) for 5 s (plus the crossfade). The play
starts at `start = 5 + ((phase + 5) mod 10)` s, so `start mod 10 = phase`
and the lead lasts 5 to 15 s; `phase` is uniform over 0-10 s
(continuous: the draw times 10, applied at the nearest sample). The
crossfades are linear and lie inside the play's length, as the harness's
`nas_panel::amid` makes them: the play rises over its first 3 s while the
lead falls, and falls over its last 3 s while the tail rises. The play is
labelled audible from `start` to `start + length`.

**Folds** for the held-out control: the targets shuffled by a second
generator (`seed + 1`, Fisher-Yates from the end with `random()`), the
target at shuffled place i in fold i mod 5. A query's held-out library is
the 117 targets without its fold.

Commands:

    unmixdb_window_plays.py generate --set DIR [--set DIR ...] --seed S --out OUT [--jobs N]
    unmixdb_window_plays.py libraries --set DIR ... --plays OUT/plays.json --out DIR [--check]
    unmixdb_window_plays.py compare A/digests.txt B/digests.txt

`generate` refuses sets 123, 230 and 275 and any folder that is not an
extracted `mixotic-setNNN-excerpts` folder, and writes OUT/queries/*.wav
(32-bit float), OUT/plays.json (the design: every draw, splice and
digest), OUT/digests.txt (SHA-256 of every query and every decoded
excerpt) and the harness's truth files: OUT/truth-present.json (each
query's play) and OUT/truth-fold-K.json (the queries of fold K, with no
play: their target is not indexed). `libraries` hard-links the present
library (117 targets) and the 5 held-out libraries under DIR, a new
folder, and checks that each holds exactly its members (`--check` only
checks). `compare`
compares two digest lists.

Standard library only; FFmpeg decodes. The output does not depend on
`--jobs`.
"""

import argparse
import concurrent.futures
import hashlib
import json
import math
import os
import random
import struct
import subprocess
import sys
from array import array
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unmixdb_truth as ut  # noqa: E402

RATE = 44100
SPEED = 0.97
LENGTHS = (15, 20, 25)
JOINS = ('cut', 'fade')
FADE_SECONDS = 3.0
LEAD_LEAST_SECONDS = 5.0
GRID_SECONDS = 10.0
TAIL_SECONDS = 5.0
TAIL_FROM_SOURCE_SECONDS = 20.0
START_MARGIN_SECONDS = 0.5
FOLDS = 5
OPEN_SETS = ('044', '222', '281')
CHAIN = f'aresample={RATE},asetrate={round(RATE * SPEED)},aresample={RATE}'


def seconds_to_samples(seconds):
    return int(round(seconds * RATE))


def play_start(phase):
    """The play's start in the query, in seconds: 5-15 s, at `phase` modulo
    the 10 s grid."""
    return LEAD_LEAST_SECONDS + math.fmod(phase + LEAD_LEAST_SECONDS, GRID_SECONDS)


def fisher_yates(items, rng):
    out = list(items)
    for i in range(len(out) - 1, 0, -1):
        j = int(rng.random() * (i + 1))
        out[i], out[j] = out[j], out[i]
    return out


def folds_of(targets, seed):
    order = fisher_yates(targets, random.Random(seed + 1))
    return {t: i % FOLDS for i, t in enumerate(order)}


def draw(targets, surroundings, slowed, seed):
    """Each target's draws: the play's first sample in the slowed excerpt,
    the phase, the surroundings and the lead's first sample in them."""
    rng = random.Random(seed)
    longest = seconds_to_samples(max(LENGTHS))
    margin = seconds_to_samples(START_MARGIN_SECONDS)
    tail_gap = seconds_to_samples(TAIL_FROM_SOURCE_SECONDS / SPEED)
    tail_need = seconds_to_samples(TAIL_SECONDS + FADE_SECONDS)
    out = {}
    for t in targets:
        u_start, u_phase, u_sur, u_lead = (rng.random() for _ in range(4))
        room = slowed[t] - longest - margin
        if room <= 0:
            sys.exit(f'{t}: too short for a play of {max(LENGTHS)} s')
        sur = surroundings[int(u_sur * len(surroundings))]
        sur_room = slowed[sur] - tail_gap - tail_need
        if sur_room <= 0:
            sys.exit(f'{sur}: too short to surround a play')
        out[t] = {
            'play_from': int(u_start * room),
            'phase_drawn': 10.0 * u_phase,
            'surroundings': sur,
            'lead_from': int(u_lead * sur_room),
        }
        out[t]['tail_from'] = out[t]['lead_from'] + tail_gap
    return out


def assemble(lead, play, tail, start, fade):
    """The query's samples (`nas_panel::amid`): lead until `start` (plus
    `fade`), the play from `start`, the tail from the play's last `fade`
    samples. Values are summed in double precision and stored as 32-bit
    floats."""
    if len(lead) < start + fade or len(play) < 2 * fade:
        raise ValueError('a piece is too short')
    tail_from = start + len(play) - fade
    out = array('f', lead[:start])
    if fade == 0:
        out.extend(play)
        out.extend(tail)
        return out
    head = [lead[start + i] * (1.0 - i / fade) + play[i] * (i / fade) for i in range(fade)]
    out.extend(array('f', head))
    out.extend(play[fade:len(play) - fade])
    n = len(play)
    end = [play[n - fade + i] * ((fade - i) / fade) + tail[i] * (i / fade) for i in range(fade)]
    out.extend(array('f', end))
    out.extend(tail[fade:])
    assert len(out) == tail_from + len(tail)
    return out


def le_bytes(samples):
    return samples.tobytes() if sys.byteorder == 'little' else _swapped(samples)


def wav_bytes(samples):
    """A mono 32-bit float WAV file at RATE."""
    data = le_bytes(samples)
    fmt = struct.pack('<HHIIHHH', 3, 1, RATE, RATE * 4, 4, 32, 0)
    fact = struct.pack('<I', len(samples))
    body = (b'WAVE' + b'fmt ' + struct.pack('<I', len(fmt)) + fmt
            + b'fact' + struct.pack('<I', len(fact)) + fact
            + b'data' + struct.pack('<I', len(data)) + data)
    return b'RIFF' + struct.pack('<I', len(body)) + body


def _swapped(samples):
    copy = array('f', samples)
    copy.byteswap()
    return copy.tobytes()


def decode(path):
    """The whole excerpt, mono, at -3% (decoded from its first sample, as
    indexing decodes it)."""
    result = subprocess.run(
        ['ffmpeg', '-nostdin', '-v', 'error', '-i', str(path), '-map', '0:a:0', '-ac', '1',
         '-af', CHAIN, '-f', 'f32le', 'pipe:1'], capture_output=True, check=True)
    samples = array('f')
    samples.frombytes(result.stdout[:len(result.stdout) // 4 * 4])
    if sys.byteorder != 'little':
        samples.byteswap()
    return samples


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def excerpts(sets):
    """Every excerpt of the open sets ({asset: path}) and the assets a mix
    with audio plays."""
    files, played = {}, set()
    numbers = set()
    for folder in sets:
        number = ut.set_number(folder)
        if number not in OPEN_SETS:
            sys.exit(f'set {number} is not one of the open sets {OPEN_SETS}')
        numbers.add(number)
        for ref in sorted((folder / 'refsongs').glob('*.mp3')):
            files[f'set{number}/{ref.name}'] = ref
        for labels in sorted((folder / 'mixes').glob('*.labels.txt')):
            name = labels.name[: -len('.labels.txt')]
            if not labels.with_name(name + '.mp3').is_file():
                continue
            for track in ut.read_labels(labels).values():
                played.add(f'set{number}/{track["start"][2]}')
    if numbers != set(OPEN_SETS):
        sys.exit(f'give the three open sets {OPEN_SETS}, each once')
    missing = played - set(files)
    if missing:
        sys.exit(f'mixes play files the refsongs lack: {sorted(missing)[:3]}')
    return files, played


def query_name(index, length, join):
    return f't{index:03d}-{length}s-{join}'


def render_query(job):
    (name, lead, play, tail, start, fade, out) = job
    samples = assemble(lead, play, tail, start, fade)
    data = wav_bytes(samples)
    with open(out, 'wb') as f:
        f.write(data)
    return name, len(samples), sha256(data)


def cmd_generate(args):
    out = Path(args.out)
    if out.exists() and any(out.iterdir()):
        sys.exit(f'{out} is not empty')
    (out / 'queries').mkdir(parents=True)
    files, played = excerpts(args.sets)
    targets = sorted(played)
    surroundings = sorted(set(files) - played)
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.jobs) as pool:
        decoded = dict(zip(sorted(files), pool.map(lambda a: decode(files[a]), sorted(files))))
    slowed = {a: len(s) for a, s in decoded.items()}
    draws = draw(targets, surroundings, slowed, args.seed)
    folds = folds_of(targets, args.seed)
    fade = seconds_to_samples(FADE_SECONDS)
    queries, jobs = [], []
    for index, t in enumerate(targets):
        d = draws[t]
        start = seconds_to_samples(play_start(d['phase_drawn']))
        sur = decoded[d['surroundings']]
        for length in LENGTHS:
            n = seconds_to_samples(length)
            play = decoded[t][d['play_from']:d['play_from'] + n]
            for join in JOINS:
                f = fade if join == 'fade' else 0
                lead = sur[d['lead_from']:d['lead_from'] + start + f]
                tail = sur[d['tail_from']:d['tail_from'] + seconds_to_samples(TAIL_SECONDS) + f]
                name = query_name(index, length, join)
                queries.append({
                    'name': name, 'target': t, 'target_index': index, 'fold': folds[t],
                    'length_seconds': length, 'join': join,
                    'start_sample': start, 'start_seconds': start / RATE,
                    'end_seconds': (start + n) / RATE,
                    'phase_seconds': math.fmod(start / RATE, GRID_SECONDS),
                    'fade_seconds': f / RATE,
                    'lead_end_sample': start + f, 'tail_start_sample': start + n - f,
                    'reference_start_seconds': d['play_from'] * SPEED / RATE,
                    'surroundings': d['surroundings'],
                    'surroundings_lead_from_seconds': d['lead_from'] * SPEED / RATE,
                    'surroundings_tail_from_seconds': d['tail_from'] * SPEED / RATE,
                })
                jobs.append((name, lead, play, tail, start, f, out / 'queries' / f'{name}.wav'))
    with concurrent.futures.ProcessPoolExecutor(max_workers=args.jobs) as pool:
        rendered = {name: (n, digest) for name, n, digest in pool.map(render_query, jobs)}
    for q in queries:
        q['samples'], q['sha256'] = rendered[q['name']]
        q['seconds'] = q['samples'] / RATE
    excerpt_rows = {a: {'role': 'target' if a in played else 'surroundings',
                        'mp3_sha256': sha256(files[a].read_bytes()),
                        'decoded_sha256': sha256(le_bytes(decoded[a])),
                        'decoded_samples': slowed[a]} for a in sorted(files)}
    design = {'seed': args.seed, 'rate': RATE, 'speed': SPEED, 'chain': CHAIN,
              'lengths': list(LENGTHS), 'joins': list(JOINS), 'fade_seconds': FADE_SECONDS,
              'folds': FOLDS, 'targets': targets, 'surroundings': surroundings,
              'draws': draws, 'fold_of': folds, 'excerpts': excerpt_rows, 'queries': queries}
    with open(out / 'plays.json', 'w') as f:
        json.dump(design, f, indent=1, sort_keys=True)
        f.write('\n')
    with open(out / 'digests.txt', 'w') as f:
        for q in sorted(queries, key=lambda q: q['name']):
            f.write(f'{q["sha256"]}  queries/{q["name"]}.wav\n')
        for a, row in excerpt_rows.items():
            f.write(f'{row["decoded_sha256"]}  decoded/{a}\n')
    write_truths(out, queries)
    print(f'{len(targets)} targets, {len(surroundings)} surroundings, {len(queries)} queries in {out}')


def truth_play(q):
    return {'asset': q['target'], 'held_out': False,
            'source_start_seconds': q['reference_start_seconds'], 'speed': SPEED,
            'start_seconds': q['start_seconds'], 'end_seconds': q['end_seconds'],
            'fade_in_seconds': q['fade_seconds'], 'fade_out_seconds': q['fade_seconds'],
            'bass_cut_until': None, 'bass_cut_from': None, 'key_locked': False}


def write_truths(out, queries):
    def mix(q, plays):
        return {'audio': str((out / 'queries' / f'{q["name"]}.wav').resolve()),
                'mix': {'name': q['name'], 'seconds': q['seconds'], 'plays': plays}}
    with open(out / 'truth-present.json', 'w') as f:
        json.dump({'mixes': [mix(q, [truth_play(q)]) for q in queries]}, f, indent=1)
    for k in range(FOLDS):
        with open(out / f'truth-fold-{k}.json', 'w') as f:
            json.dump({'mixes': [mix(q, []) for q in queries if q['fold'] == k]}, f, indent=1)


def library_members(design):
    return [('present', design['targets'])] + [
        (f'fold-{k}', [t for t in design['targets'] if design['fold_of'][t] != k])
        for k in range(design['folds'])]


def listed(root):
    """Every file under `root`, relative to it, with `/` separators."""
    out = set()
    for folder, _, names in os.walk(root):
        for name in names:
            out.add(os.path.relpath(os.path.join(folder, name), root).replace(os.sep, '/'))
    return out


def cmd_libraries(args):
    with open(args.plays) as f:
        design = json.load(f)
    files, played = excerpts(args.sets)
    if sorted(played) != design['targets']:
        sys.exit('these sets give other targets than the design')
    for a in design['targets']:
        if sha256(files[a].read_bytes()) != design['excerpts'][a]['mp3_sha256']:
            sys.exit(f'{a}: not the file the design was made from')
    out = Path(args.out)
    if not args.check:
        if out.exists() and any(out.iterdir()):
            sys.exit(f'{out} is not empty: the libraries are made in a new folder')
        for name, members in library_members(design):
            for a in members:
                target = out / name / 'library' / a
                target.parent.mkdir(parents=True, exist_ok=True)
                os.link(files[a], target)
    for name, members in library_members(design):
        root = out / name / 'library'
        if listed(root) != set(members):
            sys.exit(f'{root}: holds other files than its {len(members)} members')
        for a in members:
            if not os.path.samefile(files[a], root / a):
                sys.exit(f'{root / a}: not the dataset\'s file')
        print(f'{name}: exactly its {len(members)} files')


def read_digests(path):
    out = {}
    with open(path) as f:
        for line in f:
            digest, name = line.rstrip('\n').split('  ', 1)
            out[name] = digest
    return out


def cmd_compare(args):
    a, b = read_digests(args.a), read_digests(args.b)
    differ = sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k))
    print(f'{len(a)} and {len(b)} digests, {len(differ)} differ')
    for k in differ[:20]:
        print(f'  {k}: {a.get(k)} {b.get(k)}')
    if differ:
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest='command', required=True)
    g = sub.add_parser('generate')
    g.add_argument('--set', dest='sets', action='append', required=True, type=Path)
    g.add_argument('--seed', type=int, required=True)
    g.add_argument('--out', required=True)
    g.add_argument('--jobs', type=int, default=1)
    g.set_defaults(func=cmd_generate)
    lib = sub.add_parser('libraries')
    lib.add_argument('--set', dest='sets', action='append', required=True, type=Path)
    lib.add_argument('--plays', required=True)
    lib.add_argument('--out', required=True)
    lib.add_argument('--check', action='store_true',
                     help='only check that each library holds exactly its members')
    lib.set_defaults(func=cmd_libraries)
    c = sub.add_parser('compare')
    c.add_argument('a')
    c.add_argument('b')
    c.set_defaults(func=cmd_compare)
    args = parser.parse_args()
    args.func(args)


if __name__ == '__main__':
    main()
