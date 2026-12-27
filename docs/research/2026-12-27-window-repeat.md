# Repeating the window studies with corrected first-pass assignment

The [reader’s command](../publication/unmixdb-window-test.md) now
identifies the matcher. Repeating the original procedure with
`lines-chains-v3` loses one of the 563 control recounts. The extension
keeps all 3,062. The number of rescues that retain every original
in-play winner changes in both studies. Keep the historical results
with `lines-chains-v2`.

[1350](../experiments/1350-window-repeat.md) registered a repeat on
the same development material. See the [run record](../session-213-checklist.md)
for commands and provenance. The first run failed at [paired margins](../experiments/1351-window-control.md).
The separate diagnostic also stopped at [strict retention](../experiments/1352-window-witness.md).
We kept both failures. The [extension](../experiments/1353-window-extension.md)
used the observed control expectations with the same scorers.

## What was paired

We compared 702 and 5,616 generated plays on the same 117 targets
and 24 contexts. Each appeared once with the target indexed and once
with its fold omitted. The 843 control digests and all four play
manifests, including the extension render digests, match byte for byte.
Both historical repeats (184 and 187) agree on the score files,
reports and evidence after sorting evidence lines. Worker completion
order can change line order. Truth files contain absolute query paths.
The comparison validates the labels and query basenames independently
of the scratch root. It never uses the recorded path to open audio.

The score and design use different files. The full score includes
durations of overlap and fractions of possible placements. The combined
result also embeds the control. Neither file should be compared by
counting successful plays alone. The combined digest differs.
Even after excluding the control, the parsed extension results differ
in the audit count, both scoring tables and some intervals.

In each row below, count queries with a changed ordered list after
suppression, including weak detections. The harness report has the first
search only. Its score includes evidence below confidence. The saved
lists also include the fitted vectors when available. They omit raw
lines, discarded chains and hits below the measurement floor.
The first and second lists come from separate searches.

| Study and index | Queries | Report rows | First lists | Second lists | Measured first, v2 to v3 | Measured second, v2 to v3 |
|---|---:|---:|---:|---:|---:|---:|
| Control, present | 702 | 41 | 41 | 17 | 694 to 694 | 696 to 696 |
| Control, omitted | 702 | 1 | 1 | 9 | 0 to 0 | 0 to 0 |
| Extension, present | 5,616 | 137 | 201 | 159 | 4,953 to 4,955 | 4,972 to 4,972 |
| Extension, omitted | 5,616 | 0 | 0 | 0 | 0 to 0 | 1 to 1 |

Of 24 harness reports, 19 remain byte-identical. None of the 24
evidence files do. Sorting their lines restores 17 exact matches.
Within a query we keep the detector’s order. The extension’s three
present reports change. In the control the present report and one
omitted report change.

A change to the fit or its deviations can leave every reported field
alone. Compare individual fields only for one detection of that file
on each side. The [paired tool](../../scripts/analysis/window_repeat.py)
counts additions, removals and ambiguous groups separately. On the
extension’s first search with targets, five query-file pairs gained
a detection. On 43 queries a uniquely paired hit count
changed. The two counts can overlap. The 201 changed lists agree with
[1315](../experiments/1315-anchor-music.md) at the stage both retained.
We cannot reconstruct the discarded proposals from these outputs.

## Credited events

L uses the first search. S here means the second search alone.
X merges both searches. Y merges both grid decisions on the first
fits. R5 uses only the five-second recount. These all require 240 hits
in at least three windows. The zero-second recount agrees with L on
files and credit. Both positive overlap and best IoU of at least .30
agree on the changed credits. No other file, extra event or omitted
name passed. In this table one control loss appears under both Y and R5.
One extension gain appears under S. There are no offsetting swaps.

Count files once per query. When the same file has a unique event
on both sides, take the larger absolute change in start or end.
Count the event once if either endpoint moves, even in the last bit.
The next two columns apply strict cutoffs to the same changes.

| Study | Rule | Files v2 | Files v3 | Events with changed endpoints | Over 1 ms | Over 100 ms | Max seconds |
|---|---|---:|---:|---:|---:|---:|---:|
| Control | L | 463 | 463 | 20 | 2 | 1 | 1.334 |
| | S | 441 | 441 | 5 | 0 | 0 | <0.001 |
| | X | 559 | 559 | 18 | 1 | 1 | 1.334 |
| | Y | 563 | 562 | 23 | 4 | 1 | 1.334 |
| | R5 | 450 | 449 | 17 | 3 | 0 | 0.035 |
| Extension | L | 2,402 | 2,402 | 51 | 3 | 3 | 1.8615 |
| | S | 2,414 | 2,415 | 39 | 2 | 2 | 0.468 |
| | X | 3,093 | 3,093 | 60 | 5 | 5 | 1.8615 |
| | Y | 3,062 | 3,062 | 59 | 6 | 4 | 1.8615 |
| | R5 | 2,408 | 2,408 | 50 | 4 | 2 | 0.479 |

