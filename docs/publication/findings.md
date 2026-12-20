<!-- Third draft. The experiment numbers below correspond to the sources in paper/draft.md. -->

# What we found about identifying tracks in DJ mixes

Imagine hearing a record come in, play for 15 seconds and disappear. Later you find hundreds of matching pairs of peaks in the search results. Why is its name missing from the tracklist?

A peak marks a sound that stands out at a particular time and frequency. Gunfinger looks for pairs of peaks in the mix. Each time it finds a pair with the same fingerprint in your collection, it counts a hit. Gunfinger tries 82 speed settings. By default it needs at least 240 hits that agree on timing, spread over at least three 10-second windows. How the hits fall across the windows matters even when there are plenty of them.

For most of these tests we put a piece of one track between passages of another. That way we knew when the music started and stopped, including the plays that left no trace in the results.

<!-- src: adr-0001, adr-0008, adr-0029, 0790 -->

## A short play can fall between the boundaries

Count from the beginning of a window. A cut from second 2 to second 17 fits into two windows. A cut from second 7 to second 22 reaches a third. Among the 15-second hard cuts on public recordings, Gunfinger found just 2 of 54 starting in the first half of a window. It found 51 of 63 starting in the second half.

We saw the same difficulty in a test on 400 new private recordings. Of 1,582 missed plays, 1,225 had enough hits but too few windows.

Would another placement actually help? For each miss on the public test we kept the hits in the play fixed and tried every possible start for the windows. For 165 of the 239 misses (69%), at least one placement worked. The placement could be different for every play.

**How sure:** We registered the public placement test before searching 702 plays from 117 UnmixDB recordings. The breakdown by start time is descriptive. **Rerun it:** The [public recipe](/material/unmixdb-window-test/) generates the plays and scores the saved hits.

<!-- src: 0794, 0850, 0851, 0852 -->

## Moving the boundaries can save a second search

In practice we don’t know where the DJ started the record. We tried moving the windows by the same 5 seconds for every query. We could search again, fitting a new speed and position for each candidate. Or we could keep the candidates and hits we already had and count them again. We call that the *shifted decision*. A match has to pass the full rule in at least one arrangement.

Of the 476 private plays recovered by searching again, 469 (98.5%) also passed when we just counted again. The shifted decision found another 10 that the second search missed. On a 56-minute mix, searching twice took 1.66 to 1.76 times as long as the default. We couldn’t distinguish the cost of the extra count from ordinary timing variation. You can try it with `identify --window-rule shifted`. It’s off by default.

Why keep the threshold at 240? On an earlier set of 900 plays, lowering it to 187 took us from 636 to 637. A second search after adding 5 seconds of silence took us to 777. Silence moved the boundaries but also changed which samples we analysed together. In the later test we could move the boundaries alone.

**How sure:** The registered interval for the fraction recovered on unchanged hits was 97.4% to 99.6%. The lower threshold was tested on saved results. Timings on a shared machine are indicative. **Rerun it:** On the public plays the default found 463 of 702, the second search 559 and the shifted decision 563. The last count is descriptive.

<!-- src: 0712, 0761, 0794, 0795, 0851, 0907, 0909, adr-0027, adr-0028 -->

## Matching one error count leaves other errors open

We also tried pooling the windows. This lets a play qualify with evidence from both arrangements even if neither would pass alone. We count each hit only once.

On 419 calibration queries we counted how often each rule named a related version. We got the same answer, 108, for pooling at 200 hits and searching twice at 240. On 4,000 new plays of 11 to 25 seconds, pooling found 3,772 and searching twice found 2,894. That’s about 22 percentage points in favour of pooling. Leave out the 11-second plays and the lead falls to 10 points.

The calibration count gives us no way to tell how often we might name a track that isn’t there. We took 3,000 new recordings out of the index and looked for files the default hadn’t named. Pooling added a file on 3 recordings, searching twice on 2 and the shifted decision on none. The rules differed too rarely to rank their error rates.

We also tried two more permissive settings on passages we knew were shared. Both named related versions on two 10-second cuts where the default and second search avoided those errors at every offset we tried. When we drew random passages from 1,400 new recordings with relatives by name, a rule named a version on only 6 recordings. None of the planned comparisons had enough cases to test the earlier observation.

**How sure:** The recall comparison and the test on absent recordings were registered. The shared passages were previously used, and the pooled rule at 200 was never tested on them. **Rerun it:** The public recipe reproduces a 12.54 point lead with the same thresholds. The version and absent-recording comparisons require private material.

<!-- src: 0790, 0794, 0851, 0905, 0921, 0940, 0941 -->

## The choice of threshold can change which identifier leads

What if we change the fingerprint itself? Gunfinger pairs peaks in a picture of the sound. A research engine groups three points at a time. At their own thresholds the triplet engine found 739 of 1,080 private 30-second excerpts and the pair engine found 621.

The triplet engine also named more related versions. When we let the pair engine accept fewer hits to match that count, the difference in plays found fell within statistical uncertainty. When we instead made the triplet engine more selective to match the pair engine’s count, triplets led by 5.1 percentage points.

On another pool of 30-second excerpts we set separate limits on related and other errors. Pairs led by 9.5 points. At 60 seconds the difference was within five points. Even the choice of effects mattered. Removing skips, cues and loops from the 30-second results gave triplets a 1.7 point lead.

**How sure:** All these excerpts had been scored before. The exclusion of skips, cues and loops came after the comparison. **Rerun it:** Selected counts can be checked in the private evidence bundle. Its release is undecided.

<!-- src: 0741, 0742, 0801, 0802, 0803 -->

## What readers can check

You can check the public results from the audio up. We provide a [manifest and digests](/material/#bundle) and instructions to rebuild the three evidence files withheld from the site. The rebuilt public bundle passed 40 offline checks. The larger bundle passed 388 comparisons, including selected private results.

These checks tell us whether the arithmetic and decisions follow from the candidates we saved. They can’t tell us whether the search missed a candidate or a label was wrong. Repeating the private decisions would require precise hit times. We found similar timing patterns across renders of the same passage. Someone with the recording might recognise that pattern, though we haven’t tested the inference.

**How sure:** The checks use exact counts and stated tolerances for private intervals. **Rerun it:** Follow the [public kit instructions](/material/#kit) to regenerate evidence and run the offline check.

<!-- src: 0930, 0931, 0933, 0934 -->

## What remains uncertain

We kept the labels fixed throughout, including earlier decisions by ear. A missing artist or title link leaves the relationship between recordings unresolved. Later listening decisions haven’t changed these scores.

In two public DJ mixes the pair-hash engine found 31 of 33 positions. It reported no detected span shorter than 30 seconds. We can’t count short plays from those spans. A span can bridge a gap in the evidence, its ends can differ from what you hear and a missed play leaves no span at all. To find out what the extra count buys us in real sets, we need someone to mark short plays by ear before we search.

<!-- src: 0801, 0804, 0871, 0872 -->
