# What would change a DJ’s tracklist?

A five-second shift let Gunfinger find 94 of 96 generated plays that a second search recovered on public recordings. On 5,616 further plays of the same recordings it kept 631 of 691 gains, losing 60 and adding 29. The recount kept the fitted alignments and chose which hits to count again in each window. On private recordings it found 469 of 476, even under exact recording credit. What evidence would tell us whether to use that extra count in ordinary mixes?

<!-- src: 0790, 0794, 1011, 1031, 1042, adr-0028, 1081, 1101 -->

## How many opportunities are there in real mixes?

One DJ might play every record for minutes. Another might leave only 15 seconds of a record audible above the blend. In two public sets, the pair-hash engine found 31 of 33 positions and reported no detected span shorter than 30 seconds. A span can bridge gaps and its endpoints may differ from the audible ones. Missed plays have no span.

We need to listen before we search. Mark the entry and exit of each deck, including quiet passages, and record how precisely each boundary can be placed. Sample ordinary stretches as well as likely short plays. Report how often short plays occur, then compare the two decisions on the same passages. Check the exact versions against the source recordings. Count both correct and wrong names added per hour after grouping plays, so a later return of the same record does not inflate the benefit. If short plays are rare, even a large gain on generated cuts may change few tracklists.

<!-- src: 0870, 0871, 0872, 0874 -->

## Can we keep more evidence through a fade?

With seven-second fades on 15-second plays, the recount and second search each found 19 of 936 plays, 20 in union. On 795 of the 916 joint misses, even with the true alignment, the measured hits inside the play were too few or too close together for any placement. A different analysis might find different hits.

