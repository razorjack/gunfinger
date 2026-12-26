# Session 202 checks

- [x] Clean branch at the [brief](brief-202.md) base. Latest numbered
  note 1221. Primary work/s202 (S) has ACTIVE. Leave for integration.
  Startup space.py passed 90 GiB on S and checkout, 320 GiB free.
  Use work/day-2026-12-26/run-serial throughout, CPUs 0–31 checked,
  up to 16 workers total, umask 077. Limit 24 GiB RAM and 60 GiB
  additional storage with 30 GiB headroom. All scratch under S.
- [x] Verify public fixtures, synthetic tests and release probes.
- [x] Review, register, freeze and check the numbered observations.
- [x] Score, review, clean regenerable outputs and verify replay.

## Comparisons

[1250](experiments/1250-period-translation.md) follows 144 partial
query pairs and 144 each of unshared and unrelated controls per rule
and arm. The controls repeat across sides. Keep the two 72-query
sides separate too. Count families with each event. No pooling the
two commands, catalogues or windows. Use 1210's numbered batches
of 18 to preserve paths, report order and membership. Compare all
6,912 JSON reports after checking each path and catalogue revision
against its own root and ignoring query modification time. Check
all cycle cells against 1212 and require 23/24 clean unshared cuts
or better per side, onset and rule with A. Forbid unrelated names.

Subtract 80,000 samples, 625 query frames and one window from the
later observation. Check both silent ends and all translated samples.
Record ordered 64-bit fingerprints of analysis points (1/64 sample
ticks and scaled bin bits), pair indices and hashes, and first-pass
anchor indices, hashes and assigned windows. Retain the first point
time and window separately. Fingerprints check agreement subject to
collisions. Group ladder rungs by unit speed, other hops dividing
80,000 and the remainder. Compare distinct lines, proposed and selected
chains by asset with the intercept increased by speed times 625.
The probe omits individual first-pass posting hits before line selection.
If chains differ, do not attribute that to posting lookup, offset
arithmetic or competition between lines from these summaries alone.
Keep exact differences, including float noise. Check the ±10 s span
bounds from the chain and the hop from its speed. Compare fitted
playback, speed, pivot and reference exactly and separately check
equivalent alignments (same playback, predictions within 1e-8 reference
frames at both ends of a 36 s interval after translating query time).
Different hops or unequal normalized span starts modulo the same hop
mean different frame phases. Count clipping and end changes separately.

Count a file once per paired query. Compare sorted segment signatures
within each file, retaining both grid counts together under shifted.
Count original and additional hits and windows separately on singles.
Expand grouped names and verify a surviving fit per segment as in
[1220](experiments/1220-boundary-hits.md). Record multiplicities,
absences, multiple plays, strongest-line ties and ties for the first
longest qualifying run. Never choose between multiple segments across
placements. On singles also count common winners with multiplicity
by both peaks' frame bounds, interpolated sample times and bin bits,
pair hash and reference posting frame. The index omits reference
target identity. Compare the full nearby collection before selection
and verify the winners per window within each observation. Across
placements the scorer compares counts by translated window and
winner identities over the whole grid. Separate changed alignments, equivalent
alignments with changed phase and equivalent alignments with unchanged
phase. The controlled replay extends the left edge by less than one
hop. It can change context there. It cannot measure a new report.

## Reproduction

From the checkout root export M as the absolute primary checkout,
D as its work/day-2026-12-26 and S as its work/s202. Run the blocks
inside `"$D/run-serial" bash`. Use installed stable Rust with cached
dependencies, Python 3.11+, FFmpeg, FFprobe and Node 22.7+. S/timed
NAME command records NAME.log with EXIT and NAME.time from
/usr/bin/time -v. Timings are indicative.

```sh
set -eu
umask 077
export PATH="$HOME/.rustup/toolchains/stable-x86_64-unknown-linux-gnu/bin:$PATH"
export TMPDIR="$S/tmp" CARGO_TARGET_DIR="$S/target"
mkdir -p "$TMPDIR"
(cd scripts/analysis && python3 -ESB -m unittest -v test_period test_boundary_hits test_cue_placement test_shared_length)
```

Scorer only in the final tree. Keep the archived inputs, numbered
reports, cli.log files and probe diff. Use new output names.

```sh
sha256sum -c "$S/results.sha256"
pin=$(awk '/^Frozen evidence / {print $3}' "$S/search.log")
python3 -IB scripts/analysis/period_score.py "$S/run" "$pin" "$S/audit.json"
cmp "$S/result.json" "$S/audit.json"
```

Full repeat only when separately authorised, with fresh S and a linked
checkout at the registered commit. Use a fresh S/src or verify the
retained copy with period_probe.prepare() instead of creating it.
Inspect the additions in S/src/probe.diff. Use one job per CLI and
at most 16 groups together. Keep every failure.

