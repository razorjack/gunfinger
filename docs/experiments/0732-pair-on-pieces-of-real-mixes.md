# 0732: the pair on pieces of the three real mixes: as sensitive as R, more than the ladder at 30 s, level from 60 s

**Question** (0730, step 2; no bar). On real mixing cut into pieces of 10-90 s, how many seconds does P2 need beside R and the ladder (0720)?
**Data: seen.** Session 130's plan `mix-pieces-seed-2300` (SHA-256 `9db5cad9...`): the three development mixes (`stakka-skynet-knowledge`, `razorjack-2003-03-29`, `nocny-trans-vertical-2002-08-23`), 331 starts, 2,317 pieces, 24.8 hours; drum and bass of 1999-2003 only. P2's rule was not derived on these mixes, but they play recordings of the shared panels' families on which it was derived (0680), among them Star Trails, Phantom Force and We R The Ones: **partly seen at the level of recordings** (numbers review; 0730 said only that the material was not used).
**Method.** P2 searched every piece once with build `s130-a` (`invariant-nas pieces`, A40 or T3-36, the whole index of 40,688 files; `work/s131/nas.sh`, 06:43-06:59). R and the ladder are session 130's reports of the same build and plan. `pair_everywhere.py pieces` (commit `571ce19`; output `work/s131/score/pieces.txt`, `.json`) judges every piece with `mix_pieces.py` (`a269081`), checks each piece's samples digest equal across the three systems and equal index sizes for P2 and R; R - ladder equals session 130's own score (+11.22 [+5.03, +18.13]). The 13 proposed lines change no reading.

| `one` pieces, matched starts (130) | 10-20 s | 30 s | 45 s | 60 s | 90 s | half at | 90% at |
|---|--:|--:|--:|--:|--:|--:|--:|
| P2 | 0 | 123 | 127 | 130 | 130 | 25.3 s | 29.5 s |
| R | 0 | 124 | 128 | 130 | 130 | 25.2 s | 29.4 s |
| ladder | 0 | 117 | 126 | 129 | 130 | 25.6 s | 30.0 s |

- **The registered reading at 30 s** (all 196 `one` pieces of 30 s, 37 tracks; 95% interval from 10,000 resamples of tracks): P2 - ladder **+9.7 points [+4.0, +16.3]**, by 0720's readings **"more sensitive than the ladder"** (182 against 163 pieces; 23 gained, 4 lost). R - ladder +11.2 [+5.0, +18.1]. **P2 - R -1.5 [-4.4, +0.9]** (+2 -5: P2 loses `nocny` 056, 060, 085, 109 and `stakka` 019 and gains `nocny` 008 and 087).
- **By mix at 30 s** (P2 / R / ladder): Stakka 78 / 79 / 71 of 80, Razorjack 48 / 48 / 47 of 49, Nocny 56 / 58 / 45 of 67: the gain over the ladder is mostly the radio broadcast's.
- **Other lengths:** no system answers a piece under 30 s (the rule needs 3 windows of 10 s). At 45 s P2 - ladder +2.3 [-1.6, +7.2] (inconclusive), P2 - R 0.0 (+2 -2); at 60 s +0.6 [0.0, +2.0] (no difference); at 90 s all three answer all 130.
- **Transitions** (pieces that reach a transition's margin): right at 30 s P2 71, R 68, ladder 60 of 131; at 90 s 188, 186, 184 of 199, with both tracks named on 35, 33 and 28.
- **Errors.** No group (d) or `mix` detection by any system at any length (0 wrong per hour). Group (c), documented relations of a track playing: P2 on 7 pieces, **Kemal & Rob Data - Star Trails (Synergy Remix)** in Stakka (3, transition pieces, 85 hits) and **Mampi Swift - 2000** in Nocny (4, 74-93 hits); R on 3 (Klute - We R The Ones (Klute Remix), 76 hits); the ladder on none. Adjacent tracks (`neighbour`): P2 6, R 9, the ladder 0.
- **Cost** (indicative; shared machine, 8 jobs): P2 6,133 CPU s, R 6,600 s, the ladder 17,556 s for the 24.8 hours of pieces; peak resident set size 10.2, 10.5 and 4.9 GiB.

**Conclusion.** On real pieces the pair behaves as R does: about 10 points more one-track pieces of 30 s than the ladder (the registered reading of 0720, met by both), no difference from 60 s on, no wrong file; it names two documented relations R does not. Its front end changes nothing that real pieces show. Limits: seen mixes of one style, 37 tracks; pieces at one start are not independent (the interval resamples tracks).
