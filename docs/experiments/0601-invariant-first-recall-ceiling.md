# 0601: the nearest rung a schedule keeps, by margin, from saved reports (seen)

**Question** (brief 118, step 2; no bar). If the ladder searched only the rungs near the invariant engine's confident answers in each window, how many of the full ladder's confident detections and of their windows would still be searched on the rung nearest their speed, for a margin of k = 0 to 3 rungs, and what does that cost in rungs?
**Method.** `rung_schedule.py ceiling` (after review 1) on the three development mixes: the full ladder's scans and the invariant pass of 0600 (quota 40, union), at NAS scale (`work/s118/nas/`) and at 262 tracks (`work/s118/w262/`). The schedule (brief D2-D4): in each window that a confident detection counts (a quarter of the quota in hits) and whose neighbours are counted too, the rungs within k of the nearest rung to that detection's speed on both ladders, united over the detections whose counted windows lie within 3 windows (the spread); every other window on every rung. A ladder detection's windows are those its span touches; a window is kept when it is searched on every rung or on the detection's nearest rung. Output `work/s118/ceiling-nas.txt`, `ceiling-262.txt`. The spread (3) was chosen here, on these seen mixes: without it, at k = 3 and NAS scale, 98.8%, 93.3% and 97.7% of the windows were kept (the losses at transitions, where the ladder sees the incoming track a window or two before the invariant engine counts it).

| NAS scale, spread 3 | k = 0 | k = 1 | k = 2 | k = 3 |
|---|--:|--:|--:|--:|
| Windows of confident detections kept (of 3,114) | 2,988 (96.0%) | 3,043 (97.7%) | 3,054 (98.1%) | **3,093 (99.3%)** |
| Detections with every window kept (of 123) | 96 | 101 | 105 | **116** |
| Detections with 3 windows or more kept | 117 | 119 | 120 | 123 |
| Window-rung pairs searched | 20.5% | 27.0% | 32.7% | **37.9%** |

| 262 tracks, spread 3 | k = 0 | k = 3 |
|---|--:|--:|
| Windows kept (of 1,018) | 1,000 (98.2%) | 1,016 (99.8%) |
| Detections whole (of 38); with 3 windows or more | 32; 37 | 36; 38 |
| Window-rung pairs searched | 48.7% | 56.7% |

At 262 tracks k = 1 and k = 2 also keep 1,000 windows and 32 whole detections (37 with 3 windows or more), at 51.5% and 54.1% of the window-rungs.

- **Where the losses are (NAS, k = 3).** The 21 windows not kept belong to 7 detections (Kontempt's two files 42 of 43 and 39 of 40, Kinetic 37 of 41, Carlito & DJ Addiction 10 of 11 on one file and 3 of 13 on a detection at 1.0404 of the upload, which the invariant engine names from 1481 s only, its first counted window at 1500-1510 s, Dead Fall 26 of 28 on two files); every detection keeps 3 windows or more. The two engines' speeds agree closely for most files (Escape Route 1.04705 against 1.04705), not for all (a Carlito file at 1.04217 against 1.05689).
- **Cost.** At NAS scale the invariant engine names most of each mix, so the schedule keeps 34.7%, 29.3% and 46.5% of the window-rungs (in `nocny-trans-vertical-2002-08-23` 83 of 401 windows have no counted detection and 127 take every rung, edges included). At 262 tracks it names fewer files (the NAS's are absent), so 24.0%, 63.9% and 79.1% are kept.
- **What this does not show.** This counts the nearest rung's availability over each detection's span, not recall: removing rungs changes which lines compete in a window, so chains and fits can differ even where the nearest rung stays, and windows of a span where the chain has no line count as kept. Only the replay (0603-0604) measures decisions.

**Conclusion.** With k = 3 and a spread of 3, the schedule keeps 99.3% of the full ladder's confident windows at NAS scale and 99.8% at 262 tracks, and every confident detection keeps 3 windows or more, while choosing 38% of the window-rungs at NAS scale. Seen data, three mixes of 40 referenced tracks; the spread was fitted on them.
