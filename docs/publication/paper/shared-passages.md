<!-- Website draft. See claims.md for registrations and aggregate sources. -->

# When the right record comes with a wrong name

Suppose a DJ plays the original mix. Your library also has a remix with the same drum break. Gunfinger names both. You’ve found the right record, but the tracklist now says the DJ played a remix you never heard.

In a controlled test we could make the extra name disappear just by moving two seconds of silence from the end of the recording to the start. On a different cue the same move **added** wrong names.

## What changes when the cue starts later?

We made 24 families of pulsed tones. Each library held the source, two files with a passage copied from it at different offsets, and an unrelated file. We call the two files with copies *relatives*. A query is the recording we search. It includes a short play of the source, or *cue*, and silence on either side.

To isolate copy length, we kept the same 288 queries with 24-second cues and changed only the two relatives. We shortened the part they shared with each cue from 18 to 12 seconds. With the source indexed, Gunfinger’s shifted rule went from naming a relative on all 288 queries to **93 of 288**. At the two starts we tried (2 and 6.992 seconds), all 93 had the shared part at the end. Was it the end of the cue that mattered, or where it fell on the clock?

<!-- src: 1150, 1200, 1201, length-study -->

Gunfinger divides the query into 10-second windows. A confident match needs at least 240 matching fingerprints, or *hits*, across at least three qualifying windows on one alignment. The default counts from zero. The optional `--window-rule shifted` accepts a pass on **either** the original grid or a second grid with boundaries five seconds later. It never adds the two counts together.

We kept the 12-second copies and tried two starts in a 32-second recording. Each strip below represents a different 24-second cue. For each of the same 24 families we tried a cut, a fade and a blend, giving 72 queries per strip at each start. Compare each strip with itself. Moving the silence leaves the cue samples intact. We searched each placement afresh, so the alignments and hits could change.

<!-- src: adr-0028, 1210, 1212, placement -->

![Two starts for each cue, with the shared half striped](figures/cue-placement.svg)

**Figure 1.** Under the shifted rule, move the start from 2 to 4 seconds. With the copy last, the number of queries with an extra name falls from **47 to 0**. With the copy first, it rises from **0 to 53**. Each count is out of 72. The source appeared every time. The original grid alone never named a relative at either start.

<!-- src: 1210, 1212, placement -->

The shared ending moved from 14–26 s to 16–28 s. It no longer crossed the 15 s boundary. The shared opening moved from 2–14 s to 4–16 s and crossed that boundary for the first time. In each case the extra names came when the copy reached into three windows on the second grid.

We saw **100 changed answers**. On 47 queries the extra names disappeared. On 53 others a relative appeared. The net increase was only **six affected queries**. A query can name both relatives. Counting each extra file once per query, we dropped 75 wrong names with the copy last and added 83 with the copy first.

<!-- src: 1212, placement -->
<!-- derived: 47+53 = 100 -->
<!-- derived: 4+24 = 28 -->

What if we move the cue by a whole window so the boundaries cut it at the same places? On shorter cues [ten seconds of silence could even cost us the source](/research/search-timing/) <span class="draft-mark">Draft</span>.

### Can the boundaries predict every extra name?

We thought a copy had to cross two boundaries on one grid. Another placement in the same study contradicted that prediction. In a 36-second recording the cue started at 3.008 s. With the copy last, the splice in each relative lined up with **15.008 s**, just past the boundary. The source played straight through. Yet six queries in two families produced nine wrong query-file pairs, the same nine with and without the source indexed.

We replayed those cases to trace the hits on all nine alignments. A hit matches a pair of peaks in the cue to a pair in a file. It counts at the time of the first peak in the cue. Two peaks just before 15 s each paired with the same two later peaks. Those **four hits** formed a qualifying group in the 5–15 s window, which needs at least three. Both early peaks came from one 128 ms analysis frame in the continuous cue. The frame began before 15.008 s and ended after it.

We removed hits whose first peak came from any frame crossing that time and selected the groups again on the same alignments. All nine still had at least 240 hits, but only two windows qualified. The frame’s timing can’t tell us which samples produced the peaks.

<!-- src: 1212, 1220, 1221, boundary-study, adr-0028 -->

## How often was the source the only answer?

In the original test we copied 30 seconds from the source into each relative. We tried 15- and 24-second cues with unique sound at one end. Substituting either relative changed the samples in every one of these 576 queries. We counted each confident file once per query, even if Gunfinger grouped files together for display. Only the source earned credit. A **clean answer** named the source alone.

<!-- src: 1150, 1151, signals, adr-0028 -->

**Table 1.** Each column divides the same 576 queries with the source indexed. A relative here is one of the two files containing the copied passage.

| Files named | Default | Shifted |
|---|--:|--:|
| Source alone | 212 | 218 |
| Source and relatives | 204 | 303 |
| Relatives alone | 0 | 5 |
| None | 160 | 50 |

