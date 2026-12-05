# 0299: the invariant engine's event points and hashes without a search; the atoms' Q decided

**Question** (brief 89, registered in `7b1f079`; ADR 0026). Before any search: how many of version 0's event points and triplet hashes survive a change of speed, which of the two Q candidates keeps more, and what breaks the hashes that are lost?
**Method.** `gunfinger-eval --work work/s89/w event-survival --seed 2026 --files 24` (build `work/bin/s89-b`, commit `dc75176`, FFmpeg 9.0.2; 42 s). One 30 s excerpt of each of 24 recordings (one file per cluster), cut at no chosen place on the step grid, rendered lossless from the file's indexed timeline at 15 turntable speeds (the sweep's nine and six that shift the spectrum by exactly ±0.5, ±3.5, ±7.5 bins) and at the sweep's nine tempos under key lock (`atempo`), then analysed as a query. A: Q 103.4, tile ±9 steps. B: Q 51.4, tile ±11. "Points": reference event points found again within ±1 bin and ±2 query steps of where the speed puts them. "Hashes": query hashes (after the quota, 20.0 per second) that meet a reference posting through the near-exact lookup with the anchor within ±2 steps and ±1.5 bins of its true place; in brackets the least and most of one recording; "hits/s" the same per second of query. 2 s at either end left out. Every number rests on 24 recordings. Data: `data/0299-event-survival.json`.

| turntable speed | bins shifted | points A % | hashes A % | hits/s A | points B % | hashes B % | hits/s B |
|--:|--:|--:|--:|--:|--:|--:|--:|
| -8.00% | -8.66 | 82.7 | 19.5 (5-33) | 3.90 | 88.4 | 29.0 (13-41) | 5.80 |
| -6.97% | -7.50 | 80.9 | 18.5 (3-33) | 3.70 | 88.0 | 28.4 (17-39) | 5.67 |
| -5.00% | -5.33 | 82.4 | 23.5 (8-37) | 4.69 | 88.0 | 33.9 (19-46) | 6.79 |
| -3.31% | -3.50 | 80.9 | 22.9 (5-37) | 4.58 | 87.7 | 34.6 (17-48) | 6.92 |
| -3.00% | -3.16 | 87.3 | 37.2 (18-49) | 7.45 | 88.5 | 45.0 (26-65) | 9.00 |
| -1.00% | -1.04 | 91.7 | 57.6 (40-72) | 11.52 | 87.9 | 59.5 (32-76) | 11.91 |
| -0.48% | -0.50 | 81.3 | 26.3 (6-40) | 5.25 | 88.5 | 41.1 (21-57) | 8.23 |
| 0 | 0 | 94.9 | 68.2 (40-89) | 13.63 | 91.1 | 65.8 (29-88) | 13.15 |
| +0.48% | +0.50 | 80.9 | 26.3 (6-42) | 5.25 | 88.0 | 41.5 (23-57) | 8.31 |
| +1.00% | +1.03 | 92.2 | 60.2 (30-77) | 12.05 | 88.2 | 60.5 (31-80) | 12.11 |
| +3.00% | +3.07 | 90.5 | 49.3 (28-65) | 9.86 | 87.5 | 51.9 (27-72) | 10.39 |
| +3.43% | +3.50 | 80.0 | 22.8 (8-37) | 4.56 | 86.8 | 35.2 (20-52) | 7.04 |
| +5.00% | +5.07 | 89.4 | 46.8 (23-62) | 9.36 | 86.9 | 48.0 (27-70) | 9.61 |
| +7.49% | +7.50 | 79.0 | 19.6 (7-35) | 3.91 | 85.2 | 30.2 (13-45) | 6.04 |
| +8.00% | +7.99 | 89.2 | 47.6 (29-68) | 9.53 | 84.5 | 44.7 (26-67) | 8.94 |

