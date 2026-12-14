# 0485: the union "A58 or T3" registered, its setting fixed from seen data

**Question** (brief 108, step 1). Session 105's T3-38 failed in place of A58 (0482, 0484). Can T3 be added to A58 as a second clause, so that no answer A58 gives is lost, with T3's setting fixed in advance above every detection with no known relation seen so far?
**Method.** The procedure was committed in `b25cceb` before any statistic was computed; the setting and the bars in `5058481` (06:21:24), before the first fresh render (06:21:52). M is the largest T3 statistic of a class (iii) detection (session 96's classes, the saved ladder witnesses) in every classed set seen: session 102's calibration sets of the four configurations, the NAS sweeps 2026 and 2031-2036 of both profiles, version 1's three NAS scans, and session 105's fresh sweeps 2070 and 2071 at both sizes (`work/s108/m.json`; `window_rule.py derive`, its `strongest` field, no code change). M0 is the same over stage one's sets alone (`m0.json`). The margin is the growth the record shows when fresh data were last added, g = M / M0, and S = ceil(M x g), at least M + 2. Detections that other panels credit to no relation (role other in `robust` 2026 and 2073, wrong entries in mixes 2026 and 2072) were bounded by their hits x 20 / quota from the reports. No count of right answers was computed before the freeze. Rests on the classed sets: at 262 tracks session 102's calibration sweep 2026 (80 files in 79 recording families) and the Stakka scan (11 referenced tracks; three density versions); at NAS scale the seven sweeps' 224 recording families (167 over 2026 and 2031-2032, 129 over 2033-2034, 80 and 76 for 2035 and 2036) and version 1's scans' 40 tracks; and session 105's fresh sweeps' 129 recording families.

| Quantity | Value | Where |
|---|--:|---|
| M0, strongest class (iii) T3 over stage one's sets | 33 | Terminal Outkasts - Deadlock, version 1 at NAS scale, windows 11, 8, 14, 4 |
| M, with session 105's fresh sweeps | 38 | Bad Company - Bullet Time (Maldini VIP), version 1 at NAS scale (sweep 2071), windows 10, 19, 9 |
| Bound on role other in `robust` (v1; q40) | 15.0; 14.5 | largest `strongest_wrong_hits` x 20 / quota |
| Bound on wrong entries in mixes (v1; q40) | 16.0; 8.5 | largest `false_candidates` hits x 20 / quota |
| g = M / M0 | 1.152 | |
| **S = ceil(38 x 1.152)** | **44** | above M + 2 = 40 |

**The frozen rule "A58 or T3-44".** Confident when A58 holds (at least 3 windows, scaled hits summed at least 58), or when at least 3 windows hold at least 5 scaled hits each and those windows sum to at least 44. Version 1: 58 hits, or windows of at least 5 hits summing to at least 44. `query-dense+quota-40`: 116 hits, or windows of at least 10 hits summing to at least 88. One setting for both profiles and both sizes. T3's statistic is never above A58's, so a detection the union adds has a counted-window sum of at least 44 and a total under 58 scaled hits.

**Fresh data** (each run once with `--chain-windows`, build `work/bin/s108-a/`): sweeps 2074 and 2075 at 262 tracks and at NAS scale (panels drawn by the ladder into `work/s108/panels/`, the ladder's NAS sweeps as witness), `robust` 2076 and mixes 2077 (16 mixes) at 262 tracks, both profiles.

| Bar (each profile) | Holds when |
|---|---|
| U1, the null | no confident class (iii) detection on either sweep seed at either size; no wrong entry in mixes 2077; no confident role-other detection in `robust` 2076 |
| U2, no loss | 0 of A58's right answers lost in any fresh configuration (by construction; checked) |
| U3, worth having | `robust` 2076 right answers at least A58's + 40 for each profile; mix plays: no gain required (T3 gained none net in 0481 and 0482), gains reported |
| U4 (reported) | each class (ii) and same-title detection the union makes confident and A58 does not, named with the ladder's hits on the pair |

**What would show the window rule adds nothing safe**: a failure of U1 through a detection that A58 does not make, or a `robust` gain under 40 for either profile. Either way A58 stays.

**Conclusion.** The union is registered with T3 at 44 scaled hits, derived from seen data by a procedure fixed first: the strongest detection of no known relation seen (38) times the relative jump the last fresh sweeps produced (38 / 33), rounded up. Limits: the margin rests on one observed jump (33 to 38); the classes are bookkeeping.
