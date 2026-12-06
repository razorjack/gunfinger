# 0460: the band field looked up across its edges or not at all, registered and screened without a search

**Question** (brief 103, steps 1 and 3). On a turntable the band field `f̃1` changes for half the matching triplets at 0.80 and 1.25 (0430). If a query's lookup also reads the band the speed may have moved the anchor from, or every band, how many true hits survive from 0.70 to 1.40, at what cost in postings read, and which candidates go to the registered sweeps?
**Registered** (`docs/brief-103.md`, "The registration", committed in `5123664` before any candidate ran). Base: version 1 with `--invariant-speeds 0.80..1.30`, rule 50 hits in 3 windows (possible 45) for every profile, not derived again. Candidates, version 1 with one change to the buckets a query reads (no posting, index or store changes): C1 `neighbours-band` as it is (next interval class at a class's edge; next band within 9 bins of an edge); C2 `band-reach-L-U` (band below when the anchor lies fewer than `L` bins above its band's first bin, band above when the next band's first lies at most `U` bins above; `L = ceil(72 log2 fastest)`, `U = ceil(-72 log2 slowest)`: 28 and 24 for 0.80..1.30, 35 and 38 for 0.70..1.40); C3 `band-any` (all 8 bands read). Pass S: pooled over the turntable speeds beyond 8% within 0.80-1.30, at least 1.20 times the base's true hits per second; pooled over key lock, at least 0.98 times; at most two go on. Bars B1-B6 for the sweeps are in the brief (summary in 0461).
**Method.** Build `s103-b` (`971b29e`), FFmpeg 9.0.2. `gunfinger-eval --work work/s103/screen --jobs 16 event-survival --seed 2026 --files 24 --speeds wide --variants ...` (0430's draw: one 30 s lossless excerpt of each of **24 recordings**, 23 speeds, turntable and key lock), `invariant-stats --invariant-variant NAME` for the postings a lookup of the library's own fingerprints reads (265 records). Table: `work/s103/scripts/screen_table.py`. Machine shared with session 102.

| Turntable speed (bins moved) | base: hits/s (share) | C1 `neighbours-band` | C2 `band-reach-28-24` | C2 `band-reach-35-38` | C3 `band-any` |
|---|--:|--:|--:|--:|--:|
| 0.70 (-37.0) | 0.75 (0.05) | 1.42 (0.10) | 2.67 (0.19) | 3.62 (0.25) | 3.62 (0.25) |
| 0.75 (-29.9) | 1.51 (0.11) | 2.74 (0.19) | 3.80 (0.27) | 4.36 (0.31) | 4.36 (0.31) |
| 0.80 (-23.2) | 2.53 (0.18) | 3.87 (0.27) | 4.75 (0.33) | 4.75 (0.33) | 4.75 (0.33) |
| 0.84 | 4.08 (0.29) | 5.54 (0.38) | 6.34 (0.45) | 6.34 (0.45) | 6.34 (0.45) |
| 0.90 | 7.33 (0.52) | 9.42 (0.65) | 9.49 (0.67) | 9.49 (0.67) | 9.49 (0.67) |
| 0.92 | 6.12 (0.43) | 8.87 (0.61) | 7.47 (0.53) | 7.47 (0.53) | 7.47 (0.53) |
| 1.00 | 14.22 (1) | 14.54 (1) | 14.23 (1) | 14.23 (1) | 14.23 (1) |
| 1.08 | 10.42 (0.73) | 12.57 (0.86) | 12.26 (0.86) | 12.26 (0.86) | 12.26 (0.86) |
| 1.12 | 6.82 (0.48) | 9.39 (0.65) | 8.78 (0.62) | 8.78 (0.62) | 8.78 (0.62) |
| 1.20 | 6.02 (0.42) | 8.18 (0.56) | 9.73 (0.68) | 9.73 (0.68) | 9.73 (0.68) |
| 1.25 | 4.24 (0.30) | 6.59 (0.45) | 8.16 (0.57) | 8.16 (0.57) | 8.16 (0.57) |
| 1.30 (+27.3) | 2.90 (0.20) | 5.18 (0.36) | 7.10 (0.50) | 7.10 (0.50) | 7.10 (0.50) |
| 1.35 (+31.2) | 2.06 (0.15) | 3.94 (0.27) | 6.29 (0.44) | 6.79 (0.48) | 6.79 (0.48) |
| 1.40 (+35.0) | 1.71 (0.12) | 3.13 (0.22) | 5.88 (0.41) | 6.94 (0.49) | 6.94 (0.49) |
| S: turntable beyond 8%, 0.80-1.30, pooled | 5.26 | 1.41 times | **1.50 times** | 1.50 times | **1.50 times** |
| S: key lock, all 23 speeds, pooled | 5.82 | 1.10 times | 1.00 times | 1.00 times | 1.00 times |
| postings a lookup reads (265 records) | 44.4 | 92.2 | 78.4 | 90.7 | 244.0 |

- **The base rows equal 0430's version 1** at every speed (a check of the build). Every candidate passes S. C2 for 0.80..1.30 and C3 give the same true hits at every speed within 0.80-1.30, as designed: no matching triplet's band lies beyond the reach there. They go to the sweeps; C1 stops here (brief D5).
- **The band field is no longer the turntable's bound.** With it read across its edges the share at 0.80 rises from 0.18 to 0.33 and at 1.30 from 0.20 to 0.50; at 0.70 and 1.40 every band gives 0.25 and 0.49 (base 0.05 and 0.12). What remains is the partner box (0430: it forms 45-58% of the found triplets at the ends) and points found again. The fast side gains more (1.30: 2.4 times the base's hits; 0.80: 1.9 times), where the shift is larger (27.3 bins against 23.2).
- **The interval classes matter near native speed.** C1 reads the next interval class too and leads at 0.92-1.08 (0.92: 8.87 against 7.47; key lock 1.10 times); past 1.12 and below 0.88 the band's reach leads. The two changes are separable; combining them was not registered.
- **Cost.** C2 reads 1.77 times the base's postings per lookup (`band-reach-35-38` 2.04), C3 5.5 times, not 8: a query's own band holds more postings than the average band.
- **The wider range runs** (brief D5): `band-reach-35-38` and C3 keep 0.31 and 0.48 of the native hits at 0.75 and 1.35 (`band-reach-28-24` 0.27 and 0.44), over the registered 0.18, so 0.75..1.35 is swept at 262 tracks with `band-reach-32-30` (0461).

**Conclusion.** Reading the neighbouring band as far as the speed range moves an anchor recovers every true hit the band field cost within 0.80-1.30 (1.50 times the base's beyond 8%), at 1.77 times the postings per lookup; leaving the band out gives the same hits at 5.5 times. Under key lock both add 0.3% (83,520 to 83,776 hits pooled). Limits: 24 recordings, one excerpt each, lossless; hits at the true alignment, not lines found; a lookup's cost measured on the library's own fingerprints.
