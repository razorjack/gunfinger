#!/usr/bin/env python3
"""Repeat the 702 generated UnmixDB plays and both paired replays."""

import argparse
from dataclasses import dataclass
import hashlib
import http.client
import json
import os
from pathlib import Path
import platform
import shutil
import stat
import subprocess
import sys
import urllib.request
import zipfile

TOOLS = Path(__file__).resolve().parent
# The documented command runs with -I, which omits the script directory.
sys.path.insert(0, str(TOOLS))
from space import require_space

ROOT = TOOLS.parents[1]
ARCHIVES = {
    '044': (889938864, 'a07a5a381ae4bc705c9d04a8583440332368ef9824b5cc9ac1dcb87cd725cf0f'),
    '222': (85106114, 'd82183a9b5c8cc0894a662f5132f2666335086f01362bde90937b5ecff13802c'),
    '281': (1113151140, '735109f45e9eab578af569d34c0d651197507c7e5af519f32517c815e83b808b'),
}
DESIGN = '32a59ce829a076e3c7ae03c8574cf251c06ca11a9a099b86947104d0a9eae4fb'
DIGESTS = 'e5d415694c7b49e39e8c3c21fb4a9f1c68796fd41dc8352e29990231a08b1d3b'
FOLDS = [f'fold-{i}' for i in range(5)]
DECODER = 'Check the local digest list and try the reference FFmpeg 9.0.3 on x86-64 Linux'


def check(label, observed, expected):
    if observed != expected:
        raise ValueError(f'{label}: got {observed}, expected {expected}')


def digest(stream):
    h = hashlib.sha256()
    while chunk := stream.read(1024 * 1024):
        h.update(chunk)
    return h.hexdigest()


def extract(stream, out, folder):
    with zipfile.ZipFile(stream) as archive:
        for member in archive.infolist():
            # Set 222 stores UTF-8 bytes without the ZIP UTF-8 flag. Undo
            # zipfile's CP437 fallback before validating the destination.
            name = member.filename
            if not member.flag_bits & 0x800:
                name = name.encode('cp437').decode('utf-8')
            path = Path(name)
            if path.parts[:1] == ('__MACOSX',) or path.name == '.DS_Store':
                continue
            if (path.parts[:1] != (folder,) or '..' in path.parts or '\\' in member.filename
                    or stat.S_IFMT(member.external_attr >> 16) not in (0, stat.S_IFREG, stat.S_IFDIR)):
                raise ValueError(f'unsafe archive member: {member.filename!r}')
            if not member.is_dir():
                target = out / path
                target.parent.mkdir(parents=True, exist_ok=True)
                with archive.open(member) as source, target.open('xb') as dest:
                    shutil.copyfileobj(source, dest)


def prepare(out, local):
    sets = []
    for number, (size, sha) in ARCHIVES.items():
        folder = f'mixotic-set{number}-excerpts'
        name = folder + '.zip'
        path = (local or out) / name
        if local is None:
            print(f'Downloading {name}', flush=True)
            url = f'https://zenodo.org/records/1422385/files/{name}?download=1'
            with urllib.request.urlopen(url, timeout=120) as source, path.open('xb') as dest:
                remaining = size
                while chunk := source.read(min(1024 * 1024, remaining + 1)):
                    remaining -= len(chunk)
                    if remaining < 0:
                        raise ValueError(f'{name} exceeds {size} bytes from Zenodo record 1422385')
                    dest.write(chunk)
        print(f'Checking and extracting {name}', flush=True)
        with path.open('rb') as stream:
            label = f'{name} (download a fresh copy from Zenodo record 1422385)'
            check(label + ' bytes', os.fstat(stream.fileno()).st_size, size)
            check(label + ' SHA-256', digest(stream), sha)
            extract(stream, out, folder)
        sets.extend(['--set', folder])
    return sets


def versions():
    def first(*cmd):
        return subprocess.check_output(cmd, cwd=ROOT, text=True).splitlines()[0]

    search = (ROOT / 'crates/gunfinger-core/src/search.rs').read_text()
    if f'"{CURRENT} ' not in search:
        raise ValueError(f'This recipe requires the {CURRENT} matcher in search.rs')
    return dict(revision=first('git', 'rev-parse', 'HEAD'), matching=CURRENT, python=platform.python_version(),
                host=first('rustc', '--print', 'host-tuple'), system=platform.system(), machine=platform.machine(),
                cargo=first('cargo', '--version'), rustc=first('rustc', '--version'),
                ffmpeg=first('ffmpeg', '-version'), ffprobe=first('ffprobe', '-version'))


