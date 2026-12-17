#!/usr/bin/env python3
"""Session 125, step 6: plays of generated mixes cut once, and whether the
ladder still finds them (brief 125).

- `cut`: for each indexed play of each mix `gunfinger-eval mixes`
  rendered (its `.mp3` and `.truth.json`), writes three extracts of the
  mix as WAV, each from a multiple of 10 s at least 30 s before the play
  to 30 s after it, so that the play keeps its context and its phase on
  the ladder's grid of 10 s windows: `intact`, `skip` (a needle skip of
  2 s, forward or back at random) and `cue` (a cue jump of 4-64 beats at
  174 BPM, forward or back at random, no longer than the play's stretch
  holds). One break per extract, so that no other break moves the play's
  windows (review 1). The break lies in the longest stretch of the play
  where no other play sounds, at least 0.5 s inside it; its place is
  uniform over the places the jump fits. A jump forward drops the audio
  from the place to the place plus the jump; a jump back plays the
  jump's length before the place again. `cuts.json` holds every play's
  break and its span in each extract.
- `score`: reads `gunfinger-eval second-records` reports of the extracts
  (the ladder's default search on the corpus's index) and counts, per
  play, whether a confident play of its cluster (the corpus clusters)
  overlaps its span in each extract; a play is lost by a break when the
  intact extract finds it and the cut one does not; by the play's length
  and by the shorter side of the break (as rendered).

Times are seconds of mix time.
"""

import argparse
import json
import math
import os
import random
import subprocess
import sys
import wave
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import query_ledger as ql  # noqa: E402

BEAT = 60.0 / 174.0
MARGIN = 0.5
SKIP = 2.0
BEATS = (4, 64)
RATE = 16000
KINDS = ('skip', 'cue')
# Context either side of a play, and the ladder's window, in seconds.
CONTEXT = 30.0
WINDOW = 10.0
# Lengths of plays for the tables, in seconds.
LENGTHS = [(0, 30), (30, 45), (45, 60), (60, 120), (120, 200), (200, 280), (280, 400)]


def solo_stretch(plays, i):
    """The longest stretch of play i where no other play sounds."""
    p = plays[i]
    pieces = [(p['start_seconds'], p['end_seconds'])]
    for j, o in enumerate(plays):
        if j == i:
            continue
        cut = []
        for a, b in pieces:
            x, y = o['start_seconds'], o['end_seconds']
            if y <= a or x >= b:
                cut.append((a, b))
                continue
            if x > a:
                cut.append((a, x))
            if y < b:
                cut.append((y, b))
        pieces = cut
    return max(pieces, key=lambda s: s[1] - s[0], default=None)


def draw_break(kind, stretch, rng):
    """(place, jump) with jump > 0 forward and < 0 back, or None when the
    stretch cannot hold the jump."""
    a, b = stretch[0] + MARGIN, stretch[1] - MARGIN
    room = b - a
    forward = rng.random() < 0.5
    if kind == 'skip':
        length = SKIP
    else:
        # Every whole number of beats shorter than the room.
        most = min(BEATS[1], math.ceil(room / BEAT) - 1)
        if most < BEATS[0]:
            return None
        length = rng.randint(BEATS[0], most) * BEAT
    if room <= length:
        return None
    if forward:
        return rng.uniform(a, b - length), length
    return rng.uniform(a + length, b), -length


def pieces_of(brk, lo, hi):
    """The source stretches an extract from lo to hi plays, with one
    break or none."""
    if brk is None:
        return [(lo, hi)]
    place, jump = brk
    if jump > 0:
        return [(lo, place), (place + jump, hi)]
    return [(lo, place), (place + jump, place), (place, hi)]


def decode(path):
    return subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 's16le', '-ac', '1', '-ar', str(RATE), '-'],
                          check=True, capture_output=True).stdout


