<!-- Seventh website draft. Supplement to the window study. -->

# How we tested window placement

The [window study](/research/short-plays-and-window-placement/) <span class="draft-mark">Draft</span> compares two ways to recover short plays. **Search** accepts the original search or a second search five seconds out of phase. **Recount** accepts the original decision or a new decision on the first search’s retained fits, with the same shift. We call the 702 generated plays the control and the 5,616 later plays the extension. Both use the same 117 UnmixDB targets.

<!-- src: 0850, 1080, 1101 -->

## Previous approaches

Overlapping windows have a long history. Quirante Catalán [2009, §4.2] links partial matches for a candidate across half-overlapping steps. Ellis, Satoh and Chen [2014, §3.2] smooth counts of aligned matches over five seconds to detect proximity. Ayari et al. [2011, §§II-H–J] distinguish finding boundaries after alignment from resubmitting audio shifted by milliseconds to change feature timing. Here we can ask which individual plays a fixed second count recovers without repeating retrieval.

<!-- src: prior-work -->

The source paths below refer to a compatible local checkout. We checked the original replay at `ddaed4f2`. The [offline recipe](/material/unmixdb-window-test/) identifies the later sources for the extension. The [local package procedure](/material/unmixdb-window-test/#run-from-a-local-source-package) records the source separately from the temporary Git commit. The public distribution still needs verification.

Tables S1–S3 report the original matcher (`lines-chains-v2`). Keep three operations separate. Move the counting grid and the hits on each fit stay fixed. Move the search grid and the candidate lines, chains and fits can change. Move the music and even the samples under each analysis frame can change. The optional shifted command does the first of these.

## Building the candidate list

- Profile (`crates/gunfinger-core/src/profile.rs`),
  transform (`crates/gunfinger-core/src/spectrogram.rs`) and
  peaks (`crates/gunfinger-core/src/peaks.rs`). Mono 8 kHz,
  1024-sample Hann window, hop 128. Frame times count from the start
  of the analysis window. Look for local power maxima with a radius
  of 12 frames and 12 bins, starting at bin 5 and stopping before
  500 on the nominal grid. Refine the time and frequency by parabolic
  interpolation in log power. Quantise time in steps of 1/64 frame.
- Pairs (`crates/gunfinger-core/src/hash.rs`). In time order
  take the first two eligible following peaks. Round time and frequency
  differences, requiring 1–63 frames and −63 to +63 bins. Pack 8 bits
  for the quantised anchor bin, 7 for the frequency difference and
  6 for time, 21 bits in all. Above bin 50 the anchor scale uses
  relative steps of 2%.
- Trial speeds (`crates/gunfinger-core/src/speed.rs`). For
  0.92 through 1.08 at steps of 0.004, divide the hop by the ratio,
  and for turntable playback divide the transform size too. Round to
  whole samples, then rescale peak coordinates for the actual hop
  and transform size. At 0.97 the nearest trials are 0.968 and 0.972.
- Lines (`crates/gunfinger-core/src/search/lines.rs`) and
  chains (`crates/gunfinger-core/src/search/chains.rs`).
  Set aside the fullest 1% of posting lists. At a trial speed a hit
  predicts a reference offset. Group pairs by their first peak (the
  anchor). Interpolation can reverse the order of two anchors near a
  boundary. Once v2 advanced to the next window, it could put the
  earlier anchor there too. The adopted v3 assigns each pair directly
  from its anchor time. Keep up to three lines per file per
  window at a trial, each with at least three hits within two frames.
  Join lines within 0.006 in speed if their predictions at the later
  centre differ by at most 4 frames plus 0.004 times the distance
  between centres in frames. Allow up to two intervening windows
  if both lines have at least ten hits. Keep the highest hit sum ending
  at each line. A candidate needs at least two lines.
- Search (`crates/gunfinger-core/src/search.rs`) and
  refinement (`crates/gunfinger-core/src/search/refine.rs`).
  Suppress weaker overlapping candidates of the same file. Refine
  chains with at least ten hits. Use the mode supported by most hits,
  the last strongest line in that mode on a tie, and lines of that
  mode within 0.006 of its speed. Use the hit-weighted least-squares
  slope through their centres or the hit-weighted mean speed below
  three lines or 1,000 frames (16 s) between outer centres. Analyse
  the chain span with up to 10 s of extra audio at either end. After
  refinement, suppress weaker overlapping detections of the same file
  only at similar speeds (ADR 0021).

<!-- src: profile, peaks, hashes, speeds, chains, refine, adr-0001, adr-0008, adr-0021, design, 0850, 1100 -->
<!-- derived: 0.92+12*0.004 = 0.968 -->
<!-- derived: 0.92+13*0.004 = 0.972 -->
<!-- derived: 16*62.5 = 1000 -->

We try 41 speeds in two playback modes, 82 settings including both at normal speed. We anchor the fit at the strongest line’s centre. Refinement uses all posting lists. A hit’s *residual* is its reference time minus the time predicted by the fit. Any passing fit can qualify its file. We cannot recover candidates discarded before export or combine weak fits to reach a threshold.

The writer in `crates/gunfinger-eval/src/ladder_evidence.rs` reconstructs the fit through the strongest line. It cannot reconstruct a reference time clamped at zero. No control fit was clamped. The two private clamps in the scoring audit were below 40 hits. The kit manifest’s floor of three is a separate minimum on detection hits in opportunity rows.

<!-- src: adr-0001, adr-0008, adr-0029, 0850, 1031, 1072, scoring, design -->

The first pass chooses between nearby lines for the same file within each window before linking windows. See [how a delay can change which lines survive](/research/search-timing/) <span class="draft-mark">Draft</span> even when the cue falls in the same part of each window.

### Which hits count?

1. For each fit the writer saves a list if at least 40 hits lie within ±25 reference frames. Count only those within ±24. A hit’s ID is its position in that list. Identical coordinates can represent different entries. IDs have no meaning across fits.
2. The anchor time `q` is the analysis start in nominal frames plus the first peak’s fractional frame divided by fitted speed. Frames start at the hop position. At 62.5 frames per second, use `floor((q + shift) / 625)` with shift 0 or 312.5 frames, without rounding the time. A boundary hit goes to the right. Keep partial windows at both ends.
3. In each window sort by residual. Select the first largest group spanning at most two frames, inclusive. This *band* counts if it has at least three entries. Require at least **240 counted entries across at least three qualifying windows** for the original decision.

The writer and scorer use the same nominal time scale. A second search forms new lines, chains and fits on the shifted grid. A recount shifts only step 2 and repeats step 3. Either grid must pass the complete rule independently. Two bands that won in adjacent windows can now compete. [Move the windows on a measured example](/how-it-works/#windows) to see entries join and leave the count.

<!-- src: 0790, 1030, fixed-hits, sufficiency, counting, adr-0027, adr-0028 -->

### From a fit to a credited play

We took each search’s own passing spans before product merging. In replay, each passing grid emits the interval between its first and last counted anchors. We merge overlapping or touching intervals for the same file. The primary score credits any positive overlap of the exact target with the labelled play. A second score matches at most one event to the one label, requiring the best intersection divided by union (IoU) to reach 0.30. A tie still earns one credit. Other events count as false.

On the control both scores gave Table 1 of the paper, with no false events. Of 14,040 labelled seconds, Original, Search and Recount covered 9,349.47, 10,872.21 and 10,916.83 respectively. Their events extended 73.10, 78.40 and 77.94 seconds outside the labels. Coverage can change on a play that already had credit.

No other file passed on the control. We repeated each query with its target’s fold omitted, leaving 93 or 94 of the 117 files in each of five indexes. No rule named a file in these 702 controls. The strongest other file reached 27 hits in three windows on the first grid and 32 across the searches. This small catalogue gives little opportunity to confuse versions.

<!-- src: 0850, 0851, 0852, 1062, 1071, sufficiency -->

## Original study by duration

We used the source excerpts from UnmixDB sets 044, 222 and 281. These can join the beginning and end of a record at a measure boundary [Schwarz and Fourer 2018, §2]. The same splice occurs in the reference. We inserted each target between passages of one of 24 other excerpts, all kept out of the index. We varied the duration and either cut directly or used linear crossfades over the first and last 3 s of the play. Pitch and tempo fell together.

**Table S1.** Each duration and join tests 117 targets. Original, Search and Recount give total plays found. Search adds a second search to the original. Recount adds a second decision on the first search. Each keeps every original success. The four columns from Both through Neither divide the misses. Strict counts shared recoveries that kept every original in-play winner in the restricted test below.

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

### How sensitive are the intervals?

The observed counts describe the generated files exactly. Our resampling asks what happens if some targets appear more often and others drop out. We add the numerators and denominators across sampled blocks before dividing. A target with more recoveries contributes more to retention. A target with none can still be drawn. We omit draws with a zero denominator.

For a retrospective check we computed the entire empirical distribution of those sums. Start with one way to make (0, 0). For each draw add each possible block’s counts to each running total and sum the multiplicities of identical totals. Order the resulting ratios and take the first reaching 2.5% and 97.5% of the nonempty weight. The exact calculation removes simulation noise from the percentiles. Each interval describes a single comparison, without adjustment for multiple tests. It does not give exact coverage in a population.

Resampling 117 targets gives +11.11 to +16.38 points for Search minus Original, close to the registered +11.11 to +16.24. If we instead draw 24 whole groups defined by the surrounding excerpt, we get +11.50 to +16.00. For Recount minus Search, the observed +0.57 points has ranges of −0.28 to +1.57 by target and −0.38 to +1.72 by group. The two losses came from different groups. Each target has just one surrounding excerpt here, so we cannot separate target and context effects.

<!-- src: 0850, 0851, 1100, 1101, paired -->

## Which hits did we need?

Each of the 96 plays recovered by searching again had one measured first-search fit for the target. We used that same fit throughout three successive retrospective tests on the control. It had to fail originally and pass at the five-second shift, with both the individual span and the merged event credited. Both overlap scores agreed. Neither search had access to the labels.

- **A. Full list.** Select bands again from all reachable hits. **94 of 96** passed. All 94 had enough counted hits originally, in too few windows.
- **B. Inside the play.** Restrict the list to anchors inside the label, endpoints included, and reselect. **94 of 96** still passed.
- **C. Keep every entry.** Require A and B to pass. Freeze just the IDs that won on the original full list *and* fell inside the label. Regroup those alone, requiring every ID to survive. **48 of 96** passed [39.6%, 60.2%].

<!-- src: 1030, 1031, fixed-hits, 1071 -->

For this analysis we resampled all 117 targets. B, the primary test, again gave [94.7%, 100%], supporting a majority here. Neither analysis had an empty draw. Leaving out each surrounding excerpt in turn gave 97.7% to 98.9% for B and 48.9% to 52.2% for C. The interval for strict retention spans half, so a majority remains unresolved.

<!-- src: 1030, 1031, fixed-hits -->

**What if some entries can drop out?** After scoring C, we ran a separate replay on the frozen IDs, allowing losses but no replacements. All 96 reached 240 at the shift. The two search-only fades still lacked a third qualifying window. The other **94 passed and earned credit**, including 46 that lost 1 to 12 entries each. The losses all came from the middle window. It combined parts of two adjacent bands whose residuals together spanned more than two frames. There were 13 ties for the largest band in those cases.

The geometry helps explain agreement between scores. With three qualifying windows on one grid the extreme anchors lie more than 10 s apart. Inside a label of at most 25 s that span already clears 0.30 IoU. We checked credit again after merging.

**What did the unrestricted recount actually select?** On 33 plays A chose exactly the frozen in-play IDs. On 38, including those 33, it chose exactly the full original winning set. Among the 46 with losses, A included every survivor on 45 and selected exactly the survivors on 19. The old entries could suffice even when the unrestricted rule picked a different group.

<!-- src: 1070, 1071, sufficiency, 1031 -->

### Choosing a different shift for each miss

The original plan also asked whether *some* placement could work. With a known target and its in-label anchors, we moved the grid through one period. We split the period at distinct boundary crossings modulo 625 frames, tested each interval at its midpoint and summed its width if any fit passed. Coincident crossings move together. The original calculation rounded the resulting fraction to six decimals. Checking for positive width before rounding changed no decision.

**165 of 239 misses** passed somewhere (0.690 [0.589, 0.796], resampling the 97 targets with misses). This cleared the planned majority criterion. Full lists made the same 165 feasible. They include all fixed recoveries, including both search-only fades, and **63 plays missed by both fixed policies**. At the original placement 166 misses had at least 240 in-label winners but too few windows before event scoring. Requiring two windows on the full fit with event credit recovered exactly those 166 here. Only 164 were feasible on in-label hits with three windows. One feasible miss failed both other tests. The agreement between the two sets of 166 is empirical.

Of the remaining 74, four lacked a retained target and four lacked a measured list. Another 62 fell short of 240 usable in-label entries on every fit. Four reached that raw minimum but never passed. These are limits on retained evidence. Even the restricted tests start from an alignment fitted before we restricted the hits. An in-play anchor needn’t put the whole pair or analysis frame inside the play.

<!-- src: 0850, 0851, 0852, 1031, fixed-hits, sufficiency, 1101, paired -->

## What changed in the extension?

We generated 48 plays per target on the same recordings as the control. We used one passage start per target and rotated speeds of 0.97, 1 and 1.03 across 15, 20 and 25 s plays. Within a target, duration and speed therefore change together. We used two surrounding tracks per target. For each track we pooled its samples from the first and last seven seconds of the target interval. Before applying the linear ramps, we scaled the surrounding track so the root mean square level of those samples matched that of the whole target passage. We tested cuts, 3 s fades, 7 s fades and 7 s fades with the surrounding track raised 6 dB. We moved five seconds of silence from the end to the beginning for the paired start. That kept the musical samples identical but could change the analysis frames. Only moving the counting grid on a fixed fit holds the available hits constant.

**Table S2.** Each join has 1,404 plays. The last row is a subset of the preceding total. The four columns starting at Both partition the original misses. A change of source position, context, level, phase or speed can change the set of recoveries itself.

| Join | Original | Search | Recount | Both | Search only | Recount only | Neither |
|---|--:|--:|--:|--:|--:|--:|--:|
| Cut | 983 | 1,162 | 1,150 | 164 | 15 | 3 | 239 |
| 3 s | 719 | 914 | 901 | 176 | 19 | 6 | 484 |
| 7 s | 401 | 563 | 560 | 150 | 12 | 9 | 832 |
| 7 s +6 dB | 299 | 454 | 451 | 141 | 14 | 11 | 939 |
| All 5,616 | 2,402 | 3,093 | 3,062 | 631 | 60 | 29 | 2,494 |
| Both 7 s | 700 | 1,017 | 1,011 | 291 | 26 | 20 | 1,771 |

We tested two populations, all extension plays and both seven-second fades together. In each population the registered comparison required at least 40 targets with Search gains, a lower 95% retention limit above 90% and a 95% interval for Recount minus Search strictly inside ±2 percentage points. A wrong file or an interval wholly on the failing side would fail the test. Otherwise a missed criterion left the result unresolved. We used positive overlap. Both scores agreed on every play. No other file, false event or omitted-fold name appeared. Search helped on 111 targets overall and 100 on seven-second fades. Recount kept every gain on 69 and 78 respectively. The 60 losses overall involved 42 targets and the 29 gains involved 25. The intervals for retention crossed 90% in both populations, leaving the comparison unresolved.

<!-- src: 1080, 1081, mixing, paired -->

We drew 117 whole targets 10,000 times with replacement, keeping both surrounding tracks with each target. No draw had an empty denominator. Drawing intact context groups would split targets between blocks. Omitting each context in turn left retention between 90.99% and 91.84% overall. This range describes influence. It cannot replace the registered interval.

Pairing the two studies retrospectively, we drew the same target multiplicities in both. Retention changed by −6.60 points [−10.44, −2.66] from control to extension. Several conditions changed together. The difference cannot isolate the effect of longer fades.

Of 691 Search gains, 682 had one measured first fit for the target. We kept the other nine in the denominator. The full recount passed on 631. Restricting the anchors to the label left 622. We tested the frozen winners independently, without requiring the in-label test to pass. Here every success on frozen winners also passed the in-label test. With those winners alone 619 passed, including 253 with losses, again in the middle window. The unrestricted recount included every surviving hit on 242 of those 253 and chose exactly the survivors on 57. Among 366 strict successes, it chose exactly the frozen set on 272. On the combined seven-second fades, the corresponding full, in-label, frozen, strict and identical counts were 291, 286, 284, 162 and 111 out of 317 gains.

<!-- src: 1080, 1081, 1100, 1101, paired -->

### Pairing the starts after scoring

We paired starts by target, duration, context slot and join. Each of the 117 targets contributes 24 blends. Moving five seconds of silence from tail to head delays the same music and exchanges the two grids relative to it. At 8 kHz the delay is 40,000 samples, or 312½ steps of 128 samples. On the 5,616 placements the second search alone differed from the original search at the opposite start on 141 placements in v3. The shifted count alone differed on 202. The saved decisions can’t isolate the cause.

The [paired table](/research/short-plays-and-window-placement/#table-3) <span class="draft-mark">Draft</span> uses the unions. Original found 394 blends only early and 296 only late. Recount filled 343 later starts and 268 earlier ones. Of 1,262 double misses it found 15 early only and 34 late only. The best event at intersection over union of at least 0.30 gave the same decisions as positive overlap. All matched omissions stayed blank.

With Search, 2,737 blends gave the same answer twice. Only 1,511 were successes at both starts. Counting agreement as success would also credit 1,226 double misses.

Resampling whole targets gave central 95% ranges of 630–749 changed answers for Original, 53–90 for Search and 103–154 for Recount. Each draw keeps the observed contexts with their targets. Dropping 12 targets can erase Recount’s advantage over Search in blends found at least once. Its deficit in blends found twice persists under every such deletion and when we drop all targets sharing any one context. These checks measure sensitivity to the recordings we used. They cannot predict the result at another delay.

<!-- src: paired-starts, 1361, profile -->
<!-- derived: 1511+1226 = 2737 -->

### Why the shortest blends failed

Only nine of those 317 gains came from the 936 plays lasting 15 s. Of the 916 plays missed both ways, 661 still had a compatible fitted detection. Of these, 547 lacked both hits and windows, 90 lacked windows alone and 24 lacked hits alone.

We registered a diagnosis after observing the misses. We reran Search on modified signals, using positive overlap. Separately we supplied the true file, turntable speed and time map, analysed from the query origin and counted in-label anchors within 24 frames of that map on both grids. That test bypasses candidate selection. Of 916 mixed signals, 768 had fewer than 240 raw entries and 609 spanned at most ten seconds, with 582 in both groups. That rules out any placement on 795 such lists. Only nine passed at either fixed placement.

**Table S3.** Each cell counts plays found by Search, first among joint misses and then among all plays. For the effect of removing overlap compare the first two rows, starting with the mixture. For the effect of removing fades compare the last two, starting with the faded target alone.

| Signal | Of 916 | Of 936 |
|---|--:|--:|
| Mixture | 0 | 19 |
| Remove overlap inside play | 224 | 244 |
| Faded target alone | 222 | 238 |
| Flat target alone | 568 | 586 |

Removing competing samples from the mixture gained 224 on the misses. Tapering the outer flanks over 250 ms gave the same decisions. Removing the ramps in isolation gained 346 with no losses. Of the 224 successes after removing overlap, 222 also passed with the faded target alone. On all 936, removing overlap gained 225 and lost none against the mixture. Removing the ramps gained 348 and lost none against the isolated faded track.

We required removing overlap to beat both alternatives with positive lower limits, including after tapering. On the misses it gained 23.47 percentage points more than supplying the true map [16.95, 30.32]. The difference against removing ramps in isolation was −13.32 points [−25.05, −1.43]. The second interval contradicts the hypothesis. We resampled targets with paired conditions. The isolated signals repeat across the two context levels. These comparisons cannot assign each miss a single cause.

<!-- src: 1081, 1110, 1111, blends -->

We also tried raising the level during refinement and checking spectral power at the fitted times and frequencies. The [shared-passage tests](/research/shared-passages/#can-we-recover-more-faded-plays-safely) <span class="draft-mark">Draft</span> explain why neither proposal passed.

### How easily can the fit change?

In a separate registered stress test we added noise at different levels without competing music. We selected the closest eligible counts to 240 in the range 210 to 270, requiring three windows. The default selected 69 targets at 20 s and the shifted rule selected 58 at 17 s. The sets overlap. Adding 12 files gained one answer in each group and lost none. Keeping the original first-pass list of excluded hashes removed both changes.

A delay of 5 ms changed 20 of 69 answers at 20 s and 23 of 58 at 17 s. With a random noise grade on each of the 117 targets it changed one and two answers respectively. The selected examples changed more often than the random controls in this design. Neither sample estimates the frequency of changes in ordinary mixes. The rules agreed throughout at 20 s. At 17 s the music occupied only two original windows and the default never passed. These placements preclude ranking the rules.

<!-- src: 1090, 1091, stability -->
<!-- derived: 11+9 = 20 -->
<!-- derived: 9+14 = 23 -->

## A larger private collection

We also generated plays in a drum and bass collection of about 40,600 files. Here *new* means the recording cluster had no previous entry in the query ledger. A file could already have appeared in results. We indexed 400 new targets and left out the clusters of 200 others. Each supplied a 30 s control plus cuts and fades at 11, 15, 20, 22.1, 25, 30 and 44.1 s, again at 0.97 speed between unindexed passages. Of 9,000 queries, recall uses the 5,600 indexed plays, excluding controls. The primary comparison with pooling uses the 4,000 plays lasting up to 25 s.

Private scoring credits a matching file anywhere in the query. Copies belong to the same recording cluster. The original score also allowed separate same-title credits based on frozen listening judgements. Requiring the exact cluster changed no play credit for the audited rules on either population. A known audible partner counts as neither the target nor a mistake. A wrong file can accompany a correct one.

<!-- src: 0790, 0794, 0800, 1040, 1042, scoring, adr-0022, sufficiency -->

The original rule missed 1,582 of the 5,600 plays. The second search recovered 476 on 262 recordings. The recount recovered **469 of those 476** on 259 recordings, with a credited file in common every time. Seven passed only with the second search, ten only on recount and 1,096 neither way. This private comparison was planned before search. The share 0.985 [0.974, 0.996] cleared the majority criterion. All 400 targets had a miss and entered the resampling.

<!-- src: 0790, 0794, scoring, 1042 -->

## Would two windows do?

Two simpler questions help separate the effect of moving the grid from that of relaxing the decision. What if we ask for only two qualifying windows on the original grid? What if we **pool** the two grids, requiring three windows in total? Pooling sums the qualifying window counts on one fit and takes the union of their winning IDs. An entry can support two windows but counts only once toward the minimum hit count H.

**At the same threshold, two windows imply pooling.** If three original windows qualify, pooling already has them. If exactly two hold at least 240 counted hits between them, one holds at least 120 mutually compatible hits. Even at an end fragment that window intersects at most two shifted windows. At least 60 compatible hits land together. The winning band there must be at least that large. That gives a third window, and the union keeps every original winner.

The argument works for integer H ≥ 9. Five compatible hits split at most two ways leave at least three together. It fails at eight. Put two compatible hits in each half of two nonadjacent original windows and no shifted window qualifies. The recount also implies pooling at any common H because it requires a complete pass on one grid. Neither converse holds. Put 120 compatible hits just before second 5 and 120 at second 5. Pooling has three windows from a single burst. Neither grid alone has three, and the original has only one.

<!-- src: 0790, sufficiency, 1072 -->

This inclusion holds for accepted files across fits and for private credit. The pooled span covers the passing span, preserving positive overlap even after merging. Extending an event can lower IoU. We checked both public scores directly, as well as inclusion on 694 public and 9,318 private measured first-search fits, the latter including controls and absent queries. Neither the proof nor the replay covers later changes to the candidate list.

**Table S4.** Paired plays from a retrospective check. The thresholds are for two windows and pooling respectively. Both public scores agree. The second pair of settings comes from calibration below.

| Plays, hits | Both | Two only | Pool only | Neither |
|---|--:|--:|--:|--:|
| Public 702, 240 / 240 | 629 | 0 | 1 | 72 |
| Private 4,000, 240 / 240 | 3,643 | 0 | 4 | 353 |
| Public 702, 187 / 200 | 647 | 3 | 0 | 52 |
| Private 4,000, 187 / 200 | 3,770 | 22 | 2 | 206 |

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

For each rule we subtracted the strongest qualifying hit count among unresolved candidates without an artist or title link from H. Here *qualifying* means meeting the rule’s time requirements. This is a test of name overlap. Later listening on selected pairs showed that even files with no name link can share audio. The margins retain the original classifications. A positive margin describes the distance to one extreme in this class, even if a different error has already occurred.

![Figure 2](figures/figure-2-risk.svg)

**Figure 2.** Plays found out of 4,000 and hits short of acceptance on 200 omitted recordings. At zero or below the strongest unresolved file without a name link passes. Searching twice at 240 leaves 43 hits to spare. Recounting at 198 leaves one. Pooling at 200 clears its threshold by four. Only the original three-window rule at 240 is the default.

<!-- src: 0794, 0795, 0931 -->

**Table S5.** Related gives the number of queries naming a relative out of 419. Seen, New and Public count plays out of 900, 4,000 and 702. Margins in hits come from the 200 new omitted recordings and a separate 3,000 previously used ones, excluding two cases explained by names on the latter. A dash indicates a missing comparison.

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

**Table S6.** On the first panel, Pairs counts wrong result-file pairs across 1,120 results. Affected counts results with any such file. Correct counts results naming the target where available. On the second panel all rules gave zero wrong pairs across 760 results. The historical second search has no rechecked affected count. Fallback also accepts the default.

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

The planned checks prohibited newly wrong cuts in a given index across all offsets, new unrelated passage-file pairs and newly named partners. On each panel separately we allowed at most two added wrong pairs per 100 results. The second search and shifted decision passed. Two windows at 240 and pooling at 242 with fallback each added 35 pairs and made two 10 s cuts newly wrong in two indexes each. The 35 additions on the first panel amount to 3.125 per 100 results. Both rules failed the first and percentage checks. The latter pooled rule found 3,642 of the 4,000 private plays, distinct from 3,647 at 240.

In a later replay, pooling at 200 retained all 204 wrong pairs and added 54. Two windows at 187 retained all 204 and added 77. All additions over the default were related versions. The errors involved three families. On the first panel’s 230 target-present 10 s results, each of these two rules named a wrong file without naming the target just once. Pooling named both the target and a wrong file on 14 results and two windows on 18. Neither count is a rate for unseen families.

<!-- src: 0831, 0832, 0904, 0905, 0908, 1072, 1042, scoring, paired -->

After seeing the counts we amended the test of family membership. The first panel lacked a separate list, so we used the recorded directions of the development comparisons. Only the role breakdown and dependent checks changed. We compared individual result-file pairs among replayed rules. Adding fallback at 200 or 242 changed no accepted file on these panels. We could not inspect the original indexes, check individual keys against the earlier scorer or replay the separate second search’s additions. There is no corresponding passage result here for the recount at 198.

<!-- src: 1040, 1041, 1042, scoring, sufficiency -->

### How often did new recordings expose a mistake?

Two registered tests used new recordings. First, we searched intact 30 s excerpts with the played recording omitted. Second, we drew one random passage from each of 1,400 recordings with an indexed relative by name, then generated plays of 10, 15 and 20 s. We used shared artist and title keys and version words in names. These clues can miss or misclassify shared audio.

**Table S7.** The first two columns of counts concern 3,000 omitted recordings. We flagged documented relatives and unresolved files, which can include unrecognised copies. Added counts recordings where a rule named a flagged file the default didn’t, even if the default named another file. The last two columns concern the random passages, 4,200 plays per index condition. Here we counted documented relatives and files classified as versions by name. A same-name match alone could qualify a recording for the draw but counted in neither column. Beside target counts plays with a relative alongside the target. With the target absent, Added versions counts plays where a rule named a relative and the default named none.

| Rule, hits | Any flagged file | Added | Beside target | Added versions |
|---|--:|--:|--:|--:|
| Default, 240 | 6 | – | 5 | – |
| Second search, 240 | 7 | 2 | 6 | 0 |
| Shifted decision, 240 | 6 | 0 | 7 | 1 |
| Two windows, 240 | 6 | 0 | 7 | 1 |
| Pooling, 200 | 8 | 3 | 9 | 3 |
| Pooling, 242 with fallback | 6 | 1 | 7 | 1 |

<!-- src: 0920, 0921, 0940, 0941 -->

For additions on intact excerpts, one-sided 95% Clopper–Pearson upper limits were 0.26% for pooling at 200, 0.21% for two searches and 0.10% for the recount, assuming independent, comparable recording draws. The recount and default each flagged six recordings and seven recording-file pairs in total. The upper limit for any recount flag was 0.39%. The 0.10% limit applies only to additions in this design. Two recordings had additions only from pooling and one only from searching twice. Two of pooling’s additions looked related by name. One lacked a name link and passed by nine hits. These few differences cannot rank the rules reliably.

Across registered rules the random passages produced a version name on just six recordings. With the target indexed, no rule added a substitution over the default. We planned two comparisons with the target indexed and two with it omitted. Each comparison needed at least five recordings on which either rule added a substitution (target indexed) or a relative (target omitted) over the default. None qualified. We also tried two windows at 187 on both arms as an exploratory comparison. With the target omitted, it named a relative on ten plays in total.

<!-- src: 0920, 0921, 0940, 0941, 0942 -->

### Reading the counts after listening

The [listening audit](/research/shared-passages/#was-the-source-really-absent) <span class="draft-mark">Draft</span> links selected file pairs to the original counts. For the 200 recordings behind Figure 2, one source still had an indexed copy. Table S7 concerns two different samples. A copy remained for one source in the intact excerpts and at least four in the random passages. We’ve left the denominators and intervals with the tests as run.

In S7, one of the second search’s two additions on intact excerpts qualifies for an earlier title credit that hasn’t been applied. The other adds a wrong version to an already affected recording. On the random passages, the shifted rule’s one added version with the source absent was a wrong version by ear. With the source present it appeared beside the correct recording. Counting substitutions alone misses that cost.

<!-- src: 1160, 1162, listening -->

## How to repeat the comparisons

Start with the [local-archive recipe](/material/unmixdb-window-test/). It needs a compatible Git checkout, Python 3.11 or later and three UnmixDB archives. The local plans distinguish what we specified before each search from later checks on saved results.

- **Original study.** `unmixdb_window_score.py` checks the gain over the original, the signed comparison with pooling and feasible placements (plan `0850`).
- **Retrospective checks.** `public_rescues.py` pairs the recoveries (`1010`). `fixed_hit_replay.py` tests A, B and strict C (`1030`). The separate `hit_sufficiency.py public` command allows losses from the frozen set and checks coverage and pooling (`1070`).
- **Extension.** `mixing_score.py` checks both scores and the two registered populations (`1080`). After those results were known, `window_statistics.py` checked which hits won and how the resampling unit affects the intervals (`1100`).

The original v2 offline run at `1ac54319` passed 34 checks through strict C. We replayed each of the 1,390 measured fits on the grid that produced it. The replay matched the original hit counts, window counts and spans in every case. Only the first grid had an independent report comparison. The subsequent check used the saved run at a later revision. Using the same seed and decoder tests repeatability on these recordings. A complete public checkout still needs verification.

<!-- src: 0850, 1010, 1020, 1021, 1030, 1062, 1070, 1071, 1072, 1080, 1100, reproduction, repeat -->

### Repeating the studies after the correction

In the v3 run the historical checks stopped at the paired control margins. Of 239 misses, both methods recovered 94, Search alone two, Recount alone five and neither 138. A separate diagnostic with those counts stopped again at strict retention. One rescue went from keeping 622 of 626 frozen hits to keeping all 724 on the new fit. Control C rose from 48 to 49 of 96 [40.5%, 61.3%]. Both intervals include half. With losses allowed 94 passed and A still matched the frozen set exactly on 33.

In the extension one rescue went from 551 of 551 to 486 of 489. C fell from 366 to 365 of 691 [47.0%, 58.7%]. A matched the frozen set on 271 instead of 272. The second search alone gained a play already found on the first grid. The three principal credit lists stayed unchanged even though 201 first-search lists changed, counting weak detections too.

<!-- src: window-repeat, 1351, 1352, 1353 -->

Use the [version table](/material/unmixdb-window-test/#which-matcher-produced-the-numbers) to choose one checkout for the entire run. For both studies run `python3 -IB scripts/analysis/reproduce_mixing.py --archives-dir work/archives --out work/repeat --jobs 5` from its root with the three local archives and a new output directory. Check `control/versions.json` for the revision and, on v3, the matcher. The corrected offline run passed all 34 versioned control checks and the extension checks. Each version passed its own checks on saved results and failed the other’s. The two failures against the historical expectations stand.

<!-- src: 1354 -->

The [separate kit](/material/#kit) passed 40 checks on locally exported evidence for the original v2 public scores. The site gives the recipe, manifest and digests. The three data files remain withheld. The private audit reproduced selected calculations from saved results, including the signed comparison. It did not repeat calibration or authenticate the labels. Even anonymised hit times recur across renders and might identify a recording. We haven’t tested that inference. Without the private evidence readers cannot replay those decisions.

<!-- src: 0931, 0933, 0934, 1021, 1042, scoring -->

The [extended offline run](/material/unmixdb-window-test/#repeat-both-studies-offline) reproduced the control, all three extension designs and the extension score, then checked the hit sets and intervals. These are local repeats on the same recordings. Use the [results check](/material/unmixdb-window-test/#check-the-paper-against-the-results) to replay the first two tables, the target intervals and the correction. The [paired-start checker](/material/unmixdb-window-test/#check-paired-starts-from-one-run) uses current sources to reconstruct the table and transitions from either run. It excludes the cross-version comparison and sensitivity checks. The runner also omits the window-support audit, separate borderline or blend diagnostics, shared-passage experiments, recovery proposals and listening audit.

<!-- src: 1100, 1101, repeat -->

Return to the [window study](/research/short-plays-and-window-placement/) <span class="draft-mark">Draft</span> for the conclusions and references.
