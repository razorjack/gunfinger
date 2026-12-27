<!-- Seventh website draft. Sources follow each group. See claims.md and check.md. -->

# Can a five-second shift recover short plays without searching again?

A record plays from second 2 to second 17 of a DJ mix. Gunfinger might match hundreds of sounds to the right file and still leave it off the tracklist. It requires matches in three ten-second windows. With a boundary at second 10 the record reaches only two. Put the boundaries at 5 and 15 and it reaches three.

<!-- src: 0790 -->
<!-- derived: 2+15 = 17 -->

We tested a change to the **confidence decision**. We kept the file, the estimated speed, the position in the file and the list of matching fingerprints from the first search. Then we moved the windows five seconds and decided again which matches counted. How often would that give us the same extra plays as running the whole search a second time?

On 702 generated plays with the original matcher (v2), the recount recovered **94 of the 96 gains** from searching again. Search alone recovered 2 plays and Recount alone recovered 6. On 5,616 more plays of the same 117 recordings it recovered **631 of 691**, missing 60 and finding 29 others. On 15-second plays with seven-second fades, each method found just **19 of 936**.

Those recoveries tell us how often the first search had already kept a usable alignment. They leave open a second question. Could the hits that counted the first time carry the decision on their own?

<!-- src: 1011, 1081, 1101, 1111 -->

## What changes on a fixed fit?

A *hit* links a pair of peaks in the mix to a pair with the same fingerprint in a reference file [Wang 2003, §§2.2–2.3]. The search estimates how time in the mix maps to time in the file. Call that alignment a *fit*. Each hit can point a little ahead of or behind the fitted time.

In each window we count the largest group of hits whose timing errors span at most two frames. A group needs at least three hits to count. The fit passes with **at least 240 hits across at least three qualifying windows**. A second search can find different candidates and fit them afresh. A recount can only regroup hits on fits the first search kept. Both methods keep every original success. Each needs a complete pass on one grid.