```sh
test "$(cat "$S/REGISTERED")" = "$(git rev-parse HEAD)"
python3 -IB scripts/analysis/space.py 90 "$S"
mkdir -p work "$S/fixtures"
ln -sT "$S/fixtures" work/tests
scripts/check-public.sh
unlink work/tests
python3 -IB scripts/analysis/space.py 90 "$S"
python3 -IB scripts/analysis/period_probe.py
(cd "$S/src" && cargo build --frozen --release --no-default-features -p gunfinger)
sha256sum "$S/target/release/gunfinger" "$S/src/probe.diff" >"$S/pinned"
python3 -IB scripts/analysis/space.py 90 "$S"
test ! -e "$S/search-repeat.log"
python3 -IB scripts/analysis/period_run.py "$S/run-repeat" >"$S/search-repeat.log" 2>&1
pin=$(awk '/^Frozen evidence / {print $3}' "$S/search-repeat.log")
python3 -IB scripts/analysis/period_score.py "$S/run-repeat" "$pin" "$S/result-repeat.json"
```

## Before registration

S/prepare.log passed. Inspected the insertion-only probe diff in
four files. S/tests.log records a short fabricated PCM vector.
Correcting the final silence to 16,128 bytes gave 43 passing tests
(S/tests2.log). No calibration observation or scoring yet.

S/build.log ended EXIT=101. A local variable shadows the grid
function. Qualify the probe's call as `self::overlapping` and keep
the failed diff in S/src-first. No changes to the measurement.

S/prepare2.log and S/build2.log passed. Only the qualified call
changed in the diff. S/tests3.log passed 43 tests. Running the
source verifier from scripts/analysis selected paths relative to
the subdirectory (S/verify.log, EXIT=1). Use git ls-tree --full-tree
and check again (S/verify2.log, EXIT=0). S/pinned records binary
and probe digests.

Independent read-only Sol high review before registration caught a
report normalizer shadowed by the chain comparison and distinguished
equal control counts from restored phase when a hop does not divide
80,000. Renamed the chain helper, required the translated phase check,
added build pin checks before observation and at scoring, and limited
claims about changed first-pass lines. S/tests4.log passed 46 tests,
including fabricated report replay, unequal phases and stale pins.

S/public.log ended EXIT=0 after 12:52.77, maximum RSS 1,778,504 KiB.
Formatting, both Clippy runs, 1,151 Rust tests, 14 page tests and 45
Python tests passed without skips. Redirected work/tests to S/fixtures
and removed the link and empty work afterwards. No private suite.
After committing write the full registration ID alone to S/REGISTERED.
Use S/timed search with S/run, then S/timed score using the evidence
digest from search.log. Check exit lines before continuing.

## Observation

S/REGISTERED contains `664afb30d75d346ce60439a1051835bf671cc376`.
S/search.log ended EXIT=0 (6:07.67, maximum RSS 64,828 KiB).
S/score.log ended EXIT=0 (1:03.43, 165,016 KiB). Figures are per
command, not sums across workers. All 96 groups and 660 summary
cells passed. S/recount.py checked 936 aggregates from the reports
(S/recount.log, EXIT=0). S/results.sha256 records the digests of
run/inputs.json, run/frozen.json and result.json respectively.

```text
bc1e64c62fa17b9c30bb7f4fd5efc04ebc480e81f7bbf89824fdb2b4bb525dae
ae263f1383ee87baec08c5d20ba248dbdbf0b6389e79b1685fc3359103103bda
cabb4af9b5d221a40801fe0d4bf0075d3712c2aedb62e2e31c026853ee9530d6
```

S/detail.log stopped printing the aggregate breakdown because zero
events have no family key. Read an absent family count as zero in
the display helper only. Keep the score unchanged.

S/detail2.log and S/summary.log checked the rule comparisons, file
breakdowns and confident files. S/verify-trace.log and S/margins.log
independently checked A's original counts, phase, count recovery by
window and the missing chains from cli.log, including silence beyond
the peak neighbourhoods. S/replay.log reproduced the score byte for
byte. All ended EXIT=0. Keep these private checks for audit.

```sh
for check in recount detail2 summary verify_trace margins; do
    python3 -IB "$S/$check.py"
done
```

## Final verification

The second independent read-only Sol high review supported the
source result. We clarified the changes in winning hits on different
alignments and the scope of the registered grid comparison. A separate
audit on the same frozen traces compares winner identities and
multiplicities within corresponding windows for both measurements.
Run `python3 -IB "$S/windows.py"` at the checkout root. Across 2,487
paired grid comparisons, including repeated commands and controls,
every agreement over the grid also held in each translated window
(S/windows.log, EXIT=0). This check does not change the score.

S/cleanup.log records removal of 2,400 verified inputs, 192 scratch
stores, 55 temporary fixture directories and the build. Retain the
numbered reports and traces, both source diffs, audit scripts, pins,
results and logs in S. Leave ACTIVE for integration.

S/tests-final.log passed 46 tests after cleanup. S/after-cleanup.log
reproduced result.json byte for byte. S/final.log repeated the digests,
936 aggregate checks, grid comparisons and margin checks. All three
ended EXIT=0. S occupies 949 MiB. Both working and staged diffs of
both protected files were empty before each commit.
