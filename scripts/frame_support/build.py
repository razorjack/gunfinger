"""1300. Construct an isolated, locked release workspace from the assigned base."""
import difflib
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
A = HERE.parent / 'analysis'
sys.path.insert(0, str(A))
from build_spectral import CORE, git, observe, once
from space import require_space

BASE = 'b94bfa00fe318008c5fa76b16db5a959d05ba93d'


def instrument(file, text):
    if file == 'search.rs':
        return text + '\npub use refine::{Fit, observed};\n'
    if file == 'search/chains.rs':
        return text + (A / 'compatible.rs').read_text()
    if file == 'search/lines.rs':
        text = once(text, 'let kept = distinct(lines);', '''let raw = lines.clone();
                    let kept = distinct(lines);
                    let kept = match std::env::var("SELECTION").as_deref() {
                        Ok("base") => kept,
                        Ok("pair") => super::chains::compatible(raw, kept),
                        _ => panic!("missing selection"),
                    };''')
        return text + (A / 'compatible_tests.rs').read_text()
    if file != 'search/refine.rs':
        return text
    # The first pass does not read window_rule. Repeat the native second
    # pass and suppression for each rule on the actual chains of this arm.
    replay = (A / 'spectral_fit.rs').read_text()
    replay = once(replay, '    let mut captures = Vec::new();', '''
    let native = |rule| {
        let options = Options { window_rule: rule, ..options };
        let search = Search { options, ..search };
        let candidates = first.chained.iter().map(|c| Chained {
            detection: c.detection.clone(), lines: c.lines.clone(),
        }).collect();
        let mut refined = refine(&search, samples, &first.lines, candidates);
        refined.sort_by_key(|c| std::cmp::Reverse(c.detection.evidence.hits));
        super::suppressed(refined, options.second_overlap)
            .into_iter().map(|c| c.detection).collect::<Vec<_>>()
    };
    let expected = native(options.window_rule);
    let mut plain = expected.clone();
    for d in &mut plain { d.evidence.overlapping = None; }
    if plain != native(None) { return Err("default changed"); }
    let mut captures = Vec::new();''')
    replay = once(replay, '    let expected = super::search_with(index, audio, profile, ladder, 1, options);\n', '')
    return text + '\n' + observe(text) + '\n' + replay


def generate(dest):
    require_space(dest, 50 * 2**30)
    dest.mkdir()
    files = ['Cargo.toml', 'Cargo.lock', *[f'crates/{c}/Cargo.toml'
             for c in ('gunfinger', 'gunfinger-core', 'gunfinger-eval')]]
    files += git('ls-tree', '-r', '--name-only', BASE, '--', CORE).decode().splitlines()
    diff = []
    for path in files:
        old = git('show', f'{BASE}:{path}').decode()
        new = instrument(path.removeprefix(CORE), old)
        file = dest / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(new)
        diff.extend(difflib.unified_diff(old.splitlines(True), new.splitlines(True), path, path))
    (dest / 'probe.diff').write_text(''.join(diff))
    # Reuse 1180's index construction, catalogue header and batch ordering.
    original = (A / 'passage_gain.rs').read_text()
    main = original[original.index('fn main()'):]
    main = once(main, '1..=16', '1..=12')
    for package, code in [('gunfinger', (HERE / 'probe.rs').read_text() + main),
                          ('gunfinger-eval', 'fn main() {}\n')]:
        src = dest / 'crates' / package / 'src'
        src.mkdir()
        (src / 'main.rs').write_text(code)


if __name__ == '__main__':
    generate(Path(sys.argv[1]))
