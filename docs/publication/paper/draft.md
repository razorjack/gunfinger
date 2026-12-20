<!-- Third draft. Source comments map each group to experiment records,
ADRs, literature notes or the design note for check_numbers.py. See claims.md
and check.md for the claim map and the source audit. -->

# How window placement affects the identification of short plays in DJ mixes

## Abstract

A DJ can play enough of a track for a landmark identifier to find hundreds of matching hits and still leave the track unidentified. Gunfinger searches 82 speed settings and requires 240 hits across at least 3 windows of 10 s. We held the hits fixed and varied the boundaries of those windows. On short plays generated from UnmixDB, 69% of misses passed at some other placement. On new private recordings, a single additional placement, shifted by 5 s, recovered 98.5% of the plays gained by searching again.

Pooling overlapping windows increased recall by about 22 percentage points over a second search on generated plays of 11 to 25 s. We chose the thresholds to match one measure of error, the number of calibration queries on which each rule named a related version. The rules can still differ on other errors. On 3,000 new recordings omitted from the index, pooling added a file beyond the default on 3 recordings and searching again did so on 2. Only 3 recordings distinguished the rules. An exploratory test at different thresholds exposed errors on short shared passages. The evidence is insufficient to rank the rules by error rate or to estimate the gain in real mixes.

<!-- src: 0794, 0795, 0851, 0790, 0905, 0921, 0931, design. 82 settings: design. 69%: 0851. 98.5%: 0795 (0.985 in 0794). 22 points: 0794 (-21.95). 3,000 and 3 against 2: 0921. -->

## 1. Introduction

A track plays from second 2 to second 17 of a mix. With boundaries at 0, 10 and 20 s, the music falls in two windows. Put the internal boundaries at 5 and 15 s and it reaches three. An identifier that requires evidence in three windows can therefore change its decision without finding a single additional hit.

<!-- src: 0790 (grid geometry) -->
<!-- derived: 2+15 = 17 -->

Gunfinger searches a listener’s collection for the records in a DJ mix. The listener may take the tracklist as it stands, so a confident wrong name is costly. A DJ can change speed with or without changing pitch, blend two records or play an edit that shares a passage with another version.

In three private development mixes the default rule received credit at all 40 referenced positions. This exploratory score allows alternative files credited by the compared scans and extends each position by 60 s on either side. It gives little information about brief appearances. On generated plays of 15 to 25 s the same rule found 636 of 900.

<!-- src: 0713, 0712 -->

We use generated plays to establish the target’s identity, start and duration independently of the search. First we ask how often moving a boundary alone can recover a miss. Then we ask what a single count of related versions might overlook when we compare rules that require different amounts of support over time.

## 2. Related work

Wang [2003] hashes pairs of spectral peaks and looks for agreement in their time offsets. Six and Leman [2014, §2] use triplets of constant-Q event points and ratios of time differences to tolerate changes in speed. Six [2021, §2] describes changes to the transform and matching procedure. Sonnleitner and Widmer [2014] normalise the geometry of four peaks to build a hash. Their journal article [2016, §§IV-VI] describes fixed-radius neighbour search and verification of candidate matches.

Where a system places its windows matters at several stages. Fenet et al. [2011, §§3-4] vote over 12 successive overlapping analysis frames with a threshold of 6. Brenner et al. [2019] describe overlapping blocks for DJ mixes, including a 6 s example with 3 s overlap. Araz et al. [2026, Table 4] report exact-track top-1 hit rates of 92.7% with misalignment of up to half a hop and 99.9% at zero misalignment for Fish with 10 s database segments. Our fixed-hit comparison isolates the decision after retrieval. We change which windows support acceptance of a retained alignment.

<!-- src: lit (Fenet, Brenner, Araz, Wang, Sonnleitner and Widmer) -->

Sonnleitner, Arzt and Widmer [2016, Table 2] report Mixotic accuracies of 0.637 for Audfprint, 0.360 for Panako 1.4 and 0.876 for Qfp. They score seconds of audio with an available reference. Our main analyses count plays. Sonnleitner [2017, p. 75] describes high-scoring false positives involving versions of the same song, including long electronic remixes. We therefore count related versions separately.

Schwarz and Fourer [2018, §2] supply generated beat-synchronous mixes, source excerpts and placement labels in UnmixDB. We use the excerpts to make new queries and separately analyse their original mixes. Raveform [Kim et al. 2026, Figure 6] reports 342 fully identified mixes. A list of identified tracks alone cannot establish the audible limits of a brief play.

