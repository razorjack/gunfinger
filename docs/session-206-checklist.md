# Session 206 checks

- [x] Clean branch at the [brief](brief-206.md) base, latest note 1274.
  Read filtered startup and assigned material. Keep primary work/s206
  (S) and ACTIVE through integration. Initial space.py passed 90 GiB on
  checkout and S, 319 GiB available. Use umask 077, wrapper affinity
  0–31 checked, at most 16 jobs together, 24 GiB RAM, 60 GiB additional
  storage and 30 GiB headroom. No network or private tests.
- [x] Check isolated release probe and fixtures. Review before freezing.
- [x] Record registration SHA and replay 1260.
- [x] Verify the unchanged searches.
- [x] Run one alternative, score, check tables, review and replay.

## Preparation

S/public runs scripts/check-public.sh with 13 workers, scratch build
and temporary files, redirecting work/tests to S/fixtures and removing
only that link on exit. See S/public.log and S/public.time.

S/rust-tests.log failed the strongest-pair fixture. A slope difference
of 0.012 from the alignment across 625 frames gives 7.5 frames, beyond
6.5. Changed the fixture to 0.008 (5 frames). S/verify-initial.log
correctly rejected the old copy after that edit. S/prepare2.log and
S/rust-tests2.log passed with just those four fixture speeds changed.
S/tests.log passed 86 synthetic tests. No observation before registration.

## Design and scoring

[1280](experiments/1280-compatible-speeds.md) tests discovery through
the final play. Process each of the existing 12-window blocks separately.
All queries here fit in one. Preserve the usual stable distinct order.
If any two winners of a file link, leave that file alone. Otherwise
examine all its raw pairs in stable window then descending hit order,
ties in ladder and cluster order. Enumerate earlier index first then
later index, keep the first maximum summed hits. Use the actual fitted
matcher predicate, including the 0.006 speed limit and stronger gap
requirement. Append missing endpoints after winners in their windows,
once each. If no pair links, keep only the winners.

One extra raw copy and stable sort in the probe. Pair comparisons are
at most quadratic within a file and block, stopping beyond three
windows. At 82 rungs and three lines each, at most 246 raw lines per
file and window. At most two more lines and two new disjoint proposals
per file in one block, since each new chain must consume a restored
line. A chain cannot include two lines in a window. Scores select
candidates only. The original refinement counts its own hits, never
adds counts from competing paths, and either grid must pass alone.
A restored endpoint can link to other windows too. Strong accidental
pairs can win and unplayed copies can qualify independently. Across
blocks even a previously linked path could change. No such test here.

