# Session 203 checks

- [x] Clean branch at the [brief](brief-203.md) base, latest note 1253.
  Keep ACTIVE in primary work/s203 (S) through integration. Startup
  space.py passed 90 GiB on S and checkout, 320 GiB available. Use
  umask 077, CPUs 0–31 checked, at most 16 workers together, 24 GiB
  RAM and 60 GiB additional storage with 30 GiB headroom. All scratch
  under S. Use the offline serial wrapper throughout.
- [x] Verify public fixtures, fabricated tests and release probe.
- [x] Independent review before registration, then record REGISTERED.
- [x] Freeze inputs, reports and traces. Check controls before analysis.
- [x] Verify paired outcomes, review, clean and replay.

## Preparation

S/prepare.log passed. Inspected all additions in the four-file diff
from 1250. Its source inputs match the assigned base. S/tests.log
failed on the fabricated short margin. A cue at 12 s ends at 27 s,
so ending the fit just before 28 s still leaves more than the required
2,560 samples. Move this fixture end to 27 s and repeat unchanged.

S/tests2.log passed 65 fabricated tests. S/design.log checked the pins
and 24 designs only. No observation or scoring before registration.

## Comparisons

[1260](experiments/1260-short-timing.md) uses 24 repeated families.
The two partial cues have 3 s unique first (before) or last (after)
and 12 s copied. Include cuts, fades and blends at 16,000 and 55,936
samples. Each rule, arm and phase gives 288 partial pairs plus 144
each unshared, unrelated and fully shared. A starts at 33 and 54 s
in the reference respectively. Relative to the query's 128-sample
grid these are 64 and 0 samples at the original phase. B is another
32 samples on, C like A. At +64 the A and C residues reverse. Both
onsets move 8 ms relative to both window grids. Only within a phase
does the delay preserve window geometry. Compare net source losses
(losses minus gains) by nominal alignment with A, crossing the two
phases within each side. Repeated joins and placements add no families.

Check all 5,760 historical reports against their manifests and 1150
summaries. Rebuild all WAVs with the 1150 substitutions and hashes,
verify every delayed sample and zero padding, then use numbered paths
and the 18-query batch runner from 1200. Check peak membership and
library revision against the actual inputs. Freeze inputs before search,
all 17,280 reports and traces before joining outcomes. Require exact
statistics and per-file segments under each rule at historical length.
Compare the same files and segments after adding padding. Record any
differences separately. Expand same_audio. Count each confident role
once per query. A is the source when indexed, B/C unplayed on partial
inputs even on omission. On fully shared inputs report all compatible
roles only. Count changes of the affected set (any B/C) separately from
individual file additions and drops. Retain the full set transition
matrix, including blanks, in each cell. Never add across rules or arms.

