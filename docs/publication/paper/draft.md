<!-- Fourth draft. Source comments map each group to experiment records,
ADRs, literature notes or the design note for check_numbers.py. See claims.md
and check.md for the claim map and the source audit. -->

# Can a five-second shift recover a missed track?

On [702 short plays you can generate from public recordings](/material/unmixdb-window-test/), Gunfinger missed 239. How many could it find by counting the matches it already had?

The answer depends on who chooses the windows. Given the right placement for each play, **165 of the 239** could pass. In a mix we don’t know that placement. We tried a fixed five-second shift instead. Searching the audio again recovered 96 misses. Counting again on the original alignments recovered **94 of those 96**, plus six others.

<!-- src: 0850, 0851 (per-play diagnostic and fixed second search), 1011 (retrospective intersection), 1031 -->

The distinction matters when a remix shares a passage with the record on the decks. We could find more short plays by relaxing the rule. Even when two rules named related versions equally often in calibration, they made different mistakes on the shared passages we tried. The short plays were generated. We don’t yet know how often a DJ’s own cuts would change the tracklist.

<!-- src: 0790, 0794, 1042, scoring -->

## Why a boundary matters

Suppose a track plays from second 2 to second 17 of a mix. With boundaries at 0, 10 and 20 s, the music falls in two windows. Put the internal boundaries at 5 and 15 s and it reaches three. An identifier that requires evidence in three windows can therefore change its decision without finding a single additional hit.

<!-- src: 0790 (grid geometry) -->
<!-- derived: 2+15 = 17 -->

Gunfinger searches a listener’s collection for the records in a DJ mix. The listener may take the tracklist as it stands, so a confident wrong name is costly. A DJ can change speed with or without changing pitch, blend two records or play an edit that shares a passage with another version.

In three private development mixes the default rule received credit at all 40 referenced positions. This exploratory score allows alternative files credited by the compared scans and extends each position by 60 s on either side. It gives little information about brief appearances. On generated plays of 15 to 25 s the same rule found 636 of 900.

<!-- src: 0713, 0712 -->

We use generated plays to establish the target’s identity, start and duration independently of the search. First we ask how often moving a boundary alone can recover a miss. Then we ask what a single count of related versions might overlook when we compare rules that require different amounts of support over time.

## What the search keeps

### From peaks to a fitted line

We analyse audio sampled at 8 kHz with a short-time Fourier transform (STFT), a Hann window of 1024 samples and a hop of 128 samples. Peaks are local maxima of log power in time and frequency. Each peak pairs with up to two following peaks within 63 frames and 63 frequency bins. A 21-bit hash encodes the anchor frequency, frequency difference and time difference. A *hit* pairs a query hash with an identical hash in a reference file.

We search 41 speed ratios from 0.92 to 1.08 in steps of 0.4%, dividing the STFT window and hop by the assumed speed. This models pitch and tempo changing together. Another 41 settings model key-locked playback, where tempo changes and pitch stays fixed. The default searches all 82 settings.

We divide query time into windows with boundaries at multiples of 10 s. We call this arrangement the *grid*. The first pass skips the most frequent hashes, which have the longest lists of reference occurrences. Each hit predicts an offset for a given file and speed. We express both times in nominal frames, then subtract the query time multiplied by the speed ratio from the reference time. Within a 10 s window, hits whose offsets agree within 2 frames form a line.

We link compatible lines across windows and fit the speed to the resulting chain. A second pass analyses each candidate at that speed using all posting lists. We can now measure how far each hit lies from the fitted line. Within each window we sort those deviations and take the largest group spanning at most two reference frames, breaking ties in favour of the first group in sorted order. We call this the winning band. Only a band with at least three hits counts. The default **three-window rule** requires 240 counted hits in at least 3 counted windows.

<!-- src: adr-0029, adr-0001 (8 kHz, Hann 1024, hop 128; fan-out 2; 63 frames, 63 bins; 21 bits; 41 rungs 0.92 to 1.08, 0.4%; lines within 2 frames), adr-0008 (second pass; 240 in 3 windows), 0790 (counted hits: densest run within 2 frames, a window counting at 3), design (82 rungs) -->

In a registered ablation on 120 new recordings, searching only at the original speed found no plays at -3% or farther from the original speed in the tested conditions. Removing the key-locked settings lost 341 of 358 previously detected key-locked plays. Under the same ceiling on related versions, the second pass added 2.7 percentage points [2.0, 3.5] across 1,680 plays, mostly during changes in speed within a play or during blends.

<!-- src: 0891, 0892 (single rung: none at -3% or beyond), 0893 (341 of 358; 2.7 points [2.0, 3.5]; 120 recordings) -->

### What moves when we shift the grid

