<!-- Website draft. See claims.md for registrations and aggregate sources. -->

# When the right record comes with a wrong name

Suppose a DJ plays the original mix. Your library also has a remix with the same drum break. If the tracklist names both, you’ve found the record you wanted. You’ve also been told the DJ played a remix you never heard.

We can ask three separate questions. Did the source file appear? Did an unplayed file appear **instead of** the source, or **beside** it? Could the sound we heard tell the files apart? We tested this with signals we made ourselves, then checked what we could learn from listening to selected matches on music.

## One play, two unplayed files

We generated 24 families of pulsed tones. In each family we copied 30 seconds from one file into two others at different offsets. We took short excerpts, or *cues*, from the source. Each included some sound unique to that file, either at the start or at the end. We varied the start time and tried cuts, fades and blends. Substituting either of the other files changed the samples in every one of these 576 queries.

We searched the three files and an unrelated fourth. The default needs 240 hits across at least three ten-second windows. The shifted rule also accepts a match that passes the same test five seconds later on the first search’s evidence. We counted each confident file once per query, even if Gunfinger grouped files together for display. Only the source earned credit. A **clean answer** named the source alone.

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

## Why the totals are so close

**Table 2.** Each duration has 288 queries with the source indexed. “Found” includes answers with extra files.

| Cue and result | Default | Shifted |
|---|--:|--:|
| 15 s found | 128 | 233 |
| 15 s clean | 116 | 218 |
| 24 s found | 288 | 288 |
| 24 s clean | 96 | 0 |

All the additional source credits came on the shorter cues. The change in clean answers was **+102** on those cues and **−96** on the longer ones. At 24 seconds the shift named both unplayed files on every query. Even perfect source recall left us without a single clean answer.

The shorter cues shared 12 seconds and the longer ones shared 18. The unique part grew from three to six seconds too. We changed the passage and its duration together. Cues overlap within a family, and we reused each cut across conditions. This fixed synthetic challenge shows how a count can go wrong. How often it happens in DJ sets remains unknown.

<!-- src: 1150, 1151, signals, passage-results -->
<!-- derived: 218-116 = 102 -->
<!-- derived: 96-0 = 96 -->

### What if the entire cue is shared?

On a separate 288 cues we could substitute either relative and reproduce every sample. With the source indexed the shifted rule named the source on 278 queries and never named it alone. We know which file we used to make each query. A listener given just those samples has no way to choose among the three. We count these as compatible explanations separately from errors on partial cues.

<!-- src: 1151, passage-results -->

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
