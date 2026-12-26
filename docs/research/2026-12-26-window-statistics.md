# What survived the five-second recount?

**On 702 generated plays, the recount kept 94 of the 96 gains from
searching again and added six other plays. On 5,616 further renders
of the same recordings it kept 631 of 691 and added 29.** The first
comparison had just two losses. The larger one leaves the
[registered 90% criterion](../experiments/1080-mixing-conditions.md)
unresolved, both overall and for the two 7 s fades together.

The [offline repeat](2026-12-26-repeat-mixing.md) reproduced the
original studies. [1100](../experiments/1100-window-audit.md) registered
the additional analyses after the earlier results were known. All
material comes from the same 117 UnmixDB development targets and 24
unindexed surroundings. The repeat supplies no new recordings.

For the next draft, lead with the paired counts and give both directions
of disagreement beside retention. Reserve “same hits” for an explicit
set comparison. In the extension the original in-label winners alone
could support 619 recoveries, but the unrestricted recount used exactly
those winners on 272. Keep the original seeded intervals in the main
text and the sensitivity calculations below alongside the methods.

## Count the disagreements in both directions

L uses one search. X (L+S) accepts either the original or a second
search offset by 5 s. Y (L2r) accepts either the original decision
or a recount 5 s away on the first search's retained fits. Each needs
240 hits in at least three 10 s windows on one grid. The last four
columns partition the misses of L. The 7 s row is part of the extension.

| Design | Plays | L | X | Y | Both | X only | Y only | Neither |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Control | 702 | 463 | 559 | 563 | 94 | 2 | 6 | 137 |
| Extension | 5616 | 2402 | 3093 | 3062 | 631 | 60 | 29 | 2494 |
| Both 7 s | 2808 | 700 | 1017 | 1011 | 291 | 26 | 20 | 1771 |

Merge spans within each file. Credit the exact target with positive
overlap and repeat using the best event at intersection over union
≥0.30, matching at most one event. Use native spans for the searches
and the extreme selected anchors on each passing grid for Y. The CLI
keeps the original span. Both scores agree play by play. No other file,
false event or omitted-fold name appeared. These development indexes
provide little evidence about errors on related recordings.

