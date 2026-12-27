# How often would interruptions have to occur to change the ranking?

**At the historical primary thresholds, the engines tie when interruptions
account for 3.65% of the weight on 30 s queries.** That answer keeps the
observed proportions of conditions inside each group. At the observed
24.36%, pairs found 210 more queries. With interruptions removed, triplets
found 28 more. Remove just one of the two speed-change conditions as well
and the answer depends on which one we remove.

This reproduces the post hoc comparison in [the engine article](../publication/paper/engines.md).
It does not estimate how often records jump in a DJ set. The units are
synthetic excerpts, not whole plays, incidents per hour or an audience's
listening time. The data come from one drum and bass collection. All arms
had been scored before. [1380](../experiments/1380-engine-weights.md)
registered this arithmetic after the original results were known.

## What contributes to the difference?

The primary comparison uses the joint B4 ceilings. The pair engine needed
75 hits across at least three windows. The triplet offset was −55, giving
totals of 25 or 17 hits in its two clauses. The latter still requires
three windows with at least ten hits each. The two totals count different
evidence from the pair engine's hits. Neither engine changed for this study.

A correct query has at least one passing detection of the credited recording
cluster or a same-title credit. A query may also have an error. Differences
below are **triplet minus pair** in percentage points of recall.

| 30 s test queries with the target present | Queries | Pair | Triplet | Pair only | Triplet only | Difference |
|---|---:|---:|---:|---:|---:|---:|
| Four fixed interruptions | 312 | 187 | 34 | 153 | 0 | −49.04 |
| Two drawn interruptions | 224 | 170 | 85 | 85 | 0 | −37.95 |
| All interruptions | 536 | 357 | 119 | 238 | 0 | −44.40 |
| Twelve other conditions | 1,664 | 1,468 | 1,496 | 88 | 116 | +1.68 |
| All 18 conditions | 2,200 | 1,825 | 1,615 | 326 | 116 | −9.55 |

The four fixed recipes are a cue, a repeated loop, a needle skip and
a timed skip (78 queries each). The drawn cue and skip have 112 each.
The net counts add to −153 − 85 + 28 = −210. Dividing by 2,200 before
rounding gives −9.54545… points, which rounds directly to **−9.5**
at one decimal. Rounding the two-decimal display again would give −9.6.

The test pool contains 307 recording clusters in 307 families. All
contributed controls. Only 78 families contributed to each fixed
condition and 56 to each drawn condition. Counts of families across
rows cannot be added. In particular 112 queries do not imply 112
independent recordings. The remaining group includes 404 controls
and three blend conditions of 50, 70 and 70 queries. In the original
split, 2,924 of 22,330 queries across all arms were excluded because
an audible partner was on the other side. The exclusions include
1,886 blends and 1,038 brief plays. They cannot be put back into the
30 s pool from these totals.

All 18 conditions are present at 30 s. The separate 60 s and 90 s
tables each have 482 queries from 60 recordings across nine conditions,
none interrupted. The 186 brief plays from 31 recordings form a separate
six-condition table. There is no interruption estimate for those lengths.
Nor is there a full cross of condition with panel, recording or other
damage. A missing cell has unknown recall. Reweighting observed rows
also changes which recordings contribute. It gives no causal estimate
of adding an interruption to the same excerpt.

## Changing the share of interruptions

Let x be their share of query weight from 0 to 1. Within each group
give each query the same weight. If a and b are the respective triplet
minus pair differences on other queries and interruptions as fractions,
the difference in points is

```text
D(x) = 100 [(1 - x) a + x b]
a = 28/1664       b = -238/536       x observed = 536/2200
```

At any target gap g in points, x = (g/100 − a)/(b − a) if the result
is in [0, 1]. Equal endpoints give either equality throughout or no
solution. The primary tie is **67/1835**. Below that share triplets
answer more, above it pairs answer more. Pairs first reach a five-point
gap at 9313/64225 (14.50%). Triplets never reach five here.

The original thresholds stay fixed even at x = 0 and x = 1. The
following table uses the same observed within-group proportions for
every setting. H is the pair threshold and k the triplet offset.
“Joint” constrains related and other errors. “Other” constrains only
the latter. D columns are in points. The last three columns are the
interruption shares for the specified gaps. A dash means unreachable.

| Setting | H | k | D(0) | D(observed) | D(1) | +5 | Tie | −5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Usual, unmatched | 240 | 0 | +1.92 | −9.36 | −44.40 | – | 4.15% | 14.94% |
| B1 joint | 408 | +140 | −10.58 | −18.09 | −41.42 | – | – | – |
| B2 joint | 293 | +60 | −8.35 | −16.95 | −43.66 | – | – | – |
| B3 joint | 190 | −32 | +6.97 | −5.55 | −44.40 | 3.84% | 13.57% | 23.30% |
| B4 joint | 75 | −55 | +1.68 | −9.55 | −44.40 | – | 3.65% | 14.50% |
| B2 other | 88 | −36 | −1.98 | −12.32 | −44.40 | – | – | 7.11% |
| B4 other | 58 | −55 | −0.12 | −10.91 | −44.40 | – | – | 11.02% |

