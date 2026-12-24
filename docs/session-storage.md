# Disk space during a session

Run storage commands from the primary checkout on local `master`.
Use Python 3.11 or later, Git with `worktree list --porcelain -z` and
`lsof` on macOS or Linux. The scripts use the Python standard library.
If the activity check fails, cleanup stops. No command pushes, deletes
branches, rewrites history or runs a repository-wide clean.

## Start and resume

Reserve the number, branch (`sN-name`) and primary `work/sN/` directory.
Create an empty `ACTIVE` file there before starting the worker. Leave it
in place across compaction, detached jobs, review and requests for changes.
An interrupted job stays protected. Inspect its log and status before
resuming or releasing it. For a separate checkout that must stay open,
also use `git worktree lock <path>`. Only the owner releases the lock.

Check the destination volume **before** building, copying, rendering or
starting a batch. Include parallel jobs, temporary copies and headroom.
For example, the first command checks for 12 GiB. The second runs the
build only if its output volume has at least 5 GiB free.

```sh
python3 -B scripts/analysis/space.py 12 work/s42
python3 -B scripts/analysis/space.py 5 target cargo build --locked --release
```

Check each volume separately if output and temporary files live on
different devices. A check measures available space at that moment.
It cannot reserve space against other jobs. Increase the budget for a
large collection. Use the same check inside a delayed job at launch.

| Operation | Automatic check |
|---|---|
| `scripts/check.sh` | 5 GiB at `CARGO_TARGET_DIR` or `target` |
| Native CLI archive | 2 GiB for the build and 100 MiB for output |
| Public paper reproduction | 10 GB at `--out` before creating it or fetching archives |
| Invariant protocol | 10 GiB before copying render caches |
| Evaluation batches | 1 GiB at the work or explicit output directory for sweeps, recall, shared material, mixes, grid, robustness, versions, passages and counterexamples |
| Variant and invariant store builds | 5 GiB at the destination store |
| Writing a saved ladder index in the harness | Offset and posting bytes plus 128 MiB for the header and headroom |

These are minimum starting budgets. If an optional index copy would
exceed the budget, the harness warns and continues with the in-memory
index. A required write with insufficient space stops the job. Inspect
the cleanup plan or choose another volume. A failed check never removes
files to make room.

## Integrate a worker

1. The worker records the final full commit ID alone in the primary
   `work/sN/WORK-DONE`. Keep `REGISTERED` and all evidence. Finish the
   [integration audit](integration.md#planning-and-audit) and check that
   the worker, reviewer and detached jobs have stopped. Close shells
   using the checkout. Move anything unique out of build directories
   while the session is still protected.
2. The integrator removes only that session's `ACTIVE` file. Before merging,
   run the following with the branch and full commit ID just audited.

   ```sh
   python3 -B scripts/session-storage.py ready "$branch" "$audited_head"
   ```

3. Merge normally. The first sign-off installs local `post-merge` and
   `post-commit` hooks. The latter handles a merge finished with
   `git commit` after conflict resolution or `--no-commit`. They check
   signed-off worktrees only and require the same branch, checkout,
   commit and completion marker. A successful ancestry check against
   local `master` allows removal. Review the hook output. A deferred
   cleanup does not undo the merge. Run `after-merge` to retry.
4. To resume work after sign-off, run
   `python3 -B scripts/session-storage.py cancel "$branch"` before reopening
   the checkout, then restore `ACTIVE`. A changed head invalidates the
   prior sign-off. Repeat the audit before signing off again.

Existing hooks and a custom `core.hooksPath` take precedence. In that case
use the scoped manual cleanup below after merging. To uninstall, cancel
outstanding sign-offs and remove only the two hooks marked
`Gunfinger session retirement` in the primary checkout's Git hooks directory.

## Review previous sessions

```sh
python3 -B scripts/session-storage.py cleanup --dry-run
python3 -B scripts/session-storage.py cleanup --through 42 --dry-run
python3 -B scripts/session-storage.py cleanup --branch s42-example --apply
```

Cleanup defaults to a dry run. The estimate counts allocated cache blocks
once per inode within a candidate, excluding links that would survive.
It excludes tracked checkout files. Actual free space can differ, for
example with copy-on-write storage. Check `df -h` after a large batch.

Use `--through N --apply` only after verifying that all candidate sessions
through N are inactive. Protect exceptions with `ACTIVE` or a worktree
lock first. A number limits scope. Age alone never authorises deletion.
For a missing or stale historical marker, review the handoff, final logs
and branch independently. Supply `--branch NAME --reviewed-head FULL_SHA`
to confirm one exact branch tip. This retires the checkout alone and
preserves the session's scratch. This exception never applies to a batch
or the automatic hooks.

For a finished session without a linked checkout use
`cleanup --scratch N`. Its completion commit must be in local master.
For older scratch without either marker, supply `--reviewed-head FULL_SHA`
with a merged commit that changed the matching brief or checklist.
Review the plan before adding `--apply`. Scratch inside another checkout
or containing one is ineligible. A session on master uses this same
scratch-only command after recording completion.

## Retention

- The primary checkout, detached and unmerged worktrees, locked checkouts,
  active sessions, open files and working directories stay in place.
  The process check covers the current user. Use the marker for paused
  sessions or jobs under other accounts.
- A modified index, hidden tracked changes, untracked files or unexpected
  ignored files stop retirement. The only recognised worktree caches are
  Cargo outputs with a cache signature, known synthetic test fixtures
  and Python analysis bytecode with its source. Unknown website outputs
  also block removal. Git removes the checkout without force.
- Under the primary `work/sN/`, remove individual recognised build files
  in `target`, `target-*` and `*-target`, Python bytecode with source and
  unshared Gunfinger indexes named `library-other.index`, `library-peaks.index`
  or `library-today.index` in `indexes/`. Also check standard `target`,
  bytecode and index locations in `run`, `repeat`, `w`, `w262`, `w0`,
  `wc` and `wnas`. Empty directories and cache tags can remain.
- Leave reports, logs, renders, listening files, stores, shared indexes,
  downloads, source data, final binaries in `work/bin/` and unknown files
  alone. The scanner never follows links into data directories. Check
  dependencies before manually retiring any additional material.
  See [file recognition](../scripts/analysis/session_artifacts.py).

Run the disposable Git tests with
`python3 -B -m unittest discover -s scripts/analysis -p test_session_storage.py`.
They require no collection or judgments. Check for skipped tests if
`lsof` is missing.
