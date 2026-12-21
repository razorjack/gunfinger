# 1031. In-label hits suffice for 94 rescues, strict regrouping for 48

[1030](1030-fixed-hit-replay.md), frozen at `1cd2acac` before scoring.
[Commands, checks, interpretation and proposed wording](../research/2026-12-21-fixed-hit-replay.md).
Retrospective replay of 1021 on 117 UnmixDB targets, six generated
queries each at speed 0.97. Both overlap scores agree throughout.

L found 463 of 702, L+S 559 and L2r 563. The 239 misses split as in
1011 into 94 shared, two second-search only, six recount only and 137
neither. Keep the 96 second-search rescues as denominator. Each has one
measured first-search target fit. Require the same fit at every stage.

| Play | Rescues | A full | B in label | C no ID loss |
|---|---:|---:|---:|---:|
| 15 s cut | 37 | 37 | 37 | 18 |
| 15 s fade | 16 | 14 | 14 | 6 |
| 20 s cut | 4 | 4 | 4 | 2 |
| 20 s fade | 36 | 36 | 36 | 20 |
| 25 s cut | 0 | 0 | 0 | 0 |
| 25 s fade | 3 | 3 | 3 | 2 |
| Plays | 96 | 94 | 94 | 48 |
| Distinct targets | 63 | 63 | 63 | 38 |

At +5 s each column agrees from count through credited event. A and B
each cover 97.9% [94.7%, 100%], C 50.0% [39.6%, 60.2%] over all 117
targets. No empty draws. The primary B majority holds. C is unresolved.
A selects exactly the frozen in-label IDs on 33 rescues. The
46 B successes outside C lose at least one frozen ID on regrouping.

Separately, 165 misses pass at some placement with both full and
in-label evidence, 74 with neither. All four early 15 s L successes
need a window outside the label. All 1,390 native replays agree.
No false events or omitted-fold names. No inference about audibility,
independent music, related versions or defaults.
