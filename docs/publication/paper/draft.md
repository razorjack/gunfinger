<!-- Fifth website draft. Sources follow each group. See claims.md and check.md. -->

# Can a five-second shift recover short plays without searching again?

Gunfinger missed 239 of 702 short plays we generated from public recordings at 0.97 times normal speed. We moved its ten-second windows by five seconds and searched again. That recovered 96 misses.

Then we went back to the first search. We kept its estimates of where the music lined up. Within each shifted window we chose a fresh group of matches to count. **The recount recovered 94 of the same 96 plays, plus six others.** Two plays passed only with the new search at that offset. Both were 15-second plays with crossfades.

All three approaches found at least one play of the **same 114 of 117 recordings**. Each recording appeared in six separate test queries. Finding more of those appearances tells us little about how many new names a DJ would see on a tracklist.

<!-- src: 0850, 0851, 1011, 1071, sufficiency -->

## Which plays came back?

Suppose a DJ cuts to a record at second 2 and leaves it at second 17. The play straddles the boundary at 10 s. Put the boundaries at 5 and 15 s instead and the same play reaches three windows. Gunfinger requires evidence in three. A change in where we count can change the answer even if the music stays put.

<!-- src: 0790 -->
<!-- derived: 2+15 = 17 -->

We used the source excerpts from UnmixDB sets 044, 222 and 281. These can join the beginning and end of a record at a measure boundary [Schwarz and Fourer 2018, §2]. The same splice occurs in the reference. We inserted each target between passages of one of 24 other excerpts, all kept out of the index. We varied the duration and either cut directly or used linear crossfades over the first and last 3 s of the play. Pitch and tempo fell together.

**Table 1.** Each duration and join tests 117 targets. Original, Search and Recount give total plays found. Search adds a second search to the original. Recount adds a second decision on the first search. Each keeps every original success. The four columns from Both through Neither divide the misses. Strict is the subset of Both that kept every originally counted hit inside the play in a restricted test below.

| Play | Original | Search | Recount | Misses | Both | Search only | Recount only | Neither | Strict |
|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 15 s cut | 53 | 90 | 91 | 64 | 37 | 0 | 1 | 26 | 18 |
| 15 s fade | 20 | 36 | 37 | 97 | 14 | 2 | 3 | 78 | 6 |
| 20 s cut | 103 | 107 | 108 | 14 | 4 | 0 | 1 | 9 | 2 |
| 20 s fade | 67 | 103 | 104 | 50 | 36 | 0 | 1 | 13 | 20 |
| 25 s cut | 114 | 114 | 114 | 3 | 0 | 0 | 0 | 3 | 0 |
| 25 s fade | 106 | 109 | 109 | 11 | 3 | 0 | 0 | 8 | 2 |
| All 702 | 463 | 559 | 563 | 239 | 94 | 2 | 6 | 137 | 48 |

Of 97 targets with a miss, 63 appear in Both, two in Search only, four in Recount only and 78 in Neither. A recording can appear in several columns. Strict covers 38 recordings. For 25 s cuts, both methods recovered zero of the three misses. With no second-search recoveries, the fraction retained by the recount is undefined.

<!-- src: 0850, 0851, 1011, 1031, sufficiency -->

We recorded the comparison with the original rule before searching. The gain from the second search was **+13.68 percentage points** [95% interval +11.11, +16.24], clearing the planned lower limit of zero. At 25 s the gain was +1.28 [0.00, +2.99]. We paired the individual recoveries afterwards. Six disagreements turned on the window count in fades and two on the hit count in cuts. The second search can change both the alignment and the available matches. These pairs don’t isolate which change helped.

<!-- src: 0850, 0851, 1010, 1011, rescues -->

### Two ways to count a recovery

The recount kept **94 of 96 plays** recovered by searching again (97.9%, interval 94.7% to 100%). On **61 of 63 recordings** where the search helped, it kept *every* recovery (descriptive 95% Wilson interval 89.1% to 99.1%, assuming independent, comparable recordings). Each of the other two recordings lost one recovery and kept another.

For the play fraction we drew the 97 targets with misses, with replacement, and divided the summed counts in each draw. About 13% of draws omit both recordings with losses, since that probability is `(95/97)^97`. That explains the upper endpoint. The lower endpoint gives no guarantee on new music.

