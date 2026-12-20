#!/usr/bin/env python3
"""Session 147: figure 2's data, the window grid over a short play
(docs/brief-147.md).

Reads the evidence `gunfinger-eval figure-data grid` writes (session 137's
`--ladder-evidence` format: each query searched by the ladder on the first
grid and on the second, with the timed hits of every candidate of 40 hits
or more) and replays session 137's rules on it with `window_rules.py`'s
own functions (`Candidate`, `file_strengths`, `check_record`): nothing is
counted here that `window_rules.py` does not count. Every record is
checked first: each saved candidate replayed on its own grid must give its
search's hits, windows and span.

The population curve underneath is session 137's seen panel (0791;
`work/s137/seen-score.json`, its `figure` rows): plays found by length,
edge and the play's onset within the window. Today's rule is replayed at
all ten integer grid starts there, so each onset second holds about 150
plays per length and edge; the other rules are read at each play's own
onset only (about 15 plays per onset second). Cells with fewer than
`MIN_PLAYS` plays are left out.

    figure_grid.py EVIDENCE PLAYS.json SEEN_SCORE OUT_DIR

OUT_DIR gets `index.json` (settings, rules, population, the plays' files)
and one file per play.
"""

import argparse
import csv
import json
import os
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import window_rules as wr  # noqa: E402

# (name in the figure, window_rules rule, threshold): today's rule, the
# second grid, the two-window rule at today's threshold and at the
# threshold 0790 matched it at, and 0790's chosen alternative.
RULES = [('L@240', 'L', 240), ('L+S@240', 'L+S', 240), ('W2@240', 'W2', 240),
         ('W2@187', 'W2', 187), ('V3@200', 'V3', 200)]
POPULATION = [('L@240', 'L@*', 'today\'s rule, replayed at every grid start'),
              ('L+S@240', 'L+S@240', 'the second grid'),
              ('W2@187', 'W2@187', 'two windows, matched threshold'),
              ('V3@200', 'V3@200', 'windows every 5 s, matched threshold')]
MIN_PLAYS = 10
LABEL = re.compile(r'^(?P<name>\S+) start=(?P<start>[\d.]+) phase=(?P<phase>[\d.]+)$')


def summary(d):
    if d is None:
        return None
    return {'hits': d['hits'], 'windows': d['windows'], 'confident': d['confident'],
            'speed': round(d['speed'], 4)}


def strongest(detections, asset):
    found = [d for d in detections if d['asset'] == asset]
    return max(found, key=lambda d: d['hits']) if found else None


def counted(c, start):
    return [{'window': w, 'hits': len(idx), 'hits_index': sorted(idx)} for w, idx in c.at(start)]


def evidence_of(record, asset, key, start):
    """The strongest candidate of `asset` with saved hits in one grid's
    search (`key`, whose windows start at `start` s): its hits and its
    counted windows on that grid."""
    found = [d for d in record[key] if d['asset'] == asset and d.get('measured')]
    if not found:
        return None
    d = max(found, key=lambda d: d['hits'])
    c = wr.Candidate(d, record)
    fps = record['frames_per_second']
    if key == 'second':
        # Counts only: the hit lists of both searches would double the file.
        return {'counted': [{'window': w['window'], 'hits': w['hits']} for w in counted(c, start)]}
    out = {'hit_seconds': [round(q / fps, 2) for q in c.frames],
           'hit_deviations': [round(x, 1) for x in c.devs],
           'counted': counted(c, start)}
    if key == 'first':
        # The first grid's evidence replayed with windows 5 s earlier: the
        # second grid's decision with the evidence held fixed (`L2r`), not
        # the second grid's own search.
        out['counted_replayed_at_5'] = counted(c, 5)
    return out


def file_view(record, asset):
    return {'first': summary(strongest(record['first'], asset)),
            'second': summary(strongest(record['second'], asset)),
            'first_evidence': evidence_of(record, asset, 'first', 0),
            'second_evidence': evidence_of(record, asset, 'second', 5)}


def named(strengths):
    return {name: sorted(a for a, s in strengths.items() if s[rule] >= h) for name, rule, h in RULES}


