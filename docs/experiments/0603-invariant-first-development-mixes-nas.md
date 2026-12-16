# 0603: the scheduled ladder on the development mixes at NAS scale, timed (run A)

**Question** (0602, run A). With the rungs the invariant pass names in each window, does the ladder keep its confident answers on the three development mixes against the NAS collection, and what does the cascade cost against the full ladder?
**Method.** Build `s118-a` (`aea206c`), `work/s118/r1.sh`, 03:40-03:58: per mix F, S40, S40, F, each process alone on CPUs 12-15 and 28-31 with 8 jobs (CPUs 0-11 and 16-27 loaded by other sessions; memory bus shared), then the ladder with no rung (loading, decoding) and S20 once. The invariant passes are 0600's (`b1.sh`, `b3.sh`, quota 40) and `b4.sh` (version 1, quota 20), timed the same way. Scored by `rung_schedule.py compare` and `cost` (`work/s118/runA/compare-S40.txt`, `compare-S20.txt`, `cost-40.txt`, `cost-20.txt`). The repeated runs gave equal reports (F1 = F2, S1 = S2 apart from wall time), and F1 equals 0600's full scan by build `s114-final` apart from wall time. Seen data; **40 referenced tracks**.

| Three mixes | F | S40 | S20 |
|---|--:|--:|--:|
| Confident plays kept (of 118) | 118 | **118** | 118 |
| Confident seconds covered (of 30,177.4) | 30,177.4 | **30,107.4 (99.77%)** | 30,131.7 (99.85%) |
| Additions | - | **0** | 0 |
| Window-rung pairs chosen (of 83,312), with the second searches; fallback windows | 100% | 37.9%, 38.5%; 6 (1 mix) | 36.9%, 38.1%; 13 (2 mixes) |
| Process CPU per run, s: stakka; razorjack; nocny | 678.1, 678.0; 548.5, 549.1; 849.3, 872.7 | 261.5, 257.8; 214.0, 215.9; 420.3, 418.6 | 260.1; 200.6; 445.3 |
| Ladder search CPU (less loading and decoding, 51.6 s) | 2,036.2 | 842.5 (41.4%) | 854.3 (42.0%) |
| Invariant search CPU; analysis at most | - | 606.8; 93.8 | 302.7; 92.0 |
| **Cascade's search / F's search** | 100% | **75.78%** (per mix 67.3, 76.3, 82.1) | 61.34% (54.0, 59.1, 68.5) |
| Cold workflow (both processes whole, the invariant index built) / F's process | 100% | 197.9% | 178.4% |
| Peak resident memory | 5.1-5.2 GB | 5.0 GB, and the invariant pass 10.2-10.9 GB | 4.9-5.1 GB, and 5.7-5.9 GB |

- **R1** held: 118 of 118 plays, 99.77% of the seconds (per mix 100%, 99.25%, 99.90%). The 70.0 s not covered lie in five plays: Kinetic (Omni Trio) 1115.6-1140.6 s: the invariant engine's first line of it is at 1161 s and its first counted window starts at 1180 s, so the spread brings Kinetic's rungs (1.059) only from the window at 1150 s, and the windows before carry the outgoing Two Faced's (1.0395, five rungs away); Carlito & DJ Addiction's upload 1447.6-1481.9 s, a play the ladder splits at three speeds (1.0404, 1.0642, 1.0532) and the invariant engine holds as one at 1.055, so the first part's rungs lie 3.6 rungs away; Dead Fall's two files 2518-2523 s (their starts); and 0.8 s at the end of a segment of another Carlito file. Every play stays confident with its file. Per mix `razorjack-2003-03-29` alone is below 99.5%; the bar is on the run.
- **R2** held: no addition; 116 of 123 detections are equal in file, start, end and hits.
- **The fallback** fired once (S40, `razorjack-2003-03-29`): the four files of one recording carrying two titles (Future Cut's The Specialist and Sex Drive) at 341-403 s that the invariant engine names and the full ladder holds below confidence (0554); 6 windows searched again on every rung; those proposals stayed below confidence.
- **R3** failed: the cascade's search costs 75.78% of the full ladder's (the bar: at most 75%); the session's half fails too. The scheduled ladder costs 41.4% of the full one for 37.9% of the window-rungs (its windows hold the known tracks' lines and the fallback); the quota-40 invariant search adds 29.8% and its analysis at most 4.6%. S20 (no bar) costs 61.34%, under 75% and above half. These are the registered charges: the analysis is charged at 8 times its wall time and the invariant search is a difference of two processes, so they are bounds and estimates, not a measured CPU of the analysis. With the ladder's loading and one decoding shared, 76.4% and 62.3%.

**Conclusion.** The schedule keeps every confident play and 99.77% of the confident seconds on the development mixes at NAS scale, with nothing added, but the cascade costs 75.8% of the ladder's search, failing R3 (75%) and the session's 50%; with version 1 (quota 20) it costs 61.3%, still above half. Built from its store, the invariant index makes a cold run of the cascade cost about twice the ladder alone. Seen data, three mixes.
