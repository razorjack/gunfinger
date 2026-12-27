<!-- Revised standalone draft. Sources follow each group. See claims.md and check.md. -->

# Which fingerprint finds more music when we limit wrong names?

On 1,080 thirty-second excerpts, Gunfinger’s experimental triplet search found 739. Its usual pair search found 621. But the triplet search also named a related version more often when we left the right recording out of a small test library.

When we let the pair search name as many related versions on that test, it found 763 excerpts. When we instead tightened the triplet rule to match the pair search’s count, triplets kept a lead. The same recordings give different answers depending on where we set the thresholds.

<!-- src: 0740, 0741 -->

We tried two ways to make the comparison fair. First we matched that single count. Then we limited two kinds of mistakes separately, choosing thresholds on one group of recordings and comparing recall on another. We recorded both plans before rescoring saved searches. We had already seen the results at the engines’ usual settings, so both studies are retrospective. Here “usual” means the settings of those searches. We haven’t repeated this comparison with today’s code.

## Two ways to handle changing speed

The CLI hashes **pairs** of spectral peaks and looks for agreement in their time offsets [Wang 2003]. It tries 41 speed ratios from 0.92 to 1.08 with pitch moving together with tempo and the same 41 with pitch fixed. It refines promising alignments at a fitted speed. Here it needs at least H matching hits across at least three ten-second windows, normally H = 240. We used one grid throughout.

Our research engine hashes **triplets** of event points in a constant-Q representation, following Six and Leman [2014] and Six [2021]. A turntable speed change scales the time gaps equally and shifts log frequencies together. Ratios of gaps and differences of log frequencies survive in principle. In practice peak selection and rounding can change the hashes. We check the timing of the hits and link alignments across windows. This is Gunfinger’s own implementation, available in the evaluation harness. Our results apply to these two implementations. We did not benchmark the authors’ Panako releases here.

<!-- src: adr-0001, adr-0008, adr-0026, design, 0740 -->

We used a reference quota of 40 triplets per second, without combining evidence across breaks. A detection passes if either of these conditions holds.

- At least three windows contribute at least 80 hits in total.
- At least three windows each have ten or more hits, and those windows alone contribute at least 72 in total.

We add the same offset *k* to 80 and 72, leaving the ten-hit minimum alone. At *k* = +21 the totals become 101 and 93. The two engines count different objects. We compare their credited queries and errors.

<!-- src: 0740, 0741, design -->

## Matching the number of related versions

For calibration we left the played recording out of a 262-track index. A query counted once if the engine named any designated relative. We used 419 queries from 22 recordings in nine families. Two families supplied 199 queries. At the usual settings, pairs gave 105 positives and triplets 181.

We transferred those thresholds to a much larger drum and bass collection. Each of 120 recording clusters supplied the same nine conditions, including an intact control, two changes of speed within the excerpt, two blends, noise, clipping, broadcast processing and high-pass filtering. The shorter excerpts came from the middle of the same 90 s renders. A correct answer names a credited file on the query.

<!-- src: 0690, 0740, 0741, 0800 -->

**Table 1.** Correct answers out of 1,080 private 30 s queries. Differences throughout are **triplet minus pair** in percentage points. The 95% intervals here resample whole clusters 10,000 times with the thresholds fixed.

| Pair H | Triplet k | Related queries, pair / triplet | Pair | Triplet | Difference |
|--:|--:|---|--:|--:|---|
| 240 | 0 | 105 / 181 | 621 | 739 | +10.9 [+7.8, +14.1] |
| 131 | 0 | 181 / 181 | 763 | 739 | −2.2 [−5.8, +1.5] |
| 240 | +21 | 105 / 105 | 621 | 676 | +5.1 [+1.9, +8.2] |
| 220 | +21 | 105 / 105 | 645 | 676 | +2.9 |

<!-- src: 0740, 0741, 0743 -->

Our primary comparison was the second row. We required a lead of at least five points and an interval excluding zero, or an interval entirely within ±5 to call the difference small. **Neither criterion held.** Pairs alone answered 187 queries and triplets alone 163. Dropping one calibration family at a time moved the matched pair threshold between 118 and 141. In the reverse comparison the triplet offset ranged from +18 to +27. Even on the full panel, lowering H to 220 kept the same count of 105. The last row shows how much that choice matters.