- **Q decided: B.** Hashes meeting, averaged over the 15 turntable speeds: A 36.41%, B 43.29%. By the registered rule version 0 takes Q 51.4 with a tile of ±11 steps; A leaves the tree. Key lock, which does not decide: A 42.07%, B 43.32%.
- **Where they differ.** At the seven speeds within 0.2 bins of a whole bin (-3, -1, 0, +1, +3, +5, +8%) the two are level (52.4% and 53.6%). At the other eight (-8% and -5%, which shift by 8.66 and 5.33 bins, and the six half-bin speeds) A keeps 22.4% and B 34.2%. B's atoms are half as long and twice as wide in frequency (3 dB width 2.9 bins against 1.44), so a peak that falls between two bins moves less. The sweep's fast speeds all sit near whole bins: the sweep reads better than the worst case, which is the half-bin speeds, as Six & Leman's figure 3 shows.
- **The failure line** (event points under 50%, or 15 points under the unchanged speed's): B is clear (84.5-91.1%, at most 6.6 points down). A crosses it by 0.9 points at +7.49% (79.0 against 94.9), which no longer matters.
- **Key lock, hashes % at -8, -5, -3, -1, 0, +1, +3, +5, +8%.** A: 26.9, 32.6, 37.8, 49.8, 65.5, 52.9, 44.7, 37.8, 30.6. B: 27.2, 34.2, 38.9, 51.8, 64.3, 54.2, 45.6, 40.3, 33.5; points B 75.4-90.8%. No worse than a turntable at a half-bin speed. `atempo` delays its output by 0.7-2.1 steps, estimated per render and taken out; turntable renders are within 0.14 steps.

**What breaks a hash (B; turntable speeds pooled, key lock in brackets).** Of the reference's triplets, all three points are found again for 82.2% (74.1%), still an anchor before its partners 81.3% (73.2%); the query's partner choice forms 67.3% (59.4%), its quota keeps 60.2% (53.1%), and 42.1% (42.2%) are kept and hash alike. Of the triplets whose three points were found in order, 68.0% (77.0%) hash alike, and a field differs in, each counted apart:

| field | magnitude order | band of `f1` | lower interval | frequency order | upper interval | ratio beyond ±2 | later gap longer |
|---|--:|--:|--:|--:|--:|--:|--:|
| turntable % | 10.6 | 8.1 | 8.1 | 7.7 | 5.1 | 0.7 | 0.7 |
| key lock % | 13.4 | 0.3 | 6.1 | 5.1 | 2.8 | 1.0 | 0.8 |

- **The ratio** (levels moved, -3 to +3, turntable): 0.3, 1.5, 15.0, 66.6, 15.1, 1.1, 0.3%. A window of ±2 loses 0.7% and ±1 would lose 3.3%; the window is not what costs. Found points lie 0 steps from their place in 72.0% and ±1 in 27.4%; 0 bins in 71.7% and ±1 in 28.2% (key lock: 85.6% and 14.5%).
- **Octaves** (B, turntable; from 110, 220, 440, 880, 1,760 Hz). Event points: 12.2, 18.4, 21.8, 23.4, 24.1%; found again: 90.9, 94.4, 93.0, 90.3, 73.4%. Triplets after the quota: 21.2, 21.9, 14.4, 24.3, 18.3%. Hashes meeting, within the octave: 53.7, 53.2, 48.7, 37.0, 23.2%; share of all that meet: 26.4, 27.0, 16.2, 20.6, 9.8%. The two lowest octaves hold 43% of the triplets and 53% of the meeting hashes from 31% of the event points: more than their share, not most. The top octave is the weak one, where the step is half an atom.

**Conclusion.** The front end holds: 85-91% of event points and 28-66% of hashes survive any turntable speed within ±8% (5.7 to 13.2 true hits per second; the weakest recording at the worst speed keeps 13%, about 2.5 per second), against 39% of pair hashes for transformed peaks in experiment 0001. Version 0 is B. Even at the unchanged speed a third of the hashes is lost to the grid's phase, and half-bin shifts take another third. The table orders the variants: the three magnitude bits cost most under either playback, then frequency read to the bin (band, intervals and order together), then partner choice and quota (21 points of the reference's triplets, after the points are found); the ratio's width and window are not a problem. Limits: one seed, 24 recordings, one excerpt each, lossless audio, tolerances as stated.