<!-- src: lit (Mixotic, thesis, Raveform) -->

## 3. Method

### 3.1 The pair-hash engine

We analyse audio sampled at 8 kHz with a short-time Fourier transform (STFT), a Hann window of 1024 samples and a hop of 128 samples. Peaks are local maxima of log power in time and frequency. Each peak pairs with up to two following peaks within 63 frames and 63 frequency bins. A 21-bit hash encodes the anchor frequency, frequency difference and time difference. A *hit* pairs a query hash with an identical hash in a reference file.

We search 41 speed ratios from 0.92 to 1.08 in steps of 0.4%, dividing the STFT window and hop by the assumed speed. This models pitch and tempo changing together. Another 41 settings model key-locked playback, where tempo changes and pitch stays fixed. The default searches all 82 settings.

We divide query time into windows with boundaries at multiples of 10 s. We call this arrangement the *grid*. The first pass skips the most frequent hashes, which have the longest lists of reference occurrences. Each hit predicts an offset for a given file and speed. We subtract the query frame multiplied by the speed ratio from the reference frame. Within a 10 s window, hits whose offsets agree within 2 frames form a line.

We link compatible lines across windows and fit the speed to the resulting chain. A second pass analyses each candidate at that speed using all posting lists. In each window we keep the densest run of offset deviations within 2 frames. A window counts if it holds at least 3 such hits. The default **three-window rule** requires 240 counted hits in at least 3 counted windows.

<!-- src: adr-0029, adr-0001 (8 kHz, Hann 1024, hop 128; fan-out 2; 63 frames, 63 bins; 21 bits; 41 rungs 0.92 to 1.08, 0.4%; lines within 2 frames), adr-0008 (second pass; 240 in 3 windows), 0790 (counted hits: densest run within 2 frames, a window counting at 3), design (82 rungs) -->

In a registered ablation on 120 new recordings, searching only at the original speed found no plays at -3% or farther from the original speed in the tested conditions. Removing the key-locked settings lost 341 of 358 previously detected key-locked plays. Under the same ceiling on related versions, the second pass added 2.7 percentage points [2.0, 3.5] across 1,680 plays, mostly during changes in speed within a play or during blends.

<!-- src: 0891, 0892 (single rung: none at -3% or beyond), 0893 (341 of 358; 2.7 points [2.0, 3.5]; 120 recordings) -->

### 3.2 Window rules compared

The three rules that move the boundaries differ in what they reuse. The **second search** forms lines and fits candidates again. Each search can accept the file on its own grid. The **shifted decision** keeps the original candidates, fitted speeds and timed hits. It counts the hits on each grid separately and accepts the file if either count passes. Both include the partial window from 0 to 5 s on the shifted grid.

Only the **overlapping-window rule** combines support from both grids. A hit can support two windows but contributes only once to the total. In the table, H denotes the minimum number of hits. The window counts are also minima.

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

## 4. Experimental protocol

**Private queries.** The collection contains about 40,600 drum and bass files (40,666 indexed records). We group copies of a recording into a cluster. A recording is *new* if its cluster has not appeared in the query ledger. This excludes earlier use as a query, but a file may have appeared among earlier search results. A *present* recording is indexed. For an *absent* recording we remove its whole cluster.

<!-- src: 0800, 0873, 0790, 0941 -->

The main panel has 400 new present and 200 new absent recordings. Each supplies a 30 s control and plays of 11.0, 15, 20, 22.1, 25, 30 and 44.1 s, each with a hard cut or a 3 s crossfade at each end. The track plays at -3% between passages of an unindexed recording, starting 5 s plus a uniform offset between 0 and 10 s into the query. These 15 conditions give 9,000 queries. We examine misses on all 5,600 present plays and compare rules primarily on the 4,000 lasting at most 25 s.

<!-- src: 0790, 0794 -->

**Replay.** For second-pass candidates with at least 40 hits within 24 frames of the fitted alignment, we saved the hits and their times. Replaying each candidate on its original grid reproduced the hit count, window count and span in all 20,910 cases checked across the main panel and previously used absent queries. Alignments suppressed before saving are unavailable for replay.

To average over a uniformly distributed grid start, consider one window period. Split it wherever a moving boundary crosses a hit. Between crossings the decision stays constant. The sum of the lengths of the passing intervals divided by the period gives the probability of acceptance.

