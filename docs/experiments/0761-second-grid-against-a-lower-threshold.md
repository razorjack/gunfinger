# 0761: the second grid against a lower threshold matched in related versions named

**Registered in 0760** (commit `f03ddea`), scored once by `grid_cost.py score` (`work/s134/score.sh`, output `work/s134/score.json`, `.txt`; the trial reading of 2026-12-17 in `score-trial.*`, identical for every count below). Saved detections of 0712 (build `s129-a`; 900 brief plays of 15, 20 and 25 s between two passages of a left-out recording, cut or with 3 s crossfades, at -3%, on **150 new recordings**); the matched rules from the shared panels (419 queries, 22 seen recordings in 9 families): L+2 at 240 names 109, the ladder without a grid names 107 at **H\* = 187**; L+2 names 105 at **H2\* = 249**, as the ladder at 240.

**Primary: L+2 at 240 against L at 187: 777 against 637 of 900, +15.6 points [+13.3, +17.8] (150 recordings): favours the grid** by 0760's reading. Only L+2 finds 141 plays (95 recordings), only L at 187 finds 1 (1 recording, a faded 15 s play). The match is under 0760's ceiling: L at 187 names 107 related versions against L+2's 109 (at 186 it names 111).

| Brief plays found (of 150 each) | L 240 | L 187 | L+2 240 | L+2 249 | B(15) | L or B(15) | R | R k -23 | R+2 | R+2 k +5 |
|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 15 s cut / faded | 67 / 27 | 67 / 28 | 131 / 47 | 130 / 47 | 5 / 2 | 67 / 27 | 62 / 7 | 62 / 7 | 113 / 12 | 113 / 12 |
| 20 s cut / faded | 143 / 101 | 143 / 101 | 150 / 149 | 150 / 149 | 150 / 142 | 150 / 145 | 136 / 78 | 136 / 78 | 150 / 141 | 150 / 141 |
| 25 s cut / faded | 150 / 148 | 150 / 148 | 150 / 150 | 150 / 150 | 150 / 150 | 150 / 150 | 150 / 147 | 150 / 147 | 150 / 150 | 150 / 150 |
| all (900) | 636 | 637 | 777 | 776 | 599 | 689 | 580 | 580 | 716 | 716 |
| related named of 419 (0760) | 105 | 107 | 109 | 105 | 106 | 106 | 181 | 197 | 197 | 178 |

- **A lower threshold buys almost no brief play.** Lowering the ladder from 240 to 187 adds 1 play (a faded 15 s play at 203 hits in 3 windows), and lowering further to 60 adds none; the ladder's curve is flat from 60 to 280 hits (636-637 plays) while its cost runs from 237 related versions down to 76 (below). Of the 264 brief plays the ladder misses at 240, 263 lack a third window of the right file on the first grid. The same holds for R: lowered to R+2's cost (k -23, A57 or T3-49) it finds the same 580 plays.
- **The second matched point:** L+2 raised to 249 finds 776 against the ladder's 636 at 240 (+15.6 [+13.3, +17.8]); at the strict end (266) 774 (+15.3). R+2 raised to R's ceiling (k +5, 178 related against R's 181) keeps all 716 (+15.1 [+13.0, +17.2] over R; 136 plays on 97 recordings, as against R at k -23).
- **By length and edge** (primary): 15 s +27.7 points (cut +42.7, faded +12.7), 20 s +18.3 (cut +4.7, faded +32.0), 25 s +0.7. Cut and faded plays gain alike in all (+15.8 and +15.3).
- **B(15)** (240 hits over at least 15 s of query time, any windows) finds 599, 38 fewer than L at 187 (-4.2 [-7.0, -1.4]): 53 plays only B(15) finds (46 recordings, all of 20 and 25 s), 91 only L at 187 finds (65 recordings, nearly all of 15 s, whose hits span less than 15 s). **L or B(15)** finds 689 at a cost of 106: 53 over L at 240 (38% of the grid's 141), and against L at 187 53 gained and 1 lost, +5.8 [+4.3, +7.3]; at 20 s it gains 51 of the grid's 55 plays, at 15 s none of its 84.
- Controls (intact 30 s): 150 of 150 for every system.

**The curves (step 4)** (brief plays against related versions named, sampled rules H 60-400; `score.json`, `curves`): L stays at 636-637 plays from H 60 (237 related) to 280 (76), then falls (625 at 320, 599 at 400). L+2 stays at 773-778 from H 60 (254) to 280 (81). L or B(15) stays at 689-690 for every H up to 280, its cost never under 106. At each sampled rule from 60 to 320 hits the grid finds 131-141 more brief plays than the ladder without it, at 400 hits 110 more; no sampled rule of the plain ladder reaches L+2's count at any cost.

**Recordings:** 150 present recordings, each with 6 brief plays; the gains rest on 95 recordings (L+2) and 46 (B(15)). The cost rests on 9 families, two of which hold 199 of the 419 queries; H\*'s spread is 179-187 and gives the same 637 plays.

**Conclusion.** Matched in related versions named (107 against 109, under the registered ceiling), the second grid finds 141 brief plays of 900 that a lower threshold does not (+15.6 points, favours the grid): a lower threshold buys 1 of them, at no sampled cost more, because those plays are lost to the window count, not to the hits. The grid costs the ladder 4 related queries of 419 at 240 (105 to 109). Limits: one seed, one speed, one partner per play, crossfades of 3 s only; 30 s excerpts and generated plays, not real mixes.

**Note of 2026-12-19 (session 137).** "B(15)" here is the span rule: 240 hits whose first and last counted hits lie 15 s or more apart, in any windows (`short_plays.py`, `grid_cost.py`), which 0147 called A(15). It is not 0136-0148's B(15), supported time (15 distinct seconds holding a hit), which found 504 of 522 15 s plays where A(15) found 5 (0147). Session 137 replays both under the names A15 and S15 (0790 and up).
