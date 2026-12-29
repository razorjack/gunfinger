# Session 233 checks

- [x] Check [base](brief-233.md), clean checkout, primary work/s233
  (S), ACTIVE, installed stable Rust, affinity and 210 GiB free.
  Keep ACTIVE for integration. Restrict work to CPUs 0 through 9,
  32 GiB RAM and 150 GiB scratch. Reserve another 60 GiB.
- [x] Independent method review, resolve findings, commit registration
  and record full SHA in S/REGISTERED before scoring.
- [x] Seal scripts, sources, inputs and locked offline release builds.
  Run the [1410 recipe](research/cli-parity/README.md) twice on the parent.
- [x] Verify parent small then NAS before editing production.
- [x] Check deterministic shutdown, progress, retry and the pre-grouping
  join. Compare the candidate CLI and Rust client, run release tests
  and scripts/check.sh. Bind the exact diff and builds.
- [x] Verify candidate small then NAS. Retain the frozen failures.
- [x] Fresh independent final review, resolve findings, replay evidence,
  check protected paths, local commits, handoff and WORK-DONE.

For each build and scale under the primary regression lock use a fresh
work directory, check the frozen digests, store revisions and existing
panel, run the checked sweep and inspect every speed and error before
audit and scans. Compare all fields to the sealed 211 and 220 corrections
and verify the fresh parent snapshots. Use both strict flags. Stop on
any unexpected change. Keep reports, receipts and logs in S alone.

## Method review

The independent Sol high review required a frozen parent client capture
and exact sweep checks before scans. [1550](experiments/1550-prepared-cancellation.md)
includes both. Carry the same stop through silent recovery, check long
inner loops and both groupings, and keep internal shutdown separate
from the caller's flag. Join before propagating a panic or a start error.
A start error takes precedence over a racing cancellation. A callback
past its check may finish. Test the second start with a worker in flight.

## Replay

Set M to the primary checkout, S to M/work/s233, P to M/work/s211 and
D to M/work/day-2026-12-29/batch-233. Export M, S, P, TMPDIR=S,
CARGO_TARGET_DIR=S/target and RUSTUP_TOOLCHAIN=stable with the installed
Cargo first on PATH. Use the absolute D/run 233 from this checkout for
every command. S/job checks space, limits virtual memory and serializes
jobs with affinity, time and final exit in S/log/NAME. Never reuse logs.
See S/limits. S/method.sha, S/direct.sha and S/protocol.sha bind the
scripts and inputs. Per-build manifests cover sources and executables.

Run `bash "$S/job" NAME bash "$S/build" BUILD`, then replace build
with direct. BUILD is base or candidate. S/first, S/repeat and S/pair
hold 1410 captures. S/base-client.rs adds full ordered output to the
220 client. Compare on S/first/inputs, checking the same input hashes.

For each BUILD, small then nas, run
`bash "$S/job" BUILD-SCALE-sweep bash "$S/reg" BUILD SCALE sweep`.
Review the run verdict, each speed and retained error, and both prior
comparisons. Only then run `bash "$S/inspect" BUILD SCALE` and replace
sweep with scans in the job command. S/reg takes the primary lock.
It verifies the inspection receipt and exact sweep again before audit.
S/calls holds the five explicit commands from the evaluation guide.
S/verify.py compares each report and verifies fresh copies and provenance.

Parent small passed the checked sweep and pre-scan audit. S/log/base-small-scans
records the expected frozen exit 1, exact matches to both corrected
references and the fresh snapshot check. Then ran base nas sweep.
Parent NAS reproduced the seven held-out errors on the same questions
and file, including the known change in fitted speed at +1%. The sweep
failed accuracy. Checked all nine speed rows and both corrected digests
before signing INSPECTED. Ran base nas scans under decision 5.

## Candidate

S/log/base-nas-scans records the expected frozen exit 1, exact matches
and fresh provenance. Both parent stages finished before core edits.
The initial type check found a stray reference in a property test.
Clippy requested a type alias for the test hook and then a separate
length assertion for one range. S/log/typecheck, clippy1, tests1 and
targeted retain these checks. The Node options probe rejected a test
concurrency flag in NODE_OPTIONS. Leave it unset for the two page files.

Run S/freeze from the checkout to bind S/candidate.patch, source
manifest and both Rust clients before testing. Keep the saved manifests.
S/log/targeted2 records `bash "$S/targeted"` through S/job. Formatting,
workspace Clippy and release checks passed with 131 CLI and 366 core
unit tests, 42 integration tests and 11 harness regression tests.
The temporary checkout work/tests link points at S/tests for the suites.
Use the same build and direct commands as for base, then the full suite.
S/suite.sha binds the launcher. Run a detached tmux session gf233-suite
with the absolute D/run 233 inside it and `bash "$S/suite"` from the
checkout. Check S/log/full for the final exit. Use the Cargo test profile
with optimization level 2, line tables and debug assertions retained.
S/log/build-candidate and direct-candidate exited 0. Both candidate
captures matched S/base-client.out. See [shutdown](experiments/1553-prepared-stop.md)
and [direct results](experiments/1554-prepared-parity.md). Full suite
under tmux server gf233, session gf233-suite. Use S/log/full.
S/log/full exited 0. Formatting, workspace, search-profile and macOS
Clippy passed. All 1,169 Rust and 14 page tests passed. Python ran
882 with five skips for optional helpers (BLEND_PROBE, GAIN_PROBE,
PASSAGE_PROBE, SPECTRAL_PROBE and STABILITY_HELPER). Removed the
temporary link. Verified binary, source and capture hashes and compared
the crate diff with S/candidate.patch before candidate small.
S/log/candidate-small-sweep passed with all 720 questions equal.
After inspection the audit and five scans passed. The strict comparison
with the fresh parent exited 0. The comparison with December 15 exited
1 with the expected five differences. S/log/candidate-small-scans
records both. See S/log/candidate-nas-sweep for the final sweep.
Inspected each NAS error, all speeds and both corrected sweep digests
before audit. S/log/candidate-nas-scans records strict exit 0 against
the parent and 1 against December 15 with the six expected differences.
See [1555](experiments/1555-prepared-regression.md).

## Final review

S/log/sealing and S/log/replay1 cover the seal and replay. Run
`bash "$S/job" NAME bash "$S/replay"` with a fresh name. The replay
checks all 167 evidence hashes, scripts, sources, binaries, CLI captures
and client outputs. It audits four sweep receipts and compares reports,
calibration, frozen failures and fresh snapshots without new searches.

The second independent Sol high review found no blockers. It suggested
testing the low-level fallback. S/fallback built S/fallback.rs against
an identical copy of the tested parallel.rs. S/log/fallback records
both start failures, all five existing worker tests and the four
prepared tests. The production diff did not change.
S/clean checked the Cargo marker, paths, open files and hashes before
removing only S/target and the empty S/tests. Keep the fixture inputs,
binaries, logs, receipts, copies and reports. Run
`bash "$S/job" NAME bash "$S/final"` to repeat the fallback binary,
checker tests, three client runs and the full evidence replay.
S/log/final exited 0 after cleanup. All three 17-case captures matched
the original parent bytes. The fallback check, 13 checker tests, three
CLI replays, four sweep audits, calibration and strict comparisons
reproduced. The four expected frozen failures remain in the log.
