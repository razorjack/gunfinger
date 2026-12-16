# 0615: the candidate's confident answers first, the ladder on what they leave

**Question** (brief 119, step 5). If C's confident answers (quota 40, A40 or T3-36, pooling) were accepted first and the ladder searched only what they leave, what would be gained and lost against the ladder alone, which wrong or related titles would come in, and what would the search cost?
**Method.** An estimate from saved reports and tonight's runs, with no new search (`scripts/analysis/cascade.py`, commit `ae0d8b2`). On a mix the cascade keeps every confident entry of C, and keeps a confident ladder entry only for its time outside C's entries, in pieces of 30 s or more. The 30 s is a heuristic of the estimate and was not fitted. On the panel's present arm (2,100 queries) the cascade takes C's confident files when C names any, the ladder's otherwise. A ladder search restricted to the time C leaves was not run. Cost uses session 118's figures (0600): the ladder 701 CPU s per hour of mix at NAS scale, the invariant search at quota 40 215 s, and the cascade pays 215 s plus 701 s times the share left to the ladder.

| | Ladder alone | C alone | Cascade | Left to the ladder | Cascade cost, s per hour |
|---|--:|--:|--:|--:|--:|
| Panel, present arm: right of 2,100 | 1,394 | 1,580 | **1,813** (+425, -6) | 463 queries (22.0%) | 370 (52.7%) |
| Fresh mixes, seed 2191: plays of 307 | 289 | 284 | 284 (+0, -5) | 25.4% of the time | 393 (56.0%) |
| Fresh mixes: confident seconds | 10,413.0 | 9,818.1 | 9,818.1 | | |
| stakka-skynet-knowledge (NAS, seen): lines; s | 11; 3,361.9 | 11; 3,338.0 | 11; 3,338.0 | 0.9% | 222 (31.6%) |
| razorjack-2003-03-29 | 12; 2,759.4 | 12; 2,747.4 | 12; 2,747.4 | 0.8% | 221 (31.5%) |
| nocny-trans-vertical-2002-08-23 | 17; 3,793.1 | 17; 3,684.2 | 17; 3,761.5 | 8.1% | 272 (38.7%) |

- **Gained on the panel** (cascade against the ladder): 102 pitch rides, 99 cue jumps, 91 midpoint needle skips, 43 loops, 28 clipped, 22 and 18 blends at 0 and -6 dB, 18 noise at 0 dB, 4 broadcast. The ladder's own leads (high-pass, bass kill, the skip at 9 s, most of broadcast) are kept: on those queries C names either the played record or nothing, and the ladder searches the rest.
- **Lost on the panel:** 6 blends at 0 dB. On each, C names only the partner, the other record that is playing, so the ladder is not run and the played record goes unnamed.
- **Lost on the fresh mixes:** 5 plays that the ladder finds and C does not, each 26-30 s long (rounded; 25.9-30.3 s): mix-08 Bad Company - The Nine, mix-23 Coma, mix-25 Aphrodite - Cloud Break and Stakka & K-Tee - Rubber Bullet, mix-27 Bad Company - The Fear. For each, the ladder's piece outside C's time lasts 14-22 s (rounded; 13.6-22.1 s; The Nine's entry names another file of its cluster), so the 30 s heuristic drops it. The development mixes lose no line and gain none; on nocny the cascade adds 77.3 credited seconds over C (3,684.2 to 3,761.5 s).
- **Wrong or related titles brought in:** on the panel, Champa B - Handle Of Reality on 8 queries of excerpt 39 (played Champa B - Untitled Roller; group (d), recorded, and inherited: the base names it on the control query). On the mixes and the development mixes, none: every entry is credited.
- Cost: on the development mixes C covers almost all the time, so the cascade costs about a third of the ladder. On the fresh mixes and the panel, which are harder, it costs a little over half.

**Conclusion.** Accepting C first and leaving the rest to the ladder would keep the ladder's strengths on the panel and add C's: 1,813 of 2,100 against 1,394, with 6 blends lost and one recorded relative brought in. On whole mixes it finds what C finds. It would lose the short plays the ladder alone finds, unless the ladder's short pieces are kept. By session 118's figures it would cost 31.5-38.7% of the ladder on the development mixes and 53-56% on the harder material. Limits: the costs are charged, not measured. The panel cascade works per query, while a product would work per window. C failed K4 (0613), so the cascade above uses a configuration that is not admitted.
