# 0430: how far the invariant engine's hashes reach beyond 8% of speed, without a search

**Question** (brief 100, step 1). How many true hits per second survive at speeds from 0.70 to 1.40, as a share of those at native speed, on a turntable and under key lock, for version 1 and the reference quota of 40, and what in the fingerprint bounds the reach?
**Method.** Build `s100-a` (the working tree after `fafd9ed`; `survival.rs` gained only the speed list, D2), FFmpeg 9.0.2. `gunfinger-eval --work work/s100/reach --jobs 12 event-survival --seed 2026 --files 24 --speeds wide --variants query-dense,query-dense+quota-40`: one 30 s excerpt of each of **24 recordings**, lossless, at 23 speeds on a turntable (resampled) and under key lock (`atempo`), counted as 0299 counts (a query hash meets its reference within ±2 steps and ±1.5 bins of where the speed puts it; 2 s margins). "Share": true hits per second over the native speed's (version 1: 14.22 turntable, 12.94 key lock; quota 40: 26.00, 23.33). Mechanisms for version 1: "band" the twins (triplets whose three points were found in order) whose `f̃1` differs; "formed" the twins the query's partner choice forms, of the triplets with all three points found; "out" the reference points the shift moves out of 110-3,520 Hz; key lock's "points" are reference points found again. Data: `data/0430-reach-wide.json`.

| speed | turntable v1: hits/s (share) | q40 share | key lock v1: hits/s (share) | q40 share | turntable: band % | formed % | out % | key lock: points % | formed % |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 0.70 | 0.75 (0.05) | 0.06 | 1.75 (0.14) | 0.15 | 81 | 45 | 6 | 66 | 38 |
| 0.75 | 1.51 (0.11) | 0.12 | 2.22 (0.17) | 0.18 | 66 | 49 | 5 | 69 | 43 |
| 0.80 | 2.53 (0.18) | 0.19 | 2.78 (0.21) | 0.24 | 49 | 54 | 4 | 71 | 49 |
| 0.84 | 4.08 (0.29) | 0.30 | 3.53 (0.27) | 0.30 | 37 | 61 | 4 | 73 | 54 |
| 0.88 | 4.89 (0.34) | 0.36 | 4.73 (0.37) | 0.39 | 27 | 68 | 3 | 75 | 64 |
| 0.90 | 7.33 (0.52) | 0.53 | 5.01 (0.39) | 0.43 | 22 | 74 | 2 | 76 | 66 |
| 0.92 | 6.12 (0.43) | 0.45 | 5.71 (0.44) | 0.48 | 18 | 74 | 2 | 77 | 69 |
| 1.00 | 14.22 (1) | 1 | 12.94 (1) | 1 | 0 | 88 | 0 | 90 | 86 |
| 1.08 | 10.42 (0.73) | 0.69 | 7.46 (0.58) | 0.59 | 15 | 78 | 5 | 76 | 73 |
| 1.10 | 8.53 (0.60) | 0.58 | 6.80 (0.53) | 0.53 | 19 | 75 | 5 | 73 | 71 |
| 1.12 | 6.82 (0.48) | 0.46 | 5.95 (0.46) | 0.46 | 23 | 71 | 6 | 71 | 67 |
| 1.16 | 5.31 (0.37) | 0.36 | 5.23 (0.40) | 0.40 | 29 | 67 | 7 | 67 | 65 |
| 1.20 | 6.02 (0.42) | 0.39 | 4.43 (0.34) | 0.33 | 38 | 65 | 8 | 63 | 61 |
| 1.25 | 4.24 (0.30) | 0.27 | 4.00 (0.31) | 0.29 | 49 | 62 | 10 | 60 | 61 |
| 1.30 | 2.90 (0.20) | 0.18 | 3.42 (0.26) | 0.25 | 59 | 58 | 11 | 56 | 56 |
| 1.35 | 2.06 (0.15) | 0.13 | 2.74 (0.21) | 0.20 | 69 | 52 | 12 | 53 | 51 |
| 1.40 | 1.71 (0.12) | 0.10 | 2.33 (0.18) | 0.17 | 76 | 46 | 13 | 49 | 45 |

- **The reach.** A share of 0.27 or more holds from 0.84 to 1.25 for both playbacks and both profiles; 0.18-0.26 at 0.80 and 1.30; at most 0.15 at 0.70 (turntable 0.05). The share does not drop at 8%: 1.08 keeps 0.73 and 1.10 0.60 on a turntable. The share of quota 40 follows version 1's within 0.06 at every speed (largest 0.054, at 0.98 under key lock), at about 1.8 times the hits. The share dips at half-bin shifts (0.90, 10.9 bins: 0.52; 0.92, 8.7 bins: 0.43), as in 0299.
- **Turntable: the band of `f1` sets the reach.** A shift of `72 log2 s` bins against bands of 45 bins changes `f̃1` for 18% of twins at 0.92, 49% at 0.80 and 1.25, 76-81% at 1.40 and 0.70; no other field differs for more than 13% at any speed (magnitude order 9-13% throughout, the intervals and the frequency order 1-13%, highest at half-bin shifts). Second, the partner box: the query's choice of the two loudest points in 128 steps forms 88% of the found triplets at 1.00, 74% at 0.92, 54% at 0.80, 58% at 1.30, because the box spans `128 s` reference steps. The transform's band edges move 0-13% of the points out (most at fast speeds, above 3,520 Hz), and event points are found again at 73-91% everywhere. Slow speeds lose more per second of query because a second of query holds `s` seconds of the reference (per second of reference, 0.80 keeps 3.2 hits and 1.20 5.0).
- **Key lock: event points and the box.** `f̃1` does not move (under 1% of twins differ); points found again fall from 90% to 71% at 0.80 and 56% at 1.30 (`atempo`'s smearing and a tile fixed in steps), the box forms 49-56% of found triplets there, and magnitude order differs for 23-27% of twins (11% at 1.00).
- **The near-exact lookup is not a bound.** The ratio leaves the ±2 window for 0.2-1.1% of twins on a turntable and 0.6-3.9% under key lock; the `/4` intervals differ for 1-13%.

**Conclusion.** The hashes reach about 0.80 to 1.30 with 0.18 or more of their native hits (0.84-1.25 with 0.27 or more), for both playbacks, both profiles; for a 30 s query whose right answer holds a median of 352 hits at speed 1 (version 0 under key lock, 0306), that is about 63-92 aligned hits at the range's ends against a rule of 50. The turntable's reach is set by the band field `f̃1` and then the partner box; key lock's by event points found again and the box. Limits: one seed, 24 recordings, lossless renders, one key-lock algorithm; shares are of hits at the true alignment, not of lines found.
