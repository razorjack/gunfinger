"""1220. Add observation points to a disposable release source tree."""

from difflib import unified_diff
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from shared_length import safe, require

BASE = '6a1660d7806c80ed28cdca8e6ba0a4f7a0146963'
REFINE = 'crates/gunfinger-core/src/search/refine.rs'
SEARCH = 'crates/gunfinger-core/src/search.rs'
CLI = 'crates/gunfinger/src/identify.rs'


def scratch():
    common = subprocess.check_output(
        ['git', 'rev-parse', '--path-format=absolute', '--git-common-dir'], text=True).strip()
    return safe(Path(common).parent / 'work/s199')


def insert(text, before, extra):
    require(text.count(before) == 1, 'source changed')
    return text.replace(before, extra + '\n' + before)


def instrument(path, text):
    if path == CLI:
        return insert(text, '    let mut key_lock_over = None;', '''
    eprintln!("@query [{:?},{}]", audio_path.display().to_string(), options.window_rule.is_some());''')
    if path == SEARCH:
        return insert(text, '        Searched {\n            lines: first.lines,', '''
        for c in &chained {
            let d = &c.detection;
            if d.evidence.pass == Pass::Fitted {
                eprintln!("@keep [{:?},{:?},{:?},{:?},{:?},{:?},{:?},{},{}]",
                    self.index.asset(d.asset).path, c.lines, d.start_seconds, d.end_seconds,
                    d.track_start_seconds, d.track_end_seconds, d.speed.0,
                    d.evidence.windows, d.evidence.hits);
            }
        }
        eprintln!("@end []");''')
    require(path == REFINE, 'unknown probe')
    text = insert(text, '        let chain: Vec<&Line>', '''
        eprintln!("@chain [{:?},{:?}]", search.index.asset(detection.asset).path, chained.lines);''')
    text = insert(text, '    let mut hits = candidate.hits_near(fitted,', '''
    eprintln!("@fit [{},{},{:?},{:?},{:?},{:?},{:?},{}]", first_sample, last_sample,
        fitted.speed, fitted.query, fitted.reference, candidate.shift,
        format!("{playback:?}"), fitted.rung().hop(profile));''')
    # Mirror the pair iterator to recover target identity without changing its callback.
    text = insert(text, '        for_each_pair(&points, |hash, anchor_point| {', '''
        let mut pairs = (0..points.len()).flat_map(|a|
            crate::hash::targets(&points, a).take(crate::hash::FAN_OUT).map(move |t| (a, t)));''')
    text = insert(text, '            let query_frame = start_frame', '''
            let Some((a, t)) = pairs.next() else { panic!("pair enumeration") };
            assert_eq!(a, anchor_point);
            assert_eq!(hash, crate::hash::pair_hash(points[a], points[t]));''')
    text = insert(text, '                    hits.push(Hit {', '''
                    eprintln!("@hit [{},{},{},{:?},{:?},{},{},{:?},{:?},{}]",
                        hits.len(), a, t, points[a].frame, points[t].frame, hash.0,
                        posting.frame(), query_frame, deviation, window);''')
    text = insert(text, '        hits\n    }\n}', '        assert!(pairs.next().is_none());')
    text = insert(text, '                windows += 1;', '''
                eprintln!("@line [{},{},{:?}]", grid, window[0].0,
                    window[run.clone()].iter().map(|x| x.1).collect::<Vec<_>>());''')
    return insert(text, '    if measured.is_empty() {', '''
    eprintln!("@measured {:?}", measured.iter().map(|m| [m.window, m.hits]).collect::<Vec<_>>());''')


def prepare():
    dest = scratch() / 'src'
    dest.mkdir()
    paths = ['Cargo.toml', 'Cargo.lock', 'crates/gunfinger-eval/Cargo.toml']
    for crate in ('gunfinger', 'gunfinger-core'):
        paths.append(f'crates/{crate}/Cargo.toml')
    files = subprocess.check_output(['git', 'ls-tree', '-r', '--name-only', BASE, '--',
                                     'Cargo.toml', 'Cargo.lock', 'crates/gunfinger-eval/Cargo.toml',
                                     'crates/gunfinger', 'crates/gunfinger-core'], text=True)
    diff = []
    for path in files.splitlines():
        if path not in paths and not path.endswith('.rs'):
            continue
        source = subprocess.check_output(['git', 'show', BASE + ':' + path]).decode()
        new = source
        if path in (CLI, SEARCH, REFINE):
            new = instrument(path, source)
            diff.extend(unified_diff(source.splitlines(True), new.splitlines(True), path, path))
        out = dest / path
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(new)
    # Cargo needs a workspace target even for a member it never builds.
    stub = dest / 'crates/gunfinger-eval/src/main.rs'
    stub.parent.mkdir()
    stub.touch()
    require(sum(line.startswith('--- ') for line in diff) == 3 and
            not any(line.startswith('-') and not line.startswith('--- ') for line in diff),
            'expected additions in three files')
    with (dest / 'probe.diff').open('x') as out:
        out.writelines(diff)


if __name__ == '__main__':
    prepare()
