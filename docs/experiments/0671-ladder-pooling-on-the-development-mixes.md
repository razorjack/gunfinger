# 0671: the ladder's pooling on the three development mixes at NAS scale

**Question** (brief 125, steps 3-5; registered in 0670). In real mixing, how often does a pair across one break qualify under 0661's rule, how many of those lie where the ladder names no play of the file's cluster, and does pooling add a file, right or wrong, intact or with every played recording left out?
**Method.** As registered: `work/s125/real.sh`, build `s125-a` (`1cd32db`), 03:03-03:33, the ladder's default matcher at NAS scale (`--other-peaks-dir`, a copy of the saved index), each scan once traced (`--ladder-lines`) and once untraced, all with `--positions`; logs end `exit 0`; 2-3 minutes a scan on a shared machine (indicative). Arms: intact, and with the clusters of all slots left out (`--leave-out-slots 1-11`, `1-12`, `1-18`). Scored by `matched_pooling.py real` (`work/s125/score-scans.json`, `.txt`; NAS clusters `4c2c8d4f`, verdicts `100bc83d`, same titles `b5e49fe1`). **Seen** material: three mixes, 2.82 hours, 40 referenced tracks.

| Mix (hours) | Arm | Identified | Files with lines in 2 windows | Qualifying occurrences (pairs) | Outside a confident span of the file | Outside any known play of its cluster |
|---|---|--:|--:|--:|--:|--:|
| `stakka-skynet-knowledge` (0.936) | intact | 11/11 | 40 | 23 (3,400) | 0 | 0 |
| | left out | 0/11 | 3 | 0 | 0 | 0 |
| `razorjack-2003-03-29` (0.769) | intact | 12/12 | 35 | 27 (2,739) | 0 | 0 |
| | left out | 0/12 | 3 | 0 | 0 | 0 |
| `nocny-trans-vertical-2002-08-23` (1.113) | intact | 17/17 | 46 | 14 (313) | 0 | 0 |
| | left out | 0/17 | 4 | 0 | 0 | 0 |
| **All** (2.819) | intact | 40/40 | | **64 (22.7 per hour; 24.57, 35.09 and 12.58 per mix)** | **0** | **0** |

- **Where the qualifying pairs lie.** All 64 intact occurrences are group (a) and overlap a confident detection of the same file (47 lie wholly inside one): the two sides map to repeated material of the record playing (jumps of 0.5-27.6 s, mostly 2.7-2.8, 5.5, 11 and 22 s: one, two, four and eight bars at about 174 BPM). The rule leaves them out because a confident span of the file covers them; without that condition each would be a second mapping inside a play already named.
- **Distance to the rule** (confident spans left out). Intact: one near pair, on `razorjack-2003-03-29` at 341-379 s, two uploads of Future Cut's record that the tracklist credits there (group (a), each confident elsewhere in the mix): weaker side 59.0 hits of 80 (the other 391), jump 2.8 s; other pairs there stop at the jump (under 0.5 s, or 152-155 s). Stakka and Nocny: no pair reaches the side test. Left out (the null): no file forms an eligible pair at all; 3-4 files per mix hold lines of 20 hits or more in two windows, the strongest line 37, 42 and 68 hits, and their 5, 6 and 4 segments of two lines or more form no eligible pair.

| Bar (0670) | Value | |
|---|---|---|
| B1 traced = untraced (detections with placements, and plays) | 6 of 6 scans equal | holds |
| B2 nothing lost (scores equal) | 6 of 6 | holds |
| B3 no (c) or (d) occurrence added (scans) | 0 occurrences, 0 query-file, 0 recording-file pairs | holds |

The proposed verdict lines of 2026-12-17 change nothing here (no addition to classify). The shared panels' part of B1 and B3 is 0673.
**Conclusion.** On 2.8 hours of seen real mixing the ladder's pooling has nothing to add and adds nothing wrong: every qualifying pair overlaps a play the ladder already names, and with every played recording left out no file even forms a pair. These mixes hold no break that costs a play (the ladder identifies 40 of 40 lines), so they test the implementation and the exposure to errors, not the yield. Limits: three mixes, all seen; the null rests on about 3 hours with 10 files that have lines in two windows.
