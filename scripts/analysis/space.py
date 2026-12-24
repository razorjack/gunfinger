"""Check the destination filesystem before starting a large job."""

import argparse
import os
from pathlib import Path
import shutil
import sys


def require_space(destination, required):
    path = Path(destination).resolve()
    while not path.exists():
        path = path.parent
    if not path.is_dir():
        raise NotADirectoryError(path)
    free = shutil.disk_usage(path).free
    if free < required:
        raise OSError(
            f'{path} has {free:,} bytes free, need {required:,} before starting. '
            'Choose a larger volume or review scripts/session-storage.py cleanup --dry-run.'
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('gib', type=int, help='minimum free GiB, including headroom')
    parser.add_argument('destination', type=Path)
    parser.add_argument('command', nargs=argparse.REMAINDER, help='optional job to run on success')
    args = parser.parse_args()
    if args.gib <= 0:
        parser.error('specify a positive GiB count')
    require_space(args.destination, args.gib * 2**30)
    if args.command:
        os.execvp(args.command[0], args.command)


if __name__ == '__main__':
    try:
        main()
    except OSError as error:
        sys.exit(str(error))
