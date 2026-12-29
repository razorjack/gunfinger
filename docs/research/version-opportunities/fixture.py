"""Exercise both release clients on invented data only."""
from pathlib import Path
import random
import shutil
import subprocess
import sys
import wave

from capture import check, compare, searches
from nominate import nominate


def exercise(root, build):
    root.mkdir()
    (root / 'library').mkdir()
    (root / 'queries').mkdir()
    rng = random.Random(2310)
    with wave.open(str(root / 'queries/test.wav'), 'wb') as out:
        out.setparams((1, 2, 8000, 0, 'NONE', ''))
        out.writeframes(rng.randbytes(8000 * 36 * 2))
    for name in ('a', 'b'):
        shutil.copy(root / 'queries/test.wav', root / f'library/{name}.wav')
    for variant in ('clean', 'trace'):
        with (root / f'{variant}.txt').open('x') as out:
            subprocess.run([build / variant, root], input=b'a.wav b.wav\n0 1 | test.wav\n0 | test.wav\n',
                           stdout=out, check=True)
    compare(root)
    both, solo = list(searches(root))
    check(sum(n is not None for n in nominate(both[-1], both[-2]).values()) >= 2, 'missing pair')
    check(set(nominate(solo[-1], solo[-2]).values()) == {None}, 'missing omission')
    print('release fixture passed')


if __name__ == '__main__':
    exercise(*map(Path, sys.argv[1:]))