<!-- src: 0790, 0793, 0794 -->

**Scoring.** Recall is the fraction of target plays found confidently. A play counts once even if both grids pass. An exact match names the recording or its cluster. Private scoring also credits files judged to carry the same title and reports these credits separately. A known audible partner counts as neither the target nor a mistake. We keep the cluster, title and listening labels frozen throughout.

Among the remaining files we distinguish relations verified by ear from unresolved matches. For margins on absent recordings, we divide unresolved matches according to whether the file and query share an artist or title key. Files without a name link may still share audio. The engine comparison also recognises measured shared passages. That broader classification gives the same margins on these panels because no candidate in the additional class contributed.

<!-- src: 0711, 0794, 0920, 0931, 0801 (classes), 0790 (frozen snapshot) -->

**Matching thresholds.** A separate calibration panel has 419 queries from 22 recordings in 9 families. We leave the played recording out of a 262-track index and count queries on which a rule names at least one file designated as a related version by the panel design. Two families supply 199 queries. This count ignores additional files on the same query and errors outside the designated role.

For each alternative we took the lowest H from 60 through 400 that kept the count at or below the second search's 108. A threshold had to exist for the full panel and for every subset formed by leaving out one family. We also excluded any alternative that named a documented relation or an unresolved file on the development queries with the target absent.

On 900 previously used plays the overlapping rule at 200 and the two-window rule at 187 tied at 897. The overlapping rule won the prespecified tie-break on the development data because its margin over the strongest potential error was 85 hits against 72. The gridless rule found 899 but named an unresolved file on absent material and was ineligible. We fixed the choice before searching the main panel.

