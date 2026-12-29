# The right break, the wrong record

You mix a vocal over a drum break. Someone sends you a tracklist that names a bootleg with that vocal already on it. The drums line up. The words come in on the right beat. What would it take to show you never played the bootleg?

An audio fingerprint can give very good evidence that a passage in a file matches the mix. A tracklist makes a further claim about how the sound got there. Sometimes even the original samples can’t settle it.

## One mix, two ways to play it

Keep the same three files in the library. One contains the backing, one the vocal and one an edit made by adding them. Play the edit on its own. Now play the backing and the vocal on separate decks with exactly the timing and levels used to make the edit.

**Table 1.** Four invented samples. Add the signed values in the middle column and compare each sum with the sample stored in the edit.

| Sample | Backing + vocal | Edit |
|---|---:|---:|
| 1 | 3 + 0 | 3 |
| 2 | 2 + 4 | 6 |
| 3 | −3 + 2 | −1 |
| 4 | 1 + (−2) | −1 |

At sample 3 the vocal makes the result **smaller in magnitude**. Subtract the backing from the mix and you recover the vocal exactly. You recover it just as well when the vocal deck was never switched on.

Let that addition hold for every sample the recorder receives, with no clipping, rounding difference or separate processing on either deck. The same recorder then gets the same input both times. Any fixed fingerprint search gets the same query and the same library. If it always answers yes or no to “Did the DJ play the edit?”, one answer must be wrong. It can leave the question open. A record of which decks were running could settle it.

This is a construction. It says nothing about how closely a DJ usually lines up two records. There are simpler ways to lose the distinction. Cut the mix before the versions diverge and even a solo play can be ambiguous. Put their only difference in opposite polarity in the left and right channels and it disappears when the channels are averaged to mono.

## Seven wrong answers from one start

<!-- src: 1422, 1510, 1511 -->

In a speed test we left the source recording out of the index. We made the queries ourselves, without a second deck. We took real music from the same starting point, changed speed and pitch together and encoded 30 seconds each time. Faster playback gets through more of the source. At seven speeds Gunfinger confidently named the same related file. **All seven answers are wrong.** They tell us how one error survives changes in speed, with only one pair of recordings behind it.

Gunfinger [pairs up peaks in the sound](/how-it-works/) and looks for matches that follow a consistent speed and offset. A match needs at least 240 hits across at least three 10-second windows for confidence. The wrong file scored 257 to 282 hits in three windows. The speed test requires zero wrong answers, so it still fails. Peaks that don’t match cost it nothing.

To see where the hits fell we searched again with just that file indexed. Hits spanned nearly the whole excerpt at every speed. Changing the index changes which common fingerprints the search skips. These traces came within one hit of each original count. The original reports didn’t save hit positions, so we can’t claim the positions were identical.

## Is a part missing from the mix?

<!-- src: 1510, 1512, 1513, 1515 -->

Suppose the candidate contains an extra part. A quiet patch in the mix means little if the DJ turned the whole record down. A more interesting case is a loud sound in the candidate that seems to be missing from the mix **while nearby frequencies still follow it**.

We compared the audio along the fitted alignment, allowing a small timing adjustment each second. In each frequency band we subtracted the median level difference over the passage. Picture a grid with time along the top and frequency down the side. We ignored cells that were quiet on both sides and counted the ones where one side was at least 10 dB louder after that adjustment.

We also required an **anchor**. Another band in the same group of four had to be active in the query, agree within 3 dB there and vary with the query that second. We required a correlation of at least 0.6 between the two level curves in that band and a standard deviation of at least 3 dB on each side.

**Table 2.** Cells with an anchor at the original playback speed. Each column counts the louder side after adjustment.

| Seconds | Candidate | Query |
|---|---:|---:|
| 0–10 | 25 | 15 |
| 10–20 | 31 | 5 |
| 20–30 | 8 | 31 |

The candidate leads in the first two sections and the query leads in the last. That pattern held at all seven speeds. Even in the middle ten, dropping the anchor requirement puts the query ahead at the original speed. Overlapping frames share samples. Thirty-one cells needn’t represent thirty-one sounds.

At the original speed, comparing the encoded query with its own source gave zero anchored excess cells on the source side. Adding a delayed copy for the middle ten seconds produced an excess on the side with the addition. But shifting the timing by half a second also produced anchored differences when we compared a signal with itself.

An anchor tells us something is still coming through nearby. It can’t establish the gain in the band we’re testing. A sustained difference can disappear into the median adjustment. Even the interpolation used to compare speeds can attenuate high frequencies. We can’t tell which layer, if any, was added or how the recordings were transferred.

<!-- src: 1514, 1516 -->

With both files in hand we could extend the alignment beyond the excerpt. We picked the largest candidate excess rate **after** comparing the eligible ten-second blocks outside all the queries. It came later in the music. Drift or a cut could also spoil that alignment. Even a perfectly distinctive passage there couldn’t tell us which version was playing in the earlier clip.