Use the [1250 definitions](session-202-checklist.md#comparisons) for
chains, margins, fit equivalence over 36 s, nearby hits and winners.
Check the span cap at the actual duration. Audit both suppressions,
chains below ten hits, empty fits, the 60-hit reporting floor and
agreement with reported segments. Compare only a single measured fit
per file at both ends. Record other cases separately. On a crossing,
check each grid passing on the successful end for hits below 240,
windows below three or both on the other end. Under shifted either
grid suffices. Separate changes of the local test, changes in the
reported names and changes after rounding the span start down.

Count a report change as restored only if both fits were reported,
playback matches, translated endpoint predictions agree within 1e-8
reference frames and both hops are 128. Require different phases,
an unchanged early start and a later span extended left in silence
to restore phase. Require 1,024 samples plus 12 hops of silence at
both ends of each fit. Require the early test result and all winning
hit identities with multiplicity per translated window on every
applicable grid in both controls. Retain separate counts for exact
fit and chain agreement. The control cannot create a missing fit,
repeat suppression or establish what a modified product would report.

## Reproduction

From the checkout root export M as the absolute primary checkout,
D as its work/day-2026-12-26 and S as its work/s203. Run each block
inside `"$D/run-serial" bash`. Use installed stable Rust with cached
dependencies, Python 3.11+, FFmpeg, FFprobe and Node 22.7+. S/timed
NAME command records NAME.log, EXIT and NAME.time from /usr/bin/time -v.
Timings are indicative.

```sh
set -eu
umask 077
export PATH="$HOME/.rustup/toolchains/stable-x86_64-unknown-linux-gnu/bin:$PATH"
export TMPDIR="$S/tmp" CARGO_TARGET_DIR="$S/target"
mkdir -p "$TMPDIR"
(cd scripts/analysis && python3 -ESB -m unittest -v test_short_timing test_period test_boundary_hits test_shared_length test_shared_signals)
```

Scorer only in the final tree. Retain the 1150 archive, numbered
reports, cli.log files, manifests, pins and diff. Use new output names.

```sh
sha256sum -c "$S/results.sha256"
pin=$(awk '/^Frozen evidence / {print $3}' "$S/search.log")
python3 -IB scripts/analysis/short_score.py "$S/run" "$pin" "$S/audit.json"
cmp "$S/result.json" "$S/audit.json"
```

Original setup and search, for the record only. This block requires
an empty scratch area apart from ACTIVE, the registration marker,
temporary directory and logging helpers. For a repeat with the
retained evidence use the next block instead.

```sh
python3 -IB scripts/analysis/space.py 90 "$S"
set -C
test ! -e "$S/src" && test ! -e "$S/pinned" || exit 1
mkdir -p work "$S/fixtures"
ln -sT "$S/fixtures" work/tests
scripts/check-public.sh
unlink work/tests
python3 -IB scripts/analysis/space.py 90 "$S"
python3 -IB scripts/analysis/short_timing.py prepare
(cd "$S/src" && cargo build --frozen --release --no-default-features -p gunfinger)
sha256sum "$S/target/release/gunfinger" "$S/src/probe.diff" >"$S/pinned"
test "$(cat "$S/REGISTERED")" = "$(git rev-parse HEAD)"
python3 -IB scripts/analysis/space.py 90 "$S"
test ! -e "$S/search.log"
python3 -IB scripts/analysis/short_timing.py "$S/run" >"$S/search.log" 2>&1
pin=$(awk '/^Frozen evidence / {print $3}' "$S/search.log")
python3 -IB scripts/analysis/short_score.py "$S/run" "$pin" "$S/result.json"
```

A separately authorised repeat uses a linked checkout of the registration
commit in the same repository. Keep S/REGISTERED, S/src, S/pinned and
the original run intact. Verify the retained probe before building
and require the original pins. Stop on mismatch. Use a fresh run
directory and log and score names. Check each exit line. Allow one
CLI job per group and 16 groups together.

```sh
set -euC
test "$(cat "$S/REGISTERED")" = "$(git rev-parse HEAD)"
python3 -IB scripts/analysis/space.py 90 "$S"
(cd scripts/analysis && python3 -ESB -c 'import short_timing as t; t.probe()')
(cd "$S/src" && cargo build --frozen --release --no-default-features -p gunfinger)
sha256sum -c "$S/pinned"
python3 -IB scripts/analysis/space.py 90 "$S"
"$S/timed" search-repeat python3 -IB scripts/analysis/short_timing.py "$S/run-repeat"
test "$(tail -1 "$S/search-repeat.log")" = EXIT=0
pin=$(awk '/^Frozen evidence / {print $3}' "$S/search-repeat.log")
"$S/timed" score-repeat python3 -IB scripts/analysis/short_score.py "$S/run-repeat" "$pin" "$S/result-repeat.json"
cmp "$S/result.json" "$S/result-repeat.json"
```

## First review

Independent read-only Sol high review found three gaps. Separate local
shortfalls by the reporting stage at both ends, including crossings
that do not change a name. On identical cues use only compatible
file counts, blank counts and exact transitions. Rebuild all placement
digests independently in memory from the full historical PCM during
scoring. S/tests3.log passed all 66 tests, including swapped placement
digests, compatible roles and unreported crossings.

S/public.log ended EXIT=0 in 12:59.14, maximum RSS 1,777,944 KiB.
Both Clippy checks, formatting, 1,151 Rust tests, 14 page tests
and 45 Python tests passed without skips. Redirected work/tests
to S/fixtures and removed the link and empty work afterwards.
No private suite. Resource figures in S/*.time are per command.

S/build.log ended EXIT=0 in 12.09 s, maximum RSS 945,912 KiB.
S/pinned records the binary and probe diff digests. After the commit
write the full ID alone to S/REGISTERED. Launch S/job under the wrapper
in tmux session gf203short26 on S/sock. Require EXIT=0 in S/search.log
before S/timed score. Use at most 16 parallel groups, one job per CLI.

## Observation

S/REGISTERED contains `1eb8d44f5b7d0e668d751869c47cff7d26766dff`.
S/search.log ended EXIT=0 in 14:16.85, maximum RSS 63,500 KiB.
The detached session finished. S/score.log ended EXIT=0 in 33.09 s,
maximum RSS 140,484 KiB. All 240 batches, controls, 5,760 historical
replays and 17,280 report checks passed. The main recovery prediction
failed. See [1261](experiments/1261-short-results.md), [1262](experiments/1262-short-fits.md)
and [1263](experiments/1263-short-phase.md). S/results.sha256 records
run/inputs.json, run/frozen.json and result.json respectively.

```text
346d2f53ca185c69a55c74dad37ff3a0912a577b63a5f232600f4094cfe8b4fd
d24cb53098a43caee8b78b589f5b0e2c3d1706c4c1d698a2a3befafb9f0b03dd
981fad9f4a1107f208bb3cee176b60f7fef7160ada19714afed933c196016c75
```

S/summary.log, metrics.log and detail.log retain aggregate breakdowns.
S/recount.log checked 13,302 entries across 480 cells directly from
11,520 new reports at play level. S/trace-check.log independently
confirmed the primary and half-hop A changes and recoveries in the
shifted traces. All ended EXIT=0. S/replay.log records scorer-only
replay in 32.62 s, EXIT=0. The separate `cmp "$S/result.json" "$S/replay.json"`
in S/compare.log ended EXIT=0. The two files were byte-identical.

```sh
for check in summary metrics detail recount trace_check; do
    python3 -IB "$S/$check.py"
done
```

## Final verification

The second independent read-only Sol high review confirmed the counts
and conclusions. We separated the original and repeat commands,
recorded the byte comparison and clarified which two windows contain
the cue inside the longer query. S/tables.py reproduces the research
note from the aggregate score.

S/cleanup.log ended EXIT=0 after verifying all input and output
digests. Removed 6,000 WAVs across the 240 batches, 480 scratch
stores, 55 temporary fixture directories and the build. Retain the
2.7 GiB audit directory, including S/src, probe.diff, pins, manifests,
reports, cli.log traces, results, logs and audit scripts. Keep ACTIVE.

S/tests-final.log passed 66 tests. S/after-cleanup.log passed in
32.76 s, maximum RSS 140,200 KiB. S/compare-final.log records
byte equality with result.json. The play recount, trace check and
research note comparison in recount-final.log, trace-final.log and
tables-final.log passed. All six ended EXIT=0. Verified links, the
handoff index and the 40-line limit. Both protected files had empty
working and staged diffs before both commits.
