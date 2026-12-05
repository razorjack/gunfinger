# 0331: version 0 of the invariant engine at NAS scale, beside the ladder

**Question** (brief 92, registered in `56f853d`; no bar). Does version 0, unchanged, run at the NAS collection's size within the limits stated in advance (40 GB, 90 minutes for the sweep, 60 for a scan), and what does it answer there, beside the ladder's NAS-scale runs?
**Method.** Build `s92-h` (the merge `42ebf4c`; version 0's search with every option off, its windows on threads, which changes no detection: brief 92, the identity checks). `invariant-nas sweep --seed 2026` and `invariant-nas scan` of `stakka-skynet-knowledge`, `razorjack-2003-03-29` and `nocny-trans-vertical-2002-08-23`, named one by one, in `work/s92/w`; the index holds the files of the ladder's NAS index (40,563 assets in the sweep, the 48 held-out clusters with their rips left out; 40,688 in the scans), scored with the NAS clusters. **Acceptance: experiment 0304's rule** (40 hits on one chain in 3 windows), which replaced session 89's provisional one before these runs; the margins below do not depend on it. Beside: `session-78-linux-nas`'s sweep and scans (the ladder, default matcher). Times rough (load 90-115, session 93 running). Data: `data/0331-invariant-nas-sweep-seed-2026.json`, `data/0331-invariant-nas-scan-*.json`.

| speed | invariant: right of 60; wrong | median; least hits of the right | ladder: right of 60; wrong | median; least |
|--:|--:|--:|--:|--:|
| -8% | 60; 1 | 158; 70 | 60; 1 | 1,049; 725 |
| -5% | 60; 1 | 189; 70 | 60; 1 | 1,072; 704 |
| -3% | 60; 1 | 246; 88 | 60; 1 | 1,026; 714 |
| -1% | 60; 1 | 312; 88 | 60; 1 | 1,044; 740 |
| 0 | 60; 1 | 357; 97 | 60; 1 | 1,096; 772 |
| +1% | 60; 1 | 312; 93 | 60; 1 | 1,087; 764 |
| +3% | 60; 1 | 265; 72 | 60; 1 | 1,098; 787 |
| +5% | 60; 0 | 242; 67 | 60; 0 | 1,073; 737 |
| +8% | 60; 0 | 222; 47 | 60; 0 | 1,068; 766 |

- **It runs.** Sweep 6:20 wall, 8.2 GB peak; scans 3:25-3:55, 7.7-8.5 GB, each mostly the index build (136-156 s); no field near its width. Nothing stopped version 0.
- **The answers.** 540 of 540 indexed queries named, as the ladder. Each query's strongest right detection has exactly the hits it had at 262 tracks (0301): the collection adds detections but takes nothing from the right ones. Four right answers are other rips of the recording at a slightly different speed (hence a speed error of 3.26 points at +5%); the clusters count them right, as for the ladder. The seven "wrong" answers are one held-out recording (Aphrodite, Cool Rock Stuff) found in a remix that uses it (Mobb Deep vs Urban Takeover, Cool Rock Shook Ones) at seven speeds, 65-85 hits in 3 windows; the ladder names the same remix on the same seven queries (257-282 hits). 7 of 180 held-out queries have a confident detection under either engine, all of it.
- **The margin, as `calibrate` gives it.** Weakest right answer 47 hits (3 windows, +8%), as at 262 tracks. Other detections: 3,531 over the 720 queries (42 at 262 tracks; the ladder has 31,459 at NAS scale). The strongest of another recording, the remix aside: 43 hits in 2 windows (Aphrodite's Karma Sutra naming Aphrodite's Hazey Bass, same artist and year), 28 in 3 windows (an unrelated file); held out, 29 in 2 windows. So 47 against 43: a ratio of 1.09 in hits, against 2.9 at 262 tracks (47 against 16, 0301). The ladder at NAS scale: weakest right 704, strongest other 100 (a remix that shares material), 7.0 times. Under 0304's rule nothing but the remix is confident; at a threshold of 35, one detection of 2 windows would come within reach.
- **The scans** (0304's rule). Stakka 11 of 11, 2003-03-29 12 of 12, Nocny 17 of 17, no wrong entry: as the ladder. Weakest right answer 619, 391 and 54 hits; the strongest detection of a file that does not play 30 (2 windows), 23 (3) and **35 hits in 4 windows** (Nocny; 11 at 262 tracks); the ladder's 94, 146 and 197 against weakest right answers of 1,764, 3,164 and 386. Detections per mix: 1,931, 955 and 1,138 (51, 19 and 18 at 262 tracks).
- **Cost.** Per query in the sweep, with every thread busy: analysis 0.59 s, search 4.57 s (0.013 s at 262). Per hour of mix on 32 threads: search 19.5-24.4 s, analysis 2.3-2.8 s (0330).

**Conclusion.** Version 0 runs at NAS scale and answers there as at 262 tracks: every indexed query and every referenced track, no wrong answer but the remix the ladder also names, the right answers' hits unchanged. The collection's chance hits do not pass its alignment and chains as right answers, but they rise to meet the weakest of them: the strongest unrelated detection holds 43 hits in the sweep and 35 in a mix, against weakest right answers of 47 and 54, where the ladder keeps a margin of 2-7 times. Rests on 60 indexed and 20 held-out recordings (one seed) and 40 referenced tracks of three mixes.
