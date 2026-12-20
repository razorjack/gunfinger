<!--
Second draft, session 154, 2026-12-20 (the first: session 150). Written for
ISMIR (full paper, 6 pages of text plus references). Every number in the text
carries its source in an HTML comment: "src:" names experiment files
(docs/experiments/NNNN-*.md), ADRs (adr-NNNN), the literature notes (lit) or
the design note (design); "derived:" gives a computation from cited numbers.
check_numbers.py in this directory reads these comments and compares
(check.md records the runs). Project names (the ladder, R, L2r, V3, session
and experiment numbers) appear only in comments; claims.md maps them to the
names used here. Length: 5,451 words of prose in the first draft, 4,067 in
this one, besides three tables and two figures (check.md, section 5, gives
the count and its method).
-->

# Short plays and window placement in landmark identification of DJ mixes: matching one error count does not establish equal risk

**Draft, not for circulation.** Authors and affiliations are to be decided.

## Abstract

Identifying the tracks of one's own collection in a DJ mix means coping with speed changes, plays of 15 to 25 seconds, blends and the many related versions of electronic music. We study a peak-pair identifier that searches 82 speed settings and accepts a file at 240 matching hits in 3 windows of 10 s. On generated short plays, most misses already hold enough hits and fail only the window count: 69% of the misses on a public dataset pass at another placement of the windows, and on new private recordings a second decision on the same hits, with the windows shifted by 5 s, makes 98.5% of the rescues of a full second search. A rule of overlapping windows, matched to the second search's count of related versions named on one panel, finds 22 points more plays of 11 to 25 s, but the equal count did not establish equal risk elsewhere. On 3,000 new excerpts whose recordings were left out of the index, it added a file beyond the three-window rule on 3 recordings, the second search on 2 (registered; 3 discordant recordings). In an exploratory test on shared passages, two relaxed rules near the default threshold named related versions on two 10 s passages that the three-window rule and the second search did not. Each claim states its support, and an offline program recomputes the central private tables from an evidence bundle.

<!-- src: 0794, 0795, 0851, 0790, 0905, 0921, 0931, design. 82 settings: design. 69%: 0851. 98.5%: 0795 (0.985 in 0794). 22 points: 0794 (-21.95). 3,000 and 3 against 2: 0921. -->

## 1. Introduction

In a DJ mix the speed of a record changes by a few percent, by resampling or with key lock; a track may play for 15 to 25 seconds between two others; tracks overlap during blends; and electronic music keeps many related versions of a track that share long passages, so the strongest wrong answer to a fingerprint search [Wang 2003] is often a version of the right track [Sonnleitner 2017].

<!-- src: lit, 0712 (plays of 15 to 25 s). Sonnleitner 2017, p. 75: high-scoring false positives mostly confused versions, long electronic remixes. -->

We study one practical case: a user indexes their own collection and wants each mix's tracklist, with confident names only. The identifier is a landmark search in the style of Wang [2003] that searches many speed ratios and accepts a file at 240 matching hits in at least 3 windows of 10 s of query time. On three real development mixes it credits all 40 referenced tracklist lines (an exploratory reading of seen mixes). On generated plays of 15 to 25 s it finds 636 of 900.

<!-- src: 0713 (40 lines; 0 uncredited), 0712 (636 of 900), adr-0008 (240 in 3 windows) -->

This paper makes three points.

1. **Short plays are lost to where the windows fall, not to weak evidence.** With the hits held fixed, most missed short plays fail only the window count, their recall follows their phase against the 10 s grid, and a second decision on the same hits makes most of the rescues of a full second search on new private recordings (registered); on public recordings the placement share and the second search's gain are registered and the shifted decision is descriptive.
2. **Matching rules on one kind of error is not enough.** Rules that ask for fewer windows, matched in the related versions they name on one panel, found many more short plays, but the matched count did not predict their errors on absent recordings or on short shared passages.
3. **Each claim states its kind of support:** registered on new private recordings, public with a recipe, or exploratory on seen data.

## 2. Related work

