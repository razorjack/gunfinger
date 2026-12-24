"""Use disposable Git repositories and synthetic cache files only."""

import os
from pathlib import Path
import py_compile
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS / 'analysis'))
import space


def build(root):
    target = root / 'target'
    (target / 'release').mkdir(parents=True)
    (target / 'CACHEDIR.TAG').write_bytes(b'Signature: 8a477f597d28d172789f06886806bc55\n')
    binary = target / 'release/gunfinger'
    binary.write_bytes(b'fake build')
    return binary


class Space(unittest.TestCase):
    def test_checks_parent_and_stops_before_exec(self):
        with tempfile.TemporaryDirectory() as root:
            out = Path(root) / 'new/data'
            with patch.object(space.shutil, 'disk_usage') as usage, patch.object(os, 'execvp') as run:
                usage.return_value.free = 2**30 - 1
                with patch.object(sys, 'argv', ['space', '1', str(out), 'job', '--test']):
                    with self.assertRaisesRegex(OSError, 'bytes free'):
                        space.main()
                    usage.assert_called_once_with(Path(root).resolve())
                    self.assertFalse(out.exists())
                    run.assert_not_called()
                    usage.return_value.free += 1
                    space.main()
                    run.assert_called_once_with('job', ['job', '--test'])


@unittest.skipUnless(shutil.which('lsof'), 'requires lsof to verify inactivity')
class Retirement(unittest.TestCase):
    branch = 's42-test'

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        home = Path(tmp.name).resolve()
        self.env = dict(HOME=str(home), PATH=os.environ['PATH'])
        self.root = home / 'primary checkout'
        self.root.mkdir()
        self.worker = home / 'worker checkout'
        self.git('init')
        self.git('symbolic-ref', 'HEAD', 'refs/heads/master')
        self.git('config', 'user.name', 'Test')
        self.git('config', 'user.email', 'test@example.invalid')
        (self.root / '.gitignore').write_text('target/\nwork/\n__pycache__/\n*.ignored\n')
        (self.root / 'scripts/analysis').mkdir(parents=True)
        for name in ('session-storage.py', 'analysis/session_artifacts.py'):
            shutil.copyfile(SCRIPTS / name, self.root / 'scripts' / name)
        self.git('add', '.gitignore', 'scripts')
        self.git('commit', '-m', 'base')
        self.git('worktree', 'add', '-b', self.branch, str(self.worker))
        (self.worker / 'tracked').write_text('finished')
        self.git('add', 'tracked', cwd=self.worker)
        self.git('commit', '-m', 'worker', cwd=self.worker)
        self.head = self.git('rev-parse', self.branch).strip()
        self.session = self.root / 'work/s42'
        self.session.mkdir(parents=True)
        self.done = self.session / 'WORK-DONE'
        self.done.write_text(self.head + '\n')
        self.binary = build(self.worker)
        self.scratch = build(self.session / 'repeat')

    def git(self, *args, cwd=None):
        result = subprocess.run(['git', *args], cwd=cwd or self.root, env=self.env,
                                text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def storage(self, *args, ok=True):
        result = subprocess.run([sys.executable, '-B', 'scripts/session-storage.py', *args],
                                cwd=self.root, env=self.env, text=True, capture_output=True)
        self.assertEqual(result.returncode == 0, ok, result.stderr + result.stdout)
        return result.stdout + result.stderr

    def kept(self, reason):
        message = self.storage('cleanup', '--branch', self.branch, '--apply', ok=False)
        self.assertIn(reason, message)
        self.assertTrue(self.binary.exists())
        self.assertTrue(self.scratch.exists())

    def test_fast_forward_hook_removes_only_the_signed_off_checkout(self):
        self.storage('ready', self.branch, self.head)
        self.git('merge', '--ff-only', self.branch)
        self.assertFalse(self.worker.exists())
        self.assertFalse(self.scratch.exists())
        self.assertEqual(self.git('rev-parse', self.branch).strip(), self.head)
        self.assertEqual(self.done.read_text().strip(), self.head)

    def test_later_merge_commit_rechecks_activity(self):
        self.storage('ready', self.branch, self.head)
        self.git('merge', '--no-ff', '--no-commit', self.branch)
        self.assertTrue(self.worker.exists())
        (self.session / 'ACTIVE').touch()
        self.git('commit', '-m', 'integrate')
        self.assertTrue(self.worker.exists())
        (self.session / 'ACTIVE').unlink()
        self.storage('after-merge')
        self.assertFalse(self.worker.exists())

    def test_merge_commit_hook(self):
        self.storage('ready', self.branch, self.head)
        self.git('merge', '--no-ff', '--no-commit', self.branch)
        self.git('commit', '-m', 'integrate')
        self.assertFalse(self.worker.exists())

    def test_dry_run_then_retrospective_cleanup_preserves_evidence(self):
        self.git('merge', '--ff-only', self.branch)
        py_compile.compile(str(self.worker / 'scripts/analysis/session_artifacts.py'), doraise=True)
        files = ['reports/data.json', 'renders/mix.wav', 'logs/run.log', 'tmp/unknown',
                 'w/indexes/library-other.index', 'w/indexes/library-nas-dnb-peaks.index',
                 '../bin/final', '../peaks/original', '../s43/target/important']
        for name in files:
            path = self.session / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b'keep')
        index = self.session / 'w/indexes/library-peaks.index'
        index.write_bytes(b'GFINDEX\0fixture')
        self.assertIn('Dry run: 1', self.storage('cleanup'))
        self.assertIn('Would remove', self.storage('cleanup', '--dry-run'))
        self.assertIn('Applied: 0', self.storage('cleanup', '--through', '41', '--apply'))
        self.assertTrue(self.binary.exists())
        self.assertTrue(self.scratch.exists())
        self.assertIn('Applied: 1', self.storage('cleanup', '--through', '42', '--apply'))
        self.assertFalse(self.worker.exists())
        self.assertFalse(self.scratch.exists())
        self.assertFalse(index.exists())
        for name in files:
            self.assertEqual((self.session / name).read_bytes(), b'keep')
        self.assertIn('Applied: 0', self.storage('cleanup', '--through', '42', '--apply'))

    def test_unmerged_locked_or_open(self):
        self.kept('not verified merged')
        self.git('merge', '--ff-only', self.branch)
        self.git('worktree', 'lock', str(self.worker))
        self.kept('locked')
        self.git('worktree', 'unlock', str(self.worker))
        with self.scratch.open('rb'):
            self.kept('in use')
        with self.binary.open('rb'):
            self.kept('in use')

    def test_legacy_requires_an_explicit_reviewed_head(self):
        self.git('merge', '--ff-only', self.branch)
        self.done.write_text('0' * 40)
        self.kept('differs')
        self.done.unlink()
        self.kept('no matching')
        args = ['cleanup', '--branch', self.branch, '--apply', '--reviewed-head']
        self.storage(*args, 'wrong', ok=False)
        self.assertTrue(self.worker.exists())
        self.storage(*args, self.head)
        self.assertFalse(self.worker.exists())
        self.assertTrue(self.scratch.exists())

    def test_ignored_untracked_modified_staged_and_hidden(self):
        self.git('merge', '--ff-only', self.branch)
        for name, reason in [('a.ignored', 'other local'), ('notes', 'untracked'),
                             ('target/debug/me.txt', 'unexpected build')]:
            path = self.worker / name
            path.parent.mkdir(exist_ok=True)
            path.touch()
            self.kept(reason)
            path.unlink()
        (self.worker / 'tracked').write_text('edit')
        self.kept('changes')
        self.git('update-index', '--assume-unchanged', 'tracked', cwd=self.worker)
        self.kept('hidden index')
        self.git('update-index', '--no-assume-unchanged', 'tracked', cwd=self.worker)
        self.git('add', 'tracked', cwd=self.worker)
        self.kept('changes')

    def test_symlinks_and_active_scratch(self):
        self.git('merge', '--ff-only', self.branch)
        link = self.session / 'w'
        link.symlink_to(self.worker)
        self.kept('link')
        link.unlink()
        (self.session / 'ACTIVE').touch()
        self.kept('active session')
        (self.session / 'ACTIVE').unlink()
        self.binary.unlink()
        self.binary.symlink_to(self.scratch)
        self.kept('link')

    def test_preserves_existing_hooks_and_refuses_unscoped_apply(self):
        path = self.root / '.git/hooks/post-merge'
        path.write_text('custom')
        self.assertIn('will not replace', self.storage('ready', self.branch, self.head, ok=False))
        self.assertEqual(path.read_text(), 'custom')
        self.assertFalse((path.parent / 'post-commit').exists())
        self.storage('cleanup', '--apply', ok=False)

    def test_cancel_before_resuming(self):
        self.storage('ready', self.branch, self.head)
        self.storage('cancel', self.branch)
        self.git('merge', '--ff-only', self.branch)
        self.assertTrue(self.worker.exists())

    def test_scratch_without_a_checkout(self):
        self.git('merge', '--ff-only', self.branch)
        self.storage('cleanup', '--scratch', '42', '--apply', ok=False)
        self.git('worktree', 'remove', str(self.worker))
        self.assertIn('Would remove', self.storage('cleanup', '--scratch', '42'))
        self.assertTrue(self.scratch.exists())
        self.storage('cleanup', '--scratch', '42', '--apply')
        self.assertFalse(self.scratch.exists())
        self.assertIn('0 cache files', self.storage('cleanup', '--scratch', '42'))

    def test_old_scratch_needs_a_matching_session_record(self):
        self.git('merge', '--ff-only', self.branch)
        self.git('worktree', 'remove', str(self.worker))
        self.done.unlink()
        args = ['cleanup', '--scratch', '42', '--apply', '--reviewed-head']
        self.storage(*args, self.head, ok=False)
        self.assertTrue(self.scratch.exists())
        (self.root / 'docs').mkdir()
        (self.root / 'docs/brief-42.md').touch()
        self.git('add', 'docs/brief-42.md')
        self.git('commit', '-m', 'record session')
        self.storage(*args, self.git('rev-parse', 'HEAD').strip())
        self.assertFalse(self.scratch.exists())

    def test_batch_removes_two_completed_workers(self):
        self.git('merge', '--ff-only', self.branch)
        peer = self.root.parent / 'peer'
        self.git('worktree', 'add', '-b', 's43-peer', str(peer))
        (self.root / 'work/s43').mkdir()
        (self.root / 'work/s43/WORK-DONE').write_text(self.head)
        self.assertIn('Applied: 2', self.storage('cleanup', '--through', '43', '--apply'))
        self.assertFalse(self.worker.exists())
        self.assertFalse(peer.exists())

    def test_batch_keeps_detached_and_unmarked_trees(self):
        self.git('merge', '--ff-only', self.branch)
        peer = self.root.parent / 'peer'
        detached = self.root.parent / 'detached'
        self.git('worktree', 'add', '-b', 's43-peer', str(peer))
        self.git('worktree', 'add', '--detach', str(detached))
        self.assertIn('Applied: 1', self.storage('cleanup', '--through', '43', '--apply'))
        self.assertTrue(detached.exists())
        self.assertTrue(peer.exists())
        (self.root / 'work/s43').mkdir()
        (self.root / 'work/s43/WORK-DONE').write_text(self.head)
        self.assertIn('Applied: 1', self.storage('cleanup', '--through', '43', '--apply'))
        self.assertFalse(peer.exists())
        self.assertTrue(detached.exists())

    def test_new_ignored_file_after_signoff(self):
        self.storage('ready', self.branch, self.head)
        (self.worker / 'saved.ignored').write_text('precious')
        self.git('merge', '--ff-only', self.branch)
        self.assertTrue(self.worker.exists())
        self.assertTrue(self.scratch.exists())

    def test_no_signoff_for_another_revision(self):
        self.storage('ready', self.branch, self.head)
        self.git('commit', '--allow-empty', '-m', 'later', cwd=self.worker)
        self.git('merge', '--ff-only', self.branch)
        self.assertTrue(self.worker.exists())
        self.assertTrue(self.scratch.exists())


if __name__ == '__main__':
    unittest.main()
