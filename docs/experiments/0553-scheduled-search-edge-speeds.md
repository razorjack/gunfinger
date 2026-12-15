# 0553: the scheduled second search where plays pass the ladder's speed edge (supplementary, no bar)

**Question** (brief 113, D7, registered before the mixes were drawn). 0552's bars held on a single gain. Where the ladder's evidence thins out at its speed edge, how much of version 1's gain does each schedule keep, and why are the rest lost?
**Method.** Build `s113-b`, `mixes --seed 2131 --count 64 --playing edge-speeds` at 262 tracks (every second play on a turntable 8-10% from native speed), the ladder, then version 1 over 0.80..1.30 under `--invariant-rule 50,45`: the full search, S1 and S2 from the ladder's report, each once with `--search-work` (`work/s113/edge.sh`, 07:14-07:20). 585 plays of indexed tracks (298 at 8-10%, 287 within 6%). Scored by `schedule.py score` (`work/s113/score-edge.sh`, output `work/s113/edge-score.txt`); the gains by speed and by the ladder's level for the play by `work/s113/scripts/edge-gains.py`.

| 64 mixes, 585 plays of indexed tracks | Full search | S1 | S2 |
|---|--:|--:|--:|
| Found jointly with the ladder (ladder alone 398) | 538 | 447 | 538 |
| Gains over the ladder kept, of 140 | 140 | **49 (35.0%)** | 140 (100%) |
| Lost at an edge; under a confident play; in a gap; inside | | 9; 0; 82; 0 | 0; 0; 0; 0 |
| Accepted entries (a); (b); (c); (d) | 1,095; 0; 0; 0 | 547; 0; 0; 0 | 934; 0; 0; 0 |
| Audio searched, s (of 26,313) | 26,313 | 4,469 (17.0%) | 22,813 (86.7%) |
| Fingerprints looked up (of 1,315,033) | 1,315,033 | 224,011 (17.0%) | 1,139,736 (86.7%) |
| Postings read | 42,431,598 | 7,285,833 (17.2%) | 36,486,766 (86.0%) |
| Search, s summed over mixes (one run each) | 64.4 | 13.9 | 62.4 |

- **Every gain is a play at 8-10%**, and what decides S1 is the ladder's level for it. Of the 140: the ladder holds 49 as possible (a detection of the play's file below confidence), and S1 keeps all 49; it holds 51 as weak and 40 not at all, and S1 loses all 91 (82 wholly outside its windows, 9 cut at an edge). The ladder's confident plays at 8-10% (128 of 298) and within 6% (270 of 287) leave version 1 nothing to add.
- **S2 keeps everything**: no gain's strongest I span lies mostly under confident ladder plays (68 lie partly there), as on UnmixDB (0551). Here S2 searches 86.7% of the audio and reads 86.0% of the postings, because the ladder misses or doubts half the mix.
- **No error.** Every accepted entry of every arm is the played recording's cluster. Read as the registered bars would read it (not a test, D7): S1 fails F1 (35% kept) with 17% of the audio; F3 holds for both.

**Conclusion.** S1 finds what the ladder already half-found: inside the ladder's speeds that is nearly all of version 1's gain (0551, 0552), but past its edge the ladder's evidence falls under 60 hits or vanishes, and S1 keeps a third. S2 keeps every gain on every set measured, at a cost that rises with what the ladder misses (65% to 87% of the audio). Rests on 585 plays of **181 distinct recordings** (by duplicate cluster) in 64 mixes of one fresh seed, a single run.