<!-- src: 1010, 1011, rescues, fixed-hits, sufficiency -->

Unless stated otherwise, brackets give central 95% bootstrap intervals from 10,000 draws of whole targets. The recall differences use all 117 targets. The six renders share a source position, start phase, surrounding excerpt and position in it. Resampling keeps those renders together but treats targets as independent even though the same surroundings recur. The intervals condition on this design and fixed settings.

<!-- src: 0850, 1010, 1030, fixed-hits -->

## What the search keeps

Overlapping windows have a long history. Quirante Catalán [2009, §4.2] links partial matches for a candidate across half-overlapping steps. Ellis, Satoh and Chen [2014, §3.2] smooth counts of aligned matches over five seconds to detect proximity. Ayari et al. [2011, §§II-H–J] distinguish finding boundaries after alignment from resubmitting audio shifted by milliseconds to change feature timing. Here we can ask which individual plays a fixed second count recovers without repeating retrieval.

<!-- src: prior-work -->

### From peaks to a fitted line

A *hit* occurs when a pair of spectral peaks in the query has the same hash as a pair in a reference file [Wang 2003, §§2.2–2.3]. Gunfinger samples at 8 kHz and takes a short-time Fourier transform with a 1024-sample Hann window and 128-sample hop. Local maxima in log power supply peaks. Each anchors up to two pairs within 63 frames and 63 frequency bins after rounding. A 21-bit hash stores anchor frequency and the two differences.

We try 41 speeds from 0.92 to 1.08 in steps of 0.004. For turntables we divide the transform length and hop by speed, rounding to samples. For key-locked playback we change the hop alone. The 82 settings include both at normal speed. Our test speed falls between settings.

<!-- src: adr-0001, adr-0029, design, methods -->

At each speed we skip the most frequent hashes and look for lines of hits predicting nearly the same offset in each ten-second window. For a file, we link compatible lines across windows, favouring chains with more hits. We discard single lines. To refine a candidate, we use lines in the chosen playback mode within one and a half speed steps of its strongest line. We fit speed by least squares through line centres, weighting by hits. With fewer than three lines or less than 16 s between outer centres, we use the hit-weighted mean trial speed. We anchor the fit at the strongest line’s centre.

Candidate refinement analyses the surrounding span at that speed with all posting lists. A hit’s *residual* is its reference time minus the time predicted by the fit. We replay each retained, measured fit separately. See `docs/publication/paper/methods.md` for the selection rules. Any passing fit can qualify its file. We cannot recover candidates discarded before export or combine weak fits to reach a threshold.

<!-- src: adr-0008, adr-0028, methods, 0790 -->

### Which hits count?

1. For each fit the writer saves a list if at least 40 hits lie within ±25 reference frames. Count only those within ±24. A hit’s ID is its position in that list. Identical coordinates can represent different entries. IDs have no meaning across fits.
2. The anchor time `q` is the analysis start in nominal frames plus the first peak’s fractional frame divided by fitted speed. Frames start at the hop position. At 62.5 frames per second, use `floor((q + shift) / 625)` with shift 0 or 312.5 frames, without rounding the time. A boundary hit goes to the right. Keep partial windows at both ends.
3. In each window sort by residual. Select the first largest group spanning at most two frames, inclusive. This *band* counts if it has at least three entries. Require at least **240 counted entries across at least three qualifying windows** for the original decision.

