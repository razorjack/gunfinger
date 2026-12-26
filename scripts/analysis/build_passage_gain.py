"""1180. Append observations only in a local copy of the 1140 core."""
import difflib
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_gain import BASE, CORE, git, instrument
from shared_signals import digest, require
from space import require_space

PATCH = '6d11d79e0740745ad89ed62aa48fbcb426c1ac7e17eb24ad5a67b89a616fe420'


def prepare(out):
    require_space(out, 40 * 2**30)
    for name in ('Cargo.lock', 'Cargo.toml', 'crates/gunfinger-core/Cargo.toml'):
        require(Path(name).read_bytes() == git('show', f'{BASE}:{name}'), 'build inputs changed')
    require(not git('diff', '--name-only', BASE, '--', CORE), 'core changed')
    out.mkdir()
    diff = []
    attempt = Path(__file__).with_name('gain_replay.rs').read_text().split('#[derive(Default)]')[0]
    for path in git('ls-tree', '-r', '--name-only', BASE, '--', CORE).decode().splitlines():
        old = git('show', f'{BASE}:{path}').decode()
        file = out / 'src' / path[len(CORE):]
        extra = ''
        if path == CORE + 'search.rs':
            extra = '\npub use refine::{Attempt, Measurement, Pair, compare};\n'
        if path == CORE + 'search/refine.rs':
            extra = ('\n' + instrument(old) + '\n' + attempt
                     + Path(__file__).with_name('passage_fit.rs').read_text())
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(old + extra)
        require(file.read_text() == old + extra, 'scratch edit differs')
        diff.extend(difflib.unified_diff(old.splitlines(True), (old + extra).splitlines(True), path, path))
    patch = out / 'probe.diff'
    patch.write_text(''.join(diff))
    require(digest(patch.read_bytes()) == PATCH, 'scratch diff changed')


def build(out, deps):
    probe = Path(__file__).with_name('passage_gain.rs')
    original = probe.with_name('gain_probe.rs').read_text()
    start = original.index('fn amplify(')
    require(original[start:original.index('\n}', start)+2] in probe.read_text(), 'gain changed')
    prepare(out)

    def external(name):
        lib, = deps.glob(f'lib{name}-*.rlib')
        return ['--extern', f'{name}={lib}']

    rust = ['rustc', '--edition', '2024', '-O', '-D', 'warnings', '-L', f'dependency={deps}']
    core = out / 'libpassage_core.rlib'
    subprocess.run([*rust, '--crate-type', 'rlib', '--crate-name', 'passage_core',
                    *external('realfft'), *external('thiserror'), out / 'src/lib.rs', '-o', core], check=True)
    subprocess.run([*rust, '--extern', f'gunfinger_core={core}', *external('serde_json'),
                    probe, '-o', out / 'probe'], check=True)


if __name__ == '__main__':
    build(*map(Path, sys.argv[1:]))
