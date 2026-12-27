"""Only synthetic archives and subprocesses."""

import io
from pathlib import Path
import stat
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import reproduce_public as rp


def archive(name, mode=stat.S_IFREG):
    data = io.BytesIO()
    with zipfile.ZipFile(data, 'w') as z:
        entry = zipfile.ZipInfo(name)
        entry.external_attr = mode << 16
        z.writestr(entry, b'fixture')
    data.seek(0)
    return data


class Repeat(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        capacity = patch.object(rp, 'require_space')
        capacity.start()
        self.addCleanup(capacity.stop)
        self.root = Path(tmp.name)
        self.out = self.root / 'new output'
        self.folder = 'mixotic-set044-excerpts'
        self.name = self.folder + '.zip'
        self.data = archive(self.folder + '/refsongs/a.mp3').getvalue()
        self.pin = {'044': (len(self.data), rp.digest(io.BytesIO(self.data)))}

    def test_local_never_fetches(self):
        self.out.mkdir()
        (self.root / self.name).write_bytes(self.data)
        with patch.object(rp, 'ARCHIVES', self.pin), patch.object(rp.urllib.request, 'urlopen') as get:
            self.assertEqual(rp.prepare(self.out, self.root), ['--set', self.folder])
            get.assert_not_called()
        self.assertEqual((self.out / self.folder / 'refsongs/a.mp3').read_bytes(), b'fixture')

    def test_fetch_pinned_url(self):
        self.out.mkdir()
        with patch.object(rp, 'ARCHIVES', self.pin), patch.object(
                rp.urllib.request, 'urlopen', return_value=io.BytesIO(self.data)) as get:
            rp.prepare(self.out, None)
            get.assert_called_once_with(
                f'https://zenodo.org/records/1422385/files/{self.name}?download=1', timeout=120)
        self.assertEqual((self.out / self.name).read_bytes(), self.data)

    def test_oversized_download(self):
        self.out.mkdir()
        response = io.BytesIO(self.data + b'extra')
        with patch.object(rp, 'ARCHIVES', self.pin), patch.object(
                rp.urllib.request, 'urlopen', return_value=response):
            with self.assertRaisesRegex(ValueError, 'exceeds'):
                rp.prepare(self.out, None)
        self.assertLessEqual((self.out / self.name).stat().st_size, len(self.data))

    def test_aggregate_mismatch_leaves_no_summary(self):
        def fake_run(out, *args):
            for name in ('score', 'rescues', 'aggregate'):
                (out / f'{name}.json').write_text('{"recordings": 116}')

        with patch.object(sys, 'argv', ['repeat', '--out', str(self.out), '--fetch']), \
                patch.object(rp, 'versions', return_value={'host': 'synthetic'}), \
                patch.object(rp, 'prepare'), patch.object(rp, 'run_recipe', fake_run):
            with self.assertRaisesRegex(ValueError, 'got 116, expected 117'):
                rp.main()
        self.assertFalse((self.out / 'summary.json').exists())

    def test_size_and_digest_before_extraction(self):
        with patch.object(rp, 'ARCHIVES', self.pin), patch.object(rp, 'extract') as extract:
            for data in (self.data[:-1], b'x' + self.data[1:]):
                (self.root / self.name).write_bytes(data)
                with self.assertRaisesRegex(ValueError, 'Zenodo'):
                    rp.prepare(self.out, self.root)
            extract.assert_not_called()

    def test_unflagged_utf8_preserves_combining_marks(self):
        raw = archive('set/abc').getvalue().replace(b'abc', 'a\u0308'.encode())
        rp.extract(io.BytesIO(raw), self.out, 'set')
        self.assertEqual((self.out / 'set/a\u0308').read_bytes(), b'fixture')

    def test_rejects_escape_and_links(self):
        for name in ('/absolute', 'other/file', 'set/../../outside', 'set/back\\slash'):
            with self.assertRaisesRegex(ValueError, 'unsafe'):
                rp.extract(archive(name), self.out, 'set')
        with self.assertRaisesRegex(ValueError, 'unsafe'):
            rp.extract(archive('set/file', stat.S_IFLNK), self.out, 'set')
        self.assertFalse(self.out.exists())

    def test_old_python_stops_before_creating_output(self):
        with patch.object(sys, 'argv', ['repeat', '--out', str(self.out), '--fetch']), \
                patch.object(sys, 'version_info', (3, 10)), patch.object(sys, 'stderr', io.StringIO()) as err:
            with self.assertRaises(SystemExit) as failure:
                rp.main()
            self.assertEqual(failure.exception.code, 2)
            self.assertIn('Python 3.11', err.getvalue())
        self.assertFalse(self.out.exists())

    def test_low_space_before_creating_output_or_downloading(self):
        with patch.object(sys, 'argv', ['repeat', '--out', str(self.out), '--fetch']), \
                patch.object(rp, 'require_space', side_effect=OSError('full')) as check, \
                patch.object(rp, 'prepare') as prepare:
            with self.assertRaisesRegex(OSError, 'full'):
                rp.main()
            check.assert_called_once_with(self.out, 10_000_000_000)
            prepare.assert_not_called()
        self.assertFalse(self.out.exists())

    def test_existing_directory_untouched(self):
        self.out.mkdir()
        with patch.object(sys, 'argv', ['repeat', '--out', str(self.out), '--fetch']):
            with self.assertRaises(FileExistsError):
                rp.main()
        self.assertFalse(list(self.out.iterdir()))

    def test_failed_stage_never_writes_summary(self):
        with patch.object(sys, 'argv', ['repeat', '--out', str(self.out), '--fetch']), \
                patch.object(rp, 'versions', return_value={'host': 'synthetic'}), patch.object(rp, 'prepare'), \
                patch.object(rp.subprocess, 'run') as command:
            command.return_value.returncode = 9
            with self.assertRaisesRegex(ValueError, 'Build exited 9'):
                rp.main()
            command.assert_called_once()
            self.assertIn('--locked', command.call_args.args[0])
            self.assertIn('--release', command.call_args.args[0])
        self.assertFalse((self.out / 'summary.json').exists())

    def test_decoder_mismatch_stops_before_index(self):
        self.out.mkdir()
        (self.out / 'Q').mkdir()
        (self.out / 'Q/digests.txt').write_text('different')
        with patch.object(rp.subprocess, 'run') as command, (self.out / 'log').open('w') as log:
            command.return_value.returncode = 0
            with self.assertRaisesRegex(ValueError, 'FFmpeg'):
                rp.run_recipe(self.out, [], '2', log, 'synthetic')
            self.assertEqual(command.call_count, 2)

    def test_mismatch_reports_both_values(self):
        with self.assertRaisesRegex(ValueError, 'strict: got 47, expected 48'):
            rp.check('strict', 47, 48)


class Matcher(unittest.TestCase):
    def test_source_disagreement_stops_before_build(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(rp, 'ROOT', Path(tmp)):
            search = Path(tmp) / 'crates/gunfinger-core/src/search.rs'
            search.parent.mkdir(parents=True)
            search.write_text('"lines-chains-v2 {}"')
            with self.assertRaisesRegex(ValueError, 'lines-chains-v3'):
                rp.versions()


if __name__ == '__main__':
    unittest.main()
