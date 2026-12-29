# Session 235 checks

- Verified [base and scope](brief-235.md), clean checkout, primary
  work/s235 (S), ACTIVE, no outstanding session jobs, installed stable
  Rust and 64 GiB free with scripts/analysis/space.py. Keep 40 GiB free
  plus 24 GiB scratch. Repeat before batches. Use S for temporary
  files, logs, targets, receipts and outputs. Offline locked builds.
- Use the absolute work/day-2026-12-29/batch-235/run with 235 on CPUs
  0 through 11. Serialize heavy work, limit jobs to 8 GiB. Pause for
  two independent read-only reviews using 235-review on CPUs 0 and 1.
- Review design before registration. Record the full registration in
  S/REGISTERED before measurement. Check clean and observed release
  builds, refusal, parity, repeat and negative controls. Review results,
  resolve findings and replay. Verify scope and both protected diffs.
  Write S/WORK-DONE after final commit. Leave ACTIVE for integration.

## Method review

The independent Sol high review requested a narrower reservation claim,
separate fit guards, lifetime and overlap controls, separate diagnostics
and stronger checks of actual work after filtering. See the [amendments](research/dense-memory/README.md#review-amendments-before-registration).
Keep the clean core untouched. Apply the observed raw visit and fit
limits before the identical clean replay and guard both processes.

## Replay

Use the absolute primary checkout paths for S and D above from this
worktree. Prefix each command with `"$D/run" 235 "$S/job" NAME` and
choose a new log name. S/job records affinity, time, resource use,
command and final exit in S/NAME.log. It requires 16 GiB available RAM,
sets 8 GiB address space per process, two Cargo jobs, a job lock,
a 1,100 s timeout and the space check. Each run also has a 300 s
per-process timeout. S/target holds disposable builds. No long jobs.
Use `bash docs/research/dense-memory/replay.sh "$S/study" check` then
`capture first`, `capture repeat` and `verify` in place of `check`.
Keep the source and build digests and each stream, time and summary.
See the [reader recipe](research/dense-memory/README.md#replay).

S/gen1.log and gen2.log stopped on patch anchors. S/gen3.log and
types1.log passed. S/gen4.log records the job lock refusing overlap.
S/build1.log stopped on Clippy style warnings. S/build2.log passed
after fixes. Added the input fingerprint and separate clean target.
S/build3.log passed both locked release builds, format, Clippy and
five tests (366 unrelated tests filtered). S/study/sources.sha covers
103 files. Verify S/study/{method,binaries}.sha before capture.

## Registered runs

S/REGISTERED contains `e977cdcd` in full. S/first.log exited 0 on all
six captures and rejected both deliberate faults. Preserve S/study/first
and first.sha. Repeat in S/study/repeat and compare complete bytes.
S/repeat.log, verify1.log and recount1.log exited 0. For the independent
recount replace the replay command with
`python3 -B "$S/recount.py" "$S/study"`. It checks all answer hashes
and reconstructs simultaneous category totals on both runs.
