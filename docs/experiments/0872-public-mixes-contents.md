# 0872: what two real public mixes contain, as the engines detect it

**Question.** Registered in 0870 (step 4): in B1 and T10, how long are the plays as detected, how far is their speed changed, how much do successive plays overlap, and how much of each mix has no confident play? These are the figures that separate real mixes from the generated ones the project has measured on.

**Material and method.** The plays of 0871 at the public index (31 of 33 positions found by every system). Registered reading: `public_mixes.py score`'s `contents` for L, the primary system, with R and P2 beside it. All figures are of detected spans. A play's audible start and end usually lie outside its detected span, and a merge can bridge up to 20 s without a detection, so lengths and overlaps describe the detections, not the mixing. Where both candidate files of one position are named (B1 #15; T10 #2, #13, #15), the registered reading counts two plays. A second, unregistered reading keeps only the stronger file's play (`work/s145/scripts/contents_one_file.py`, `work/s145/score/public-contents-one-file.json`), and it is labelled where it is used.

**Result.**

| L | B1 | T10 |
|---|---|---|
| plays (registered; one file per position) | 15; 14 | 21; 18 |
| detected length, s: min, quartiles, max (one file) | 163, 201, 227, 279, 316 | 46, 188, 267, 319, 387 |
| plays shorter than 30 s | 0 | 0 (R and P2: 1, T10 #6's first part, 27 and 28 s) |
| speed change, positions | 9 at 0.00%; 5 from -3.45% to +6.56% | 16 from +0.86% to +6.53% (median +2.8%); 1 at -0.04% |
| overlap of successive plays, s: median, quartiles, max (one file) | 15.2 (2.3, 19.4), 31.8; 10 of 13 pairs overlap | 14.8 (-1.1, 21.0), 45.6; 11 of 17 |
| stretches of 45 s or more without a confident play | 1: 154 s (B1 #7's place) | 1: 317 s (T10 #16's place) |
| time without a confident play | 167 s of 3,360 (5.0%) | 362 s of 4,611 (7.9%) |

- **Length.** Real plays here last about 3 to 6.5 minutes as detected. The exception is T10 #6, which comes in twice: a 46 s passage under the end of #5, then 96 s of its own. Under the registered reading, B1's longest overlap (197 s) and T10's (250 s) are the two files of one position (B1 #15, T10 #2) and not a blend.
- **Speed.** The DJs changed speed. In T10 every play but one runs faster than its file, by up to 6.5%. In B1 nine plays run at the file's speed and five are changed by -3.45% to +6.56%. Both changes of more than 6% (B1 #6 +6.56%, T10 #14 +6.53%) are close to the 8% the ladder's rungs reach. L, R and P2 agree on every play's speed within 0.03 points (the largest difference is T10 #6's 46 s passage).
- **Blends.** By L's detected spans, successive plays overlap by a median of about 15 s in both mixes, at most 32 s in B1 and 46 s in T10 (one file per position). By R's spans the median is 3 s (B1 2.9, T10 3.3), because R's detected spans often begin later or end earlier at the transitions. Neither figure is the length of the mix-in, which listening would give.
- **Against generated material.** UnmixDB's plays last 22-28 s without fades (0705), the brief plays of 0712 15-25 s, and the panels' queries are 30 s excerpts. These two mixes hold no play that short apart from T10 #6's first passage, which agrees with the review's expectation (2026-12-19 notes, point 2): they can show real plays at real speeds, not the window effect on short plays.

**Limits.** Two mixes by two DJs (an electro breaks mix and a label's breaks mix, not drum and bass). The figures rest on 31 detected plays, with no ground truth for times, and two positions not detected at all. The one-file reading was chosen after the run, and it changes only the overlap maxima and the play counts.
