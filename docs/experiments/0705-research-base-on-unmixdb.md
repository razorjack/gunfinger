# 0705: the research base R beside the ladder on UnmixDB's open half

**Question** (brief 128, step 5; registered in 0700). On public generated mixes, which plays does R (quota 40 under A40 or T3-36, no pooling) find that the ladder does not, and the reverse, by effect, speed and overlap, and does either make a wrong entry? **UnmixDB's open half is seen data** (0401-0403, 0434, 0487); sets 123, 230 and 275 were not opened.
**Method.** Both systems run again with build `s128-a` (commit `59d7b5c`) on session 97's library of the open half's 141 excerpts, stores and empty judgment files (`work/s128/small.sh`, as `late.sh` ran it): `external-mixes --truth work/s97/truth/truth.json` for the ladder's default matcher, and with `--engine invariant --invariant-variant query-dense+quota-40 --invariant-rule a58-or-t3-44 --chain-windows`. The ladder's report equals session 97's (0401) on all 1,212 mixes, and quota 40's chains equal session 105's (read by 0487) on all 1,212. R is read from the chains by `unmixdb_r.py` (`work/s128/unmixdb-r.json`). A play is found when a confident detection of its file overlaps it; every file is its own cluster (brief 97, D2).
**Files** (SHA-256): truth `af76ae67...4181`, silent plays `1329fdbe...af73`, clusters `59dad624...092a`; the ladder's report `9ba589a9...22ab`, quota 40's report `f5f8b0c8...82a`, chains `8c09f163...2ab7` (full digests in the notes, "Session 128").

| 3,636 plays of 117 recordings, 1,212 mixes | Plays | Ladder | R | Only R | Only the ladder |
|---|--:|--:|--:|--:|--:|
| Audible whole plays | 3,542 | 2,368 | 2,795 | 482 | 55 |
| Clipped (the MP3 ends early) / silent (0402, D6) | 63 / 31 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| Effect: none | 909 | 806 | 852 | 50 | 4 |
| bass (+6 dB below 100 Hz) | 909 | 682 | 810 | 141 | 13 |
| compressor (3:1) | 815 | 748 | 765 | 23 | 6 |
| distortion (+20 dB) | 909 | 132 | 368 | 268 | 32 |
| Timescale: none / resample / stretch | 1,212 / 1,118 / 1,212 | 890 / 734 / 744 | 1,029 / 849 / 917 | 162 / 134 / 186 | 23 / 19 / 13 |
| Speed: native (within 0.5%) | 2,356 | 1,734 | 2,015 | 323 | 42 |
| more than 0.5%, at most 8% | 983 | 624 | 763 | 152 | 13 |
| past 8% | 203 | 10 | 17 | 7 | 0 |
| Overlap with another play: under 25% | 2,309 | 1,617 | 1,896 | 318 | 39 |
| 25-50% | 1,196 | 745 | 891 | 162 | 16 |
| 50% or more | 37 | 6 | 8 | 2 | 0 |

- **No wrong entry** by either system in 1,212 mixes, so none by variant either.
- **R finds 427 more audible whole plays than the ladder** (2,795 against 2,368: 482 gained on 75 recordings, 55 lost on 19). The gains are mostly distortion (268) and bass (141); the losses mostly distortion (32) and bass (13). Under the compressor, the only processing on this dataset like broadcast's, the two are close (765 against 748; 23 against 6), unlike the panel of 0702: UnmixDB's compressor is a 3:1 compressor, not broadcast's 20:1 stage with a 0.5 ms attack.
- **Against the other statements of quota 40's rule** (0487, the same chains): A58 2,567 and the union 2,694, so A40 or T3-36 adds 101 plays to the union here; the ladder's count is 0401's.
- **Speed past 8%**: both engines search the ladder's speeds; R finds 17 of 203 and the ladder 10.
- **Overlap**: the share found is 70.0% and 82.1% (ladder, R) for plays under 25% overlap and 62.3% and 74.5% for plays at 25-50%; these are different plays, so the gap is not a measured cost of overlap.

**Conclusion.** On UnmixDB's open half R finds 78.9% of audible whole plays against the ladder's 66.9%, with no wrong entry from either, and loses 55 plays the ladder finds; its lead is in distortion and bass, not in compression. The reproduction (commands, files and digests) is in `docs/research/2026-12-06-unmixdb-reproduction.md`. Limits: seen data, 117 recordings in 303 playlist positions rendered 12 ways each, so the variants are paired, not independent.

**Note (2026-12-17, session 132, 0743; appended at the merge by session 133).** This lead was not measured at an equal count of related versions named (median play 39.8 s, 25.0 s without fades); whether R's lead in distortion and bass survives an equal cost is untested.
