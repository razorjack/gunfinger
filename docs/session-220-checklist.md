# Session 220 checks

- [x] Verify the [base and branch](brief-220.md), clean checkout, primary
  work/s220 (S) and ACTIVE. Linux, affinity 0–11, 32 GiB RAM. Reserve
  150 GiB scratch plus 30 GiB headroom. Check space at S before jobs.
- [x] Review the design and method independently. Commit the registration
  and record its full revision in S/REGISTERED before measurement.
- [x] Pin scripts and binaries. Run 1410 against the unchanged parent.
- [x] Verify parent small then NAS. Check each sweep before the five
  scans, calibration, strict comparison and fresh parent snapshot.
- [x] Extract the operation. Test before grouping and compare a separate
  Rust client with explicit calls. Check the direct CLI pair and full suite.
- [x] Pin the candidate diff and builds. Repeat both scales against
  the frozen reports and verified parent. Check all non-wall fields.
- [x] Review independently, verify retained evidence, inspect protected
  diffs, commit locally and leave S/WORK-DONE for integration.

## Plan

Use one method choice for fitted, fitted with shifted grading or single
pass. Pair preparation with that method and derive the report identity
before loading or from the result. Keep the current profile as an input
precondition. Reuse the gap operation with the actual sample ranges
visible to the comparison. Test a constructed conflict on the path
between the first search and grouping. Leave masking on its existing
unshifted rule. Keep the original probes and scoring programs intact.

## Registration

The independent method review added decoder digests, controls for
different-speed suppression, fractional boundaries and grouped coverage,
a sorted progress comparison and checks of other catalogue callers.
The original end-to-end tests cover batches, index reuse and masking.
The 1410 observer calls the old join directly. Neither exercises the
new boundary before grouping. Keep both and test that path separately.

Use the private session runner for every command. S/job checks affinity
and free space, records arguments, resources and exit in S/log. The
first build stopped before Cargo because the toolchain was absent from
PATH. Use the installed stable toolchain directly (base-build-path).
Build with `bash "$S/build" base` and later `candidate`, separate targets.

## Parent

Registration `5a61b7ffa21245bf1b5e6ffaccd0285939d8129e`.
S/method.sha covers the build runner, checked tools and decoders.
S/base-source.sha covers the unchanged crates and S/base.sha the
executables. S/direct.sha and S/protocol.sha bind the comparison
scripts. S/log/base-direct records `bash "$S/direct" base first repeat`.
The original fixture and both evidence files stay under S.

