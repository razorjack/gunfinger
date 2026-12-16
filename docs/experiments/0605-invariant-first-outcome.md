# 0605: the outcome, the union as a by-product, and what a product would need

**Question** (brief 118, steps 5 and 6; 0602's outcome). Did the scheduled ladder pass its bars; what does the invariant pass answer that the full ladder does not, at no further search; and what would a product need?
**Method.** 0603 (run A) and 0604 (B, C); the union's answers from the invariant passes' reports (quota 40, union) against F's, by track for the scans (their scores) and by play for the mixes (their scores against the plans), with the present verdicts, same titles and clusters (`work/s118/runC/`). Store sizes from `du`; the NAS collection's audio about 4,200 h (session 33's estimate at 40,126 records).

| Bar (0602) | A: development mixes, NAS | B: 262 tracks | C: fresh mixes | Verdict |
|---|--:|--:|--:|--:|
| R1 plays kept, at least 99.5% | 118 of 118 | 37 of 37 | 651 of 651 | held |
| R1 seconds, at least 99.5% | 99.77% | 99.99% | 100% | held |
| R2 no addition | 0 | 0 | 0 | held |
| R3 cascade's search at most 75% of F's | **75.78%** | - | - | **failed** |
| The session's budget, at most half | 75.78% (S20: 61.34%) | - | - | **failed** (stop rule, 0600) |

- **Outcome for session 119.** S40 fails R3 and the session's half, so it is not admissible; it holds R1 and R2 on A, B and C and changes no confident answer of the base except 69.9 s of play starts on A (five plays, all kept). Version 1 (quota 20) as the invariant pass (S20, no bar) costs 61.34% with the same recall on A (118 of 118, 99.85%).
- **The union as a by-product** (no further search). A: on track level the invariant pass identifies no track the ladder does not (it misses one, Bulletproof - Anthrax in `nocny-trans-vertical-2002-08-23`); by file it names the four further files of Future Cut's The Specialist and Sex Drive at 341-403 s in `razorjack-2003-03-29` that the full ladder holds below confidence, group (a) (0554 found the same). C: one play, Cause 4 Concern's Synergy (Black Sun Empire Remix) in mix-48, which the ladder holds as possible, group (a); the ladder answers 23 plays the union does not. No confident wrong answer on either side; no group (c) or (d) pair, so none to list for the user.
- **What a product would need.** A second store (3.8 GB for the NAS collection's event points, about 0.9 MB per hour of audio, beside the ladder's 3.0 GB store and 4.3 GB saved index); a saved invariant index, which does not exist (it is built from the store on each run: 126-143 s on 8 CPUs, about 850 CPU s, so a cold run of the cascade costs about twice the ladder alone, 0603); memory for both indexes at once (the invariant index's process peaks at 10.2-10.9 GB at quota 40, 5.7-5.9 GB for version 1, the ladder's at 5.1 GB); the invariant engine's union rule, which the product does not have; and the schedule (`rung_schedule.py make`, 0.09 s per mix).
- **The fallback's worst case.** On a mix neither engine knows, the invariant pass names nothing and every window takes every rung: the full ladder plus the invariant pass, about 1.34 times the ladder's search at quota 40 by 0603's figures (search and analysis bound added to the full search; 1.19 for version 1). Not measured on such a mix; `nocny-trans-vertical-2002-08-23`, with 302 of 401 windows unnamed, cost 82.1%.

**Conclusion.** Run first, the invariant engine names the ladder's rungs well enough that the ladder keeps its confident answers (every play on 806 plays of new and seen mixes, at least 99.77% of the seconds, nothing added), but the cascade saves only a quarter of the ladder's search at NAS scale, because the invariant search costs 30% of it and the schedule keeps 38% of the window-rungs; it fails the registered 75% and the session's 50%. Seen mixes (A, B: 40 referenced tracks) and 64 new mixes of 192 corpus files (C).
