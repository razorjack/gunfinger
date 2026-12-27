# Session 216 checks

- [x] Verified the clean branch and local base in the [brief](brief-216.md),
  the primary ACTIVE marker, filtered startup guides, latest numbered
  note 1374 and both protected files. Verified the 0803 checksum.
- [x] Read the article, checks, assigned historical definitions,
  aggregate conclusions and relevant method source. Use 0801's
  readings and no individual examples. Keep 0740 separate.
- [x] Use the assigned runner for every command with affinity 0–11,
  at most 12 cores in total and 32 GiB memory. Serial jobs and reviews.
  Primary scratch S is `work/s216`, mode mask 077. Checked
  `python3 -B scripts/analysis/space.py 60 "$S"` for a 30 GiB budget
  and 30 GiB free afterward. Repeat before jobs. S/job records commands,
  affinity, resource use and exits in S/*.log. No long jobs planned.
- [x] Check public fixtures and synthetic cases. Review method and code.
- [ ] Commit registration, save the full revision in S/REGISTERED.
- [ ] Reconcile the counts, verify crossings and bounds and record limits.
- [ ] Review the final results, repeat checks and verify retained evidence.
- [ ] Inspect working and staged changes, including empty verdict and
  same-title diffs. Commit locally and leave ACTIVE and WORK-DONE
  for integration. Preserve evidence for 217.

## Before registration

- S/public.log exited 1 in the public fixture suite. The copied-store
  fixture passed an unnormalised scratch path containing `..` after
  moving a generated library. Its stored canonical path differed.
  S/isolate.log reproduced the error (101) on the single test.
  Use the absolute primary S path without parent components for
  CARGO_TARGET_DIR and TMPDIR in all subsequent runs. No source change.
- S/synthetic.log passed all 11 invented tests with
  `cd scripts/analysis && python3 -ESB -m unittest -v test_engine_weights`.
  They exercise both generators and an independent arithmetic check.
- S/canonical.log passed the single test with the canonical path.
  S/canonical-public.log passed `scripts/check-public.sh` (format,
  both Clippy runs, 1,156 Rust, 14 Node, 46 Python, no skips).
  Both used the installed Rust 1.98.0, offline and locked, with
  `CARGO_PROFILE_TEST_OPT_LEVEL=2 CARGO_PROFILE_TEST_DEBUG=0`,
  four test threads and at most 12 build jobs. The unrestricted suite
  requires private inputs and was excluded.
- Independent Sol high method review requested explicit subgroup
  deletions at remaining frequencies, verification of the published
  reversal and tests for attainable signs including ties between
  envelopes. Added all three. S/reviewed-tests.log passed 13 tests.
