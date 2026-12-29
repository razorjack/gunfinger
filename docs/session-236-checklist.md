# Session 236 checks

- [x] Verify [base and scope](brief-236.md), clean checkout, primary
  work/s236 (S), ACTIVE, startup and prior evidence. Initial space
  check passed 190 GiB. Keep 40 GiB free beyond 150 GiB scratch.
  Use the absolute primary work/day-2026-12-29/batch-236/run with
  236 (CPUs 0–11) or 236-review (0–1) sequentially. Limit memory to
  32 GiB. Keep temporary files, targets, logs, receipts and scripts in S.
- [x] Independent method review, resolve findings, commit 1580 and pin
  REGISTERED. Bind sources, scripts, inputs and release binaries.
- [x] Check the unchanged CLI twice with 1410. Freeze the 17 independent
  cases and all five generated dense cases at one and three workers.
- [x] Verify parent small then NAS under lock before production edits.
- [x] Implement and test refusal and parity. Bind candidate diff and builds.
  Compare CLI and clients, run release tests and scripts/check.sh.
- [x] Repeat candidate small then NAS with both strict comparisons.
- [x] Fresh independent final review, resolve findings, retest and replay.
  Check protected paths, local commits, handoff and WORK-DONE.

## Method review

The independent Sol high review requested a check of reservation lifetime
through candidate iteration. Borrow the sorted slice until selection ends.
Exclude sort scratch and the small chosen list. Verify the failing phase,
silent recovery after full progress and reuse of the unset flag. Check
the complete progress sequence or concurrent multiset and reject a weak
clock change even when groups agree. Require both parent scales against
all three corrected references before production edits.

## Commands

From the checkout use Bash. Set S to the absolute primary work/s236,
then `source "$S/env"`. Prefix each command below with `"$D/run" 236`.
S/job serializes work, checks available space, caps virtual memory
and records command, CPU affinity, time, resources and exit in S/log/NAME.
Use BUILD base then candidate. S/method.sha, direct.sha and protocol.sha
bind scripts, tools and inputs. Each build has source and binary digests.

```sh
bash "$S/job" build-BUILD bash "$S/build" BUILD
bash "$S/job" direct-BUILD bash "$S/direct" BUILD
bash "$S/launch" BUILD small
# Inspect verified speeds and individual errors. Stop if ineligible.
bash "$S/launch" BUILD small-scans
# Verify comparisons and provenance, then repeat with nas and nas-scans.
```

Registration `c248008d`. S/build runs the 13 checker tests and builds
the release binaries. S/direct uses the parent fixture and CLI for
both self comparisons and the direct pair. S/base-client.rs adds the
explicit detections and both progress sequences to the client of 1551.
S/base-dense.rs checks progress in order at one job. S/reg takes the
primary lock, stages under S/BUILD/SCALE and requires the inspected
receipt before audit and the five explicit commands in S/calls.
S/verify.py checks corrected reports, calibration and snapshot provenance.

S/log/base-small-sweep passed. Inspected all nine speeds, zero errors,
720 questions and three corrected comparisons before signing the receipt.
S/log/base-small-scans passed, including the expected strict exit 1
against December 15 and the separate fresh snapshot verification.
Started S/log/base-nas-sweep.
S/log/base-nas-sweep reproduced all seven errors. Verified the three
corrected digests and inspected each speed and error before signing
the receipt. Started S/log/base-nas-scans under decision 5.
S/log/base-nas-scans passed including calibration and the expected
strict exit 1. Verified both fresh snapshots and provenance before
editing the core. See [1582](experiments/1582-budget-regression-base.md).

## Candidate

The first type check caught the order of local variables in a grouping
test. Declare the borrowed posting lists before the scratch that holds
them. Replaced a deprecated atomic update with checked compare-exchange.
S/log/clippy1, tests1 and fit-test passed after those changes. For
bounded writes use push within reserved space, including during moves.
S/log/targeted stopped at a missing semicolon in a test. Keep the
first manifest in S/first-clippy. S/freeze binds the corrected diff,
candidate sources, clients and comparison scripts. Use the job prefix
above with a fresh log for each check.

```sh
bash "$S/job" targeted2 bash "$S/targeted"
bash "$S/job" build-candidate bash "$S/build" candidate
bash "$S/job" controls bash "$S/controls"
bash "$S/job" direct-candidate bash "$S/direct" candidate
bash "$S/job" diagnostic bash "$S/diagnostic"
```

S/controls uses the release core for tight discovery, fitting, cancellation
and retries. S/direct compares unmodified release calls with the fixed
parent. S/diagnostic separately copies the core and adds one print of
detections immediately before grouping. S/compare-observer compares
these with the explicit parent detections. No observer in production.

For the full suite use `bash "$S/start-suite"` with the day wrapper
from this checkout. Detached gf236-full-suite runs the same absolute
wrapper inside tmux and S/suite. S/log/full must end in exit 0.
The fixture link work/tests points into S. Use test profile optimization
level 2 with line tables and debug assertions retained.

