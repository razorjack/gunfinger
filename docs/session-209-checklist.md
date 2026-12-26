# Session 209 checks

- [x] Verify clean assigned branch, base in the [brief](brief-209.md),
  primary work/s209 (S) and ACTIVE, affinity 0-11 and space.py at
  150 GiB for S and 31 for the checkout. Use the day directory's
  run-209, umask 077, 12 cores total, 32 GiB RAM and 120 GiB additional
  disk with 30 GiB headroom. Keep ACTIVE for integration.
- [x] Verify fixtures and implementation, independent method review,
  commit registration and write REGISTERED.
- [x] Check earlier pins, collect and freeze paired traces, verify
  baseline parity and score. The six flags translated unchanged.
- [x] Check conclusions, final independent review, retest and replay,
  clean regenerable outputs and write WORK-DONE.

## Comparison

Recheck 1253's unit rungs using 1250 groups 4 and 5 only. Count
flagged comparisons, emitted pairs and distinct partial cues. Check
the 80,000-sample translation of point, target and running-window
fingerprints and counts on both commands and catalogues. These are
saved fingerprints, subject to collisions. No old build or other
historical input is needed for this check.

Generate only a scratch tree, with the three modified core modules
kept intact and additions appended. Use the same build and shared
point and pair stream for both assignments. Copy the native first
pass loop into the probe with one capture per emission, before block
clipping. In the direct arm use the loop's computed anchor window,
block range and order, including ties. Independently re-enumerate
targets by anchor, compare ordered hashes, membership and multiplicity,
and check direct indices against the floor in query frames. Keep the
original phases for the second allocation. Check actual native output
and worker determinism on fixtures. Every study input fits one block.
The probe deliberately retains data for the block. No performance test.

At each placement and catalogue, count distinct emitting anchors
(point positions per rung), emitted pairs, nonempty scanned lists per
pair, hit entries including repeated postings, and anchors with any
posting. Report the same quantities on the misassigned subset. A
hash set aside by the index has an empty scanned list. Compare raw
lines exactly by rung, file and window. Changes require a moved hit
there. Reproduce stable distinct selection, all legal links, traceback,
proposals and first suppression (1270). Require changed inputs to each
changed stage per file. Compare chain contents, independent of global
line numbers. Changes in links include changed endpoint fields. Separate
chain presence from changed contents. Capture post-refinement candidates
before second suppression, verify native second passes under both rules,
then compare ordered survivors with raw coordinates and fitted counts.
Use 1300's unfiltered winner checks. No fit replay enters a new search.

On the synthetic cues check all 11,520 command results against 1260,
including first-pass winners, proposals, surviving chains and possible
and confident segments, expanding identical copies. A play uses the
strongest segment level. All 33 s fit within the 90 s grouping gap.
Only A earns credit on partial and unshared cues with A. Clean means A
alone. Count each wrong file once per query, even beside A. Require
blank for correctness on unrelated cues and on distinguishable omissions.
On identical cues report A/B/C as compatible only. Pair early and late
within cue, phase, command and catalogue. Compare new and resolved
differences in names, source credit and chain presence. For each of
1271's one-sided cases count recovery on the missing member and loss
on the other separately. Never infer a new credit from a chain.

On music require exact agreement with every original 1300 detection,
grid count and fit, and identical catalogue headers and query order.
Use 1300's exact-file event credit. Merge passing grid spans per file
including touch on 1080, strictly overlapping detection spans on 1173.
Credit one best event at intersection over union ≥ .30. Check positive
overlap separately. Every other event is wrong, including repeated
events and full copies, even though origin there is indistinguishable.
Count gross wrong file additions and drops and one-to-one unmatched
events by file and positive overlap or equality. Separate co-reports,
substitutions, timing changes and clean credit with no extra event.
Compare the same music 5 s later (allow 1e-10 s in confirming the
schedule only). No other tolerance within a query. Count families or
targets per metric, treating each command and catalogue separately.

## Commands

From this checkout use the primary day directory's run-209 before
each command. S is primary work/s209. S/timed NAME command uses
/usr/bin/time -v, NAME.time and NAME.log ending in EXIT. It sets
TMPDIR to S/tmp, CARGO_TARGET_DIR to S/target, RUST_TEST_THREADS=1
and adds the installed Cargo directory to PATH. Use fresh scratch
paths and log names. Allow 10 GiB builds, 30 GiB traces, 30 GiB for
inputs, fixtures and reference copies and 10 GiB other. Check space
before launch and batches. Remove only our link from work/tests to
S/tests after the public check. No private suite or detector change.

```sh
"$S/timed" public2 scripts/check-public.sh
"$S/timed" build "$S/build"
"$S/timed" tests "$S/tests.sh"
```

S/build runs python3 -IB scripts/anchor_windows/generate.py "$S/src",
then in S/src runs cargo test --frozen --release --no-default-features
-p gunfinger-core --lib assignment_tests -- --test-threads=1 and
cargo build --frozen --release --no-default-features -p gunfinger.
Keep S/probe and pin it with the diff and driver. S/tests.sh checks
rustfmt and runs test_windows from scripts/anchor_windows and
test_chain_discovery, test_short_timing, test_period, test_mixing_conditions,
test_passage_gain and test_spectral_study from scripts/analysis,
using python3 -ESB -m unittest -v. Only fabricated fixtures.

