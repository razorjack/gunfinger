"""1140. Build an offline probe with append-only access to the pinned private fit."""
import argparse
import difflib
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from space import require_space

BASE = '05f649bd19917f1d45f42d50fd02cf2f668b7424'
CORE = 'crates/gunfinger-core/src/'


def git(*args):
    return subprocess.check_output(['git', *args])


def once(source, old, new):
    if source.count(old) != 1:
        raise ValueError(f'not unique: {old}')
    return source.replace(old, new)


def instrument(source):
    begin = source.index('fn at_fitted_speed(')
    end = source.index('\n}', begin) + 2
    original = source[begin:end]
    changes = [
        ('fn at_fitted_speed(', 'fn observed_fit(\n    attempts: &mut Vec<Attempt>,'),
        ('    let mut hits = candidate.hits_near(',
         '    attempts.push(Attempt { asset: detection.asset, span: candidate.span.clone(),\n'
         '        rung: fitted.rung(), pivot: [fitted.query, fitted.reference] });\n'
         '    let mut hits = candidate.hits_near('),
    ]
    copy = original
    for old, new in changes:
        copy = once(copy, old, new)
    restored = copy
    for old, new in reversed(changes):
        restored = once(restored, new, old)
    if restored != original:
        raise ValueError('fit changed')
    return copy


def prepare(dest):
    paths = git('ls-tree', '-r', '--name-only', BASE, '--', CORE).decode().splitlines()
    source = {p[len(CORE):]: git('show', f'{BASE}:{p}').decode() for p in paths}
    extra = Path(__file__).with_name('gain_replay.rs').read_text()
    additions = {
        'search.rs': 'pub use refine::{Attempt, Refinements, replay};',
        'search/refine.rs': instrument(source['search/refine.rs']) + '\n' + extra,
    }
    diff = []
    dest.mkdir()
    for path, old in source.items():
        new = old
        if path in additions:
            new += '\n' + additions[path] + '\n'
            diff.extend(difflib.unified_diff(old.splitlines(True), new.splitlines(True), path, path))
        file = dest / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(new)
    for file in dest.rglob('*'):
        if file.is_file():
            path = file.relative_to(dest).as_posix()
            tail = '\n' + additions[path] + '\n' if path in additions else ''
            if file.read_text() != source[path] + tail:
                raise ValueError('unexpected scratch edit')
    (dest.parent / 'probe.diff').write_text(''.join(diff))


def build(out, deps):
    require_space(out, 40 * 2**30)
    for name in ('Cargo.lock', 'Cargo.toml', 'crates/gunfinger-core/Cargo.toml'):
        if Path(name).read_bytes() != git('show', f'{BASE}:{name}'):
            raise ValueError('build inputs changed')
    out.mkdir()
    prepare(out / 'src')

    def external(name):
        lib, = deps.glob(f'lib{name}-*.rlib')
        return ['--extern', f'{name}={lib}']

    rust = ['rustc', '--edition', '2024', '-O', '-D', 'warnings', '-L', f'dependency={deps}']
    core = out / 'libgain_core.rlib'
    subprocess.run([*rust, '--crate-type', 'rlib', '--crate-name', 'gain_core',
                    *external('realfft'), *external('thiserror'), out / 'src/lib.rs', '-o', core], check=True)
    for flags, name in [([], 'probe'), (['--test'], 'tests')]:
        subprocess.run([*rust, *flags, '--extern', f'gunfinger_core={core}',
                        *external('serde'), *external('serde_json'),
                        Path(__file__).with_name('gain_probe.rs'), '-o', out / name], check=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out', type=Path)
    parser.add_argument('deps', type=Path)
    args = parser.parse_args()
    build(args.out, args.deps)
