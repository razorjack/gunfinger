# 1315. Assignment changes selected chains on 207 blends

[1310](1310-anchor-windows.md), [checks](../session-209-checklist.md).
All 1080 and 1173 baseline detections and fitted evidence matched
1300. On 5,616 blends from 117 targets, 1,260 (104 targets) had a
misassigned anchor. Of 348,401,711 emitting anchors 56,673 moved
(0.0163%). Turntable moved 29,427/173,583,778 and key lock
27,246/174,817,933. Together the unit rungs moved 1,952/8,575,740.
Both catalogues moved 112,332 of 690,352,303 pairs. Counts as in
[1312](1312-anchor-cues.md). The two commands share discovery.

| Source | Posted anchors | Posted pairs | Entries |
|---|---:|---:|---:|
| In | 43095/219459404 | 64867/303431940 | 245278/958737069 |
| Out | 40188/195483435 | 58399/260950219 | 187016/734742771 |

| Changed stage | With source (targets) | Without (targets) |
|---|---:|---:|
| Any moved posting | 1158 (98) | 1135 (97) |
| Raw lines | 406 (61) | 156 (34) |
| Distinct lines | 332 (58) | 153 (34) |
| Links and proposed chains | 219 (34) | 0 |
| Selected chains | 207 (29) | 0 |
| Refined candidates¹ | 127 (25) | 0 |
| Counts or list length after suppression | 47 (19) | 0 |
| Query or reference times or list length | 141 (25) | 0 |

¹ Compare ordered spans in query time, speed and counts, including
weak candidates. Full survivor records also include track coordinates,
pivots and raw fit entries. Those records changed on 201 queries
across 29 targets.

With the source, 12,358 → 12,377 proposals, 6,317 → 6,331 first
suppressions, 6,041 → 6,046 selected chains, 5,070 → 5,074 eligible
fits. Each assignment had one empty fit. Second suppression dropped
nothing. Five query-file pairs gained a first chain. One had nine hits
and four reached refinement. Even the strongest new result (262 and 264 hits) had only
two windows per grid. [Credit and timing](1316-anchor-intervals.md)
and [heavy blends](1317-anchor-copies.md) test the answer prediction.
