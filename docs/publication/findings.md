<!-- Third draft. The experiment numbers below correspond to the sources in paper/draft.md. -->

# What we found about identifying tracks in DJ mixes

A DJ plays a record for 15 seconds. Gunfinger finds hundreds of matching pairs of spectral peaks and still leaves a gap in the tracklist. Why?

Gunfinger searches a listener's collection at 82 speed settings. To name a file confidently it usually requires at least 240 matching hits across three or more 10-second windows. Most of the tests below use generated plays between passages of another track. We know exactly when each play starts and ends, even when the search misses it.

<!-- src: adr-0001, adr-0008, adr-0029, 0790 -->

## A short play can fall between the boundaries

Start a 15-second play two seconds into a window and it fits inside two windows. Start it seven seconds in and it reaches a third. Among public plays with hard cuts, Gunfinger found 2 of 54 starting in the first half of a window and 51 of 63 starting in the second.

On 400 new private recordings, 1,225 of 1,582 missed plays had enough hits but too few windows. We could test placement directly on the public data. Keeping the hits fixed and trying every possible grid start recovered 165 of 239 misses (69%) at some placement.

**How sure:** We registered the public placement test before searching 702 plays from 117 UnmixDB recordings. The breakdown by start time is descriptive. **Rerun it:** The [public recipe](/material/unmixdb-window-test/) generates the plays and scores the saved hits.

<!-- src: 0794, 0850, 0851, 0852 -->

## Moving the boundaries can save a second search

A second search moves the windows by 5 seconds and fits matches again. The shifted decision simply checks the first search's hits on both grids. Each grid must meet the full rule on its own to count as a match.

The second search recovered 476 misses on the private panel. The shifted decision recovered 469 of those (98.5%) and found 10 plays the second search missed. On a 56-minute mix, searching twice took 1.66 to 1.76 times as long as the default. The extra decision cost too little to distinguish from timing variation. Gunfinger offers it as `identify --window-rule shifted`, off by default.

Lowering the hit threshold alone did little. In an earlier test, the default found 636 of 900 plays. Lowering the threshold to 187 found 637. Searching again after adding 5 seconds of silence found 777. Adding silence also changes where the audio analysis frames fall.

**How sure:** The registered interval for the fraction recovered on unchanged hits was 97.4% to 99.6%. The lower threshold was tested on saved results. Timings on a shared machine are indicative. **Rerun it:** On the public plays the default found 463 of 702, the second search 559 and the shifted decision 563. The last count is descriptive.

<!-- src: 0712, 0761, 0794, 0795, 0851, 0907, 0909, adr-0027, adr-0028 -->

## Matching one error count leaves other errors open

An experimental rule pools windows from both grids and counts each hit once. At 200 hits it named a related version on 108 of 419 calibration queries, just as often as the second search at 240. It found 3,772 of 4,000 generated plays of 11 to 25 seconds against 2,894, a lead of about 22 percentage points. Excluding the 11-second plays reduced the lead to 10 points.

On 3,000 new recordings deliberately omitted from the index, the pooled rule added a file beyond the default on 3 recordings, the second search on 2 and the shifted decision on none. The rules differed too rarely to rank their error rates.

At other thresholds, two relaxed rules named related versions on two shared 10-second passages that the default and second search never got wrong at the tested offsets. A follow-up drew random passages from 1,400 recordings with relatives by name. Versions were named on just 6 recordings. Too few recordings distinguished the rules to test the earlier observation.

**How sure:** The recall comparison and the test on absent recordings were registered. The shared passages were previously used, and the pooled rule at 200 was never tested on them. **Rerun it:** The public recipe reproduces a 12.54 point lead with the same thresholds. The version and absent-recording comparisons require private material.

<!-- src: 0790, 0794, 0851, 0905, 0921, 0940, 0941 -->

## The choice of threshold can change which identifier leads

We compared Gunfinger's peak pairs with a research identifier that groups three landmarks into a fingerprint. At their own thresholds the triplet engine found 739 of 1,080 private 30-second excerpts against 621. Lowering the pair-hash threshold to match the triplet engine's count of related versions put the difference within statistical uncertainty. Matching in the other direction left the triplet engine ahead by 5.1 points.

With separate limits on related and other errors, the pair-hash engine led by 9.5 points on another pool of 30-second excerpts. At 60 seconds the difference was within five points. Removing conditions with skips, cues and loops changed the 30-second result to a 1.7 point lead for triplets.

**How sure:** All these excerpts had been scored before. The exclusion of skips, cues and loops came after the comparison. **Rerun it:** Selected counts can be checked in the private evidence bundle. Its release is undecided.

<!-- src: 0741, 0742, 0801, 0802, 0803 -->

## What readers can check

The [material page](/material/#bundle) gives the public manifest, digests and instructions for rebuilding the three evidence files withheld from the site. The rebuilt public kit passed 40 offline checks. The larger bundle passed 388 comparisons, including selected private results. These check arithmetic and decisions on saved candidates. They cannot establish that the search found every candidate or that all labels are correct.

The private evidence includes match times that recur across renders of the same passage. Someone with the recording might recognise that pattern. We have not tested whether this is possible.

**How sure:** The checks use exact counts and stated tolerances for private intervals. **Rerun it:** Follow the [public kit instructions](/material/#kit) to regenerate evidence and run the offline check.

<!-- src: 0930, 0931, 0933, 0934 -->

## What remains uncertain

The scores use frozen labels, including earlier decisions by ear. A missing artist or title link does not prove that recordings are unrelated. Later listening decisions are outside these results.

On two real public mixes the pair-hash engine found 31 of 33 positions and reported no span shorter than 30 seconds. A missed play leaves no span. To measure the effect in real mixes we need short plays marked by ear before the search.

<!-- src: 0801, 0804, 0871, 0872 -->
