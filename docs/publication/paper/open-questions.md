# When does moving the windows help?

If a DJ plays a record for just long enough to recognise it, will moving the windows help? Gunfinger normally asks for 240 matching hits in at least three 10-second windows. The optional shifted decision gives the same hits a second chance to meet that rule, with the boundaries moved by 5 seconds. Either grid can qualify on its own.

On generated plays that extra count recovered 469 of the 476 misses we could recover by searching again. Two things determine how useful that will be in practice. How often do DJs play a record briefly enough for placement to matter? How often does another version of the record benefit from the same change?

<!-- src: 0790, 0794, adr-0028 -->

## How many opportunities are there in real mixes?

One DJ might play every record for minutes. Another might leave only 15 seconds of a record audible above the blend. In two public sets, the pair-hash engine found 31 of 33 positions and reported no detected span shorter than 30 seconds. A span can bridge gaps and its endpoints may differ from the audible ones. Missed plays have no span.

We need to listen before we search. Mark the entry and exit of each deck, including quiet passages, and record how precisely each boundary can be placed. Sample ordinary stretches as well as likely short plays. Report how often short plays occur, then compare the two decisions on the same passages. Count both correct and wrong names added per hour. If short plays are rare, even a large gain on generated cuts may change few tracklists.

<!-- src: 0870, 0871, 0872, 0874 -->

## Does a shared passage make the wrong version easier to name?

The same ten seconds can occur in an original and a remix. On material we’d used before, two relaxed rules named related versions on two 10-second cuts where the default and second search avoided those errors at every tested offset. The shifted decision added wrong names at some offsets too. In its case the default had made mistakes on those passages at other offsets.

Picking recordings by name didn’t give us enough examples. We drew random passages from 1,400 new recordings with relatives by name. A rule named a version on just 6 recordings. For each comparison we needed at least 5 recordings where one or both rules added a name in that condition. None qualified.

A stronger test would locate shared audio independently of Gunfinger and vary where it falls in a window. Fix the thresholds before testing. Search with and without the played recording in the index. Count a substitute separately from a version named alongside the right one. Give the number of families behind the errors so that many offsets of one cut can’t be mistaken for independent examples.

<!-- src: 0905, 0940, 0941, 0942 -->

## Would a higher hit count make two windows enough?

One candidate rule keeps the shifted decision and also accepts 380 hits in two windows. On 4,000 generated plays that raised the count from 2,897 to 3,124. The choice of threshold depends on the very passages it appears to protect. The strongest wrong file there had 360 hits and 380 was the next threshold we tried. In a later check even 361 met the error criteria on both development panels.

The trade-off is sharpest at 10 seconds. Two windows at 240 hits found 1,134 of 1,400 such plays. The combined rule at 380 found only 252. To test it independently we need to choose the threshold in advance and use new material for both shared passages and short plays. Only the shifted decision is available as a short-play option in Gunfinger.

<!-- src: 0961, 0962, adr-0028 -->

## Which apparent mistakes are different recordings?

Two files can carry different titles and contain the same recording. Two edits can also share a title. The reported counts include earlier judgements by ear and keep those labels fixed. Later listening decisions haven’t been applied. How many unresolved pairs are copies, related versions, recordings sharing just a sample or unrelated tracks?

The 58 blind listening questions combine deliberately chosen cases and a random sample. To interpret that sample, start with the strongest candidate classed as wrong for each query and identifier, even below the acceptance threshold. We grouped unresolved pairs across identifiers and kept each pair’s highest strength relative to its identifier’s threshold. A pair was eligible for the draw only if it reached at least a quarter of that threshold.

To estimate proportions among eligible pairs, separate the deliberate selections, account for the sampling probabilities and report any pairs that couldn’t be aligned or judged. Then score both identifiers with the same labels. An estimate for all unresolved matches needs a wider sample.

<!-- src: 0801, 0804 -->

## Would the rules still compare the same way in another collection?

The overlapping rule and second search each named a related version on 108 of 419 calibration queries. Two families supplied 199 queries. On 3,000 new recordings omitted from the index, the overlapping rule added a file on 3 recordings and the second search on 2. Only three cases distinguished them. The shifted decision added none, with a one-sided 95% upper bound of 0.10% in this test.

A prospective comparison could set separate limits for related and other errors. Select thresholds on development families and measure both rates on new families. Keep related material together across datasets because Mixotic and UnmixDB share recordings.

Report real sets separately from generated plays and vary the proportions of blends, changes of speed, skips and loops. In a retrospective comparison, removing the break conditions reversed the ranking of the engines on 30-second excerpts.

<!-- src: 0761, 0792, 0921, 0801, 0802, 0803, lit -->

## How much of the evidence can readers check?

The [public recipe](/material/unmixdb-window-test/) generates 702 plays from UnmixDB. Compare the archives and generated audio with the recorded digests. Check your locally generated evidence against its own manifest, then compare the [results](/material/#kit) with ours. The site withholds the three evidence files. The public test gives us a way to check the placement effect but offers few chances to confuse versions.

For private recordings the data we need to replay a decision may also reveal which recording matched. Even with names removed, different renders of a passage produce similar patterns of hit times. We haven’t tested whether someone with a copy could recognise it. Reducing the precision could move hits across the boundaries we’re studying. We need to know how much precision replay requires and what it discloses. Private release remains undecided.

<!-- src: 0851, 0854, 0931, 0933, 0934 -->
