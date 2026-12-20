# 0921: the one-search window rules on 3,000 new absent recordings: the registered result

**As registered in 0920** (commit `aed46f13`). Every chunk searched (c1-c6, 06:13-06:49; K = 6 by `fresh_strangers.py cutoff`). 3,000 recordings new to the ledger, each left out of the NAS-scale index with its cluster (3,531 files); 3,000 intact 30 s excerpts (control) and 996 equal-level blends, searched once with `--ladder-evidence` (build `s151-a`, two queues of 9 jobs, beside other sessions' checks; load 25-29). Scored once by `work/s151/score.sh` at 06:50 (`work/s151/score.json`, SHA-256 `d627c7c5...`; frozen snapshot). Replay check (`window_rules.py check`): 0 of 2,856 measured candidates differ from their search; 1 detection clamped, below 40 hits; no group file is unsettled.

**Control (3,000 recordings).** Recordings with a file of group (c), (d1) or (d2) named; those where today's rule does not name it ("beyond today"); one-sided 95% upper bound on the share in brackets (Clopper-Pearson, recordings).

| Rule | Named (c, d1, d2) | Beyond today (c, d1, d2) | Pairs (recording-file) | Strongest d2 beyond today: margin | Strongest d1 beyond today: margin |
|---|--:|--:|--:|---|---|
| today, 240 in 3 windows | 6 (0, 6, 1) [0.39%] | - | 7 | +66 (174 hits) | +3 (237) |
| second grid (two searches) | 7 (0, 7, 1) [0.44%] | 2 (0, 2, 0) [0.21%] | 9 | +66 | -48 (288) |
| **shifted, 240** | 6 (0, 6, 1) [0.39%] | **0 [0.10%]** | 7 | +60 (180) | +1 (239) |
| two windows, 240 | 6 (0, 6, 1) [0.39%] | 0 [0.10%] | 7 | +66 | +3 |
| **overlapping, 200** | 8 (0, 7, 2) [0.48%] | **3 (0, 2, 1) [0.26%]** | 10 | **-9** (209) | -43 (243) |
| overlapping, 242 or today | 6 (0, 6, 1) [0.39%] | 1 (0, 1, 0) [0.16%] | 8 | +33 | **-1** (243) |

One recording holds files of both (d1) and (d2), so the groups sum to more than the total. Query-file pairs equal recording-file pairs (one control query per recording). No group (c) file is named by any rule.

**Registered readings.**
1. **S holds.** Shifted at 240 names a (c), (d1) or (d2) file beyond today on 0 recordings (95% bound 0.10%), the second grid on 2 (Kryptic Minds - The Truth as its 2021 remaster, 253 hits on the second grid's search; Bug Kann - Made In Two Minutes (New Class A Remix) as its New Class A Edit, 288 on the second grid against 96 on the first). Shifted names nothing the second grid does not.
2. **O holds, narrowly.** Overlapping at 200 names such a file beyond today on 3 recordings against the second grid's 2; paired, 2 only by overlapping at 200 (Liftin Spirits - Cup A Cha as UFO (Ray Keith) - Untitled, (d2), 209 distinct hits against 163 under today's count; Andy Skopes - Jah Jah Man VIP as Jah Jah Man, (d1), 200) and 1 only by the second grid (Bug Kann). The difference rests on 3 recordings.

**Beside the readings.** Two windows at 240 add nothing beyond today. Overlapping at 242, the product's value chosen on session 135's recordings to name none of their files (0903), names one here: Kryptic Minds - The Truth as its 2021 remaster at 243 distinct hits (margin -1), a file the second grid also names. Its strongest d2 margin is +33.

**Blend (996 recordings; binomial reading only).** Only overlapping at 200 names a group file: SUV - Parklands (a second copy outside its cluster, (d1)) on 2 blends whose partner or played excerpt is SUV - Parklands (233 hits, margin -33 under 200); every other rule names none (bound 0.30%).

**Every group (d) pair named, for the user's listening** (an agent's reading of names, no verdict; none heard). Named by every rule: Kryptic Minds - The Truth as two other uploads of The Truth (one a label upload whose name the (d1)/(d2) rule cannot parse, so (d2)); SUV - Parklands as a second copy; Loxy & Resound - The Story as Storyboard; Trust feat. Mental Sharp - P.H.I.L.L.Y (VIP) as the original; Audio & Illusive - Vader as another copy; Dom & Roland - The Storm as its remix. Named only by some rules: listed under reading 1 and 2 above.

**Limits.** 30 s excerpts and blends, not plays in mixes; one collection; the (d1)/(d2) split is a name rule; the strongest file is a single detection; the pairs above are not verdicts.
