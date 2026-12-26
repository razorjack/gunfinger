# 1201. Shorter copies on the same 24 s queries

[1200](1200-shared-length.md) at `1560b79d`,
[commands](../session-197-checklist.md) and
[paired analysis](../research/2026-12-26-shared-length.md).
One run, 24 synthetic families, 288 partial queries, 13,824 reports
including repeated controls. All checks passed. Both 1150 scores and
the 18 s file outcomes and evidence reproduced.

**Primary.** Shortening both copies from 18 to 12 s reduced shifted
queries naming an unplayed relative by 195 of 288 with A indexed.
Both rules always found A. Every affected answer also named A.
No substitution or blank with A. Omitting A left the same affected
queries. The clean count below then becomes the number of blanks.

| Copied | Rule | Clean | Affected | Wrong pairs present / omitted | Affected families |
|---:|---|---:|---:|---:|---:|
| 18 s | Default | 96 | 192 | 384 / 384 | 24 |
| 18 s | Shifted | 0 | 288 | 576 / 576 | 24 |
| 15 s | Default | 168 | 120 | 239 / 239 | 24 |
| 15 s | Shifted | 48 | 240 | 478 / 479 | 24 |
| 12 s | Default | 242 | 46 | 85 / 85 | 23 |
| 12 s | Shifted | 195 | 93 | 160 / 161 | 23 |
| 9 s | Default | 288 | 0 | 0 / 0 | 0 |
| 9 s | Shifted | 288 | 0 | 0 / 0 | 0 |

Against 18 s no shorter condition added a wrong file. Of 416 pairs
lost under shifted at 12 s with A, 335 still had 240 hits or more
on a grid with too few windows. The remaining errors all had the
unique samples first. Shifted added 75 wrong pairs over default on
47 newly affected queries. All predictions held, including at 9 s.
One shifted pair appeared at 12 s but not 15 s on each index.

These are reused, nested cues with digital copies at fixed offsets.
Neither an exact minimum nor a field rate follows. Keep D1 and D7,
the product, reserve, validation and publication decisions unchanged.
