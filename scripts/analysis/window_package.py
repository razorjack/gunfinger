"""Assemble pinned local window study sources. Keep these rehearsal packages private."""

import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import stat
import subprocess
import sys

REVISIONS = {
    'v2': 'fdc117ce125a8c5d907a4333ccdfe8e9a039b95f',
    'v3': '35ba5311ad1c7884cefc6e65537514099ace20f5',
    'current': '4306e1ad886ce921dbf51f74f88809c3a1a0160f',
}
MANIFESTS = {
    'v2': '027625e1392133841455782ea1df60de16673fff0300cd1c123039149e59993f',
    'v3': '47b15d5ccfea6cb23af5ad4261dc52c57c1c5967f2be7344b2b724b647572560',
    'current': 'fad629217bc07352a1a3d88a698a2a1fc2288b9767ef768197eb188aae4f40d9',
}
MANIFEST = 'source.json'

# Exact workspace inputs shared by the three builds. New files require review.
CRATES = {
    'gunfinger': '''
        src/catalog.rs src/config.rs src/console.rs src/doctor.rs src/explain.rs src/export.rs
        src/export/credits.rs src/export/credits/grammar.rs src/export/credits/tests.rs src/gaps.rs
        src/identify.rs src/index.rs src/listen.rs src/main.rs src/names.rs src/output.rs
        src/playback.rs src/prune.rs src/report.rs src/review.rs src/stats.rs src/style.rs
        src/survey.rs src/table.rs src/timeline.rs src/under.rs tests/end_to_end.rs tests/startup.rs
        tests/support/mod.rs
    '''.split(),
    'gunfinger-core': '''
        src/confidence.rs src/decode.rs src/decode/watch.rs src/engine.rs src/gap_search.rs
        src/gaps.rs src/hash.rs src/index.rs src/index/saved.rs src/indexing.rs src/invariant.rs
        src/invariant/events.rs src/invariant/hash.rs src/invariant/index.rs src/invariant/lines.rs
        src/invariant/lines/oracle.rs src/invariant/probe.rs src/invariant/profile.rs
        src/invariant/transform.rs src/lib.rs src/library.rs src/library/ignore.rs src/parallel.rs
        src/peaks.rs src/plays.rs src/profile.rs src/repeats.rs src/residual.rs src/search.rs
        src/search/chains.rs src/search/lines.rs src/search/refine.rs src/search/refine/fit.rs
        src/spectrogram.rs src/speed.rs src/store.rs src/tags.rs src/timecode.rs tests/codecs.rs
        tests/stalls.rs
    '''.split(),
    'gunfinger-eval': '''
        src/audition.rs src/audition/answers.rs src/audition/audio.rs src/audition/breaks.rs
        src/audition/desktop.rs src/audition/detections.rs src/audition/effects.rs
        src/audition/folders.rs src/audition/http.rs src/audition/names.rs src/audition/pack.rs
        src/audition/parts.rs src/audition/placement.rs src/audition/schema.rs
        src/audition/server.rs src/audition/session.rs src/audition/shared.rs src/audition/web.rs
        src/audition/web/api.js src/audition/web/app.js src/audition/web/index.html
        src/audition/web/keys.js src/audition/web/lanes.js src/audition/web/player.js
        src/audition/web/queue.js src/audition/web/style.css src/audition/web/tests/fake-audio.mjs
        src/audition/web/tests/placement.test.mjs src/audition/web/tests/player.test.mjs
        src/audition/web/timeline.js src/audition/web/windows.js src/break_lines.rs
        src/break_search.rs src/calibrate.rs src/chain_windows.rs src/clusters.rs
        src/clusters/library_wide.rs src/commands.rs src/commands/clusters.rs
        src/commands/evaluation.rs src/commands/figures.rs src/commands/invariant.rs
        src/commands/invariant_scale.rs src/commands/library.rs src/commands/listening.rs
        src/commands/mixes.rs src/commands/pairs.rs src/commands/recall.rs
        src/commands/saved_reports.rs src/commands/shared.rs src/commands/sweep.rs
        src/counterexamples.rs src/digest.rs src/families.rs src/figure_data.rs src/files.rs
        src/fullest.rs src/gap_search.rs src/gaps.rs src/grid.rs src/harmonic.rs src/harness.rs
        src/hash_cost.rs src/holders.rs src/identifiability.rs src/invariant.rs
        src/invariant/front_end.rs src/invariant/in_place.rs src/invariant/ladder_count.rs
        src/invariant/lost_points.rs src/invariant/margin.rs src/invariant/scale.rs
        src/invariant/search_profile.rs src/invariant/specificity.rs src/invariant/survival.rs
        src/invariant/variant.rs src/ladder_evidence.rs src/ladder_grid.rs src/ladder_lines.rs
        src/library_map.rs src/loss.rs src/main.rs src/manifest.rs src/matching.rs src/memory.rs
        src/mixes.rs src/mixes/drops.rs src/mixes/external.rs src/mixes/residual.rs src/nas_panel.rs
        src/padding.rs src/pair.rs src/pair_review.rs src/parts.rs src/passages.rs src/pieces.rs
        src/platform.rs src/pool_breaks.rs src/positions.rs src/provenance.rs src/rarity.rs
        src/recall.rs src/regress.rs src/related.rs src/render.rs src/rescore.rs src/residual.rs
        src/rng.rs src/robust.rs src/scan.rs src/scoring.rs src/second_records.rs src/seconds.rs
        src/set_aside.rs src/shared.rs src/shared_mixes.rs src/stereo.rs src/storage.rs
        src/stretches.rs src/survival.rs src/sweep.rs src/synthetic.rs src/tempo.rs src/titles.rs
        src/verifier.rs src/verifier/pairs.rs src/versions.rs src/versions/compare.rs
        src/versions/line.rs
    '''.split(),
}
MODULES = '''
    space reproduce_public unmixdb_window_plays unmixdb_window_score public_rescues
    fixed_hit_replay unmixdb_truth equal_cost mix_pieces nas_panel query_ledger
    rule_candidates window_rule window_rules mixing_conditions mixing_score
    hit_sufficiency reproduce_mixing window_statistics
    test_reproduce_public test_unmixdb_window test_public_rescues test_fixed_hit_replay
    test_mixing_conditions test_hit_sufficiency test_window_statistics
'''.split()
PAIRED = '''
    window_repeat placement_stability check_paired_starts
    test_window_repeat test_placement_stability test_check_paired_starts
'''.split()


