#!/usr/bin/env python3
"""Retire audited Gunfinger sessions in the primary master checkout."""

import argparse
import collections
import fcntl
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys

sys.dont_write_bytecode = True
from analysis.session_artifacts import (
    Keep, bytecode, cargo_files, child, plain, remove_files, scratch_files, verify_file,
)


ROOT = Path(__file__).resolve().parents[1]
SESSION = re.compile(r'refs/heads/s([1-9][0-9]*)-[\w.-]+')
# Hooks export the primary index and Git directory. Never use them in a worker.
ENV = {key: value for key, value in os.environ.items() if not key.startswith('GIT_')}
ENV.update(GIT_OPTIONAL_LOCKS='0', GIT_NO_REPLACE_OBJECTS='1')


def git(*args, cwd=ROOT):
    return subprocess.check_output(['git', *args], cwd=cwd, env=ENV)


def trees():
    result = []
    for record in git('worktree', 'list', '--porcelain', '-z').split(b'\0\0'):
        if record:
            fields = [os.fsdecode(line).partition(' ') for line in record.split(b'\0')]
            result.append({key: value for key, _, value in fields})
    return result


def active_paths():
    # Include cwd, mapped executables and open files of this user's other jobs.
    output = subprocess.check_output(
        ['lsof', '-nP', '-a', '-u', str(os.getuid()), '-F0n'], timeout=30)
    fields = (item.lstrip(b'\n') for item in output.split(b'\0'))
    paths = {field[1:] for field in fields if field.startswith(b'n/')}
    if os.getcwdb() not in paths:
        raise Keep('cannot verify open files with lsof')
    return paths


def idle(path, active):
    prefix = os.fsencode(path)
    if any(p == prefix or p.startswith(prefix + b'/') for p in active):
        raise Keep(f'in use: {path}')


def worker(tree, all_trees, active):
    path = Path(tree['worktree'])
    if 'locked' in tree or 'prunable' in tree or path.resolve(strict=True) != path:
        raise Keep('locked, missing or redirected checkout')
    plain(path, directory=True)
    if ROOT.is_relative_to(path) or path.is_relative_to(ROOT):
        raise Keep('overlaps the primary checkout')
    if any(Path(t['worktree']).is_relative_to(path) for t in all_trees if t != tree):
        raise Keep('contains another worktree')
    idle(path, active)
    plain(path / '.git')
    admin = Path(os.fsdecode(git('rev-parse', '--absolute-git-dir', cwd=path)).strip())
    if (admin.parent != ROOT / '.git/worktrees' or admin.resolve() != admin
            or Path((admin / 'gitdir').read_text().rstrip('\n')) != path / '.git'):
        raise Keep('unexpected worktree registration')
    if any(os.path.lexists(admin / name) for name in (
            'index.lock', 'locked', 'MERGE_HEAD', 'REBASE_HEAD', 'CHERRY_PICK_HEAD',
            'REVERT_HEAD', 'BISECT_START', 'rebase-apply', 'rebase-merge', 'sequencer')):
        raise Keep('Git operation or lock in progress')
    return path, admin


def clean_checkout(path):
    if git('status', '--porcelain=v1', '-z', '--untracked-files=normal',
           '--ignore-submodules=none', cwd=path):
        raise Keep('tracked or untracked changes')
    if any(entry and not entry.startswith(b'H ') for entry in
           git('ls-files', '-v', '-z', cwd=path).split(b'\0')):
        raise Keep('hidden index entries')
    # No exclude rules here. Git worktree remove silently discards ignored files.
    other = git('ls-files', '--others', '--directory', '--no-empty-directory', '-z', cwd=path)
    files = []
    for item in other.split(b'\0'):
        if item == b'target/':
            files.extend(cargo_files(child(path, 'target')))
        elif item == b'scripts/analysis/__pycache__/':
            files.extend(bytecode(child(path / 'scripts/analysis', '__pycache__')))
        elif item:
            raise Keep('other local files, including ignored files')
    return files


def scratch(number, head, active, reviewed=False):
    work = child(ROOT, 'work')
    session = child(work, 's' + number) if work else None
    if session:
        idle(session, active)
        if os.path.lexists(session / 'ACTIVE'):
            raise Keep('active session marker')
        marker = session / 'WORK-DONE'
        if os.path.lexists(marker):
            if plain(marker).st_size <= 66:
                value = marker.read_bytes().strip()
                if head is None and re.fullmatch(rb'[0-9a-f]{40}(?:[0-9a-f]{24})?', value):
                    git('merge-base', '--is-ancestor', value.decode(), 'refs/heads/master')
                    return session
                if head is not None and value == head.encode():
                    return session
            if not reviewed:
                raise Keep('completion marker differs from HEAD')
    if not reviewed:
        raise Keep('no matching completion marker')
    return session


