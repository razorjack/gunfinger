# 1091. Borderline answers change when the first-pass filter changes

[1090](1090-threshold-stability.md), `d686f341`, [command and analysis](../research/2026-12-25-threshold-stability.md),
[checks](../session-185-checklist.md). Both samples met the registered
minimum. Of 117 UnmixDB development targets, 69 qualified at 20 s
(default) and 58 at 17 s (shifted), 81 distinct. Each supplied one
query per qualifying duration. At 20 s the two rules gave the same
answers throughout. At 17 s default never passed. Gains and losses
below count recordings against base for the selecting rule.

| Change | 20 s gained / lost of 69 | 17 s gained / lost of 58 |
|---|---:|---:|
| Add 12 files (primary) | 1 / 0 | 1 / 0 |
| Remove 12 | 0 / 2 | 1 / 0 |
| Add 78 copies | 1 / 2 | 3 / 1 |
| Set aside 0.5% | 1 / 1 | 0 / 1 |
| Set aside 2% | 1 / 3 | 1 / 1 |
| Delay 5 ms | 11 / 9 | 9 / 14 |
| MP3 round trip | 7 / 21 | 3 / 20 |
| Redraw noise | 14 / 10 | 7 / 14 |

After adding files the shifted minus default flip difference was
0 percentage points at 20 s (all pairs agreed), +1.72 [0, 5.17] at
17 s (paired 95% bootstrap). Keeping the excluded hashes fixed removed
every recording change under all three composition changes. The two
cuts moved 10,284 and 14,152 postings. No wrong names on the 356
distinct queries in any of 12 conditions with targets present or omitted.

Neither random sample changed on adding files. Delay changed 1 of
117 controls at 20 s and 2 of 117 at 17 s. The selected samples
were more sensitive. Different window opportunities preclude ranking
the rules. This public stress test cannot estimate rare errors or
establish stability at collection scale. Keep D1 open.