Use the [1260 design](session-203-checklist.md#comparisons), including
both sides, cuts, fades, blends and both onsets. Replay the archived
score first including 48 clean historical positives per command, all
1150 checks, substitutions, regenerated PCM and membership. Use the
original short slot numbers only, 168 batches per selection. Compare
fresh stats, normalized full reports (check query and library paths
and revisions locally, ignore query mtime), and all prior trace events.
Require equality of raw lines between selections and of first-pass
evidence between commands. This repeats selection independently on
every query. Reconstruct winners, added lines, proposals and selected
IDs, fit thresholds, spans and counted hits. Bind surviving segments to
reported plays, including same_audio. Verify first-grid evidence and
levels. Preserve both suppressions and record their losses.

Each aggregate value pairs count with distinct family count. Keep exact
file-set transitions, each placement and combined, also by side, join
and onset. Count wrong file additions and drops even on a swap or beside
a correct answer. Affected means at least one wrong file, substitution
means wrong without A when indexed. For timing compare early and late
source presence and clean status separately. Split resolved differences
into both successful or both unsuccessful, and count newly split pairs.
Trace each member of the 28 and 39 through proposed and selected chains,
fits, nonempty measurements, local confidence, reported segments and
final names. The cohorts require baseline shifted A at only one end
and no proposal at the other. The full comparison includes unchanged
pairs. The harm criterion includes unshared and unrelated controls.
Any control error in the alternative counts against it. Finish the
census on harm, stop for failed integrity. No experimental detections
enter product results. A product change requires separate authorisation
and both staged regressions, with sweep inspection before scans.

## Commands

From the checkout root export M as the absolute primary checkout,
D as its work/day-2026-12-26 and S as its work/s206. Run blocks inside
`"$D/run-serial" bash` with umask 077. Use installed stable Rust, locked
offline dependencies, Python 3.11+, FFmpeg, FFprobe and Node 22.7+.
S/env sets the installed stable PATH, TMPDIR=S/tmp and CARGO_TARGET_DIR=S/target.
S/timed NAME command writes NAME.log with final EXIT and NAME.time from
/usr/bin/time -v. Check each exit. Timings are indicative, including
probe overhead. The extra local measurement from 1260 never feeds a report.

Original preparation in empty scratch apart from ACTIVE, logging
helpers and temporary directories. Inspect S/src/probe.diff, the
insertion-only delta from the checked 1260 probe. Use unique log names.

```sh
set -euC
source "$S/env"
python3 -IB scripts/analysis/space.py 90 "$S"
"$S/timed" public "$S/public"
"$S/timed" tests "$S/tests"
python3 -IB scripts/analysis/compatible_probe.py prepare
(cd "$S/src" && cargo test --jobs 2 --frozen --release --no-default-features -p gunfinger-core --lib compatible_tests -- --test-threads=1)
(cd "$S/src" && cargo build --jobs 2 --frozen --release --no-default-features -p gunfinger)
sha256sum "$S/target/release/gunfinger" "$S/src/probe.diff" >"$S/pinned"
```

Search at registration only, after writing the full commit ID alone
to S/REGISTERED. Run one command at a time, 16 groups with one CLI job
each. S/job uses the following order. A separately authorised repeat
needs the registration checkout, checked sources, matching build pins
and fresh paths for each run, score and log.

```sh
set -euC
source "$S/env"
test "$(git rev-parse HEAD)" = "$(cat "$S/REGISTERED")"
sha256sum -c "$S/pinned"
a=scripts/analysis
"$S/timed" prior python3 -IB "$a/compatible_run.py" prior "$S/prior.json"
python3 -IB "$a/space.py" 90 "$S"
"$S/timed" baseline python3 -IB "$a/compatible_run.py" baseline "$S/run-base" "$S/prior.json"
"$S/timed" identity python3 -IB "$a/compatible_evidence.py" "$S/run-base" "$S/baseline.log"
python3 -IB "$a/space.py" 90 "$S"
"$S/timed" pair python3 -IB "$a/compatible_run.py" pair "$S/run-pair" "$S/prior.json"
"$S/timed" score python3 -IB "$a/compatible_score.py" "$S/run-base" "$S/baseline.log" "$S/run-pair" "$S/pair.log" "$S/result.json"
```

After cleanup, scorer only. Keep both prior archives and S/src, pins,
manifests, reports and cli.log files. Use fresh output names.

```sh
set -euC
sha256sum -c "$S/results.sha256"
"$S/timed" replay python3 -IB scripts/analysis/compatible_score.py "$S/run-base" "$S/baseline.log" "$S/run-pair" "$S/pair.log" "$S/replay.json"
cmp "$S/result.json" "$S/replay.json"
```

## First review

Independent read-only Sol high review prompted checks of legal raw
links and their complete loss for each cohort miss. Verify per-chain
first-grid measurements before suppression, including unreported fits.
Treat identical cues only as a compatibility check. Added fabricated
tests for swaps and cohort membership. Some historical references in
startup and method output escaped filtering, including in review.
No private inputs were opened. Keep output filtering conservative.

S/public.log ended EXIT=1 in 13:20.85. The temporary exclusive-lock
fixture refused reopening after release. S/isolate.log passed the exact
test alone. Repeat the unchanged public suite separately. Preserve both
attempts. S/build2.log passed in 23.28 s (maximum RSS 693,944 KiB).
S/pinned fixes the binary and diff. No detector changes in review.

S/tests2.log passed 88 tests. S/sources.log passed, both pins matched.
After commit start S/job under the wrapper on S/sock, tmux session
gf206pair26. Verify the last line of S/job.log and each component log.
Run S/timed public2 S/public separately, retaining the link guard.

## Observation

S/REGISTERED contains `094273e65b14f6b8c0ff70f887bf4c6006a63a45`.
Launched gf206pair26 on S/sock. S/prior.log ended EXIT=0 in 34.41 s
(maximum RSS 141,760 KiB). The full archived score matched byte for byte.
S/baseline.log ended EXIT=0 in 10:47.43 (74,288 KiB).
S/identity.log verified all 11,520 reports and traces and ended
EXIT=0 in 22.36 s (77,124 KiB). Started the pair run only after
both checks passed. Maximum RSS figures are per timed command,
not sums over concurrent workers.
S/pair.log ended EXIT=0 in 11:28.30 (73,996 KiB). S/score.log verified
both selections and ended EXIT=0 in 47.98 s (103,972 KiB). S/job.log
ended EXIT=0 in 24:00.59. The detached job finished. No integrity
failures, exclusions, retries or tuning in the registered comparison.
See [1281](experiments/1281-compatible-results.md) through
[1286](experiments/1286-compatible-work.md). The harm test failed.

## Cross-checks after scoring

S/recount.log passed 1,808 aggregate and family comparisons directly
from the plays of all 23,040 reports. S/tables.log failed in a display
helper looking for a selected count. Use proposals minus first
suppressions. S/tables2.log and S/extra.log read the registered tables.
S/diagnose.log checks additional details on partial cues only. Check
all proposals against selected and fitted chains by ordered line fields,
match previous chains and reported segments for each file that had a
proposal and compare added wrong files by query across catalogues.
Read the grids directly for every gained file and remaining cohort miss.
These checks, including identifying the passing grid, are descriptive.
All corrected checks ended EXIT=0. Repeat inside the wrapper.

```sh
for check in recount tables extra diagnose; do
    python3 -IB "$S/$check.py"
done
```

## Final verification

A fresh independent read-only Sol high review checked every report
digest and confident play, wrong additions across catalogues and the
67 recovered fits in the partial traces. Clarified the fit counts
per affected file and common trace overhead in 1286. No change to
the registered helpers, criteria or score. As in the first review,
some historical references survived startup filtering.

S/public2.log ended EXIT=0 in 12:34.02 (466,316 KiB). Formatting,
both Clippy checks, 1,151 Rust tests, 14 page tests and 45 Python
tests passed without skips. The isolated fixture and both public
runs redirected work/tests and removed their link. No private suite.

S/cleanup.log ended EXIT=0 after verifying all inputs and outputs,
removing 8,112 generated inputs, 672 temporary stores, the disposable
build and fixture directories. Retain the 3.8 GiB audit directory.
S/results.sha256 includes registration, build pins, both manifests
and logs and the score. The baseline and pair frozen manifest digests
and result.json digest respectively are

```text
e3c5c79a5f72fe2c9da41a5661f5b62123da9a81a519b3dee34920c68baba3b8
4e3723f907077a6b29ed7724700bb1d025fe295463534bee76ece6c0b343d700
461d7fd8b9325ed9681296311195dff6da0ea2751ed87e1aea9cc626dae12d1c
```

S/tests-final.log passed 88 tests. S/replay.log verified both runs
after cleanup in 43.56 s (103,540 KiB). S/compare.log confirmed byte
equality. S/recount-final.log, S/tables-final.log and S/diagnose-final.log
repeated the checks. All ended EXIT=0. Verified all 12 pins, exit
lines, note lengths, links and index. Both protected files had empty
working and staged diffs before both commits. Keep ACTIVE for integration.