def verify_generated(directory):
    for file, sha in [('digests.txt', DIGESTS), ('plays.json', DESIGN)]:
        with (directory / file).open('rb') as source:
            check(f'{file} SHA-256. {DECODER}', digest(source), sha)
    print('843 audio digests and design match.', flush=True)


def run_recipe(out, sets, jobs, log, host):
    env = {k: v for k, v in os.environ.items() if not k.startswith('GUNFINGER_')}

    def run(stage, *cmd, cwd=out, stdout=log):
        print(stage, flush=True)
        print(stage, *cmd, file=log, flush=True)
        result = subprocess.run(cmd, cwd=cwd, env=env, stdout=stdout, stderr=log,
                                stdin=subprocess.DEVNULL)
        if result.returncode:
            raise ValueError(f'{stage} exited {result.returncode}. See {log.name}.')

    target = out / 'target'
    run('Build', 'cargo', 'build', '--locked', '--release', '--workspace',
        '--target', host, '--target-dir', target, '--jobs', jobs, cwd=ROOT)
    binaries = target / host / 'release'
    python = [sys.executable, '-IB']
    plays = [*python, TOOLS / 'unmixdb_window_plays.py']
    design = 'Q/plays.json'
    run('Generate', *plays, 'generate', *sets, '--seed', '2410', '--out', 'Q', '--jobs', jobs)
    verify_generated(out / 'Q')
    run('Libraries', *plays, 'libraries', *sets, '--plays', design, '--out', 'L')
    for name in ('empty.toml', 'verdicts.txt', 'titles.txt'):
        (out / 'L' / name).touch(exist_ok=False)
    for arm in ['present', *FOLDS]:
        library = Path('L') / arm
        store = library / 'ladder'
        run(f'Index {arm}', binaries / 'gunfinger', '--config', 'L/empty.toml', '--jobs', jobs,
            'index', library / 'library', '--peaks-dir', store)
        check(f'{arm} indexed files', len(list((out / store).glob('*.peaks'))),
              len(list((out / library / 'library').rglob('*.mp3'))))
    for arm in ['present', *FOLDS]:
        work = Path('R') / arm
        reports = out / work / 'reports'
        reports.mkdir(parents=True)
        (reports / 'duplicate-clusters.json').write_text(json.dumps(
            dict(criterion='every file its own cluster', duplicates=[], pairs=[])))
        run(f'Search {arm}', binaries / 'gunfinger-eval', '--jobs', jobs,
            '--corpus', f'L/{arm}', '--peaks-dir', f'L/{arm}/ladder',
            '--verdicts', 'L/verdicts.txt', '--same-titles', 'L/titles.txt', '--work', work,
            '--ladder-evidence', work / 'evidence.jsonl', 'external-mixes',
            '--truth', f'Q/truth-{arm}.json')
    run('Score', *python, TOOLS / 'unmixdb_window_score.py', 'score.json', '--plays', design,
        '--present', 'R/present/evidence.jsonl', '--present-report',
        'R/present/reports/external-mixes-truth-present.json', '--held-out',
        *(f'R/{fold}/evidence.jsonl' for fold in FOLDS))
    with (out / 'rescues.json').open('x') as dest:
        run('Pair rescues', *python, TOOLS / 'public_rescues.py', 'Q', 'R', stdout=dest)
    with (out / 'aggregate.json').open('x') as dest:
        run('Replay fixed hits', *python, TOOLS / 'fixed_hit_replay.py', '.', 'rescues.json',
            stdout=dest)


# Recipe cells in duration order, cut then fade. The kit gives four more totals.
CELLS = {
    'L@240': [53, 20, 103, 67, 114, 106],
    'L+S@240': [90, 36, 107, 103, 114, 109],
    'L2r@240': [91, 37, 108, 104, 114, 109],
    'V3@200': [106, 97, 109, 107, 115, 113],
    'W2@187': [106, 99, 109, 107, 116, 113],
    'Z20@114': [112, 107, 112, 112, 116, 113],
}
TOTALS = {'L@240': 463, 'L+S@240': 559, 'L2r@240': 563, 'V3@200': 647, 'W2@187': 650,
          'Z20@114': 672, 'L@187': 474, 'L2r@198': 575, 'A15@187': 444, 'S15@187': 551}


@dataclass(frozen=True)
class Reference:
    cells: dict
    totals: dict
    misses: dict
    targets: list
    strict: int
    strict_interval: list
    score: str


