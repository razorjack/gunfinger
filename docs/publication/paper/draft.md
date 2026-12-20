<!--
First draft, session 150, 2026-12-20. Written for ISMIR (full paper, 6 pages
of text plus references). Every number in the text carries its source in an
HTML comment: "src:" names experiment files (docs/experiments/NNNN-*.md),
ADRs (adr-NNNN), the literature notes (lit) or the design note (design);
"derived:" gives a computation from cited numbers. check_numbers.py in this
directory reads these comments and compares (check.md records the run).
Project names (the ladder, R, L2r, V3, session and experiment numbers) appear
only in comments; claims.md maps them to the names used here.
-->

# Short plays and window placement in landmark identification of DJ mixes: an equal error count on one panel is not an equal risk

**Draft, not for circulation.** Authors, affiliations and the figures' final form are to be decided.

## Abstract

A DJ who wants to know which tracks of their own collection a mix contains needs an identifier that copes with speed changes, plays of 15 to 25 seconds, blends and the many related versions (remixes, edits, re-releases) of electronic music. We study a peak-pair identifier that searches 82 speed settings and accepts a file when 240 matching hits fall in 3 windows of 10 s. On generated short plays at the scale of a private drum and bass collection of 40,666 indexed records, most misses already hold enough matching hits and fail only the window count: replayed on their own saved hits, 69% of the misses on a public dataset pass at another placement of the windows, and a second decision on the same hits with the windows shifted by 5 s makes 98.5% of the rescues that a full second search makes. A rule with overlapping windows every 5 s, set at 200 hits so that it names as many related versions as the second search on a shared-material panel, finds 22 points more plays of 11 to 25 s; on recordings absent from the index, however, it names files sharing no artist or title with the query that the second search does not name. At 240 hits, rules of two or of overlapping windows name related versions on two 10 s shared passages at grid placements where neither the three-window rule nor the second search does. An equal count of one kind of error on one panel therefore did not predict the other risks. We state for each claim whether it rests on a test registered before the search on new recordings, on public data that anyone can regenerate, or on an exploratory reading of seen data. An offline program recomputes the earlier private tables from an evidence bundle prepared for release.

<!-- src: 0794, 0795, 0851, 0790, 0810, 0905, 0909, design. 82 settings: design. 69%: 0851. 98.5%: 0795 (0.985 in 0794). 22 points: 0794 (-21.95). Two 10 s passages: 0905 (fire-2 and fire-6, 10 s cuts, in two indexes each). -->

## 1. Introduction

Audio fingerprinting answers a narrow question well: which reference recording does this excerpt come from [Wang 2003]. A DJ mix asks it under conditions the classic setting avoids. The DJ changes the speed of a record by a few percent, either by resampling (pitch changes with tempo) or with key lock (tempo only). A track may play for 15 to 25 seconds between two others. Two tracks overlap during a blend. And electronic music keeps many related versions of one track (remixes, VIPs, edits, re-uploads) that share long passages of audio, so the strongest wrong answer is often a version of the right track [Sonnleitner 2017].

<!-- src: lit, 0712 (plays of 15 to 25 s). Sonnleitner 2017, p. 75: high-scoring false positives mostly confused versions, long electronic remixes. -->

We study one practical case: a user indexes their own collection and wants each mix's tracklist, with confident names only. The identifier we examine is a landmark search in the style of Wang [2003] made robust to speed changes by searching many speed ratios. It accepts a file when an alignment holds 240 matching hits in at least 3 windows of 10 s of query time. On the three real development mixes of the project, all 40 referenced tracklist lines are credited and no entry is left uncredited (an exploratory reading of seen mixes; an entry is credited when its file is one that any of the compared systems credits to a line and it overlaps that line's stretch widened by 60 s). Short plays are a different matter: on generated plays of 15 to 25 s it finds 636 of 900.

<!-- src: 0713 (40 lines: 11 + 12 + 17; 0 uncredited; widened by 60 s), 0712 (636 of 900), adr-0008 (240 in 3 windows) -->

This paper makes three points.

