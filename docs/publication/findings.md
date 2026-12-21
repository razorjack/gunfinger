<!-- Fourth draft. The source comments refer to the experiments and research notes mapped in paper/claims.md. -->

# Why a short play can miss the tracklist

A DJ cuts to another record for 15 seconds, then cuts back. You recognise the tune. Gunfinger finds hundreds of matching sounds from the right record. Why might it leave the name off the list?

Try counting in tens. If the record comes in at second 2 and leaves at second 17, you hear it in two ten-second windows. Keep the music exactly where it is and put boundaries at seconds 5 and 15. Now the record plays across three windows. That third window can decide whether Gunfinger prints the name.

<!-- src: 0790, adr-0028 -->

## Can we count again instead of searching again?

We made [702 short plays from public recordings](/material/unmixdb-window-test/). We inserted a track between passages of another, sometimes cutting straight in and sometimes fading over three seconds. Each of 117 tracks played for 15, 20 and 25 seconds both ways, slowed by 3%. We knew the start and end of every play, even the ones the search missed.

Gunfinger found 463 and missed 239. We took the hits timed inside each missed play and tried every placement of the windows. **165 misses could pass somewhere.** We could pick a different placement for each play because we knew what was playing when.

For an unfamiliar mix we need a rule we can choose in advance. We moved every boundary by five seconds and searched again, letting Gunfinger fit the speed and position of each record afresh. That recovered 96 misses. Then we checked which of those plays we could get just by counting again on the original alignments.

**The recount found 94 of the same 96 plays.** Two 15-second plays with crossfades passed only with the second search. Six more plays passed only on recount. Both methods kept the original 463, so the final scores were 559 for two searches and 563 for one search with a recount.

<!-- src: 0850, 0851, 1010, 1011, rescues -->

## Which hits changed?

A hit means a pair of peaks in the mix has the same fingerprint as a pair in a reference file. At the right playback speed, the two recordings should line up. Some hits point a little earlier or later in the file. In each window Gunfinger counts the largest group that agrees on timing to within two frames. A group needs at least three hits. The default asks for 240 counted hits in at least three windows.

[Move the windows on a measured example](/how-it-works/#windows). At the initial play start, 633 hits count. After the shift, 15 join the count and four leave. Neighbouring groups now compete in the same window. The available hits stay put.

<!-- src: adr-0001, adr-0008, adr-0028, 0882, true-play.json (first evidence at phase 5) -->

We checked the public rescues again using only hits timed inside the play. Choosing the groups afresh still recovered 94 of 96. Then we kept just the entries that had counted inside the play originally. If every one had to survive, only 48 of 96 passed. In a later check on the other 46, enough hits and windows remained even after a few hits dropped out.

The first test of placement was planned before the searches. We paired the rescues and traced individual hits afterwards. Repeating the recipe gave the same results on the same music. Trials with the target left out of the index returned no confident file. There were few chances here to mistake one version for another.

<!-- src: 0850, 0851, 1011, 1021, 1030, 1031, fixed-hits -->

## Would two windows do?

In a much larger private collection the recount recovered 469 of 476 plays gained by searching again, even when we required the exact recording. That comparison covered 5,600 generated plays. You can try the recount with `identify --window-rule shifted`. It’s off by default. A match must pass the full rule in at least one of the two arrangements.

For the 4,000 plays lasting 11 to 25 seconds we also tried two simpler ways to get enough windows. We could require just two, or count windows from both arrangements together, counting each hit only once. At 240 hits the two-window rule found 3,643 plays and pooling found 3,647. Searching twice found 2,894.

<!-- src: 0790, 0794, 0795, 0908, 1042, scoring, adr-0028 -->

How low could we set the hit threshold? We used 419 calibration queries with the played recording left out. Searching twice at 240 hits, pooling at 200 and two windows at 187 each named a related version on 108 queries. That counted a query just once however many wrong files appeared.

In the planned comparison, pooling at 200 found 3,772 plays against 2,894 for two searches. Of the 878 extra plays on balance, 874 lasted just 11 or 15 seconds. Two windows at 187 found 3,792. What a listener gains depends on how often a DJ makes cuts that short.

<!-- src: 0790, 0792, 0794, 1042, scoring -->

## What if a remix shares those seconds?

We tried passages that we knew two versions shared. We started each cut at ten different offsets and varied which copies were in the index. This time we counted **each wrong file in each result**, including a wrong version named alongside the right one.

On the first group of passages, across 1,120 results, the default made 169 such errors, the recount 175 and two searches 179. In a later replay at the thresholds used for calibration, pooling made 258 errors and the two-window rule made 281. In the second group, across 760 results, all those counts were zero. The same nine families of recordings supplied the calibration queries and both groups.

<!-- src: 0830, 0832, 0905, 1040, 1041, 1042, scoring -->

On 3,000 new recordings left out of the index, pooling at 200 added files beyond the default on three recordings, searching twice on two and the recount at 240 on none. We also tried random passages from 1,400 new recordings with relatives by name. A rule named a version on only six recordings. Neither test gave us enough mistakes to rank the rules reliably.

<!-- src: 0920, 0921, 0940, 0941 -->

## What you can check

The [recipe](/material/unmixdb-window-test/) takes you from the public audio through the search, then shows how to pair the recoveries and check which hits suffice. The separate [offline check](/material/#kit) repeats 40 comparisons on saved evidence. The three data files are withheld, so you need a checkout to rebuild them. The private counts depend on evidence we haven’t released. Even without names, the timing of hits could identify a recording.

<!-- src: 0931, 0933, 0934, 1021, 1031 -->

In two real public mixes the search found 31 of 33 tracklist positions. None of its reported spans was shorter than 30 seconds. A span can bridge a gap and a missed play leaves no span at all. To measure what changes for a listener we need to time the short plays by ear before searching. We also need to follow the record through the set. If the DJ brings it back for three minutes later, recovering the first cut might add no new name.

<!-- src: 0870, 0871, 0872, 0874 -->