All seven lines decrease. At B1 and B2 joint the gap already exceeds
five points in favour of pairs at zero interruptions. At B4 other the
same triplet setting as B4 joint answers 1,496 other queries, but pairs
now answer 1,498. Even the sign at zero depends on the comparison.

## Which mixtures reverse the ranking?

**Change only the interruption recipes.** Let y be the fraction of
interrupted weight on the four fixed conditions, keeping the proportions
within each subgroup. Substitute b = −y(153/312) − (1 − y)(85/224).
At B4 joint the tie moves continuously from 4.25% for drawn alone to
3.32% for fixed alone. The observed y is 312/536. At the original x,
the respective gaps are −7.97 and −10.67 points. If we instead delete
the fixed queries entirely, x falls to 224/1888 and the gap is −3.02.
Delete the drawn queries and x is 312/1976 with a gap of −6.33.
At B3 joint deleting the fixed group changes the sign (+1.64), while
giving all interrupted weight to drawn at the original x does not (−3.97).

Keeping the other group unchanged but allowing any weights on all six
interruptions gives b between −50/78 (loop) and −26/78 (fixed cue).
The tie can be anywhere from 2.56% to 4.81%. Neither interruption
subgroup nor even a single interruption recipe can reverse the result
at 24.36% with the original other mix.

**Change the other recipes.** Two speed changes contribute +54 of
138 and +21 of 60 net answers. Noise contributes +27 of 138. Against
these stand −29 from high-pass filtering, −18 from clipping, −15 from
broadcast processing and −12 across the blends. The other three
conditions contribute zero. This leaves +28.

- Without the 138-query speed change the remaining gap excluding
  interruptions is −26/1526 (−1.70 points). Pairs answer more at every
  interruption share. Without the change throughout the excerpt it is
  +7/1604 (+0.44 points), with a tie at 0.97%.
- Omitting noise leaves just +1/1526, with a tie at 0.15%. Omitting
  high-pass filtering raises the tie to 8.16%. These are the extremes
  of the 11 crossings after dropping one other condition. Dropping
  one interruption recipe gives six crossings from 3.48% to 3.94%.
- Across all 18 single omissions, B4 joint stays negative both with
  the remaining queries weighted equally (−12.80 to −7.54 points)
  and with x held at 24.36% (−12.11 to −7.83). At all seven settings
  every single omission keeps that negative sign at both weightings.
- Equal weight per condition **within** each group changes the primary
  endpoints to +3.55 and −45.34, the tie to 7.26% and the observed-share
  gap to −8.36 points. The usual tie moves to 15.11%. Even B4 other
  then crosses, at 3.22%. Equal weight across all 18 would additionally
  set x to one third.

**Sharp limits over observed recipes.** For any nonnegative weights
summing to one within each group, a and b are weighted means of the
cell gaps. For x below one, triplets answer more exactly when
a > −xb/(1 − x). Equality gives the tie. For example, with the original
interruption proportions and share the other conditions must give
triplets more than 238/1664, or 14.30 points. The 138-query speed change
alone gives +39.13, so that mix can reverse the ranking at the original x.
At x = 1 only b matters.

Each mean can reach its smallest and largest cell gaps by putting all
weight on the corresponding recipe. The two groups can be varied
independently. Thus substituting both minima or both maxima into D
gives exact lower and upper bounds. Mixing those two allocations
attains every value between. The audit checks all 12 × 6 corners.

| Free weights at B4 joint | Range at observed x, points | Largest x allowing a tie |
|---|---:|---:|
| Other conditions only | −20.79 to +18.78 | 46.84% |
| Both groups | −25.59 to +21.48 | 54.00% |

Here a ranges from −29/220 to +54/138. The lower bound stays negative.
For the first row the upper bound crosses zero at 2412/5149, for the
second at 27/50. Below each crossing either sign or equality is possible.
At the crossing pairs can answer more or tie. Above it pairs always
answer more. In general a tie is possible wherever the bounds contain
zero, even if neither bound crosses it. These are attainable ranges
under chosen weights, not estimates of sampling uncertainty.

## What stays fixed and what remains unknown?

[0740](../experiments/0740-equal-cost-registration.md) matched a single
count on 419 queries from nine families. Its 1,080-query comparison
is separate. [0761](../experiments/0761-second-grid-against-a-lower-threshold.md)
compared a second grid with changing the threshold on generated brief
plays. Neither supplies rows here.