S/log/targeted2 passed formatting, Clippy, 375 core and 131 CLI unit
tests, 43 integration tests and 11 harness regression tests. No ignored
tests. Build, controls, direct pair and diagnostic all exited 0.
See [1583](experiments/1583-buffer-refusal.md) and
[1584](experiments/1584-buffer-parity.md).

S/log/full exited 0. Formatting, all three Clippy runs including
search-profile and the other target, 1,179 Rust tests and 14 Node tests
passed. Python ran 882 tests with five optional skips (BLEND_PROBE,
GAIN_PROBE, PASSAGE_PROBE, SPECTRAL_PROBE and STABILITY_HELPER).
No ignored Rust tests or script skips. Verified the tested patch and
executables before the two candidate stages.
S/log/candidate-small-sweep passed with the exact parent bytes.
Inspected all speeds and zero errors before signing. S/log/candidate-small-scans
passed with the same calibration, frozen exit 1 and fresh exit 0.
Started S/log/candidate-nas-sweep.
S/log/candidate-nas-sweep matched the parent. Inspected every speed
and all seven held-out errors before signing. Under decision 5 started
S/log/candidate-nas-scans after the successful audit.
S/log/candidate-nas-scans passed including calibration and all six
reports. Frozen exit 1, fresh exit 0. See [1585](experiments/1585-buffer-regression.md).

## Replay

S/log/sealing and S/log/replay1 cover the seal and replay. From the
checkout with S/env sourced, use the same wrapper and a fresh name
with `bash "$S/job" NAME bash "$S/replay"`. This checks 187 evidence
digests, builds, scripts, sources, the patch, three CLI captures,
client outputs, the weak clock control, the four sweep audits,
calibrations and both strict comparisons per stage. The four expected
December 15 failures remain visible. No new sweep or scan.

## Final review

The fresh independent Sol high review found that candidate-range refusal
could look like an empty selection until the next stop check. A worker
could align and sort another file before stopping. Keep the original
candidate and verified results of 1583–85 in S/before-review. S/keep-first
preserved all 187 hashes and translated paths in archived.sha. Check the
stop immediately after selection, before sorting and periodically through
both long cluster scans. Test refusal with a second file in the same part.
Repeat the same checks and both candidate stages under 1580. No parent
changes or new draws.
The revised candidate repeated S/freeze and all five candidate commands.
The extra two-file test passed in S/log/targeted2. No change to release
answers. S/log/controls recorded a different first refusal on wide with
three workers. See [1586](experiments/1586-cluster-stop.md).
An extra S/job around S/start-suite held the lock when the inner job
tried to start. No full-suite log or session remained. Launched the
documented S/start-suite directly under the day wrapper and confirmed
gf236-full-suite and S/log/full.
S/log/full exited 0 with 1,180 Rust tests, 14 Node tests and 882 Python
tests including the same five optional skips. All three Clippy checks
passed again. Rechecked the diff and binaries. Repeated the registered
candidate commands in fresh work directories. Inspected all nine speed
rows and zero errors in S/log/candidate-small-sweep before marking it.
S/log/candidate-small-scans passed with frozen exit 1 and fresh exit 0.
Started S/log/candidate-nas-sweep.
S/log/candidate-nas-sweep reproduced all seven errors. Verified every
speed, error and corrected digest before signing for decision 5.
S/log/candidate-nas-scans passed, frozen exit 1 and fresh exit 0.
The [revised comparison](experiments/1586-cluster-stop.md) used the
same verified parent. No baseline changes.

## Retained checks

S/log/sealing and replay1 passed again with the revised build and 187
evidence hashes. S/log/cleanup checked both Cargo cache markers, paths,
open files and digest references before removing S/target and
S/target-diagnostic and unlinking work/tests. Keep the release binaries,
first and revised evidence, logs, receipts, comparison scripts, fixture
inputs and all regression dependencies. No active build is needed.

After cleanup use the following from the assigned checkout with a new
log name. The first job replays saved evidence, four audits and strict
comparisons. For the generated clients, controls and saved comparison
together use the second job instead. Neither starts a new sweep or scan.
Keep command output in the private job logs.

```sh
# Set S to the absolute primary work/s236 path.
source "$S/env"
"$D/run" 236 bash "$S/job" audit236 bash "$S/replay"
"$D/run" 236 bash "$S/job" clients236 bash "$S/retained"
```

S/log/post-cleanup exited 0 with S/retained. All 13 checker tests,
four independent client runs, six dense captures, six refusals and
retries, weak clock rejection, three CLI captures, 187 evidence hashes,
four audits and strict comparisons passed as specified. The three-worker
wide refusal returned to collected hits after 16 callbacks. Temporary
targets and the fixture link are gone. Scratch uses about 17 GiB.
Both reviews are complete. Leave ACTIVE through integration audit.
