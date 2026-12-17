# 0703: short plays against the 10 s window grid, both engines

**Question** (brief 128, step 3; registered in 0700). With the same audio, how much does the place of a short play on the 10 s grid alone decide whether each engine finds it, and what can a play of 20, 25 and 30 s hold at best?
**Method.** `gunfinger-eval grid` (session 29's design), now also under `--engine invariant` (commit `59d7b5c`), seeds 2280, 2281 and 2282 at 262 tracks (**seen** recordings): per seed 8 indexed tracks at 2 places each, played at a drawn speed within 6% for 10-40 s between two held-out tracks with hard cuts, the lead-in grown by 1 s per offset (0-9 s) so that only the grid moves. 48 brief plays of **23 distinct recordings**, 2,880 queries per system. Systems on the same renders: the ladder's default matcher (its report's level); R (quota 40, A40 or T3-36, from the chains); R+grid2 (R, or a detection of the second grid, windows moved 5 s, passing the same rule; `--second-grid`). Scored by `short_plays.py grid` (`work/s128/grid-table.json`). Wall times 14:28-15:53 per ladder run (rendering included) and 2:48-4:13 per invariant run on a loaded machine, indicative only.

| Length (480 queries, 48 plays) | Ladder found / lost by phase alone | R found / lost by phase alone | R+grid2 found / lost by phase alone | Plays found at every offset: ladder, R, R+grid2 |
|---|---|---|---|---|
| 10 s | 0 / 0 | 0 / 0 | 0 / 0 | 0, 0, 0 |
| 15 s | 194 / 286 | 161 / 319 | 328 / 152 | 0, 0, 0 |
| 20 s | 434 / 46 | 395 / 85 | 476 / 4 | 2, 0, 47 |
| 25 s | 480 / 0 | 478 / 2 | 479 / 1 | 48, 47, 47 |
| 30 s, 40 s | 480 / 0 | 480 / 0 | 480 / 0 | 48, 48, 48 |

- **At best**, every one of the 48 plays is found at some offset at 15 s and longer by each system; at 10 s none is. So with hard cuts the phase alone decides every miss from 15 to 25 s, and from 30 s on no play is lost.
- **20 s, by offset**: when the play exactly fills two windows (offset 0) the ladder finds 2 of 48 and R none; one second later (offset 1, 1 s in a third window) the ladder finds all 48 and R 20; from offset 2 R finds 45-48. R needs more of the third window than the ladder does (probably because a window of R counts only with a linked line, of at least 3 hits in its configuration, `min-hits=3`; not traced). Paired at 20 s: only the ladder 39, only R 0.
- **The second grid** finds 47 of the 48 plays of 20 s at every offset, and 328 of 480 at 15 s against the ladder's 194; against the ladder at 15 and 20 s it loses 33 and 4 queries and gains 167 and 46. No system makes a wrong entry on any of the 2,880 queries.
- **These are hard cuts.** The five plays of 0701 (26-30 s) had faded edges of 9-14 s; here every play from 25 s on is found at every offset by both engines but one (R misses one 25 s play at two offsets). This suggests that the fades, more than the length, put those five below the rule; 0704 tests the second grid on mixes with fades.

**Conclusion.** With hard cuts the grid's phase costs R 85 of 480 queries at 20 s (17.7%) and the ladder 46 (9.6%), and nothing from 30 s on; at 15 s it costs both most of their queries. R loses more by phase than the ladder, probably because its edge window needs a linked line. A second grid moved 5 s removes nearly all of R's loss by phase at 20 s (4 left) with no wrong entry. Limits: 23 seen recordings, hard cuts and no fades, the 262-track library.
