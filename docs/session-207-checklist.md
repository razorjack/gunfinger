# Session 207 checks

- [x] Clean branch at the [brief](brief-207.md) base. Latest note 1286.
  Read filtered startup and assigned methods. Keep primary work/s207
  (S) and ACTIVE through integration. Initial space.py checks passed
  50 GiB on S and checkout, 319 GiB available. Use umask 077, affinity
  0–11 verified, at most 12 cores total, 16 GiB RAM and 20 GiB extra
  storage with 30 GiB headroom. Offline fabricated tests only.
- [x] Verify reconstruction on fixtures. Review independently before
  registration. Record the full commit in S/REGISTERED.
- [x] Verify 1280 provenance and reproduce the score. Match new files
  by query on omission. Check all partial placements and controls.
- [x] Report third windows, exact four-hit patterns and collateral losses.
  Independent final review, retest, replay, sign off.

## Protocol

[1290](experiments/1290-splice-evidence.md) follows the
[1220 method](research/2026-12-26-boundary-hits.md#coordinates).
Use the retained 1280 release evidence. No signal generation.
Verify the fixed checksum list, registration, source reconstruction,
archived binary and patch pins, logs, 1260 provenance, input selection,
1150 settings and outcomes. Compare the saved catalogue names, stats
and revisions, query paths, hashes, raw lines, selection, chain IDs,
fits and controls. Require exact baseline replay against retained 1260
reports and traces under the [1280 checks](session-206-checklist.md#design-and-scoring).
Reproduce the full 1280 result byte for byte including nonpartial
controls. Stop if any wrong addition differs by family, side, join,
onset, placement or file on omission within rule and phase.

For the 15 s cues A starts at 33 s (unique first) or 54 s (unique
last). The cue onset in query samples is 16000 or 55936 plus 0
or 64 plus 0 or 80000. The 12 s shared interval starts 24000 or
zero samples later. Its internal boundary with the unique part is
onset plus 24000 or 96000 respectively. Use this same time on A,
which plays continuously across it. No estimate from segment edges.
Retain the actual analysis span, clipped to 33 s, and fitted speed.
Undo the frame scale and check interpolation in 1/64 steps. A central
frame crosses only for start < boundary < exclusive end.

Check all reported segments including grouped files. Keep every
posting entry. Verify both query point indices and coordinates, frame
support, residuals, winning IDs where logged, counts and segment
levels. Assign interpolated query frames to 625-frame windows with
offset zero or 312.5. Retain the first longest run within two frames
inclusive, at least three hits. Cross-check two traversal orders.
Drop every crossing anchor entry in the fit, then repeat selection
including previously losing runs. Targets are descriptive only.
An internal pair has both central frames wholly within the copy.
The window towards the unique part is the earliest qualifying window
for unique first and the latest for unique last. Check the four
distinct pair combinations independently of the necessity test.

Each grid needs at least 240 hits and three windows on one segment.
Default uses the first alone. Shifted allows either. Count losses per
previously passing grid by failed minimum or both, and per file only
if no reported segment passes on any applicable grid. Preserve mixed
reasons and any alternative passes. Compare both selections for every
previously confident file. Count expanded query-file pairs, reports,
cue pairs ignoring placement and families separately. Match repeated
arms and commands by the full key and compare phases by the same
design coordinates. No pooling. Compare all A gains, the A-only subset,
A on the affected queries and previously confident A, B and C.

## Commands

From the checkout root let M be the primary checkout, D its
work/day-2026-12-26 and S its work/s207. Run each block inside
`"$D/run-207" bash` with umask 077. Keep S/timed for unique logs
with EXIT and /usr/bin/time -v resources, S/tests for fabricated
fixtures and S/replay.py for the scoped replacement of the 16-worker
pool in compatible_evidence.verify with ten workers. The subsequent
recount uses eight. Sequential, no builds or detached jobs planned.
The helpers live outside scripts/analysis to preserve the original
registration check over that whole directory.

```sh
set -euC
"$S/timed" fixtures "$S/tests"
# After independent review and registration commit only
git rev-parse HEAD >"$S/REGISTERED"
python3 -IB scripts/analysis/space.py 50 "$S"
"$S/timed" score python3 -IB "$S/replay.py" result.json
"$S/timed" tables python3 -IB scripts/splice/tables.py "$S/result.json"
```

S/tests.log passed ten new fixtures. S/fixtures.log also includes
the targeted 1220 and 1280 suites. Keep all records under S.

## First review

Independent read-only Sol high review prompted three changes before
registration. Require exactly three qualifying windows in the motif
table and count files satisfying it on every passing grid and segment.
Report before and after support by window and pair the losses with
A and across catalogues. Recheck the manifest digest from the pinned
list at the point of use. S/reviewed.log passed 32 fabricated tests,
including the four-window counterexample. No study outcomes inspected.

## Observation

S/REGISTERED contains `e8b9d118ae2cc0338ac2e5077eeb59c5efdbcf43`.
S/score.log ended EXIT=0 after 1:38.10, maximum RSS 314,880 KiB
(per timed command, not combined workers). The archived score matched
byte for byte across 23,040 reports. All additions matched by query
and file on omission. The recount covered 16,128 paired file checks
including absences. S/result.json has SHA-256

```text
3a1c240e794d1fa5e1279db11a8f38335688597118984e914e2e1bfcc06ea4f1
```

S/tables.log and the following descriptive checks ended EXIT=0.
Use fresh names when repeating. S/detail.py groups passing evidence,
entry counts and geometry. S/check.py recounts partial play levels
directly from both sets of reports. It verifies all 1,872 passing
segment observations under pair selection by reading original trace
IDs where present and using binary search over sorted residuals to
check window counts before and after exclusion. This total repeats
catalogues, phases and commands. Each confident file had one segment
passing on exactly one applicable grid. S/pairs.py compares grid
counts and losses by key across commands and checks later lines.

```sh
for check in detail check pairs; do
    "$S/timed" "$check" python3 -IB "$S/$check.py" "$S/result.json"
done
```

No failed runs, exclusions or changes to the protocol. See
[1291](experiments/1291-splice-results.md) through
[1294](experiments/1294-splice-source.md).

## Final review and replay

A fresh independent read-only Sol high review checked the retained
digest, paired outcomes and all 1,872 passing segments against the
traces. No blocking findings. Added the overlap across phases for
older errors to 1293. S/phase.py verified the paired counts and
absence of the exact 1221 pattern on the qualifying grids. Some
historical names in ADR text and a synthetic filename template in
source survived local output filtering. No restricted inputs opened.

S/tests-final.log passed all 32 offline fixtures. S/replay.log ended
EXIT=0 in 1:40.58 (315,204 KiB maximum RSS). S/compare.log confirmed
byte equality. Tables and all four checks agreed on repeat, ignoring
the wrapper PID. S/records.py checks lengths, links and index. Both
working and staged verdict diffs must stay empty. Keep ACTIVE for
integration. No build, detached process or temporary audio to remove.
Retain one copy of the verified score and the logs for both attempts.

```sh
set -euC
"$S/timed" tests-final "$S/tests"
python3 -IB scripts/analysis/space.py 50 "$S"
"$S/timed" replay python3 -IB "$S/replay.py" replay.json
"$S/timed" compare cmp "$S/result.json" "$S/replay.json"
"$S/timed" tables-final python3 -IB scripts/splice/tables.py "$S/replay.json"
for check in detail check pairs phase; do
    "$S/timed" "$check-final" python3 -IB "$S/$check.py" "$S/replay.json"
done
"$S/timed" records python3 -IB "$S/records.py"
```
