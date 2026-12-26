# Session 209 checks

- [x] Verify clean assigned branch, base in the [brief](brief-209.md),
  primary work/s209 (S) and ACTIVE, affinity 0-11 and space.py at
  150 GiB for S and 31 for the checkout. Use the day directory's
  run-209, umask 077, 12 cores total, 32 GiB RAM and 120 GiB additional
  disk with 30 GiB headroom. Keep ACTIVE for integration.
- [x] Verify fixtures and implementation, independent method review,
  commit registration and write REGISTERED.
- [ ] Check earlier pins, collect and freeze paired traces, verify
  baseline parity and score. Do the six flags predict any changes?
- [ ] Check conclusions, final independent review, retest and replay,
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

The last two commands and pin extraction suffice for scoring replay.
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

Check membership and links before hashing music and use only manifests
for scoring. In S/job immediately before previous run the following
from scripts/anchor_windows with the same wrapper.

```sh
"$S/timed" registered-build python3 -ESB -m collect build
```

Generate S/registered-src from the registered helpers and assigned base.
Require byte equality with the tested tree. Build in a fresh
S/registered-target and retain S/registered-probe. Freeze the registration,
all source digests and binary digest with the observations. S/tests3.log
passed all ten local Python tests and 70 earlier tests with the same
two skips. A separate generated source tree matched S/src byte for byte.
