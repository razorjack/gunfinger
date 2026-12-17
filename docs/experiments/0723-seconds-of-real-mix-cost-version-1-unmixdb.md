# 0723: seconds of a real mix: version 1, the cost, and UnmixDB by audible length

**Registered in 0720** (version 1 as the third system, run because R and the ladder ended at 05:57, before 06:45; the cost and UnmixDB reported without bars). Same plan and scorer (`work/s130/score.json`, `.txt`). Seen data. Times are indicative: the machine ran other sessions' searches throughout (load about 35 on 32 threads).

**Version 1** (quota 20, its own rule of 50 hits in 3 windows), `one` pieces, confident: 30 s **174 of 196** (88.8%), 45 s 167 of 175, 60 s 157 of 161, 90 s 128 of 130 (R 185, 172, 161, 130; the ladder 163, 168, 160, 130). Against the ladder at 30 s: +5.6 points [-1.5, +12.8], 22 pieces only version 1 and 11 only the ladder: inconclusive. At 60 and 90 s it trails both (4 and 2 pieces only the ladder, all on Nocny). Its strongest file is right on 124 / 125 / 129 of 130 matched starts at 15 / 20 / 30 s. No confident (c) or (d) file and no other track of the mix that is not adjacent; 9 adjacent-track detections.

**Cost** (`invariant-nas pieces`, 8 jobs, one piece per thread; each piece's elapsed seconds for analysis, search and its samples' digest, summed, decoding left out; on a busy machine elapsed time on one thread stands in for its CPU time only roughly):

| System | Search s per hour of audio | Peak memory | Index ready in | Stores read |
|---|--:|--:|--:|---|
| the ladder | **732** | 5.3 GB | 3 s (saved index, 4.3 GiB) | peaks 2.7 GiB + 20 MiB |
| R (quota 40) | **234** (0.32 of the ladder) | 11.3 GB | 152 s (built from the store) | event points 3.5 GiB + 26 MiB |
| version 1 (quota 20) | **155** (0.21 of the ladder) | 6.2 GB | 149 s | the same event points |

The rate is flat over piece lengths (R 221-238 s per hour from 10 to 90 s; the ladder 723-737). Session 118's measurement on the development scans gave the ladder 701 and quota 40 215 s (0600); this run's figures are 4.4% and 8.9% above them, measured another way (summed elapsed seconds here). Whole-process user time: the ladder 17,538 s, R 6,422 s, version 1 4,352 s for 24.8 h of pieces, index building included.

**UnmixDB's open half** (0705's saved reports, `mix_pieces.py unmixdb`, R read from the chains as 0705 read it; the totals reproduce 0705: 3,542 audible whole plays, the ladder 2,368, R 2,795). Plays binned by their length less the labelled fades:

| Seconds without fades | Plays | Ladder | R | Only R | Only the ladder |
|---|--:|--:|--:|--:|--:|
| under 20 | 75 | 0 | 0 | 0 | 0 |
| 20-22 | 51 | 41 | 41 | 1 | 1 |
| 22-24 | 558 | 355 | 447 | 97 | 5 |
| 24-26 | 2,104 | 1,502 | 1,733 | 277 | 46 |
| 26-28 | 639 | 451 | 555 | 107 | 3 |
| 28-30 | 46 | 19 | 19 | 0 | 0 |
| 30 or more | 69 | 0 | 0 | 0 | 0 |

At native speed (within 0.5%) the middle bins read 242 / 301 (22-24 s), 1,150 / 1,299 (24-26 s), 307 / 380 (26-28 s), ladder / R. UnmixDB's plays are 40 s excerpts with labelled fades of 5-17 s, so 93% of the audible plays last 22-28 s: the dataset holds no long plays, and every play under 20 s or of 30 s or more is played more than 8% off its speed, outside both engines' range. It cannot test whether R's lead shrinks with length; it only confirms R's lead at about 25 s audible (+11 to +16 points in the three middle bins), on generated mixes with synthetic effects.