def install_hooks():
    if subprocess.run(['git', 'config', '--get', 'core.hooksPath'], env=ENV,
                      cwd=ROOT, stdout=subprocess.DEVNULL).returncode != 1:
        raise Keep('custom hooksPath, use the manual cleanup command')
    hooks = ROOT / '.git/hooks'
    hooks.mkdir(exist_ok=True)
    plain(hooks, directory=True)
    program = shlex.quote(str(Path(__file__).resolve()))
    body = f'''#!/bin/sh
# Gunfinger session retirement. Only the primary checkout runs this.
[ "$PWD" = {shlex.quote(str(ROOT))} ] || exit 0
python3 -B {program} after-merge || echo 'Gunfinger cleanup deferred. Review the dry run.' >&2
'''
    paths = [hooks / name for name in ('post-commit', 'post-merge')]
    for path in paths:
        if os.path.lexists(path):
            plain(path)
            if path.read_text() != body or not os.access(path, os.X_OK):
                raise Keep(f'will not replace {path}, use manual cleanup')
    for path in paths:
        if not path.exists():
            with path.open('x') as out:
                out.write(body)
            path.chmod(0o755)


def size(files):
    # Count each inode once and omit blocks still referenced outside this plan.
    links = collections.Counter((i.st_dev, i.st_ino) for _, i in files)
    return sum(i.st_blocks * 512 for _, i in files
               if links.pop((i.st_dev, i.st_ino), 0) == i.st_nlink)


def inspect_scratch(session, all_trees):
    if not session:
        return []
    if any(Path(t['worktree']).is_relative_to(session) for t in all_trees):
        raise Keep('scratch contains a worktree')
    if (git('ls-files', '-z', '--', str(session))
            or git('ls-tree', '-z', 'HEAD', '--', str(session))):
        raise Keep('scratch contains tracked files')
    return list(scratch_files(session))


def report_scratch(session, files):
    groups = collections.defaultdict(list)
    for path, info in files:
        relative = path.relative_to(session)
        parts = relative.parts
        depth = 2 if parts[0] in ('run', 'repeat', 'w', 'w262', 'w0', 'wc', 'wnas') else 1
        groups[Path(*parts[:depth])].append((path, info))
    for group, entries in sorted(groups.items()):
        root = session.relative_to(ROOT) / group
        print(f'  {root}: {len(entries)} cache files, {size(entries) / 2**20:.1f} MiB')


def scratch_only(args, all_trees, workers):
    number = str(args.scratch)
    if any(n == number for _, n in workers):
        raise Keep('use the branch cleanup while its worktree exists')
    if args.head:
        if not re.fullmatch(r'[0-9a-f]{40}(?:[0-9a-f]{24})?', args.head):
            raise Keep('supply the reviewed full HEAD')
        git('merge-base', '--is-ancestor', args.head, 'refs/heads/master')
        if not git('diff-tree', '--root', '-m', '--name-only', '-r', args.head, '--',
                   f'docs/brief-{number}.md', f'docs/session-{number}-checklist.md'):
            raise Keep('use a merged revision that recorded this session')
    session = scratch(number, args.head, active_paths(), args.head is not None)
    if not session:
        raise Keep('no scratch directory for this session')
    if args.head and any(os.path.lexists(session / name) for name in ('REGISTERED', 'WORK-DONE')):
        raise Keep('legacy scratch review requires a session without markers')
    files = inspect_scratch(session, all_trees)
    if args.apply:
        if (trees() != all_trees
                or scratch(number, args.head, active_paths(), args.head is not None) != session):
            raise Keep('session changed during inspection')
        remove_files(files)
    if not args.apply:
        report_scratch(session, files)
    print(f'{"Removed" if args.apply else "Would remove"} {len(files)} cache files '
          f'under {session} ({size(files) / 2**30:.2f} GiB)')


def retire(tree, all_trees, active, number, args):
    path, admin = worker(tree, all_trees, active)
    head = tree['HEAD']
    ticket = admin / 'gunfinger-ready'
    signature = f"{tree['branch']} {head}\n"
    if args.action == 'cancel':
        plain(ticket)
        ticket.unlink()
        print(f'Cancelled sign-off for {path}')
        return 0
    if args.action == 'after-merge':
        plain(ticket)
        if ticket.read_text() != signature:
            raise Keep('sign-off no longer matches branch and head')
    if args.head is not None and args.head != head:
        raise Keep('supply the reviewed full HEAD')
    reviewed = args.action == 'cleanup' and args.head == head
    if args.action != 'ready':
        git('merge-base', '--is-ancestor', head, 'refs/heads/master')
    session = scratch(number, head, active, reviewed)
    builds = clean_checkout(path)
    if args.action == 'ready':
        install_hooks()
        if os.path.lexists(ticket):
            plain(ticket)
            if ticket.read_text() != signature:
                raise Keep('old sign-off present, cancel it before signing off a new head')
        else:
            with ticket.open('x') as out:
                out.write(signature)
        print(f'Ready for integration: {path} at {head}')
        return 0
    # A legacy branch review only certifies the checkout, not unmarked scratch.
    files = [] if reviewed else inspect_scratch(session, all_trees)
    amount = size(builds + files)
    if args.apply:
        current = trees()
        if current != all_trees:
            raise Keep('worktree changed during inspection')
        active = active_paths()
        worker(tree, current, active)
        if scratch(number, head, active, reviewed) != session:
            raise Keep('session changed during inspection')
        git('merge-base', '--is-ancestor', head, 'refs/heads/master')
        # Catch new ignored files too, including additions inside an accepted cache.
        others = git('ls-files', '--others', '-z', cwd=path).split(b'\0')
        expected = {os.fsencode(p.relative_to(path)) for p, _ in builds}
        if set(others) - {b''} != expected:
            raise Keep('local files changed during inspection')
        for file, old in builds + files:
            verify_file(file, old)
        git('worktree', 'remove', '--', str(path))
        all_trees.remove(tree)
        remove_files(files)
    print(f'{"Removed" if args.apply else "Would remove"} {path} at {head[:12]} '
          f'and {len(files)} scratch files ({amount / 2**30:.2f} GiB of caches)')
    if not args.apply:
        report_scratch(session, files)
    return amount


