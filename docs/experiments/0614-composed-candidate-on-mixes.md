# 0614: the composed candidate on fresh generated mixes and the development mixes at NAS scale

**Question** (brief 119, step 4). On whole mixes, what does the candidate C (quota 40, A40 or T3-36, pooling across one break) find beside B (quota 40, union), P (union, pooling), version 1 (V, union) and the ladder, all on the same renders?
**Method.** Fresh mixes: 32 generated mixes of seed 2191 on the 262-track corpus library (`gunfinger-eval mixes`, build `s119-reg`; the reports index 213 files; 307 plays of 150 indexed files in 139 clusters, 12,219.9 s of indexed plays; the ladder with its default matcher, both invariant runs with `--break-lines`), scored by `score.sh` (registered, 0611: `composed.py mixes`, render identity checked, a play found when a confident entry of its cluster overlaps it). Development mixes at NAS scale (seen): saved runs, session 116's quota-40 scans with chains and break lines (`work/s116/dev`), session 118's version-1 scans (`work/s118/nasv1`) and ladder scans (`work/s118/nas`), scored with `cascade.py`'s tracklist credit (`work/s119/scripts/dev_table.py`, output `work/s119/dev-table.json`).

| Fresh mixes (307 plays) | Ladder | C | B | P | V |
|---|--:|--:|--:|--:|--:|
| Plays found | **289** | 284 | 283 | 283 | 278 |
| Confident seconds | 10,413.0 | 9,818.1 | 9,803.4 | 9,803.4 | 9,575.0 |
| Wrong entries | 0 | 0 | 0 | 0 | 0 |

- C finds one play that B misses (mix-18, Future Cut - Razor's Edge, 21 s) and loses none. C finds six plays that V misses (21-41 s each, rounded) and V finds none that C misses.
- The ladder finds five plays that C misses, each 26-30 s long (rounded; 25.9-30.3 s): mix-08 Bad Company - The Nine, mix-23 Coma, mix-25 Aphrodite - Cloud Break and Stakka & K-Tee - Rubber Bullet, mix-27 Bad Company - The Fear. C finds no play that the ladder misses.

| Development mix (NAS, seen) | Lines | Ladder | C | B | P | V |
|---|--:|--:|--:|--:|--:|--:|
| stakka-skynet-knowledge | 11 | 11, 3,361.9 s | 11, 3,338.0 s | 11, 3,338.0 s | 11, 3,338.0 s | 11, 3,328.6 s |
| razorjack-2003-03-29 | 12 | 12, 2,759.4 s | 12, 2,747.4 s | 12, 2,747.4 s | 12, 2,747.4 s | 12, 2,738.3 s |
| nocny-trans-vertical-2002-08-23 | 17 | 17, 3,793.1 s | **17**, 3,684.2 s | 16, 3,563.4 s | 16, 3,563.4 s | 17, 3,617.1 s |

- Cells give tracklist lines identified and credited seconds. On nocny, A40 or T3-36 adds the line that the union misses (Bullet Proof - Anthrax, 0610). Pooling adds nothing on these three mixes.
- Every system's confident entries are credited, with one exception: V names Klute - We R The Ones (Klute Remix) at 3,160-3,210 s of nocny, where the tracklist has the VIP. `docs/pair-verdicts.txt` holds this pair as `different`, so it falls in group (c).

**Conclusion.** On fresh mixes and on the development mixes, C finds at least what B and V find and adds no wrong entry. The ladder still finds the most plays and seconds: on fresh mixes it finds five short plays (up to 30.3 s) that C misses. Limits: one seed of 32 mixes, and the development mixes are seen data.