At 60 s the primary settings gave 981 answers for pairs and 919 for triplets out of 1,080, a difference of −5.7 [−7.8, −3.8]. These are repeated measurements on the same recordings.

<!-- src: 0740, 0741, 0743 -->

### Did the other mistakes match?

We checked 8,540 queries from 860 omitted recordings. At H = 131 and *k* = 0, pairs named six unresolved recording-file pairs and triplets three. Counting the same unresolved file again on each query gives 35 and 16 query-file pairs. Each engine also named one documented related recording-file pair. On a separate 1,114 queries from 119 recordings omitted with a relative indexed, the unresolved counts were 94 and 80 recording-file pairs. These are counts of distinct combinations. They don’t tell us how many independent recordings or listeners were affected.

<!-- src: 0740, 0742 -->

### Do the thresholds travel?

We applied the same settings to UnmixDB’s own generated mixes. The catalogue held 141 source excerpts. From 1,212 mixes we scored 3,542 audible whole plays of 117 recordings, setting aside 63 clipped and 31 silent plays. A passing detection of the correct file had to overlap the play. Each playlist appears in 12 variants.

**Table 2.** Correct answers out of 3,542 audible plays at the transferred thresholds, with 95% intervals from 10,000 resamples of recordings. The draws keep repeated appearances together but don’t resample every combination of tracks in a mix.

| Pair H | Triplet k | Pair | Triplet | Difference |
|--:|--:|--:|--:|---|
| 240 | 0 | 2,368 | 2,795 | +12.06 [+8.84, +15.52] |
| 131 | 0 | 2,809 | 2,795 | −0.40 [−2.65, +1.90] |
| 240 | +21 | 2,368 | 2,672 | +8.58 [+5.25, +12.17] |

No setting produced a wrong entry here. The catalogue has too few related versions to establish comparable error rates. Most of the last row’s lead came under distortion and bass processing. These mixes reuse the source recordings of our [short-play study](/research/short-plays-and-window-placement/) <span class="draft-mark">Draft</span>.

<!-- src: 0700, 0705, 0850, 0853, 0854 -->

## Separate limits for two kinds of error

We next used six private panels searched by both engines on the same renders. They include indexed targets, omitted recordings and targets left out with a relative indexed. Across 22,330 queries from 4,720 recording clusters we grouped recordings linked by same-title credits, listening judgements or measured shared passages into families. A hash assigned each family to development or test. We excluded 2,924 queries whose audible partner fell on the other side. That left 9,629 development queries from 2,328 families and 9,777 test queries from 2,379 families. The 30 s queries here form a different sample from Table 1.

<!-- src: 0800, 0801, 0802 -->

We credited the target cluster or an explicit same-title link. An audible partner or its credited equivalent was neutral. A **related error** meant a different version documented by ear, a measured link through shared audio or an inferred link by artist or title to the target or partner. An unresolved file without such a link counted as **other**. A correct answer and either error can occur together. The labels were frozen for scoring. Requiring the exact cluster changed no test query’s credit at the selected budgets. Names alone cannot settle identity.

For each class we counted queries containing at least one error per hour of query audio, including queries with the target absent. For brief plays we used the expected render length, play duration plus 15 s. The test denominator was 97.90 hours, rounded. For recall we counted only queries with the target present, separately at each length. Changing how the audio is cut into queries could change these rates even if a listener hears the same music.

<!-- src: 0800, 0801, 0802, adr-0022 -->

We chose the lowest development threshold meeting both ceilings for each engine. We tried integer pair thresholds from 20 to 1,500 and triplet totals for the second clause from 12 to 1,072. Saved reports reached below the tested thresholds. On test audio each constrained rate had to stay within 1.5 times its ceiling and the engines’ gap within half the ceiling before we could interpret recall by the five-point criteria.

**Table 3.** Joint ceilings and observed test rates in queries per hour. Paired values list pairs first, then triplets. The primary row used the most lenient ceilings both engines met on development data. All four settings met the test tolerances. The last two columns give triplet minus pair recall in percentage points.