A full **second search** moves the boundaries by 5 s, forms new lines and fits candidates again. Either search can qualify a file on its own grid. The **shifted decision** is a recount. We keep the first search’s candidates, alignments and raw hit lists, then select the winning band afresh in each window on the shifted grid. A group can lose hits to a denser group across the old boundary. The [interactive example](/how-it-works/#windows) shows the entries that change. Either grid must meet the whole rule on its own.

For replay, a hit records the time of its first peak and its deviation from the fit. We saved lists with at least 40 entries within ±25 reference frames and used only entries within ±24 for counting. At 62.5 frames per second, a hit at query frame `q` goes into window `floor((q + shift) / 625)`, with shift zero or 312.5 frames. A hit on an edge goes to the window on its right. Both end fragments count, including the first 5 s on the shifted grid. Two entries with identical coordinates still count separately.

<!-- src: fixed-hits (writer floor, reach, placement and tie rule), rescues, adr-0027, adr-0028 -->

Only the **overlapping-window rule**, also called pooling, combines support from both grids. A hit can support two windows but contributes only once to the total. In the table, H denotes the minimum number of hits. The window counts are also minima.

| Rule | Accepts a file when | Searches |
|---|---|--:|
| three-window | H counted hits in 3 windows of one grid | 1 |
| second search | either search passes the three-window rule on its own grid | 2 |
| shifted decision | the three-window rule passes on the first search's hits with window boundaries at 0, 10, 20 s or at 5, 15, 25 s (the first, partial window included) | 1 |
| two-window | H counted hits in 2 windows | 1 |
| overlapping-window | with windows every 5 s, 3 counted windows holding H distinct hits | 1 |
| span | H counted hits whose first and last lie 15 s or more apart | 1 |
| supported-seconds | H counted hits in at least 15 distinct whole seconds measured from the first hit | 1 |
| gridless | the densest 2-frame band of offsets over all hits contains H hits within some 20 s | 1 |

<!-- src: adr-0027, adr-0028, 0790 (rule table; 5 s; 15 s; 2 frames; 20 s) -->

## A test on public recordings

We took the 117 source excerpts used in the available mixes of UnmixDB sets 044, 222 and 281. We put a play of each between passages of one of 24 other excerpts, which stayed out of the index. The sources can themselves contain a splice between the beginning and end of a record [Schwarz and Fourer 2018, §2.1]. The reference contains the same splice.

Each target supplied six plays at −3% speed, crossing 15, 20 and 25 s with hard cuts or 3 s linear crossfades inside both ends of the play. All six shared the same source position, surroundings and random *phase* (start time modulo 10 s). Phase below 5 s put the start between seconds 10 and 15, otherwise between 5 and 10. Comparing different phases therefore also compares different targets and amounts of lead-in. Recounting holds the query fixed.

<!-- src: 0850, 0851, 0852, reproduction -->

### Which plays count?

We registered the test before searching. A play counts once if a confident event for the exact target overlaps the labelled interval for any positive time. For each grid the replay scorer took the span from the first to the last hit counted on that grid. It merged touching or overlapping spans per file. For two searches we combined passing detections before any product merge.

The CLI keeps the original span even when the shifted count raises confidence. Here we score the replayed events. A second score matched events one to one and required their intersection to cover at least 30% of the union with the label. Both scores gave the same play counts with no false events.

A found play can still be only partly covered. Of 14,040 labelled seconds, the default covered 9,349 and the two searches covered 10,872. Their events extended 73 and 78 seconds outside the labels respectively. No rule named another file, or any file on the 702 controls where we left the target’s fold out of the index. The strongest other file reached 27 hits in three windows on the original grid and 32 across the two searches. This small index offers few opportunities for version errors.

<!-- src: 0850, 0851, 0852, reproduction, fixed-hits, adr-0028 -->

### Choosing a placement for each miss

The default found 463 of 702 plays. Among its 239 misses, 166 already had enough hits in too few windows. A count at one placement cannot tell us whether any other placement works.

For each miss we kept only first-search hits timed inside the label, including its endpoints. We moved the grid through one period, splitting it wherever a boundary crosses a hit. Between crossings the decision stays constant. **165 misses passed somewhere** (69%, 95% interval 58.9% to 79.6%). The lower limit cleared the registered majority criterion. A later check using full lists found the same 165, including all 96 rescues by the second search. Of the 74 that never passed, four lacked a retained target and four lacked measured hits. Another 62 had fewer than 240 usable in-label entries on every fit. Four reached that raw minimum but never passed.

<!-- src: 0850, 0851, 0852 (166 at observed placement), 1031, fixed-hits (74 and interval) -->

### One shift for every query

Searching again at a fixed 5 s shift raised recall from 463 to 559 of 702, a registered gain of +13.68 percentage points [+11.11, +16.24]. At 25 s the gain was just +1.28 points [0.00, +2.99]. The shifted decision found 563. We later paired the outcomes by query and target to see which plays accounted for the difference.

**Table 1.** The four rows partition the default misses. One target can occur in several rows.

| Recovered by | Plays out of 239 | Distinct targets |
|---|--:|--:|
| Both methods | 94 | 63 |
| Second search only | 2 | 2 |
| Recount only | 6 | 4 |
| Neither | 137 | 78 |

Both methods kept all default successes. The second search rescued 96 plays on 63 targets. The recount recovered 94 of those plays (97.9%) and every rescue on 61 of the 63 targets. The six recount-only plays fall outside that denominator. Of the eight disagreements, six fades turned on a third window and two cuts on the hit threshold. Both second-search-only cases were 15 s fades. These comparisons cannot separate the effects of fitting a different line and collecting different hits.

<!-- src: 0851, 1010, 1011, rescues, 1031 -->

### Did the same hits count?

In a second retrospective analysis, each of the 96 rescues had one measured first-search alignment for the target. We required that same fit to fail at zero and pass at 5 s through each successive test. Both the candidate span and its merged event had to qualify. The two overlap scores agreed at every step.

1. With the full hit list, **94 of 96** passed. All 94 already had at least 240 counted hits in too few windows.
2. Keeping only hits timed inside the label and choosing the bands again, **94 of 96** still passed. This checks whether those hits suffice. The product has no label.
3. We took just the in-label entries counted on the original grid and regrouped them alone. Requiring every one to survive gave **48 of 96** (50%, interval 39.6% to 60.2%). A majority under this strict condition remains unresolved.

The unrestricted recount selected exactly that frozen in-label set in only 33 cases. In the other 15 strict successes it included additional entries. In a later diagnostic, the remaining 46 lost between one and twelve entries each when the original groups met in a new window. In every case the surviving groups still met both numerical minima. Failing strict retention does not show that replacements were necessary.

<!-- src: 1030, 1031, fixed-hits (33 exact sets, 15 with extras, 46 subsequent diagnostics) -->

**Uncertainty.** For the window comparisons we report central 95% bootstrap intervals from 10,000 draws of whole targets with replacement. Each draw keeps the six renders together and divides summed counts. The registered recall differences use all 117 targets. The placement share and first paired rescue analysis use the 97 with a miss. The later retention analysis uses all 117. The interval for 94/96 happened to be 94.7% to 100% in both analyses, with no empty draws. Omitting each possible surrounding excerpt in turn gave 97.7% to 98.9% for the in-label recount. These intervals treat targets as independent despite repeated surroundings and condition on the chosen speed and renders.

<!-- src: 0850, 0851, 1010, 1011, 1030, 1031, fixed-hits -->

### Four plays that reached outside the label

Among 15 s cuts, the default found 2 of 54 starting in the first half of a window and 51 of 63 starting in the second. How could the first two cuts and two early fades qualify when their labels touched just two windows? In each case a whole third window outside the label contributed hits. Two plays used hits before second 10 and two at or after second 30. Clipping removed that window in all four. An anchor time cannot tell us what was audible, or even place the whole peak pair inside the play.

<!-- src: 0852, 1031, fixed-hits -->

## A larger private collection

**Private queries.** The collection contains about 40,600 drum and bass files (40,666 indexed records). We group copies of a recording into a cluster. A recording is *new* if its cluster has not appeared in the query ledger. This excludes earlier use as a query, but a file may have appeared among earlier search results. A *present* recording is indexed. For an *absent* recording we remove its whole cluster.

<!-- src: 0800, 0873, 0790, 0941 -->

The main panel has 400 new present and 200 new absent recordings. Each supplies a 30 s control and plays of 11.0, 15, 20, 22.1, 25, 30 and 44.1 s, each with a hard cut or a 3 s crossfade at each end. The track plays at -3% between passages of an unindexed recording, starting 5 s plus a uniform offset between 0 and 10 s into the query. These 15 conditions give 9,000 queries. We examine misses on all 5,600 present plays and compare rules primarily on the 4,000 lasting at most 25 s.

<!-- src: 0790, 0794 -->

**Replay.** On the original grid of each search, replay reproduced hit counts, window counts and spans for all 20,910 measured candidates across this panel and previously used absent queries. The main panel alone accounts for 18,485. We cannot recover alignments suppressed before export.

<!-- src: 0790, 0793, 0794, 0795, scoring -->

**Scoring.** Recall is the fraction of target plays found confidently. A play counts once even if both grids pass. An exact match names the recording or its cluster. Private scoring also credits files judged to carry the same title and reports these credits separately. A known audible partner counts as neither the target nor a mistake. We keep the cluster, title and listening labels frozen throughout.

Among the remaining files we distinguish relations verified by ear from unresolved matches. For margins on absent recordings, we divide unresolved matches according to whether the file and query share an artist or title key. Files without a name link may still share audio. The engine comparison also recognises measured shared passages. That broader classification gives the same margins on these panels because no candidate in the additional class contributed.

<!-- src: 0711, 0794, 0920, 0931, 0801 (classes), 0790 (frozen snapshot) -->

### How placement affects recall

Of 1,582 misses on the 5,600 private plays, 1,225 reached 240 hits in fewer than three windows, 246 fell short of 240 and 111 lacked a correct candidate. Averaging over a uniform grid start on the first search’s hits gives expected counts of 4,016.5 with one grid and 4,490.4 with either of two grids 5 s apart. Averaging over just the ten integer starts gave 4,011.2 and 4,486.0.

<!-- src: 0794, scoring -->

![Figure 1](figures/figure-1-phase.svg)

**Figure 1.** Read across each panel to see how the fraction found changes as a play starts later in a 10 s window. Each point pools cuts and fades in a one-second bin. For each duration (15 or 20 s), 400 new private recordings contribute about 80 plays per bin, and UnmixDB contributes 14 to 34. Each public recording has the same phase in both joins. The second search and shifted decision nearly coincide. Table 2 separates cuts from fades at 15 s. Expand the figure’s table for the counts in each bin.

<!-- src: 0794 (400 recordings; thresholds 240 and 200), 0851, 0852 (14-34 plays per whole second). Fresh: 800 plays per length over ten whole seconds (64 to 98 in each, figures/draw.py). -->
<!-- derived: 400*2/10 = 80 -->

**Table 2.** Public plays found by phase. Each row gives the number tested in parentheses.

| Plays | three-window, 240 | second search, 240 | overlapping-window, 200 |
|---|--:|--:|--:|
| 15 s cut, phase under 5 s (54) | 2 | 39 | 47 |
| 15 s cut, phase 5 s or more (63) | 51 | 51 | 59 |
| 15 s faded, phase under 5 s (54) | 2 | 18 | 44 |
| 15 s faded, phase 5 s or more (63) | 18 | 18 | 53 |
| 20 s, phase within 2 s of the grid (98) | 53 | 90 | 91 |
| 20 s, phase 2-8 s (136) | 117 | 120 | 125 |

<!-- src: 0852 -->


### What a recount recovers

**Lowering the hit threshold.** Could a lower threshold recover as many plays as a second search? In an earlier registered test on 150 new private recordings we added 5 s of silence before the query and combined the results of both searches. The total rose from 636 to 777 of 900 plays lasting 15 to 25 s, with none lost.

We then registered a comparison on the saved results. At H = 187 the three-window rule named a related version on 107 calibration queries, close to the 109 for the two searches. It found 637 plays. Only the two searches found 141 plays and only the lower threshold found one, a difference of +15.6 points [+13.3, +17.8].

Adding silence also moves the analysis frames relative to the music. The later second search changes window boundaries without moving those frames, though it can still change which alignments survive. This is the comparison in Table 3, which gives 776 plays and 108 related queries on the same material. On UnmixDB the later second search gained 96 plays and lost none (559 against 463 of 702, +13.68 points [+11.11, +16.24], registered).

<!-- src: adr-0027, 0791, 0792, 0712 (636 to 777; 0 lost; 150 recordings), 0761 (637; 107 against 109; +15.6 [+13.3, +17.8]), 0851 (+13.68 [+11.11, +16.24]; 559, 463, 702) -->

**Holding alignments fixed.** On 5,600 plays the second search recovered 476 misses on 262 recordings. The recount recovered 469 of those plays on 259 recordings. Seven passed only with the second search. The registered share was 0.985 [0.974, 0.996], above the majority criterion. All 400 targets had a miss and entered the resampling. On this panel a credited file can match anywhere in the query. The public test also requires overlap with the labelled play.

We later required the exact recording cluster, removing the additional same-title credit. No play changed credit under any audited rule on either the full panel or the shorter plays. All 469 shared rescues had a credited file in common. A correct answer can still come with a wrong one.

<!-- src: 0790, 0794, 1040, 1041, 1042, scoring -->

The shifted decision also recovered 10 plays that the second search missed. In a later analysis of the 4,000 plays lasting 11 to 25 s, it found 2,897 against 2,894. On a 56-minute mix, shifting the decision added no time distinguishable from run-to-run variation. For the second search we shared the first-pass STFT and hash lookups between grids, then fitted candidates separately. Even with that sharing, the second search took 1.66 to 1.76 times the default time including decoding. These timings on a shared machine are indicative.

<!-- src: adr-0027, 0794 (476; 469; 7; 0.985 [0.974, 0.996]; 400 recordings, 262 with a rescue), 0908 (2,897 against 2,894; 4,000), 0909 (1.66-1.76), 0907 (within the spread), 0812 (56-minute mix), 0790 (suppressed candidates not saved) -->

## What matching one error count leaves out

### Choosing the thresholds

A separate calibration panel has 419 queries from 22 recordings in 9 families. We leave the played recording out of a 262-track index and count queries on which a rule names at least one file designated as a related version by the panel design. Two families supply 199 queries. This count ignores additional files on the same query and errors outside the designated role.

For each alternative we took the lowest H from 60 through 400 that kept the count at or below the second search's 108. A threshold had to exist for the full panel and for every subset formed by leaving out one family. We also excluded any alternative that named a documented relation or an unresolved file on the development queries with the target absent.

On 900 previously used plays the overlapping rule at 200 and the two-window rule at 187 tied at 897. The overlapping rule won the prespecified tie-break on the development data because its margin over the strongest potential error was 85 hits against 72. The gridless rule found 899 but named an unresolved file on absent material and was ineligible. We fixed the choice before searching the main panel.

<!-- src: 0792 (419, 22, 9, 262; roles from the panels' design; 199 of 419 in 0761), 0790 (matching) -->

We recomputed the ceiling after each family deletion. Across the full and reduced panels the lowest qualifying thresholds ranged from 187 to 216 for pooling and 185 to 214 for two windows. On the full panel, other files outside the designated roles passed on 61 queries for the second search, 63 for pooling at 200 and 62 for two windows at 187.

<!-- src: 0790, 0792, scoring -->

### Pooling or just asking for two windows?

Both pooling at 200 hits and two windows at 187 matched the second search’s 108 related queries out of 419. On the 4,000 new plays through 25 s, pooling found 3,772 and two windows found 3,792. The second search at 240 found 2,894.

Only **second search minus pooling** was the registered primary contrast. Pooling alone found 879 plays across 397 recordings and the second search alone found one. The difference was **−21.95 percentage points [−22.68, −21.18]**. We paired plays and resampled all 400 targets, keeping the chosen thresholds fixed. The difference exceeded the required three points in magnitude and the interval excluded zero. Transferring those settings to the public plays gave 559 against 647 (−12.54 points [−14.39, −10.54]). Two windows at 187 found 650 there.

<!-- src: 0790, 0794, 0850, 0851, 1042, scoring -->

**At the same 240 hits**, two windows found 3,643 plays and pooling found 3,647. Lowering the pooled threshold added another 125. The primary comparison changes both the window rule and the hit threshold. The simpler rule came close at a common threshold, with no test of equivalence.

**Duration matters.** Of the net 878 extra plays for pooling at 200, 558 came at 11 s and 316 at 15 s. Together those durations account for 874 of 878. In a retrospective check, omitting 11 s left −10.00 points [−10.72, −9.28] on 3,200 plays. Omitting both left −0.17 [−0.33, −0.04] on 2,400. Each duration contributed 800 plays. We have no corresponding weights for live sets.

<!-- src: 0794, 0795, scoring, 1042 -->

### How close was a wrong file?

**Distance from the threshold.** In a later analysis of the 200 absent recordings, we subtracted the strongest unresolved hit count without a name link from each rule's threshold. The same candidate had 197 hits under the second search and 204 distinct hits under the overlapping rule. That gives margins of +43 and -4 hits. At its matched threshold of 198, the shifted decision cleared the candidate by just 1 hit (Figure 2). In other words, the first count fell 43 hits short and the pooled count cleared its threshold by four. A margin describes one extreme observation, not an error rate.

**New absent recordings.** We registered a separate test on intact 30 s excerpts from 3,000 new recordings left out of the index. The default named other files on 6 recordings. We counted recordings on which a rule added a file, even if the default already named another file there. Overlapping at 200 added files on 3 recordings, the second search on 2 and shifted at 240 on none. The respective one-sided 95% Clopper-Pearson upper bounds were 0.26%, 0.21% and 0.10% of recordings. Two recordings had additions only from overlapping and one only from the second search. These three discordant cases give little information about the difference in rates.

Of the three additions under overlapping, two look like versions by name. One lacked a name link and passed by 9 hits. Raising the threshold to 242 with the default as fallback, a setting chosen on previously used recordings, still added one file labelled as a remaster.

<!-- src: 0792, 0794 (200; 197; 204; +43; +1; -4 to -10; -57), 0921 (3,000; 3 against 2; 2 and 1 discordant; 0; bounds 0.26%, 0.21%, 0.10%; d1 2, d2 1, margin -9; 242: 1, a 2021 remaster), 0923 (a direction, not a size), 0903 (242 chosen on session 135's recordings) -->

![Figure 2](figures/figure-2-risk.svg)

**Figure 2.** Plays of 11 to 25 s found on the main panel versus the margin in hits on its 200 absent recordings. Circles mark 240 hits. Squares mark thresholds chosen under the ceiling of 108 related queries out of 419 (attained counts of 107 or 108 in Table 3). At zero or below, the rule names the strongest unresolved candidate without a name link. A positive margin says nothing about other error classes or how often a rule errs.

<!-- src: 0794 (200 absent; margins; 4,000 plays), 0795 (105-108 related, matched), 0931 (strongest files recomputed from the bundle). Points: figures/figure-2-points.json. -->

**Table 3.** The Related column counts how many of 419 queries produced a name for a designated version. The next columns count plays found on the development panel (seen, 900 plays from 150 recordings), the main panel (fresh, 4,000 plays of 11 to 25 s from 400 recordings) and UnmixDB (public, 702 plays from 117 recordings). Margins are in hits on 200 fresh absent recordings and on a separate set of 3,000 previously used recordings. The latter excludes two cases explained by file names. A dash means no value was reported.

| Rule, threshold | Related | Seen | Fresh | Public | Margin, fresh | Margin, 3,000 |
|---|--:|--:|--:|--:|--:|--:|
| three-window, 240 | 105 | 636 | 2,418 | 463 | +43 | +24 |
| three-window, 187 | 107 | 637 | 2,422 | 474 | -10 | - |
| second search, 240 | 108 | 776 | 2,894 | 559 | +43 | +12 |
| shifted decision, 240 | 106 | 778 | 2,897 | 563 | +43 | +20 |
| shifted decision, 198 | 108 | 779 | 2,904 | 575 | +1 | -22 |
| two-window, 240 | 106 | 891 | 3,643 | - | +43 | +24 |
| two-window, 187 | 108 | 897 | 3,792 | 650 | -10 | -29 |
| overlapping-window, 240 | 106 | 892 | 3,647 | - | +36 | -1 |
| overlapping-window, 200 | 108 | 897 | 3,772 | 647 | -4 | -41 |
| span, 187 | 108 | 599 | 2,399 | 444 | -10 | -29 |
| supported-seconds, 187 | 108 | 753 | 2,798 | 551 | -10 | -29 |
| gridless, 114 | 108 | 899 | 3,877 | 672 | -57 | -91 |

<!-- src: 0793, 0795 (seen, fresh, margins), 0794 (fresh, three-window 187), 0761 (seen three-window 187: 637), 0851 (public), 0792 (related) -->
<!-- The seen panel's second search is 776 in the evidence replay (0791, 0795) and 777 in the harness of 0712 and 0761; the bundle regenerates 777 (0841). -->

### When two versions share a passage

We tested the same nine development families again on two panels of known shared audio. We clipped 10, 20 and 30 s cuts to the available passage, removing duplicate lengths, and prefixed 0 to 9 s of silence. The full index combined the 262-track collection with 109 files from the larger library. At each of the ten offsets we searched with the full index and with the played recording omitted. Where another copy existed, we also removed just the source file.

The first panel had six families, 46 cuts and 20 eligible for the third index, giving 1,120 results. The second had three families, 29 cuts and 18 eligible, giving 760. A result is one cut at one offset against one index. Each distinct wrong file counts once per result, even beside a correct answer. Repeated offsets can therefore charge the same file many times.

<!-- src: 0830, 0831, 0832, 1040, scoring -->

**Table 4.** Wrong result-file pairs across all results and correct results where the target was indexed. The last two columns concern the second panel. A fallback also accepts any default success.

| Rule, hits | Wrong / 1,120 | Correct / 660 | Wrong / 760 | Correct / 470 |
|---|--:|--:|--:|--:|
| Default, 240 | 169 | 388 | 0 | 286 |
| Second search, 240 | 179 | 415 | 0 | 306 |
| Shifted decision, 240 | 175 | 414 | 0 | 306 |
| Two windows, 240 | 204 | 573 | 0 | 389 |
| Pooling, 242 with fallback | 204 | 573 | 0 | 389 |
| Pooling, 240 | 204 | 573 | 0 | 390 |
| Pooling, 200 | 258 | 583 | 0 | 390 |
| Two windows, 187 | 281 | 586 | 0 | 392 |

<!-- src: 0832 (historical second search), 0904, 0905, 1040, 1041, 1042, scoring -->

The original tests specified three checks on these previously used passages. No cut in a given index could become wrong for the first time across all offsets. No new unrelated file could appear on a passage or new partner on a result. Added wrong pairs could total at most 2% of results. The second search and shifted decision passed. Two windows at 240 and pooling at 242 with fallback each added 35 wrong pairs and made two 10 s cuts newly wrong in two indexes each. Both failed the first and third checks.

We later replayed the **actual calibration settings**. Pooling at 200 retained all 204 wrong pairs and added 54. Two windows at 187 retained all 204 and added 77. Both failed the same checks. Their errors involved three families. All additions over the default were related versions. The second panel had no wrong pairs. Adding default fallback at either pooled threshold of 200 or 242 changed no accepted file on these panels. At 242 that agreement need not hold elsewhere.

<!-- src: 0831, 0832, 0904, 0905, 1041, 1042, scoring -->

**What we could verify.** After seeing the counts we amended the check for version membership. The first panel lacked a separate family list, so we verified membership from the recorded directions of the development comparisons. Only the role breakdown and dependent checks changed. We reproduced the earlier totals and compared individual result-file pairs among replayed rules. We could not check the original scorer’s individual keys, inspect the actual indexes or replay the separate second search’s additions. Its row is historical. These counts describe repeated material, not independent families or grouped tracklist entries.

<!-- src: 1040, 1041, 1042, scoring -->

**Random passages.** We then drew passages from 1,400 new recordings with an indexed relative sharing both artist and title keys. Distinct version words in file names supplied the version labels. Each passage yielded plays of 10, 15 and 20 s. With the target indexed, naming a relative alone was a substitution. Naming it alongside the target was counted separately. No rule added a substitution over the default in 4,200 plays. With the target absent, rules added 0 to 3 plays naming a version (Table 5). Across the panel a registered rule named a version on only 6 recordings. Each comparison required additions by either rule on at least 5 recordings in that condition. None reached that floor. The random draw left the shared-passage question unresolved.

<!-- src: 0940 (1,400 recordings; 10-20 s; floor of 5 recordings), 0941 (6 recordings; 0 of 4,200; 0-3 plays), 0942 (not tested) -->

**Table 5.** Compare rules within a row. The first row counts calibration queries, the second gives margins in hits, the third counts recordings with added files, the fourth counts wrong result-file pairs and the last counts plays with added versions. Parentheses give hit thresholds. The registered comparisons on new absent recordings and random passages used two windows at 240 hits. A separate, unregistered comparison at 187 on random passages used only the condition with the target indexed.

| Material | Support | second search | shifted decision | overlapping-window | two-window |
|---|---|--:|--:|--:|--:|
| shared-material panel, 419 queries | previously used for calibration | 108 (240) | 108 (198) | 108 (200) | 108 (187) |
| 200 new recordings left out of the index | registered panel, analysed after | +43 (240) | +1 (198) | -4 (200) | -10 (187) |
| 3,000 new recordings left out of the index | registered | 2 (240) | 0 (240) | 3 (200) | 0 (240) |
| shared passages, 1,120 results (default 169) | retrospective at matched thresholds | 179 (240) | 175 (240) | 258 (200) | 281 (187) |
| random passages, 1,400 new recordings left out with a relative indexed (4,200 plays) | registered but below the minimum count | 0 (240) | 1 (240) | 3 (200) | 1 (240) |

<!-- src: 0795 (108 at 240, 198, 200 and 187), 0794 (+43, +1, -4, -10), 0921 (2, 0, 3, 0; thresholds 240, 200), 0832, 0905, scoring (1,120, 169, 179, 175, 258, 281) -->
<!-- src: 0941 (absent arm, plays newly over the three-window rule: 0, 1, 3, 1; 4,200 plays; 1,400 recordings) -->

A separate registered ablation on 120 new recordings removed the window condition entirely. Both rules named a related version on 105 queries. Hits alone at 241 found 118 of 120 plays of 15 s against the default's 49. Neither named a file on 80 absent recordings (an approximate upper bound of 3.75% per recording). On 28 previously used recordings with an indexed relative, hits alone produced 16 unresolved recording-file pairs against the default's 14. The two additional files were relatives of the surrounding recording. The ablation detected no benefit from the window requirement on absent recordings. Its benefit on two 10 s cuts in the shared-passage test concerns a different error.

<!-- src: 0891 (118 of 120 against 49; 120 recordings), 0892 (80 absent; 3.75%; 105; two pairs of the surroundings), 0893 (shows no protection; 14 against 16; 28 seen relatives), 0905 -->

**Limits of calibration.** On the matching panel, relaxing the window count at 240 changes the related count from 105 to 106 for the two-window and overlapping rules. That panel tests each query at one placement. Trying ten offsets could explain why the shared-passage test exposed more errors, but the material also changed. For the matched overlapping and two-window rules, margins of 85 and 72 hits on 120 absent recordings became negative on 3,000 previously used recordings. The smaller panel used generated plays at -3% and the larger used intact excerpts at original speed. We cannot isolate the effect of panel size.

<!-- src: 0792 (105 to 106; inference), 0905 (ten offsets), 0793 (72-85 on 120; negative on 3,000) -->

**A higher two-window threshold.** In a later exploratory sweep, adding a two-window clause at 380 hits to the shifted decision raised recall from 2,897 to 3,124 of 4,000 plays. The strongest wrong file on the problematic cuts had 360 hits. The next sampled threshold was 380. A later check showed that the combined rule met the prespecified error criteria on both development panels even at 361 hits. Among 1,400 plays of 10 s, the combined rule found 252 against 1,134 for two windows at 240. The apparent protection was fitted to a particular passage and needs independent testing.

<!-- src: 0960, 0961, 0962 -->

## Secondary comparison of fingerprinting methods

Does the choice of error measure also affect a comparison between fingerprinting methods? We rescored existing reports for a second engine based on the triplet hashes of Six and Leman [2014] and Six [2021]. We registered the comparisons after using the material but before rescoring it.

The reference quota is 40 triplets per second. A match needs either 80 hits across at least three windows or 72 across at least three windows with at least 10 hits each. We adjust both thresholds by the same amount. All differences in this section are triplet recall minus pair-hash recall.

<!-- src: 0740, 0801, design -->

**Matching one count in either direction.** On 1,080 private 30 s excerpts from 120 clusters, the triplet engine found 739 against 621 at the engines' own thresholds (+10.9 points [+7.8, +14.1]). Lowering the pair-hash threshold to 131 matched the triplet engine's 181 related queries out of 419. The pair-hash engine then found 763. The difference was inconclusive (-2.2 points [-5.8, +1.5], intervals over clusters). On 8,540 absent queries the pair-hash engine now named 6 unresolved recording-file pairs against 3. Conversely, raising both triplet thresholds by 21 matched the default pair-hash count of 105. The triplet engine found 676 against 621 (+5.1 points [+1.9, +8.2]). Even at that count, lowering the pair-hash threshold to 220 found 645 and narrowed the lead to +2.9 points.

<!-- src: 0740, 0741, 0742 -->

We transferred the two matched comparisons to 3,542 audible whole plays in 1,212 original UnmixDB mixes. With the pair-hash threshold lowered to 131 the difference was -0.40 points [-2.65, +1.90]. With the pair-hash threshold at 240 and the triplet thresholds raised by 21 it was +8.58 points [+5.25, +12.17]. The intervals resample 117 recordings together with their repeated appearances. The data cannot establish equality of error rates.

<!-- src: 0741, 0853 -->

**Separate ceilings.** In another retrospective comparison we grouped clusters linked by title judgements, listening verdicts or measured passages into families. We separated development and test families and omitted queries whose audible partner crossed the split. We chose thresholds on development audio. For each error class separately, we counted queries with at least one such error per hour of query audio. The most lenient joint budget allowed 4 such queries for related versions and 0.5 for other errors. This analysis counted direct relations by ear, measured passages and name links as related, and unresolved files without those links as other. The selected pair-hash threshold was 75 hits. The triplet offset was -55 hits, applied to both thresholds. For each category, the registered comparison required both test rates to stay within 1.5 times the ceiling and the gap between them to stay within 0.5 times the ceiling.

Across 9,777 test queries (97.90 hours), the pair-hash and triplet engines respectively produced 3.51 and 2.17 queries per hour with at least one related error. The rates for queries with at least one other error were 0.255 and 0.490 per hour. Both comparisons met the tolerances. Counting all unresolved cases as other instead gives 3.64 and 2.58 queries per hour with at least one other error at those settings.

<!-- src: 0801, 0802 -->

On 2,200 test excerpts of 30 s from 307 recordings the difference was -9.5 points [-12.7, -5.8]. On 482 excerpts of 60 s from 60 recordings it was -0.2 [-2.8, +4.7], within the prespecified five-point band. The intervals repeat calibration in each of 1,000 resamples of families. In a secondary analysis the triplet engine led by +39.1 points [+28.3, +52.8] on one condition with changing playback speed. Excluding skips, cues and loops after seeing the results changed the pooled 30 s difference to +1.7 points. The ranking depends on the mix of conditions as well as the thresholds.

<!-- src: 0801, 0802, 0803 -->

## What we still need to measure

**Generated plays.** We fixed the speed change at -3% and used hard cuts or 3 s fades in the main experiment. Real blends can last longer, speed can drift and start times may cluster at particular phases. On two real public mixes (33 positions in 2 h 13 min), five configurations found the same 31 positions with no wrong name. With 40,666 private records added to the index, three configurations still named no private file. The pair-hash engine detected no span under 30 s. Detected spans can bridge gaps and miss quiet passages, so this tells us little about the number of short plays actually audible.

<!-- src: 0790, 0713, 0871 (31 of 33; 0 wrong; five systems), 0870 (2 h 13 min), 0873 (40,666; three configurations; 0 named), 0872 (no span under 30 s) -->

**Seen data.** The related-version count rests on 419 queries of 9 families, used repeatedly. Table 5 shows which comparisons used new recordings.

<!-- src: 0792 -->

**Labels.** The calibration panel assigns roles by design. File names can hide a second copy or suggest a connection that the audio would contradict. A blind sample of 58 listening questions was prepared for the engine comparison. Some listening decisions postdate the frozen labels. These results do not incorporate later decisions or establish the proportion of unresolved pairs that are unrelated by ear.

<!-- src: 0801, 0804 (58 questions) -->

**Generality.** We studied one window rule in depth and one private collection. The other half of UnmixDB and further real mixes remain reserved. Shared source tracks between UnmixDB and Mixotic mean that a split by mix alone can reuse recordings.

<!-- src: 0850, 0870, lit -->

## Where earlier work moves the windows

Wang [2003] hashes pairs of spectral peaks and looks for agreement in their time offsets. Six and Leman [2014] use triplets of constant-Q event points and ratios of time differences. Six [2021] changes the transform and matching procedure. Sonnleitner and Widmer [2014, 2016] normalise groups of four peaks and describe fixed-radius neighbour search and verification.

**Query and analysis windows.** Van Balen [2011, §4.1.2] searches overlapping chunks of a query. Fenet et al. [2011, §3.5] vote over 12 successive frames with a threshold of six. Their frames overlap by half. Brenner et al. [2019] describe 6 s DJ blocks with 3 s overlap. Araz et al. [2026, Table 4] move the query to align it with the retrieval grid. With 10 s database segments, Fish’s exact-track top-1 hit rate rises from 92.7% to 99.9%. They retrieve again.

<!-- src: prior-work, lit (Fenet, Brenner, Araz, Wang, Sonnleitner and Widmer) -->

**After retrieval.** Quirante Catalán [2009] uses half-overlapping steps to link partial matches. Wu and Satoh [2013] show how a bin boundary can split recurrences with the same lag and smooth neighbouring bins to preserve a peak. Here a split can help by filling a third window. Cortès et al. [2022] count common peaks per alignment in sliding windows and consolidate overlaps. Xu and Ou [2016] group matches along a diagonal by gaps before testing width and count. In a different retrieval task, Thomas et al. [2012] shift and merge precomputed lists of matches from dynamic time warping. Our question is narrower. How often does one fixed shift recover the same plays as a new search if we keep the first search’s fitted alignments and raw hits?

**What gets scored.** Ramona et al. [2012, Figure 3] distinguish individual false alarms from wrong identifiers grouped by region. Our calibration counts a query once however many relatives pass, while the shared-passage test charges each wrong file. Sonnleitner, Arzt and Widmer [2016, Table 2] report Mixotic accuracies of 0.637 for Audfprint, 0.360 for Panako 1.4 and 0.876 for Qfp, measured over referenced seconds. Sonnleitner [2017] describes high-scoring false positives on long remixes and, in a separate DJ analysis, filters out sequences shorter than 50 s. Raveform [Kim et al. 2026] reports 342 fully identified mixes and estimates mix-in and mix-out positions from alignment. Such estimates can guide listening but cannot independently establish which version was audible when.

<!-- src: prior-work, lit (Mixotic, thesis, Raveform) -->

## How to repeat the comparisons

Start with the [public recipe](/material/unmixdb-window-test/). A clean build at `f2cc8d38` with FFmpeg `9.0.3` reproduced the archive checks, all 843 audio digests and the design. Run `unmixdb_window_score.py` as shown there for the registered recall differences and the 165 placement successes. Both searches’ counts and spans replayed on all 1,390 measured detections. Only the original grid had an independent report comparison.

For the later paired analyses use a checkout containing both scripts, such as `1cd2acac`. From the same directory after scoring, with `tools` set by the recipe, run

```sh
python3 -IB "$tools/public_rescues.py" Q R > rescues.json
python3 -IB "$tools/fixed_hit_replay.py" . rescues.json > aggregate.json
```

The first command gives the partition in Table 1. The second checks the in-label and strict counts. Both need the original recipe outputs. Repeating the searches on the same recordings, seed and decoder build reproduced the paired totals. Sorting each evidence file by line removed order differences. This checks repeatability on the same data.

<!-- src: 0850, 0854, 1010, 1011, 1020, 1021, 1030, 1031, reproduction, fixed-hits -->

**Offline checks.** The [public kit](/material/#kit) provides instructions, a manifest and digests. The three data files are withheld. After local export, `python3 -I -S evidence_bundle.py check --public B` needs the separate checker and four bundle files. All 40 comparisons passed. A fresh key changes identifiers and digests, so check against your own manifest. These comparisons cover the original public scores. The paired and strict replays above are separate.

<!-- src: 0934, 1021, reproduction -->

**Private audit.** At `c1b166c0`, `python3 -B scripts/analysis/scoring_audit.py` checked exact credit, the signed comparison and the shared-passage replay against saved private reports. It requires the original evidence, maps and frozen labels. It checks the saved calibration summary without repeating threshold selection. Some original output digests are unavailable.

<!-- src: 1040, 1041, 1042, scoring -->

**Check selected private calculations.** The prepared bundle uses opaque identifiers and records counts, windows, speeds, spans and labels. It contains 15.5 million timed hits for 28,950 candidates and totals 237.2 MB. Its Python standard-library check passed 388 of 388 comparisons, including selected counts for the main panel, earlier second-search test, previously used absent queries, public plays and engine budgets. It cannot verify retrieval, discarded candidates or labels. It omits the continuous private grid integral, the exclusions based on file names, the 3,000 new absent recordings and the shared-passage and random-relative tests.

Resampling in opaque identifier order changes the private intervals slightly. The tolerance was 0.10 percentage points for differences and 0.005 for shares. The primary comparison recomputed as -21.95 [-22.70, -21.20]. Public intervals agreed at the reported precision.

**Why private release remains open.** We compared cut and faded renders of the same passage, excluding the first and last 3 s. Across lengths, the median fraction of hit times repeated within one frame was 97.6% to 99.1%, against 36% to 40% for another recording. A listener with a copy might be able to infer that a recording appears among the matches. We have not tested that inference. Withholding the timed hits prevents independent replay of the private window decisions. Recording names, paths and the identifier key are excluded.

<!-- src: 0930, 0931, 0933, 0854 (843 of 843; three runs; one build), 0934 (40 of 40; empty directory), 0870, 0874, 0930, 0931 (388 of 388; 0.10 points; -21.95 [-22.70, -21.20]), 0933 (28,950; 15.5 million; 237.2 MB; medians 0.976-0.991; 0.36-0.40; an inference, not tested) -->
<!-- derived: 0.976*100 = 97.6 -->
<!-- derived: 0.991*100 = 99.1 -->
<!-- derived: 0.36*100 = 36 -->
<!-- derived: 0.40*100 = 40 -->

## What this means for a tracklist

Gunfinger offers the recount through `identify --window-rule shifted`. The default still requires 240 hits in three windows on the original grid. The full second search, pooling and two-window rules remain research comparisons. A shifted match can also shorten a gap enough to skip a key-locked play if you opt into `--playback gaps`.

To measure the benefit in real mixes we need short plays timed independently of the search and versions known to share audio in families outside calibration. A record missed here may turn up later in the same mix. Count the correct and wrong names the listener actually gains over the whole set.

<!-- src: 0794, 0921, 0905, 0941, 1042, adr-0027, adr-0028, adr-0029 -->

## References

- A. L.-C. Wang (2003). [An Industrial-Strength Audio Search Algorithm](https://www.ee.columbia.edu/~dpwe/papers/Wang03-shazam.pdf). ISMIR, §§2.2-2.3.
- S. Fenet, G. Richard and Y. Grenier (2011). [A Scalable Audio Fingerprint Method with Robustness to Pitch-Shifting](https://perso.telecom-paristech.fr/grichard/Publications/ISMIR_2011_Fenet.pdf). ISMIR, §§3.5 and 4.2.
- J. Six and M. Leman (2014). [Panako – A Scalable Acoustic Fingerprinting System Handling Time-Scale and Pitch Modification](https://archives.ismir.net/ismir2014/paper/000122.pdf). ISMIR, §§2.2-2.5.
- J. Six (2021). [Panako 2.0 – Updates for an Acoustic Fingerprinting System](https://biblio.ugent.be/publication/8726851/file/8726856.pdf). ISMIR Late-Breaking/Demo, §2.
- R. Sonnleitner and G. Widmer (2014). [Quad-based Audio Fingerprinting Robust to Time and Frequency Scaling](https://www.cp.jku.at/research/papers/Sonnleitner_etal_DAFx_2014.pdf). DAFx, §§4.1-4.2.
- R. Sonnleitner and G. Widmer (2016). [Robust Quad-Based Audio Fingerprinting](https://doi.org/10.1109/TASLP.2015.2509248). IEEE/ACM Transactions on Audio, Speech, and Language Processing 24, 409-421. [Author manuscript](https://www.cp.jku.at/research/papers/preprint_TASLP2509248.pdf), §§IV-VI.
- R. Sonnleitner, A. Arzt and G. Widmer (2016). [Landmark-Based Audio Fingerprinting for DJ Mix Monitoring](https://www.jku.at/fileadmin/gruppen/173/Research/187_Paper.pdf). ISMIR, Table 2.
- R. Sonnleitner (2017). [Audio Identification via Fingerprinting. Achieving Robustness to Severe Signal Modifications](https://www.cp.jku.at/research/papers/Sonnleitner_Dissertation.pdf). Doctoral thesis, Johannes Kepler University Linz, p. 75 and §§8.1–8.3.
- D. Schwarz and D. Fourer (2018). [UnmixDB: A Dataset for DJ-Mix Information Retrieval](https://zenodo.org/records/1422385/files/schwarz-fourer-ismir2018late-breaking-unmixdb.pdf?download=1). ISMIR Late Breaking, §2 and Figure 1.
- V. Brenner, S. White, R. Wigley, M. Nenezic and J. J. Hung (2019). [Media Content Processing Techniques Using Fingerprinting and Heuristics](https://patents.google.com/patent/US20190272834A1/en). US 2019/0272834 A1, paragraphs [0039]–[0041].
- R. O. Araz, J. Serrà, Y. Mitsufuji, X. Serra and D. Bogdanov (2026). [Unified Music Identification for Tracks and Versions](https://arxiv.org/abs/2608.19919v1). arXiv:2608.19919v1, §5.1 and Table 4 (upper bound 2.5 s).
- T. Kim, J. Kim, H. Kim and J. Nam (2026). [Raveform: A Dataset of Metrical and Functional Structure Annotations for EDM Tracks in DJ Mixes](https://doi.org/10.5334/TISMIR.288). Transactions of the International Society for Music Information Retrieval 9(1), 131–143, §§4.1–4.2, Figures 6–7.
- C. Quirante Catalán (2009). [Quality Assessment and Enhancement of an Industrial-Strength Audio Fingerprinting System](https://mtg.upf.edu/static/media/Quirante-Cristian-Master-Thesis-2009.pdf). Master’s thesis, Universitat Pompeu Fabra, §§4.1–4.2, pp. 39–43.
- J. Van Balen (2011). [Automatic Recognition of Samples in Musical Audio](https://mtg.upf.edu/system/files/publications/Van-Balen-Jan-Master-thesis-2011.pdf). Master’s thesis, Universitat Pompeu Fabra, §4.1.2, pp. 48–49.
- X. Wu and S. Satoh (2013). [Ultrahigh-Speed TV Commercial Detection, Extraction, and Matching](https://doi.org/10.1109/TCSVT.2013.2248991). [Author manuscript](https://www.kecl.ntt.co.jp/people/wu.xiaomeng/pdf/TCSVT13.pdf), §III-E, pp. 7–8.
- H. Xu and Z. Ou (2016). [Scalable Discovery of Audio Fingerprint Motifs in Broadcast Streams With Determinantal Point Process Based Motif Clustering](https://doi.org/10.1109/TASLP.2016.2537203). [Author manuscript](https://oa.ee.tsinghua.edu.cn/~ouzhijian/pdf/AudioMotif_accept.pdf), §III-C, equation 5.
- G. Cortès et al. (2022). [BAF: An Audio Fingerprinting Dataset for Broadcast Monitoring](https://biblio.ugent.be/publication/8768557/file/01GJMB51H3G84X2P7WSPA7EF99.pdf). ISMIR, §§4.1–4.3, pp. 912–913.
- M. Ramona et al. (2012). [A Public Audio Identification Evaluation Framework for Broadcast Monitoring](https://doi.org/10.1080/08839514.2012.629840). Applied Artificial Intelligence, pp. 130–131, Figure 3.
- V. Thomas, S. Ewert and M. Clausen (2012). [Fast Intra-Collection Audio Matching](https://sebewert.github.io/publications_pdf/2012_ThomasEwertClausen_IntraCollectionRetrieval_MIRUM.pdf). §§3.2–3.3, Algorithm 2.
