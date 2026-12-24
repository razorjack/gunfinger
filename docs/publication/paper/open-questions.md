# What would change a DJ’s tracklist?

A five-second shift let Gunfinger find 94 of 96 generated plays that a second search recovered on public recordings. The recount kept the fitted alignments and chose which hits to count again in each window. On private recordings it found 469 of 476, even under exact recording credit. What evidence would tell us whether to use that extra count in ordinary mixes?

<!-- src: 0790, 0794, 1011, 1031, 1042, adr-0028 -->

## How many opportunities are there in real mixes?

One DJ might play every record for minutes. Another might leave only 15 seconds of a record audible above the blend. In two public sets, the pair-hash engine found 31 of 33 positions and reported no detected span shorter than 30 seconds. A span can bridge gaps and its endpoints may differ from the audible ones. Missed plays have no span.

We need to listen before we search. Mark the entry and exit of each deck, including quiet passages, and record how precisely each boundary can be placed. Sample ordinary stretches as well as likely short plays. Report how often short plays occur, then compare the two decisions on the same passages. Check the exact versions against the source recordings. Count both correct and wrong names added per hour after grouping plays, so a later return of the same record does not inflate the benefit. If short plays are rare, even a large gain on generated cuts may change few tracklists.

<!-- src: 0870, 0871, 0872, 0874 -->

## Does placement still matter in a long blend?

On generated plays, 874 of the 878 net extra detections from pooling at 200 hits over searching twice at 240 came at 11 and 15 seconds. All plays ran 3% slow, with cuts or three-second fades. In four early 15-second successes the default needed hits in a window entirely outside the label. Timestamps alone cannot establish what was audible.

Vary the start time independently of the surrounding music, and include longer fades and changes in speed. Compare the same plays with full and in-play hits. Move the counting grid separately on each recording. Report how many pass when all previously counted in-play hits must survive. On the public recordings that stricter condition held for 48 of 96 rescues, leaving a majority unresolved. Allowing losses without adding any hits gave 94 credited plays. Would those hits still suffice under a longer fade?

<!-- src: 0850, 1031, 1071, fixed-hits, 1042, scoring -->

## Does a shared passage make the wrong version easier to name?

The same ten seconds can occur in an original and a remix. On material we’d used before, two windows at 240 hits and pooling at 242 with the default as fallback named related versions on two 10-second cuts where the default and second search avoided those errors at every tested offset. The shifted decision added wrong names at some offsets too. In its case the default had made mistakes on those passages at other offsets.

At the thresholds used for the main recall comparison, pooling at 200 hits produced 258 wrong result-file pairs on the first panel against 179 for the second search at 240. Two windows at 187 produced 281. All three produced zero on the second panel. The families had already contributed to calibration.

Picking recordings by name didn’t give us enough examples. We drew random passages from 1,400 new recordings with relatives by name. Across the planned rules, just 6 recordings produced a version name. Each comparison needed at least 5 recordings on which either rule added a substitution (target indexed) or a relative (target omitted) over the default. None qualified.

A stronger test would locate shared audio independently of Gunfinger and vary where it falls in a window. Fix the thresholds before testing. Search with and without the played recording in the index. Count a substitute separately from a version named alongside the right one. Give the number of families behind the errors so that many offsets of one cut can’t be mistaken for independent examples.

<!-- src: 0832, 1042, scoring, 0905, 0940, 0941, 0942 -->

## Would a higher hit count make two windows enough?

One candidate rule keeps the shifted decision and also accepts 380 hits in two windows. On 4,000 generated plays that raised the count from 2,897 to 3,124. The choice of threshold depends on the very passages it appears to protect. The strongest wrong file there had 360 hits and 380 was the next threshold we tried. In a later check even 361 met the error criteria on both development panels.

On the 1,400 random passages with the target indexed, the cost is clear at 10 seconds. Two windows at 240 hits found 1,134 of 1,400 such plays. The combined rule at 380 found only 252. To test it independently we need to choose the threshold in advance and use new material for both shared passages and short plays. Only the shifted decision is available as a short-play option in Gunfinger.

<!-- src: 0961, 0962, adr-0028 -->

## Which apparent mistakes are different recordings?

Two files can carry different titles and contain the same recording. Two edits can also share a title. The reported counts include earlier judgements by ear and keep those labels fixed. Later listening decisions haven’t been applied. How many unresolved pairs are copies, related versions, recordings sharing just a sample or unrelated tracks?

For the [engine comparison](/research/comparing-fingerprints/) <span class="draft-mark">Draft</span>, the 58 blind listening questions combine deliberately chosen cases and a random sample. To interpret that sample, start with the strongest candidate classed as wrong for each query and identifier, even below the acceptance threshold. We grouped unresolved pairs across identifiers and kept each pair’s highest strength relative to its identifier’s threshold. A pair was eligible for the draw only if it reached at least a quarter of that threshold.

To estimate proportions among eligible pairs, separate the deliberate selections, account for the sampling probabilities and report any pairs that couldn’t be aligned or judged. Then score both identifiers with the same labels. An estimate for all unresolved matches needs a wider sample.

<!-- src: 0801, 0804 -->

## Would the rules still compare the same way in another collection?

Pooling at 200 and searching twice at 240 each named a related version on 108 of 419 calibration queries. Two families supplied 199 queries. On 3,000 new recordings omitted from the index, pooling added a file on 3 recordings and the second search on 2. Only three cases distinguished them. The shifted decision added none, with a one-sided 95% upper bound of 0.10% in this test.

A prospective comparison could set separate limits for related and other errors. Select thresholds on development families and measure both rates on new families. Keep related material together across datasets because Mixotic and UnmixDB share recordings.

Choose the weight of each condition before comparing the engines. Report real sets separately from generated plays and vary the proportions of blends, changes of speed, skips and loops. In a retrospective comparison, removing the break conditions reversed the ranking of the engines on 30-second excerpts.

<!-- src: 0761, 0792, 0921, 0801, 0802, 0803, lit -->

## How much of the evidence can readers check?

The [public recipe](/material/unmixdb-window-test/) generates 702 plays from UnmixDB. The local-archive command includes 34 checks. The later replay allowing losses needs the full output directory. The separate kit runs 40 checks on the original scores. Compare the archives and generated audio with the recorded digests. Check your locally generated evidence against its own manifest, then compare the [results](/material/#kit) with ours. The site withholds the three evidence files. The public test gives us a way to check the placement effect but offers few chances to confuse versions.

For private recordings the data we need to replay a decision may also reveal which recording matched. Even with names removed, different renders of a passage produce similar patterns of hit times. We haven’t tested whether someone with a copy could recognise it. Reducing the precision could move hits across the boundaries we’re studying. We need to know how much precision replay requires and what it discloses. Private release remains undecided.

<!-- src: 0851, 0854, 0931, 0933, 0934, 1021, 1031, 1062, 1071 -->