1. **Short plays are lost to where the windows fall, not to weak evidence.** With the identifier's hits held fixed, most missed short plays hold enough hits and fail only the window count; their recall depends on their phase against the 10 s grid; and a second decision on the same hits, with the windows shifted by half a window, makes most of the rescues that a full second search makes. This holds on fresh private recordings under a registered test and on public recordings that anyone can regenerate.
2. **Matching rules on one kind of error is not enough.** The natural way to compare a rule that finds more plays is at an equal rate of wrong answers. We matched rules on the number of related versions they name on a shared-material panel. Rules that ask for fewer windows then found many more short plays, but at the matched threshold one of them named files with no artist or title link to the query on absent recordings, and at the default threshold two of them named related versions on short shared passages at placements the matching count did not see. The comparison of two identifiers, a peak-pair engine and a speed-invariant triplet engine, shows the same dependence on how risk is measured.
3. **Each claim states its kind of support.** Much of the evidence comes from a private collection that cannot be released. We separate registered tests on new recordings, public experiments with a recipe, and exploratory readings of seen data, and we prepare an evidence bundle from which an offline program recomputes the earlier private tables (its release is pending).

## 2. Related work

Wang [2003] pairs spectral peaks into hashes, votes for a common time offset, and sets the decision threshold from the strongest incorrect score. Fenet et al. [2011] use constant-Q peak pairs for robustness to pitch shifts and vote over 12 successive overlapping frames with a threshold of 6, reporting 447 of 459 detections against 381 for the system they compare with. Overlapping analysis blocks are thus old; so is their use for DJ mixes: a patent application on DJ mix processing describes 6 s blocks with 3 s of overlap [Brenner et al. 2019]. What we add is not overlap but a measurement, with the hits held fixed, of how much of the loss on short plays is placement, and a comparison of placement remedies against relaxed rules at matched error counts.

<!-- src: lit (Fenet 2011: 12 frames, vote threshold 6, 447 against 381 of 459; P5: 6 s blocks with 3 s overlap) -->

Speed-invariant hashes avoid searching many speeds. Six and Leman [2014] hash triplets of constant-Q event points by ratios that a change of speed leaves unchanged; Six [2021] describes a later version with a non-stationary Gabor front end and near-exact hashes. Our second identifier is written from these two papers, not from any implementation. Sonnleitner and Widmer's quad hashes [2014, 2016; not checked against the source for this draft] take the same direction.

Sonnleitner, Arzt and Widmer [2016] evaluated three systems on real DJ mixes of the JKU Mixotic set and report accuracies (correct referenced seconds) of 0.637, 0.360 and 0.876 for Audfprint, Panako 1.4 and their quad-based system. Sonnleitner's thesis [2017] observes that high-scoring false positives on DJ mixes are mostly confused versions of a song, long electronic remixes among them; that observation motivates counting related versions as a separate kind of error. Araz et al. [2026] report exact-track hit rates of 92.7% to 99.9% for embedding-based identification once the query is aligned to the grid. For data, UnmixDB [Schwarz and Fourer 2018; not checked against the source for this draft] provides generated mixes of public tracks with known placements, and Raveform [Kim et al. 2026] lists 342 fully identified real mixes without audio, drum and bass among its larger genres.

<!-- src: lit (Sonnleitner 2016: 0.637, 0.360, 0.876; Araz 2026: 92.7% to 99.9%; Raveform: 342 mixes) -->

## 3. Method

### 3.1 The pair-hash engine

Peaks are two-dimensional local maxima of the log-power short-time Fourier transform at 8 kHz (Hann window of 1024 samples, hop 128). Each peak is paired with the next two peaks within 63 frames and 63 bins into a 21-bit hash. The query is analysed at 41 speed ratios from 0.92 to 1.08 in steps of 0.4%, each by scaling the STFT's window and hop so that the query is read on the reference's time-frequency grid, and a second set of 41 settings models key-locked playback (tempo changed, pitch kept): 82 settings in all. Within each 10 s window of query time, hits of one reference file whose offsets agree within 2 frames form a line; lines of successive windows that predict the same reference time are chained, and the chain's fitted slope gives the speed. A second pass analyses each candidate again at its fitted speed and counts its hits in each window, keeping each window's densest run of offset deviations within 2 frames; a window counts when it holds at least 3 such hits. The default **three-window rule** accepts a file at 240 counted hits in at least 3 counted windows. Windows start at fixed multiples of 10 s of query time: the *grid*.

<!-- src: adr-0001 (8 kHz, Hann 1024, hop 128; fan-out 2; 63 frames, 63 bins; 21 bits; 41 rungs 0.92 to 1.08, 0.4%; lines within 2 frames), adr-0008 (second pass; 240 in 3 windows), 0790 (counted hits: densest run within 2 frames, a window counting at 3), design (82 rungs) -->

A registered ablation on 120 new recordings shows that each part is needed for some material: with a single speed setting the engine finds none of the plays at -3% or further from the original speed, without the key-locked settings it loses 341 of 358 key-locked plays, and the second pass adds 2.7 points [2.0, 3.5] of all plays, its absence compared under the same related-version ceiling (104 against 105 queries), nearly all under a pitch ride or a blend.