A second search forms new lines, chains and fits on the shifted grid. A recount shifts only step 2 and repeats step 3. Either grid must pass the complete rule independently. Two bands that won in adjacent windows can now compete. [Move the windows on a measured example](/how-it-works/#windows) to see entries join and leave the count.

<!-- src: 0790, 1030, fixed-hits, sufficiency, methods, adr-0027, adr-0028 -->

### From a fit to a credited play

We took each search’s own passing spans before product merging. In replay, each passing grid emits the interval between its first and last counted anchors. We merge overlapping or touching intervals for the same file. The primary score credits any positive overlap of the exact target with the labelled play. A second score matches at most one event to the one label, requiring the best intersection divided by union (IoU) to reach 0.30. A tie still earns one credit. Other events count as false.

Both scores gave Table 1, with no false events. Of 14,040 labelled seconds, Original, Search and Recount covered 9,349.47, 10,872.21 and 10,916.83 respectively. Their events extended 73.10, 78.40 and 77.94 seconds outside the labels. Coverage can change on a play that already had credit.

No other file passed. We repeated each query with its target’s fold omitted, leaving 93 or 94 of the 117 files in each of five indexes. No rule named a file in these 702 controls. The strongest other file reached 27 hits in three windows on the first grid and 32 across the searches. This small catalogue gives little opportunity to confuse versions.

<!-- src: 0850, 0851, 0852, 1062, 1071, sufficiency -->

## Did the same hits suffice?

Each of the 96 plays recovered by searching again had one measured first-search fit for the target. We used that same fit throughout three successive retrospective tests. It had to fail originally and pass at the five-second shift, with both the individual span and the merged event credited. Both overlap scores agreed. Neither search had access to the labels.

- **A. Full list.** Select bands again from all reachable hits. **94 of 96** passed. All 94 had enough counted hits originally, in too few windows.
- **B. Inside the play.** Restrict the list to anchors inside the label, endpoints included, and reselect. **94 of 96** still passed.
- **C. Keep every entry.** Freeze just the IDs that won on the original full list *and* fell inside the label. Regroup those alone, requiring every ID to survive. **48 of 96** passed [39.6%, 60.2%].

<!-- src: 1030, 1031, fixed-hits, 1071 -->

For this analysis we resampled all 117 targets. B, the primary test, again gave [94.7%, 100%], supporting a majority here. Neither analysis had an empty draw. Leaving out each surrounding excerpt in turn gave 97.7% to 98.9% for B and 48.9% to 52.2% for C. The interval for strict retention spans half, so a majority remains unresolved.

<!-- src: 1030, 1031, fixed-hits -->

**What if some entries can drop out?** After scoring C, we ran a separate replay on the frozen IDs, allowing losses but no replacements. All 96 reached 240 at the shift. The two search-only fades still lacked a third qualifying window. The other **94 passed and earned credit**, including 46 that lost 1 to 12 entries each. The losses all came from the middle window. It combined parts of two adjacent bands whose residuals together spanned more than two frames. There were 13 ties for the largest band in those cases.

The geometry helps explain agreement between scores. With three qualifying windows on one grid the extreme anchors lie more than 10 s apart. Inside a label of at most 25 s that span already clears 0.30 IoU. We checked credit again after merging.

**What did the unrestricted recount actually select?** On 33 plays A chose exactly the frozen in-play IDs. On 38, including those 33, it chose exactly the full original winning set. Among the 46 with losses, A included every survivor on 45 and selected exactly the survivors on 19. The old entries could suffice even when the unrestricted rule picked a different group.

<!-- src: 1070, 1071, sufficiency, 1031 -->

### Choosing a different shift for each miss

The original plan also asked whether *some* placement could work. With a known target and its in-label anchors, we moved the grid through one period. We split the period at distinct boundary crossings modulo 625 frames, tested each interval at its midpoint and summed its width if any fit passed. Coincident crossings move together. The original calculation rounded the resulting fraction to six decimals. Checking for positive width before rounding changed no decision.

**165 of 239 misses** passed somewhere (0.690 [0.589, 0.796], resampling the 97 targets with misses). This cleared the planned majority criterion. Full lists made the same 165 feasible. They include all fixed recoveries, including both search-only fades, and **63 plays missed by both fixed policies**. The 166 misses with enough hits but too few windows at the original placement answer a different question.

Of the remaining 74, four lacked a retained target and four lacked a measured list. Another 62 fell short of 240 usable in-label entries on every fit. Four reached that raw minimum but never passed. These are limits on retained evidence. Even the restricted tests start from a fit to the full query. An in-play anchor needn’t put the whole pair or analysis frame inside the play.

<!-- src: 0850, 0851, 0852, 1031, fixed-hits, sufficiency -->

## A larger private collection

We also generated plays in a drum and bass collection of about 40,600 files. Here *new* means the recording cluster had no previous entry in the query ledger. A file could already have appeared in results. We indexed 400 new targets and left out the clusters of 200 others. Each supplied a 30 s control plus cuts and fades at 11, 15, 20, 22.1, 25, 30 and 44.1 s, again at 0.97 speed between unindexed passages. Of 9,000 queries, recall uses the 5,600 indexed plays, excluding controls. The primary comparison with pooling uses the 4,000 plays lasting up to 25 s.

Private scoring credits a matching file anywhere in the query. Copies belong to the same recording cluster. The original score also allowed separate same-title credits based on frozen listening judgements. Requiring the exact cluster changed no play credit for the audited rules on either population. A known audible partner counts as neither the target nor a mistake. A wrong file can accompany a correct one.

<!-- src: 0790, 0794, 0800, 1040, 1042, scoring, adr-0022, sufficiency -->

The original rule missed 1,582 of the 5,600 plays. The second search recovered 476 on 262 recordings. The recount recovered **469 of those 476** on 259 recordings, with a credited file in common every time. Seven passed only with the second search, ten only on recount and 1,096 neither way. This private comparison was planned before search. The share 0.985 [0.974, 0.996] cleared the majority criterion. All 400 targets had a miss and entered the resampling.

<!-- src: 0790, 0794, scoring, 1042 -->

### Where in a window did the play start?

A play’s *phase* is its start modulo 10 s. In both studies the start was uniform from 5 to 15 s. In the public test, phases below 5 s therefore have more lead-in. Each public target has only one phase. Different bins compare different music. Both the second search and the recount move the windows over the same audio. The recount also keeps the first search’s fitted alignments and hit lists fixed.

![Figure 1](figures/figure-1-phase.svg)

**Figure 1.** At 15 s the original rule misses nearly every early start. At 20 s the dips concentrate near boundaries. Each bin combines cuts and fades. Each tick sits at the centre of a bin and shows its lower bound in seconds. A label of 4 means starts from 4 up to, but excluding, 5. The divider separates the two halves. Symbols are spaced within bins for legibility. Public bins hold 14 to 34 plays, two per recording. Search and recount often have similar totals even when different plays pass. Pooling, explained below, also uses a lower threshold.

<!-- src: 0790, 0794, 0850, 0852, sufficiency -->

Among 15 s public cuts the original rule found 2 of 54 starting in the first half and 51 of 63 in the second. How could those first two cuts and two early fades qualify? In each, a whole window outside the label supplied hits. Two plays used hits before second 10 and two at or after second 30. Restricting anchors to the label removed that window in all four. Their timestamps cannot tell us what was audible.

<!-- src: 0852, 1031, fixed-hits -->

## Would two windows do?

Two simpler questions help separate the effect of moving the grid from that of relaxing the decision. What if we ask for only two qualifying windows on the original grid? What if we **pool** the two grids, requiring three windows in total? Pooling sums the qualifying window counts on one fit and takes the union of their winning IDs. An entry can support two windows but counts only once toward the minimum hit count H.

**At the same threshold, two windows imply pooling.** If three original windows qualify, pooling already has them. If exactly two hold at least 240 counted hits between them, one holds at least 120 mutually compatible hits. Even at an end fragment that window intersects at most two shifted windows. At least 60 compatible hits land together. The winning band there must be at least that large. That gives a third window, and the union keeps every original winner.

The argument works for integer H ≥ 9. Five compatible hits split at most two ways leave at least three together. It fails at eight. Put two compatible hits in each half of two nonadjacent original windows and no shifted window qualifies. The recount also implies pooling at any common H because it requires a complete pass on one grid. Neither converse holds. Put 120 compatible hits just before second 5 and 120 at second 5. Pooling has three windows from a single burst. Neither grid alone has three, and the original has only one.

<!-- src: 0790, sufficiency, 1072 -->

This inclusion holds for accepted files across fits and for private credit. The pooled span covers the passing span, preserving positive overlap even after merging. Extending an event can lower IoU. We checked both public scores directly, as well as inclusion on 694 public and 9,318 private measured first-search fits, the latter including controls and absent queries. Neither the proof nor the replay covers later changes to the candidate list.

**Table 2.** Paired plays from a retrospective check. The thresholds are for two windows and pooling respectively. Both public scores agree. The second pair of settings comes from calibration below.

| Plays | Hits | Both | Two only | Pool only | Neither |
|---|---|--:|--:|--:|--:|
| Public 702 | 240 / 240 | 629 | 0 | 1 | 72 |
| Private 4,000 | 240 / 240 | 3,643 | 0 | 4 | 353 |
| Public 702 | 187 / 200 | 647 | 3 | 0 | 52 |
| Private 4,000 | 187 / 200 | 3,770 | 22 | 2 | 206 |

<!-- src: 1070, 1072, sufficiency -->

At 240, two windows recovered all 1,225 private misses with enough hits in too few windows. Pooling added four on four recordings from the 246 below 240. Another 111 had no correct candidate. On the public plays the single addition was a 20 s cut. With unequal thresholds the implication breaks. Two windows can hold just 187 hits and leave pooling short of 200. The private differences now run both ways, mainly on 11 s fades. These counts establish neither equivalence nor a general ranking.

<!-- src: 0794, 1072, sufficiency, scoring -->

## What matching one error count leaves out

### Choosing the thresholds

We left the played recording out of a 262-track index and counted queries where at least one designated relative passed. The 419 calibration queries came from 22 recordings in nine families. Two families supplied 199 queries. Searching twice at 240 gave 108 positives. We took the lowest threshold from 60 through 400 meeting that ceiling for each alternative. We also required a feasible threshold after dropping each family and recomputing the ceiling. The minima ranged from 187 to 216 for pooling and 185 to 214 for two windows.

We calibrated the shifted decision separately and excluded it from selection. The candidates were the original rule at a lower threshold, two windows, pooling with three or four windows, and the span, supported-seconds and gridless rules below. We excluded rules that named a documented relation or unresolved file on separate development queries with the target absent. On 900 previously used plays from 150 recordings, pooling at 200 and two windows at 187 tied at 897. Pooling won the planned tie-break on its margin over the strongest potential error, 85 hits against 72. The gridless rule found 899 but failed eligibility. We fixed the choice before searching the main panel.

<!-- src: 0790, 0791, 0792, 0761, scoring -->

The **registered primary difference** was second search at 240 minus pooling at 200. On 4,000 private plays, one passed only with the second search and 879 only with pooling. That gives **−21.95 percentage points [−22.68, −21.18]**. We resampled all 400 targets with thresholds fixed. Transferring those settings to the public plays gave **−12.54 [−14.39, −10.54]**. Both met the criterion favouring pooling, at most −3 points with the upper limit below zero. This comparison changes both rule and threshold. Lowering pooling from 240 to 200 alone added 125 private plays.

Of the net 878 extra private plays, 558 came at 11 s and 316 at 15 s. Retrospectively dropping those two durations left −0.17 points [−0.33, −0.04] on 2,400 plays. We have no corresponding duration weights for live sets.

<!-- src: 0790, 0794, 0850, 0851, 1042, scoring -->

### How close was a wrong file?

For each rule we subtracted the strongest qualifying hit count among unresolved candidates without an artist or title link from H. Here *qualifying* means meeting the rule’s time requirements. A name can conceal shared audio. A positive margin describes the distance to one extreme in this class, even if a different error has already occurred.

![Figure 2](figures/figure-2-risk.svg)

**Figure 2.** Plays found out of 4,000 and hits short of acceptance on 200 omitted recordings. At zero or below the strongest unresolved file without a name link passes. Searching twice at 240 leaves 43 hits to spare. Recounting at 198 leaves one. Pooling at 200 clears its threshold by four. Only the original three-window rule at 240 is the default.

<!-- src: 0794, 0795, 0931 -->

**Table 3.** Related gives the number of queries naming a relative out of 419. Seen, New and Public count plays out of 900, 4,000 and 702. Margins in hits come from the 200 new omitted recordings and a separate 3,000 previously used ones, excluding two cases explained by names on the latter. A dash indicates a missing comparison.

| Rule, threshold | Related | Seen | New | Public | Margin, new | Margin, 3,000 |
|---|--:|--:|--:|--:|--:|--:|
| three-window, 240 | 105 | 636 | 2,418 | 463 | +43 | +24 |
| three-window, 187 | 107 | 637 | 2,422 | 474 | -10 | - |
| second search, 240 | 108 | 776 | 2,894 | 559 | +43 | +12 |
| shifted decision, 240 | 106 | 778 | 2,897 | 563 | +43 | +20 |
| shifted decision, 198 | 108 | 779 | 2,904 | 575 | +1 | -22 |
| two-window, 240 | 106 | 891 | 3,643 | 629 | +43 | +24 |
| two-window, 187 | 108 | 897 | 3,792 | 650 | -10 | -29 |
| overlapping-window, 240 | 106 | 892 | 3,647 | 630 | +36 | -1 |
| overlapping-window, 200 | 108 | 897 | 3,772 | 647 | -4 | -41 |
| span, 187 | 108 | 599 | 2,399 | 444 | -10 | -29 |
| supported-seconds, 187 | 108 | 753 | 2,798 | 551 | -10 | -29 |
| gridless, 114 | 108 | 899 | 3,877 | 672 | -57 | -91 |

<!-- src: 1072, sufficiency, 0793, 0795 (seen, fresh, margins), 0794 (fresh, three-window 187), 0761 (seen three-window 187: 637), 0851 (public), 0792 (related) -->
<!-- The seen panel's second search is 776 in the evidence replay (0791, 0795) and 777 in the harness of 0712 and 0761; the bundle regenerates 777 (0841). -->

Span and supported-seconds use original-grid winners. They require a span of 15 s or 15 occupied one-second bins measured from the first winner, respectively. Gridless chooses the densest residual band across the fit first, then its busiest 20 s interval, excluding the right edge. All require H hits. Earlier work prefixed silence, moving analysis frames too. That gave 777 seen plays and 109 related queries, distinct from the 776 and 108 here.

The original calibration counted other files outside the designated roles separately. They passed on 61 queries for two searches at 240, 63 for pooling at 200 and 62 for two windows at 187. These queries can overlap the related counts. The older 3,000 omitted recordings used intact excerpts at normal speed. Their margins and those on generated plays differ in both material and design.

<!-- src: 0712, 0761, 0790, 0791, 0792, 0793, scoring -->

### When two versions share a passage

We used the same nine families again. We took 10, 20 and 30 s cuts, clipping to the available shared audio and dropping duplicate lengths. We prefixed 0 to 9 s of silence. At each offset we searched the full index (262 tracks plus 109 files), then omitted the played recording. Where another copy existed, we also omitted just the source file. Each cut, offset and index combination gives one result.

The first panel had six families and 46 cuts, 20 eligible for the third index. The second had three families and 29 cuts, 18 eligible. We counted **each distinct wrong file per result**, including wrong files alongside correct ones. One file can count at many offsets.

<!-- src: 0830, 0831, 0832, scoring -->

**Table 4.** On the first panel, Pairs counts wrong result-file pairs across 1,120 results. Affected counts results with any such file. Correct counts results naming the target where available. On the second panel all rules gave zero wrong pairs across 760 results. The historical second search has no rechecked affected count. Fallback also accepts the default.

| Rule, hits | Pairs | Affected | Correct / 660 | Second panel correct / 470 |
|---|--:|--:|--:|--:|
| Default, 240 | 169 | 149 | 388 | 286 |
| Second search, 240 (historical) | 179 | – | 415 | 306 |
| Shifted decision, 240 | 175 | 155 | 414 | 306 |
| Two windows, 240 | 204 | 184 | 573 | 389 |
| Pooling, 242 with fallback | 204 | 184 | 573 | 389 |
| Pooling, 240 | 204 | 184 | 573 | 390 |
| Pooling, 200 | 258 | 218 | 583 | 390 |
| Two windows, 187 | 281 | 241 | 586 | 392 |

<!-- src: 0832, 0904, 0905, 1040, 1041, 1042, scoring -->

The planned checks prohibited newly wrong cuts in a given index across all offsets, new unrelated passage-file pairs and newly named partners. Added wrong pairs could total at most 2% of results. The second search and shifted decision passed. Two windows at 240 and pooling at 242 with fallback each added 35 pairs and made two 10 s cuts newly wrong in two indexes each. Both failed the first and percentage checks. The latter pooled rule found 3,642 of the 4,000 private plays, distinct from 3,647 at 240.

In a later replay, pooling at 200 retained all 204 wrong pairs and added 54. Two windows at 187 retained all 204 and added 77. All additions over the default were related versions. The errors involved three families. On the first panel’s 230 target-present 10 s results, each of these two rules named a wrong file without naming the target just once. Pooling named both the target and a wrong file on 14 results and two windows on 18. Neither count is a rate for unseen families.

<!-- src: 0831, 0832, 0904, 0905, 0908, 1072, 1042, scoring -->

After seeing the counts we amended the test of family membership. The first panel lacked a separate list, so we used the recorded directions of the development comparisons. Only the role breakdown and dependent checks changed. We compared individual result-file pairs among replayed rules. Adding fallback at 200 or 242 changed no accepted file on these panels. We could not inspect the original indexes, check individual keys against the earlier scorer or replay the separate second search’s additions. There is no corresponding passage result here for the recount at 198.

<!-- src: 1040, 1041, 1042, scoring, sufficiency -->

### How often did new recordings expose a mistake?

Two registered tests used new recordings. First, we searched intact 30 s excerpts with the played recording omitted. Second, we drew one random passage from each of 1,400 recordings with an indexed relative by name, then generated plays of 10, 15 and 20 s. We used shared artist and title keys and version words in names. These clues can miss or misclassify shared audio.

**Table 5.** The first two columns of counts concern 3,000 omitted recordings. We flagged documented relatives and unresolved files, which can include unrecognised copies. Added counts recordings where a rule named a flagged file the default didn’t, even if the default named another file. The last two columns concern the random passages, 4,200 plays per index condition. Here we counted documented relatives and files classified as versions by name. A same-name match alone could qualify a recording for the draw but counted in neither column. Beside target counts plays with a relative alongside the target. With the target absent, Added versions counts plays where a rule named a relative and the default named none.

| Rule, hits | Any flagged file | Added | Beside target | Added versions |
|---|--:|--:|--:|--:|
| Default, 240 | 6 | – | 5 | – |
| Second search, 240 | 7 | 2 | 6 | 0 |
| Shifted decision, 240 | 6 | 0 | 7 | 1 |
| Two windows, 240 | 6 | 0 | 7 | 1 |
| Pooling, 200 | 8 | 3 | 9 | 3 |
| Pooling, 242 with fallback | 6 | 1 | 7 | 1 |

<!-- src: 0920, 0921, 0940, 0941 -->

For additions on intact excerpts, one-sided 95% Clopper–Pearson upper limits were 0.26% for pooling at 200, 0.21% for two searches and 0.10% for the recount, assuming independent recordings. Two recordings had additions only from pooling and one only from searching twice. Two of pooling’s additions looked related by name. One lacked a name link and passed by nine hits. These few differences cannot rank the rules reliably.

Across registered rules the random passages produced a version name on just six recordings. With the target indexed, no rule added a substitution over the default. We planned two comparisons with the target indexed and two with it omitted. Each comparison needed at least five recordings on which either rule added a substitution (target indexed) or a relative (target omitted) over the default. None qualified. We also tried two windows at 187 on both arms as an exploratory comparison. With the target omitted, it named a relative on ten plays in total.

<!-- src: 0920, 0921, 0940, 0941, 0942 -->

## How to repeat the comparisons

Start with the [local-archive recipe](/material/unmixdb-window-test/). It needs a compatible Git checkout, Python 3.11 or later and three UnmixDB archives. The table maps the locally recorded plans to the checks in that recipe.

| Evidence | Question | Program |
|---|---|---|
| Before search, `0850` | Gain over the original, signed comparison with pooling, feasible placements | `unmixdb_window_score.py` |
| Retrospective, `1010` | Which individual plays did both recover? | `public_rescues.py` |
| Retrospective, `1030` | Which hits suffice under A, B and strict C? | `fixed_hit_replay.py` |
| Subsequent check, `1070` | Frozen entries with losses allowed, coverage and paired pooling | `hit_sufficiency.py public` |

The offline run at `1ac54319` passed 34 checks through strict C. We replayed each of the 1,390 measured fits on the grid that produced it. The replay matched the original hit counts, window counts and spans in every case. Only the first grid had an independent report comparison. The subsequent check used the saved run at a later revision. Using the same seed and decoder tests repeatability on these recordings. A complete public checkout still needs verification.

<!-- src: 0850, 1010, 1020, 1021, 1030, 1062, 1070, 1071, 1072, reproduction, methods -->

The [separate kit](/material/#kit) passed 40 checks on locally exported evidence for the original public scores. The site gives the recipe, manifest and digests. The three data files remain withheld. The private audit reproduced selected calculations from saved results, including the signed comparison. It did not repeat calibration or authenticate the labels. Even anonymised hit times recur across renders and might identify a recording. We haven’t tested that inference. Without the private evidence readers cannot replay those decisions.

<!-- src: 0931, 0933, 0934, 1021, 1042, scoring -->

## What this means for a tracklist

On two real public mixes five configurations found the same 31 of 33 positions. The pair-hash engine reported no span under 30 s. A span can bridge a gap. A missed play leaves no span at all. Sonnleitner, Arzt and Widmer [2016, §6] show how scoring whole snippets or just reported spans changes precision and specificity on DJ mixes. Cortès et al. [2022, Table 3] likewise find different recall by matches and by seconds.

<!-- src: 0870, 0871, 0872, prior-work -->

On generated plays a second count recovered 94 of the 96 gains from searching again. Two windows alone recovered almost as many plays as pooling at 240, but relaxed rules also named wrong versions on reused passages. To measure a listener’s gain we need independent timings and exact versions, then correct and wrong names over a whole set. A DJ may bring the same record back later.

Gunfinger offers the recount with `identify --window-rule shifted`. It keeps the original span and counts on the detection, changing confidence. Grouping and later searches can change. With `--playback gaps`, a newly confident match can shorten a gap enough to skip a key-locked play. The default still requires 240 hits in three original windows. Searching twice, pooling and two windows are research comparisons.

<!-- src: 1071, 1072, 1042, adr-0027, adr-0028, adr-0029 -->

Read the [short account](/research/findings/) <span class="draft-mark">Draft</span> or see [how the choice of error measure affects two fingerprinting engines](/research/comparing-fingerprints/) <span class="draft-mark">Draft</span>.

## References

- A. L.-C. Wang (2003). [An Industrial-Strength Audio Search Algorithm](https://swh.princeton.edu/~cuff/ele201/files/Wang03-shazam.pdf). ISMIR, §§2.2–2.3.
- R. Sonnleitner, A. Arzt and G. Widmer (2016). [Landmark-Based Audio Fingerprinting for DJ Mix Monitoring](https://www.jku.at/fileadmin/gruppen/173/Research/187_Paper.pdf). ISMIR, §§5–6, pp. 187–189, Extended Database.
- D. Schwarz and D. Fourer (2018). [UnmixDB: A Dataset for DJ-Mix Information Retrieval](https://zenodo.org/records/1422385/files/schwarz-fourer-ismir2018late-breaking-unmixdb.pdf?download=1). ISMIR Late Breaking, §2 and Figure 1.
- C. Quirante Catalán (2009). [Quality Assessment and Enhancement of an Industrial-Strength Audio Fingerprinting System](https://mtg.upf.edu/static/media/Quirante-Cristian-Master-Thesis-2009.pdf). Master’s thesis, Universitat Pompeu Fabra, §4.2, pp. 39–43.
- G. Cortès et al. (2022). [BAF: An Audio Fingerprinting Dataset for Broadcast Monitoring](https://biblio.ugent.be/publication/8768557/file/01GJMB51H3G84X2P7WSPA7EF99.pdf). ISMIR, §§4.1–4.3, pp. 912–913.
- M. Ayari et al. (2011). [INRIA@TRECVID’2011: Copy Detection & Multimedia Event Detection](https://www-nlpir.nist.gov/projects/tvpubs/tv11.papers/inria.pdf). TRECVID, §§II-H–J, p. 3.
- D. P. W. Ellis, H. Satoh and Z. Chen (2014). [Detecting Proximity from Personal Audio Recordings](https://www.isca-archive.org/interspeech_2014/ellis14_interspeech.pdf). Interspeech, §3.2, PDF p. 3.
