# Session 211 checks

- [x] Clean branch and [base](brief-211.md), primary work/s211 (S)
  with ACTIVE, filtered guides and affinity 0-11. Prefix all jobs
  and both independent reviews with primary work/day-2026-12-26/run-211.
  Use 12 cores total, 32 GiB RAM, 120 GiB additional storage with
  30 GiB headroom. space.py passed 150 GiB at S and 31 at checkout.
  Keep TMPDIR, builds, receipts, timed logs and reports under S.
- [x] Check 1321 against its original base with S/apply-check and
  verify no intervening changes under crates. Check both frozen
  report sets against the independent session 210 staging checksums.
- [x] Review the automated comparison and register before measurement.
- [ ] Complete both parent stages before applying the saved correction.
- [ ] Test, compare both scales, reverse the patch and verify the evidence.
- [ ] Independent final review, both verdict diffs, cleanup and sign-off.

## Commands

From the checkout under the wrapper export S and source S/env in
Bash. It sets M to the primary checkout, offline Cargo output to
S/target, TMPDIR to S/tmp and Rust tests to one thread. Use
`bash "$S/build" base` for the unmodified matcher. Before searches
verify S/method.sha including the script, runner and base.sha.
S/reg takes the primary work/regress.lock through staging and each
run, verifies the registration and checks space. Use BUILD base
then candidate, each with SCALE small then nas. In that order run

```sh
bash "$S/reg" "$BUILD" "$SCALE" sweep
bash "$S/audit" "$BUILD" "$SCALE" sweep detail
# Inspect eligibility, errors, counts, speed rows and digests.
r=$S/$BUILD/$SCALE
sha256sum "$r/development-sweep.json" >"$r/INSPECTED"
bash "$S/reg" "$BUILD" "$SCALE" scans
bash "$S/audit" "$BUILD" "$SCALE" scans
```

Only mark an eligible sweep. The scans command audits again before
the first scan. S/stage.py verifies the store revisions, copies the
panel directory, labels, clusters and named baseline with provenance
and, at NAS scale, map and index. No writes to shared inputs.
S/sweep.py also checks the panel starts through S/round, compiled
with the release serde_json as in 1320. Use only scratch baseline
`fresh` after a successful parent strict comparison. Inspect both
candidate strict logs and their individual exits.

## Method review

The independent Sol high review requested explicit failure handling,
a check of the actual inspection receipt, seals for the fresh baseline
and individual fit deltas on retained errors. Added those checks and
an invented two-build NAS run. S/guard-test used a disposable runner
environment and stubbed commands. A mismatched inspection and a
failed audit both stopped before every scan. S/log/check-dev2 passed
11 tests with `python3 -B -m unittest discover -s scripts/analysis
-p test_development_sweep.py`. S/log/round and base-build exited 0.
The registration pins the method listing and parent. Before candidate
use, S/registered.sha also binds the new release digests and fresh
comparison seals. No product edits in the registration.
