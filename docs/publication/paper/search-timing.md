<!-- Website draft. See claims.md for registrations and aggregate sources. -->

# Why ten seconds of silence can change a tracklist

Cue a record two seconds into a mix. Now start it at twelve seconds instead. Gunfinger checks ten seconds at a time, so the boundaries still cut the record at the same places. Why might it disappear from the tracklist?

We found that Gunfinger could spot the right speed, then discard it in favour of stronger matches that disagreed with each other.

## What changed when we delayed the cue?

We used the historical matcher (v2) throughout these tests. We reused 24 families of pulsed tones from our [shared-passage test](/research/shared-passages/) <span class="draft-mark">Draft</span>. Each 15-second play, or *cue*, shared 12 seconds with two unplayed files. We kept the source in the library. We varied which end was shared and tried cuts, fades and blends starting at 2 or 6.992 seconds. That gave us **288 pairs**.

First we extended each 23-second recording to 33 seconds. Adding silence only at the end changed no reported segment. Then, within the 33-second recording, we moved ten seconds of silence from the end to the front. We searched both placements afresh with identical cue samples.

<!-- src: 1150, 1260, 1261, short-timing -->
<!-- derived: 15+8 = 23 -->

A *hit* matches a fingerprint in the mix to one in a file. For a confident match Gunfinger needs at least 240 hits across three or more qualifying windows on one alignment. The default counts from zero. The optional **shifted** rule also recounts the same hits with boundaries five seconds later. Either grid can pass independently. Our delay preserved the cue’s position on both.

<!-- src: adr-0028 -->

With shifted, the set of confident files changed in **44 of 288 pairs**. In four, only the unplayed files changed. In the other **40**, the source appeared 13 times and disappeared 27 times. That took it from 233 answers to 219, including answers with extra names.

The default changed 17 answers and went from 128 source credits to 123. Missing a play both times looks stable too. These counts can’t rank the rules.

<!-- src: 1261, short-timing -->
<!-- derived: 13+27 = 40 -->

## Where did the match go?

On its first pass Gunfinger tries different speeds. Hits that agree on speed and position within a window form a *line*. Linking lines across windows gives a *chain*. Only then can Gunfinger measure the sound again at the estimated speed and count the hits that agree on timing. We call this second step *refinement*.

We expected refinement to explain most of the 40 changes. It starts ten seconds before the first hit or, if there’s less room, at the start of the recording. That can shift the short slices of sound it measures, called *frames*, relative to the cue.

On earlier 24-second cues, the frames initially lined up with the source frames. The source lost hits on 140 of 144 pairs after the delay but stayed confident throughout. Restoring frame alignment brought back every counted hit.

<!-- src: methods, 1250, 1251, 1253, 1260, 1262 -->

On the shorter cues our prediction failed. **28 of the 40** had a source chain at only one placement. There was nothing to refine at the other.

Of the remaining 12, ten had equivalent alignments. Holding those fixed, we moved the first refinement frame slightly earlier in the delayed recording. All ten recovered the original counted hits and pass or fail result. The other two had different alignments. We tested the count alone.

<!-- src: 1262, short-timing -->

## How can two stronger lines lose a match?

In each of the 28 misses, lines at normal speed could have linked. But within each window Gunfinger keeps the strongest of the lines pointing to nearly the same place in the file. No surviving pair could link.

**Table 1.** Illustrative example. In each window the two lines predict the same file position halfway between their first and last hits. Normal speed is 1.000.

| Lines | First window | Next window |
|---|:---:|:---:|
| Dropped<br><span class="would-link">Would link</span> | 1.000<br>10 hits | 1.000<br>10 hits |
| **Kept**<br><span class="cannot-link">Cannot link</span> | **0.996**<br>11 hits | **1.004**<br>11 hits |

One extra hit wins each window. The winners agree closely enough on position, but one runs 0.4% slow and the other 0.4% fast. Their speed ratios differ by **0.008**. The limit is **0.006**. Even a successful link only earns a closer look.

<!-- src: 1271, 1272, chains, methods -->
<!-- derived: (1-0.996)*100 = 0.4 -->

## Why did different speeds win?

At normal speed Gunfinger starts a new frame every 128 samples. Ten seconds is 80,000 samples, exactly 625 steps. At speeds of 0.996 and 1.004 the steps are 129 and 127 samples respectively. Neither divides 80,000 evenly. The frames cover slightly different sound after the delay, so the hits can change.

<!-- src: 1272, 1273, speeds, profile, methods -->

After scoring, we checked the same windows that formed a chain at the successful placement. At the miss, those two speeds won successive windows in **26 of 28 cases**, in either order, with key lock on (tempo changes, pitch stays fixed).

In a separate test planned before the replay, we swapped the source lines between placements at just those two speeds, with and without key lock. We adjusted their times for the delay before selecting lines in each window. All other lines stayed in place. In **25 of 28 pairs** the chain appeared where it had been missing and disappeared where it had formed. That tests the four sets of lines together. We stopped before refinement, so we don’t know which files would have passed.

<!-- src: 1270, 1271, 1272, 1273 -->

## Does the starting point matter?

We repeated the 288 pairs with both starts eight milliseconds later, half a normal frame step (64 samples). That reversed which cues lined up with the source frames on the first pass at normal speed. Of 55 source changes under shifted in the repeat, 39 lacked a chain at one placement. All 39, like the original 28, came when those frames were half a step out of line. The extra delay also moved the cue relative to both window grids, so we can’t isolate frame timing alone.

<!-- src: 1260, 1261, 1262, 1263, 1271 -->
<!-- derived: 20+35 = 55 -->

## What if we keep a pair that links?

This time we left the lines at their own placements. For a file with no surviving link in a search block, we took the linkable pair with the most hits between them. We restored whichever ends were missing and kept the ordinary winners. Then we ran the rest of the search, including confidence and reporting.

![The winners differ by 0.008. Restoring one normal line allows a link at 0.004.](figures/search-links.svg)

**Figure 1.** The lines illustrate Table 1. Either winner can link to the normal line opposite it. The two alternatives tie at 21 hits. We show one. The counts below the lines come from the separate test on 576 synthetic placements with the source indexed, using shifted at the original starts.

<!-- src: 1272, 1280, 1281, methods -->
<!-- derived: 11+10 = 21 -->

**Measured answers.** Count each of the 288 cues twice, once at each placement. A clean answer names the source alone. Of the 28 misses with a chain only at the opposite placement, all reached refinement, 27 gained the source and 22 became clean.

Across all 576 placements, **45 answers became clean and one stopped being clean**. That took us from 425 to 469. But wrong names rose from 43 to 50, affecting 46 reports instead of 39. Six new wrong names appeared beside the source and one in its place. The same seven appeared when we left the source out. We required no new wrong names, so we rejected the change.

<!-- src: 1280, 1281, 1282, 1283 -->

Starting half a step later added nine wrong names under the same comparison. The [window evidence](/research/shared-passages/#how-many-frames-support-a-window) <span class="draft-mark">Draft</span> shows why requiring two frames still let three through. The [correction to window assignment](/research/window-study-methods/#repeating-the-studies-after-the-correction) <span class="draft-mark">Draft</span> changes where pairs count on the first pass. It doesn’t restore discarded lines.

<!-- src: 1282, 1307, window-repeat -->

These repeated synthetic cues tell us how a match can disappear. We don’t know how often that happens in DJ sets. The [offline recipe](/material/unmixdb-window-test/) covers the two UnmixDB window studies. It doesn’t run these timing tests.