[0801](../experiments/0801-risk-curves-registration.md) chose the most
lenient thresholds meeting each budget on 9,629 development queries.
B1 through B4 allowed 0.5, 1, 2 and 4 related errors per hour and
0.05, 0.1, 0.2 and 0.5 other errors per hour respectively. Each class
counts queries with at least one such error across **all** arms and
lengths. The test denominator was 97.90 hours over 9,777 queries,
including absent targets. Test rates for each constrained class had
to be at most 1.5 times its ceiling and differ by at most half the
ceiling. The four-decimal rates confirm every recorded flag.

- B4 joint passed with pair and triplet rates of 3.5138 and 2.1655
  related, 0.2554 and 0.4903 other per hour. Passing allowed unequal
  rates. Counting unresolved cases as other instead gives 3.6364
  and 2.5843, both over tolerance.
- B1 other (H 116, k −26) failed on the gap between 0.0204 and
  0.0613, above 0.025. B3 other (H 70, k −49) failed on 0.3473
  versus 0.2451, exceeding both the 0.30 pair limit and the 0.10
  gap limit. We give neither a ranking nor a crossover.
- Reweighting recall does not change those historical checks. We
  cannot claim comparable error rates on a new mixture. That would
  require condition-specific errors and exposure across arms and
  lengths, and a new calibration if the development mix changed.
  The aggregate curves report risks by arm, without that joint detail.
  As the [later audit](../experiments/1162-listening-results.md) explains,
  strongest candidates alone cannot establish what other passing files
  would remain or reconstruct partners, credits and the family split.
  We retain the original labels and thresholds throughout.

The original B4 joint 95% interval was [−12.73, −5.78] points from
1,000 draws resampling development and test families separately and
repeating calibration. A lead required at least five points and an
interval excluding zero. A small difference required the whole interval
inside ±5. The original pooled result favoured pairs. Neither the sign
nor a five-point crossing on a reweighted line supplies a new verdict.

Leaving out one test family at a time gave [−9.74, −9.29] on the original
pool. Recalibrating without each development family holding an event
gave [−9.86, −9.55]. These ranges do not transfer to new mixtures.

One conservative check is possible without interruptions at B4 joint.
Only five cells have any triplet-only answers. In each, the number of
queries equals the number of contributing families. Removing one target
family therefore removes at most five triplet-only answers. It removes
at least one tied control too. If i triplet-only answers disappear,
the remaining net is at least 28 − i with at most 1663 − i queries.
The smallest such bound for i from 0 through 5 is 23/1658, about
+1.39 points. This bounds the sign after deleting a family's own
queries and repooling the rest. It leaves appearances as a partner
untouched. It is not an exact deletion range. We lack the joint
allocation of answers to targets across recipes and the calibration
draws. We cannot identify the influential targets, reproduce their
individual effects or give an interval for the crossing.

## Figure specification and static alternative for the next draft

Use a line chart titled **When do the engines answer equally often?**
Label x **Interrupted share of 30 s queries (%)** and y **Triplet minus
pair recall (percentage points)**. For the main B4 joint line use
0–100% and −50 to +10 points with a clear zero rule. Add a labelled
detail of 0–10% for the small positive region. Mark the tie and observed
share directly, identifying which engine answers more above and below
zero. Give the usual unmatched setting and B3 joint as optional labelled
comparisons. Differentiate lines by stroke pattern and text. Keep failed
settings out. Do not draw a confidence band. If showing the attainable
range, label it as different choices of condition weights.

Caption or text alternative: At fixed B4 joint thresholds the 536
interruptions favour pairs by 44.40 points. The other 1,664 queries
favour triplets by 1.68. Keeping recipe proportions inside each group,
the lines of recall meet at 3.65% interruptions. The observed 24.36%
gives pairs 9.5 points more recall. These 2,200 synthetic queries reuse
307 recordings. Live-set frequencies are unknown.

| Interrupted weight | Pair recall | Triplet recall | Gap in points |
|---|---:|---:|---:|
| 0% | 88.22% | 89.90% | +1.68 |
| 3.65% (tie) | 87.43% | 87.43% | 0.00 |
| 5% | 87.14% | 86.52% | −0.62 |
| 10% | 86.06% | 83.13% | −2.93 |
| 14.50% (five points) | 85.09% | 80.09% | −5.00 |
| 24.36% (observed) | 82.95% | 73.41% | −9.55 |
| 50% | 77.41% | 56.05% | −21.36 |
| 100% | 66.60% | 22.20% | −44.40 |

Compute positions from the fractions before rounding labels. The
[counts](2026-12-27-engine-counts.csv) contain one row per setting
and condition. Sum each engine's counts and denominators within groups
before division. The [scenarios](2026-12-27-engine-weights.csv) give exact
fractions, including gap columns (multiply by 100 for points). Use the
`observed` row for each main line. Empty crossings mean unreachable,
`all` means equality throughout. The `fixed only` and `drawn only` rows
name the subgroup retained. `after_deletion` uses remaining frequencies.
The two minimum rows list the attainable signs at observed x for their
respective ranges. See [replay](../session-216-checklist.md#replay).