# Preserve the original table constants for the historical kit and study tables.
ORIGINAL = 'lines-chains-v2'
CURRENT = 'lines-chains-v3'
REFERENCES = {
    ORIGINAL: Reference(
        CELLS, TOTALS, dict(both=94, second_only=2, shifted_only=6, neither=137),
        [63, 2, 4, 78], 48, [39.6, 60.2],
        '4ea469580ee6fa51c1bb62ea9c04dd59eac5f4e2fc74004cf90ba4fd74d52c56'),
    CURRENT: Reference(
        {**CELLS, 'L2r@240': [91, 36, 108, 104, 114, 109]},
        {**TOTALS, 'L2r@240': 562, 'L2r@198': 574},
        dict(both=94, second_only=2, shifted_only=5, neither=138),
        [63, 2, 3, 79], 49, [40.5, 61.3],
        'a3b3c93c2ae12ee91445d0be1556d8dd5b3f0010788b1ab83e0eb684bce9bce0'),
}


def matching(root):
    # Runs before 1350 recorded the Git revision alone.
    info = json.loads((root / 'versions.json').read_text())
    version = info.get('matching', ORIGINAL)
    if version not in REFERENCES:
        raise ValueError(f'No window study reference for {version}')
    return version


def percent(values):
    return [round(100 * v, 1) for v in values]


