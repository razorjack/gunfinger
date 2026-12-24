"""Recognise regenerable Gunfinger files. Unrecognised content stays put."""

from importlib.util import MAGIC_NUMBER
import os
from pathlib import Path
import re
import stat


class Keep(Exception):
    """The candidate cannot safely be removed."""


def plain(path, directory=False):
    info = path.lstat()
    expected = stat.S_ISDIR if directory else stat.S_ISREG
    if not expected(info.st_mode) or (directory and path.is_mount()):
        raise Keep(f'link, mount or special file: {path}')
    return info


def child(parent, name):
    path = parent / name
    if not os.path.lexists(path):
        return None
    plain(path, directory=True)
    if os.path.lexists(path / '.git'):
        raise Keep(f'nested repository: {path}')
    return path


# Cargo puts the CLI and codec tests' synthetic fixtures in CARGO_TARGET_TMPDIR.
# Do not treat arbitrary audio, reports or user caches as test output.
TESTS = set('''codecs stalls unindexed track-length left-out under saved-index gaps
invalid-ignore batch end-to-end key-lock store-only ignore default-tracklist
under-workers damaged-file prune two-libraries gap-estimate key-lock-over-gaps'''.split())
TESTS.update(('fresh shell', 'custom settings', 'missing library'))
FIXTURE = re.compile(
    r'[0-9a-f]{16}\.(peaks|tags|skip)|(?:My Peaks|old-peaks|peaks|stick)-[0-9a-f]{16}\.index(?:\.7\.partial)?'
    r'|(?:[1-7a-e]|copy-of-a|first|last|late|loop|mix|mp3|plain|second|set|tone)\.wav'
    r'|(?:a|b|long-tone|other|rip|tone|upload)\.flac|(?:covered|cut|whole|tone)\.m4a'
    r'|(?:covered|damaged|tagged|tone)\.mp3|tone\.opus|cover\.png|\.gunfingerignore'
    r'|(?:first|mix|report|second)\.json|library\.txt|(?:other|second)\.toml'
)
PROFILE = r'(?:(?:aarch64-apple-darwin|x86_64-unknown-linux-gnu)/)?(?:debug|release)/'
BUILD_FILE = re.compile(PROFILE + r'(?:'
    r'\.cargo-(?:artifact-|build-)?lock|(?:gunfinger(?:-eval)?|libgunfinger_core\.rlib)(?:\.d)?'
    r'|libgunfinger_core\.d'
    r'|deps/(?:lib)?[\w-]+-[0-9a-f]{16}(?:\.(?:d|rlib|rmeta|so|dylib|[\w.]+\.o))?'
    r'|\.fingerprint/[\w-]+-[0-9a-f]{16}/(?:invoked\.timestamp|(?:dep-|output-)?'
    r'(?:lib|bin|test-bin|test-integration-test|test-lib|build-script|run-build-script)-[\w-]+(?:\.json)?)'
    r'|build/[\w-]+-[0-9a-f]{16}/(?:out/private\.rs|invoked\.timestamp|output|root-output|stderr'
    r'|build-script-build|build_script_build-[0-9a-f]{16}(?:\.d)?)'
    r'|incremental/[\w-]+/s-[\w-]+(?:\.lock|/[\w-]+(?:\.part|\.pre-lto)?\.(?:o|bin|bc|rmeta))'
    r')')


def generated(relative):
    if relative.parts[0] == 'tmp':
        return len(relative.parts) >= 3 and relative.parts[1] in TESTS and FIXTURE.fullmatch(relative.name)
    return (relative.as_posix() in ('CACHEDIR.TAG', '.rustc_info.json',
                                    'aarch64-apple-darwin/CACHEDIR.TAG',
                                    'x86_64-unknown-linux-gnu/CACHEDIR.TAG')
            or BUILD_FILE.fullmatch(relative.as_posix()))


def cargo_files(root):
    tag = root / 'CACHEDIR.TAG'
    plain(tag)
    with tag.open('rb') as stream:
        if stream.read(43) != b'Signature: 8a477f597d28d172789f06886806bc55':
            raise Keep(f'unrecognised Cargo cache: {root}')
    files = []

    def visit(directory):
        with os.scandir(directory) as entries:
            for entry in entries:
                path = Path(entry.path)
                if entry.is_dir(follow_symlinks=False):
                    plain(path, directory=True)
                    if entry.name == '.git':
                        raise Keep(f'nested repository: {root}')
                    visit(path)
                else:
                    info = plain(path)
                    if not generated(path.relative_to(root)):
                        raise Keep(f'unexpected build file: {path}')
                    files.append((path, info))
    visit(root)
    return files


def bytecode(cache, *, keep_unknown=False):
    for path in cache.iterdir():
        info = plain(path)
        if re.fullmatch(r'\w+\.cpython-\d+\.pyc', path.name):
            source = cache.parent / (path.name.split('.')[0] + '.py')
            if keep_unknown and not source.is_file():
                continue
            plain(source)
            with path.open('rb') as stream:
                if stream.read(4) == MAGIC_NUMBER:
                    yield path, info
                    continue
        if not keep_unknown:
            raise Keep(f'unexpected file in bytecode cache: {path}')


def scratch_build(root):
    # Keep the cache tag so an interrupted cleanup can be repeated.
    for path, info in cargo_files(root):
        if path != root / 'CACHEDIR.TAG':
            yield path, info


def scratch_files(session):
    """Only session-local Cargo outputs, bytecode and private copies of saved indexes."""
    if not session:
        return
    for path in session.iterdir():
        if re.fullmatch(r'(?:target-[a-z0-9]+|[a-z]+-target)', path.name):
            plain(path, directory=True)
            yield from scratch_build(path)
    for name in ('', 'run', 'repeat', 'w', 'w262', 'w0', 'wc', 'wnas'):
        base = child(session, name) if name else session
        if not base:
            continue
        target = child(base, 'target')
        if target:
            yield from scratch_build(target)
        cache = child(base, '__pycache__')
        if cache:
            yield from bytecode(cache, keep_unknown=True)
        indexes = child(base, 'indexes')
        if indexes:
            for path in indexes.iterdir():
                if re.fullmatch(r'library-(?:other|today|peaks)\.index', path.name):
                    info = plain(path)
                    if info.st_nlink == 1:
                        with path.open('rb') as stream:
                            if stream.read(8) == b'GFINDEX\0':
                                yield path, info


def verify_file(path, old):
    current = plain(path)
    if (not os.path.samestat(old, current) or old.st_mtime_ns != current.st_mtime_ns
            or old.st_size != current.st_size):
        raise Keep(f'changed since inspection: {path}')


def remove_files(files):
    # Recheck the file and its parents. Never recursively delete a scratch directory.
    for path, old in files:
        verify_file(path, old)
        if path.resolve(strict=True) != path:
            raise Keep(f'changed since inspection: {path}')
        path.unlink()
