# 0393: version 1's NAS-scale rule on fresh sweep seeds: R1 holds, R2 fails

**Question** (brief 96, step 3c; R1-R3 registered in `e32ef0c` before seeds 2033 and 2034 were drawn). Under the rule 0391 derived against class (iii) (confident at 67 hits in 3 windows, possible 62), does version 1 at NAS scale make no class (iii) detection confident (R1), answer at least version 0's queries under 40 hits and lose none of them (R2), and which class (ii) detections are confident, beside the ladder (R3)?
**Method.** Build `s96-b` (`5339230`), `work/s96/fresh.sh` in `work/s96/fresh`: panels drawn by the ladder's 262-track sweeps into `work/s96/panels/`, then on the same renders the ladder at NAS scale (default matcher, its saved index copied), version 0 (`--invariant-variant v0`, 40 hits) and version 1 (`--invariant-rule 67,62`) with `invariant-nas` (40,559 and 40,555 assets). Classes as fixed in step 3a (`work/s96/classes.py`), R1-R3 by `work/s96/registration.py` (output `work/s96/registration.txt`). Each seed 720 queries (540 indexed, 180 held out); **129 distinct recordings** over both seeds (78 and 77, 19 held out each; duplicate clusters joined). Each seed was run once; nothing was changed after the runs.

| At NAS scale | Ladder | Version 0 (40) | Version 1 (67, registered) | Version 1 (50, not registered) |
|---|--:|--:|--:|--:|
| 2033: right of 540; lost against version 0 | 540 | 538 | 540; 0 | 540; 0 |
| 2034: right of 540; lost against version 0 | 540 | 539 | **538; 1** | 539; 0 |
| **R1**: confident class (iii), both seeds | 0 | 0 | **0** | 0 |
| Confident class (ii), 2033; 2034 | 9; 0 | 7; 6 | 9; 7 | 9; 8 |
| Weakest right, 2033; 2034 | 657; 594 | 79; 62 | 77; 71 | |
| Strongest class (ii), hits/windows | 314/3; 237/3 | 160/3; 115/3 | 202/3; 130/3 | |
| Strongest class (iii) | 129/3; 53/3 | 51/2; 36/3 | 56/2; 42/2 | |
| Null, indexed: median; 99th pct (2033; 2034) | 10; 109 / 10; 43 | 0; 28 / 0; 28 | 7; 31 / 7; 31 | |

- **R1 holds**: no class (iii) detection of version 1 is confident on either seed, at 67 or at 50; its strongest class (iii) detections have 2 windows (Aphrodite - Hazey Bass on Karma Sutra, 56 hits; Absolute Zero & Subphonics - The Code (Renegade Hardware, 1998) on the query of its Usual Suspects remix, 42, a pair on no record). One class (iii) detection holds 41 hits in 3 windows: Ed Rush & Optical - Funktion (Marky & Bungle Remix) [CUT] on Funktion at +1% of seed 2034, a remix by name with no record, below both rules.
- **R2 fails on seed 2034**: Bad Company - The Fear at -8% (`extra/c-bad_company-the_fear-sour.mp3`) holds 62 hits in 3 windows under version 1, below 67; version 0 answers it (above 40). So version 1 gives 538 against version 0's 539, one lost. On seed 2033 R2 holds (540 against 538). Under the 262-track rule (50) both seeds would have met R2 (540 and 539, none lost); that rule was not the registered one.
- **R3, every confident class (ii) detection of version 1** (all with a `different` verdict): Bad Company - The Nine (Evol Intent VIP) on the queries of The Nine, at all nine speeds of seed 2033 (88-202 hits; the ladder 246-314 on the same queries, confident on all nine; version 0 66-160) and at seven of seed 2034 (70-130; the ladder 168-237, below its rule; version 0 50-115).
- The ladder at NAS scale names The Nine's VIP confidently on 9 queries of seed 2033 and none of 2034, against weakest right answers of 657 and 594 (margin over class ii 2.1 and 2.5, over class iii 5.1 and 11.2; its class iii top is Ant Miles - Sea Of Chaos on China Town, 129 hits).

**Conclusion.** The registration fails on R2 by one query: the rule from 0304's procedure (67) sits above a right detection of 62 hits that version 0's rule keeps (the weakest confident version 1 answers under 67 are 77 and 71), so it loses answers that version 0's lower rule keeps, while R1 shows that no recording without a known relation reached confidence. By 3d, version 1 stays the default under its 262-track rule (50), and the NAS-scale rule stays open; nothing is recorded in `docs/calibration.md` as version 1's rule at that size. Every confident detection of another recording on the fresh seeds is one VIP pair that the ladder also names. Limits: two seeds of 129 recordings; one VIP decides R3; the classes are bookkeeping.