Use S/job with `bash "$S/reg" BUILD SCALE sweep` for base then candidate,
small then nas. Logs use BUILD-SCALE-PHASE. Under the primary regression
lock S/stage.py verifies revisions and copies the frozen inputs into
S/BUILD/SCALE. S/reg uses the [checked command](evaluation.md#check-the-frozen-development-sweep).
Inspect S/verify.py output and the run verdict. Only then record
`sha256sum "$r/development-sweep.json" >"$r/INSPECTED"` with r the
run directory. Replace sweep by scans to verify that receipt, audit,
run the five [commands](evaluation.md#run-the-development-scans) in
order and calibrate. Compare strictly against December 15. Check all
reports against the corrected 211 evidence by digest and payload,
dropping only wall_seconds from scans. Verify the fresh parent copies
and provenance before using them as the second strict reference.

Parent small passed the sweep and audit. All six reports matched the
corrected payloads. Strict against December 15 exited 1 on the five
expected changes. Verified fresh-small against the reports and input
provenance. Continue with the NAS parent.
The NAS parent retained every known error. The audit and scans
passed under decision 5. Verified fresh-nas. Both strict exits were 1
with exactly the changes from 211. See [1423](experiments/1423-parent-scans.md).
The crates still matched the assigned base after both verifications.

## Candidate checks

S/freeze writes the binary Git diff against the registration and hashes
the candidate crates. The first targeted run found a redundant clone
in a new assertion. Used a borrowed slice. S/log/candidate-targeted2
then passed formatting, offline workspace Clippy with warnings denied,
360 core, 131 CLI and 11 regression release tests, no ignored tests.
S/testing.sha binds the patch, source manifest and targeted scripts.

Use S/job for the following commands, in order.

```sh
bash "$S/build" candidate
bash "$S/direct" candidate pair
bash "$S/client"
python3 -EsB "$S/smoke.py" smoke
```

S/client builds [the independent client](research/identification-client.rs)
with the candidate release core, Rust 2024, optimisation and warnings
denied. Verify the input inventory of S/first and run the executable
in S/first/inputs. The client decodes those WAVs, checks the PCM against
the sample bytes, builds two indexes and compares public calls without
using any CLI code. S/smoke.py uses the fixed parent generator again in
an isolated directory. Check both commands on the same files, including
a stereo FLAC conversion of the short query and a bad input in one batch.

For full checks use detached tmux session gf220-full-suite, S/job
gf220-full-suite and `bash "$S/check"`. Check S/log/gf220-full-suite
for the exit line and S/suite.sha for the inputs before resuming.
The targeted and full suites use a temporary work/tests link to S/tests.

Candidate-build, pair-direct and client exited 0. The first additional
smoke comparison stopped at partial batch equality after the first six
pairs passed (S/log/smoke, exit 1). Keep both captures and inspect
the fields before proceeding.
Only an FFmpeg diagnostic address differed in the failed pair. The
first replay stopped with a missing final saved field (S/log/check-smoke,
exit 1). The runner checkpointed before attaching that last copy.
Use the retained final files and verify them against each checkpoint.
S/log/replay-smoke exited 0. S/replay-smoke.py reads both retained
final reports, requires exactly one FFmpeg address per partial batch
diagnostic and compares everything else, including raw report bytes.
It also verifies the three original captures against the executables
and calls the unchanged checker. See [1424](experiments/1424-shared-cli.md).

The full suite exited 0 in 34:18.24 (indicative, maximum RSS
1,768,204 KiB). Formatting and all three Clippy passes succeeded.
1,163 Rust tests passed with none ignored and all 14 page tests passed.
Python ran 863 with five optional skips. Verified the tested diff,
source inventory, checker, binaries, decoder hashes and fixture captures.
The detached session finished and removed its temporary link.
The skipped checks require BLEND_PROBE, GAIN_PROBE, PASSAGE_PROBE,
SPECTRAL_PROBE and STABILITY_HELPER. No optional binaries were supplied.

## Interface

The [core operation](../crates/gunfinger-core/src/identify.rs) pairs
the method with the raw index after cache handling. Unlike the
[sketch](research/2026-12-27-libgunfinger.md#proposed-rust-boundary),
the method includes grading at construction. Single pass with shifted
grading has no representation. The CLI still rejects the conflicting
flags before opening files. Mode selects a ladder per call. The API
uses the existing worker count and progress convention. It assumes
a raw current-profile index and canonical samples, like the underlying
infallible search. It does not validate arbitrary external inputs.

The result includes the sample ranges from the recovery calls alongside
unrounded stretches. The lower-level OverGaps gained the same ranges.
Callers constructing it or destructuring every field need to account
for the new field. The confidence string retains play=max-segment.
There is no new grouping version or report schema. The CLI computes
the planned revision before opening an index and uses the actual
indexed revision on output. Masking keeps unshifted options.
The CLI still controls cache loading, flags, explain and stats.
The harness uses its own lower-level searches.

## Candidate regression

S/candidate-pins.sha and S/candidate.sha bind the tested diff, sources,
checks and release executables. The small audit passed. Both strict
verdicts matched expectations (fresh 0, December 15 exit 1), including
all five changed reports. The comparison of full payloads and calibration
also passed. Repeat with nas, keeping the small stage intact.
The NAS candidate sweep matched the corrected digest. All seven wrong
answers and their fitted evidence matched the parent. Inspected the
individual errors and speed rows before the pre-scan audit.
Both fresh strict comparisons exited 0 and both December 15 comparisons
exited 1. See [1425](experiments/1425-shared-regression.md). The NAS
stage matched all six corrected reports. S/seal records the reports
and receipts in S/evidence.sha. S/replay checks the hashes, original
fixture captures, four sweep audits, inspection receipts, individual
command exits, comparisons and both fresh snapshots under lock.

## Final review

The independent review found no blocking change. The new operation
finishes grouping before the CLI clears progress and records search
duration. The original CLI comparison captured pipes. To check a
terminal too, S/terminal-check.py ran both binaries on the same
synthetic mix, using a pseudo-terminal for stderr. The initial script
name shadowed Python's tty module and setup stopped (S/log/terminal).
Renamed the script without editing it. S/log/terminal-check and
[1424](experiments/1424-shared-cli.md) record the matching bytes.
Run `python3 -EsB "$S/terminal-check.py" check` on the saved streams.
The review also noted the pending sentence in ADR 0031. Its status
text predates this implementation. See [1425](experiments/1425-shared-regression.md)
and the [handoff](session-notes.md#session-220) for completion.

S/clean verified the build cache signatures, temporary test directories,
fixture locations, open files and checksum dependencies. Removed the
two Cargo targets, temporary tests and redundant generated inputs and
states. Retained the first inputs for S/client-bin, final report files
for S/replay-smoke.py, terminal streams and all regression dependencies.
S/log/final-check exited 0 after cleanup. The 17 client rows matched
the original output. Formatting, 13 checker tests, terminal streams,
both supplementary reports, the three 1410 captures and all four sweep
audits passed again. Verified S/final.sha and the unchanged crate diff.
