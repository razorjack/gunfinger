# 1284. Source disagreements fall through recovery

[1280](1280-compatible-speeds.md), [commands](../session-206-checklist.md).
Pair early and late placements for each of 288 partial cues with A
indexed in 24 reused families. Count disagreements on the same test.
Of pairs that disagreed before, count how many now pass at both ends
or fail at both ends. New splits previously agreed. None reversed.
The last column compares the entire confident set, including copies.

| Test | Rule | Phase | Disagreements | Both pass | Both fail | New splits | Set differs |
|---|---|---:|---|---:|---:|---:|---|
| A | Shifted | 0 | 40 → 15 | 27 | 0 | 2 | 44 → 26 |
| A | Shifted | 64 | 55 → 20 | 37 | 0 | 2 | 63 → 29 |
| A | Default | 0 | 13 → 9 | 5 | 0 | 1 | 17 → 15 |
| A | Default | 64 | 15 → 12 | 5 | 0 | 2 | 16 → 13 |
| A alone | Shifted | 0 | 37 → 19 | 21 | 1 | 4 | 44 → 26 |
| A alone | Shifted | 64 | 62 → 27 | 37 | 2 | 4 | 63 → 29 |
| A alone | Default | 0 | 13 → 11 | 4 | 0 | 2 | 17 → 15 |
| A alone | Default | 64 | 15 → 11 | 5 | 2 | 3 | 16 → 13 |

The [chain recoveries](1283-compatible-chains.md) account for every
resolved shifted A disagreement. In addition, 15 and 12 pairs with
two misses gained A twice. For clean outcomes, ten and 12 pairs gained
two successes. At +64 two clean pairs lost both successes under each
rule. Extra copies can make clean answers agree by spoiling both.

For shifted at zero and +64, source gains at the first onset were
53 and 56, at the other six and seven. Across cuts, fades and blends
they were 24/23/12 and 22/26/15. Wrong additions were 2/2/3 and
4/1/4, all with the unique part first. At +64 these additions came
on the opposite side from all source gains. Neither the placement
nor these cuts supply independent evidence.