<!-- src: 0792 (419, 22, 9, 262; roles from the panels' design; 199 of 419 in 0761), 0790 (matching) -->

**Registration and intervals.** We committed the panel, comparison, interpretation and scoring procedure before searching the new recordings and the public window queries. For the earlier threshold control and the engine comparisons, registration preceded rescoring of existing results. We identify subsequent analyses separately.

We pair outcomes by play and express differences in percentage points. For the main window comparisons we report 95% percentile intervals from 10,000 resamples of whole recordings. This keeps all plays of each recording together. The registered primary comparison on the main panel favours a rule when its lead is at least 3 points and the interval excludes zero.

<!-- src: 0790, 0794 (0 of 20,910; 10,000 resamplings), 0920, 0921, 0711, 0760, 0740, 0850, 0890 -->

**Public material.** We generated 702 queries from UnmixDB sets 044, 222 and 281. We indexed 117 excerpts used in the original mixes and used 24 unplayed excerpts as unindexed surroundings. Each target supplied six plays at -3% speed. We crossed durations of 15, 20 and 25 s with hard cuts and 3 s linear crossfades inside the play. All six shared one randomly drawn start phase.

We counted a play as found when a confident detection of the target overlapped the labelled interval. Matching events one to one with a minimum intersection over union of 0.30 gave the same totals. On a control with targets withheld in folds, no rule named any file. These queries test threshold transfer. They offer little opportunity to confuse related versions.

<!-- src: 0850, 0851, 0852 (117, 24, 702) -->

## 5. Results

### 5.1 Most missed short plays hold enough hits

The three-window rule missed 1,582 of the 5,600 plays on the fresh panel. In 1,225 misses the correct candidate had at least 240 hits in fewer than 3 windows. Another 246 had fewer than 240 hits and 111 had no candidate for the right file. This breakdown alone cannot establish that moving the boundaries would spread enough hits over three windows.

For each public miss we held the target's saved hits within the labelled play fixed and varied the grid start continuously. Of 239 misses, 165 passed at some start and 74 at none. The fraction attributable to placement was 0.690 [0.589, 0.796] across the 97 recordings with misses. The lower limit exceeds the registered criterion of one half.

<!-- src: 0794 (1,582; 1,225; 246; 111; 5,600), 0851 (165, 74, 239, 0.690 [0.589, 0.796]), 0852 (97 recordings) -->

To examine the dependence on *phase*, we group plays by their start time modulo 10 s. A 15 s cut starting in the first half of a window fits inside two windows. The three-window rule found 2 of 54 such public hard cuts, compared with 51 of 63 in the second half (Figure 1, Table 1).

Averaging over a uniform grid start gives expected counts of 4,016.5 of the 5,600 fresh plays with one grid and 4,490.4 with either of two grids 5 s apart. Averaging over the ten integer starts gave 4,011.2 and 4,486.0. The effect shrinks with length. At 25 s the second search gained +1.28 points [0.00, +2.99] on the public plays.

<!-- src: 0852 (2 of 54; 51 of 63), 0794 (4,016.5; 4,490.4; 4,011.2; 4,486.0; 5,600), 0851 (+1.28 [0.00, +2.99]) -->

![Figure 1](figures/figure-1-phase.svg)

**Figure 1.** Read across each panel to see how the fraction found changes as a play starts later in a 10 s window. Each point pools cuts and fades in a one-second bin. For each duration (15 or 20 s), 400 new private recordings contribute about 80 plays per bin, and UnmixDB contributes 14 to 34. Each public recording has the same phase in both joins. The second search and shifted decision nearly coincide. Table 1 separates cuts from fades at 15 s. Figure 2 shows why the overlapping rule at 200 hits accepts an unresolved match.

<!-- src: 0794 (400 recordings; thresholds 240 and 200), 0851, 0852 (14-34 plays per whole second). Fresh: 800 plays per length over ten whole seconds (64 to 98 in each, figures/draw.py). -->
<!-- derived: 400*2/10 = 80 -->

**Table 1.** Public plays found by phase against the grid.

| Plays | three-window, 240 | second search, 240 | overlapping-window, 200 |
|---|--:|--:|--:|
| 15 s cut, phase under 5 s (54) | 2 | 39 | 47 |
| 15 s cut, phase 5 s or more (63) | 51 | 51 | 59 |
| 15 s faded, phase under 5 s (54) | 2 | 18 | 44 |
| 15 s faded, phase 5 s or more (63) | 18 | 18 | 53 |
| 20 s, phase within 2 s of the grid (98) | 53 | 90 | 91 |
| 20 s, phase 2-8 s (136) | 117 | 120 | 125 |

<!-- src: 0852 -->

### 5.2 A second decision on the same hits makes most of a second search's rescues

**Lowering the hit threshold.** Could a lower threshold recover as many plays as a second search? In an earlier registered test on 150 new private recordings we added 5 s of silence before the query and combined the results of both searches. The total rose from 636 to 777 of 900 plays lasting 15 to 25 s, with none lost.

We then registered a comparison on the saved results. At H = 187 the three-window rule named a related version on 107 calibration queries, close to the 109 for the two searches. It found 637 plays. The two searches alone found 141 and the lower threshold alone found 1, a difference of +15.6 points [+13.3, +17.8].

Adding silence also moves the analysis frames relative to the music. The later second search changes window boundaries without moving those frames, though it can still change which alignments survive. This is the comparison in Table 2, which gives 776 plays and 108 related queries on the same material. On UnmixDB the later second search gained 96 plays and lost none (559 against 463 of 702, +13.68 points [+11.11, +16.24], registered).

<!-- src: adr-0027, 0791, 0792, 0712 (636 to 777; 0 lost; 150 recordings), 0761 (637; 107 against 109; +15.6 [+13.3, +17.8]), 0851 (+13.68 [+11.11, +16.24]; 559, 463, 702) -->

**Holding hits fixed.** Across all 5,600 private plays the second search recovered 476 default misses on 262 recordings. Of those plays, 469 passed the shifted decision on the first search's hits and 7 required the second search's evidence. The fraction recovered on unchanged evidence was 0.985 [0.974, 0.996] over 400 recordings. The lower limit exceeds the registered criterion of one half. This result applies to retained alignments.

The shifted decision also recovered 10 plays that the second search missed. In a later analysis of the 4,000 plays lasting 11 to 25 s, it found 2,897 against 2,894. On a 56-minute mix, shifting the decision added no time distinguishable from run-to-run variation. For the second search we shared the first-pass STFT and hash lookups between grids, then fitted candidates separately. Even with that sharing, the second search took 1.66 to 1.76 times the default time including decoding. These timings on a shared machine are indicative.

<!-- src: adr-0027, 0794 (476; 469; 7; 0.985 [0.974, 0.996]; 400 recordings, 262 with a rescue), 0908 (2,897 against 2,894; 4,000), 0909 (1.66-1.76), 0907 (within the spread), 0812 (56-minute mix), 0790 (suppressed candidates not saved) -->

### 5.3 What matching one error count leaves out

**Registered comparison.** Both the second search at 240 and the overlapping rule at 200 named a related version on 108 of 419 calibration queries. On 4,000 new plays of 11 to 25 s from 400 recordings, the second search found 2,894 and the overlapping rule 3,772. Only the overlapping rule found 879 plays across 397 recordings. Only the second search found 1. The registered difference, second search minus overlapping rule, was -21.95 points [-22.68, -21.18]. Of the net gain of 878 plays, 558 were 11 s long and 316 were 15 s long. Restricting the comparison to 15 to 25 s leaves a 10.0 point lead. On the public plays the transferred thresholds gave 559 against 647, a difference of -12.54 points [-14.39, -10.54].

<!-- src: 0790 (108; chosen on seen plays), 0794 (2,894; 3,772; -21.95 [-22.68, -21.18]; 558; 316; 4,000; 400), 0851 (-12.54 [-14.39, -10.54]; 559, 647) -->

**Distance from the threshold.** In a later analysis of the 200 absent recordings, we subtracted the strongest unresolved hit count without a name link from each rule's threshold. The same candidate had 197 hits under the second search and 204 distinct hits under the overlapping rule. That gives margins of +43 and -4 hits. At its matched threshold of 198, the shifted decision cleared the candidate by just 1 hit (Figure 2). A margin describes one extreme observation.

**New absent recordings.** We registered a separate test on intact 30 s excerpts from 3,000 new recordings left out of the index. The default named other files on 6 recordings. We counted recordings on which a rule added a file, even if the default already named another file there. Overlapping at 200 added files on 3 recordings, the second search on 2 and shifted at 240 on none. The respective one-sided 95% Clopper-Pearson upper bounds were 0.26%, 0.21% and 0.10% of recordings. Two recordings had additions only from overlapping and one only from the second search. These three discordant cases give little information about the difference in rates.

Of the three additions under overlapping, two look like versions by name. One lacked a name link and passed by 9 hits. Raising the threshold to 242 with the default as fallback, a setting chosen on previously used recordings, still added one file labelled as a remaster.

<!-- src: 0792, 0794 (200; 197; 204; +43; +1; -4 to -10; -57), 0921 (3,000; 3 against 2; 2 and 1 discordant; 0; bounds 0.26%, 0.21%, 0.10%; d1 2, d2 1, margin -9; 242: 1, a 2021 remaster), 0923 (a direction, not a size), 0903 (242 chosen on session 135's recordings) -->

![Figure 2](figures/figure-2-risk.svg)

**Figure 2.** Plays of 11 to 25 s found on the main panel versus the margin in hits on its 200 absent recordings. Circles mark 240 hits. Squares mark thresholds chosen under the ceiling of 108 related queries out of 419 (attained counts of 107 or 108 in Table 2). At zero or below, the rule names the strongest unresolved candidate without a name link. A positive margin says nothing about other error classes or how often a rule errs.

<!-- src: 0794 (200 absent; margins; 4,000 plays), 0795 (105-108 related, matched), 0931 (strongest files recomputed from the bundle). Points: figures/figure-2-points.json. -->

**Table 2.** The Related column counts how many of 419 queries produced a name for a designated version. The next columns count plays found on the development panel (seen, 900 plays from 150 recordings), the main panel (fresh, 4,000 plays of 11 to 25 s from 400 recordings) and UnmixDB (public, 702 plays from 117 recordings). Margins are in hits on 200 fresh absent recordings and on a separate set of 3,000 previously used recordings. The latter excludes two cases explained by file names. A dash means no value was reported.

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

**Passages known to be shared.** At 240 hits the two-window rule found 3,643 fresh plays, named a related version on 106 queries and kept margins at least as wide as the second search's. We also tested it on previously used shared passages from 22 recordings in 9 families. We prefixed cuts of 10, 20 and 30 s with 0 to 9 s of silence in whole seconds. We searched each query with the full index, with the played recording removed and, where another copy existed, with only the source file removed. A result is one search outcome for one such placement. Each wrong file in that result counts once, so the same file can count at several offsets.

The first panel gave 1,120 results. The default produced 169 wrong result-file pairs, the second search 179 and the shifted decision 175. Two windows at 240 and overlapping at 242 with the default as fallback each produced 204. All were related versions. Each relaxed rule found 573 true plays out of 660 against the default's 388, but added 35 wrong pairs and made two 10 s cuts newly wrong in two indexes each. Neither the default nor the second search named those versions at any offset on those cuts. A 10 s cut starting inside a window reaches two windows on that grid. The prespecified criteria allowed no newly wrong cut in any index and at most 2% of results in added wrong pairs. Both relaxed rules failed both criteria. No rule named a wrong file in the second panel's 760 results. This analysis is exploratory. We did not test overlapping at 200 on these passages.

<!-- src: 0830, 0831, 0795 (two-window 240: 106), 0908 (3,643), 0905 (1,120; 169; 179; 175; 204; 35; fire-2 and fire-6 10 s cuts in two indexes; 0-9 s of silence; 2 windows; 573, 388, 660; 760 results), 0904 (registered), 0909 (V3 at 200 not run on shared panels) -->

**Random passages.** We then drew passages from 1,400 new recordings with an indexed relative sharing both artist and title keys. Distinct version words in file names supplied the version labels. Each passage yielded plays of 10, 15 and 20 s. With the target indexed, naming a relative alone was a substitution. Naming it alongside the target was counted separately. No rule added a substitution over the default in 4,200 plays. With the target absent, rules added 0 to 3 plays naming a version (Table 3). Across the panel a registered rule named a version on only 6 recordings. Each comparison required additions by either rule on at least 5 recordings in that condition. None reached that floor. The random draw left the shared-passage question unresolved.

<!-- src: 0940 (1,400 recordings; 10-20 s; floor of 5 recordings), 0941 (6 recordings; 0 of 4,200; 0-3 plays), 0942 (not tested) -->

**Table 3.** Compare rules within a row. The first row counts calibration queries, the second gives margins in hits, the third counts recordings with added files, the fourth counts wrong result-file pairs and the last counts plays with added versions. Parentheses give hit thresholds. Overlapping at 242 includes the default as fallback.

| Material | Support | second search | shifted decision | overlapping-window | two-window |
|---|---|--:|--:|--:|--:|
| shared-material panel, 419 queries | previously used for calibration | 108 (240) | 108 (198) | 108 (200) | 108 (187) |
| 200 new recordings left out of the index | registered panel, analysed after | +43 (240) | +1 (198) | -4 (200) | -10 (187) |
| 3,000 new recordings left out of the index | registered | 2 (240) | 0 (240) | 3 (200) | 0 (240) |
| shared passages, 1,120 results (three-window: 169) | exploratory with prespecified criteria | 179 (240) | 175 (240) | 204 (242) | 204 (240) |
| random passages, 1,400 new recordings left out with a relative indexed (4,200 plays) | registered but below the minimum count | 0 (240) | 1 (240) | 3 (200) | 1 (240) |

<!-- src: 0795 (108 at 240, 198, 200 and 187), 0794 (+43, +1, -4, -10), 0921 (2, 0, 3, 0; thresholds 240, 200), 0905 (1,120; 169; 179; 175; 204; 242) -->
<!-- src: 0941 (absent arm, plays newly over the three-window rule: 0, 1, 3, 1; 4,200 plays; 1,400 recordings) -->

A separate registered ablation on 120 new recordings removed the window condition entirely. Both rules named a related version on 105 queries. Hits alone at 241 found 118 of 120 plays of 15 s against the default's 49. Neither named a file on 80 absent recordings (an approximate upper bound of 3.75% per recording). On 28 previously used recordings with an indexed relative, hits alone produced 16 unresolved recording-file pairs against the default's 14. The two additional files were relatives of the surrounding recording. The ablation detected no benefit from the window requirement on absent recordings. Its benefit on two 10 s cuts in the shared-passage test concerns a different error.

<!-- src: 0891 (118 of 120 against 49; 120 recordings), 0892 (80 absent; 3.75%; 105; two pairs of the surroundings), 0893 (shows no protection; 14 against 16; 28 seen relatives), 0905 -->

**Limits of calibration.** On the matching panel, relaxing the window count at 240 changes the related count from 105 to 106 for the two-window and overlapping rules. That panel tests each query at one placement. Trying ten offsets could explain why the shared-passage test exposed more errors, but the material also changed. For the matched overlapping and two-window rules, margins of 85 and 72 hits on 120 absent recordings became negative on 3,000 previously used recordings. The smaller panel used generated plays at -3% and the larger used intact excerpts at original speed. We cannot isolate the effect of panel size.

<!-- src: 0792 (105 to 106; inference), 0905 (ten offsets), 0793 (72-85 on 120; negative on 3,000) -->

**A higher two-window threshold.** In a later exploratory sweep, adding a two-window clause at 380 hits to the shifted decision raised recall from 2,897 to 3,124 of 4,000 plays. The strongest wrong file on the problematic cuts had 360 hits. The next sampled threshold was 380. A later check showed that the combined rule met the prespecified error criteria on both development panels even at 361 hits. Among 1,400 plays of 10 s, the combined rule found 252 against 1,134 for two windows at 240. The apparent protection was fitted to a particular passage and needs independent testing.

<!-- src: 0960, 0961, 0962 -->

### 5.4 Comparing engines at different thresholds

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

## 6. Limitations

**Generated plays.** We fixed the speed change at -3% and used hard cuts or 3 s fades in the main experiment. Real blends can last longer, speed can drift and start times may cluster at particular phases. On two real public mixes (33 positions in 2 h 13 min), five configurations found the same 31 positions with no wrong name. With 40,666 private records added to the index, three configurations still named no private file. The pair-hash engine detected no span under 30 s. Detected spans can bridge gaps and miss quiet passages, so this tells us little about the number of short plays actually audible.

<!-- src: 0790, 0713, 0871 (31 of 33; 0 wrong; five systems), 0870 (2 h 13 min), 0873 (40,666; three configurations; 0 named), 0872 (no span under 30 s) -->

**Seen data.** The related-version count rests on 419 queries of 9 families, used repeatedly. Table 3 shows which comparisons used new recordings.

<!-- src: 0792 -->

**Labels.** The calibration panel assigns roles by design. File names can hide a second copy or suggest a connection that the audio would contradict. A blind sample of 58 listening questions was prepared for the engine comparison. Some listening decisions postdate the frozen labels. These results do not incorporate later decisions or establish the proportion of unresolved pairs that are unrelated by ear.

<!-- src: 0801, 0804 (58 questions) -->

**Generality.** We studied one window rule in depth and one private collection. The other half of UnmixDB and further real mixes remain reserved. Shared source tracks between UnmixDB and Mixotic mean that a split by mix alone can reuse recordings.

<!-- src: 0850, 0870, lit -->

## 7. Reproducibility

**Rebuild the public test.** The [UnmixDB recipe](/material/unmixdb-window-test/) starts from three excerpt archives. Verify the archive digests, generate the queries and compare both the decoded excerpts and the queries with the digest list. Three runs on one FFmpeg build agreed on all 843 digests. Other builds may differ in the last bits.

Next run the present and absent searches and score the saved hits. The [material page](/material/#kit) provides the manifest, digests and instructions for rebuilding the three evidence files withheld from the site. The public bundle passed 40 of 40 offline checks in an otherwise empty directory. Exporting it again from saved searches with a different identifier key gave the same results despite the change in identifiers.

**Check selected private calculations.** The prepared bundle uses opaque identifiers and records counts, windows, speeds, spans and labels. It contains 15.5 million timed hits for 28,950 candidates and totals 237.2 MB. Its Python standard-library check passed 388 of 388 comparisons, including selected counts for the main panel, earlier second-search test, previously used absent queries, public plays and engine budgets. It cannot verify retrieval, discarded candidates or labels. It omits the continuous private grid integral, the exclusions based on file names, the 3,000 new absent recordings and the shared-passage and random-relative tests.

Resampling in opaque identifier order changes the private intervals slightly. The tolerance was 0.10 percentage points for differences and 0.005 for shares. The primary comparison recomputed as -21.95 [-22.70, -21.20]. Public intervals agreed at the reported precision.

**Why private release remains open.** We compared cut and faded renders of the same passage, excluding the first and last 3 s. Across lengths, the median fraction of hit times repeated within one frame was 97.6% to 99.1%, against 36% to 40% for another recording. A listener with a copy might be able to infer that a recording appears among the matches. We have not tested that inference. Withholding the timed hits prevents independent replay of the private window decisions. Recording names, paths and the identifier key are excluded.

<!-- src: 0930, 0931, 0933, 0854 (843 of 843; three runs; one build), 0934 (40 of 40; empty directory), 0870, 0874, 0930, 0931 (388 of 388; 0.10 points; -21.95 [-22.70, -21.20]), 0933 (28,950; 15.5 million; 237.2 MB; medians 0.976-0.991; 0.36-0.40; an inference, not tested) -->
<!-- derived: 0.976*100 = 97.6 -->
<!-- derived: 0.991*100 = 99.1 -->
<!-- derived: 0.36*100 = 36 -->
<!-- derived: 0.40*100 = 40 -->

## 8. Conclusion

On generated short plays, most of the gain from a second search was available on the alignments retained by the first. Gunfinger offers this second decision through `identify --window-rule shifted`. By default it still requires 240 hits in three windows on the original grid. The full second search and relaxed rules remain experimental comparisons.

Pooling windows recovered more short plays at the same calibration count. We saw too few errors on absent recordings to rank the rules. The failures on shared passages occurred at different thresholds on previously used material. To compare the rules in practice we need to measure both kinds of error at the thresholds used for recall. That requires short plays and shared passages identified independently of the search.

<!-- src: 0794, 0921, 0905, 0941, adr-0027, adr-0028 -->

## References

- A. L.-C. Wang (2003). [An Industrial-Strength Audio Search Algorithm](https://www.ee.columbia.edu/~dpwe/papers/Wang03-shazam.pdf). ISMIR, §§2.2-2.3.
- S. Fenet, G. Richard and Y. Grenier (2011). [A Scalable Audio Fingerprint Method with Robustness to Pitch-Shifting](https://perso.telecom-paristech.fr/grichard/Publications/ISMIR_2011_Fenet.pdf). ISMIR, §§3-4.
- J. Six and M. Leman (2014). [Panako – A Scalable Acoustic Fingerprinting System Handling Time-Scale and Pitch Modification](https://archives.ismir.net/ismir2014/paper/000122.pdf). ISMIR, §§2.2-2.5.
- J. Six (2021). [Panako 2.0 – Updates for an Acoustic Fingerprinting System](https://biblio.ugent.be/publication/8726851/file/8726856.pdf). ISMIR Late-Breaking/Demo, §2.
- R. Sonnleitner and G. Widmer (2014). [Quad-based Audio Fingerprinting Robust to Time and Frequency Scaling](https://www.cp.jku.at/research/papers/Sonnleitner_etal_DAFx_2014.pdf). DAFx, §§4.1-4.2.
- R. Sonnleitner and G. Widmer (2016). [Robust Quad-Based Audio Fingerprinting](https://doi.org/10.1109/TASLP.2015.2509248). IEEE/ACM Transactions on Audio, Speech, and Language Processing 24, 409-421. [Author manuscript](https://www.cp.jku.at/research/papers/preprint_TASLP2509248.pdf), §§IV-VI.
- R. Sonnleitner, A. Arzt and G. Widmer (2016). [Landmark-Based Audio Fingerprinting for DJ Mix Monitoring](https://www.jku.at/fileadmin/gruppen/173/Research/187_Paper.pdf). ISMIR, Table 2.
- R. Sonnleitner (2017). [Audio Identification via Fingerprinting. Achieving Robustness to Severe Signal Modifications](https://www.cp.jku.at/research/papers/Sonnleitner_Dissertation.pdf). Doctoral thesis, Johannes Kepler University Linz, p. 75.
- D. Schwarz and D. Fourer (2018). [UnmixDB: A Dataset for DJ-Mix Information Retrieval](https://zenodo.org/records/1422385/files/schwarz-fourer-ismir2018late-breaking-unmixdb.pdf?download=1). ISMIR Late Breaking, §2 and Figure 1.
- V. Brenner, S. White, R. Wigley, M. Nenezic and J. J. Hung (2019). [Media Content Processing Techniques Using Fingerprinting and Heuristics](https://patents.google.com/patent/US20190272834A1/en). US 2019/0272834 A1, paragraph [0039].
- R. O. Araz, J. Serrà, Y. Mitsufuji, X. Serra and D. Bogdanov (2026). [Unified Music Identification for Tracks and Versions](https://arxiv.org/abs/2608.19919). arXiv:2608.19919v1, §5.1 and Table 4 (upper bound 2.5 s).
- T. Kim, J. Kim, H. Kim and J. Nam (2026). [Raveform: A Dataset of Metrical and Functional Structure Annotations for EDM Tracks in DJ Mixes](https://doi.org/10.5334/TISMIR.288). Transactions of the International Society for Music Information Retrieval 9(1), 131-143, Figure 6.
