# 1011. The shifted decision reproduces 94 of 96 rescues

[1010](1010-public-rescues.md), frozen at `633818e8` before computing
the intersection. Retrospective on 0850, 702 generated plays of 117
recordings at −3%. Run `python3 -IB "$root/scripts/analysis/public_rescues.py" Q R > rescues.json`
after the public recipe. [Method and checks](../research/2026-12-21-public-rescues.md).

Each rule needs at least 240 hits in at least three windows. L is the default.
L+S adds the second search. L2r adds the shifted decision on the
first search's retained evidence. Both contain every L success.
The four right columns partition misses. Each condition has 117 targets.

| Play | L | L+S | L2r | Misses | Both | Second only | Shifted only | Neither |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 15 s cut | 53 | 90 | 91 | 64 | 37 | 0 | 1 | 26 |
| 15 s fade | 20 | 36 | 37 | 97 | 14 | 2 | 3 | 78 |
| 20 s cut | 103 | 107 | 108 | 14 | 4 | 0 | 1 | 9 |
| 20 s fade | 67 | 103 | 104 | 50 | 36 | 0 | 1 | 13 |
| 25 s cut | 114 | 114 | 114 | 3 | 0 | 0 | 0 | 3 |
| 25 s fade | 106 | 109 | 109 | 11 | 3 | 0 | 0 | 8 |
| Plays | 463 | 559 | 563 | 239 | 94 | 2 | 6 | 137 |
| Distinct targets | 114 | 114 | 114 | 97 | 63 | 2 | 4 | 78 |

Targets can occur in several columns. The 96 rescues span 63 targets.
94/96 = **97.9%** [94.7%, 100%] resampling the 97 targets with misses
(10,000 draws, none empty). All rescues survive on 61/63 targets.
Six disagreements turn on a third window and two on the 240-hit threshold.
Event IoU ≥ 0.30 changes no play. No rule names another file on
the present arm or any file on the omitted-fold arm.

This is the public counterpart of private D4 (0794, 469/476).
In 0851(c), 165 of 239 misses pass at some continuous grid start
using only hits inside the labelled play. Neither comparison measures
performance in real mixes or rules out false matches elsewhere.
