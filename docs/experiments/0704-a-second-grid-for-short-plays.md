# 0704: a second grid of windows for R's short plays, on generated mixes

**Question** (brief 128, step 4; the candidate and its criterion named in 0700 before any run). Does R+grid2 (R, or a detection of a second grid of windows moved 5 s, `--second-grid`, passing A40 or T3-36) bring R's net deficit against the ladder on plays under 31 s to at most half of R's, with no wrong entry?
**Method.** Fresh generated mixes of seed 2283 (`mixes --seed 2283 --count 32` at 262 tracks, **seen** recordings in new mixes; not the mixes that suggested the candidate): 317 plays of indexed files, 151 recordings; 82 plays under 31 s of 70 recordings, with fades of median 7.6 s in and 5.8 s out. The ladder's default matcher renders and searches them; quota 40 under the union with chains and break lines and `--second-grid` searches the same renders (build `s128-a`; `work/s128/small.sh`). Scored by `short_plays.py mixes` (`work/s128/mixes-2283.json`; a play is found when a confident entry of its cluster overlaps it). Seed 2191's mixes (0614), searched again by quota 40 with `--second-grid` (`work/s128/mixes-2191.json`), are a diagnostic only: they hold the five plays that suggested the candidate.

| Seed 2283, plays | Ladder | R | R+grid2 | Only the ladder / only R | Only the ladder / only R+grid2 |
|---|--:|--:|--:|--:|--:|
| under 31 s (82) | 68 | 60 | 70 | 8 / 0 | 5 / 7 |
| 31 s or more (235) | 235 | 234 | 235 | 1 / 0 | 0 / 0 |
| wrong entries | 0 | 0 | 0 | | |

- **The criterion holds.** R's net deficit under 31 s is 8 plays (8 against 0); R+grid2's is -2 (5 against 7), at most half of 8. R+grid2 loses none of R's plays (by construction) and adds 11 (10 under 31 s), of 11 recordings; no system makes a wrong entry in the 32 mixes, and none on the 2,880 grid queries of 0703. The ladder still finds 5 short plays that R+grid2 misses, and R+grid2 finds 7 the ladder misses.
- **The five plays of 0701 (diagnostic, seed 2191).** R+grid2 finds 4 of the 5 (The Nine, Cloud Break, Rubber Bullet, The Fear); Coma (25.9 s, 3.2 and 2.8 s at its edges) stays the ladder's alone. On those mixes under 31 s: ladder 70, R 65, R+grid2 79 of 88, no wrong entry.
- **What it costs and what it is not.** The second grid searches every query a second time (about twice the search work, not timed here). The ladder was not given a second grid, so these counts compare R+grid2 with the ladder as it is, not two engines with the same change; the ladder's own phase loss at 20 s (0703: 46 of 480) suggests it would gain too.

**Conclusion.** The second grid is a candidate for R's short-play class: on seen recordings in new mixes it turns R's deficit of 8 short plays against the ladder into a lead of 2, with no wrong entry, and it is a change of configuration (`--second-grid`, opt-in since session 116) whose rule is R's own. A later session should register it on new recordings with a null arm, both engines given the same second grid. Limits: one seed of 32 mixes at 262 tracks (82 short plays of 70 recordings), and 0703's 23 recordings with hard cuts.
