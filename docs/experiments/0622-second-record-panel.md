# 0622: the second pass on new recordings at NAS scale: the registered panel

**Question** (brief 120, step 3; registered in 0621, commit `0f3ac76`). With a confident detection's event points taken out and the triplets formed again, does the invariant engine find the second record of a blend, without changing the first pass or adding wrong or related answers?
**Method.** `work/s120/panel.sh`, build `work/bin/s120-c` (`0f3ac76`), each run once, every log `exit 0`; the panel of 0621 (2,562 queries; 117 of 427 partners could not be beatmatched and play plain in the beatmatched conditions). Index of 40,423 collection files and 265 corpus files less the 380 left out, built in 192 s (base) and 136 s (version 1). Scored by `second_record_panel.py score` of `0f3ac76` (`work/s120/score-base.*`, `score-v1.*`). Rests on **427 recordings in 427 clusters**, none used as a query before.

| Base, `both-indexed` (100 per row) | louder: first pass; with second records | quieter | both | gained (pairs) |
|---|--:|--:|--:|--:|
| plain 0 dB | 28; 28 | 27; 28 | 1; 2 | 1 (1) |
| plain -6 dB | 76; 76 | 6; 6 | 2; 2 | 0 |
| plain -10 dB | 95; 95 | 1; 2 | 0; 1 | 1 (1) |
| beatmatched 0 dB | 28; 30 | 34; 35 | 1; 4 | 3 (3) |
| beatmatched -6 dB | 75; 75 | 5; 5 | 2; 2 | 0 |
| beatmatched -10 dB | 95; 95 | 1; 2 | 0; 1 | 1 (1) |

| Bar | Base | Version 1 (secondary) |
|---|---|---|
| B1 both found, gained at 0 dB (>= 8 of 200) | **4: fail** | 14: pass |
| B2 gained over six conditions (>= 10 of 600) | **6: fail** | 23: pass |
| B3 first pass equal to the run without the option (2,562) | all: pass | all: pass |
| B4 new confident (d) (0) | 0: pass | 0: pass |
| B5 new confident (c) (<= 2) | 0: pass | 0: pass |

- **The gains** rest on 4 pairs: Rolar - Neiron over Joy Orbison - Hyph Mngo (Friction Bootleg) (plain and beatmatched 0 dB), ILK - The Heather over Enjoy - Empty Structures (-10 dB, both kinds), and at beatmatched 0 dB Kaleb - Chemical Sleep under KY! - I See U and DJ Die - Clear Skyz (1996 VIP) under ILK - The Heather, where the first pass had found only the quieter record.
- **Why so few** (post hoc, from the reports). At 0 dB the first pass finds the louder record in 28 of 100 blends (plain and beatmatched), either record in 54 and 61, and both in 1, so 55 (plain) and 62 (beatmatched) second passes run from a played file itself (70 and 75 counting its other uploads). The other record is detected in the second pass in only 37-41 of the passes at 0 dB, 37-38 at -6 dB and 25-28 at -10 dB, mostly far below the rule; where both passes detect it, its hits rise by a median factor of 1.3-1.6, of the order of 0620's gain from removal (below it in some conditions, as 1.34 against 1.48 at plain -10 dB). 0620's proxy took every quieter record at the louder's true place; the panel's second pass starts only where the first pass is confident of a played record, and from the louder record in only 28 of 100 blends at 0 dB.
- **Version 1 (secondary).** Gains of 9 and 5 at 0 dB (plain, beatmatched), 2 and 1 at -6 dB, 3 and 3 at -10 dB, in 14 distinct pairs; 2 detections of the first record again. Its first pass already finds more of each blend than the base's: the louder record in 39 and 36 of 100 at 0 dB (base 28 and 28), 82 and 78 at -6 dB (76 and 75), and in `quieter-out` 35 and 35 at 0 dB (29 and 26), so its second pass runs more often (76 and 77 passes from a played file itself at 0 dB, 98 and 97 counting other uploads). Post hoc and an inference: under a blend the base's true hits are 1.42 times version 1's (0441: 3.36 against 2.37), while its rule asks for twice the hits.
- **Negative arms.** No second pass found anything confident in `quieter-out` (495 passes), `both-out` (no first-pass answer, so no pass), `louder-out` (83 passes: 81 from the quieter record, 2 from a wrong first record) or `relatives` (37 passes, every one from a wrong or related first record): no record was found after a wrong or related first record, and no first record was found again in another upload.
- **Inherited first-pass errors** (the base's, unchanged by the option): 37 detections in the `relatives` arm, each of a left-out recording's relative by a measured shared passage (group d under 0621's stricter reading), and 2 in `louder-out`: "B-Key & DJ E - Archive" while its VIP plays (no verdict, no measured relation; for the user's listening).
- **Cost.** The second passes took 0.34 s of each query's 4.01 s mean (analysis and search, 12 jobs, two NAS-scale runs at once on a shared machine: indicative), 1,190 passes over 971 queries, a median of 723.5 fingerprints per pass, with 52% of the query's points marked.

**Conclusion.** On the registered primary, the base, the second pass fails its gain (B1 4 of 8, B2 6 of 10) and passes every safety bar: the first pass is unchanged on all 2,562 queries, and it adds no wrong or related detection in any arm, including after wrong or related first records. Freeing partner slots raises a quieter record's hits where it already has some, but under these blends the quieter record rarely has enough to cross the rule, and the second pass starts from a played record only where the first pass names one (the 39 passes that started from a wrong or related first record found nothing). Version 1 under the union, the secondary, passes all five bars (14 and 23 gained, 14 pairs), with the same safety. By the registration the variant fails and leaves the tree; version 1's pass is a lead for a new registration on fresh recordings, not a result to adopt. Limits: one panel and seed, one speed, 30 s excerpts.
