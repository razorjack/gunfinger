# 0422: what Panako misses on UnmixDB, and where it differs from the invariant engine

**Question** (brief 99, step 4). Of the whole plays Panako misses in 0421, how many does each class account for, and where do its counts differ from version 0 of our invariant engine, which implements the same two papers?
**Method.** No new run: 0421's outputs (3,573 whole plays, 117 recordings, 1,212 mixes, each setting once), scored by `panako_unmixdb.py` at 13 and at every printed answer; a few counts below (the speed bands, single recordings) come from the same script's functions, exploratory. Version 0's counts are 0401's and 0402's. The comparison is of counts by class: the script reads Panako's output and the truth only, so plays are not paired with the engine's.

**Misses at 13** (D 1,068, T' 1,030): the right excerpt printed below 13 overlapping the play (weak) in 181 and 167; no line naming it at all in 887 and 863, so at every printed answer those stay missed. By the truth's speed (D): native 107 weak and 339 nothing; within 8% 68 and 386; past 8% 6 and 162.

| Whole plays found, by class | v0 | Panako D | Panako T' |
|---|--:|--:|--:|
| effect none (909) | 844 | 784 | 795 |
| bass (909) | 799 | 727 | 742 |
| compressor (846) | 757 | 703 | 701 |
| distortion (909) | 396 | 291 (391) | 305 (397) |
| timescale none (1,212) | 1,034 | 940 | 955 |
| resample (1,149) | 851 | 748 | 757 |
| stretch (1,212) | 911 | 817 | 831 |
| native speed (2,020) | 1,718 | 1,574 | 1,600 |
| within 8%, not native (1,345) | 1,064 | 891 | 901 |
| of them resampled (645), stretched (700) | 503, 561 | 418, 473 | 421, 480 |
| past 8% (208), of them within 0.8-1.2 (78) | 14, 14 | 40, 36 | 42, 38 |
| under 30 s (60) | 0 | 0 | 0 |

- **The effects.** Panako finds fewer than v0 in every effect at 13 (49-105 plays fewer). Distortion costs both most: Panako finds a third of distorted plays at 13 (291 of 909, v0 396); at every printed answer 391, so a quarter of its distorted finds score below 13 (100 weak at 13).
- **The stretch.** Both find stretched plays at least as often as resampled ones within 8% (v0 80% against 78%; Panako 68% against 65%). Panako's printed frequency factor has a median of 1.000 for stretched plays and follows the speed for resampled ones (0421), so its output separates the two cases; our engine searches a ladder of speeds and reports one speed.
- **Speeds past 8%.** Panako finds 36-38 of the 78 plays at speeds 8-20% off native (its documented factor range 0.8-1.2) and 4 more whose truth speed, 0.793, lies just outside it (40-42 of all 208 past 8%); v0, which searches 0.92-1.08 only, finds 14 of the 208, all at 1.080-1.089. Inside its range Panako's recall falls with the offset (D, exploratory): within 0.5% of native 259 of 340 (76%), 0.5-4% 511 of 779 (66%), 4-8% 121 of 226 (54%), 8-20% 36 of 78 (46%).
- **Short plays.** No system finds any whole play under 30 s (60 plays, all at 1.32-2.10, outside every range).
- **Native plays.** Panako misses 446 (D) of 2,020 plays at native speed, v0 302: at native speed Panako's misses are mostly plays with no line naming the right excerpt (339).
- **Recordings.** Each setting misses every play of 2 recordings (0421: "Like This", "Memento Mori"; 35 plays each), where v0 misses every play of 1 (Brandon Plank "The Architect", 12), which Panako finds in 11 (D) and 12 (T'). Cint "Bluescreen", the ladder's never-found excerpt, is found in 24 of 36 by both settings.

**Conclusion.** Panako's misses are mostly plays with no answer naming the right excerpt (83-84%), at native speed as well as with effects. Against v0 it finds fewer plays in every effect, timescale and speed class within 8% (49-173 plays per class), more past 8% (40-42 of 208 against 14; 36-38 of them within its documented factor range of 0.8-1.2), and the same pattern of stretched against resampled plays. Rests on 117 recordings in paired variants; no claim about causes inside Panako's code.
