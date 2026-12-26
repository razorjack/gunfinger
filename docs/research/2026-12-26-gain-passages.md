# Refinement gain on two shared-passage challenges

[1180](../experiments/1180-gain-passages.md) tests the fixed
[1140 comparison](2026-12-26-refinement-protocol.md). Removing ramps
in isolation recovered more plays than removing competition in
[1111](../experiments/1111-blend-results.md). Gain recovered ten
mixed plays on five targets in [1141](../experiments/1141-refinement-results.md),
but the strongest other file with three windows reached just 21 hits.
[1151](../experiments/1151-shared-signal-results.md) illustrates the
risk. A change of placement gained 105 source credits and only six
net clean answers. [1162](../experiments/1162-listening-results.md)
shows why actual catalogue membership matters on omissions.
The verifier in [1173](../experiments/1173-spectral-results.md) stays stopped.

## Fixed inputs and replay

[Runner](../../scripts/analysis/passage_study.py) pins one digest over
the two inventories, calibration reports, scores, statistics, pilot truth
and blind traces in code order. Recheck after search. No new draws.

- Regenerate only 192000 through 192023 with the 1150 generator. Require
  matching design bytes and every WAV hash. Hard-link numbered copies
  in fresh scratch, preserving library order. Each family supplies
  60 queries and two indexes. Check indexed files and posting counts.
  Replay the old reports with their own digest and settings checks.
  Require equality with both score files, every reported segment on
  the first search (including both overlap counts), and both file outcomes.
  Compare times and speeds within 1e-10, discrete fields exactly.
- Read only the finished 1173 pilot in place. Check each group of 80
  queries and each of ten 57-file catalogues against the saved hashes
  and slot construction. Require the same ordered index, durations,
  posting count and excluded lists. Check every retained first-search
  detection including ordinal, native and shifted evidence, mode, speed,
  query span, attempted crop and pivot where available. Check both
  ordinary event lists and outcomes against the saved detections and
  aggregate results. Ignore projections. No other renders or sources.
- [Probe](../../scripts/analysis/passage_gain.rs) takes only a catalogue,
  query directory and worker count. Save ordered outputs and freeze
  their digests before [joining labels](../../scripts/analysis/passage_score.py).
  The earlier studies contain no second search for this comparison.

## Replacement

[Build](../../scripts/analysis/build_passage_gain.py) from the 1140 core
at `05f649bd`, checking that the current core and build files agree.
Reuse its instrumented fit, attempt type and gain function. Pin the
append-only scratch diff. Use release dependencies and optimised Rust.
Index decoded mono audio at 8 kHz, with the fitted matcher's 1% exclusion
on discovery and all lists on refinement. Both 41-rung ladders together.

For each of L, B and second search S run native search and separately
repeat discovery. [Replay](../../scripts/analysis/passage_fit.rs)
each fixed chain list twice. Preserve chains under ten hits. Record
one attempt for every other chain including empty results. Multiply
the decoded query samples by 10^(6/20) rounded to f32 only for the
second refinement treatment, without clipping. Require the same
ordered ordinals, files, sample bounds, pivots, modes and fitted speeds.
Reapply native stable ordering and suppression to each treatment.
Check every ordinary survivor against native search, and L against
B before and after suppression with the recount removed in both
treatments. Save first and second grids, including discarded fits.

Each placement needs ≥240 hits in ≥3 ten-second windows. B accepts
either placement on first-search hits, retaining the original span
([ADR 0028](../adr/0028-windows-every-5-s-on-one-search.md)).
L+S accepts confident detections on either native grid with their own
spans. Never pool hits or combine treatments. Sum worker elapsed time
for refinement including attempt capture without suppression, plus
one multiplication pass per exposure. Use L and S times for L+S.
Ordinary always runs first. Timings are indicative.

## Scoring and stop

On [1150](2026-12-26-shared-signals.md) count each confident file
once anywhere, equivalent to expanding identical plays. Only indexed
A on A cues earns credit. Both partial sides share 12 of 15 or 18 of
24 s. B and C are unplayed. On identical cues report compatible
alternatives separately, still counting exact origins. On unshared
and negative cues all non-source files are unrelated. Require ≥46
clean answers on 48 unshared 24 s cuts per treatment and rule,
no unrelated assertions, and ordinary L partial errors in ≥8 families
on each arm. Split partial results by duration, side, join, onset and
frequency group.

On [1173](2026-12-26-spectral-protocol.md) merge strictly overlapping
spans within file, then match the indexed origin once by maximum IoU
≥0.30 with the 15 s label, first on ties. Charge all unmatched events,
including additional source events. No truth on omission. Repeat
each catalogue on the same 60 target files, four placements per file
(two phases by two background levels). No pooling across catalogues.

Clean means a credited source with nothing else asserted. Record
source alone, co-report, substitution or omission call, other error
and blank. Compare wrong file sets per query and catalogue in both
directions. Separately pair wrong events within file by positive
overlap in time order, one to one, accepting equal spans. Count every
unpaired event. On indistinguishable cues apply the latter test to
all assertions as well. Attribute a file change to the scored event’s first passing
survivor in native order, L before S or original before recounted.
Check the same chain and placement in the other treatment for no fit,
suppression, shortfall on hits, windows or both, or timing alone.
Count families with any change alongside query counts. Apply all
[1180 requirements](../experiments/1180-gain-passages.md) jointly.
These repeated synthetic challenges cannot establish behaviour on
natural relatives, real mixes or larger catalogues.