def run(args):
    all_trees = trees()
    primary = all_trees[0]
    if primary['worktree'] != str(ROOT) or primary.get('branch') != 'refs/heads/master':
        raise Keep('run from the primary checkout on master')
    workers = [(tree, match[1]) for tree in all_trees[1:]
               if (match := SESSION.fullmatch(tree.get('branch', '')))]
    if args.scratch is not None:
        return scratch_only(args, all_trees, workers)
    counts = collections.Counter(n for _, n in workers)
    if args.branch:
        workers = [(t, n) for t, n in workers if t['branch'] == 'refs/heads/' + args.branch]
        if len(workers) != 1:
            raise Keep('expected one linked sN-name worktree for this branch')
    if args.action == 'after-merge':
        # No inspection of unrelated sessions during ordinary commits.
        tickets = (ROOT / '.git/worktrees').glob('*/gunfinger-ready')
        ready = {p.read_text().split(' ')[0] for p in tickets if not p.is_symlink()}
        workers = [(t, n) for t, n in workers if t['branch'] in ready]
        if not workers:
            return
    active = active_paths()
    total = removed = 0
    for tree, number in workers:
        if args.through is not None and int(number) > args.through:
            continue
        try:
            if counts[number] != 1:
                raise Keep('multiple worktrees for this session')
            total += retire(tree, all_trees, active, number, args)
            removed += 1
        except (Keep, OSError, subprocess.CalledProcessError) as error:
            if isinstance(error, subprocess.CalledProcessError) and error.cmd[1] == 'merge-base':
                error = 'not verified merged into master'
            print(f"Keep {tree['branch'][11:]}: {error}", file=sys.stderr)
            if args.branch:
                return 1
    if args.action == 'cleanup' or args.action == 'after-merge':
        print(f'{"Applied" if args.apply else "Dry run"}: {removed} worktrees, '
              f'{total / 2**30:.2f} GiB of caches')


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    commands = parser.add_subparsers(dest='action', required=True)
    ready = commands.add_parser('ready', help='sign off an idle branch before merging')
    ready.add_argument('branch')
    ready.add_argument('head', help='full audited commit ID')
    cancel = commands.add_parser('cancel', help='withdraw a sign-off before resuming work')
    cancel.add_argument('branch')
    cleanup = commands.add_parser('cleanup', allow_abbrev=False, help='inspect or retire older sessions')
    scope = cleanup.add_mutually_exclusive_group()
    scope.add_argument('--branch')
    scope.add_argument('--scratch', type=int, help='one completed session without a linked checkout')
    scope.add_argument('--through', type=int, help='last session verified inactive')
    cleanup.add_argument('--reviewed-head', dest='head', help='audited legacy branch tip or session record commit')
    mode = cleanup.add_mutually_exclusive_group()
    mode.add_argument('--dry-run', action='store_true', help='default')
    mode.add_argument('--apply', action='store_true', help='confirm inactive sessions and remove eligible files')
    commands.add_parser('after-merge', help='Git hook for signed-off branches')
    parser.set_defaults(through=None, branch=None, head=None, scratch=None, apply=False)
    args = parser.parse_args()
    if any(n is not None and n <= 0 for n in (args.scratch, args.through)):
        parser.error('session numbers must be positive')
    if args.head is not None and not (args.branch or args.scratch):
        parser.error('--reviewed-head requires --branch or --scratch')
    if args.apply and not (args.branch or args.through or args.scratch):
        parser.error('--apply requires --branch, --scratch or --through')
    if args.action == 'after-merge':
        args.apply = True
    # Serialise sign-off and removal across hooks. A dry run creates no lock files.
    lock = os.open(ROOT / '.git', os.O_RDONLY | os.O_DIRECTORY)
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return run(args)
    finally:
        os.close(lock)


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (Keep, OSError, subprocess.SubprocessError) as error:
        sys.exit(f'Cleanup deferred: {error}')
