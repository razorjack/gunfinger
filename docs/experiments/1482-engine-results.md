# 1482. What the saved aggregate supports

[Plan](1480-engine-check.md), [repair](1481-engine-curves.md) and
[commands](../session-227-checklist.md#offline-comparison). The repeat
passed. For the four **joint** rows these are queries with each error,
then correct answers by length, always pair / triplet. Calculated
from 0803, conditional on its rounding and labels.

| Ceilings per h | Related | Other | 30 s | 60 s |
|---|---|---|---|---|
| 0.5 / 0.05 | 51 / 46 | 0 / 0 | 1,378 / 980 | 383 / 293 |
| 1 / 0.1 | 80 / 79 | 1 / 1 | 1,518 / 1,145 | 398 / 349 |
| 2 / 0.2 | 164 / 176 | 2 / 11 | 1,645 / 1,523 | 423 / 448 |
| 4 / 0.5 | 344 / 212 | 25 / 48 | 1,825 / 1,615 | 462 / 461 |

The 9,777 test queries include 5,932 omissions and 495 omissions
with a relative indexed. Rate denominators include all three arms.
All joint comparisons pass. With only the other ceiling, 2 / 6 at
0.05 fail the gap test. At 0.2, 34 / 24 fail the gap and pairs
exceed 0.30 per hour. At 0.1 and 0.5 both tests pass.

At B4 joint, H = 70 failed on development and 75 passed. The
aggregate leaves 71–74 open. Triplet level 16 failed and 17 passed
(k = −55). On 2,200 present 30 s queries from 307 recordings,
116 − 326 gives −9.5 points. At 60 s, 7 − 8 on 482 from 60 gives
−0.2. The saved intervals support a pair lead and a small difference
respectively. Both CSVs matched. The tie remains 67/1835 with
thresholds and within-group proportions fixed.

The primary single-count comparison remains inconclusive. The transfer
totals agree with the by-effect sums. These are arithmetic checks.
See [limits](../publication/paper/check.md#17-checking-the-engine-comparison).
No new labels, bootstrap draws, retrieval or evidence about current accuracy.
