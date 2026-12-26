# Session 204 checks

- [x] Clean branch at the [brief](brief-204.md) base. Latest note 1263.
  Primary work/s204 (S) has ACTIVE. Leave for integration. Startup
  space.py passed 90 GiB on S and checkout, 319 GiB available.
  Use umask 077 and the serial wrapper throughout. CPUs 0–31 checked.
  At most 16 workers total, 24 GiB RAM and 60 GiB additional storage
  with 30 GiB headroom. All scratch under S.
- [x] Public fixtures, fabricated tests and release probe.
- [x] Independent review before registration, then record REGISTERED.
- [x] Replay 1260 first, freeze observations and verify reconstruction.
- [x] Score, check findings, review, clean and replay.

## Preparation

S/prepare.log ended EXIT=0. Inspected the insertion-only diff in four
files. S/tests.log ended EXIT=1 on the fabricated missing-rung trace.
The parser rejected it with KeyError. Check the current rung explicitly
to give the intended ValueError before reading a point record.

S/tests2.log passed 76 tests. No scoring before registration.

## Comparisons

[1270](experiments/1270-chain-discovery.md) uses the complete
[1260 design](session-203-checklist.md#comparisons). Verify its
registration, probe, build pins, input and evidence hashes and score.
Regenerate the placement digests, replay all historical and new report
and fit checks, require 48/48 historical clean positives per rule and
no unrelated names. Require the exact 1260 score, including all
suppression, threshold and multiple-segment checks. Count discovery
once after verifying equality between commands. Per catalogue, phase
and cue type count chain transitions by file, answer transitions by
rule, copy files and queries with a one-sided copy chain. On identical
cues all three are compatible. No cross-catalogue pooling.

Only for the new partial cases with A, retain numbered paths within
batches 3–5. Verify the 1150 material and every input against 1260.
Check the new peak membership, statistics and actual library revision.
Compare the whole report after checking paths and revision locally
and ignoring query modification time. Compare all existing trace
events byte for byte after checking the query header. Use the same
1250 fingerprint definitions and limits. Compare ordered posting hits
on dividing hops by anchor index, reference frame and scaled query
frame. Translate one window and 625 query frames, subtracting 625
times speed from the intercept for a delay. Require equal discrete
fields and absolute error at most 1e-8 frames on line bounds, intercepts
and scaled times for equivalence. Record exact differences too.

Rebuild A lines independently from all scanned postings after grouping
by asset. Maximise hits within two offset frames inclusive. Keep up
to three non-overlapping runs of at least three, earliest sorted start
first on ties. Use the same offset summation order. Require exact raw
lines. Merge every file in ladder order, turntable before key lock,
then stably sort by file, window and decreasing hits. Reject a line
within four frames of an earlier survivor at the candidate's centre.

Require an increasing gap of at most three windows, speed difference
at most 0.006 and, over a skipped window, ten hits on each line. At
the later centre require disagreement at most 4 + 0.004 times the
absolute centre spacing in frames. Playback need not agree. For each
end take the maximum total, latest predecessor first on ties. Process
ends stably by decreasing total within file. Stop traceback at a used
line, including discarded singles. Sort proposals stably by hits,
then suppress overlapping spans per file. Check exact ordered IDs
before and after suppression and the actual fit IDs. Verify pure
translation preserves every raw and retained legal edge by index,
selection and chains before any exchange.

For each absence distinguish no lines, one window, multiple windows
without a legal link, links lost at distinct selection and surviving
links without a chain. Count all failed conditions per cross-window
pair as sets of combinations per observation. For removed links
test the first surviving blockers in place of discarded lines. Record
ties, retained links and links used. On one-sided A chains inspect
each successful line's rung and window on the missing member. Count
the best cluster size there (0, 1, 2, ≥3) and whether a raw or retained
line on that rung predicts within four frames at the translated centre.
Lack of a matching raw line does not exclude qualifying hits lost to
overlap selection or the cap. This proximity describes counterparts,
never the link predicate.

Exchange the four rungs before distinct selection even when one side
has no lines there. Keep native order within rung. Count restored
proposals, selections and those reaching ten hits after suppression
in both directions. Count equivalent chains and reverse removals
separately. Verify fit, direction and offset for each source change
in the two one-sided cohorts. Require a proposal on the
missing side and none on the successful side for a two-way exchange.
This intervention tests those lines jointly, including their effect on
competition. It cannot isolate individual hops, pairs or anchors.

## Reproduction

From the checkout root export M as the absolute primary checkout,
D as its work/day-2026-12-26 and S as its work/s204. Run blocks
inside `"$D/run-serial" bash`. Use installed stable Rust with cached
dependencies, Python 3.11+, FFmpeg, FFprobe and Node 22.7+. S/timed
NAME command records NAME.log, EXIT and NAME.time from /usr/bin/time -v.
Check every exit before proceeding. Times are indicative.

```sh
set -euC
umask 077
export PATH="$HOME/.rustup/toolchains/stable-x86_64-unknown-linux-gnu/bin:$PATH"
export TMPDIR="$S/tmp" CARGO_TARGET_DIR="$S/target"
mkdir -p "$TMPDIR"
(cd scripts/analysis && python3 -ESB -m unittest -v test_chain_discovery test_short_timing test_period test_boundary_hits test_shared_length test_shared_signals)
```

Scorer only in the final tree, retaining the archives, S/src, pins,
manifests, reports and cli.log files. Use a new output name.

```sh
sha256sum -c "$S/results.sha256"
"$S/timed" audit-again "$S/score" "$S/search.log" "$S/run" "$S/audit-again.json"
cmp "$S/result.json" "$S/audit-again.json"
```

Original preparation only. Inspect the insertions in S/src/probe.diff.

```sh
python3 -IB scripts/analysis/space.py 90 "$S"
mkdir -p work "$S/fixtures"
ln -sT "$S/fixtures" work/tests
CARGO_BUILD_JOBS=14 RUST_TEST_THREADS=14 RAYON_NUM_THREADS=14 GUNFINGER_JOBS=14 scripts/check-public.sh
unlink work/tests
python3 -IB scripts/analysis/chain_probe.py prepare
python3 -IB scripts/analysis/space.py 90 "$S"
(cd "$S/src" && cargo build --jobs 1 --frozen --release --no-default-features -p gunfinger)
sha256sum "$S/target/release/gunfinger" "$S/src/probe.diff" >"$S/pinned"
```

For a separately authorised repeat use a linked checkout of the
registration commit and fresh run, log and output names. Verify
S/src with `(cd scripts/analysis && python3 -ESB -c 'import chain_probe as p; p.sources()')`
and repeat the space check and release build with the same paths.
Keep the original pins. Stop on mismatch. Use 16 groups at most,
one CLI job each.

```sh
test "$(cat "$S/REGISTERED")" = "$(git rev-parse HEAD)"
sha256sum -c "$S/pinned"
"$S/timed" prior python3 -IB scripts/analysis/chain_evidence.py "$S/prior.json"
python3 -IB scripts/analysis/space.py 90 "$S"
"$S/timed" search python3 -IB scripts/analysis/chain_probe.py "$S/run" "$S/prior.json"
"$S/timed" score "$S/score" "$S/search.log" "$S/run" "$S/result.json"
```

S/score checks the observation log before invoking the scorer.

```sh
set -eu
log=$1
test "$(tail -1 "$log")" = EXIT=0
pin=$(awk '/^Frozen evidence / {n++; p=$3} END {if(n!=1)exit 1; print p}' "$log")
exec python3 -IB scripts/analysis/chain_score.py "$2" "$pin" "$3"
```

S/tests4.log passed 77 tests with the unused edge at speed 0.996.
The winning chain stayed identical. An isolated fixture search found
the values before its interactive quit failed under Python -S.
Added graph, fit and cohort checks, recorded both directions through
refinement eligibility and named missing raw lines separately.

S/build.log ended EXIT=0, 1:20.10, maximum RSS 625,548 KiB.
S/pinned records binary and diff digests. Preparation and build
used one worker while the public suite had at most 14.

S/public.log ended EXIT=1 in 12:56.98, maximum RSS 1,777,728 KiB.
The synthetic audition stall test failed to launch its temporary
decoder script with OS error 26 (Text file busy). Rerun this fixture
alone, then repeat the suite unchanged. Keep both logs. No product
or fixture edits.

S/stall-run.log passed the exact test in isolation, EXIT=0. Repeat
the full public suite separately from observation. After committing
write the full registration ID alone to S/REGISTERED. Require prior
replay before S/timed search and verified observation before scoring.

## Observation

S/REGISTERED contains `fde78293808f79678c1fb6cdc2e3aa132b78ff36`.
S/prior.log ended EXIT=0 (32.81 s, maximum RSS 145,528 KiB).
The 1260 score matched byte for byte. S/search.log ended EXIT=0
(1:34.58, maximum RSS 71,212 KiB). Timings and resource figures
are per command. S/score checks the exit line and frozen digest.
S/public2-run.log records the unchanged public suite with 14 workers
during the single-process graph checks.

S/score.log ended EXIT=0 (6:19.65, maximum RSS 3,103,964 KiB).
See [1271](experiments/1271-chain-results.md), [1272](experiments/1272-chain-winners.md),
[1273](experiments/1273-chain-exchange.md) and [1274](experiments/1274-chain-controls.md).
S/results.sha256 records run/inputs.json, run/frozen.json and
result.json respectively.

```text
58d0be86aa3750aa2b004b19f5a70b125177708d27b1cc506318293d4c61fa94
43801cf75c4c8778a3d599a20c21a465f6bda1419ab0411c0e2d83df392b1cf2
4d89a2b4a7ab329b93b82f517e054492e78a68e65d65b3439a6727b85a1b68a8
```

S/recount.log passed 28 independent checks from the replay traces
and play levels. S/stats.log reads the registered tables. S/winners.log
adds the descriptive check in 1272. For each successful chain window
take the maximum by hits in raw ladder order, then compare the winning
line on the missing member to the highest count on the successful
rung in that window. Count ties and displacements per line. Test
consecutive winners in those windows with the fitted link predicate.
All three ended EXIT=0. Reproduce in the checkout with retained S.

```sh
for check in recount stats winners; do
    python3 -IB "$S/$check.py"
done
```

## Final verification

The second independent read-only Sol high review verified the frozen
evidence and independently reproduced both exchange counts and all
67 losses of unit links through selection. Clarified in 1271 that
each A proposal reached refinement. Confidence is a separate test.

S/public2-run.log ended EXIT=0 in 12:15.56, maximum RSS 449,456 KiB.
Formatting, both Clippy checks, 1,151 Rust tests, 14 page tests and
45 Python tests passed without skips. Both public runs and the
isolated test redirected work/tests to S and removed their own
link. No private suite. S/cleanup.log ended EXIT=0 after verifying
all input and output digests and removing 1,440 generated inputs,
72 stores, the disposable build and temporary fixture directories.
S/tests-final.log passed 77 tests after cleanup.

S/audit.log ended EXIT=0 after cleanup (3:32.08, maximum RSS
3,104,656 KiB). S/compare.log confirmed byte equality with result.json.
S/recount-final.log and S/winners-final.log reproduced the independent
counts and line comparisons. All ended EXIT=0. Verified links, index,
note lengths, registration, digests and exit lines. Working and staged
diffs of both protected files were empty before each commit. Keep
the 635 MiB audit directory and ACTIVE for integration.