On the control, L, X and Y found the same 114 targets at least once.
The two X-only plays were 15 s fades. Retention was 14/16 there and
80/80 elsewhere. This split is retrospective. The six other Y gains
spanned four targets. In the extension the 60 losses involved 42
targets and the 29 gains involved 25. On 15 s plays with 7 s fades
X and Y each found just 19 of 936, with nine X rescues.
See [1081's breakdown](2026-12-25-mixing-conditions.md) for all cells.

## Which earlier hits suffice?

Start with every L miss credited by X. Keep missing vectors as failures.
Each measured rescue had just one first-search fit of the target.
Both the full and frozen counts failed at zero. Shift that same fit.
Each stage needs the count, the candidate span and its merged event
to pass. A reselects from all reachable entries. B also requires a
pass on entries with anchors inside the inclusive label. Freeze the
original zero-grid winners inside the label. Strict C requires A and B
and keeps every frozen ID on regrouping. Independently, [1071](../experiments/1071-frozen-entries.md)
allows losses from that frozen set, with no substitutes. The last two
columns compare A's actual winning IDs with the frozen set and with
the complete original winning set respectively.

| Design | X rescues | Measured | A | B | Frozen, losses allowed | Strict C | A = frozen | A = original |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Control | 96 | 96 | 94 | 94 | 94 | 48 | 33 | 38 |
| Extension | 691 | 682 | 631 | 622 | 619 | 366 | 272 | 292 |
| Both 7 s | 317 | 315 | 291 | 286 | 284 | 162 | 111 | 111 |

A covered exactly the shared recoveries. Every successful frozen
subset also passed B. In the extension, restricting to in-label hits
lost nine of the 631. Prohibiting new IDs lost three more. Requiring
all earlier in-label winners to survive lost another 253. Of the 366
strict successes, 272 used exactly those IDs in the unrestricted
recount. A sufficient set need not be the set actually chosen.

Check the two numerical conditions separately on the frozen input.
Of 96 measured control cases all reached 240 and 94 had three windows.
Of 682 in the extension, 645 reached 240 and 647 had three windows.
Of the 63 measured failures, 35 lacked three windows, including nine
that also fell below 240. The other 28 lacked hits alone. Count failures
before credit. Every numerical pass emitted a span and retained both
kinds of credit. Nine further extension rescues lacked a measured fit.

| Successful subsets with losses | Plays | A contains survivors | A equals survivors | B contains survivors | B equals survivors |
|---|---:|---:|---:|---:|---:|
| Control | 46 | 45 | 19 | 45 | 21 |
| Extension | 253 | 242 | 57 | 242 | 57 |
| Both 7 s | 122 | 115 | 20 | 115 | 20 |

Neither selection restored any dropped ID on these plays. The losses
were in the middle shifted bin, combining adjacent original bands more
than two residual frames wide together. All occupied bins had at least
three entries. The first maximum broke 13 ties in the control and 59
in the extension. IDs index one fit's vector, including repeated
coordinates. A timestamp inside the label cannot establish the origin
of the entire pair or fit. See [methods](../publication/paper/methods.md).

## Three tests on the original 239 misses

[0851](../experiments/0851-unmixdb-window-test-result.md) counted a
placement as feasible if the in-label hits passed on a positive width
of grid starts. W2 at 240 needs two qualifying windows on the full
original fit and a credited event. The raw “too few windows” category
requires at least 240 winners on one fit at zero using **in-label**
hits, before event credit. No clipped fit passed the three-window count at zero.

| In-label placement | Both X and Y | X only | Y only | Neither | W2 and raw | W2 alone | Raw alone | Neither W2 nor raw |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Feasible, 165 | 94 | 2 | 6 | 63 | 164 | 0 | 0 | 1 |
| Infeasible, 74 | 0 | 0 | 0 | 74 | 2 | 0 | 0 | 72 |

Read the two groups of four columns separately. W2 and the raw cause
picked exactly the same 166 plays here. That agreement is empirical.
A high clipped count can come from just one window, and a full fit
can use hits outside the label. Neither criterion is interchangeable
with feasibility. The fixed policies together reached 102 of the
165 feasible misses. Selecting a different start for each labelled
miss would use information unavailable during search.

## Sensitivity to the music in the sample

Keep the original seeded intervals. The [0850 plan](../experiments/0850-unmixdb-window-test-registration.md)
and [0851 results](../experiments/0851-unmixdb-window-test-result.md)
give X−L **+13.68 points [11.11, 16.24]** and the feasible fraction
0.690 [0.589, 0.796]. [1011](../experiments/1011-public-rescue-results.md)
gave 97.9% [94.7, 100] retention over 97 targets with misses.
[1031](../experiments/1031-fixed-hit-results.md) gave strict C
50.0% [39.6, 60.2] over all 117 targets. The majority question for C
remains unresolved.

The next table gives deterministic 95% ranges from the **entire
empirical resampling distribution** for the control. Differences are
percentage points over all plays. Other rows are percentages over X
rescues, except feasibility over L misses. The target column uses all
117 targets except for feasibility (97). Retention has the same rounded
endpoints over 97. The final column is the range of estimates after
deleting one context at a time.

| Control | Observed | Whole targets | Whole contexts | Omit one context |
|---|---:|---:|---:|---:|
| X−L | +13.68 | 11.11 to 16.38 | 11.50 to 16.00 | 13.03 to 14.29 |
| Y−L | +14.25 | 11.54 to 16.95 | 12.33 to 16.39 | 13.64 to 14.60 |
| Y−X | +0.57 | −0.28 to 1.57 | −0.38 to 1.72 | 0.29 to 0.75 |
| Shared, B or frozen with losses | 97.92 | 94.79 to 100 | 94.83 to 100 | 97.67 to 98.91 |
| Strict C | 50.00 | 39.53 to 60.44 | 41.67 to 58.75 | 48.89 to 52.17 |
| A = frozen | 34.38 | 25.00 to 44.07 | 26.44 to 42.86 | 32.58 to 36.26 |
| Feasible | 69.04 | 58.73 to 79.53 | 59.69 to 79.57 | 67.26 to 71.62 |

Each target shares a single draw of phase, passage and context across
six renders. As an alternative, draw 24 whole context groups of targets,
with replacement. Groups vary in size. Each draw sums the numerator
and denominator before division. This preserves play weighting.
It treats whole groups as exchangeable and cannot isolate a context
effect. Deletion measures influence and supplies no confidence interval.

| X rescues per target | None | One | Two | Three |
|---|---:|---:|---:|---:|
| Control targets | 54 | 33 | 27 | 3 |

The 54 include 20 targets without misses. Of the 63 with rescues,
61 kept every rescue. Two targets and two contexts carried all losses.
Drawing 97 blocks from targets with misses leaves out both loss targets
with probability (95/97)^97, about 13.25%. Excluding empty draws changes
this by less than 10⁻⁴³. Perfect retention also takes 13.30% of the
nonempty 117-target draws and 12.39% of the nonempty context draws.
The upper endpoint of 100% says little about future reliability.

## The extension and the paired change

The same denominators and units apply. Brackets give 95% intervals from
10,000 whole-target draws, including both contexts of each target. Both
7 s treatments together supply half the extension. Keep the two
[1080 primary comparisons](../experiments/1081-mixing-results.md)
separate from the extra diagnostics.

| Outcome | Extension | Both 7 s | Omit one context, extension |
|---|---:|---:|---:|
| X−L | +12.30 [11.27, 13.32] | +11.29 [9.97, 12.61] | 12.12 to 12.50 |
| Y−L | +11.75 [10.59, 12.87] | +11.08 [9.69, 12.43] | 11.56 to 11.94 |
| Y−X | −0.55 [−0.96, −0.16] | −0.21 [−0.71, 0.28] | −0.62 to −0.46 |
| Shared | 91.32 [88.29, 93.90] | 91.80 [88.25, 94.95] | 90.99 to 91.84 |
| B | 90.01 [86.86, 92.80] | 90.22 [86.42, 93.69] | 89.62 to 91.23 |
| Frozen with losses | 89.58 [86.38, 92.43] | 89.59 [85.57, 93.21] | 89.16 to 90.77 |
| Strict C | 52.97 [47.17, 58.87] | 51.10 [43.40, 58.59] | 52.05 to 54.01 |
| A = frozen | 39.36 [34.47, 44.39] | 35.02 [28.06, 41.74] | 38.32 to 40.12 |

Six targets had no X rescue and 69 of 111 kept every rescue. On 7 s
fades 17 had no rescue and 78 of 100 kept every rescue. Counts of
targets retaining everything depend on the opportunities per target.
All 24 contexts contributed rescues in the extension, against 22 in
the control. Each extension target has two different contexts, so
resampling contexts alone would split its block.

For X−L, Y−L and Y−X respectively, exact target resampling gives
[11.27, 13.34], [10.61, 12.89] and [−0.96, −0.18] overall and
[9.97, 12.61], [9.72, 12.43] and [−0.71, 0.28] on the combined
7 s fades. These small differences reflect simulation of discrete
endpoints. The exact calculation removes draw noise. Neither approach
provides exact population coverage.

Pair the two designs by target. **Extension minus control** retention
changed by −6.60 points [−10.44, −2.66] and the signed Y−X gap by
−1.12 points [−2.21, −0.20]. Each draw uses the same target multiplicities
in both designs and recomputes both ratios. The rescued plays can
change. The extension changes source draws, context, levels, phase
and speed together. Duration and speed are coupled within each target.
Moving padding changes analysis framing even when the musical samples
match. Only the within-query recount holds fits fixed. These changes
do not establish a cause, a preferred policy or a gain in real tracklists.

## Checking the calculations

The [runner](../../scripts/analysis/reproduce_mixing.py) writes local
frequency tables in `statistics.json`. In each metric, read each
histogram row as numerator, denominator and multiplicity. For example,
the control X−L target distribution is 54 copies of (0,6), 33 of (1,6),
27 of (2,6) and three of (3,6). The numerator totals 96 and denominator
702. Include (0,0) blocks for rescue-conditioned ratios. Keep the
detailed tables local.

For n blocks start with weight one at (0,0). Repeat n times, adding
each observed pair to every accumulated pair, multiplying their
weights and summing weights at identical new pairs. The weights sum
to nⁿ. Omit sums with zero denominator. Sort the remaining rational
ratios and take the first reaching 1/40 and 39/40 of valid weight.
For simulated draws, use Python Random.choice on sorted target blocks,
seed 18406 within the extension and 18701 across designs. Trim the
lowest and highest 250 of 10,000 values. No simulated draw or context
deletion had a zero denominator. Intervals are pointwise sensitivities
conditional on this index and the observed blocks. None measures
variation across rebuilt libraries or independent DJ sets.

## Error denominators for the draft

These checks use the written records alone. No private search or
rescoring was part of this audit.

- [0831](../experiments/0831-shifted-windows-safety-registration.md), N3, and
  [0900](../experiments/0900-overlapping-windows-registration.md), step 3, set a limit
  **per panel**. [0905](../experiments/0905-one-search-rules-shared-panels.md) reports
  35 additional wrong result-file pairs over L for each of two windows
  at 240 and pooling at 242 with fallback. The first panel supplied
  1,120 results across offsets and indexes. That gives 3.125 added
  pairs per 100 results, above two (22.4 pairs total). Including the
  other 760 results would reverse the comparison. A result can name
  several files. Two cuts became newly wrong in two indexes each.
- [0920](../experiments/0920-one-search-rules-fresh-absent-registration.md) and
  [0921](../experiments/0921-one-search-rules-fresh-absent-result.md) count recordings with a
  documented relative or unresolved file on intact omitted excerpts.
  Both L and Y flagged six of 3,000 recordings, seven recording-file
  pairs each. Y added a flagged file on zero recordings. An addition
  counts even if L flagged a different file on that recording.
  X flagged seven recordings, adding a file on two. Pooling at 200
  flagged eight, adding on three. One recording had additions under
  both X and pooling.
- Under independent comparable recording draws the one-sided 95%
  binomial upper limit for **Y additions** is
  1 − 0.05^(1/3000) = 0.0998%. The corresponding limit for any Y
  flag was 0.39%. These are individual bounds in that omission
  design. Neither implies a general error rate or an adopted tolerance
  of one per thousand. The [name-enriched sample](../experiments/0941-relatives-by-placement-result.md)
  used a different definition.
  An absent-arm addition there requires L to have named no relative.