[Move the windows on a measured example](/how-it-works/#windows). With the play starting at 10 s, 633 hits count in two windows. After the shift, 15 enter the count and four leave it. Now 644 count in three windows. The alignment hasn’t moved. The match has gone from possible to confident.

<!-- src: 0790, 0882, adr-0028, grid-example -->

## Which plays came back?

We inserted a target recording between passages of another track. We knew the exact file and interval even for plays the search missed. The surrounding music came from 24 excerpts kept out of the index. We used UnmixDB sets 044, 222 and 281. Some excerpts join the start and end of a record at a measure boundary [Schwarz and Fourer 2018, §2]. The same splice occurs in the reference.

In the first study each target played for 15, 20 and 25 s, with hard cuts or three-second crossfades, at 0.97 times normal speed. The extension used two surrounding tracks per target, two starts five seconds apart, three speeds and four ways to join the tracks. We added seven-second fades at two levels of the surrounding music. These are repeated tests on development recordings.

<!-- src: 0850, 1080, prior-work -->

**Table 1.** Both studies use matcher v2. Search adds a second search. Recount adds a second decision on the first search’s fits. The last four rows divide the original misses. A play counts if the right file overlaps the labelled interval. A stricter event score gave the same decisions.

| Plays | First study | Extension |
|---|--:|--:|
| Generated | 702 | 5,616 |
| Original found | 463 | 2,402 |
| Search found | 559 | 3,093 |
| Recount found | 563 | 3,062 |
| Both recovered | 94 | 631 |
| Search only | 2 | 60 |
| Recount only | 6 | 29 |
| Neither | 137 | 2,494 |

<!-- src: paired, 1101 -->

In the first study we specified Search minus Original before searching. Search gained **13.68 percentage points** [95% interval 11.11 to 16.24]. We paired the individual recoveries afterwards. Both losses were on 15 s fades, where Recount kept 14 of 16 gains. It kept all 80 elsewhere. Recount minus Search came to +0.57 points across all 702 plays. All three approaches found the same 114 of 117 recordings at least once.

The two losses involved just two targets. About 13% of bootstrap samples of the 97 targets with misses leave both out. Those samples show perfect retention. The 95% interval runs from 94.7% to 100%, but two losses tell us little about how close to perfect the recount will come on new music.

<!-- src: 0850, 0851, 1011, paired -->

In the extension we set a test in advance. Would Recount retain more than 90% of Search’s gains and keep recall within two percentage points of Search? Retention counts only the plays that Search recovered. The recall difference includes every play in the population, so gains elsewhere can offset losses. We required the 95% intervals to clear both criteria across the extension and separately on the 2,808 plays with seven-second fades. We subtract Search from Recount for each recall difference.

- **All plays.** Recount kept 631 of 691 gains, or 91.3% [88.3%, 93.9%]. The recall difference was −0.55 points [−0.96, −0.16].
- **Seven-second fades.** Recount kept 291 of 317 gains, or 91.8% [88.3%, 95.0%]. The recall difference was −0.21 points [−0.71, +0.28].

Both recall differences stayed within the planned limits. **Both retention intervals cross 90%, leaving the test unresolved.** We resampled whole targets so repeated plays stayed together. The same surrounding tracks recur across targets. The [methods](/research/window-study-methods/) <span class="draft-mark">Draft</span> show how sensitive the estimates are to that grouping.

<!-- src: 1080, 1081, paired -->

## Did the same hits suffice?

A new window can bring together two groups that each won before. Their timing errors may spread too far apart to count together. One group can lose entries even when the fit still passes.

In a retrospective audit we went back to the first search for every gain from Search. We marked hits by the time of their first peak. Then we froze the **earlier winners** – hits that counted on the original grid and fell inside the labelled play. We tested the same fit after the shift. The search itself never saw the labels. A first peak inside the play can still belong to a pair that extends beyond it. We applied the time restriction only after the search had fitted the alignment.

**Table 2.** Search gained 96 plays in the first study and 691 in the extension (v2). We count a gain in the first two rows if the fit passes with the full list and then, for the second row, with only in-play hits. Nine extension gains had no measured first fit and count as failures throughout.

| Hits available or selected | First study | Extension |
|---|--:|--:|
| All available hits | 94 | 631 |
| Only hits inside the play | 94 | 622 |
| Earlier winners alone suffice | 94 | 619 |
| All earlier winners survive | 48 | 366 |
| Recount chose exactly those winners | 33 | 272 |

On 94 of the first study’s 96 gains, the earlier winners alone could carry the decision. **Some could drop out.** We needed no replacements, but only 48 gains passed the stricter test of keeping every winner after both earlier checks. The unrestricted recount chose exactly the frozen set on 33.

In the extension, restricting the recount to earlier winners left 619 successes, including 253 with losses. The last row asks what the unrestricted recount actually selected. Even where all the earlier winners could survive, the recount could choose extra hits or a different band.

<!-- src: 1031, 1071, 1081, 1101, paired -->

## What changed when we corrected the search?

The first search assigns each fingerprint pair to a window by the time of its first peak. Refining those times can put two peaks out of order. Once the old search advanced to the next window, it could put an earlier peak’s pair there too. Gunfinger now assigns each pair by its own time. This correction (matcher v3) can change a fit before either count begins.

We compared the same plays under v2 and v3. On one 15 s fade the shifted count went from **60, 346 and 3** hits in three windows to **68 and 419** in two. More hits, but one window too few. In the first study Recount fell from **563 to 562**. Under v3 it still recovered 94 of Search’s 96 gains and added 5 others. In the extension, all three methods kept the same credits.

Strict retention of earlier winners moved from **48 to 49 of 96** in the first study and from **366 to 365 of 691** in the extension. On the first study, allowing losses still gave 94 and the unrestricted recount still picked exactly the frozen set on 33. The extension’s test of retaining Search gains remains unresolved. Tables 1 and 2 and the placement plot describe the original runs.

<!-- src: window-repeat, 1351, 1352, 1353 -->

## What if the DJ starts the same blend five seconds later?

Moving the music changes what the search hears in each frame. We paired the two starts of each extension blend after scoring. At each start we used the original search as our baseline. Search accepts a match from that search or a fresh one on the shifted grid. Recount checks both grids on the first fits. Either way, we start from scratch when the music moves.

**Table 3.** Each row divides the same 2,808 blends by where we found the right file. “Changed” adds the two middle columns. Every change was between the right file alone and a blank. Both matcher versions agree.

| Method | Both starts | Earlier only | Later only | Neither | Changed |
|---|---:|---:|---:|---:|---:|
| Original | 856 | 394 | 296 | 1,262 | 690 |
| Search | 1,511 | 37 | 34 | 1,226 | 71 |
| Recount | 1,467 | 66 | 62 | 1,213 | 128 |

Of **660 extra credits** from Recount, **611** filled the missing start of a blend we already found once. The other **49** reached a blend we had missed twice. None of those blends gained both starts. Compared with Search, Recount reached 13 more blends at least once but 44 fewer twice.

Agreement can also mean two misses. Take the 234 shortest blends with a long fade and louder surrounding music. Each method using both grids missed **232** at both starts. The 117 targets and 24 surrounding tracks recur throughout. These counts describe one delay on those recordings.

<!-- src: paired-starts, 1361 -->

## When moving the windows does little

With seven seconds fading in and seven fading out, a 15 s play has one second at full level. Across both levels of the surrounding track the original rule found 10 of 936 plays. Search and Recount found 19 each, **20 between them**. Only nine gains entered the retention calculation for this group.

After seeing the misses we registered a separate test on those 916 plays. We expected removing competing music to help more than either supplying the true alignment or removing the fades in isolation. The second comparison went the other way.

- **Keep the mixture.** Given the target, speed, time map and label, only nine plays had enough matching evidence inside the play on either grid. On 795 the hits were too few or spanned at most ten seconds. No placement could make those lists pass.
- **Keep the fades.** Remove the competing music only during the play and run both searches again. That recovered 224 plays.
- **Start with the target alone.** Search found 222 with the fades and 568 at constant level. Removing the fades gained 346 and lost none.

The last two changes start from different signals. Many of the same plays passed on both modified signals. We cannot divide the misses into separate counts caused by fades, interference and alignment. The true alignment test can also change where analysis starts, so its count puts no upper bound on what a search could find.

<!-- src: 1110, 1111, blends -->

## Where the play starts

On the original 702 plays with v2 we could also ask a question the detector can’t ask. Given the right file and interval, could we find *some* placement that works for each miss? On the first search’s hits inside the play, **165 of 239 misses** passed somewhere. That includes all 102 plays recovered by either fixed method and 63 neither recovered. Choosing a different shift for every known miss would overstate what a fixed shift can do.

In a separate private collection, we planned the paired test before searching. On 5,600 generated plays from 400 recordings, Recount kept 469 of 476 gains, lost seven and added ten. Here we credited the recording anywhere in the query. The figure compares both collections with cuts and three-second fades. Pooling, called “overlapping-window” in the figure, combines windows from both grids and counts each hit only once. The “shifted decision” is Recount.

<!-- src: 0851, 1101, 0790, 0794, 1042, scoring -->

A play’s *phase* is its start modulo 10 s. In the two studies shown the start was uniform from 5 to 15 s. In the public test, phases below 5 s therefore have more lead-in. In the first study each public target has only one phase. Different bins compare different music. Both the second search and the recount move the windows over the same audio. The recount also keeps the first search’s fitted alignments and hit lists fixed.

![Figure 1](figures/figure-1-phase.svg)

**Figure 1.** At 15 s the original rule misses nearly every early start. At 20 s the dips concentrate near boundaries. Each bin combines cuts and fades. Each tick sits at the centre of a bin and shows its lower bound in seconds. A label of 4 means starts from 4 up to, but excluding, 5. The divider separates the two halves. Symbols are spaced within bins for legibility. Public bins hold 14 to 34 plays, two per recording. Search and recount often have similar totals even when different plays pass. Pooling here also uses a lower threshold.

<!-- src: 0790, 0794, 0850, 0852, sufficiency -->

Among 15 s public cuts the original rule found 2 of 54 starting in the first half and 51 of 63 in the second. How could those first two cuts and two early fades qualify? In each, a whole window outside the label supplied hits. Two plays used hits before second 10 and two at or after second 30. Restricting anchors to the label removed that window in all four. Their timestamps cannot tell us what was audible.

<!-- src: 0852, 1031, fixed-hits -->

## What else might the rule name?

Lowering the requirement to two windows or pooling across grids recovered still more plays. But a short passage can also belong to a remix. When we left the right recording out, Search at 240 hits, pooling at 200 and two windows at 187 each named a related version on 108 of 419 calibration queries.

We then varied the placement of known shared passages from the nine families used for calibration and changed which copies were indexed. On the first panel of 1,120 results, those three rules produced 179, 258 and 281 wrong result-file pairs respectively. One result can name several wrong files. On the second panel of 760 results all three counts were zero. Matching one calibration count didn’t settle the comparison.

On intact excerpts from 3,000 recordings we intended to leave out, Recount added no flagged file beyond the default. **Both flagged six recordings.** Later listening showed that one recording still had a copy in the index. We kept the original labels and counts. The [methods](/research/window-study-methods/#what-matching-one-error-count-leaves-out) <span class="draft-mark">Draft</span> explain what counted as a flag.

<!-- src: 0790, 0792, 0794, 0905, 0921, 1042, scoring, paired, 1162, listening -->

Finding the source can still leave a DJ with a wrong name. In a [controlled test of shared passages](/research/shared-passages/) <span class="draft-mark">Draft</span> we knew exactly which files shared part of each cue. On 576 synthetic queries with the source indexed, Recount gained **105 source credits** over the default. But it often named an unplayed file too. Counting only answers that named the source alone, the net gain was **six**.

<!-- src: 1151, passage-results -->

## What this means for a tracklist

On two real public mixes five configurations found the same 31 of 33 positions. The pair-hash engine reported no span under 30 s. A span can bridge a gap. A missed play leaves no span at all. Sonnleitner, Arzt and Widmer [2016, §6] show how scoring whole snippets or just reported spans changes precision and specificity on DJ mixes. Cortès et al. [2022, Table 3] likewise find different recall by matches and by seconds.

<!-- src: 0870, 0871, 0872, prior-work -->

A recount can change a confidence decision after alignment. To measure a listener’s gain we need independent timings and exact versions, then correct and wrong names over a whole set. A DJ may bring the same record back later.

Gunfinger offers the recount with `identify --window-rule shifted`. It keeps the original span and counts on the detection, changing confidence. Grouping and later searches can change. With `--playback gaps`, a newly confident match can shorten a gap enough to skip a key-locked play. The default still requires 240 hits in three original windows. Searching twice, pooling and two windows are research comparisons.

<!-- src: 1071, 1072, 1042, adr-0027, adr-0028, adr-0029 -->

## How to check the results

Choose the [matcher version](/material/unmixdb-window-test/#which-matcher-produced-the-numbers) and use the [extended offline recipe](/material/unmixdb-window-test/#repeat-both-studies-offline) to repeat both studies with local archives. The [results check](/material/unmixdb-window-test/#check-the-paper-against-the-results) replays the decisions behind Tables 1 and 2 and the extension test. A [separate command](/material/unmixdb-window-test/#check-paired-starts-from-one-run) checks Table 3 from one run’s saved results, including how the 660 extra credits split between completing pairs and reaching new blends. Comparing individual decisions across versions requires both runs. These repeats use the same recordings and exclude the shared-passage tests and listening audit. The private evidence remains withheld. See the [methods and additional results](/research/window-study-methods/) <span class="draft-mark">Draft</span> for scoring, uncertainty, related work and the limits of that repeat.

<!-- src: 1062, 1101, 1361, 1441 -->

Read the [short account](/research/findings/) <span class="draft-mark">Draft</span> or see [how the choice of error measure affects two fingerprinting engines](/research/comparing-fingerprints/) <span class="draft-mark">Draft</span>.

## References

- A. L.-C. Wang (2003). [An Industrial-Strength Audio Search Algorithm](https://swh.princeton.edu/~cuff/ele201/files/Wang03-shazam.pdf). ISMIR, §§2.2–2.3.
- R. Sonnleitner, A. Arzt and G. Widmer (2016). [Landmark-Based Audio Fingerprinting for DJ Mix Monitoring](https://www.jku.at/fileadmin/gruppen/173/Research/187_Paper.pdf). ISMIR, §§5–6, pp. 187–189, Extended Database.
- D. Schwarz and D. Fourer (2018). [UnmixDB: A Dataset for DJ-Mix Information Retrieval](https://zenodo.org/records/1422385/files/schwarz-fourer-ismir2018late-breaking-unmixdb.pdf?download=1). ISMIR Late Breaking, §2 and Figure 1.
- C. Quirante Catalán (2009). [Quality Assessment and Enhancement of an Industrial-Strength Audio Fingerprinting System](https://mtg.upf.edu/static/media/Quirante-Cristian-Master-Thesis-2009.pdf). Master’s thesis, Universitat Pompeu Fabra, §4.2, pp. 39–43.
- G. Cortès et al. (2022). [BAF: An Audio Fingerprinting Dataset for Broadcast Monitoring](https://biblio.ugent.be/publication/8768557/file/01GJMB51H3G84X2P7WSPA7EF99.pdf). ISMIR, §§4.1–4.3, pp. 912–913.
- M. Ayari et al. (2011). [INRIA@TRECVID’2011: Copy Detection & Multimedia Event Detection](https://www-nlpir.nist.gov/projects/tvpubs/tv11.papers/inria.pdf). TRECVID, §§II-H–J, p. 3.
- D. P. W. Ellis, H. Satoh and Z. Chen (2014). [Detecting Proximity from Personal Audio Recordings](https://www.isca-archive.org/interspeech_2014/ellis14_interspeech.pdf). Interspeech, §3.2, PDF p. 3.
