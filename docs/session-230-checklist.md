# Session 230

- [x] Check branch and base in the [brief](brief-230.md), active marker,
  scope, offline tools and budgets. The primary checkout holds S = work/s230
  and D = work/day-2026-12-29. Use absolute D/run 230 for all jobs,
  230-review for sequential read-only reviews while computation is paused.
  S/resources records CPUs 0–5, 16 GiB RAM limit, 45 GiB scratch and
  the 125 GiB space check including peer and free space.
- [x] Verify development provenance, scope and release fixtures.
- [x] Review, register both comparisons and write S/REGISTERED.
- [x] Measure inventory and retrieval separately. Audit denominators.
- [x] Final review, retest, replay, remove disposable audio and hand off.

## Preparation

The private S/job wrapper records the command, affinity, free space,
time, peak memory and exit. It limits FFmpeg to one CPU and filter thread.
Use Python 3 with bytecode off, stable Rust and cached dependencies only.
S/prepare.py checks the two development plans against the archived inputs,
projects membership onto their eligible files, verifies 32 index lists
and all deck roles, then links only the retained 32 sources for read-only
decoding. All 32 decode digests matched (preflight.log). No store reads
or writes. Keep the input pins, roles and reports private.
With R = docs/research/version-opportunities, run under the session wrapper
from the repository root with absolute S and R as above.

```sh
"$S/job" preflight python3 "$S/prepare.py" first
"$S/job" build python3 "$R/build.py" "$S/build"
"$S/job" fixture python3 "$R/fixture.py" "$S/fixture" "$S/build"
"$S/job" tests python3 "$R/test_opportunities.py"
```

All four exited 0. The release fixture checks both builds on a generated
pair and an omission. The 13 invented tests include missing and split
support, copies, unsupported mode, clipping and ties.

## Method review

The independent review reproduced a list/set mismatch on saved windows
and a one-sample loss at the crop boundary. Restore sets on input and
retain integer support. Check stages per observation and joint results
by arm and ordered pair. Specify later exposure review, transfer side
and the joint stop. Repeat the three preparation commands with suffix
2 on log names and build and fixture directories. The two release builds,
omission fixture and 15 tests including saved-log evaluation passed.

## Registered run

S/REGISTERED contains `6fc0bb179054ece74b7d45d52ea29cbbf862686a`.
The private S/measure script checks the revision, then runs the commands
below in order under S/job. The detached job uses the private tmux socket
opp230 and session opp230primary with the same wrapper inside and out.
S/inventory.log exited 0. S/intake.json includes the replay and capacities.

```sh
python3 "$R/intake.py" "$M/work" > "$S/intake.json"
python3 "$R/capture.py" "$S/first" "$S/build2"
python3 "$R/evaluate.py" "$S/first" > "$S/result.json"
```

## Capture and replay

S/capture.log and S/evaluate.log exited 0. Both clients read the same
renders. The combined render, two searches per cell and capture took
7 min 38 s on a shared host. FFmpeg printed seven pairs of BOM and
GEOB frame warnings. All renders passed the 1000 duration check and all
source decode hashes matched. The peak process RSS in the capture log
was 90,792 KiB. No performance inference. The detached job ended.

Run `"$S/job" audit "$S/audit"` to check the closed observations and
the archived confident multiplicities. Keep S/aggregate, S/detail and
S/family-counts private. The latter two use S/detail.py with R and
scripts/analysis on PYTHONPATH and S/families.py respectively.
S/evidence.sha records inputs, builds, scripts and outputs. The script
S/replay additionally checks tests, formatting and the inventory, parses
the retained fit traces again, compares the full ordinary outputs and
recomputes nominations, per-direction counts, paired sets and tables.
Run once per new suffix. The first replay and audit exited 0.
The grouped family comparison independently joins the two membership
conditions in S/first/cells.json.

```sh
"$S/job" replay "$S/replay" replay
python3 "$S/families.py" > "$S/family-counts"
```

## Final review

S/boundary.log preserves the invented failure (exit 1).
[1525](experiments/1525-sample-intercept.md) records the correction
and repeat criteria. Clarified the full denominator and added direct
loss reasons. Build, tests and fixture with suffix 3 all exited 0.

Use the following for the final evidence. The earlier S/replay requires
the seconds-based reader from the registration. The revised trace at
`ed6a74a3` retains S/first/clean.txt as the ordinary output. S/retrace.py
checks all pinned source and render bytes before and after the trace
and seals the new observations in S/corrected. It requires the renders
and is a historical command after cleanup.

```sh
"$S/job" retrace env PYTHONPATH="$PWD/$R:$PWD/scripts/analysis" python3 "$S/retrace.py"
"$S/job" corrected-check "$S/final-check" corrected-check
```

S/check-repeat.py checks all fitted windows and anchors by query,
including suppressed fits. It compares all existing counts and every
crop, then verifies the loss counters. The corrected summary, detail
and family scripts read the new capture. Retain the old reader's
outputs and both private traces for comparison.

The repeat used 3 min 28 s on the shared host. S/retrace.log and
S/corrected-check.log exited 0. [1525](experiments/1525-sample-intercept.md)
records the comparison. S/retention recorded S/final.sha, including
the original S/evidence.sha. After verifying both captures, S/clear-audio.py
removed the 32 scratch links, 156 renders, 188 PCM streams and nine
invented files. Originals stayed read-only. S/retention.log and
S/cleanup.log exited 0.

For an integration replay use a fresh suffix in both positions below.
Run from the branch root with the primary work directory and its
absolute session wrapper. No audio or build target is needed. The script
reads the permitted metadata pins and archived development results.
It checks both receipts, the inventory, retained detection and anchor
records, blind nominations, joint counts, family tables, links,
formatting and all 17 invented tests.

```sh
# Set M to the absolute primary checkout.
export D="$M/work/day-2026-12-29" S="$M/work/s230" Q="$M/work/s168"
export R=docs/research/version-opportunities
"$D/run" 230 "$S/job" final "$S/final-check" final
```

S/final.log exited 0 after audio cleanup. The replay matched all
1,541 fits, 720 crops, earlier counts and new displacement checks.
Removed only the three disposable Cargo targets after checking their
cache signatures (S/targets.log, exit 0). Keep the release clients,
private evidence and ACTIVE for integration. No restricted suite.