The source appeared on 416 queries by default and 521 with the shift. That’s **105 more source credits but only six more clean answers** on balance. A relative appeared on 204 queries by default and 308 with the shift. Counting both relatives when both passed gives 396 and 598 wrong query-file pairs. The shift added 202 such pairs across 104 newly affected queries. It dropped no source or relative.

Removing the source from the index left the same relatives on exactly the same partial cues. A file that appeared beside the source could now be the only lead a DJ had.

<!-- src: 1151, passage-results -->

### Why did clean answers change so little?

**Table 2.** Each duration has 288 queries with the source indexed. “Found” includes answers with extra files.

| Cue and result | Default | Shifted |
|---|--:|--:|
| 15 s found | 128 | 233 |
| 15 s clean | 116 | 218 |
| 24 s found | 288 | 288 |
| 24 s clean | 96 | 0 |

All the additional source credits came on the shorter cues. The change in clean answers was **+102** on those cues and **−96** on the longer ones. At 24 seconds the shift named both unplayed files on every query. Even perfect source recall left us without a single clean answer.

The shorter cues shared 12 seconds and the longer ones shared 18. The unique part grew from three to six seconds too. Here the cue and the shared part grew together. We reused families and overlapping cues throughout. These tests establish neither a minimum copy length nor an error rate for DJ sets.

<!-- src: 1150, 1151, signals, passage-results -->
<!-- derived: 218-116 = 102 -->
<!-- derived: 96-0 = 96 -->

### What if the entire cue is shared?

On a separate 288 cues we could substitute either relative and reproduce every sample. With the source indexed the shifted rule named the source on 278 queries and never named it alone. We know which file we used to make each query. A listener given just those samples has no way to choose among the three. We count these as compatible explanations separately from errors on partial cues.

<!-- src: 1151, passage-results -->

## How many frames support a window?