After registration launch S/job under tmux as gf209-observe, with
run-209 inside the session before S/timed job S/job. Check job.log
and each nested log before resuming. In scripts/anchor_windows run
the following sequentially. Release searches use 12 query workers,
each with a single search worker. The 1260 replay replaces only the
two historical 16-worker pool constructors with 12 in this process.

```sh
"$S/timed" previous python3 -ESB -m collect previous
"$S/timed" search python3 -ESB -m collect search
pin=$(awk '/^Frozen /{print $2}' "$S/search.log")
"$S/timed" score python3 -ESB -m tally "$pin" result.json
"$S/timed" replay python3 -ESB -m tally "$pin" replay.json
cmp "$S/result.json" "$S/replay.json"
```

For integration repeat the pin extraction, replay and cmp commands
with fresh names such as master-replay and master-replay.json.
Use 208's scoped 1080/1173 inventory, plan and same-name ZIP checks.
Verify the 1080 score and 1260 score byte for byte before collecting.
Only 1300's base traces are opened. No shared store or release change.

## Preparation

The first public launch stopped before Cargo because it was absent
from PATH. With the installed toolchain on PATH, public2 passed in
30:35.44 (1,770,192 KiB maximum RSS). Both Clippy runs, 1,151 Rust
tests, 14 page tests and 45 Python tests passed without skips. This
foreground launch exceeded the 13-minute estimate at one test thread.
The detached gf209-prepare waited for its exit before removing the
link and starting S/build and S/tests.sh. All six Rust fixtures and
seven Python fixtures passed. Of 72 earlier tests, 70 passed and
two checks needing old probe executables skipped. All retained logs
have exit lines. Narrowed the visibility of the scratch line encoder
to remove a compiler warning before repeating build and tests.
S/build2.log and S/tests2.log ended EXIT=0 with the same test counts.
The checked diff appends to search.rs, search/lines.rs and
search/refine.rs only. S/pinned includes the driver and release binary.

## Method review

The independent read-only Sol high review prompted five corrections.
Check proposal presence against each pinned 1260 trace and compare
source credit and eligibility per placement before reproducing 1271.
Count restored proposals, selected chains, eligibility and names
separately. Check second suppression by ordered ID, strict same-file
overlap and relative speed within .006. Distinguish dropped candidates,
empty fits and survivors. Separate early and delayed stage totals,
compatible transitions and all-file co-reports and substitutions.

Check membership and links before hashing music. Use the manifests
for the scoring schedule. S/job runs the following before the historical
replay from scripts/anchor_windows under the same wrapper.

```sh
"$S/timed" registered-build python3 -ESB -m collect build
```

Generate S/registered-src from the registered helpers and assigned base.
Require byte equality with the tested tree. Build in a fresh
S/registered-target and retain S/registered-probe. Freeze the registration,
all source digests and binary digest with the observations. S/tests3.log
passed all ten local Python tests and 70 earlier tests with the same
two skips. A separate generated source tree matched S/src byte for byte.

## Observation

The registered build ended EXIT=0 in 10.81 s. S/previous.log ended
EXIT=0 in 2:57.78 (287,356 KiB peak RSS). The 1080 and 1260 scores
matched byte for byte. See S/period.json and [1311](experiments/1311-anchor-order.md).
S/search.log ended EXIT=0 in 31:26.50 (174,448 KiB peak RSS).
Frozen 384 paired traces from 5,760 synthetic, 11,232 main music and
2,400 challenge searches. These counts include catalogues. S/score.log
ended EXIT=0 in 2:35.91 (147,820 KiB peak RSS). S/job.log ended
EXIT=0 in 37:11.07. Times include observation work and are unrelated
to product performance. The 236 rows in S/result.json separate
commands, catalogues, phases and placements. The counts in the notes
use queries unless marked as files, postings or distinct targets.

## Descriptive checks

After scoring, from the checkout root under run-209, use

```sh
"$S/timed" audit python3 -IB "$S/audit.py"
"$S/timed" details python3 -IB "$S/details.py"
"$S/timed" large2 python3 -IB "$S/large.py"
```

All ended EXIT=0. The first rechecked file sets on both commands
and rebuilt music event endpoints with a separate moving interval
over sorted deviations. The second checked the missing members of
1271's two cohorts and examined endpoint changes over 1 ms. The
last checked the middle-window contenders on default endpoint moves
over 100 ms. Its first run, large, lacked the distinct target count.
The two cutoffs describe magnitudes only. All decisions use exact
comparisons. The results are in [1312](experiments/1312-anchor-cues.md)
through [1317](experiments/1317-anchor-copies.md).

## Final review and replay

A fresh independent read-only Sol high review checked both checksum
lists, the registered build, all 384 frozen traces, the two cohorts
and the three large default endpoint changes. Added the target counts
for refined candidates and full survivor records in 1315. Clarified
the delay comparison in 1316. It covers file sets and source credit.
The endpoint audit compares assignments within a placement.

S/rust-final.log and S/tests-final.log ended EXIT=0. All six release
tests and 80 targeted Python tests passed with the same two optional
skips. Removed only session-generated build caches, duplicate preflight
trees, temporary fixtures, synthetic inputs and extracted references.
S/replay.log ended EXIT=0 in 2:38.63 (147,820 KiB peak RSS). The score
matched byte for byte. Both checksum lists passed again. Retained
1.6 GiB in S. See the [handoff](session-notes.md#session-209).

From the checkout root under run-209, run python3 -IB "$S/records.py"
to compare the 34 table rows with the score and check local links.
S/records2.log corrected the printed row count in S/records.log.
