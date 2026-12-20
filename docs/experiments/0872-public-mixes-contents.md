# 0872: what two real public mixes contain, as the engines detect it

**Question.** Registered in 0870 (step 4): in B1 and T10, how long are the plays as detected, how far is their speed changed, how much do successive plays overlap, and how much of each mix has no confident play? These are the figures that separate real mixes from the generated ones the project has measured on.

**Material and method.** The plays of 0871 at the public index (31 of 33 positions found by every system). Registered reading: `public_mixes.py score`'s `contents` for L, the primary system, with R and P2 beside it. All figures are of detected spans. A play's audible start and end can lie on either side of its detected ones, and a merge can bridge up to 20 s without a detection, so lengths and overlaps describe the detections, not the mixing. Where both candidate files of one position are named (B1 #15; T10 #2, #13, #15), the registered reading counts two spans: 36 spans in all. A second, unregistered reading keeps only the stronger file's span where two files of one position overlap: 32 spans for 31 positions, since T10 #6 is detected twice (`work/s145/scripts/contents_one_file.py`, `work/s145/score/public-contents-one-file.json`).

**Result** (L; the one-file reading in brackets).

| | B1 | T10 |
|---|---|---|
| detected spans | 15 [14] | 21 [18] |
| detected length, s: min, q1, median, q3, max | 162.8, 198.9, 218.1, 277.7, 315.6 [median 227.0] | 45.6, 177.5, 250.9, 304.8, 386.6 [median 267.4] |
| spans shorter than 30 s | 0 | 0 (R and P2: 1 each, T10 #6's first passage, 26.7 and 27.7 s) |
| speed change, positions | 9 at 0.00%; 5 from -3.45% to +6.56% | 16 from +0.86% to +6.53% (median +3.0%); #11 at -0.04% |
| overlap of successive spans, s: median (q1, q3), max | 15.7 (3.2, 23.9), 196.8 [15.2 (2.3, 19.4), 31.8] | 15.3 (-1.3, 31.9), 250.4 [14.8 (-1.1, 21.0), 45.6] |
| pairs of successive spans that overlap | 11 of 14 [10 of 13] | 13 of 20 [11 of 17] |
| stretches of 45 s or more without a confident play | 1: 153.9 s (where the list puts B1 #7) | 1: 316.8 s [318.1] (where the list puts T10 #16) |
| time without a confident play | 167.1 s of 3,359.9 (5.0%) | 362.5 s [364.3] of 4,610.8 (7.9%) |

- **Length.** The detected spans run from 163 to 316 s in B1 and from 46 to 387 s in T10. T10's shorter spans are T10 #6, detected twice (a 46 s passage under the end of #5, then 96 s), #7 (128 s), #18 (165 s, the last track) and #1 (175 s, the first). No span shorter than 30 s is detected by L; R and P2 each detect one. Without timed truth, the number of short audible plays is not known. Under the registered reading, B1's largest overlap (196.8 s) and T10's (250.4 s) are the two files of one position (B1 #15, T10 #2), not blends.
- **Speed.** The DJs changed speed. In T10 every play but #11 (-0.04%) runs faster than its file, by up to 6.5%. In B1 nine plays run at the file's speed and five are changed by -3.45% to +6.56%. The two changes of more than 6% (B1 #6 +6.56%, T10 #14 +6.53%) are within the 8% the ladder's rungs reach. L, R and P2 agree on every play's speed within 0.03 points (the largest difference is T10 #6's 46 s passage).
- **Overlaps.** The median overlap of successive spans by L is about 15 s in both mixes, and the medians include negative values (gaps between spans). The largest overlaps in the one-file reading are 32 s in B1 and 46 s in T10. By R's spans the one-file median is 3 s (B1 2.9, T10 3.3), because R's detected spans often begin later or end earlier at the transitions. Neither figure is the length of a mix-in, which listening would give.
- **Against generated material.** On UnmixDB's open half, 93% of the plays last 22-28 s once their labelled fades are excluded (0705, 0723); the brief plays of 0712 last 15-25 s, and the panels' queries are 30 s excerpts. In these two mixes L detects no span that short, and R and P2 one each. This agrees with the review's expectation (2026-12-19 notes, point 2): such mixes can show real plays at real speeds, not the window effect on short plays.

**Limits.** Two mixes by two DJs (an electro breaks mix and a label's breaks mix, not drum and bass). The figures rest on the detections of 31 positions, with no ground truth for times, and two positions not detected at all. The one-file reading was chosen after the run.
