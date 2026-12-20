# 0812: The cost of `--shifted-windows` with one first pass for both grids

**Question** (brief 139, step 3; **seen**, no bar). How long does `identify --shifted-windows` search with the shared first pass (0811), against the search without the option and against the two separate searches before, at 262 tracks and at the NAS collection's size?

**Method** (registered in brief 139 before the runs, T1 and T2). Builds `s139-start` (`ce14e84`, two separate searches) and `s139-a` (`38a7a7f`, the shared first pass). `stakka-skynet-knowledge` (56:09), `identify --jobs 4 --verbose -f json`, at 262 tracks (`work/peaks`, 265 files indexed) and at NAS scale (`--store-only`, 40,666 records; saved index in `work/s139/cache`, built before), in the order start off, start on, a on, a off, a off, a on, start on, start off (`work/s139/checks.sh`, logs `work/s139/logs/t-*.log`, summary `work/s139/timing.py t`, `timing-t.json`). Search = the time `--verbose` reports less decoding; CPU = user plus system seconds of the process, decoding included; peak memory from `/usr/bin/time -v`. T1 and T2 ran from 23:22 to 23:37, under the earlier load: two other sessions and desktop use, a load average of 10-15 on the machine's 32 hardware threads. The times are indicative; each value is the mean of two runs, and each ratio divides the mean of a build's two runs on by the mean of its two runs off.

**Result.**

| | Search off, s | Search on, s | On / off | CPU off / on, s | CPU on / off | Peak memory off / on, GiB |
|---|--:|--:|--:|--:|--:|---|
| 262 tracks, before | 12.15 | 24.45 | 2.01 | 54.9 / 104.0 | 1.89 | 0.15 / 0.15 |
| 262 tracks, shared pass | 12.25 | 13.65 | **1.11** | 55.7 / 61.0 | 1.10 | 0.15 / 0.16 |
| NAS scale, before | 56.55 | 113.15 | 2.00 | 236.6 / 459.8 | 1.94 | 4.62 / 4.63 |
| NAS scale, shared pass | 58.05 | 104.6 | **1.80** | 242.3 / 426.1 | 1.76 | 4.62 / 4.72 |

The two runs of each setting lie within 1.8 s of each other at NAS scale and 0.2 s at 262 tracks. With the option on, the shared pass searches in 0.56 times the time of the two separate searches at 262 tracks and 0.92 times at NAS scale. At NAS scale the option now adds about 47 s to the search of this 56-minute mix at 4 jobs, about 50 s per hour (57 s and 60 s before). Peak memory with the option rises by about 0.1 GiB at NAS scale: each worker keeps a second set of window buffers.

**T4, the series after the machine was freed** (registered at 00:05, the same order and measures, 00:40-01:06; `timing.py t4`, `timing-t4.json`). Other sessions then took up the machine: load average 35-42 on 32 hardware threads, about three times T2's.

| | Search off, s | Search on, s | On / off | CPU off / on, s | CPU on / off |
|---|--:|--:|--:|--:|--:|
| 262 tracks, before | 25.05 | 53.95 | 2.15 | 104.0 / 200.4 | 1.93 |
| 262 tracks, shared pass | 27.25 | 30.95 | **1.14** | 105.1 / 116.0 | 1.10 |
| NAS scale, before | 93.75 | 178.7 | 1.91 | 377.3 / 708.5 | 1.88 |
| NAS scale, shared pass | 97.0 | 181.35 | **1.87** | 399.6 / 722.0 | 1.81 |

At 262 tracks T4 repeats T1's result. At NAS scale it does not resolve the change: the series drifted (start off 102.1 s first and 85.4 s last, start on 194.7 and 162.7 s) by more than the 10% of the search with the option that T2 and 0810 put on the shared analysis, and the memory-bound line making, done per grid, was slowed by the other sessions' load.

**Off.** With the option off the new build used more time and CPU than the start build in every series, though each build's off runs sit symmetrically in it: search +0.8% (T1), +2.7% (T2), +8.8% and +3.5% (T4), CPU +1.4%, +2.4%, +1.1% and +5.9%. The default search is the same code with one grid. T5 (registered after T4; `work/s139/t5.sh`, `--jobs 2`, start a a start three times at 262 tracks, under T4's load) alternated the two builds off only: CPU 100.05 s for the start build against 99.98 s for the new one, search 45.6 against 46.4 s, with each build's runs spread over 42.0-48.9 s. The off path costs the same CPU; the earlier differences are within the load's spread.

**Conclusion.** The shared first pass removes what 0810 measured as shared: nearly all of the second search at 262 tracks (2.01 to 1.11 in T1, 2.15 to 1.14 in T4) and, under the lighter load of T2, about a fifth of it at NAS scale (2.00 to 1.80); under T4's heavy load the NAS-scale change is within the drift. At NAS scale making each window's lines, done per grid, is most of the cost. Limits: one seen mix, two runs per setting, a shared machine, 4 jobs (at 8 jobs session 136 measured 28-32 s more per hour before the change).