def write_wav(path, raw, pieces):
    tmp = path + '.part'
    with wave.open(tmp, 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        for a, b in pieces:
            w.writeframes(raw[2 * round(a * RATE):2 * round(b * RATE)])
    os.replace(tmp, path)


def cmd_cut(args):
    rng = random.Random(args.seed)
    out = {'seed': args.seed, 'context seconds': CONTEXT, 'plays': []}
    os.makedirs(args.out, exist_ok=True)
    for mixes_dir in args.mixes:
        names = sorted(f[:-len('.truth.json')] for f in os.listdir(mixes_dir) if f.endswith('.truth.json'))
        for name in names:
            truth = ql.read_json(os.path.join(mixes_dir, name + '.truth.json'))
            plays = truth['plays']
            label = f'{os.path.basename(mixes_dir.rstrip("/"))}-{name}'
            raw = decode(os.path.join(mixes_dir, name + '.mp3'))
            seconds = len(raw) / 2 / RATE
            for i, p in enumerate(plays):
                if p['held_out']:
                    continue
                start, end = p['start_seconds'], p['end_seconds']
                lo = math.floor(max(0.0, start - CONTEXT) / WINDOW) * WINDOW
                hi = min(seconds, end + CONTEXT)
                stretch = solo_stretch(plays, i)
                row = {'mix': label, 'play': i, 'asset': p['asset'], 'seconds': end - start,
                       'extract': [lo, hi], 'stretch': stretch, 'renditions': {}}
                for kind in ('intact',) + KINDS:
                    brk = None
                    if kind != 'intact':
                        brk = draw_break(kind, stretch, rng) if stretch else None
                        if brk is None:
                            row['renditions'][kind] = None
                            continue
                    path = os.path.join(args.out, f'{label}-play-{i:02d}-{kind}.wav')
                    write_wav(path, raw, pieces_of(brk, lo, hi))
                    shift = -brk[1] if brk else 0.0
                    row['renditions'][kind] = {'file': os.path.basename(path), 'break': brk,
                                               'span': [start - lo, end - lo + shift]}
                out['plays'].append(row)
            print(label, sum(1 for p in plays if not p['held_out']), 'indexed plays', flush=True)
    with open(os.path.join(args.out, 'cuts.json'), 'w') as f:
        json.dump(out, f, indent=1)


def length_bin(seconds):
    for a, b in LENGTHS:
        if a <= seconds < b:
            return f'{a}-{b} s'
    return f'{LENGTHS[-1][1]}+ s'


def cmd_score(args):
    cuts = ql.read_json(args.cuts)
    of, _ = ql.load_clusters([os.path.join(ql.ROOT, ql.CORPUS_CLUSTERS)])
    found_in = {}
    for path in args.reports:
        for q in ql.read_json(path)['queries']:
            if q['file'] in found_in:
                sys.exit(f'{q["file"]} is in two reports')
            found_in[q['file']] = [p for p in q['plays'] if p['confidence'] == 'confident']
    table = defaultdict(Counter)
    sides = defaultdict(Counter)
    lost = []
    for row in cuts['plays']:
        c = ql.cluster_of(of, row['asset'])

        def found(kind):
            r = row['renditions'][kind]
            if r['file'] not in found_in:
                sys.exit(f'no report holds {r["file"]}')
            a, b = r['span']
            return any(ql.cluster_of(of, fp['file']) == c and fp['start_seconds'] < b and a < fp['end_seconds']
                       for fp in found_in[r['file']])
        before = found('intact')
        for kind in KINDS:
            t = table[(kind, length_bin(row['seconds']))]
            t['plays'] += 1
            r = row['renditions'][kind]
            if r is None:
                t['not cut (no room)'] += 1
                continue
            after = found(kind)
            t['cut'] += 1
            t['found intact'] += before
            t['found cut'] += after
            t['lost'] += before and not after
            t['found only cut'] += after and not before
            place, jump = r['break']
            a = row['renditions']['intact']['span'][0] + row['extract'][0]
            b = a + row['seconds']
            first, second = place - a, b - place - jump
            shorter = min(first, second)
            if before:
                k = (kind, length_bin(row['seconds']),
                     'shorter side under 30 s' if shorter < 30 else 'shorter side 30 s or more')
                sides[k]['cut and found intact'] += 1
                sides[k]['lost'] += not after
            if before and not after:
                lost.append({'mix': row['mix'], 'play': row['play'], 'kind': kind, 'asset': row['asset'],
                             'seconds': round(row['seconds'], 1), 'place': round(place - a, 1),
                             'jump': round(jump, 2), 'sides': [round(first, 1), round(second, 1)]})
    out = {
        'table': {' | '.join(k): dict(v) for k, v in sorted(table.items())},
        'by the shorter side as rendered': {' | '.join(k): dict(v) for k, v in sorted(sides.items())},
        'lost': lost,
        'plays': len(cuts['plays']),
    }
    with open(args.out, 'w') as f:
        json.dump(out, f, indent=1)
        f.write('\n')
    for k, v in out['table'].items():
        print(k, v)
    for k, v in out['by the shorter side as rendered'].items():
        print(k, v)
    for x in lost:
        print(x)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    sub = parser.add_subparsers(dest='command', required=True)
    p = sub.add_parser('cut')
    p.add_argument('--seed', type=int, required=True)
    p.add_argument('--out', required=True)
    p.add_argument('mixes', nargs='+', help='directories of rendered mixes')
    p = sub.add_parser('score')
    p.add_argument('cuts')
    p.add_argument('out')
    p.add_argument('reports', nargs='+')
    args = parser.parse_args(argv)
    {'cut': cmd_cut, 'score': cmd_score}[args.command](args)


if __name__ == '__main__':
    main()
