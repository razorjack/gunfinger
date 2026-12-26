# 1281. More clean answers and new wrong files

[1280](1280-compatible-speeds.md) at `094273e6`, [commands and checks](../session-206-checklist.md).
The unchanged release replay matched all 11,520 reports and traces.
Count the two placements separately on 288 partial cues from 24 reused
synthetic families, 576 answers per row with A indexed. Parentheses
count families. No confident file dropped. A clean answer names A alone.

| Rule | Phase | A before → after | Gained A | Clean before → after | Clean gains | Clean losses | Blanks |
|---|---:|---|---|---|---|---|---|
| Shifted | 0 | 452 → 511 | 59 (23) | 425 → 469 | 45 (19) | 1 (1) | 112 → 61 |
| Shifted | 64 | 455 → 518 | 63 (21) | 422 → 477 | 63 (21) | 8 (3) | 121 → 57 |
| Default | 0 | 251 → 257 | 6 (6) | 229 → 235 | 6 (6) | 0 | 324 → 317 |
| Default | 64 | 257 → 264 | 7 (6) | 237 → 237 | 7 (6) | 7 (3) | 319 → 311 |

Both primary recovery tests passed. At zero shifted gained 44 clean
answers net, with [22 clean recoveries among 28 misses](1283-compatible-chains.md).
But [seven queries gained a wrong name](1282-compatible-errors.md)
even with A omitted. The zero-harm requirement failed. Reject the rule.

Early and late clean counts, in the same row order, were 218 → 237
and 207 → 232, 215 → 243 and 207 → 234, 116 → 119 and 113 → 116,
120 → 121 and 117 → 116. At zero shifted gained 20 clean and lost
one early, gained 25 late. At +64 it gained 32 and 31 and lost four
each. At zero all 59 source gains had the unique part first. At +64
all 63 had it last. Both are offset from A by half a hop (1263).

See [timing](1284-compatible-timing.md), [controls](1285-compatible-controls.md)
and [cost](1286-compatible-work.md). No inference to music or adoption.