| Ceilings, related / other | H / k | Related | Other | 30 s difference | 60 s difference |
|---|---|---|---|---|---|
| 0.5 / 0.05 | 408 / +140 | 0.52 / 0.47 | 0 / 0 | −18.1 [−22.6, −10.2] | −18.7 [−25.2, −9.8] |
| 1 / 0.1 | 293 / +60 | 0.82 / 0.81 | 0.010 / 0.010 | −17.0 [−21.6, −8.6] | −10.2 [−16.1, −0.4] |
| 2 / 0.2 | 190 / −32 | 1.68 / 1.80 | 0.020 / 0.112 | −5.5 [−12.0, −1.5] | +5.2 [−3.8, +8.7] |
| 4 / 0.5 | 75 / −55 | 3.51 / 2.17 | 0.255 / 0.490 | −9.5 [−12.7, −5.8] | −0.2 [−2.8, +4.7] |

<!-- src: 0800, 0801, 0802 -->

The 95% intervals repeat calibration in each of 1,000 draws, resampling development and test families separately. Every draw had feasible settings. In the last row at 30 s, pairs found 82.95% and triplets 73.41% of 2,200 queries from 307 recordings. Pairs alone found 326 and triplets alone 116. That puts pairs ahead by 210 queries, enough for a lead by our five-point rule. At 60 s the interval fell inside ±5 points. Those 482 queries came from only 60 recordings on one panel. The result applies to that comparison.

Meeting the tolerances still permits different rates. At the primary settings, 25 versus 48 test queries had an other error. Counting all unresolved cases as other raises those rates to 3.64 and 2.58 per hour, both beyond tolerance. Even at fixed labels the chosen thresholds vary. Across bootstrap draws the primary pair threshold had a 95% interval of 54 to 120.

<!-- src: 0801, 0802, 0803 -->

**What if a related version is acceptable?** We also calibrated against the other-error ceiling alone. The registered secondary comparison at 0.5 per hour selected H = 58 and *k* = −55. The 30 s difference was −10.9 [−13.4, −8.7] and the 60 s difference −1.7 [−3.4, +0.3]. At 0.1 the respective differences were −12.3 [−15.1, −7.5] and −0.6 [−4.4, +3.9]. At 0.05 and 0.2 the test rates failed the tolerances, so we draw no ranking from those settings.

<!-- src: 0801, 0802 -->

## Which conditions matter?

On 30 s excerpts with a change of playback speed, triplets led by **+39.1 points [+28.3, +52.8]** at the primary joint ceilings. With speed changing throughout, the lead was +35.0 [+23.2, +55.4]. Both engines found every intact control at that setting. Pairs did better on broadcast processing, high-pass filtering and interruptions. These are secondary comparisons.

The pooled result depends on how often we generated each condition. Removing the six skip, cue and loop conditions after seeing the results removed 536 queries. On the remaining 1,664 the difference changed from −9.5 to +1.7 points, a descriptive estimate without an interval. We don’t know how to weight these conditions for a live set.

<!-- src: 0802, 0803 -->

### How much weight would change the result?

At the historical primary setting (B4 joint, H = 75 and *k* = −55), pairs alone answered **238** of the 536 interrupted queries. Triplets alone answered **none**. On the other 1,664 queries, pairs alone answered 88 and triplets alone 116. That leaves triplets ahead by 28 outside the interruptions.

Give interruptions a fraction *x* of the weight. Keep the original proportions of recipes within each group. The triplet advantage in percentage points is `100 × [(1 − x) × 28/1664 − x × 238/536]`. It reaches zero at **67/1835**, about **3.65%**. The observed share was 536 of 2,200, or 24.36%.

![The lead changes hands at about 3.65% interruptions with the original mix within each group.](figures/engine-weights.svg)

**Figure 1.** Reweighting the 30 s queries in Table 3. With the original proportions within groups, at zero interruption weight the gap is +1.68 points, at the observed share −9.55 and with interruptions alone −44.40. We calculate each difference before rounding. Positive values favour triplets. The original interval applies only to the original comparison.

<!-- src: weights, 1381 -->

One condition accounts for more than the entire lead outside interruptions. On 138 queries with a speed change, triplets alone found 54 and pairs alone found none. Drop those queries as well as interruptions and **pairs lead by 26 on 1,526**. Restore the interruptions alone and their observed share becomes 536 of 2,062. Pairs now lead at every weight. The separate condition with speed changing throughout stays in both calculations.

This retrospective calculation keeps both thresholds fixed. It excludes the two comparisons that failed the other-error tolerances. The 307 recordings recur unevenly across conditions. Changing the weights also changes which recordings count most. The crossing estimates neither how often a record jumps nor which engine meets an error budget on another collection. That would need error counts and hours by condition across all lengths, including absent targets, and fresh calibration for a changed development mix.

