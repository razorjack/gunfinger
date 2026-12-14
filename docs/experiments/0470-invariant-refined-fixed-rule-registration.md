# 0470: refined event points registered again, with the base's rule fixed before the run

**Question** (brief 104, step 3; registered in the commit that adds this file, before any run of the candidate on data it has not seen). With the base's rules fixed in advance (100 hits in 3 windows at 262 tracks, 128 at NAS scale), does `refined+query-dense+quota-40` (event points refined below a bin and a step, the hash's fields quantised after subtraction; 0442) answer more damaged queries than the base `query-dense+quota-40` without losing plays, sweep answers or precision, and does it widen the NAS-scale margin of the weakest right answer over the strongest detection with no known relation?
**Why.** Session 101's registration failed on one bar (0443-0444): 0304's procedure, applied to the candidate's own calibration set, lowered its rule to 85 and the related versions named rose to 141 (bar 92). Session 102 found that a rule fixed before the run removes the derivation from a variant's verdict (0453). 0392 and 0412 found that the NAS-scale margin is set by the true hits a right answer gathers, which `refined` raises (0442: +28.4% at half-bin speeds, +5.5% to +11.6% under damage).
**Code.** `21e4a7a` restored on master (`invariant::profile::Refinement::Parabola`, name `refined`), and `invariant-nas` reads a refined store of the NAS collection; a collection store holding event points of another front end than the chosen profile's is refused (`invariant::scale::check_front_end`). The 262-track refined store rebuilt by the restored code equals session 101's byte for byte.

| Bar (both profiles under the same fixed rule, same build and renders) | Holds when |
|---|---|
| B1 `robust` seed 2066 (2,600 indexed queries): confidently right | candidate at least base + 15 |
| B2 generated mixes seed 2065 (16 mixes): plays confidently right | candidate at least base - 2 |
| B3 sweeps 2063 and 2064, sweep and half-bin speeds pooled: confidently right | candidate at least base |
| B4 lost over B1-B3: right under the base, not under the candidate | at most 15 |
| B5 every candidate run: confident wrong; held-out confident; sweeps' confident class (iii) (session 96's classes, the ladder's 262 sweeps as witness) | 0; 0; 0 |
| S1 shared panels' development halves (seen): queries naming a related version, played file left out, panels 1 + 2 | at most 92 |
| N1 NAS, seen sweep seeds 2026, 2031-2034: smallest margin of the weakest right answer over the strongest class (iii) detection (`work/s98/margins.py`) | at least 2.31 (base 2.10, 0412, times 1.10); at most 1 miss |
| N2 NAS, fresh sweep seeds 2067 and 2068: confident class (iii) | 0 per seed |
| N3 NAS, fresh seeds 2067 and 2068: confidently right | candidate at least base per seed |
| N4 NAS, fresh seeds: every confident class (ii) detection, beside the ladder's hits on the same query and recording | listed |

- **The numbers' origin.** On seen data at rule 100 the candidate gained 28 `robust` queries net (38 gained, 10 lost), lost 2 mix plays net and changed no sweep answer (sessions 98's and 101's protocol reports, read again): B1 asks half the seen net gain on fresh queries, B2 and B4 allow the seen losses and little more. S1 is 0440's bar; N1's 1.10 is the gain counted as widening; 2.10-2.31 is reported as wider below the registered gain and fails.
- **A58** (116 hits in 3 windows under quota 40) is counted beside every bar and decides none.
- **Finer places do not help where the work needs it** if N1's smallest margin is at or below 2.10, or the weakest right answer at NAS scale rises no more than the strongest class (iii) detection on most seen seeds, although the true hits per second rose (0442).
- **The code.** It stays in the tree until N1-N4 have been run (session 106 runs them first if the store finishes after this session). Recommended, opt-in, only if every bar holds; any failed bar ends the variant and session 106 removes the code, reviewed.
- Rests on: fresh sweep panels of about 80 recordings per seed (60 indexed), the mixes' and `robust`'s panels (counted with `families` in 0471), the shared panels' 22 recordings in 9 families, and the NAS seen seeds' 203 distinct recordings (by the duplicate clusters).

**Conclusion.** Registered before any fresh run; results in 0471 (262 tracks), 0472 (the shared panels) and 0473 (the outcome so far).