<!-- src: 0891 (single rung: none at -3% or beyond; 341 of 358 in 0893; -2.7 [-3.5, -2.0]), 0893 (341 of 358; 2.7 points [2.0, 3.5]; 120 recordings; 104 and 105) -->

### 3.2 Window rules compared

All rules below are computed from the same search's saved hits, except the second search.

| Rule | Accepts a file when | Searches |
|---|---|--:|
| three-window | H counted hits in 3 windows of one grid | 1 |
| second search | either of two searches, the second with windows starting 5 s later, passes the three-window rule | 2 |
| shifted decision | the three-window rule passes on the first search's hits with windows from 0 s or from 5 s | 1 |
| two-window | H counted hits in 2 windows | 1 |
| overlapping-window | with windows every 5 s, 3 counted windows holding H distinct hits | 1 |
| span | H counted hits whose first and last lie 15 s or more apart | 1 |
| supported-seconds | H counted hits in 15 or more distinct whole seconds | 1 |
| gridless | H hits of the densest 2-frame band of offsets within some 20 s | 1 |

<!-- src: 0790 (rule table; 5 s; 15 s; 2 frames; 20 s) -->

### 3.3 The triplet engine

The second identifier forms triplets of event points from a constant-Q analysis and hashes quantities that an ideal turntable speed change leaves unchanged [Six and Leman 2014; Six 2021], keeping 40 reference triplets per second. Alignment lines are chained across 10 s windows as in the pair-hash engine. It accepts a file at 80 hits in at least 3 windows, or at 3 or more windows of at least 10 hits each that sum to 72. We use it only to show how a comparison of engines depends on the risk at which they are compared (Section 5.4).

<!-- src: design (section 43: quota 40, 80 hits in 3 windows, or 3 windows of at least 10 summing to 72) -->

## 4. Experimental protocol

**Collection and queries.** The private collection holds about 40,600 drum and bass files (40,666 indexed records), grouped into clusters of identical recordings and into families of related versions by measured shared passages, listening verdicts and same-title links. A query is generated from a recording: an intact 30 s excerpt (the control), or a *play* of a given length taken from the recording at -3% speed and placed between two passages of another recording that is not indexed, with hard cuts or 3 s crossfades, starting 5 s plus a uniform offset of 0 to 10 s into the query. A generated play is not a play in a real mix; Section 6 returns to this.

<!-- src: 0800 (about 40,600 files), 0873 (40,666 records), 0790 (conditions, -3%, 3 s, 5 s plus 0-10 s) -->

