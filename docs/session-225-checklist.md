# Session 225 checks

- Confirmed the [base and branch](brief-225.md), clean checkout,
  primary `work/s225/ACTIVE`, CPUs 0–9 and the filtered startup
  records. Keep ACTIVE for integration. The day runner sets affinity
  and umask 077 for every command including reviews.
- Primary `work/s225` (S) holds all scratch. Allow 24 GiB RAM,
  60 GiB growth, 40 GiB for concurrent work and 30 GiB free.
  Checked 130 GiB at startup with `scripts/analysis/space.py`.
  Serial commands, at most eight build jobs, one test thread and
  one search worker. No timing inference on a shared host.
- Read decision 24, ADR 0031, 1424–25 and 1430–32, the watcher
  records, probe, tests and core search through copy merging.
  Check the baseline before interpreting interventions. Distinguish
  a sufficient policy exchange from the effect of any one hash.

## Before registration

The first static command exited 127 because Cargo was outside PATH.
Added the cached tool directory. The public script's workspace format
and both offline Clippy commands with default features disabled passed
(`static2`). Used only scoped tests. Broader suites would exceed the
assignment. `watcher-build` passed. The first fault test used a string
for an integer difference. Changed it to increment the integer.
`tests2` passed both locked offline release builds, format, Clippy,
four Rust tests and 25 Python tests without skips.

The independent method review prompted explicit retention checks
including weak rows, fixed-index contrasts and a single-flip union,
chain-based pass verification, coincident endpoints and stronger
mapping and order faults. The reviewer reported an unfiltered
historical comment. Keep source excerpts limited to relevant code.
`tests3` stopped before tests because the space check ran from a
subdirectory. From the root `tests4` passed the same checks with
11 new Python tests, 32 tests in all. No skips.

## Session commands

Use the absolute day runner `work/day-2026-12-27/run-225` in the
primary checkout before each command, with S set to the absolute
primary `work/s225` path. Its local `job` helper sets S, P and W as
in the [recipe](research/old-evidence/README.md), TMPDIR to S/tmp,
CARGO_TARGET_DIR to S/target, eight build jobs and one test thread.
It checks affinity and 130 GiB free, logs each command under its
first argument plus `.log`, times it with `/usr/bin/time -v` and
records the exit. Check the registration marker before running.

```sh
"$S/job" tests4 bash "$S/tests"
"$S/job" base bash -ec '"$S/target/release/watcher-probe" > "$S/base.jsonl"'
"$S/job" verify bash -ec 'python3 -B "$W/verify.py" "$S/base.jsonl" > "$S/base.json"; cd "$S"; sha256sum -c baseline.sha256'
"$S/job" run bash -ec '"$S/target/release/old-evidence" > "$S/run.jsonl"'
"$S/job" score bash -ec 'python3 -B "$P/check.py" "$S/base.jsonl" "$S/run.jsonl" > "$S/score.json"'
"$S/job" recount bash -ec 'python3 -B "$P/recount.py" "$S/run.jsonl" > "$S/recount"'
```

Use the two [1432](experiments/1432-watcher-index.md) SHA-256 values
for the baseline file. Repeat run and score with fresh names and
compare both with `cmp`. Count all updates, old keys, additions, field
changes, skipped lists, holders and copy groups independently.
