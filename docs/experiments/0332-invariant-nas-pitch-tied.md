# 0332: the pitch tied to the speed (`--pitch tied`) at NAS scale

**Question** (brief 92, "The changes registered (14:25)", commit `819d671`, before any scored run at NAS scale). Version 0 lets a line's hits share any shift in pitch. If a line must instead have the shift a turntable play at its slope gives (72·log2(slope) bins, within 1.5) or none (a key-locked play), do chance lines lose their hits while plays keep theirs? Registered failure, if any holds: an indexed query or a referenced track that version 0 answered is not answered; the weakest right answer at any speed holds less than 90% of version 0's hits on the same query; a confident wrong detection or wrong entry appears that version 0 did not have; **the strongest other detection, over the sweep's indexed and held-out queries together, is not at most half of version 0's.** Expected: it falls by half or more.
**Method.** As 0331 (build `s92-h`, `work/s92/w`, the same sweep of seed 2026 and three scans), with `--pitch tied`; the registration named build `s92-f`, and `s92-h` is `s92-f` merged with master, whose search is identical (brief 92, the 262-track identity check). (c) ran first: 0331's version 0 had a confident detection of another recording (the remix) and a strongest other detection within half of its weakest right answer. **Acceptance: experiment 0304's rule** (40 hits in 3 windows). Comparison: `work/s92/eval_change.py`. Data: `data/0332-invariant-nas-pitch-tied-*.json`.

| | version 0 (0331) | `--pitch tied` |
|---|--:|--:|
| Sweep: indexed queries answered; held-out queries with a confident detection | 540; 7 (the remix) | 540; 7 (the same) |
| Least ratio of a right answer's hits to version 0's, one query; weakest right answer | 1; 47 | 0.992; 47 (the same query) |
| Other detections over 720 queries | 3,531 | 753 |
| Strongest other: all; the remix aside, 2 windows; 3 windows; held out, 2 windows | 85; 43; 28; 29 | 84; 43; 13; 29 |
| Scans: tracks; wrong entries; weakest right answer (Stakka, 2003-03-29, Nocny) | 40 of 40; 0; 619, 391, 54 | 40 of 40; 0; 619, 388, 53 |
| Scans: strongest detection of a file that does not play (hits, windows) | 30/2, 23/3, 35/4 | 30/2, 23/3, 32/2 |
| Scans: detections per mix | 1,931, 955, 1,138 | 269, 188, 303 |
| Search time: sweep per query, all threads busy; per scan | 4.57 s; 16.8-22.9 s | 3.31 s; 8.7-13.3 s |

- **The plays keep their hits**: every right answer keeps 98.1% of its hits or more (one track of Nocny, 54 to 53), no answer is lost, and nothing new is confident. The census is unchanged (the rule acts after the lookup).
- **Chance lines lose most of theirs**: 79% of the sweep's other detections and 73-86% of each mix's disappear, and the strongest other detection in 3 windows, the remix aside, falls from 28 to 13 hits. The search is 28-48% faster, because fewer lines reach the chains.
- **The strongest other detections stay**: they are related recordings, whose hits share a turntable shift as a play's do. The remix of Cool Rock Stuff (84); Aphrodite's Karma Sutra in Hazey Bass (43), which the ladder also finds on that query at 8 of 9 speeds, each at the query's speed (22-61 hits); Item Code's Protection VIP in Protection (29); in the scans, a remix of a track that plays (Star Trails, 30) and a file of the same artists named Phantom 2018 beside their Phantom Force, which plays (23). Exploratory, after the run: among the pairs the ladder never detects on any query, the strongest other detection falls from 28 to 21 hits, also less than half.

**Conclusion.** The change fails its registered criterion: the strongest other detection is 84 against 85 (43 against 43 with the remix aside), not at most half. It meets the other three criteria. It removes about four in five chance detections and lowers the strongest unrelated one in 3 windows from 28 to 13, but the top of the other detections at NAS scale is shared material, which a rule about pitch cannot separate from a play, and the margin between the weakest right answer (47) and the strongest other detection (43) stays as narrow as in 0331. Rests on the 60 indexed and 20 held-out recordings of seed 2026 and the 40 referenced tracks of three mixes; one seed.
