# 0533: how often a pitch band chosen by support would hold more hits

**Question** (brief 111, step 4b; a measurement, no change). The line fit keeps the hits within `SHIFT_TOLERANCE_BINS` (1 bin) of the most frequent shift of pitch in the winning cluster (`of_one_shift`, `most_frequent_shift`), so shifts of 0, 9, 10 and 11 bins keep one hit where a band centred on 10 holds three. How often does the band of 3 bins with the most hits hold more than the band around the most frequent shift, by how many hits, and how often would the difference move a window across 3 hits or a detection across the rule?
**Method.** Build `s111-census` (commit `3854b51` with the feature `search-profile`; without it the census is compiled out). For each line found, the most hits of the winning cluster within one band of 3 bins wherever centred, against the line's hits; for each line sought in vain, whether a scored cluster held 3 hits in one band (every cluster of 3 raw hits or more is scored when no line is found, so none is missed). Each line's gain is added to the detection that holds its (asset, window, hits), when exactly one does (otherwise the line is counted as ambiguous). The measure takes the winning cluster only, as if the band changed nothing else: another band could make another cluster, slope or second line win. Gains are summed per detection, so the census tests rules on a detection's hits and windows only; a rule on counted windows, such as the T3-44 clause of session 112's union, would need each window's gain (found by the merge's review). `work/s111/scripts/census.py` reads `search-profile.json`. Version 1, default range, rule 50 hits in 3 windows (0304). Seen panels: the 262-track sweep of seed 2026 and the NAS sweep of seed 2031 (`work/s96/panels`), 720 searches each. Both runs' reports and chain lines equal the base's (`work/s111/scripts/same_all.py`).

| | 262 tracks, seed 2026 | NAS, seed 2031 |
|---|--:|--:|
| (asset, window) groups; lines sought; lines found | 440,979; 408,170; 21,539 | 83,103,749; 72,661,826; 1,906,030 |
| Lines whose fullest 3-bin band holds more hits | 1,154 (**5.36%**) | 90,510 (**4.75%**) |
| by 1 hit; 2; 3-4; 5 or more | 1,062; 74; 17; 1 | 86,292; 3,987; 226; 5 |
| Extra hits in all | 1,270 | 94,983 |
| Lines sought in vain with a band of 3 hits | 5,111 | 685,435 |
| of them a group's first line (a window across 3 hits) | 3,408 (0.77% of groups) | 488,261 (0.59% of groups) |
| Detections with a gain; of 3 windows or more | 46; 33 | 1,905; 170 |
| of those, already at the rule | 32 | 163 |
| moved across 50 hits in 3 windows | **0** | **1** (48 + 2) |
| Lines matched to no single detection | 1 | 267 |

- The largest gains in a detection are 5 hits (262: 146 to 151 hits; NAS: 160 and 251, all already confident). Most lines that gain gain one hit.
- The one NAS detection moved across the rule holds 48 hits in 3 windows; both detections of that size in the run are other files of the query's own title (Ed Rush, Optical & Fierce "Alien Girl" on query 011 at +8%, and Cause 4 Concern "Synergy" on query 015 at +0%), so whichever of the two gained, the band would add a copy of the right recording, not a detection of no known relation (the census cannot tell which, nor what a search with the band rule changed would report).
- Windows across 3 hits: in 0.77% and 0.59% of all groups no line is found and yet one band holds 3 hits. The 720 searches hold only a few thousand windows of right pairs, so nearly all of the 488,261 at NAS scale belong to chance pairs (0392: about 61 raw hits by chance per pair with hits; this run's census of indexed queries gives a mean of 57.6). A band chosen by support would add chance lines as well as right ones.

**Conclusion.** On seen data a band chosen by support would hold more hits in about 5% of the lines found, nearly always one more; it would move no detection across the rule at 262 tracks and one at NAS scale, a copy of the right recording. The gain is small and the cost in chance lines is unmeasured, so a registered variant would need the chance side (class (iii) maxima) before it could help. Rests on 79 distinct recordings at 262 tracks and 79 at NAS scale (each sweep's 80 files).
