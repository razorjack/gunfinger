from hashlib import sha256
import json
import os
from pathlib import Path
import runpy
import tempfile
import unittest
from unittest.mock import patch

import research_package as package


class Archive(unittest.TestCase):
    def setUp(self):
        temp = self.enterContext(tempfile.TemporaryDirectory())
        self.root = Path(temp) / 'reader'
        self.root.mkdir()
        self.source = self.root / 'reader.py'
        self.source.write_bytes(b'code')
        self.record = self.root / package.CONTENTS
        files = {'reader.py': ['100644', sha256(b'code').hexdigest()]}
        self.record.write_text(json.dumps(dict(package='reader', files=files)))
        pin = sha256(self.record.read_bytes()).hexdigest()
        self.enterContext(patch.dict(package.PINS, reader=pin, v2='other'))
        package.verify('reader', self.root)

    def test_role_and_changed_manifest(self):
        with self.assertRaisesRegex(ValueError, 'wrong package'):
            package.verify('v2', self.root)
        self.source.write_bytes(b'edit')
        with self.assertRaisesRegex(ValueError, 'changed file'):
            package.verify('reader', self.root)
        self.record.write_text(self.record.read_text().replace(
            sha256(b'code').hexdigest(), sha256(b'edit').hexdigest()))
        with self.assertRaisesRegex(ValueError, 'manifest'):
            package.verify('reader', self.root)

    def test_missing_dependency_or_metadata(self):
        (self.root / '.git').mkdir()
        with self.assertRaises(ValueError):
            package.verify('reader', self.root)
        (self.root / '.git').rmdir()
        self.source.unlink()
        with self.assertRaisesRegex(ValueError, 'missing'):
            package.verify('reader', self.root)

    def test_mode_and_links(self):
        self.source.chmod(0o610)
        with self.assertRaisesRegex(ValueError, 'owner execute'):
            package.verify('reader', self.root)
        self.source.chmod(0o700)
        with self.assertRaises(ValueError):
            package.verify('reader', self.root)
        self.source.chmod(0o600)
        outside = self.root.parent / 'copy'
        os.link(self.source, outside)
        with self.assertRaises(ValueError):
            package.verify('reader', self.root)
        self.source.unlink()
        self.source.symlink_to(outside)
        with self.assertRaises(ValueError):
            package.verify('reader', self.root)

    def test_separate_aggregate(self):
        with self.assertRaisesRegex(ValueError, 'missing'):
            package.verify('reader', self.root, aggregate=True)
        data = self.root / package.AGGREGATE
        data.parent.mkdir(parents=True)
        data.write_bytes(b'counts')
        with self.assertRaises(ValueError):
            package.verify('reader', self.root)
        with self.assertRaisesRegex(ValueError, 'changed file'):
            package.verify('reader', self.root, aggregate=True)
        with patch.object(package, 'AGGREGATE_SHA', sha256(b'counts').hexdigest()):
            package.verify('reader', self.root, aggregate=True)


class Transformations(unittest.TestCase):
    def test_only_one_revision_lookup(self):
        name = 'scripts/analysis/reproduce_public.py'
        lookup = b"revision=first('git', 'rev-parse', 'HEAD')"
        for wrong in (b'', lookup * 2):
            with self.assertRaises(ValueError):
                package.prepare(name, wrong)
        line = package.prepare(name, b'info = dict(' + lookup + b', host=host)')
        self.assertNotIn(b'git', line)
        self.assertIn(b'contents.json', line)
        self.assertTrue(line.endswith(b', host=host)'))

    def test_article_includes_only_visible_text(self):
        article = 'docs/publication/paper/draft.md'
        text = b'A<!-- one --> B<!-- second\nline -->.'
        self.assertEqual(package.prepare(article, text), b'A B.')
        for fragment in (b'<!-- start', b'end -->'):
            with self.assertRaises(ValueError):
                package.prepare(article, fragment)

    def test_table_only(self):
        table = b'| Check | Original v2 | Corrected v3 |\n| a | b | c |'
        result = package.prepare(package.RECIPE, b'before\n' + table + b'\n\nafter')
        self.assertEqual(result, b'## Which matcher produced the numbers?\n\n' + table + b'\n')
        self.assertNotIn(package.AGGREGATE, package.reader_sources())

    def test_reader_binds_digests_to_matcher_before_reading_score(self):
        name = 'scripts/analysis/check_paired_starts.py'
        original = (Path(__file__).parent / Path(name).name).read_bytes()
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        script = root / Path(name).name
        script.write_bytes(package.prepare(name, original))
        inputs = runpy.run_path(str(script))['inputs']
        (root / 'control').mkdir()
        info = root / 'control/versions.json'
        for matcher in ('lines-chains-v2', 'lines-chains-v3'):
            info.write_text(json.dumps(dict(revision='a' * 40, matching=matcher)))
            with self.assertRaisesRegex(ValueError, 'wrong matcher'):
                inputs(root, matcher)
            for role, digest in package.PINS.items():
                with self.subTest(matcher=matcher, role=role):
                    info.write_text(json.dumps(dict(revision='sha256:' + digest, matching=matcher)))
                    expected = ('v2',) if matcher == 'lines-chains-v2' else ('v3', 'current')
                    if role in expected:
                        with self.assertRaises(FileNotFoundError):
                            inputs(root, matcher)
                    else:
                        with self.assertRaisesRegex(ValueError, 'wrong matcher'):
                            inputs(root, matcher)
