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
- [x] Complete both parent stages before applying the saved correction.
- [x] Test, compare both scales, reverse the patch and verify the evidence.
- [x] Independent final review, both verdict diffs, cleanup and sign-off.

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

## Starting comparison

Registration `5c17798c5068f53d823a8b959d20b7fa6aed297b` in
S/REGISTERED. An unquoted shell here document initially omitted
the three digests. The staged diff check caught this before commit.
Verified all three against the files. S/log/base-small-run reported
a pass. S/log/base-small-sweep and detail checked the material.
The audit, scans, calibration, strict comparison and fresh save all
exited 0. The independent field comparison found no differences.

For the candidate use `sweep detail211` in the audit command.
The parent now also holds a fresh baseline. S/detail211.py restricts
the directory equality check to the named frozen baseline before
the separate checked copy of the fresh reports. S/reg checks both
fresh inventories against the parent seal. No change to eligibility.

The parent NAS sweep reproduced the pinned report exactly, including
the seven errors. S/log/base-nas-run, sweep and detail exited 0.
The accuracy check failed. The verified development comparison alone
could continue. Inspect S/log/base-nas-audit before the five scan logs.

Both parent strict exits were 0. S/seal.py verified that each new
baseline contains the six actual reports and the parent build ID.
Apply S/candidate.patch once from the checkout. Compare the binary
diff under crates byte for byte with the saved patch. Under the wrapper
run `bash "$S/detach"` to start gf211-prepare. See S/log/prepare-job,
release-tests, release-regress, candidate-build and full. Check all exits.

S/log/release-tests passed 63 search tests and release-regress passed
11 regression tests. S/build uses `cargo build --offline --locked
--release --workspace` and copies both binaries outside Cargo under
S/bin/BUILD. S/prepare runs the following before that build.

```sh
cargo test --offline --locked --release -p gunfinger-core --lib search:: -- --test-threads=1
cargo test --offline --locked --release -p gunfinger-eval regress -- --test-threads=1
```

S/check runs `scripts/check.sh` with standard local inputs and a
temporary work/tests link to S/tests. S/capped/sitecustomize.py limits
Python thread and process executor pools to 12 in the suite, including
unspecified counts and historical requests for 16. No historical edits.

S/log/full exited 0 in 32:37.29, maximum resident 1,766,716 KiB.
Formatting and all three Clippy checks passed, including the other
target. All 1,160 Rust tests and 14 page tests passed. Python ran 808,
skipping the five optional helpers BLEND_PROBE, GAIN_PROBE,
PASSAGE_PROBE, SPECTRAL_PROBE and STABILITY_HELPER. No pool reduction
was logged. The temporary link is gone. S/log/prepare-job exited 0.
Candidate harness SHA-256
`dcc69126e8207b23e41f47c406fcc7dae5a7c5485dbe1709ab9cde1762e88002`.
Before the candidate run verified S/registered.sha, itself SHA-256
`67b2ab8951ff4fa5443c80f73e190774ad504dce04dd96294a06552b22cfb502`.

## Candidate audits

The small sweep passed. S/log/candidate-small-run, sweep, detail211,
audit, all five scan logs and calibration exited 0. Both strict
comparisons exited 1. S/reg checks both exits, accepting only 0 or 1
for inspection. Its job exit 0 does not imply equality. S/verify-runs.py
requires the actual verdict and exact changed report list. Use
`bash "$S/extra" small` then `bash "$S/extra" nas` after the respective
scan audits. These take the lock and run S/evidence.py, scanledger.py
and verify-runs.py with the scale and finally S/ledger.py across both.
They recreate private ledgers under S/candidate. S/log contains timed
logs named by build, scale and step. Keep the two raw strict logs per
scale separate from these descriptive checks.

S/log/candidate-nas-run, sweep and detail211 exited 0. Inspected
the seven errors before marking the receipt. The +1% wrong answer
changed only its estimated speed. No errors appeared or disappeared.

Both NAS strict comparisons exited 1. No reports missing or
incomparable. All five scans and calibration exited 0 at each scale.
S/numeric.py checked repeated weak changes, fit and timing differences,
the corresponding speeds in play and score fields and calibration
output. Checked the exact binary patch, reversed it once and verified
an empty crates diff and clean forward application. No detector edit
in either commit.

For the registered replay under the wrapper with S exported, use
`(cd "$S/registered-tool" && bash "$S/replay")`. S/pins.py wrote S/evidence.sha once before
the replay. S/log/replay exited 0. All four sweep audits and
independent recounts passed. Every one of the 200 JSON checksums,
including derived ledgers, matched. No reruns of searches. Check the
raw sweep verdicts and strict exits separately. S/replay takes the
lock. Use `flock "$M/work/regress.lock" python3 "$S/numeric.py"`
for the timing summary.

## Final review

The independent Sol high review verified patch and checker identity,
strict exits and the comparison limits. The review extract used a
short tail of the full log and missed the first 131 Rust tests.
S/review/rust-tally has all eight summaries. They sum to 1,160 passes,
also the number of individual Rust results.

The review identified an invalid input the registered check accepted.
At −100% and −101% the retained-error fixture failed as expected
(S/log/ratio-red). Require positive playback ratio on every detection.
All 12 targeted tests passed (ratio-green). This extra validation
changes neither the search nor the registered scoring criteria.
No new audio runs. S/post-review checked the final tool against the
same four receipts, compared its full audit output to the registered
replay and rechecked all 200 JSON digests. All matched. Final checker
SHA-256 `f37f6987a14515bd81dd1c4a17a19e9882a22a13517025106127b3328cf62c12`.

S/registered-tool retains the original checker, test and store helper
at their registered relative paths. For another authorised audit use
the wrapper, with S exported, from the checkout.

```sh
(cd "$S/registered-tool" && bash "$S/replay")
bash "$S/post-review"
```

The first command recreates private difference files and replay logs.
The second checks S/final-tool.sha and the saved evidence with the
final checker. Neither command starts a sweep or scan.

S/log/python-final reran the Python suite with the same pool cap.
809 tests, five optional skips as above, exit 0. Removed S/target,
temporary test directories and checkout link after verification.
S/log/replay-final and post-review-final both exited 0 after cleanup.
S/records.py initially missed the original decision anchor because
the heading contains a link. Checking the visible heading verified
the anchor, the new links, the handoff index and experiment lengths.
Both verdict files have empty working and staged diffs. Keep ACTIVE
until the integration audit.