## What does a stricter check cost?

<!-- src: 1000, 1001, 1524 -->

In a separate experiment we made solo cues and blends from recordings with known file choices. We counted each confident recording once per search across copies. A direct error meant naming an unplayed version linked directly to a recording on either deck. Other errors were counted separately. We repeated the searches with the source present, with its recording missing and, where possible, with just its file removed but copies still indexed.

Across 354 searches in the main group, excluding the pilot, we counted 211 direct errors in four families of related recordings. Those errors occurred in 121 searches. **76 of those searches also named a correct recording.** A search can name several wrong versions. Finding the source doesn’t clear them.

We tried requiring five patches of close waveform agreement. It removed all 211 direct errors and cost **137 of 279 correct names**. Other errors remained. Both versions can genuinely play together, too. In a separate breakdown including the pilot and control pairs, when we mixed both files together the search with all files indexed found only 34 of 52 played recordings. Discarding one match whenever two files agree could lose a real second deck.

## Will search find the file we need for comparison?

<!-- src: 1520, 1522, 1523, 1525 -->

We went back to the same material to ask whether we could compare the evidence for a candidate when it was wrong and when it was right. This time we needed the **same two files** on both plays. We didn’t apply a filter.

Call the files A and C. Keep C as the candidate. On A’s solo cue, a confident C is wrong. On C’s own cue, it’s right. On each cue, can we start from C’s best confident match and pick A as the file to compare it with? Now swap A and C and repeat. That makes two directions per pair.

For each confident match the procedure picked another file without knowing which one we wanted. That file needed a possible or confident match sharing at least two consecutive windows with C, with at least three hits for each file in each window. It preferred the longest shared run, then more hits, then an earlier start and finally a fixed order. We checked that both alignments followed changes in speed and pitch together and left at least 480 consecutive steps of 32 milliseconds for comparison.

We used nine version pairs, covering 15 source recordings in six families, including the pilot. We left out the shared-sample and weak control pairs. For each pair we kept the other families in the index. In the **pair** column we kept only A and C from their family. In **all** we included all 32 files. The solo cues stayed the same. Their lengths varied, unlike the fixed 30-second excerpts in the speed test.

**Table 3.** Counts out of 18 directions in each index. Each single-cue row starts from all directions. The last row requires C to pick A on both cues and pass the alignment and length checks on both.

| Result | Pair | All |
|---|---:|---:|
| C confident on A | 9 | 8 |
| C confident on C | 17 | 17 |
| C confident on both | 9 | 8 |
| C picks A on A | 9 | 8 |
| C picks A on C | 17 | 5 |
| Usable on both | 9 | 2 |

With all files present, look only at the eight directions where C passed on both cues. Every time C was wrong it picked the actual source A. Checking only those mistakes would suggest we always had the comparison we needed. When C was right, it picked A again in just **two of those eight** directions.

One of the original nine directions lost confidence on A’s cue. Changing index membership can change the search itself. In the other six losses A was still eligible on C’s cue. Another file tied on run length and won on hits. Three winners were copies of C, one was a copy of A and two were other family members. Even a copy of A changes the exact file under comparison.

In the original pair order and its reverse, respectively, the usable counts were five and four with the pair, two and zero with all files. The order tells us nothing about which version has an extra part. The nine successes came from just **three of six families**, six from one family alone. The two remaining successes came from **two of six families**. The pilot accounted for two successes with the pair and one with all files.

<!-- src: 1524 -->

Leave the played recording and its copies out and the intended comparison is impossible. Yet on the same 18 directions with the rest of the 32-file panel available, ten unplayed candidates were confident and seven of those picked another file. Two picked copies of themselves. Having a second match tells us little about whether we have the missing counterpart.

## What would settle the question?

<!-- src: 1052, 1521, 1523 -->

We know which files we put into these excerpts. We don’t have independent marks for when a particular layer is audible. A second file of the same recording might just be another encode. To separate a version difference from a difference in how the music was captured, we’d want a second, independent capture of the version without the added part. Two encodes of one capture wouldn’t qualify as separate transfers.

An earlier search for relatives left ten groups to investigate. The search could have missed others. At most three had linked files that might supply such a transfer. Even calibration called for twelve fresh families including six with verified transfers. None was certified. We stopped before testing a paired score. No rule for rejecting a version came out of this comparison.

These counts describe constructed plays on previously studied music. They don’t estimate how often a DJ plays a particular version or how often a full library would supply the right comparison. The [shared-passage experiment](/research/shared-passages/) <span class="draft-mark">Draft</span> shows how even moving a cue can change which names appear.

For the bootleg, we could point to the matching break and vocal and say where they line up. To say which record was on the deck we’d need evidence that distinguishes the two ways of playing them.
