# Session 230

- [x] Check branch and base in the [brief](brief-230.md), active marker,
  scope, offline tools and budgets. The primary checkout holds S = work/s230
  and D = work/day-2026-12-29. Use absolute D/run 230 for all jobs,
  230-review for sequential read-only reviews while computation is paused.
  S/resources records CPUs 0–5, 16 GiB RAM limit, 45 GiB scratch and
  the 125 GiB space check including peer and free space.
- [x] Verify development provenance, scope and release fixtures.
- [x] Review, register both comparisons and write S/REGISTERED.
- [ ] Measure inventory and retrieval separately. Audit denominators.
- [ ] Final review, retest, replay, remove disposable audio and hand off.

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