Removing competing music during the play recovered 224 misses. Removing the fades from an isolated target gained 346. These effects overlap. Raising the level during refinement recovered some plays but also added an indistinguishable copy. Checking the spectrum at predicted peaks gained no clean answers at the cut set by the observed errors. The two proposals shared a [development test](/research/shared-passages/#can-we-recover-more-faded-plays-safely) <span class="draft-mark">Draft</span>. What evidence survives near the ends of a fade that distinguishes the source from a natural remix?

With the original matcher (v2), enough of the original in-play winners survived to recover 619 of 691 gains without substitutes. All survived on 366 and the unrestricted decision chose exactly that set on 272. Both registered retention intervals for the full recount cross 90%. Repeat on independent recordings with speed varied separately from duration. Moving silence around a play can change analysis frames. Recounting on a fixed fit isolates the window decision.

<!-- src: 1080, 1081, 1101, 1110, 1111, blends, 1173, 1181 -->

## How often does a small change alter the answer?

Moving the same blend five seconds changed 690 of 2,808 answers on the original grid, 71 with two searches and 128 with a recount. Both matcher versions agree on those counts. The correction changed the fits behind some answers. Would the same pattern hold for other delays, especially ones that don’t exchange the grids? Count double misses separately.

<!-- src: paired-starts, window-repeat -->

In a stress test we selected examples close to 240 hits. Delaying the audio by 5 ms changed 20 of 69 answers at 20 s and 23 of 58 at 17 s. At random noise levels it changed one and two of 117 respectively. Adding 12 files gained one answer in each selected group. Both changes disappeared when we held the first search’s excluded hashes fixed. To estimate everyday sensitivity we need unselected queries and realistic changes to a larger library.

<!-- src: 1090, 1091, stability -->
<!-- derived: 11+9 = 20 -->
<!-- derived: 9+14 = 23 -->

## Does a shared passage make the wrong version easier to name?

The same ten seconds can occur in an original and a remix. On material we’d used before, two windows at 240 hits and pooling at 242 with the default as fallback named related versions on two 10-second cuts where the default and second search avoided those errors at every tested offset. The shifted decision added wrong names at some offsets too. In its case the default had made mistakes on those passages at other offsets.

At the thresholds used for the main recall comparison, pooling at 200 hits produced 258 wrong result-file pairs on the first panel against 179 for the second search at 240. Two windows at 187 produced 281. All three produced zero on the second panel. The families had already contributed to calibration.

Picking recordings by name didn’t give us enough examples. We drew random passages from 1,400 new recordings with relatives by name. Across the planned rules, just 6 recordings produced a version name. Each comparison needed at least 5 recordings on which either rule added a substitution (target indexed) or a relative (target omitted) over the default. None qualified.

On synthetic cues the shift could find every source and still name both unplayed files on every query. That happened on the longer partial cues, which also shared more sound. To test real recordings, locate shared audio independently of Gunfinger and vary where it falls in a window. Fix the thresholds before testing. Search with and without the played recording in the index. Count a substitute separately from a version named alongside the right one. Give the number of families behind the errors so that many offsets of one cut can’t be mistaken for independent examples.

<!-- src: 0832, 1042, scoring, 0905, 0940, 0941, 0942, passage-results -->

The [frame comparison](/research/shared-passages/#how-many-frames-support-a-window) <span class="draft-mark">Draft</span> found no correct first windows with as few hits as the wrong ones on that side of the synthetic cues. Can we compare windows at equal hit counts on new music, including known wrong versions? We’d need to check which files survive on another grid and count the correct answers lost too.

<!-- src: diversity -->

## Would a higher hit count make two windows enough?

One candidate rule keeps the shifted decision and also accepts 380 hits in two windows. On 4,000 generated plays that raised the count from 2,897 to 3,124. The choice of threshold depends on the very passages it appears to protect. The strongest wrong file there had 360 hits and 380 was the next threshold we tried. In a later check even 361 met the error criteria on both development panels.

On the 1,400 random passages with the target indexed, the cost is clear at 10 seconds. Two windows at 240 hits found 1,134 of 1,400 such plays. The combined rule at 380 found only 252. To test it independently we need to choose the threshold in advance and use new material for both shared passages and short plays. Only the shifted decision is available as a short-play option in Gunfinger.

<!-- src: 0961, 0962, adr-0028 -->

## How would the later listening change the frozen scores?

The [audit of selected pairs](/research/shared-passages/#what-listening-changed) <span class="draft-mark">Draft</span> found copies left in the index and wrong versions hidden among files with the same name. To test genuine omissions we’d need to remove every copy and search again. For each query, keep the exact source, audible partner and every passing file. Did the wrong version replace a correct answer or appear alongside it?

For the [engine comparison](/research/comparing-fingerprints/#what-did-the-listener-hear) <span class="draft-mark">Draft</span>, a new title credit can remove a file without removing the last error on a query. We need the other candidates and their scores to repeat calibration. Would the same families still fall on opposite sides of the development and test split? A chance match can rule out a copy without telling us that two recordings share music. How should that distinction affect grouping?

<!-- src: 0801, 1160, 1162, listening -->

## Would the rules still compare the same way in another collection?

Pooling at 200 and searching twice at 240 each named a related version on 108 of 419 calibration queries. Two families supplied 199 queries. Under the original labels for 3,000 intended omissions, pooling added a file on 3 recordings and the second search on 2. Only three cases distinguished them. The shifted decision and default each flagged six recordings. The shifted decision added none. Assuming independent comparable recordings, the one-sided 95% upper bound is 0.10% for additions and 0.39% for any flag in this test.

A prospective comparison could set separate limits for related and other errors. Select thresholds on development families and measure both rates on new families. Keep related material together across datasets because Mixotic and UnmixDB share recordings.

Choose the weight of each condition before comparing the engines. Report real sets separately from generated plays and vary the proportions of blends, changes of speed, skips and loops. In the [historical comparison](/research/comparing-fingerprints/#which-conditions-matter) <span class="draft-mark">Draft</span>, removing interruptions reversed the ranking on 30-second excerpts. Removing one speed-change condition as well undid that reversal. To compare risks under new weights we need errors and exposure by condition for absent targets too.

<!-- src: 0761, 0792, 0921, 0801, 0802, 0803, lit -->

## How much of the evidence can readers check?

The [public recipe](/material/unmixdb-window-test/) generates 702 plays from UnmixDB. The local-archive command includes 34 checks. The [extended command](/material/unmixdb-window-test/#repeat-both-studies-offline) repeats the original and the extension, including the later replay allowing losses. Neither command runs the subsequent recovery tests, synthetic shared passages or listening audit. The distribution still needs a complete test. The [version table](/material/unmixdb-window-test/#which-matcher-produced-the-numbers) separates the corrected run from the historical one. The separate v2 kit runs 40 checks on the original scores. Compare the archives and generated audio with the recorded digests. Check your locally generated evidence against its own manifest, then compare the [results](/material/#kit) with ours. The site withholds the three evidence files. The public test gives us a way to check the placement effect but offers few chances to confuse versions.

For private recordings the data we need to replay a decision may also reveal which recording matched. Even with names removed, different renders of a passage produce similar patterns of hit times. We haven’t tested whether someone with a copy could recognise it. Reducing the precision could move hits across the boundaries we’re studying. We need to know how much precision replay requires and what it discloses. Private release remains undecided.

<!-- src: 0851, 0854, 0931, 0933, 0934, 1021, 1031, 1062, 1071 -->