**Fresh recordings.** A ledger records every recording ever used as a query. Registered panels draw only clusters new to it. The panel of the main registered test holds 400 present and 200 absent recordings (absent: the recording's whole cluster is left out of the index), 15 conditions and 9,000 queries, including plays of 11.0, 15, 20, 22.1 and 25 s.

<!-- src: 0790, 0794 (400, 200, 15 conditions, 9,000 queries; 8,488 clusters in the ledger) -->

**Errors.** Each confident name is classed as the exact recording or its cluster, a same-title credit, a verified relation (a listening verdict), unresolved with a measured shared passage or a shared artist or title, or unresolved with neither. We call the last class *unresolved without a name link*; it is a rule on file names, not a judgement that the files are unrelated. Classes come from frozen snapshots of the verdict, same-title and cluster files; no detection in this paper was judged by ear for the purpose.

<!-- src: 0801 (classes), 0790 (frozen snapshot) -->

**The related-version count.** For each rule and threshold we count the queries of a shared-material panel on which the rule names a related version, a role that the panel's design assigns to each of its files: 419 queries of 22 recordings in 9 families, in an index of 262 tracks with the played recording left out. Two families hold 199 of the 419 queries. Rules are matched by lowering or raising their threshold H until they name no more related versions than the rule they are compared with.

<!-- src: 0792 (419, 22, 9, 262; roles from the panels' design; 199 of 419 in 0761), 0790 (matching) -->

**Registration and intervals.** We use two kinds of registration and say which applies. *Registered before the search*: the panel, the primary comparison, its reading and the scoring program were committed before any scored query was searched (the fresh panel of Section 5.3, the public window test, the earlier second-search panel's present arm, and the ablation). *Registered before rescoring*: the comparison and its reading were committed before saved reports of already-searched queries were rescored at new thresholds (the matched-threshold comparison of Section 5.2 and both engine comparisons of Section 5.4). Differences are paired by play. Intervals are 95% percentile intervals from 10,000 resamplings of recordings (for the engine comparison of Section 5.4, of recording families with the calibration repeated in each of 1,000 draws). A replay of each saved candidate at its own grid reproduces its search's hits, windows and span: 0 of 20,910 candidates differ on the fresh panel and the 3,000 absent recordings, 0 of 4,525 on the seen panel.

<!-- src: 0790, 0794 (0 of 20,910; 10,000 resamplings), 0791 (0 of 4,525), 0801 (1,000 draws), 0711, 0760, 0740, 0850, 0890 -->

**Public material.** UnmixDB's open half (sets 044, 222 and 281; the other three sets are kept unsearched for a later confirmation) supplies 117 played excerpts as targets and 24 unplayed excerpts as surroundings. A generator embeds each target as plays of 15, 20 and 25 s at -3% between passages of a surroundings excerpt, cut or crossfaded, at one continuous phase per target: 702 queries. Each is searched with the targets indexed and with its fold of 23 to 24 targets held out. The thresholds are those of the private matching; none is chosen on these plays.

<!-- src: 0850, 0851 (117, 24, 702, 23-24) -->

## 5. Results

### 5.1 Most missed short plays hold enough hits

On the fresh panel the three-window rule misses 1,582 of 5,600 plays. Of these, 1,225 hold 240 hits or more in fewer than 3 windows, 246 hold fewer than 240 hits and 111 have no candidate of the right file. On the seen panel of 900 plays, 255 of 264 misses already hold 240 hits. On the public plays, each miss was replayed on its own saved hits within the play's span at every start of a continuous grid (166 of them hold 240 hits in fewer than 3 windows at the panel's own grid): 165 of 239 misses pass at some start (placement), 74 at none (evidence), a share of 0.690 [0.589, 0.796] over 97 recordings, above the registered bar of one half.

<!-- src: 0794 (1,582; 1,225; 246; 111; 5,600), 0791 (255 of 264; 900), 0851 (165, 74, 239, 0.690 [0.589, 0.796]), 0852 (97 recordings; 166 too few windows) -->
<!-- derived: 1225/1582 = 0.774 -->

Recall follows the phase of the play against the grid, as the window condition predicts (Table 1). A 15 s play lies within two windows of one grid when it starts in the first half of a window; with hard cuts the three-window rule then finds 2 of 54 public plays, against 51 of 63 when the play reaches a third window.

<!-- src: 0852 -->

**Table 1.** Public plays (UnmixDB open half) found by phase against the grid.

| Plays | three-window, 240 | second search, 240 | overlapping-window, 200 |
|---|--:|--:|--:|
| 15 s cut, phase under 5 s (54) | 2 | 39 | 47 |
| 15 s cut, phase 5 s or more (63) | 51 | 51 | 59 |
| 15 s faded, phase under 5 s (54) | 2 | 18 | 44 |
| 15 s faded, phase 5 s or more (63) | 18 | 18 | 53 |
| 20 s, phase within 2 s of the grid (98) | 53 | 90 | 91 |
| 20 s, phase 2-8 s (136) | 117 | 120 | 125 |

<!-- src: 0852 -->

Ten integer grid starts could overweight plays that begin exactly on a window border. Integrating exactly over a continuous start, the three-window rule finds 4,016.5 of the 5,600 fresh plays on average with one grid and 4,490.4 with either of two grids 5 s apart; the integer sweep gives 4,011.2 and 4,486.0. The integer sweep therefore does not overstate the effect. Within the tested lengths, all with 3 s fades or hard cuts, the effect shrinks with length: plays of 20 s and longer are found in 389 to 400 of 400 per cell by every rule except the three-window rule, and at 25 s the public gain of a second placement is +1.28 points [0.00, +2.99].

<!-- src: 0794 (4,016.5; 4,490.4; 4,011.2; 4,486.0; 389-400 of 400), 0851 (+1.28 [0.00, +2.99]) -->

### 5.2 A second decision on the same hits makes most of a second search's rescues

A second search, run on the query delayed by 5 s of silence (which moves the analysis frames as well as the windows), raises the three-window rule from 636 to 777 of 900 plays of 15 to 25 s on 150 private recordings new to the ledger, losing none (registered before the search). Rescoring those saved reports, a threshold lowered from 240 to 187, which names about as many related versions (107 against 109), finds 637; the difference, registered before the rescoring, is +15.6 points [+13.3, +17.8] over 150 recordings, and the plain rule's recall stays at 636 to 637 at every sampled threshold from 60 to 280 hits. On the public plays the second search gains +13.68 points [+11.11, +16.24] (559 against 463 of 702, none lost), registered.

<!-- src: 0712 (636 to 777; 0 lost; 150 recordings), 0761 (637; 107 against 109; +15.6 [+13.3, +17.8]; 150 recordings; 636-637 from 60 to 280), 0851 (+13.68 [+11.11, +16.24]; 559, 463, 702) -->

The second search's gain does not come from new evidence. On the fresh panel, where the second search moves only the windows, it rescues 476 of the plays the three-window rule misses; 469 of them pass the shifted decision on the first search's unchanged hits, 7 need the second search's own hits. The share made on unchanged evidence is 0.985 [0.974, 0.996], resampling the 400 recordings (262 have a rescue), which meets the registered test for calling the decision the cause (a majority, with the lower end above one half). On the seen panel the share is 139 of 140 (0.993 [0.977, 1.000]). Read from the same saved hits after the registered scoring, the shifted decision alone finds 2,897 of the 4,000 fresh plays of 11 to 25 s against the second search's 2,894, with one search; at the scale of the collection its extra count adds no search time that the timing runs resolve on a 56-minute mix (a ratio of 1.01, within the spread of runs), where the second search takes 1.66 to 1.76 times as long (timings on a shared machine, indicative).

<!-- src: 0794 (476; 469; 7; 0.985 [0.974, 0.996]; 400 recordings resampled, 262 with a rescue), 0791 (139 of 140; 0.993 [0.977, 1.000]), 0908 (2,897 against 2,894), 0909 (1.66-1.76), 0907 (1.01; within the spread), 0812 (56-minute mix), 0790 (Grid::Second) -->

This comparison concerns the alignments each search kept: candidates that a search's own suppression dropped are not in the saved evidence.

<!-- src: 0790 -->

### 5.3 Rules of fewer windows at an equal related-version count

If short plays fail only the window count, asking for fewer windows should find them. We registered one comparison: the second search at 240 against the best one-search rule matched to its related-version count (108 of 419) and chosen on seen plays, which was the overlapping-window rule at 200 hits. On 4,000 fresh plays of 11.0 to 25 s from 400 recordings, the second search finds 2,894 and the overlapping-window rule 3,772: a difference of -21.95 points [-22.68, -21.18], favouring the alternative by the registered reading. Of its extra plays, 558 are plays of 11.0 s, which three windows of one grid rarely hold, and 316 are of 15 s. On the public plays, at the same transferred thresholds, the registered difference is -12.54 points [-14.39, -10.54] (559 against 647), 77 of the 88 extra plays at 15 s.

<!-- src: 0790 (108; chosen on seen plays), 0794 (2,894; 3,772; -21.95 [-22.68, -21.18]; 558; 316), 0851 (-12.54 [-14.39, -10.54]; 559, 647; 77 of 88) -->

The matched rules pay elsewhere (Table 2; reported beside the registered comparison, without a bar). On the fresh panel's 200 absent recordings, the strongest unresolved file without a name link to the query holds 197 hits under the three-window count (204 under the overlapping-window count). The second search keeps a margin of 43 hits over it. Every matched one-search rule except the shifted decision (1 hit above) names it or another file: the margins are -4 to -10 hits, and -57 for the gridless rule. On 3,000 further absent recordings (seen, searched again with the evidence saved), the matched overlapping-window rule is 41 hits under its strongest unresolved file without a name link and the two-window rule 29 under, against 12 above for the second search. The overlapping-window rule at 200 names files on 6 of the 3,000 recordings that the three-window rule does not name; read by their names, two are another upload or a preview of the played recording, two are versions of it, and two look unrelated, one of which shares a measured passage with the file it names.

<!-- src: 0794 (197; 204; +43; +1; -4 to -10; -57), 0793 (3,000; -41; -29; +12), 0903 (6 of 3,000; two uploads or previews, two versions, two apparently unrelated, one with a measured passage) -->

**Table 2.** Window rules of the pair-hash engine. Related: queries of 419 on which the rule names a related version. Plays found: seen panel (900 plays, 150 recordings), fresh panel (4,000 plays of 11.0-25 s, 400 recordings), public (702 plays, 117 recordings). Margin: threshold minus the hits of the strongest unresolved file without a name link, on the fresh absent arm (200 recordings) and on 3,000 seen absent recordings; negative means that file is named. The 3,000 column leaves out two detections explained by their file names (a misspelled title and a preview). A dash: not reported.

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

At 240 hits, without lowering the threshold, the two-window rule names no more related versions than the shifted decision (106), keeps margins on both absent panels at least as wide as the second search's (+43 and +24 against +43 and +12), and finds 3,643 fresh plays. We then tested it, with the overlapping-window rule at 242 (or the three-window rule), on passages that two recordings share, each cut placed after 0 to 9 s of silence so that it starts at each of ten whole-second offsets against the grid (bars registered before the run, on seen panels; the overlapping-window rule at 200 was not run on this test). On the first shared panel (1,120 results, seen) the three-window rule gives 169 wrong result-file pairs, the second search 179 and the shifted decision 175; the two-window and overlapping-window rules give 204, 35 pairs more than the three-window rule and 25 more than the second search, all related versions. They make two 10 s cuts wrong, each in two indexes, that neither the three-window rule nor the second search names at any of the ten offsets. A 10 s passage that does not start on a border spans 2 windows of each grid. These rules fail the bars fixed before the run, although they find 573 true plays of 660 against 388 for the three-window rule. On the second shared panel (760 results) no rule names a wrong file at any offset.

<!-- src: 0795 (two-window 240: 106, +43, +24; second search +43, +12), 0908 (3,643), 0905 (1,120; 169; 179; 175; 204; 35; 4 passages: fire-2 and fire-6 10 s cuts in two indexes; 0-9 s of silence; 2 windows; 573, 388, 660; 760 results), 0904 (registered), 0909 (V3 at 200 not run on shared panels) -->
<!-- derived: 204-179 = 25 -->

A registered ablation on 120 other new recordings reads the window condition from the other side, and the two results must be read together. There, dropping the condition altogether (hits alone at 241, which names as many related versions on the matching panel as the three-window rule, 105, and other files on 61 queries against 59) finds 118 of 120 plays of 15 s against 49. Neither rule names any file on that panel's 80 absent recordings, which bounds the rate per recording near 3.75% but cannot show a protection; on 28 seen recordings with a relative indexed the three-window rule names 14 recording-file pairs and hits alone 16, the two extra pairs being relatives of the recording heard around a short play. The ablation therefore shows no protection from the window condition on its panel, while the shared-passage test shows one by placement on two 10 s passages. The two panels measure different errors, and neither alone settles what the window condition is worth.

<!-- src: 0891 (241; 118 of 120 against 49; 120 recordings), 0892 (80 absent; 3.75%; 105 and 105; two pairs of the surroundings; 28 seen relatives in 0893), 0893 (14 against 16; 80 absent; 28 seen relatives; 61 against 59), 0905 -->

On the matching panel a related version that reaches 240 hits nearly always does so in 3 windows, so relaxing the windows at 240 costs one related query or none (105 to 106); that panel scores each query once, at its own placement, while the offset test moves each shared passage across ten placements. We infer that this is why the related-version count did not register the errors above, but we have not tested the explanation. An equal count of related versions on that panel did not predict the rules' risk on absent recordings or on short shared passages. We draw a narrow conclusion: a rule that targets short plays must be compared with its risk measured on each kind of error it can change, including errors by placement on passages as short as the plays it targets. The margin over the strongest unresolved file without a name link is itself fragile: measured on 120 absent recordings it was 72 to 85 hits for the matched one-search rules, and every one of those margins was negative on 3,000.

<!-- src: 0792 (105 to 106; passages of 10 s and more; inference), 0905 (ten offsets), 0793 (72-85 on 120; negative on 3,000) -->

### 5.4 Two engines at matched risk budgets

The same lesson applies to comparing engines. At their own thresholds the triplet engine finds 739 of 1,080 private 30 s excerpts and the pair-hash engine 621 (+10.9 points [+7.8, +14.1]). In a registered reading of saved reports, the pair-hash engine lowered to 131 hits names as many related versions on the shared-material panel as the triplet engine (181 of 419) and finds 763: -2.2 points [-5.8, +1.5], inconclusive. At the other matched point, the triplet engine raised to the pair-hash engine's count (105), the triplet engine still leads by +5.1 points [+1.9, +8.2]. At 131 hits, however, the pair-hash engine names 6 unresolved recording-file pairs on 8,540 absent queries against the triplet engine's 3, one of them, by a post hoc reading of file names, a recording unrelated to the query (138 to 155 hits). The equal related-version count again leaves another risk unequal.

<!-- src: 0741 (739, 621, 1,080; +10.9 [+7.8, +14.1]; 131; 181; 763; -2.2 [-5.8, +1.5]; point ii 105, +5.1 [+1.9, +8.2]), 0742 (6 against 3; 8,540; 138-155) -->

We therefore chose each engine's threshold on development recordings to meet ceilings on both risks per hour of query audio (related versions, and other wrong names), and read it on other recordings, split by a hash of the recording family. At the most lenient registered ceiling (4 related and 0.5 other wrong names per hour), the pair-hash engine finds 82.95% of 2,200 test excerpts of 30 s (307 recordings) against 73.41%: -9.5 points [-12.7, -5.8]. The budgets are ceilings, not equal rates: on the test side the pair-hash engine named related versions at 3.51 per hour and other files at 0.255, the triplet engine at 2.17 and 0.490, within the registered tolerances (each engine at most 1.5 times the ceiling, the two within 0.5 times the ceiling of each other). At 60 s the engines do not differ (-0.2 [-2.8, +4.7], 60 recordings). By condition, the triplet engine leads under pitch rides at every ceiling with a claim (+39.1 [+28.3, +52.8] at the most lenient). This reading is retrospective: every arm had been scored before at the engines' own thresholds. Post hoc, without the six conditions that skip, cue or loop within the excerpt, the 30 s difference is +1.7 points, so the pooled result depends on the mix of recipes.

<!-- src: 0802 (B4: 4 and 0.5 per h; 82.95, 73.41; 2,200; 307; -9.5 [-12.7, -5.8]; 3.51, 2.17, 0.255, 0.490; -0.2 [-2.8, +4.7]; 60 recordings), 0801 (tolerances 1.5 and 0.5), 0803 (+39.1 [+28.3, +52.8]; +1.7 post hoc; six break conditions) -->

On UnmixDB's generated mixes the triplet engine finds 2,795 of 3,542 audible plays and the pair-hash engine 2,368 at their own thresholds. At the thresholds matched on the private panel the difference at one point is -0.40 points [-2.65, +1.90], an interval that includes zero, and the triplet engine leads at the other (+8.58 [+5.25, +12.17]), mostly under distortion and bass. UnmixDB has almost no related versions, so these are readings at transferred thresholds, not comparisons at equal risk.

<!-- src: 0705 (2,795; 2,368; 3,542), 0853 (-0.40 [-2.65, +1.90]; +8.58 [+5.25, +12.17]) -->

### 5.5 Two real public mixes

On two real public mixes with public source tracks ("Break the Mixter" Vol. 1, electro breaks, 15 positions; "Toucan Music presents 2010", 18 positions; 2 h 13 min in all), each of five systems (the pair-hash engine alone and with two product options, and two settings of the triplet engine) names the same 31 of 33 positions, in the tracklists' order, with no wrong name. With the private collection of 40,666 records indexed around the 37 public files, three of these configurations (the pair-hash engine and both triplet settings) name the same positions and no collection file confidently; the strongest collection detection holds 79 hits against 240. The DJs changed speed by up to 6.56%. These runs do not test the window effect: the pair-hash engine detects no span shorter than 30 s in either mix, and the triplet engine one, of 26.7 s. Detected spans are not audible plays, and without timed truth the number of short plays in these mixes is unknown. Because the collection holds drum and bass and none of these tracks by name, these runs test whether the engines name collection files at all, not whether they name related versions.

<!-- src: 0871 (31 of 33; 15, 18; 0 wrong), 0870 (37 files; 2 h 13 min), 0873 (40,666; 0 named; 79 hits; ladder, R, P2), 0872 (6.56%; no span under 30 s; 26.7 s; audible count unknown) -->

## 6. Limitations

**Generated plays.** Every short play in Sections 5.1 to 5.3 is generated: a passage at -3% between passages of another recording, with hard cuts or 3 s linear crossfades. Real short plays come with longer blends, effects and speed drift, and their phase against the grid need not be uniform. In the real public mixes we could test, no span under 30 s was detected by the pair-hash engine (their audible short plays are not counted), and the private development mixes are already fully credited. Whether the window effect matters in real mixes is not shown.

<!-- src: 0790, 0872, 0713 -->

**Seen data.** The related-version count rests on 419 queries of 9 families, seen many times. The 3,000 absent recordings and the shared-passage panels are seen. On 3,000 further absent recordings new to the ledger, registered before the search, the overlapping-window rule at 200 names a file beyond the three-window rule on 3 recordings against the second search's 2 (one-sided 95% bounds 0.26% and 0.21%), and the shifted decision on none (bound 0.10%); this is a registered observation of the same direction on 3 discordant recordings, not an estimate of its size, and the shared-passage risk remains exploratory. The engine comparison of Section 5.4 is retrospective. Registered before the search, on fresh recordings: the comparison in Section 5.3, the misses and rescues of Sections 5.1 and 5.2, the earlier second-search test's present arm in Section 5.2 and the ablation. Registered before rescoring saved reports: the matched-threshold comparison of Section 5.2 and Section 5.4.

<!-- src: 0792, 0793, 0905, 0802, 0794, 0712, 0761, 0890, 0741; 0921 (3 against 2 of 3,000; bounds 0.26%, 0.21%, 0.10%) -->

**Labels.** Related versions are classed by listening verdicts, measured shared passages and name keys; the class without a name link is a name rule, and the related role on the matching panel comes from the panel's design. A blind listening sample of the strongest wrong names of both engines (58 questions) is prepared but not yet answered. No detection reported here was judged by ear for this paper.

<!-- src: 0801, 0804 (58 questions) -->

**One style, one engine family.** The collection is drum and bass; UnmixDB's tracks are other electronic music. The window effect is a property of a rule that counts fixed windows, measured for one engine; we do not claim it for other designs.

**Not tested.** Kept material (UnmixDB's other half, the kept public mixes and the JKU Mixotic set) has not been searched; it is reserved for one final test with everything frozen.

<!-- src: 0850, 0870 -->

## 7. Reproducibility

Three kinds of material support this paper, and each claim's kind is listed in the supplementary table of claims.

- **Public and reproducible.** The UnmixDB window test (Section 4 and Sections 5.1 to 5.3) has a recipe: the dataset's open archives with their digests, a generator with a fixed seed, the searches and the scorer. Three regenerations into empty folders on one machine and FFmpeg build gave identical query audio, decoded excerpts and design file (843 of 843 digests); another decoder build may differ in the last bits. The searches and the scorer were run once. The two public mixes (Section 5.5) are identified by digest, with the scoring program and proposed start and end times (not checked by ear).
- **Private, with an evidence bundle (release pending).** The collection's audio, peaks and hashes cannot be released: they would let a third party test whether a recording is in the collection. We have prepared instead, for every query, opaque identifiers of the played recording and each candidate, the candidates' hits, windows, speed, span and class, and, for queries searched with evidence saved, the timed hits behind each candidate (22,749 queries, 55,574 searches, 6,650 timed candidates; 56.1 MB). An offline program, using only the Python standard library, recomputes the published counts of the earlier second-search test and of the engine comparison's budget readings and curves, and checks each against the published value: 241 of 241 comparisons pass. It does not recompute the engine comparison's intervals or its readings by condition, and the fresh panel of Sections 5.1 to 5.3 and the public window test are not yet in the bundle. A reader can check the arithmetic, the rules and the pairing, not the labels, the extraction or the searches. Before release, texts that name private recordings beside their scores must be withheld or the bundle reduced, since such a text would let a reader label identifiers.
- **What is not released.** Recording names and paths, and the key that maps identifiers to paths.

<!-- src: 0854 (843 of 843; three runs; one build), 0870, 0874, 0841 (241 of 241; 22,749; 55,574; 6,650; intervals and by-condition not covered), 0843 (56.1 MB; release condition) -->

## 8. Conclusion

For a landmark identifier that counts hits in fixed windows of 10 s, most short plays it misses are lost to where the windows fall: the hits are there, at a placement that fails the window count. A second decision on the same hits makes most of a second search's rescues, with one search. Rules that relax the windows find far more short plays at an equal count of related versions on one panel. At that count the overlapping-window rule named files without a name link on absent recordings, and at the default threshold the relaxed rules named related versions on two short shared passages, 35 wrong pairs more than the three-window rule. Comparisons of rules, and of engines, need the risk measured on each kind of error the rule can change, on material that holds such errors.

<!-- src: 0794, 0903, 0905 (35 against the three-window rule), 0908 -->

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

## Figures (data files; final form to be designed)

- Figure 1: recall of the three-window rule against the play's phase, one grid and two, from the public plays: `docs/experiments/data/0851-unmixdb-window-plays.json`; the private fresh and seen curves: `docs/experiments/data/0794-window-rules-figure.json`; an illustration of one play over the grid: `docs/publication/figures/data/fig2-grid/`.
- Figure 2: plays found against the related-version count and the margin on absent recordings, per rule (Table 2), from `docs/experiments/data/0794-window-rules-figure.json`.
- Figure 3: risk curves of both engines on the test side: `docs/experiments/data/0803-risk-curves.json`, `docs/publication/figures/data/fig3-risk.json`.