def compare(score, paired, fixed, version):
    expected_run = REFERENCES[version]
    checks = {}

    def record(label, observed, expected):
        check(label, observed, expected)
        checks[label] = dict(observed=observed, expected=expected)

    record('targets', score['recordings'], 117)
    record('report', score['report_check'], dict(mixes=702, first_grid_differs=0,
                                                confident_play_differs_from_L240=0))
    record('native replay', score['replay_check'], dict(present_measured=1390, held_measured=0,
                                                       present_differ=0, held_differ=0))
    held = score['held_out']['by_system']
    record('systems checked', len(score['found']), 27)
    for rule, table in score['found'].items():
        check(rule + ' plays', table['all']['plays'], 702)
        check(rule + ' false events', table['all']['false_events'], 0)
        check(rule + ' other names', len(score['present_others'][rule]), 0)
        check(rule + ' omitted names', held[rule]['query_file_pairs'], 0)
    record('false events', sum(t['all']['false_events'] for t in score['found'].values()), 0)
    record('omitted queries', paired['checks']['held_queries'], 702)
    record('omitted names', paired['checks']['held_names'], 0)
    record('omitted maxima', paired['checks']['held_max'], {'L': 27, 'L+S': 32})
    reg = score['registered']
    cause = reg['c']
    record('misses by cause', cause['groups'], dict(placement=165, evidence=74))
    record('too few windows', cause['search_conditions']['too few windows'], 166)
    share = cause['placement_share']
    record('misses and targets', [share['misses'], share['recordings']], [239, 97])
    record('placement share and 95% CI', [round(share[k], 3) for k in ('share', 'low', 'high')],
           [0.690, 0.589, 0.796])
    late = score['beside']['a_by_length']['25']['diff']
    record('25 s gain and 95% CI', [late[k] for k in ('points', 'low', 'high')], [1.28, 0, 2.99])
    record('overlap differences', fixed['overlap_differences'], 0)
    for method in ('any', 'event'):
        record(method + ' found', {r: score['found'][r]['all'][method] for r in expected_run.totals},
               expected_run.totals)
        for rule, expected in expected_run.cells.items():
            cells = [score['found'][rule][f'{s} s {join}'] for s in (15, 20, 25)
                     for join in ('cut', 'fade')]
            check(rule + ' cell sizes', [c['plays'] for c in cells], [117] * 6)
            check(rule + ' ' + method, [c[method] for c in cells], expected)
        for key, base, expected in [('a', 'L@240', [13.68, 11.11, 16.24]),
                                    ('b', 'V3@200', [-12.54, -14.39, -10.54])]:
            pair = reg[key] if method == 'any' else score['beside'][key + '_event']
            check('comparison', [pair['a'], pair['b'], pair['score']], [base, 'L+S@240', method])
            diff = pair['diff']
            check('draw population', [diff['units'], diff['queries']], [117, 702])
            record(f'{method} L+S minus {base} points and 95% CI',
                   [diff[k] for k in ('points', 'low', 'high')], expected)
        total = paired[method]['total']
        groups = ('both', 'second_only', 'shifted_only', 'neither')
        record(method + ' Table 1 plays', {k: total[k]['plays'] for k in groups},
               expected_run.misses)
        record(method + ' Table 1 targets', [total[k]['recordings'] for k in groups], expected_run.targets)
        check('rescues', total['rescues'], dict(plays=96, recordings=63))
        u = paired[method]['uncertainty']
        check('paired bootstrap', [u['recordings_resampled'], u['draws'], u['empty']], [97, 10000, 0])
        record(method + ' complete targets', u['complete_recordings'], 61)
        record(method + ' paired % CI (97 targets)', percent(u['percentile95']), [94.7, 100])
        replay = fixed[method]
        plays = replay['plays']
        record(method + ' rescues, full, in-label, strict',
               [plays[k] for k in ('denominator', 'A', 'B', 'C')], [96, 94, 94, expected_run.strict])
        boot = replay['bootstrap']
        check('fixed bootstrap', [boot['draws'], boot['empty']], [10000, 0])
        check('columns', replay['columns'], ['intersection', 'A', 'B', 'C'])
        record(method + ' intersection, full, in-label, strict % CI (117 targets)',
               [percent(v) for v in boot['intervals']], [[94.7, 100]] * 3 + [expected_run.strict_interval])
        check('surroundings', replay['omitted'], 24)
        record(method + ' in-label leave-one-out %', percent(replay['leave_one_out'][2]), [97.7, 98.9])
    return checks


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument('--archives-dir', type=Path, help='directory with the three original ZIPs')
    source.add_argument('--fetch', action='store_true', help='download the three ZIPs from Zenodo')
    source.add_argument('--verify-generated', type=Path, help='only verify digests.txt and plays.json in Q')
    parser.add_argument('--out', type=Path, help='new directory, must not exist')
    parser.add_argument('--jobs', type=int, default=2, help='workers per stage (1-8, default 2)')
    args = parser.parse_args()
    if sys.version_info < (3, 11):
        parser.error('Python 3.11 or later is required for tomllib in the scorer')
    if args.verify_generated is not None:
        if args.out:
            parser.error('--verify-generated takes no --out')
        return verify_generated(args.verify_generated)
    if not args.out:
        parser.error('specify --out for a repeat')
    if not 1 <= args.jobs <= 8:
        parser.error('--jobs must be between 1 and 8')
    out = args.out.absolute()
    require_space(out, 10_000_000_000)
    out.mkdir(mode=0o700, parents=True)
    info = versions()
    print(out, info, flush=True)
    (out / 'versions.json').write_text(json.dumps(info, indent=2) + '\n')
    sets = prepare(out, args.archives_dir)
    with (out / 'run.log').open('x') as log:
        run_recipe(out, sets, str(args.jobs), log, info['host'])
    data = [json.loads((out / f'{name}.json').read_text()) for name in ('score', 'rescues', 'aggregate')]
    checks = compare(*data, CURRENT)
    result = dict(versions=info, jobs=args.jobs, design_sha256=DESIGN, audio_digests=843, checks=checks)
    tmp = out / 'summary.tmp'
    tmp.write_text(json.dumps(result, indent=2) + '\n')
    tmp.rename(out / 'summary.json')
    values = {key: item['observed'] for key, item in checks.items()}
    found = values['any found']
    print('Both scores match out of 702:', ', '.join(f'{r} {found[r]}' for r in list(TOTALS)[:4]))
    print('Omitted names:', values['omitted names'], 'in', values['omitted queries'], 'queries')
    for base in ('L@240', 'V3@200'):
        points, low, high = values[f'any L+S minus {base} points and 95% CI']
        print(f'L+S minus {base}: {points:+.2f} points [{low:.2f}, {high:.2f}]')
    misses, _ = values['misses and targets']
    placement = values['misses by cause']['placement']
    _, low, high = values['placement share and 95% CI']
    print(f'Possible placement: {placement}/{misses} [{low:.1%}, {high:.1%}]')
    print('Table 1:', ', '.join(f'{k} {v}' for k, v in values['any Table 1 plays'].items()))
    n, _, inside, strict = values['any rescues, full, in-label, strict']
    _, _, b, c = values['any intersection, full, in-label, strict % CI (117 targets)']
    print(f'In-label: {inside}/{n} [{b[0]}%, {b[1]}%]. Strict: {strict}/{n} [{c[0]}%, {c[1]}%].')
    print('All checks passed:', out / 'summary.json')


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, LookupError, TypeError, subprocess.CalledProcessError,
            zipfile.BadZipFile, http.client.HTTPException) as error:
        sys.exit(f'Reproduction failed: {error}. Use a new --out directory for each attempt.')