def sources(version):
    yield from ('Cargo.toml', 'Cargo.lock', 'rust-toolchain.toml', 'clippy.toml', 'scripts/check-public.sh')
    for crate, files in CRATES.items():
        for name in ['Cargo.toml', *files]:
            yield f'crates/{crate}/{name}'
    for module in MODULES:
        yield f'scripts/analysis/{module}.py'
    if version == 'current':
        yield 'crates/gunfinger-core/src/identify.rs'
        for module in PAIRED:
            yield f'scripts/analysis/{module}.py'


# Session 186. Bind each removed block without repeating its literals.
REPLACEMENTS = {
    'scripts/analysis/query_ledger.py': (
        56, 1, 'aa241fcd67064bef16ec34f03e2e5c1757f6f72d771d39bcc4d232737e94f425',
        b"ROOT = '/absent/research'\n"),
    'crates/gunfinger-eval/src/commands/listening.rs': (
        295, 1, '4b7e49d3458968e6d57b3b33a6fa48eedb77889c9465e5fa836abbe6a6aae83a',
        b'    #[arg(long, default_value = "/absent/library")]\n'),
    'crates/gunfinger-eval/src/titles.rs': (
        237, 5, 'c72e066517fa1bc875e755227c7db8722f69fbf926afc2adc802407c084d02c8',
        b'        panic!("private assertion unavailable in this source package");\n'),
}


def substitute(name, content):
    if name not in REPLACEMENTS:
        return content
    line, count, digest, replacement = REPLACEMENTS[name]
    lines = content.splitlines(keepends=True)
    block = b''.join(lines[line - 1:line - 1 + count])
    if sha256(block).hexdigest() != digest or content.count(block) != 1:
        raise ValueError(f'unexpected fixture source in {name}')
    return content.replace(block, replacement)


def git(root, *args):
    env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
    env.update(GIT_CONFIG_NOSYSTEM='1', GIT_CONFIG_GLOBAL=os.devnull, GIT_NO_REPLACE_OBJECTS='1',
               GIT_CEILING_DIRECTORIES=str(root.parent), GIT_TEMPLATE_DIR='',
               GIT_NO_LAZY_FETCH='1', GIT_ALLOW_PROTOCOL='')
    return subprocess.check_output(['git', '-C', root, *args], env=env)


def manifest(version, files):
    data = dict(source=REVISIONS[version], package=version, matcher='v2' if version == 'v2' else 'v3',
                substitutions=sorted(REPLACEMENTS), files=files)
    return (json.dumps(data, sort_keys=True, indent=2) + '\n').encode()


