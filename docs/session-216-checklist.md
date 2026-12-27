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
- [x] Commit registration, save the full revision in S/REGISTERED.
- [x] Reconcile the counts, verify crossings and bounds and record limits.
- [x] Review the final results, repeat checks and verify retained evidence.
- [x] Inspect working and staged changes, including empty verdict and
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

## Replay

Registration `53ddca05caadf108d8a5ef9cceaf2ab1d69cfb3e` is in
S/REGISTERED. From the repository root with Python 3.11 or later
and a fresh output directory in OUT, run these commands under the
session resource limits.

```sh
python3 -B scripts/analysis/engine_weights.py counts > "$OUT/counts.csv"
python3 -B scripts/analysis/engine_weights.py scenarios > "$OUT/scenarios.csv"
python3 -B scripts/analysis/check_engine_weights.py "$OUT/counts.csv" "$OUT/scenarios.csv"
cmp "$OUT/counts.csv" docs/research/2026-12-27-engine-counts.csv
cmp "$OUT/scenarios.csv" docs/research/2026-12-27-engine-weights.csv
```

S/study.log exited 0. S/study holds both tables. The scripts check
the SHA-256 of the committed 0803 aggregate before reading any fields.
The generator enumerates counts giving the original rounded percentages.
A second calculation uses the rounding band (at most 0.11 of a count
either way for 2,200 queries) and derives gaps from the paired margins.
It checked all 162 condition rows and 182 scenarios including both
subgroup deletions, 18 omissions per eligible setting and all corners.
S/summaries.log records the supporting arithmetic and original intervals.
S/bound.log checks the five singly represented cells contributing
triplet-only answers and the control coverage for the conservative
deletion bound. It also reproduces the static figure table. Both exited 0.

## Completion

The second independent Sol high review confirmed the counts, scenarios
and static values. It recommended moving the family coverage check from
scratch into the portable audit. Added that check and a fixture that
rejects missing controls or multiple queries per family in a contributing
cell. The registered generator is unchanged. S/pre-review.log passed
before this addition. S/final-review.log passed afterward with 14 tests.

Removed the session's build and temporary fixtures and redundant table
copies. S/final.log repeats the 14 tests, full replay, byte comparisons,
coverage and figure checks and local link checks after cleanup. Keep
S/study, REGISTERED, the scripts and logs for integration and 217.
