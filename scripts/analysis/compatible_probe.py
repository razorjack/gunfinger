"""1280. Generate a single isolated release probe from the verified 1260 sources."""

from difflib import unified_diff
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chain_probe as prior
from chain_probe import probe, old, git, data, require, safe

BASE = '802f5cf32830e0855a066885be1e65fabbbce033'
CHAINS = 'crates/gunfinger-core/src/search/chains.rs'
HERE = Path(__file__).resolve().parent


def scratch():
    return safe(old.scratch().parent / 's206')


def instrument(text):
    text = probe.insert(text, '    eprintln!("@bins [', '''
    for l in &lines {
        eprintln!("@raw [{},{},{:?},{},{:?},{:?}]",
            l.asset.0, l.window, l.offset, l.hits, l.first, l.last);
    }''')
    text = probe.insert(text, '                    let kept = distinct(lines);',
                        '                    let raw = lines.clone();')
    return probe.insert(text, '                    lock(&merged).extend(kept);', '''
                    let kept = match std::env::var("STUDY_1280").as_deref() {
                        Ok("baseline") => kept,
                        Ok("pair") => super::chains::compatible(raw, kept),
                        _ => panic!("missing 1280 selection"),
                    };''')


def sources(create=False):
    paths = ['Cargo.toml', 'Cargo.lock', 'crates/gunfinger-eval/Cargo.toml',
             'crates/gunfinger', 'crates/gunfinger-core']
    require(not git('diff', '--name-only', probe.BASE, BASE, '--',
                    *[':/' + p for p in paths]), 'product change')
    files = dict(probe.sources())
    require(files['probe.diff'].encode() == data(old.scratch() / 'src/probe.diff'),
            '1260 probe')
    original = files.copy()
    files[probe.LINES] = instrument(files[probe.LINES])
    files[CHAINS] += (HERE / 'compatible.rs').read_text()
    files[probe.LINES] += (HERE / 'compatible_tests.rs').read_text()
    diff = []
    for path in (probe.LINES, CHAINS):
        before = original[path]
        diff.extend(unified_diff(before.splitlines(True), files[path].splitlines(True), path, path))
    require(sum(line.startswith('--- ') for line in diff) == 2 and
            not any(line.startswith('-') and not line.startswith('--- ') for line in diff),
            'expected additions to 1260 only')
    files['probe.diff'] = ''.join(diff)
    dest = safe(scratch() / 'src')
    if create:
        dest.mkdir()
    for name, text in files.items():
        path = safe(dest / name)
        if create:
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open('x') as out:
                out.write(text)
        require(data(path) == text.encode(), 'probe mismatch')
    require({str(p.relative_to(dest)) for p in dest.rglob('*') if p.is_file()} == set(files),
            'unexpected source')


if __name__ == '__main__':
    sources(sys.argv[1:] == ['prepare'])
