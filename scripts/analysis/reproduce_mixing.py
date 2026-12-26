#!/usr/bin/env python3
"""Repeat 1062 and 1081 from local archives, then audit the paired window decisions."""

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
import reproduce_public as recipe
from space import require_space

CONTROL = 'cbced0a58351026d880d766f466358502ba45ccb3c0339f475cb9e3501ddea3b'
RESULT = '84b7dae1a36e0708ffad644ba59ef832881825ab923875852ae0a1c250d454ec'
BATCHES = (
    'b234c2874398c58745a8c37ca45de86499b45de8e3a4bdae0f2ba8f2010bedb0',
    '71a5da398cbea0630ab27caed0b8457ff80f47770974ca20a3161afa87eb9b26',
    '8e6794c28daacf5127cd591a911bab3b8191a8614d3566ae150dafbd148ca727',
)


def verify(path, expected):
    with path.open('rb') as stream:
        recipe.check(f'{path} SHA-256', recipe.digest(stream), expected)


def repeat(archives, out, jobs):
    # 1080 requires 45 GiB still free at the start of the third batch.
    require_space(out, 80 * 2**30)
    out.mkdir(mode=0o700, parents=True)
    env = dict(os.environ, CARGO_NET_OFFLINE='true')

    def run(script, *args):
        subprocess.run([sys.executable, '-IB', TOOLS / script, *args], env=env,
                       stdin=subprocess.DEVNULL, check=True)

    root = out / 'control'
    study = out / 'study'
    run('reproduce_public.py', '--archives-dir', archives, '--out', root, '--jobs', str(jobs))
    import hit_sufficiency
    verify(root / 'score.json', hit_sufficiency.SCORE)
    control = out / 'control-check.json'
    run('mixing_score.py', root, '--output', control)
    verify(control, CONTROL)
    print('Control matched. Starting the three extension batches.', flush=True)
    run('mixing_conditions.py', root, study, '--jobs', str(jobs))
    for batch, digest in enumerate(BATCHES):
        verify(study / str(batch) / 'plays.json', digest)
    result = out / 'result.json'
    run('mixing_score.py', root, '--study', study, '--output', result)
    verify(result, RESULT)
    print('1081 matched. Checking hit selections and uncertainty.', flush=True)
    import window_statistics
    audit = window_statistics.audit(out)
    with (out / 'statistics.json').open('x') as stream:
        json.dump(audit, stream, sort_keys=True, indent=1, allow_nan=False)
        stream.write('\n')
    print('Both studies and the retrospective checks passed.', out / 'statistics.json')


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--archives-dir', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True, help='new directory on a hard-link filesystem')
    parser.add_argument('--jobs', type=int, choices=range(1, 9), default=2)
    args = parser.parse_args()
    if sys.version_info < (3, 11):
        parser.error('Python 3.11 or later is required')
    if not args.archives_dir.is_dir():
        parser.error('provide a directory containing the three development ZIPs')
    repeat(args.archives_dir.resolve(), args.out.absolute(), args.jobs)


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, LookupError, TypeError, subprocess.CalledProcessError) as error:
        sys.exit(f'Repeat failed: {error}. Check the stage and control/run.log. Retry with a new --out.')
