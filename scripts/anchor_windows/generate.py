"""Generate an append-only probe in a new scratch tree from the assigned commit."""
import difflib
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
FRAME = HERE.parent / 'frame_support'
sys.path.insert(0, str(FRAME))
import build as previous
from build_gain import git, once, CORE

BASE = '5f940fd2d6c402c29dd5ff03e8d360a4ed0c7a4a'


def append(file, src):
    if file == 'search/lines.rs':
        # Capture the actual running window even outside the block. The
        # direct buckets below see exactly the same callback stream.
        body = src[src.index("fn in_windows<'i>"):src.index('/// The line of one asset')]
        body = once(body, 'fn in_windows', 'fn paired_windows')
        body = once(body, ') -> Vec<Line> {', ') -> Trial {')
        body = once(body, '    hits.phases.find(&points);', '''
    let mut emitted = Vec::new();
    hits.phases.find(&points);''')
        body = once(body, '        if windows.contains(&window) {\n            hits.find',
                    '''        emitted.push((anchor, hash, window, anchor_window));
        if windows.contains(&window) {
            hits.find''')
        body = once(body, '    lines\n}', '''    audit(index, &points, rung, windows, shift,
          window_frames, emitted, lines, hits)
}''')
        return body + (HERE / 'windows.rs').read_text() + (HERE / 'fixtures.rs').read_text()
    if file == 'search.rs':
        start = src.index('        let mut chained = chains::detections(')
        end = src.index('\n    }', start)
        finish = once(src[start:end], '        Searched {', '''
        *proposed = chained.iter().map(|c| c.lines.clone()).collect();
        Searched {''')
        return '''
pub use lines::{trials, Trial};
pub use refine::{Fit, observed};

impl Search<'_> {
    fn from_raw(&self, raw: &[lines::Line], proposed: &mut Vec<Vec<usize>>) -> Searched {
        let lines = lines::winners(raw);
''' + finish + '\n    }\n}\n'
    if file == 'search/refine.rs':
        extra = previous.instrument(file, src)[len(src):]
        extra = once(extra, '    ladder: &[Rung],', '''    ladder: &[Rung],
    trials: &[super::Trial],
    direct: bool,
    trace: &mut super::lines::Stages,''')
        extra = once(extra, '    let first = search.first_pass(super::Query::Samples(samples), |_, _| {});',
                     '''    let raw = super::lines::raw(trials, direct);
    let first = search.from_raw(&raw, &mut trace.1);
    trace.0 = first.lines.iter().map(super::lines::encoded).collect();
    trace.2 = first.chained.iter().map(|c| c.lines.clone()).collect();''')
        return once(extra, '    let kept = super::suppressed(refined, options.second_overlap);',
                    '''    for c in &refined {
        let d = &c.detection;
        trace.3.push((c.lines[0], d.start_seconds, d.end_seconds, d.speed.0,
                      d.evidence.hits, d.evidence.windows,
                      d.evidence.overlapping.map(|o| [o.shifted_hits, o.shifted_windows])));
    }
    let kept = super::suppressed(refined, options.second_overlap);''')
    return ''


def main():
    src = (FRAME / 'probe.rs').read_text()
    src = once(src, '    let mut rows = Vec::new();', '''
    let trials = gunfinger_core::search::trials(index, &audio, &rungs);
    let mut result = json!({"n":audio.len(),
        "rungs":trials.iter().map(|t|t.report()).collect::<Vec<_>>()});
    for (mode, direct) in [("base",false), ("direct",true)] {
    let mut stages = Default::default();
    let mut rows = Vec::new();''')
    src = once(src, 'observed(index, &audio, &rungs)?',
               'observed(index, &audio, &rungs, &trials, direct, &mut stages)?')
    src = once(src, '    Ok(json!({"n":audio.len(),"detections":rows}))',
               '''    result[mode] = json!({"stages":stages,"detections":rows});
    }
    Ok(result)''')
    original = (previous.A / 'passage_gain.rs').read_text()
    return src + once(original[original.index('fn main()'):], '1..=16', '1..=12')


def generate(dest):
    previous.require_space(dest, 50 * 2**30)
    files = ['Cargo.toml', 'Cargo.lock', *[f'crates/{c}/Cargo.toml'
             for c in ('gunfinger', 'gunfinger-core', 'gunfinger-eval')]]
    files += git('ls-tree', '--full-tree', '-r', '--name-only', BASE, '--', CORE).decode().splitlines()
    dest.mkdir()
    diff = []
    for path in files:
        src = git('show', f'{BASE}:{path}').decode()
        extra = append(path.removeprefix(CORE), src)
        target = dest / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(src + extra)
        assert target.read_text().startswith(src)
        diff.extend(difflib.unified_diff(src.splitlines(True), (src+extra).splitlines(True),
                                         path, path))
    assert sum(line.startswith('--- ') for line in diff) == 3
    assert not any(line.startswith('-') and not line.startswith('--- ') for line in diff)
    (dest / 'probe.diff').write_text(''.join(diff))
    for name, code in [('gunfinger', main()), ('gunfinger-eval', 'fn main() {}\n')]:
        root = dest / 'crates' / name / 'src'
        root.mkdir()
        (root / 'main.rs').write_text(code)


if __name__ == '__main__':
    generate(Path(sys.argv[1]))
