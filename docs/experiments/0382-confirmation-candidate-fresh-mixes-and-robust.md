# 0382: the revised confirmation candidate on fresh generated mixes and `robust`

**Question** (brief 95, B1, B3 and B4 registered in `f3a66d8`). On generated mixes and `robust` of seed 2031, which no invariant-engine run had searched (brief 95, D1), does the candidate of 0380 make more mix plays confident than version 0 under 0304's rule, lose none of version 0's, and add no wrong answer?
**Method.** Build `work/bin/s95-a` (`7020743`), `--engine invariant --invariant-confirm --invariant-accept mixes --seed 2031 --count 16` and `robust --seed 2031`; version 0 and the ladder with `work/bin/s94-final` on the same renders (`work/s95/w`). Mixes: 192 plays (159 indexed, 33 held out), **138 distinct recordings** (111 indexed); `robust`: 3,250 queries (2,600 indexed) from **50 distinct recordings**. `work/s95/mixes.py`; the log `confirmations.jsonl` for the share (the in-place commands log no query name, so plays are matched by asset).

| | Ladder | Version 0, rule 40 | Candidate |
|---|--:|--:|--:|
| Mix plays confident, of 159 indexed | 147 | 139 | **141** |
| Plays shorter than 40 s confident, of 83 | 71 | 63 | 66 |
| Mixes: lost; gained against version 0 | | | **9**; 11 |
| Mixes: wrong confident; held-out plays confident | 0; 0 | 0; 0 | 0; 0 |
| `robust`: confident, of 2,600 indexed | 1,898 | 1,749 | **1,657** |
| `robust`: lost; gained against version 0 | | | **224**; 132 |
| `robust`: wrong confident; held-out confident | 0; 0 | 0; 0 | 0; 0 |

- **Mix plays the candidate makes confident and version 0 does not** (11, all in 2 windows, 20.1-29.1 s): David Carbone - Innocence (Cause 4 Concern remix) 754 points, Ecco & Sabotage - Hazy Shades 615, Sinthetix - Cryogenic 675, Aphrodite - Heat Haze 625, Origin Unknown - Equinox 661, Stakka & Skynet feat. Shimon - Spider Monkey 655, Marcus Intalex & ST Files - Balderdash 660, Cause 4 Concern - Peep Show 829, Cyb Orc - Looter 672, Kraken - Side Effects (TeeBee Remix) 747, Kemal & Paul Reset - Kontempt 662. Of the 8 plays only the ladder made confident against version 0, the candidate makes 5.
- **Mix plays lost** (9, 22.1-40.0 s): Konflict - Pendulum, Stakka & Skynet feat. DJ Red - 9000 Series, Bad Company - China Cup, Technical Itch & Decoder - Abduction, Optical - Slip Thru and two plays of Cyb Orc - Simulant left out by the share (807, 979, 688, 548, 901, 807 and 722 points, shares 0.39-0.49, read from the log lines that match each play's asset and windows; Abduction's 548 points also lie below the threshold); Ed Rush, Optical & Fierce - Alien Girl (581 points in 3 windows) and Ed Rush & Optical - Wormhole (584) below the threshold. In the log, the shares fall at the chain's first and last windows (Pendulum: 53 of 459 and 32 of 435 eligible points confirmed, against 379 of 472 and 381 of 455 in the middle): eligible points are taken over each whole 10 s window, and at a play's edges another track plays in part of it.
- **`robust`**: needle skips 60 of 80 (version 0 0, ladder 28), speech inserts 77 (68), telephone 76 (66), voice-over 78 (74), bass cut 79 (73). Losses: beatmatched at -6 dB 42 (70) and 0 dB 4 (19), blends at -6 dB 46 (67) and 0 dB 4 (18), echo 22 (47), high-pass 1 kHz 5 (21), pink noise at 10 dB 46 (76) and 0 dB 0 (11), clipping 30 (42), the combined condition 0 (10). In the log, 179 checks of 585 points or more in 2 windows or more fail the share (0.37-0.50): damage removes query event points, so the share falls below 0.5 while the count stays above the rule.

**Conclusion.** B4 holds: 141 mix plays against version 0's 139, 11 gained in 2 windows, no wrong entry. B3 fails on both panels: 9 mix plays and 224 `robust` queries version 0 answers are lost, most of them because the share of 0.5 is not reached at a play's edges or under damage. B1 holds on these panels (no wrong answer). The share that separated related versions in 0364 (clean 30 s excerpts) is lower for true plays in mixes and under damage. Limits: one seed each.
