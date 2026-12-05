# 0340: the invariant engine's hash variants screened without a search, under speed and damage

**Question** (brief 93, step 3; R0, R1 and R3 registered in `8ac97fa` and `9b56620` before each run). Which of the registered variants of the hash's design raise the true hits per second of query over version 0, where, at what cost in postings stored and read, and which pass the bar for the protocol?
**Method.** Build `work/bin/s93-a` (commit `d6db928`), FFmpeg 9.0.2. `gunfinger-eval --work work/s93/screen event-survival --seed 2026 --files 24 --variants v0,...`: version 0 and every variant analyse the same renders, 30 s lossless excerpts of **24 recordings** (one file per cluster; the draw of 0299), at the sweep's 9 turntable speeds, 6 half-bin speeds, 9 key-locked tempos, and high-pass 1 kHz, broadcast processing and an equal-level blend with the next excerpt drawn, each at 0.95 and 1.03 as `robust` makes them. `magnitude-only-12` (R3) and the combination ran in two more runs (`screen2`, `screen3`) whose version 0 rows are identical to the first's. Hits/s: query hashes meeting their reference at the true alignment, per second of query, pooled within each group. Lookup: `invariant-stats --invariant-variant NAME` on the library, the postings a lookup of the library's own fingerprints reads when they are formed and kept as a query's. Postings per second of reference are 19.89 for every variant (19.58 `quota-octave`, 19.92 `partners-3`). Table: `work/s93/screen_table.py`; data `data/0340-invariant-screening.json`.

| Variant | whole-bin | half-bin | key lock | high-pass | broadcast | blend 0 dB | query hashes/s | lookup reads | target gain | R1 |
|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|---|
| version 0 (hits/s) | 9.74 | 7.03 | 8.67 | 1.64 | 1.72 | 1.81 | 20.0 | 55.9 | | |
| `magnitude-none` | +7.1% | +10.0% | +11.1% | +29.2% | +47.1% | +19.2% | 20.0 | 128.8 | +20.6% (all) | pass |
| `magnitude-only-12` (`m1 > m2`) | +6.0% | +8.4% | +9.6% | +24.5% | +39.5% | +16.4% | 20.0 | 110.9 | +17.4% (all) | pass |
| `quota-octave` | -16.6% | -15.3% | -15.2% | -27.6% | -21.2% | -21.3% | 19.8 | 52.2 | -24.4% | fail (1, 2) |
| `rank-octave` | -39.5% | -37.8% | -24.0% | +12.4% | -38.8% | -41.3% | 20.0 | 66.1 | -13.2% | fail (1, 2) |
| `neighbours-intervals` | +6.3% | +22.4% | +6.5% | +10.5% | +11.5% | +14.0% | 20.0 | 85.5 | +22.4% (half-bin) | pass |
| `neighbours-band` | +15.1% | +32.8% | +6.8% | +21.3% | +23.0% | +23.6% | 20.0 | 108.9 | +23.9% (half, whole) | pass |
| `partners-3` | -0.1% | -0.9% | -5.1% | -20.7% | +3.4% | -0.6% | 20.0 | 44.4 | -6.0% (damage) | fail (1) |
| `query-dense` | +11.4% | +12.1% | +11.7% | +9.8% | +19.6% | +31.3% | 50.3 | 44.4 | +16.0% (all) | pass |
| combination: `magnitude-none+neighbours-band+query-dense` | +37.9% | +64.2% | +32.8% | +72.8% | +115.0% | +95.6% | 50.3 | 218.8 | +69.7% (all) | fail (4) |

- **The magnitude bits.** Of version 0's undamaged twins (234,508), `m3 > m2` differs in 8.32%, `m3 > m1` in 2.67%, `m1 > m2` in 2.09%. Dropping all three gains most under damage (broadcast +47%): a compressor or filter reorders levels. The hash then uses 16,147 buckets instead of 81,393 and a lookup reads 2.3 times the postings; keeping `m1 > m2` alone gains 17% at 2.0 times.
- **The low octaves: not this way.** A quota per octave gives each octave 4 of the 20 slots, so the top octave, whose hashes meet least (0299: 23%), takes slots from the low ones, and even high-pass loses 28%. Ranking against the octave's mean level helps high-pass (+12%) and breaks the clean groups (-24% to -40%): a level relative to a local mean is less steady than the level itself.
- **Finer frequency.** Reading the next interval class at a class's edge lifts the half-bin speeds by 22%, from 0.72 to 0.83 of the whole-bin rate, for 1.5 times the postings read; adding the next band near a band's edge lifts the whole-bin speeds too (+15%), where speed moves the anchor by several bins.
- **Density.** Three partners under the same quota change the choice, not the count, and lose under high-pass. A query without its quota hashes 2.5 times as many triplets; the extra ones are quieter, find fuller buckets less often (44 postings a lookup), and add 11-31% true hits.
- **The combination** adds up: 1.33 to 2.15 times version 0's true hits per second, at a cost the bar was set to show: 3.9 times the postings a lookup reads and 2.5 times the lookups, about 10 times the postings read per second of query. It fails R1 (4) and goes to the protocol as registered.

**Conclusion.** Four variants pass (`magnitude-none`, `magnitude-only-12`, both neighbour lookups, `query-dense`), three fail (`quota-octave`, `rank-octave`, `partners-3`). Every pass buys hits with specificity or reading: the screening cannot say whether the chance hits rise faster, which the protocol's calibration does. Limits: 24 recordings, one excerpt each, lossless renders; true hits counted at the true alignment, not as a search's lines.
