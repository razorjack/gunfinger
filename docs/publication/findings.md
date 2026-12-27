<!-- Seventh draft. The source comments refer to the experiments and research notes mapped in paper/claims.md. -->

# Why a short play can miss the tracklist

A DJ cuts to another record for 15 seconds, then cuts back. You recognise the tune. Gunfinger finds hundreds of matching sounds from the right record. Why might it leave the name off the list?

Try counting in tens. If the record comes in at second 2 and leaves at second 17, you hear it in two ten-second windows. Keep the music exactly where it is and put boundaries at seconds 5 and 15. Now the record plays across three windows. That third window can decide whether Gunfinger prints the name.

<!-- src: 0790, adr-0028 -->
<!-- derived: 2+15 = 17 -->

## Can we count again instead of searching again?

We made [702 short plays from public recordings](/material/unmixdb-window-test/). We inserted a track between passages of another, sometimes cutting straight in and sometimes fading over three seconds. Each of 117 tracks played for 15, 20 and 25 seconds both ways, slowed by 3%. We knew the start and end of every play, even the ones the search missed.

The original matcher (v2) found 463 and missed 239. We moved every window by five seconds and searched again, letting Gunfinger estimate the speed and position of each record afresh. That recovered 96 misses.

Then we went back to the first search. We kept the possible matches and picked the best timing group again inside each new window. **That recovered 94 of the same 96 plays, plus six others.** Two 15-second plays with crossfades passed only with the second search. Counting the original successes, searching twice found 559 plays and the recount found 563.

Every approach found at least one play of the same 114 of 117 recordings. Each recording had six chances, in separate queries. A different question is how many misses *could* pass if we knew where each play was and could choose the best window placement for it. We counted hits timed inside the play and tried every placement. That gave 165 possible recoveries.

<!-- src: 0850, 0851, 1010, 1011, 1031, 1071, sufficiency -->

## Which hits changed?

A hit means a pair of peaks in the mix has the same fingerprint as a pair in a reference file. At the right playback speed, the two recordings should line up. Some hits point a little earlier or later in the file. In each window Gunfinger counts the largest group that agrees on timing to within two frames. A group needs at least three hits. The default asks for 240 counted hits in at least three windows.

