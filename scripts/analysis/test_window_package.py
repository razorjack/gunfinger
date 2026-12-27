from hashlib import sha256
import os
import re
from pathlib import Path
import tempfile
import tomllib
import unittest
from unittest.mock import patch

import reproduce_mixing as reference
import window_package as package


class Recipe(unittest.TestCase):
    def test_offline_toolchain(self):
        repo = Path(__file__).resolve().parents[2]
        toolchain = tomllib.loads((repo / 'rust-toolchain.toml').read_text())['toolchain']
        recipe = (repo / 'docs/publication/unmixdb-window-test.md').read_text()
        command = f"rustup component add --toolchain {toolchain['channel']} " + ' '.join(toolchain['components'])
        self.assertIn(command, re.findall(r'`(rustup component add [^`]+)`', recipe))

    def test_digest_order(self):
        recipe = (Path(__file__).resolve().parents[2] / 'docs/publication/unmixdb-window-test.md').read_text()
        extension = recipe.split('## Repeat both studies offline')[1].split('## Check paired starts')[0]
        control = recipe.split('## Can the original entries suffice?')[1].split('## Threshold transfer')[0]
        corrected, original = reference.recipe.CURRENT, reference.recipe.ORIGINAL
        versions = (corrected, original)
        self.assertEqual(re.findall(r'`([0-9a-f]{64})`', extension),
                         [reference.PINS[v][index] for index in (1, 2) for v in versions])
        self.assertEqual(re.findall(r'`([0-9a-f]{64})`', control),
                         [reference.recipe.REFERENCES[v].score for v in versions])


class Packages(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name).resolve() / 'archive'
        self.root.mkdir()
        self.source = self.root / 'item'
        self.source.write_bytes(b'code')
        self.record = self.root / package.MANIFEST
        self.record.write_bytes(package.manifest('v2', {'item': ['100644', sha256(b'code').hexdigest()]}))
        pin = sha256(self.record.read_bytes()).hexdigest()
        self.enterContext(patch.dict(package.MANIFESTS, v2=pin))
        self.enterContext(patch.object(package, 'sources', return_value=['item']))

    def reject(self, version='v2', fixture=False):
        with self.assertRaises(ValueError):
            package.verify(version, self.root, fixture)

    def test_incomplete_or_extra(self):
        package.verify('v2', self.root)
        self.source.unlink()
        self.reject()
        self.source.write_bytes(b'code')
        (self.root / '.extra').mkdir()
        self.reject()

    def test_version_and_manifest(self):
        self.reject('v3')
        self.record.write_bytes(self.record.read_bytes().replace(b'v2', b'v3'))
        self.reject()

    def test_stale_content_or_mode(self):
        self.source.write_bytes(b'edit')
        self.reject()
        self.source.write_bytes(b'code')
        self.source.chmod(0o700)
        self.reject()

    def test_linked_source(self):
        other = self.root.parent / 'other'
        self.source.rename(other)
        self.source.symlink_to(other)
        self.reject()
        self.source.unlink()
        self.source.hardlink_to(other)
        self.reject()

    def test_duplicate_or_changed_substitution(self):
        spec = (1, 1, sha256(b'old\n').hexdigest(), b'new\n')
        with patch.dict(package.REPLACEMENTS, item=spec):
            self.assertEqual(package.substitute('item', b'old\n'), b'new\n')
            for data in (b'old\nold\n', b'wrong\n', b''):
                with self.assertRaises(ValueError):
                    package.substitute('item', data)

    def test_enclosing_repository_is_not_the_fixture(self):
        parent = self.root.parent
        package.git(parent, 'init')
        with patch.dict(os.environ, GIT_DIR=str(parent / '.git')):
            self.reject(fixture=True)
            package.attach('v2', self.root)
            self.reject()
            self.assertEqual(package.git(parent, 'ls-files'), b'')
            package.git(self.root, 'remote', 'add', 'unexpected', str(parent))
            self.reject(fixture=True)

    def test_hard_linked_metadata(self):
        package.attach('v2', self.root)
        (self.root.parent / 'shared').hardlink_to(self.root / '.git' / 'HEAD')
        self.reject(fixture=True)

    def test_external_metadata(self):
        package.attach('v2', self.root)
        for name in ('commondir', 'objects/info/alternates'):
            marker = self.root / '.git' / name
            marker.write_text(str(self.root.parent))
            self.reject(fixture=True)
            marker.unlink()
        objects = self.root / '.git/objects'
        other = self.root.parent / 'objects'
        objects.rename(other)
        objects.symlink_to(other, target_is_directory=True)
        self.reject(fixture=True)

    def test_skipped_worktree_change_does_not_hide_wrong_commit(self):
        package.attach('v2', self.root)
        self.source.write_bytes(b'edit')
        package.git(self.root, '-c', 'user.name=Fixture', '-c', 'user.email=test@example.invalid',
                    'commit', '-am', 'Different source')
        package.git(self.root, 'update-index', '--skip-worktree', 'item')
        self.source.write_bytes(b'code')
        self.reject(fixture=True)
