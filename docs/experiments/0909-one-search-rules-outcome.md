# 0909: rules of one search for short plays: session 148's outcome and recommendation

**Question** (brief 148, step 6; the orchestrating thread's request of 03:58). Which answer to short plays should the user take: the second grid (`--shifted-windows`, two searches), L2r at 240, W2 at 240, V3 at a threshold no stranger reaches, or none?

**The rule as built** (ADR 0028, proposed; commit `2d7cd283`). `identify --window-rule shifted|two-windows|overlapping`, off by default. In the search's second pass each candidate's hits are counted on the first grid of 10 s windows, on the grid 5 s later alone, and on both grids together (a hit counted once). `shifted`: 240 hits in 3 windows of either grid (L2r). `two-windows`: 240 first-grid hits in 2 windows (W2). `overlapping`: 242 distinct hits in 3 windows of both grids, or today's rule (V3 at 242). Off is byte-identical (0901).

| | Second grid (L+S) | L2r 240 | W2 240 | V3 242, or L | V3 200 |
|---|--:|--:|--:|--:|--:|
| Searches | 2 | 1 | 1 | 1 | 1 |
| Shared panels: wrong pairs (L 169), N1-N3 (0905) | 179, hold | **175, hold** | 204, fail | 204, fail | not run |
| Shared panels: true plays (L 388 + 286) | 415 + 306 | 414 + 306 | 573 + 389 | 573 + 389 | - |
| 135's 3,000 absent: recordings named beyond L (0906) | 1 (d1) | 0 | 0 | 0 (by choice) | 6 |
| 0712's 900 seen plays (0902, 0906) | 776 | 778 | 891 | 891 | 897 |
| 137's 4,000 fresh plays of 11-25 s (0908) | 2,894 | 2,897 | 3,643 | 3,642 | 3,772 |
| Queries naming a related version, of 419 (0790's cost) | 108 | 106 | 106 | 106 | 108 |
| Search and decoding at NAS scale, Stakka, against off (0907) | 1.66-1.76 | 1.01 | as L2r | as L2r | 1.00 |

**By 0904's rule, fixed before its runs:** a rule is offerable if it passes the shared panels' bars on both panels and the product check holds. L2r passes (175 wrong pairs, N1-N3 hold on both panels); W2 and V3 at 242 fail N1 and N3 on the first panel (35 added related-version pairs, 4 passages of 10 s newly wrong). The product check holds for all over the range its committed scorer compares (strengths of 40 hits or more, which holds every confident decision; 0906). L2r is the only offerable rule, so **L2r is recommended in place of `--shifted-windows`' second search.**

**Recommendation for the user.** Take `--window-rule shifted` instead of `--shifted-windows` as decisions queue item 1's opt-in answer, off by default: on every measure here its totals are close to the second grid's (plays 778 against 776 seen and 2,897 against 2,894 fresh, with 3 and 10 found only by it and 1 and 7 only by the second grid; 4 fewer wrong pairs on the shared panels; nothing named on the absent recordings; a related version on 2 fewer queries) with one search instead of two. Do not offer `two-windows` or `overlapping`: they find about a quarter more of the fresh short plays (26%; 15% more of the seen ones), mostly of 11 and 15 s, but name related versions on 10 s shared passages that neither today's rule nor the second grid names at any offset, and V3 at 200 names files on 6 of 3,000 absent recordings. Whether those two values stay in the code as research options is the user's choice; the defaults and thresholds of both engines are unchanged.

**What this rests on, and what it does not.** The shared panels are the development halves (seen), at 262 tracks; L2r's plays on the fresh panel are a reading of saved evidence, not a registration (0794 registered V3 at 200); the 20-play tie band and V3's 242 were set after the fresh panel was read; the recommendation does not rest on the fresh panel, since only one rule passed the bars. Before a default could change: ADR 0027's missing steps for `shifted` (validation halves, 0285's perturbations near the threshold, a fresh NAS panel registered for `shifted`, real mixes with short plays, both regressions with the option on).

**Reviews.** Codex `gpt-6.2-sol` (high): review 1 (the option), review 2 (the scorer and registration 0900), review 3 (the three rules and amendment 0904), and the numbers review of 0901-0909 before the final commit (D13; its corrections taken: the product check's range, timings that include decoding, totals against plays, the related-version measure, two counts). 0904's text says "related versions named" for this measure, and asks for every file in part B; both are read as stated here. No fallback model was needed.
