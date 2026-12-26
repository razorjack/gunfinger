"""1170. Append a sidecar to an offline, pinned copy of the core."""
import argparse
import difflib
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_gain import CORE, git, once
from space import require_space

BASE = 'c353e1e65d5313ac7739edcf4115f3801199b398'


def observe(source):
    start = source.index('fn at_fitted_speed(')
    original = source[start:source.index('\n}', start) + 2]
    changes = [
        ('fn at_fitted_speed(', 'fn observed_fit(\n    trace: &mut Option<Fit>,'),
        ('    let measured = measure(&mut hits, fitted);', '''
    let raw = hits.iter().map(|h| [h.query_frame, h.deviation]).collect();
    let measured = measure(&mut hits, fitted);
    let winners = hits.chunk_by(|a,b| a.window == b.window)
        .map(|w| &w[densest(w)]).filter(|w| w.len() >= MIN_LINE_HITS)
        .flatten().map(|h| h.query_frame).collect();
    *trace = Some(Fit { span: candidate.span.clone(), rung: fitted.rung(),
        pivot: [fitted.query, fitted.reference], raw, winners });''')]
    copy = original
    for before, after in changes:
        copy = once(copy, before, after)
    check = copy
    for before, after in reversed(changes):
        check = once(check, after, before)
    if check != original:
        raise ValueError('fit changed')
    return copy


def build(out, deps):
    require_space(out, 40 * 2**30)
    for name in ('Cargo.lock', 'Cargo.toml', 'crates/gunfinger-core/Cargo.toml'):
        if Path(name).read_bytes() != git('show', f'{BASE}:{name}'):
            raise ValueError('build inputs changed')
    out.mkdir()
    diff = []
    for path in git('ls-tree', '-r', '--name-only', BASE, '--', CORE).decode().splitlines():
        old = git('show', f'{BASE}:{path}').decode()
        file = out / 'src' / path[len(CORE):]
        extra = ''
        if path == CORE + 'search.rs':
            extra = '\npub use refine::{Fit, observed};\n'
        if path == CORE + 'search/refine.rs':
            extra = '\n' + observe(old) + '\n' + Path(__file__).with_name('spectral_fit.rs').read_text()
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(old + extra)
        if file.read_text() != old + extra:
            raise ValueError('scratch edit differs')
        diff.extend(difflib.unified_diff(old.splitlines(True), (old + extra).splitlines(True), path, path))
    (out / 'probe.diff').write_text(''.join(diff))

    def external(name):
        lib, = deps.glob(f'lib{name}-*.rlib')
        return ['--extern', f'{name}={lib}']

    rust = ['rustc', '--edition', '2024', '-O', '-D', 'warnings', '-L', f'dependency={deps}']
    core = out / 'libspectral_core.rlib'
    subprocess.run([*rust, '--crate-type', 'rlib', '--crate-name', 'spectral_core',
                    *external('realfft'), *external('thiserror'), out / 'src/lib.rs', '-o', core], check=True)
    for flags, name in [([], 'probe'), (['--test'], 'tests')]:
        subprocess.run([*rust, *flags, '--extern', f'gunfinger_core={core}',
                        *external('serde_json'), Path(__file__).with_name('spectral_probe.rs'),
                        '-o', out / name], check=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out', type=Path)
    parser.add_argument('deps', type=Path)
    args = parser.parse_args()
    build(args.out, args.deps)