Wang [2003] pairs spectral peaks into hashes and votes for a common time offset. Fenet et al. [2011] use constant-Q peak pairs for robustness to pitch shifts and vote over 12 successive overlapping frames with a threshold of 6. A patent application on DJ mix processing describes 6 s blocks with 3 s of overlap [Brenner et al. 2019]. Overlapping blocks are thus not new; we add a measurement, with the hits held fixed, of how much of the loss on short plays is placement.

<!-- src: lit (Fenet 2011: 12 frames, vote threshold 6; P5: 6 s blocks with 3 s overlap) -->

Six and Leman [2014] hash triplets of constant-Q event points by ratios that a change of speed leaves unchanged; Six [2021] describes a later version. Sonnleitner, Arzt and Widmer [2016] evaluated three systems on real DJ mixes of the JKU Mixotic set and report accuracies (correct referenced seconds) of 0.637, 0.360 and 0.876 for Audfprint, Panako 1.4 and their quad-based system [Sonnleitner and Widmer 2014, 2016; not checked against the source for this draft]. Sonnleitner [2017] observes that high-scoring false positives on DJ mixes are mostly confused versions of a song, which motivates counting related versions as a separate error. For embedding-based identification, Araz et al. [2026] report that aligning clean 10 s queries to the reference grid with the known offset raised exact-track top-1 accuracy from 92.7% to 99.9%. UnmixDB [Schwarz and Fourer 2018; not checked against the source for this draft] provides generated mixes of public tracks with known placements; Raveform [Kim et al. 2026] annotates real mixes, of which 342 are fully identified; their audio must be obtained separately.

<!-- src: lit (Sonnleitner 2016: 0.637, 0.360, 0.876; Araz 2026: 92.7% to 99.9%; Raveform: 342 mixes) -->

## 3. Method

### 3.1 The pair-hash engine

Peaks are two-dimensional local maxima of the log-power short-time Fourier transform at 8 kHz (Hann window of 1024 samples, hop 128). Each peak is paired with the next two peaks within 63 frames and 63 bins into a 21-bit hash. The query is analysed at 41 speed ratios from 0.92 to 1.08 in steps of 0.4%, each by scaling the STFT's window and hop, and at 41 more settings that model key-locked playback: 82 settings in all. Within each 10 s window of query time, hits of one file whose offsets agree within 2 frames form a line; lines of successive windows are chained, and the chain's slope gives the speed. A second pass analyses each candidate again at its fitted speed and counts its hits in each window, keeping each window's densest run of offset deviations within 2 frames; a window counts when it holds at least 3 such hits. The default **three-window rule** accepts a file at 240 counted hits in at least 3 counted windows. Windows start at fixed multiples of 10 s of query time: the *grid*.

<!-- src: adr-0001 (8 kHz, Hann 1024, hop 128; fan-out 2; 63 frames, 63 bins; 21 bits; 41 rungs 0.92 to 1.08, 0.4%; lines within 2 frames), adr-0008 (second pass; 240 in 3 windows), 0790 (counted hits: densest run within 2 frames, a window counting at 3), design (82 rungs) -->

A registered ablation on 120 new recordings shows each part needed for some material: a single speed setting finds none of the plays at -3% or further from the original speed, no key-locked settings lose 341 of 358 key-locked plays, and the second pass adds 2.7 points [2.0, 3.5] of all plays, nearly all under a pitch ride or a blend.

<!-- src: 0891 (single rung: none at -3% or beyond), 0893 (341 of 358; 2.7 points [2.0, 3.5]; 120 recordings) -->

### 3.2 Window rules compared

All rules below are computed from the same search's saved hits, except the second search.

| Rule | Accepts a file when | Searches |
|---|---|--:|
| three-window | H counted hits in 3 windows of one grid | 1 |
| second search | either of two searches, the second with windows starting 5 s later, passes the three-window rule | 2 |
| shifted decision | the three-window rule passes on the first search's hits with window boundaries at 0, 10, 20 s or at 5, 15, 25 s (the first, partial window included) | 1 |
| two-window | H counted hits in 2 windows | 1 |
| overlapping-window | with windows every 5 s, 3 counted windows holding H distinct hits | 1 |
| span | H counted hits whose first and last lie 15 s or more apart | 1 |
| supported-seconds | H counted hits in 15 or more distinct whole seconds | 1 |
| gridless | the densest 2-frame band of offsets over all hits is found first; H of its hits within some 20 s | 1 |