<!-- src: weights, 1381 -->
<!-- derived: 2200-138 = 2062 -->

## What did the listener hear?

For each engine and query we took the strongest candidate classed as wrong, even below the acceptance threshold. Across both engines we kept each unresolved file pair once, at its greatest strength relative to the engine’s usual threshold. We included development queries and queries excluded from the test. Of 4,284 pairs, 3,950 fell below a quarter of the threshold and had no chance of selection.

We divided the remaining 334 pairs into four bands by strength and sampled 13 per band. Four draws couldn’t be aligned for listening. The other 48 and ten deliberately chosen pairs made up the 58 questions. When estimating shares among eligible pairs we weighted each band by its size, kept missing and uncertain answers separate and excluded the deliberate choices. These estimates don’t describe all matches or errors per hour.

For the comparison below we linked the listener’s judgements directly to the strongest wrong file on each test query where it passed the stated rule. A pair could recur across queries. The [listening audit](/research/shared-passages/#what-listening-changed) <span class="draft-mark">Draft</span> explains how a different recording could still earn title credit.

At the engines’ **usual settings**, pairs had one test query with an “other” error and triplets had two. Each affected query had just one file in that class. Both engines named the same file that earned title credit on later listening. Applying that credit alone would leave zero such queries for pairs and one for triplets. The remaining file shared audio with the source. Lack of a name link didn’t establish a chance match.

<!-- src: 0801, 0804, 0805, 1162, listening -->

At the **primary joint ceilings** in Table 3, pairs had 28 “other” query-file pairs on 25 queries and triplets had 82 on 48. A second file can keep a query in the count after the strongest file earns credit. Even for that one title credit the decrease could be zero or one query per engine.

The strongest rows omit the remaining candidates, correct-answer flags and audible partners. New judgements could also change which recordings belong to the same family and therefore which side of the comparison they enter. We can’t reconstruct the curves, recalibrate thresholds or rank the engines from these rows. Table 3 and its intervals retain the original labels. A fresh comparison needs independent families, agreed error definitions and a mix of conditions fixed before search.

<!-- src: 0801, 0802, 1162, listening -->

## What can be checked?

The comparison of single counts used `equal_cost.py` (plan `0740`, results `0741–0743`). The separate ceilings used `risk_curves.py` (`0800–0805`). Our local evidence check covered selected error counts and budget results. It did not repeat retrieval, verify the labels or reconstruct the first recall table. The private evidence is withheld.

With the repository, run `python3 -B docs/publication/paper/check_engines.py` from its root. For Tables 1 and 2 you can check the subtraction and the samples against the published totals. For Table 3 the saved aggregate also lets you recover the error counts, check the tolerances and calculate the recall gaps from queries answered by just one engine. The sampled development curves leave gaps between thresholds, so they can’t always establish that we chose the lowest one. You can compare the printed intervals with the saved endpoints. Repeating the draws would need the underlying records.

The [threshold transfer instructions](/material/unmixdb-window-test/#threshold-transfer-on-unmixdbs-own-mixes) describe rescoring the original UnmixDB reports (`0705`, `0853`). That requires separate reports, chains, labels and silence information. Both [short-play recipes](/material/unmixdb-window-test/) produce different queries and cannot reproduce Table 2. They test a change to the pair engine’s confidence decision. Neither compares that recount with triplets. The longer blends reuse the same development recordings and add no independent evidence for an engine ranking.

<!-- src: 0740, 0801, 0841, 0931, 0932, 0853, 1080, 1101 -->

## References

- A. L.-C. Wang (2003). [An Industrial-Strength Audio Search Algorithm](https://swh.princeton.edu/~cuff/ele201/files/Wang03-shazam.pdf). ISMIR, §§2.2–2.3.
- J. Six and M. Leman (2014). [Panako – A Scalable Acoustic Fingerprinting System Handling Time-Scale and Pitch Modification](https://archives.ismir.net/ismir2014/paper/000122.pdf). ISMIR, §§2.2–2.6, pp. 261–262.
- J. Six (2021). [Panako 2.0 – Updates for an Acoustic Fingerprinting System](https://archives.ismir.net/ismir2021/latebreaking/000039.pdf). ISMIR Late-Breaking/Demo, §2.
