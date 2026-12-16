# 0604: the scheduled ladder at 262 tracks and on fresh generated mixes (runs B and C)

**Question** (0602, runs B and C). Does the schedule keep the full ladder's confident answers where the library is the corpus's 262 tracks, on the development mixes (seen) and on 64 mixes never searched before, and is the search with every rung chosen the full ladder's?
**Method.** Build `s118-a`, `work/s118/r2.sh`, 03:33-03:49, CPUs 0-11 and 16-27 at nice 15, 12 jobs, beside other sessions (times indicative only). B: `scan` of the three development mixes, F and S40 (schedules from 0600's 262-track invariant pass). C: `mixes --seed 2180 --count 64` (26,500.8 s; 768 plays, 604 of them of indexed tracks, **192 distinct indexed files in 180 clusters** (244 files in 229 clusters with the held-out ones), the recordings the corpus's and seen, the mixes new): F (which rendered them), the invariant pass on the same renders (quota 40, union, `--chain-windows`), then S40 and the arm with every window on every rung, both reading those renders. Scored by `rung_schedule.py compare` (`work/s118/runB/compare.txt`, `work/s118/runC/`).

| | B: development mixes, 262 | C: fresh mixes, seed 2180 |
|---|--:|--:|
| Confident plays kept | **37 of 37** | **651 of 651** |
| Confident seconds covered | 9,866.5 of 9,867.3 (**99.99%**) | 24,285.1 of 24,285.1 (**100%**) |
| Additions | **0** | **0** |
| Detections equal in file, start, end and hits | 36 of 38 | 650 of 651 |
| Window-rung pairs searched (first search) | 56.7% | 56.9% (125,070 of 219,924; 328 more in the fallback) |
| Fallback | none | 2 mixes, 4 windows |
| Process CPU, s (shared CPUs): F; S40; invariant pass | 357.1; 220.8; 127.1 (0600) | 925.5 (the all-rungs rerun; F itself, which rendered, 1,666.0); 607.1; 312.6 |

- **R1 and R2 held on B and C.** B loses 0.8 s of confident time, all of it Dead Fall's: 0.3 s at its start and 0.5 s at its end (2789.0-2789.5 s). On C every play, second and pair of a mix and a file is kept and nothing is added.
- **The identity.** C's arm with every rung chosen wrote a report byte-identical to F's (the smoke run had shown it at 262 tracks for a scan, apart from wall time; run A shows that `s118-a`'s full ladder gives `s114-final`'s report at NAS scale).
- **The fallback** fired where the invariant engine names a file the ladder holds below confidence: SKC's Recharger (Black Sun Empire Remix), two files (mix-14, windows 1-2), and Cause 4 Concern's Synergy (Black Sun Empire Remix) (mix-48, windows 17-18; the ladder holds it as possible, and the invariant engine confidently, so it is the union's one gain on C, section on the union in 0605). After the second search of those windows the ladder still holds them below confidence.
- **Cost at 262 tracks.** The invariant engine names fewer files here (the NAS's are absent, the generated plays are short, so many windows are edges): S40 searches 57% of the window-rungs, and S40 with the invariant pass costs about what the full ladder costs (C: 919.7 against 925.5 s; B: 347.9 against 357.1 s), on shared CPUs, so the small differences are indicative. Why the saving is so small here was not measured. No bar.

**Conclusion.** At 262 tracks the schedule keeps every confident play and every second but one, on the seen development mixes and on 64 new mixes of 192 files (180 clusters), adds nothing, and gives the full ladder's report where every rung is chosen; it saves little CPU at this size (process CPU on shared CPUs). The recordings of C are the corpus's, so C tests new mixes, not new recordings.
