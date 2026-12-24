# Session 181 checks

Base `9786c5a6`, local master. See [assignment](brief-181.md).

- [x] Check Git worktree conventions, completion markers and cache layouts.
- [x] Connect storage checks to large jobs and retirement to integration.
- [x] Test merges, old sessions, changes, activity, unexpected paths and
  space failures in isolation. Inspect a read-only plan on this checkout.
- [x] Document retention, activation and recovery. Verify both verdict diffs.

From the primary checkout, with a 5 GiB build check, offline Cargo
and two build jobs, run `cargo fmt --all --check` and
`cargo clippy --locked -p gunfinger-eval --bin gunfinger-eval -- -D warnings`.
Repeat with `--target aarch64-apple-darwin` and separately with
`--features search-profile`. All passed, as did the locked debug build.
Ran the isolated storage module's test with `rustc --test` and the
build's rustix library. The full suite reads panels and judgments,
so this session used only synthetic checks.

- From scripts/analysis, `python3 -B -m unittest test_session_storage test_reproduce_public`
  passed 30 tests, including actual Git merges and open-file checks.
  `python3 -B scripts/test-package-cli.py` passed five. Both shell scripts
  passed `sh -n`. The space wrapper ran a job with 1 GiB available as
  its minimum and refused an impossible budget before launching it.
- `python3 -B scripts/session-storage.py cleanup --dry-run --through 179`
  found 49 eligible worktrees and 43.68 GiB of cache blocks. It kept
  21 with missing or different markers, nine with additional files and
  one inside the primary checkout. Detached and non-session branches
  are outside that count. No live retirement or hook installation.
  Logs in `work/s181/tests.log` and `work/s181/plan.log`.