[Move the windows on a measured example](/how-it-works/#windows). This example uses different music we’d studied earlier. With the play starting at 10 seconds, 633 of 648 hits count. After the shift, 15 join the count and four leave. Neighbouring groups now compete in the same window. That gives 644. Moving the windows leaves the available hits in place. Sliding the play loads a fresh render of the example, so the hits can change too.

<!-- src: adr-0001, adr-0008, adr-0028, 0882, grid-example -->

We checked the public rescues again using only hits timed inside the play. Choosing the groups afresh still recovered 94 of 96. Then we kept just the entries that had counted inside the play originally. If every one had to survive, only 48 of 96 passed. We later allowed hits to drop out without letting any new ones in. Another 46 plays earned credit, bringing the total to 94 of 96. The unrestricted recount picked exactly the original in-play hits on just 33 of those 94 plays.

The first test of placement was planned before the searches. We paired the rescues and traced individual hits afterwards. Repeating the v2 recipe gave the same results on the same music. Trials with the target left out of the index returned no confident file. There were few chances here to mistake one version for another.

<!-- src: 0850, 0851, 1011, 1021, 1030, 1031, 1071, fixed-hits -->

## What happens when two records overlap for longer?

We generated 5,616 further plays of the same 117 recordings. We varied the surroundings, start, speed and fades. Searching twice found 3,093 plays and the recount found 3,062. Of the 691 gains from searching again, the recount kept **631**, lost 60 and added 29 others. Our test of whether it kept more than 90% remained unresolved, both overall and on the seven-second fades.

Earlier winners inside the play could still supply enough hits on 619 of those 691 plays if some could drop out. They all survived on 366. The unrestricted recount chose exactly that earlier set on 272.

Now give a 15-second play seven seconds to fade in and seven to fade out. That leaves only one second at full level. Each method found **19 of 936** plays. Between them they found **20**. On the 916 misses, removing the other music during the play let the two searches find 224. Starting with the faded track alone and removing the fades raised the count from 222 to 568. The two changes start from different sounds and can help the same play.

<!-- src: 1080, 1081, 1101, 1111, blends -->

## Did we find more music or the same music more often?

The extension put each blend at two starts five seconds apart. Of 660 extra answers from the recount, 611 filled in a missing start. Only 49 reached a blend we missed at both starts. The [paired results](/research/short-plays-and-window-placement/#table-3) <span class="draft-mark">Draft</span> also count the 1,213 blends the recount missed twice.

We’ve since corrected how the search assigns peak pairs near a window boundary. With that change (v3) the recount found 562 instead of 563 in the first study. All 94 shared gains still passed with losses allowed. Keeping every earlier winner worked on 49 instead of 48. The recount still selected exactly those earlier hits on 33. The extension kept the same answers even though strict retention fell from 366 to 365.

<!-- src: paired-starts, window-repeat -->

## Would two windows do?

In a much larger private collection the recount recovered 469 of 476 plays gained by searching again, even when we required the exact recording. Seven passed only with the second search and ten only on recount. That comparison covered 5,600 generated plays. You can try the recount with `identify --window-rule shifted`. It’s off by default. The command keeps the original time span. The public test timed each new match from the hits that counted. A match must pass the full rule in at least one of the two arrangements.

For the 4,000 private plays lasting 11 to 25 seconds we also tried two other ways to get enough windows. We could require just two, or pool windows from both arrangements, counting each hit only once. At 240 hits the two-window rule found 3,643 plays and pooling added four without losing any. On the 702 public plays the counts were 629 and 630, also with no losses.

<!-- src: 0790, 0794, 0795, 0908, 1042, 1072, scoring, adr-0028 -->

How low could we set the hit threshold? We used 419 calibration queries with the played recording left out. Searching twice at 240 hits, pooling at 200 and two windows at 187 each named a related version on 108 queries. That counted a query just once however many wrong files appeared.

In the planned comparison on the 4,000 private plays, pooling at 200 found 3,772 plays against 2,894 for two searches. Of the 878 extra plays on balance, 874 lasted just 11 or 15 seconds. Two windows at 187 found 3,792. What a listener gains depends on how often a DJ makes cuts that short.

<!-- src: 0790, 0792, 0794, 1042, scoring -->

## What if a remix shares those seconds?

We tried passages that we knew two versions shared. We started each cut at ten different offsets and varied which copies were in the index. This time we counted **each wrong file in each result**, including a wrong version named alongside the right one.

On the first group of passages, across 1,120 results, the default made 169 such errors, the recount 175 and two searches 179, all at 240 hits. In a later replay at the thresholds used for calibration, pooling made 258 errors and the two-window rule made 281. They affected 218 and 241 results respectively. In the second group, across 760 results, all those counts were zero. The same nine families of recordings supplied the calibration queries and both groups.

<!-- src: 0830, 0832, 0905, 1040, 1041, 1042, scoring -->

On intact excerpts from 3,000 recordings we meant to leave out, pooling at 200 added files beyond the default on three recordings, searching twice on two and the recount at 240 on none. The default and the recount still flagged six recordings apiece. We also tried random passages from 1,400 new recordings with relatives by name. Across the planned rules, only six recordings produced a version name. None of the comparisons had enough added cases. Neither test gave us enough mistakes to rank the rules reliably.

<!-- src: 0920, 0921, 0940, 0941 -->

When we listened later, we found that a copy of one of those 3,000 recordings was still in the index. And a file with the same name as the source could be the wrong version. The counts above keep the original labels.

Imagine a DJ plays a tune and the list gives you both the original and a remix. The right file is there, but which did the DJ play? In a [test with synthetic sounds](/research/shared-passages/) <span class="draft-mark">Draft</span> we copied part of each cue into two other files. On 576 queries the shift found the source 105 more times. It gave us just six more answers with the source alone, because it also picked up the unplayed files. We don’t know how often that happens in real sets.

<!-- src: 1151, 1162, listening, passage-results -->

## What you can check

The [recipe](/material/unmixdb-window-test/) takes you from the public audio through the search, then shows how to pair the recoveries and check which hits suffice. The original command ran 34 checks. The [extended command](/material/unmixdb-window-test/#repeat-both-studies-offline) repeats both studies offline. Both need a compatible checkout, which we still have to verify for distribution. Choose the [matcher version](/material/unmixdb-window-test/#which-matcher-produced-the-numbers) first. The separate v2 [offline check](/material/#kit) repeats 40 comparisons on saved evidence. The three data files are withheld, so you need a checkout to rebuild them. The private counts depend on evidence we haven’t released. Even without names, the timing of hits could identify a recording.

<!-- src: 0931, 0933, 0934, 1021, 1031, 1062, 1071 -->

In two real public mixes the search found 31 of 33 tracklist positions. None of the pair search’s reported spans was shorter than 30 seconds. A span can bridge a gap and a missed play leaves no span at all. To measure what changes for a listener we need to time the short plays by ear before searching. We also need to follow the record through the set. If the DJ brings it back for three minutes later, recovering the first cut might add no new name.

<!-- src: 0870, 0871, 0872, 0874 -->

Read [the window study](/research/short-plays-and-window-placement/) <span class="draft-mark">Draft</span> for the paired counts or [the engine comparison](/research/comparing-fingerprints/) <span class="draft-mark">Draft</span> for the effect of changing the error limits.
