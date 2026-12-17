# 0721: seconds of a real mix each engine needs: the curve and the primary answer

**Registered in 0720** (commit `a269081`), run once: plan of seed 2300 (2,317 pieces, 24.8 h), R (quota 40 under A40 or T3-36) and the ladder's default matcher, each on the whole NAS index, build `s130-a`. Scored by `mix_pieces.py score` (`work/s130/score-r-ladder.json`); every piece's samples are identical in both reports (digests checked). **Seen data:** three development mixes, 40 referenced tracks, one style. Pieces are excerpts of real mixes, not plays: a 30 s piece is the tracklist's track heard for 30 s with whatever the DJ does to it there.

**Primary (one-track pieces of 30 s, 196 pieces, 37 tracks):** R right on **185** (94.4%), the ladder on **163** (83.2%); R only 25 pieces, the ladder only 3. **R - L = +11.2 points [+5.0, +18.1]** (10,000 resamples of tracks). Registered reading: **R is the more sensitive engine on these real mixes** at 30 s; the lower end clears 0 and the point clears 5. By mix: Stakka 79 / 71 of 80, razorjack 48 / 47 of 49, Nocny 58 / 45 of 67. The 25 pieces where only R answers come from 15 tracks (Nocny 16 pieces of 8 tracks, Stakka 8 of 6, razorjack 1); the 3 where only the ladder answers come from Nocny tracks 1 and 11.

Pieces right, confident level, `one` pieces, matched starts (of 130 starts whose 90 s piece is `one`; every start in brackets):

| Length | R | Ladder | Difference [95%] (every start) |
|--:|--:|--:|---|
| 10, 15, 20 s | 0 | 0 | 0 (none at the tested lengths; both rules count 3 windows of 10 s) |
| 30 s | 124 (185 of 196) | 117 (163 of 196) | +11.2 [+5.0, +18.1] |
| 45 s | 128 (172 of 175) | 126 (168 of 175) | +2.3 [-1.5, +7.1], inconclusive |
| 60 s | 130 (161 of 161) | 129 (160 of 161) | +0.6 [0, +2.0], no difference |
| 90 s | 130 (130) | 130 (130) | 0 |

**Seconds needed** (confident, `one` pieces, every start): half of the pieces at 30 s for both engines on every mix. 90%: R at 30 s on Stakka and razorjack and at 45 s on Nocny (58 of 67 at 30 s); the ladder at 30 s on razorjack, 45 s on Stakka (71 of 80 at 30 s) and Nocny (45 of 67 at 30 s, 54 of 58 at 45 s). Interpolated crossings between 20 and 30 s only say that the step lies there: 0 below 30 s is the rule, not the audio. **Per track:** R answers each of the 37 tracks with some 30 s piece, the ladder 36 (Nocny 5, Scarred, first at 45 s); with half or more of its 30 s pieces right, R 37, the ladder 34 (Nocny 2, 5 and 7 at 45 s).

**Without the confident rule (secondary, matched starts).** At the possible level or above: R 0 / 101 / 110 / 125 of 130 at 10 / 15 / 20 / 30 s, the ladder 0 / 126 / 129 / 130. The strongest detection at any level is right: R 0 / 125 / 127 / 128, the ladder 0 / 129 / 129 / 130. Of all `one` pieces of 15 and 20 s, R's strongest file is group (d) on 3 and 3 (an adjacent track on 4 and 2, nothing on 6 and 2); the ladder's is never (c) or (d) (an adjacent track on 2 and 2). A 10 s piece gives no detection to either engine. So at 15 and 20 s the ladder ranks the right file highest more often than R; what it lacks at 30 s is the 240 hits its confident rule asks for, which R's rule asks less of.

**Transitions** (pieces that reach a transition's margin): right at 30 / 45 / 60 / 90 s: R 68 / 122 / 143 / 186 of 131 / 153 / 167 / 199, the ladder 60 / 107 / 136 / 184; two or more tracks named on 1 / 4 / 8 / 33 and 0 / 3 / 5 / 28.

**Unjudged share:** 18% of Stakka, 32% of razorjack and 36% of Nocny lies outside every referenced track's core (margins, noted blends, the ID); the primary says nothing about those stretches. **Proposed verdict lines** (13 pairs, secondary): no count changes.

**Note (2026-12-17, session 132, 0741).** The registered reading is at the engines' own rules. With the ladder at R's count of related versions on the shared panels (131 hits in 3 windows), the one-track pieces of 30 s give the ladder 188 and R 185 (-1.5 points [-6.0, +2.5]); with R raised to the ladder's count, R 180 against 163 (+8.7 [+2.3, +15.5]; against the ladder at 220, which names the same count, +3.1). At 131 the ladder names, by a post hoc reading of file names, an unrelated recording above its rule on a NAS absent arm (0742).