<!-- src: 0790 (rule table; 5 s; 15 s; 2 frames; 20 s) -->

## 4. Experimental protocol

**Collection and queries.** The private collection holds about 40,600 drum and bass files (40,666 indexed records), grouped into clusters of identical recordings and families of related versions. A query is an intact 30 s excerpt of a recording, or a *play* of it at -3% speed between two passages of an unindexed recording, with hard cuts or 3 s crossfades, starting 5 s plus a uniform 0 to 10 s into the query.

<!-- src: 0800 (about 40,600 files), 0873 (40,666 records), 0790 (conditions, -3%, 3 s, 5 s plus 0-10 s) -->

**New recordings.** A ledger records every recording ever used as a query, and registered panels draw only clusters new to it. The main registered panel holds 400 present and 200 absent recordings (absent: the recording's whole cluster is left out of the index), 15 conditions and 9,000 queries, including plays of 11.0, 15, 20, 22.1 and 25 s.

<!-- src: 0790, 0794 (400, 200, 15 conditions, 9,000 queries) -->

**Errors.** Each confident name is classed as the exact recording or its cluster, a same-title credit, a verified relation (a listening verdict), unresolved with a measured shared passage or a shared artist or title, or unresolved with neither: *unresolved without a name link*, a rule on file names, not a judgement that the files are unrelated. Classes come from frozen snapshots of the verdict, same-title and cluster files.

<!-- src: 0801 (classes), 0790 (frozen snapshot) -->

**The related-version count.** For each rule and threshold we count the queries of a shared-material panel on which the rule names a related version (a role the panel's design assigns): 419 queries of 22 recordings in 9 families, in an index of 262 tracks with the played recording left out. Two families hold 199 of the 419 queries. Rules are matched by moving their threshold H until they name no more related versions than their comparator.

<!-- src: 0792 (419, 22, 9, 262; roles from the panels' design; 199 of 419 in 0761), 0790 (matching) -->

**Registration and intervals.** *Registered before the search*: panel, primary comparison, reading and scoring program committed before any scored query was searched (the fresh panel, the 3,000 new absent recordings, the public window test, the earlier second-search panel's present arm, the ablation). *Registered before rescoring*: committed before saved reports were rescored at new thresholds (the matched threshold of Section 5.2, the engine comparison). Differences are paired by play; intervals are 95% percentile intervals from 10,000 resamplings of recordings. Replayed at its own grid, each saved candidate reproduces its search's hits, windows and span (0 of 20,910 differ).

<!-- src: 0790, 0794 (0 of 20,910; 10,000 resamplings), 0920, 0921, 0711, 0760, 0740, 0850, 0890 -->

**Public material.** UnmixDB's open half (sets 044, 222 and 281; the other half is kept unsearched) supplies 117 played excerpts as targets and 24 unplayed excerpts as surroundings. Each target becomes plays of 15, 20 and 25 s at -3% between passages of a surroundings excerpt, cut or crossfaded, at one continuous phase per target: 702 queries, searched with the targets indexed. No threshold is chosen on these plays.

<!-- src: 0850, 0851 (117, 24, 702) -->

## 5. Results

### 5.1 Most missed short plays hold enough hits

On the fresh panel the three-window rule misses 1,582 of 5,600 plays. Of these, 1,225 hold 240 hits or more in fewer than 3 windows, 246 hold fewer than 240 hits and 111 have no candidate of the right file. On the public plays, each miss was replayed on its own saved hits at every start of a continuous grid: 165 of 239 misses pass at some start (placement), 74 at none (evidence), a share of 0.690 [0.589, 0.796] over 97 recordings, above the registered bar of one half.

<!-- src: 0794 (1,582; 1,225; 246; 111; 5,600), 0851 (165, 74, 239, 0.690 [0.589, 0.796]), 0852 (97 recordings) -->

Recall follows the play's phase against the grid (Figure 1, Table 1). A 15 s play that starts in the first half of a window lies within two windows; with hard cuts the three-window rule then finds 2 of 54 public plays, against 51 of 63 when the play reaches a third window. Integrated over a continuous start, the three-window rule finds 4,016.5 of the 5,600 fresh plays with one grid and 4,490.4 with either of two grids 5 s apart, close to the ten integer starts (4,011.2 and 4,486.0). The effect shrinks with length: at 25 s the public gain of a second placement is +1.28 points [0.00, +2.99].

<!-- src: 0852 (2 of 54; 51 of 63), 0794 (4,016.5; 4,490.4; 4,011.2; 4,486.0; 5,600), 0851 (+1.28 [0.00, +2.99]) -->

![Figure 1](figures/figure-1-phase.svg)

**Figure 1.** Share of generated plays found against the play's start within the 10 s window, for plays of 15 s (top) and 20 s (bottom), cut and faded pooled; left, 400 new private recordings (about 80 plays per second of phase); right, UnmixDB's open half (14 to 34 plays per second, the start floored to whole seconds). The three-window rule's recall falls where the play covers too few windows, and a second placement of the windows, by a second search or on the same hits (the two curves nearly coincide), raises it near that trough, more for hard cuts than for fades (Table 1). Within each public recording the cut and faded plays share a phase. The overlapping-window curve (at its matched threshold of 200) says nothing about that rule's errors (Figure 2).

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

A second search, run on the query delayed by 5 s of silence, raises the three-window rule from 636 to 777 of 900 plays of 15 to 25 s on 150 new private recordings, losing none (registered before the search). A threshold lowered from 240 to 187, which names about as many related versions (107 against 109), finds 637; the difference is +15.6 points [+13.3, +17.8] (registered before rescoring). On the public plays the second search gains +13.68 points [+11.11, +16.24] (559 against 463 of 702, none lost), registered.

<!-- src: 0712 (636 to 777; 0 lost; 150 recordings), 0761 (637; 107 against 109; +15.6 [+13.3, +17.8]), 0851 (+13.68 [+11.11, +16.24]; 559, 463, 702) -->

Most of the gain needs no new evidence. On the fresh panel the second search rescues 476 of the plays the three-window rule misses; 469 of them pass the shifted decision on the first search's unchanged hits and 7 need the second search's own hits. The share made on unchanged evidence is 0.985 [0.974, 0.996] over 400 recordings (262 have a rescue), its lower end above the registered bar of one half. Analysed after the primary comparison, the shifted decision alone finds 2,897 of the 4,000 fresh plays of 11 to 25 s against the second search's 2,894, with one search; at the collection's size it adds no search time that timing runs resolve on a 56-minute mix, where the second search takes 1.66 to 1.76 times as long, decoding included (shared machine, indicative). Candidates that a search's own suppression dropped are not in the saved evidence.

<!-- src: 0794 (476; 469; 7; 0.985 [0.974, 0.996]; 400 recordings, 262 with a rescue), 0908 (2,897 against 2,894; 4,000), 0909 (1.66-1.76), 0907 (within the spread), 0812 (56-minute mix), 0790 (suppressed candidates not saved) -->

### 5.3 Rules of fewer windows at an equal related-version count

We registered the second search at 240 against the best one-search rule matched to its related-version count (108 of 419), chosen on seen plays: the overlapping-window rule at 200 hits. On 4,000 fresh plays of 11.0 to 25 s from 400 recordings, the second search finds 2,894 and the overlapping-window rule 3,772: a difference of -21.95 points [-22.68, -21.18], favouring the alternative; 558 of its extra plays are of 11.0 s, and over 15 to 25 s alone it leads by 10.0 points. On the public plays, at the same transferred thresholds, the difference is -12.54 points [-14.39, -10.54] (559 against 647).

<!-- src: 0790 (108; chosen on seen plays), 0794 (2,894; 3,772; -21.95 [-22.68, -21.18]; 558; 316; 4,000; 400), 0851 (-12.54 [-14.39, -10.54]; 559, 647) -->

The matched rules pay elsewhere (Figure 2, Tables 2 and 3). On the fresh panel's 200 absent recordings (analysed after the primary comparison), the second search keeps a margin of 43 hits over the strongest unresolved file without a name link, and every matched one-search rule except the shifted decision (1 hit above) names it or another file, at margins of -4 to -10 hits and -57 for the gridless rule. On 3,000 further intact 30 s excerpts of recordings new to the ledger and left out of the index, registered before the search, the overlapping-window rule at 200 adds a file of another recording beyond the three-window rule on 3 recordings, the second search on 2 (2 named only by the overlapping-window rule, 1 only by the second search), and the shifted decision on none (one-sided 95% bounds 0.26%, 0.21% and 0.10% of recordings). By file name, two of the three are versions of the played track and one has no name link (9 hits above the threshold). The difference rests on three discordant recordings and has no estimated size. At 242 with the three-window rule as fallback, a setting chosen on seen recordings, the overlapping-window rule adds one such file, a remaster of the played track.

<!-- src: 0794 (200; 197; 204; +43; +1; -4 to -10; -57), 0921 (3,000; 3 against 2; 2 and 1 discordant; 0; bounds 0.26%, 0.21%, 0.10%; d1 2, d2 1, margin -9; 242: 1, a 2021 remaster), 0923 (a direction, not a size), 0903 (242 chosen on session 135's recordings) -->

![Figure 2](figures/figure-2-risk.svg)

**Figure 2.** Plays of 11 to 25 s found on the fresh panel against the margin on its 200 recordings left out of the index: the threshold minus the hits of the single strongest unresolved candidate without a file-name link, counted as each rule counts. Squares are thresholds chosen under the ceiling of 108 related queries of 419 (they name 107 or 108; Table 2); at zero or below the rule names that candidate. A positive margin says nothing about errors of other classes or about how often a rule errs.

<!-- src: 0794 (200 absent; margins; 4,000 plays), 0795 (105-108 related, matched), 0931 (strongest files recomputed from the bundle). Points: figures/figure-2-points.json. -->

**Table 2.** Window rules of the pair-hash engine. Related: queries of 419 naming a related version. Plays found: seen (900 plays, 150 recordings), fresh (4,000 plays of 11.0-25 s, 400 recordings), public (702 plays, 117 recordings). Margin: threshold minus the hits of the strongest unresolved file without a name link, on the fresh panel's 200 absent recordings and on 3,000 previously used ones (two detections explained by their file names left out); negative means that file is named. A dash: not reported.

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

<!-- src: 0795 (seen, fresh, margins), 0794 (fresh, three-window 187), 0761 (seen three-window 187: 637), 0851 (public), 0792 (related) -->
<!-- The seen panel's second search is 776 in the evidence replay (0791, 0795) and 777 in the harness of 0712 and 0761; the bundle regenerates 777 (0841). -->

At 240 the two-window rule names 106 related queries, keeps margins at least as wide as the second search's and finds 3,643 fresh plays. In a separate exploratory test we ran it, with the overlapping-window rule at 242 or the three-window rule, on previously used passages that two recordings share, each cut placed after 0 to 9 s of silence to start at ten whole-second offsets (criteria prespecified before the run; the overlapping-window rule at 200 was not run). On the first shared panel (1,120 results) the three-window rule gives 169 wrong result-file pairs, the second search 179, the shifted decision 175, and the two relaxed rules 204, all related versions. They make two 10 s cuts wrong, each in two indexes, that neither the three-window rule nor the second search names at any offset: a 10 s passage that does not start on a border spans 2 windows of each grid. They fail the prespecified criteria, although they find 573 true plays of 660 against 388. On the second shared panel (760 results) no rule names a wrong file.

<!-- src: 0795 (two-window 240: 106), 0908 (3,643), 0905 (1,120; 169; 179; 175; 204; 35; fire-2 and fire-6 10 s cuts in two indexes; 0-9 s of silence; 2 windows; 573, 388, 660; 760 results), 0904 (registered), 0909 (V3 at 200 not run on shared panels) -->

A registered test on passages drawn at random did not reach this error. On 1,400 new recordings that each have a related version in the collection by name, random passages of 10 to 20 s at a continuous placement led a rule to name the related version on only 6 recordings, and no rule made a play newly wrong while the played recording was indexed (0 of 4,200 plays for every rule). With the played recording left out, the rules added 0 to 3 plays with a related version named over the three-window rule. Every registered comparison stayed below its floor of 5 recordings, so the draw neither repeats nor refutes the shared-passage result, which rests on the seen panels (Table 3, last two rows).

<!-- src: 0940 (1,400 recordings; 10-20 s; floor of 5 recordings), 0941 (6 recordings; 0 of 4,200; 0-3 plays), 0942 (not tested) -->

**Table 3.** The evidence for the second point, by material and kind of support. Each cell gives the rule's threshold in brackets, since the tests did not all use the matched thresholds; 242 is the overlapping-window rule at 242 or the three-window rule. Rows: related queries; margin (hits); recordings named beyond the three-window rule; wrong result-file pairs.

| Material | Support | second search | shifted decision | overlapping-window | two-window |
|---|---|--:|--:|--:|--:|
| shared-material panel, 419 queries | seen; the matching | 108 (240) | 108 (198) | 108 (200) | 108 (187) |
| 200 new recordings left out of the index | registered panel, analysed after | +43 (240) | +1 (198) | -4 (200) | -10 (187) |
| 3,000 new recordings left out of the index | registered | 2 (240) | 0 (240) | 3 (200) | 0 (240) |
| shared passages, 1,120 results (three-window: 169) | exploratory; criteria prespecified | 179 (240) | 175 (240) | 204 (242) | 204 (240) |
| random passages of 1,400 new recordings with an indexed relative, played recording left out: plays with a related version named beyond the three-window rule, of 4,200 | registered; below its floor, not a test of shared passages | 0 (240) | 1 (240) | 3 (200) | 1 (240) |

<!-- src: 0795 (108 at 240, 198, 200 and 187), 0794 (+43, +1, -4, -10), 0921 (2, 0, 3, 0; thresholds 240, 200), 0905 (1,120; 169; 179; 175; 204; 242) -->
<!-- src: 0941 (absent arm, plays newly over the three-window rule: 0, 1, 3, 1; 4,200 plays; 1,400 recordings) -->

A registered ablation on 120 other new recordings reads the window condition from the other side. Dropping the condition, at a threshold that names as many related versions as the three-window rule (105), finds 118 of 120 plays of 15 s against 49; neither produces a confident false name on its 80 absent recordings (a bound near 3.75% per recording), and on 28 seen recordings with an indexed relative they name 14 and 16 unresolved recording-file pairs, the two added ones relatives of the surrounding recording. That panel shows no protection from the window condition; the shared-passage test shows one on two 10 s passages. They measure different errors.

<!-- src: 0891 (118 of 120 against 49; 120 recordings), 0892 (80 absent; 3.75%; 105; two pairs of the surroundings), 0893 (shows no protection; 14 against 16; 28 seen relatives), 0905 -->

On the matching panel a related version that reaches 240 hits nearly always does so in 3 windows, so relaxing the windows at 240 costs one related query or none (105 to 106); that panel scores each query at one placement, the offset test at ten. We infer, without a test, that this is why the count missed the errors above. Margins from a small absent panel are fragile too: 72 to 85 hits for the matched one-search rules but the gridless one on 120 absent recordings, all negative on 3,000 (the panels also differ in query design).

<!-- src: 0792 (105 to 106; inference), 0905 (ten offsets), 0793 (72-85 on 120; negative on 3,000) -->

### 5.4 Two engines under the same error ceilings

The same dependence holds between engines. A second identifier written from the speed-invariant triplet hashes of Six and Leman [2014] and Six [2021] finds 739 of 1,080 private 30 s excerpts at its own threshold against the pair-hash engine's 621 (+10.9 points [+7.8, +14.1]). With the pair-hash engine lowered to the triplet engine's related-version count (181 of 419) the difference is -2.2 points [-5.8, +1.5], but at that threshold the pair-hash engine names 6 unresolved recording-file pairs on 8,540 absent queries against 3. With thresholds chosen on development recordings to meet ceilings on both risks per hour of audio, and read on other recordings, the pair-hash engine leads at 30 s at the most lenient ceiling (-9.5 points [-12.7, -5.8], 2,200 excerpts of 307 recordings, intervals over recording families), with achieved rates on the test side of 3.51 against 2.17 related and 0.255 against 0.490 other wrong names per hour, within the prespecified tolerances; at 60 s the difference lies within five points (-0.2 [-2.8, +4.7]). In a secondary analysis the triplet engine leads under pitch rides. The reading is retrospective, and the pooled 30 s result depends on the mix of recipes (post hoc, +1.7 points without the conditions that skip, cue or loop).

<!-- src: 0741 (739, 621, 1,080; +10.9 [+7.8, +14.1]; 181; -2.2 [-5.8, +1.5]), 0742 (6 against 3; 8,540), 0802 (-9.5 [-12.7, -5.8]; 2,200; 307; 3.51, 2.17, 0.255, 0.490; -0.2 [-2.8, +4.7], within 5 points), 0803 (pitch rides; +1.7 post hoc), 0801 (families; tolerances) -->

## 6. Limitations

**Generated plays.** Every short play in Sections 5.1 to 5.3 is generated: a passage at -3% between passages of another recording, with hard cuts or 3 s linear crossfades. Real short plays have longer blends, effects and drift, and their phase need not be uniform. On two real public mixes ("Break the Mixter" Vol. 1 and "Toucan Music presents 2010", 33 positions, 2 h 13 min), five configurations of both engines name the same 31 positions with no wrong name, and three name no file of the private collection of 40,666 records indexed around them; but the pair-hash engine detects no span under 30 s there, and the private development mixes are fully credited. Whether the effect matters in real mixes is not shown.

<!-- src: 0790, 0713, 0871 (31 of 33; 0 wrong; five systems), 0870 (2 h 13 min), 0873 (40,666; three configurations; 0 named), 0872 (no span under 30 s) -->

**Seen data.** The related-version count rests on 419 queries of 9 families, seen many times; Table 3 gives the second point's support by material.

<!-- src: 0792 -->

**Labels.** The class without a name link is a name rule, and the related role on the matching panel comes from its design. A blind listening sample of the strongest wrong names (58 questions) is prepared but not yet answered.

<!-- src: 0801, 0804 (58 questions) -->

**One style, one engine.** The collection is drum and bass, and the window effect is measured for one engine's rule. Kept material (UnmixDB's other half, kept public mixes, the JKU Mixotic set) has not been searched; it is reserved for one final test with everything frozen.

<!-- src: 0850, 0870 -->

## 7. Reproducibility

- **Public and rerunnable.** The UnmixDB window test has a recipe: archive digests, a seeded generator, the searches and the scorer. Three regenerations on one machine and FFmpeg build gave identical files (843 of 843 digests); another decoder build may differ in the last bits. The runs export into the public part of the evidence format, whose offline check passes 40 of 40 comparisons from an empty directory.
- **Private, with an evidence bundle (release undecided).** The collection's audio, peaks and hashes would let a third party test whether a recording is in the collection. The bundle holds instead opaque identifiers of the recordings and candidates, the candidates' hits, windows, speed, span and class, and for 28,950 candidates the timed hits behind them (15.5 million hits; 237.2 MB in all). An offline program using only the Python standard library recomputes from it the published counts of the fresh panel, the 3,000 seen absent recordings, the earlier second-search test, the public window test and the engine comparison's budget readings, and checks each against the published value: 388 of 388 comparisons pass. It does not cover the 3,000 new absent recordings or the shared-passage test. The fresh panel's intervals resample private keys in a sorted order that opaque identifiers do not keep, so they are reproduced only within 0.10 points (for the primary difference, -21.95 [-22.70, -21.20] in the identifiers' order).
- **What the timed hits disclose.** Between two renders of one passage, a median of 97.6% to 99.1% of a query's hit times repeat within one frame, against 36% to 40% for another recording's play at the same length, so timed hits form a pattern specific to the recording. We infer, untested, that the pattern may reveal to someone holding a recording and the open engine that a recording represented among the saved matches is in the collection. Whether private timed hits are released, coarsened or withheld is undecided; without them the fresh panel's replayed rules cannot be recomputed.
- **Not released.** Recording names and paths, and the key that maps identifiers to paths.

<!-- src: 0854 (843 of 843; three runs; one build), 0934 (40 of 40; empty directory), 0870, 0874, 0930, 0931 (388 of 388; 0.10 points; -21.95 [-22.70, -21.20]), 0933 (28,950; 15.5 million; 237.2 MB; medians 0.976-0.991; 0.36-0.40; an inference, not tested) -->
<!-- derived: 0.976*100 = 97.6 -->
<!-- derived: 0.991*100 = 99.1 -->
<!-- derived: 0.36*100 = 36 -->
<!-- derived: 0.40*100 = 40 -->

## 8. Conclusion

For a landmark identifier that counts hits in fixed windows of 10 s, most missed short plays are lost to where the windows fall, and a second decision on the same hits makes most of a second search's rescues with one search. Rules that relax the windows find far more short plays at an equal count of related versions on one panel, but at that count one of them added wrong files on new absent recordings (a registered observation of direction), and at or near the default threshold two of them named related versions on short shared passages (exploratory). Comparisons of rules, and of engines, need the risk measured on each kind of error the rule can change, on material that holds such errors.

<!-- src: 0794, 0921, 0905, 0908 -->

## References

Checked against the source (literature notes of 2026-12-17, or read in full for the project):

- A. L.-C. Wang. An industrial-strength audio search algorithm. ISMIR 2003.
- S. Fenet, G. Richard and Y. Grenier. A scalable audio fingerprint method with robustness to pitch-shifting. ISMIR 2011.
- J. Six and M. Leman. Panako: a scalable acoustic fingerprinting system handling time-scale and pitch modification. ISMIR 2014.
- J. Six. Panako 2.0: updates for an acoustic fingerprinting system. ISMIR late-breaking demo, 2021.
- R. Sonnleitner, A. Arzt and G. Widmer. Landmark-based audio fingerprinting for DJ mix monitoring. ISMIR 2016.
- R. Sonnleitner. Audio identification via fingerprinting: achieving robustness to severe signal modifications. PhD thesis, JKU Linz, 2017.
- R. O. Araz, J. Serrà, Y. Mitsufuji, X. Serra and D. Bogdanov. Unified music identification for tracks and versions. ISMIR 2026 (manuscript).
- V. Brenner, S. White, R. Wigley, M. Nenezic and J. J. Hung. Media content processing techniques using fingerprinting and heuristics. US 2019/0272834 A1, 2019.
- T. Kim, J. Kim, H. Kim and J. Nam. Raveform: a dataset of metrical and functional structure annotations for EDM tracks in DJ mixes. TISMIR 9(1), 2026.

Not checked against the source for this draft (to be read before submission):

- D. Schwarz and D. Fourer. UnmixDB: a dataset for DJ-mix information retrieval. ISMIR late-breaking demo, 2018.
- R. Sonnleitner and G. Widmer. Quad-based audio fingerprinting robust to time and frequency scaling. DAFx 2014.
- R. Sonnleitner and G. Widmer. Robust quad-based audio fingerprinting. IEEE/ACM TASLP 24, 2016.

## Figures

Drawn by `figures/draw.py` (matplotlib, in a virtual environment; versions in its header) from `docs/experiments/data/0794-window-rules-figure.json`, `docs/experiments/data/0851-unmixdb-window-plays.json` and the bundle check's recomputed values (Figure 2's points are written to `figures/figure-2-points.json`). A figure of the engines' risk curves (`docs/experiments/data/0803-risk-curves.json`) is left out with Section 5.4's cut.