def population(seen):
    rows = seen['figure']
    out = []
    for name, key, label in POPULATION:
        cells = {}
        for r in rows:
            rule = r['rule']
            if key == 'L@*':
                if not re.fullmatch(r'L@\d', rule):
                    continue
            elif rule != key:
                continue
            k = (r['seconds'], r['edge'], r['onset_in_window'])
            cell = cells.setdefault(k, [0, 0])
            cell[0] += r['plays']
            cell[1] += r['found']
        for seconds in sorted({k[0] for k in cells}):
            for edge in ('cut', 'fade'):
                points = []
                for onset in range(10):
                    plays, found = cells.get((seconds, edge, onset), (0, 0))
                    if plays >= MIN_PLAYS:
                        points.append({'onset_second': onset, 'plays': plays, 'found': found,
                                       'share': round(100.0 * found / plays, 1)})
                out.append({'rule': name, 'label': label, 'seconds': seconds, 'edge': edge, 'points': points})
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    p.add_argument('evidence')
    p.add_argument('plays')
    p.add_argument('seen')
    p.add_argument('out')
    args = p.parse_args(argv)
    config = {c['name']: c for c in json.load(open(args.plays))}
    manifest = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..',
                            'docs/experiments/data/0820-public-mixes-manifest.tsv')
    with open(manifest) as f:
        rows = {r['file']: r for r in csv.DictReader(f, delimiter='\t')}

    def credits(c):
        files = [c['play'], c.get('related'), c['before'], c['after']]
        return {path: {k: rows[path][k] for k in ('page_licence', 'table_licence', 'table_licence_url',
                                                  'attribution', 'page_url')}
                for path in files if path}
    records = [json.loads(line) for line in open(args.evidence)]
    plays = {}
    checked = differing = 0
    for record in records:
        n, bad = wr.check_record(record)
        checked += n
        differing += bad
        m = LABEL.match(record['label'])
        name, start, phase = m['name'], float(m['start']), float(m['phase'])
        c = config[name]
        true_asset = c['play']
        entry = plays.setdefault((name, start), {
            'name': name if len(c['starts']) == 1 else f'{name} start={start:g}', 'true_asset': true_asset, 'related_asset': c.get('related'),
            'play_start_seconds': start, 'play_seconds': c['seconds'], 'speed': c['speed'],
            'before': c['before'], 'after': c['after'], 'credits': credits(c), 'phases': []})
        strengths, _ = wr.file_strengths(record)
        lead = 5.0 + phase
        entry['phases'].append({
            'phase': phase,
            'play_from_seconds': lead,
            'play_to_seconds': lead + c['seconds'],
            'onset_in_first_window': round(lead % 10.0, 3),
            'true_file': file_view(record, true_asset),
            'related_file': file_view(record, c['related']) if c.get('related') else None,
            'named': named(strengths),
            'strengths': {a: {name: s[rule] for name, rule, _ in RULES} for a, s in strengths.items()
                          if any(s[rule] for _, rule, _ in RULES)},
        })
    for entry in plays.values():
        entry['phases'].sort(key=lambda x: x['phase'])
    if differing:
        sys.exit(f'{differing} of {checked} saved candidates do not replay to their search')
    seen = json.load(open(args.seen))
    first = records[0]
    out = {
        'figure': 2,
        'made_by': 'scripts/analysis/figure_grid.py (session 147) on `gunfinger-eval figure-data grid` evidence, '
                   'rules replayed by scripts/analysis/window_rules.py (session 137)',
        'note': ('Generated plays between passages of tracks that are not indexed, hard cuts, searched by the '
                 'ladder against an index of the 21 files of "Toucan Music presents 2010" (public, development). '
                 'A generated play is not a play in a real mix.'),
        'frames_per_second': first['frames_per_second'],
        'window_seconds': first['window_frames'] / first['frames_per_second'],
        'reach_frames': first['reach_frames'],
        'query_seconds': 5.0 + 10.0 + 20.0 + 5.0,
        'replay_check': {'candidates': checked, 'differing': differing},
        'rules': [{'name': name, 'rule': rule, 'threshold': h} for name, rule, h in RULES],
        'rules_shown': [name for name, _, _ in RULES],
        'plays': list(plays.values()),
        'population': {'source': 'work/s137/seen-score.json (experiment 0791; 0712\'s panel rendered again, '
                                 'seen; 900 plays of 15, 20 and 25 s on 150 recordings)',
                       'panel_sha256': seen.get('panel_sha256'), 'min_plays': MIN_PLAYS,
                       'series': population(seen)},
    }
    os.makedirs(args.out, exist_ok=True)
    files = []
    for k, entry in enumerate(out.pop('plays')):
        name = re.sub(r'[^a-z0-9.-]+', '-', entry['name'].lower()) + '.json'
        files.append({'name': entry['name'], 'file': name})
        with open(os.path.join(args.out, name), 'w') as f:
            json.dump(entry, f, separators=(',', ':'))
    out['plays'] = files
    with open(os.path.join(args.out, 'index.json'), 'w') as f:
        json.dump(out, f, separators=(',', ':'))
    for name in ['index.json'] + [x['file'] for x in files]:
        print(name, os.path.getsize(os.path.join(args.out, name)), 'bytes')
    print(checked, 'candidates replayed,', differing, 'differ')
    for entry in sorted(plays.values(), key=lambda e: e['name']):
        row = []
        for g in entry['phases']:
            n = g['named']
            row.append(''.join('T' if entry['true_asset'] in n[r] else
                               ('w' if n[r] else '.') for r, _, _ in RULES))
        print(entry['name'], ' '.join(row))


if __name__ == '__main__':
    main()