The L and Y extension counts and largest changes reproduce
[1316](../experiments/1316-anchor-intervals.md). The extension’s
new S credit was already in L, so merging keeps the same files.
All 27 control settings were checked. Beyond the rows shown, Y at
198 loses the same play and the six-second recount at 240 adds two.
The one-grid continuous fraction changes on five plays and the
two-grid fraction on three. Their sums move from 452.609 to 452.679
and 556.787 to 556.830. Still 165 of 239 L misses are feasible,
now including 64 missed by both X and Y. The 0850 registered
comparisons and intervals reproduce.

### Both starts

Each extension pair places the same music at starts five seconds
apart. Of 2,808 starts in the first half of a ten-second period,
94 first and 81 second lists changed with the target present. In the
other half, 107 and 78 changed. Y endpoints moved on 23 and 36
plays respectively. The S gain and the strict change both occurred
in the first half. Neither start had an omitted-list change. The
control has one phase per target. Among its 324 first-half plays,
16 first and 10 second lists changed with the target present.
Among 378 second-half plays the counts were 25 and seven.
The Y loss and strict change were both in the first half.

## Why names and hit selections can change separately

Between 1100 and the corrected checkout, the only changes in core
and harness source were the matcher tag and the first-pass line code.
[1340](../experiments/1340-window-adoption.md) assigns each anchor
directly to its window. Changing a winning line can change the fit.
The same input samples then yield different hit vectors. We can
observe the fit, the counts in each band and the effect on credit.
The saved evidence cannot identify the particular first-pass posting
that started a change. IDs refer only to positions within one vector.

- **Control recount.** On a 15 s fade, the original fit retained
  three qualifying shifted bands with 60, 346 and 3 entries. The
  corrected fit has two with 68 and 419. The count rose but the
  third window was lost. Neither first-grid decision passed. The
  second search kept the same two qualifying bands. This explains
  the change from six to five recount-only plays.
- **Extension search.** The extra S credit came from a change from
  two bands of 189 and 157 to three of 3, 199 and 162. L already
  had three qualifying bands with 361 hits.
- **Strict retention.** Freeze the first grid’s winners inside the
  label and shift those entries alone. On one control rescue the
  original fit kept 622 of 626. The corrected fit kept 724 of 724.
  On one extension rescue the original fit kept 551 of 551 and the
  corrected fit kept 486 of 489. Both still pass if losses are allowed.
  The latter also changes whether A equals the frozen set.

| Population | X gains | A, unrestricted | B, in label | Frozen, losses allowed | C, strict v2 to v3 | A equals frozen v2 to v3 |
|---|---:|---:|---:|---:|---:|---:|
| Control | 96 | 94 | 94 | 94 | 48 to 49 | 33 to 33 |
| Extension | 691 | 631 | 622 | 619 | 366 to 365 | 272 to 271 |
| Both long fades | 317 | 291 | 286 | 284 | 162 to 161 | 111 to 110 |

The nine extension rescues without a measured first fit still count
as failures. In v3 A includes every survivor on 243 of the 254
extension successes with losses and selects exactly the survivors on
59. Neither A nor B restores a discarded entry on these successes.
On the control A includes the survivors in all 45 and equals them on
19. Keep the claim about sufficiency separate from actual selection.

## Uncertainty and limits

Keep the original sampling units, seeds and denominators from
[1080](../experiments/1080-mixing-conditions.md) and
[1100](../experiments/1100-window-audit.md). On the control,
resampling 117 whole targets gives 40.5% to 61.3% for strict
retention, previously 39.6% to 60.2%. On the extension the 1080
target interval for strict retention becomes 47.0% to 58.7%,
previously 47.2% to 58.9%. For the long fades it becomes
43.0% to 58.3%, previously 43.4% to 58.6%. The primary retention
intervals remain 88.3% to 93.9% and 88.3% to 95.0%. Both still
cross 90%. The original robustness test remains unresolved.
The control Y minus X difference falls from four plays to three.
The 1100 exact target interval moves from [−1/351, 11/702] to
[−1/234, 5/351] in fractions of plays. In the registered 1100
extension-minus-control replay, the interval for that difference
moves from [−2.21, −0.20] to [−2.05, −0.09] percentage points.
The retention change interval stays [−10.44, −2.66]. We checked
all 26 exact laws by summing tail counts independently and replayed
the seeded intervals.

These repeats of known development outcomes do not measure
which matcher estimates more accurate boundaries, performance on
new music or the relative merits of window rules on other inputs.

## Distribution checks still needed

The reduced checkout verifies a local procedure on x86-64 Linux
with the cached toolchain. The actual source distribution still
needs its own build, dependency, embedded resource, link, privacy,
rights and revision checks. The local Git revisions need a public
mapping before readers can select either version. Recheck the
historical kit and any proposed tables separately. The two passes
here did not exercise macOS, download mode, the kit, the original
mix transfer, any new recordings or site publication.
