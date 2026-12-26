"""1250. Generate and check an insertion-only probe in a private release tree."""

from difflib import unified_diff
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import boundary_trace as edge
from boundary_trace import SEARCH, REFINE, CLI, insert, require, safe

BASE = '1e5019fb41aa8e64803134e99facaa202e924382'
LINES = 'crates/gunfinger-core/src/search/lines.rs'


def scratch():
    common = subprocess.check_output(
        ['git', 'rev-parse', '--path-format=absolute', '--git-common-dir'], text=True).strip()
    return safe(Path(common).parent / 'work/s202')


# Compare ordered points relative to their first time, retaining that origin
# separately. Express timestamps in 1/64 sample before scaling by the speed.
POINTS = """
fn probe_points(points: &[crate::hash::Point], rung: Rung, profile: &Profile) {
    use std::hash::{DefaultHasher, Hash, Hasher};
    let hop = rung.hop(profile);
    let scale = hop as f64 * rung.speed().0 / profile.hop as f64;
    let mut peaks = DefaultHasher::new();
    let mut pairs = DefaultHasher::new();
    let mut origin = None;
    for (i, p) in points.iter().enumerate() {
        let tick = (p.frame / scale * 64.0).round() as i64;
        assert_eq!(tick as f64 / 64.0 * scale, p.frame);
        let sample = tick * hop as i64;
        (sample - *origin.get_or_insert(sample), p.bin.to_bits()).hash(&mut peaks);
        for j in crate::hash::targets(points, i).take(crate::hash::FAN_OUT) {
            (i, j, crate::hash::pair_hash(*p, points[j]).0).hash(&mut pairs);
        }
    }
    eprintln!("@points [{},{},{},{},{}]", hop, points.len(), origin.unwrap_or_default(),
        peaks.finish(), pairs.finish());
}
"""


def instrument(path, source):
    if path == LINES:
        text = insert(source, '    hits.phases.find(&points);', '''
    eprintln!("@rung [{:?},{:?}]", format!("{:?}", rung.playback()), speed.0);
    super::probe_points(&points, rung, profile);
    use std::hash::{DefaultHasher, Hash, Hasher};
    let mut bins = DefaultHasher::new();
    let mut first_bin = None;
    let mut reversals = 0;''')
        text = insert(text, '            hits.find(index.scanned_postings(hash), anchor as u32);', '''
            reversals += usize::from(window != anchor_window);
            (anchor, hash.0, window - *first_bin.get_or_insert(window)).hash(&mut bins);''')
        return insert(text, '    lines\n}\n\n/// The line of one asset', '''
    eprintln!("@bins [{},{},{},{}]", first_bin.unwrap_or_default(), bins.finish(),
        reversals, lines.len());''')
    text = edge.instrument(path, source)
    if path == CLI:
        return text
    if path == SEARCH:
        text = insert(text, '        let mut refined = refine::refine(', '''
        for l in &first.lines {
            eprintln!("@candidate [{:?},{},{:?},{:?},{:?},{},{:?},{:?}]",
                self.index.asset(l.asset).path, l.window, format!("{:?}", l.playback),
                l.speed, l.offset, l.hits, l.first, l.last);
        }
        for c in &first.chained {
            eprintln!("@selected {:?}", c.lines);
        }''')
        text = insert(text, '        Searched {\n            lines,\n            chained: strongest_per_moment', '''
        for c in &chained {
            eprintln!("@proposed {:?}", c.lines);
        }''')
        return text + POINTS
    text = insert(text, '        let start_frame = profile.frames(span.start', '''
        super::probe_points(&points, alignment.rung(), profile);''')
    text = insert(text, '                    eprintln!("@hit ', '''
                    eprintln!("@bins2 [{},{}]", points[a].bin.to_bits(), points[t].bin.to_bits());''')
    # Re-run only the local measurement. Nothing from this block feeds a detection.
    return insert(text, '    if measured.is_empty() {', '''
    {
        let hop = fitted.rung().hop(profile);
        let origin = first_sample - first_sample % hop;
        eprintln!("@control [{},{}]", origin, last_sample);
        let mut check = candidate.hits_near(fitted, origin..last_sample, .., SEARCH_FRAMES);
        if let Some(rule) = options.window_rule {
            let _ = self::overlapping(rule, &check, candidate.shift, profile.frames(WINDOW_SECONDS));
        }
        let lines = measure(&mut check, fitted);
        eprintln!("@measured {:?}", lines.iter().map(|m| [m.window, m.hits]).collect::<Vec<_>>());
    }''')


def sources():
    files = subprocess.check_output(['git', 'ls-tree', '--full-tree', '-r', '--name-only', BASE, '--',
                                     'Cargo.toml', 'Cargo.lock', 'crates/gunfinger-eval/Cargo.toml',
                                     'crates/gunfinger', 'crates/gunfinger-core'], text=True)
    diff = []
    for path in files.splitlines():
        if not path.endswith(('.rs', 'Cargo.toml', 'Cargo.lock')):
            continue
        source = subprocess.check_output(['git', 'show', BASE + ':' + path]).decode()
        new = source
        if path in (CLI, SEARCH, REFINE, LINES):
            new = instrument(path, source)
            diff.extend(unified_diff(source.splitlines(True), new.splitlines(True), path, path))
        yield path, new
    require(sum(line.startswith('--- ') for line in diff) == 4 and
            not any(line.startswith('-') and not line.startswith('--- ') for line in diff),
            'expected additions in four files')
    yield 'crates/gunfinger-eval/src/main.rs', ''
    yield 'probe.diff', ''.join(diff)


def prepare(create=False):
    dest = safe(scratch() / 'src')
    if create:
        dest.mkdir()
    expected = dict(sources())
    for name, text in expected.items():
        path = safe(dest / name)
        if create:
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open('x') as out:
                out.write(text)
        require(path.read_bytes() == text.encode(), 'changed probe source')
    require({str(p.relative_to(dest)) for p in dest.rglob('*') if p.is_file()} == set(expected),
            'unexpected source')


if __name__ == '__main__':
    prepare(create=True)