Several hits can start at the same peak, and several peaks can come from one frame. In the [search timing test](/research/search-timing/#what-if-we-keep-a-pair-that-links) <span class="draft-mark">Draft</span> we tried keeping a pair of lines that could link. With the source indexed, shifted added seven wrong files at the original starts and nine after another 64 samples. We checked two ways to remove weak evidence on the historical v2 fits.

First we used the known boundary of the copy. Removing anchors whose analysis frames crossed that boundary and choosing the winning groups again removed all seven new errors at the original starts. None needed the exact four-hit pattern in the earlier example. Two older errors survived and two correct source calls fell below 240 hits. We wouldn’t know the boundary in a new mix.

<!-- src: 1282, 1291, 1293, 1294, diversity -->

Next we discarded every winning group supported by just one anchor frame, **without replacing it**. At the original starts all seven additions disappeared. At the later starts three of the nine survived. Each used three hits from three anchors in two frames. All three came from one family. They named an unplayed file alongside the source and substituted it when we omitted the source.

To compare like windows, we took cues with the unique passage first and files with just one passing grid of three windows. We compared the first window on wrong calls with that on correct source calls at the same phase and selection. Under shifted the errors had 3–4 hits in one or two frames. Correct calls had at least 17 hits in at least 11 frames. **No controls matched on hit count.** We can’t tell whether counting frames adds information once we know the number of hits.

<!-- src: 1307, 1372, diversity -->

### What did the same check cost on music?

On the 5,616 UnmixDB blends, 30 winning windows on passing shifted-rule grids used one frame. After we dropped those windows, ten grids still passed. Of the 20 that failed, another grid saved the file 13 times. **Seven correct answers disappeared** on five targets. Each lost the first of three windows, leaving 323–486 hits in the other two. The default alone lost ten correct answers. There were no wrong names here for the check to remove.

Restoring compatible lines as well gained eight clean answers under shifted but still lost those seven. We required at least 12 gains and no losses. Neither change entered Gunfinger.

<!-- src: 1300, 1303, 1304, 1373 -->

We also looked back at the 660 extra credits from counting on both grids. The weakest window had a median of 28 hits from 13 frames on the 611 plays that completed a pair of starts. On the 49 that first reached a blend the medians were six hits and five frames. Just two completions and one first credit depended on a single frame. These counts describe v2. The corrected search kept all 660 credits but changed first-search lists on 25 of them. We haven’t measured frame support there or established a way to distinguish versions on real mixes.

<!-- src: 1373, diversity, paired-starts -->

## What listening changed

On music, two files can be copies of one recording. A different recording can still give the right title under our evaluation rules. A remix can be the wrong version, and two different tunes can share a sample. An artist or title in common is only a clue.

After scoring, one listener judged 87 selected file pairs. We checked the answers against the exact pairs in saved summaries, without extending a judgement to other files with similar names. A cluster’s representative file needn’t be the file that supplied the excerpt. The selections included deliberate examples and a sample drawn with unequal probabilities. Two answers remained uncertain. We kept the original scores and intervals throughout.

<!-- src: 1160, 1162, listening, adr-0022 -->

### Was the source really absent?

In the [window study](/research/window-study-methods/#what-matching-one-error-count-leaves-out) <span class="draft-mark">Draft</span> we tried leaving the played recording out of the index. A copy left behind spoils that test even if the search never finds it. A different recording that earns title credit can change the score while the source recording is still absent.

- **Repeated short plays and controls.** One of 200 recordings still had a copy in the index, affecting 15 of 3,000 omission queries. Two searches returned that copy six times and pooling at 200 hits returned it eight times. On the separate 4,000 short plays with the source indexed, pooling added two wrong-version names over the default. The summaries don’t show whether the source also passed on either play.
- **Intact excerpts.** Here 3,000 queries represented 3,000 recordings. One still had an indexed copy. The default and shifted rules each flagged seven recording-file pairs across six recordings. Searching twice added two pairs. One qualifies for a previously approved title credit still awaiting application. The other adds a wrong version to a recording already flagged. Accounting for that credit alone would leave one extra wrong file and no newly affected recording.
- **Random passages.** We found indexed copies for at least four of 1,400 recordings. Those four compromised 12 of 4,200 omission queries. The same file pairs recur across studies, so the counts of failed omissions overlap.

<!-- src: 0794, 0921, 0941, 1162, listening -->

### Was the wrong version the only answer?

On the random passages, the original score distinguished versions by name from files with the same name. Of six pairs labelled as versions, four were wrong versions by ear, one was a copy and one earned title credit. Two more wrong versions turned up among the nine same-name pairs. Four of those nine had no direct judgement.

With the source indexed, the default named a version on six plays under the original definition. On one it missed the source. That was a wrong version by ear. On the other five it named both. The shifted rule named a version beside the source on all six and on one additional play. That addition was a wrong version too. We can’t make the same split for the same-name files because their summaries lack per-play source credit. All four planned comparisons fell short of the required five recordings with additions of the specified kind.

<!-- src: 0940, 0941, 1162, listening -->

What could distinguish an edit from a DJ playing its parts together? [The right break, the wrong record](/research/which-record-played/) <span class="draft-mark">Draft</span> works through an example and checks when search finds both files for comparison.

## Can we recover more faded plays safely?

We tried two changes on development recordings from UnmixDB. Both had to recover plays without adding wrong names. Both failed that test and remain outside the CLI.

**Look for quieter sounds.** We raised the query by +6 dB only when refining an alignment. This can bring peaks above an absolute power floor. It also raises the competing music. On a separate batch of 936 blends lasting 15 seconds, two searches went from 18 to 28 credits, gaining ten plays on five of 117 targets with no losses. The difference was +1.07 percentage points [95% paired interval +0.21 to +2.14], resampling targets. Any overlap with the exact file earned credit.

<!-- src: 1140, 1141, gain -->

**Check the predicted spectrum.** On the earlier window study’s 936 heavy blends, 385 placements missed by the shifted rule had a candidate that could earn credit if accepted. That was a ceiling on additional recoveries for this proposal. We hadn’t tested whether the candidates could be distinguished from errors.

We then used 240 blends of 15 seconds, varying the start and background level four ways for each of 60 target files. Nearly all the music had appeared in earlier tests. We searched each query in ten catalogues, including ones with a synthetic alternative containing the central 8, 10, 12 or all 15 seconds. We required a one-to-one match to the source with intersection over union of the time intervals at least 0.30 and no extra detection for a clean answer.

We checked whether power at predicted peaks stood out from nearby times and frequencies on the fitted alignment. To add a match to the shifted rule, the score had to exceed both zero and the highest unsafe score across these same tests. Any addition on a complete copy counted as unsafe, even a correct origin. The best correct score, **9/28**, tied a full copy on the very same query with the source omitted. The rule gained **zero of 240** clean answers against a required twelve. It stayed at four. The cut used the errors on this batch, so it gives no independent estimate of safety.

<!-- src: 1170, 1171, 1173, contrast -->

**Try the gain on the same challenges.** Our primary test required the default to gain clean answers on the 576 partial cues with the source indexed. It stayed at 212. Raising the level changed no confident file under any of the three rules on either index for those cues. On the same 240 blends used for the spectrum test, the default stayed at two clean answers in the source catalogue. The shifted rule and two searches each went from four to five, gaining the same play. Neither challenge showed extra errors on partial copies.

For that one play, both full-copy catalogues had given blank answers before the gain. With gain, each rule named the full copy beside the source when both were indexed, and in place of the source when we omitted it. That makes two new wrong query-file pairs per rule across the two catalogues. Counting the source too gives three new assertions per rule on indistinguishable audio. The test rejected even one such addition. These results tell us little about natural remixes where some distinctive sound survives.

The [offline recipe](/material/unmixdb-window-test/) repeats the two window studies. It doesn’t run these development tests or the listening audit. See the [open questions](/research/short-plays-and-window-placement/open-questions/) <span class="draft-mark">Draft</span> for what a new comparison would need.

<!-- src: 1180, 1181, passage-results -->
