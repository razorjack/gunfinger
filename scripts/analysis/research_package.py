"""Export pinned research sources or check an unpacked directory without Git."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import window_package as window

BASE = 'ab21f06d623988c878e6eda185a9f25d304195b5'
SOURCES = {'v2': window.REVISIONS['v2'], 'v3': window.REVISIONS['v3'],
           'current': BASE, 'reader': BASE}
PINS = {
    'v2': 'a803dfc9d9d794a2cd635f954c65d8f944cab628b797f37a0598f52ca9a5eaed',
    'v3': '08fa979c4126c8e2af7b2c55b0a1dea94912d4b77b789d18157fff8c3da9d417',
    'current': 'a68409f585058a42ceef353283b917a5be768ad5bf8bf9c23951b51ecb740998',
    'reader': '9d7394e904fec237ebe0ff3096d7b9316f6437d07bdc7f708f021deb45326439',
}
CONTENTS = 'contents.json'
AGGREGATE = 'docs/experiments/data/0803-risk-curves.json'
AGGREGATE_SHA = 'e3ed753796c625aea533fd15c1efb2193fc662fe7e50af45ac7f0dabf8e720fa'
RECIPE = 'docs/publication/unmixdb-window-test.md'


def reader_sources():
    modules = [name for name in window.MODULES if not name.startswith('test_')]
    modules += window.PAIRED + ['test_unmixdb_window', 'engine_weights', 'check_engine_weights',
                                'test_engine_weights']
    for name in modules:
        yield f'scripts/analysis/{name}.py'
    for name in ('check_results.py', 'window_results.py', 'test_check_results.py',
                 'draft.md', 'methods.md', 'engines.md', 'figures/engine-weights.json',
                 'check_engines.py', 'test_check_engines.py'):
        yield 'docs/publication/paper/' + name
    yield RECIPE
    for name in ('counts', 'weights'):
        yield f'docs/research/2026-12-27-engine-{name}.csv'


def prepare(name, data):
    data = window.substitute(name, data)
    if name == 'scripts/analysis/reproduce_public.py':
        old = b"revision=first('git', 'rev-parse', 'HEAD')"
        new = b"revision='sha256:' + hashlib.sha256((ROOT / 'contents.json').read_bytes()).hexdigest()"
        if data.count(old) != 1:
            raise ValueError('unexpected provenance lookup')
        return data.replace(old, new)
    if name == 'scripts/analysis/check_paired_starts.py':
        old = b"re.fullmatch('[0-9a-f]{40}', info['revision'])"
        if data.count(old) != 1:
            raise ValueError('unexpected reader provenance check')
        pins = {'lines-chains-v2': ['sha256:' + PINS['v2']],
                'lines-chains-v3': ['sha256:' + PINS[role] for role in ('v3', 'current')]}
        declaration = f'PACKAGE_REVISIONS = {pins!r}\n'.encode()
        return data.replace(b'def inputs(', declaration + b'\n\ndef inputs(').replace(
            old, b"info['revision'] in PACKAGE_REVISIONS[version]")
    fixtures = {'scripts/analysis/test_check_paired_starts.py': ('check', 'actual'),
                'docs/publication/paper/test_check_results.py': ('check.starts', 'version')}
    if name in fixtures:
        module, version = fixtures[name]
        old = b"revision='a' * 40"
        if data.count(old) != 1:
            raise ValueError('unexpected reader fixture revision')
        new = f'revision={module}.PACKAGE_REVISIONS[{module}.VERSIONS[{version}]][0]'
        return data.replace(old, new.encode())
    if name.startswith('docs/publication/paper/') and name.endswith('.md'):
        # Match the site renderer. Internal source notes are outside the reader checks.
        article = re.sub(rb'<!--.*?-->', b'', data, flags=re.DOTALL)
        if b'<!--' in article or b'-->' in article:
            raise ValueError('incomplete article comment')
        return article
    if name == RECIPE:
        # The checker needs only the version table. Leave checkout instructions behind.
        header = b'| Check | Original v2 | Corrected v3 |'
        _, rows = data.split(header)
        return b'## Which matcher produced the numbers?\n\n' + header + rows.split(b'\n\n')[0] + b'\n'
    return data


def export(role, root):
    if role == 'reader':
        names = reader_sources()
    else:
        # Keep the paired check in the reader, which pins the completed runner packages.
        paired = {f'scripts/analysis/{module}.py' for module in window.PAIRED}
        names = set(window.sources(role)) - paired
    files = window.write_sources(SOURCES[role], names, root, prepare)
    record = dict(package=role, files=files)
    (root / CONTENTS).write_text(json.dumps(record, sort_keys=True, indent=2) + '\n')


def verify(role, root, aggregate=False):
    modes = window.inventory(root)
    if modes.pop(CONTENTS, None) != '100644':
        raise ValueError('missing or executable manifest')
    raw = (root / CONTENTS).read_bytes()
    if sha256(raw).hexdigest() != PINS[role]:
        raise ValueError('wrong package or manifest')
    files = json.loads(raw)['files']
    if aggregate:
        if role != 'reader':
            raise ValueError('only the reader uses an external aggregate')
        files[AGGREGATE] = ['100644', AGGREGATE_SHA]
    if modes.keys() != files.keys():
        raise ValueError('missing or unexpected files')
    for name, (mode, digest) in files.items():
        if modes[name] != mode or sha256((root / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f'changed file: {name}')


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('action', choices=['export', 'verify'])
    parser.add_argument('role', choices=SOURCES)
    parser.add_argument('directory', type=Path)
    parser.add_argument('--with-aggregate', action='store_true', help='verify local reader input too')
    args = parser.parse_args()
    if args.action == 'export':
        if args.with_aggregate:
            parser.error('the aggregate must stay outside the export')
        export(args.role, args.directory)
    verify(args.role, args.directory, args.with_aggregate)
    print(args.role, 'manifest SHA-256', PINS[args.role])


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(f'Research package check failed: {error}. Check the role and use a fresh directory.')