def write_sources(revision, names, root, transform=substitute):
    repo = Path(__file__).resolve().parents[2]
    root.mkdir()
    files = {}
    paths = sorted(names)
    entries = git(repo, 'ls-tree', '-z', revision, '--', *paths).split(b'\0')
    if len(entries) != len(paths) + 1:
        raise ValueError('incomplete source tree')
    for name, entry in zip(paths, entries):
        metadata, path = entry.split(b'\t')
        mode, kind, oid = metadata.split()
        if path != name.encode() or mode not in (b'100644', b'100755') or kind != b'blob':
            raise ValueError(f'expected regular Git source {name}')
        content = transform(name, git(repo, 'cat-file', 'blob', oid))
        dest = root / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(content)
        if mode == b'100755':
            dest.chmod(0o700)
        files[name] = [mode.decode(), sha256(content).hexdigest()]
    return files


def export(version, root):
    files = write_sources(REVISIONS[version], sources(version), root)
    (root / MANIFEST).write_bytes(manifest(version, files))
    verify(version, root)


def regular_file(path):
    info = path.lstat()
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        raise ValueError('expected regular, unlinked files')
    return info


def inventory(root, fixture=False):
    if root.is_symlink() or not root.is_dir():
        raise ValueError('expected a package directory')
    result = {}
    for folder, dirs, names in os.walk(root, onerror=raise_error):
        base = Path(folder)
        if fixture and base == root and '.git' in dirs and not (base / '.git').is_symlink():
            dirs.remove('.git')
        for child in dirs:
            if (base / child).is_symlink():
                raise ValueError('unexpected directory link')
        if not dirs and not names:
            raise ValueError('empty directory')
        for name in names:
            path = base / name
            info = regular_file(path)
            if info.st_mode & 0o011 and not info.st_mode & stat.S_IXUSR:
                raise ValueError('missing owner execute permission')
            result[path.relative_to(root).as_posix()] = '100755' if info.st_mode & 0o111 else '100644'
    return result


def raise_error(error):
    raise error


def standalone(root):
    metadata = root / '.git'
    if not metadata.is_dir() or metadata.is_symlink():
        raise ValueError('expected a local fixture')
    for folder, dirs, names in os.walk(metadata, onerror=raise_error):
        for name in dirs:
            if (Path(folder) / name).is_symlink():
                raise ValueError('linked fixture metadata')
        for name in names:
            regular_file(Path(folder) / name)
    if (metadata / 'commondir').exists() or (metadata / 'objects/info/alternates').exists():
        raise ValueError('external fixture metadata')
    if Path(git(root, 'rev-parse', '--show-toplevel').decode().strip()) != root.resolve():
        raise ValueError('unexpected fixture root')


def verify(version, root, fixture=False):
    modes = inventory(root, fixture)
    if modes.keys() != set(sources(version)) | {MANIFEST} or modes[MANIFEST] != '100644':
        raise ValueError('incomplete package or unexpected files')
    raw = (root / MANIFEST).read_bytes()
    if sha256(raw).hexdigest() != MANIFESTS[version]:
        raise ValueError('wrong package or stale manifest')
    files = json.loads(raw)['files']
    for name, (mode, digest) in files.items():
        if modes[name] != mode or sha256((root / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f'changed file: {name}')
    if fixture:
        standalone(root)
        if git(root, 'remote') or git(root, 'status', '--porcelain'):
            raise ValueError('expected clean local fixture')
        entries = git(root, 'ls-tree', '-rz', 'HEAD').split(b'\0')[:-1]
        if len(entries) != len(modes):
            raise ValueError('incomplete fixture commit')
        for entry in entries:
            metadata, path = entry.split(b'\t')
            mode, kind, oid = metadata.split()
            name = path.decode()
            if kind != b'blob' or mode.decode() != modes.get(name):
                raise ValueError('unexpected fixture entry')
            if git(root, 'cat-file', 'blob', oid) != (root / name).read_bytes():
                raise ValueError('changed fixture commit')
        head = git(root, 'rev-parse', 'HEAD').decode().strip()
        if head in REVISIONS.values():
            raise ValueError('expected distinct fixture revision')
        print('Fixture', head)
    print('Source', REVISIONS[version], 'manifest SHA-256', MANIFESTS[version])


def attach(version, root):
    verify(version, root)
    git(root, 'init')
    git(root, 'add', '--force', '--', MANIFEST, *sources(version))
    git(root, '-c', 'user.name=Local fixture', '-c', 'user.email=fixture@example.invalid',
        'commit', '-m', 'Identify the disposable research fixture')
    verify(version, root, fixture=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('action', choices=['export', 'verify', 'attach', 'check'])
    parser.add_argument('version', choices=REVISIONS)
    parser.add_argument('directory', type=Path)
    args = parser.parse_args()
    root = args.directory.absolute()
    if args.action == 'export':
        export(args.version, root)
    elif args.action == 'attach':
        attach(args.version, root)
    else:
        verify(args.version, root, args.action == 'check')


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(f'Package check failed: {error}. Use a fresh directory and the matching sources.')
