# 0413: quota 40 confirmed on fresh seeds at NAS scale, and the outcome

**Question** (brief 98, R3, registered in `ab2eeef`; candidate and rule fixed in D7, `fca1a66`, before its fresh runs). For quota 40, the candidate R2 named (0411, 0412), under its NAS rule by 0391's procedure (confident at 128 hits in 3 windows, possible 123: the geometric mean of the weakest right answer 155 and the strongest class iii detection 105 over its five seen sweeps), on fresh sweep seeds 2035 and 2036 at NAS scale: C1 no confident detection with no known relation; C2 at least version 1's right answers (its rule, 50 hits) on the same queries, none lost; C3 every confident related detection named beside the ladder and version 1?
**Method.** Build `s98-b` (`8f63147`). Panels drawn by the ladder's 262-track sweeps into `work/s98/panels/`; on the same renders in `work/s98/fresh` the ladder at NAS scale (default matcher; `fresh-base.sh`, run at 03:07-03:55 and read only after the candidate's), version 1 (no option) and quota 40 (`--invariant-variant query-dense+quota-40 --invariant-rule 128,123`; `fresh-cand.sh`), 40,550 and 40,555 assets. Bars by `work/s98/confirm.py` (each rule applied to hits and windows; output `work/s98/confirm.txt`), margins by `margins.py` (`work/s98/margins-fresh.txt`). Each seed 720 queries (540 indexed, 180 held out), run once, nothing changed after. Rests on **80 and 76 recordings** per seed (60 and 56 indexed, 20 held out each; `families`).

| Fresh seeds 2035 / 2036, NAS scale | Ladder | Version 1 (50) | Quota 40 (128, registered) |
|---|--:|--:|--:|
| Right of 540 | 540 / 540 | 532 / 539 | **539 / 540** |
| **C2**: lost against version 1 | | | **0 / 0 (holds)** |
| **C1**: confident class (iii) | 0 / 0 | 0 / 0 | **0 / 0 (holds)** |
| Confident class (ii) | 0 / 0 | 9 / 20 | 8 / 14 |
| Weakest right (3 windows, any rule); misses | 652 / 729; 0 | 59 / 43; 8 / 0 | 197 / 166; 1 / 0 |
| Strongest class (iii), hits/windows | 86/3, 137/3 | 46/2, 43/2 | 59/2, 51/2 |
| Margin over class (iii); over class (ii) | 7.58, 5.32; 2.73, 3.12 | 1.28, 1.00; 0.51, 0.35 | **3.34, 3.25**; 0.83, 0.73 |
| Null, indexed: median; 99th percentile | 9-10; 46-106 | 7; 26-32 | 7-8; 28-36 |

- **C3, every confident class (ii) detection of quota 40**: Bad Company - The Nine (Evol Intent VIP) (verdict `different`) on the queries of Bad Company - The Nine, at 8 of 9 speeds of seed 2035 (132-238 hits; the ladder 194-239 on the same queries, below its rule; version 1 71-116) and on two rips of The Nine at 14 queries of seed 2036 (142-228; the ladder 177-234; version 1 63-124). The same pair as in 0393; version 1 names it on 9 and 14 queries under its 262-track rule, and Mobb Deep vs Urban Takeover - Cool Rock Shook Ones on 6 more of seed 2036. Per query: `work/s98/confirm.txt`.
- **Misses.** Version 1 loses DJ Hidden - Skektics at four speeds and Pieter K - Liquifaction (Stakka Remix) at four on seed 2035 (2-window detections); quota 40 answers all but Skektics at -3% (314 hits in 2 windows). Version 1's weakest on seed 2036, Spider Monkey at -8%, holds 43 hits in 3 windows, below its rule.
- The top of class (iii) is Bad Company - Bullet Time (Maldini VIP) [CUT] on The Nine at +3% for both invariant profiles (46 and 43 under version 1, 59 and 51 under quota 40), as on seen seed 2031.

**Conclusion.** The confirmation holds: C1 and C2 on both seeds, with the margin over class (iii) at 3.34 and 3.25 against version 1's 1.28 and 1.00. **Outcome (R4):** quota 40 (`--invariant-variant query-dense+quota-40`) stays as an opt-in value, recommended for the invariant engine's next version; the default stays version 1 (decisions queue item 12 holds what adoption needs). Quota 60 failed R2.3 (48.67 postings per second against 47) and quota 30 was screened only; the option `quota-N` stays. Limits: two seeds; one VIP pair decides C3; the NAS rule (128) rests on five seen seeds of overlapping panels and no scans; the classes are bookkeeping.
