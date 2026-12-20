# 0908: session 137's fresh panel, read for the one-search rules

**Question** (brief 148, step 5). What session 137's registered panel of new recordings (0794, branch `s137-window-rules` at `523770cb`) says about the rules this session builds, and what it does not.

**Material.** 0794's panel (`s137-panel-seed-2360`): 400 present and 200 absent recordings new to the ledger, plays of 11.0-44.1 s at -3%, cut or with 3 s crossfades, 9,000 queries searched once with `--ladder-evidence`. 0794 registered one comparison, L+S at 240 against V3 at 200, both matched to 108 related versions named on the shared panels. The other rules here are replayed by `window_vote.py replay-at` from the same evidence (`work/s148/scoring/fresh-replay-at.json`); they were not registered on this panel, and they were read after it was scored.

| Rule | Plays of 11.0-25 s (4,000) | 11.0 s cut / faded | 15 s cut / faded | Paired with L+S: only this / only L+S | Queries naming a related version (of 419) | Absent arm: (d) pairs |
|---|--:|--:|--:|--:|--:|--:|
| L 240 | 2,418 | 12 / 0 | 172 / 66 | - | 105 | 1 |
| L+S 240 | 2,894 | 33 / 0 | 358 / 109 | - | 108 | 1 |
| L2r 240 | 2,897 | 34 / 0 | 360 / 110 | 10 / 7 | 106 | 1 |
| W2 240 | 3,643 | 375 / 109 | 396 / 368 | 752 / 3 | 106 | 1 |
| V3 242, or L | 3,642 | 377 / 105 | 396 / 369 | 751 / 3 | 106 | 1 |
| V3 200 (0794) | 3,772 | 388 / 203 | 399 / 384 | 879 / 1 | 108 | 2 |

Accepting today's rule beside V3 at 242 changes no count of plays here (checked play by play) and adds one query naming a related version (V3 at 242 alone: 105, as 0904 quoted).

**What it says.** Three things hold on this panel's new recordings, beside 0794's registered reading (V3 at 200 ahead of L+S by 21.95 points [21.18, 22.68]). (1) L2r at 240, the second grid's decision on the first search's hits, finds as many plays as the two searches (2,897 against 2,894; 10 found only by L2r and 7 only by L+S), naming a related version on 2 fewer queries: the second search adds almost nothing (0794: 7 of 5,600 plays need its own evidence). (2) W2 at 240 and V3 at 242 find totals one play apart (3,643 and 3,642; 4 plays only W2 finds and 3 only V3; 751-752 that L+S misses, mostly of 11.0 and 15 s), about 26% more than L+S, and name a related version on fewer queries (106 each against 108). (3) None of the three names more (d) pairs on the absent arm than L+S; their strongest unexplained (d2) file on session 135's 3,000 absent recordings keeps a margin of +20 (L2r), +24 (W2) and +1 (V3 at 242), against +12 for L+S (0795's table; V3 at 242's +1 is its choice in 0903).

**What it does not say.** No rule but V3 at 200 was registered here, so the other rows are readings of seen data, not tests; V3 at 242 and the 20-play tie band of 0904 were set after this panel was scored. The plays are generated between passages of unindexed recordings at -3%; real mixes are 0900's part 4 and session 145's. Wrong result files on shared material are counted on the shared panels (0905), not here.

**Limits.** One panel, one seed, one speed; the related-version measure counts 0790's 419 queries of 9 families on which a rule names at least one related file.
