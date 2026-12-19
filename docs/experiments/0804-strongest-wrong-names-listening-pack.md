# 0804: the strongest wrong names of both engines, sampled for a blind listening pack

**Question** (brief 138, step 5). What are the strongest wrong names of each engine, accepted or not? The listening answers the share of each kind (same recording, another version, shared audio, chance); this file prepares the sample and writes no answer. Nobody listened; agents write no verdict.
**Frame** (`risk_curves.py pack-pairs`, as registered in 0801): for each engine and each of the 22,330 queries of 0800, the strongest detection of a wrong class at any level (in 3 windows for the ladder; any passing level of A80+k or T72+k for R); its strength is its level over the engine's own threshold (240 hits, R level 72). Unordered pairs of the unresolved classes (f measured family, d1 name link, d2 neither) at their largest strength over both engines form the frame: **4,284 pairs**, of which 3,950 below 0.25 of an own rule. Pairs of class (c) carry a verdict and stay out; so do the 10 pairs of `work/listening-2026-12-17b/`, included on purpose.

| Band (strength) | Pairs in the frame | Drawn | Probability each | Delivered |
|---|---|---|---|---|
| 0.25-0.5 | 169 | 13 | 0.077 | 13 |
| 0.5-0.75 | 46 | 13 | 0.283 | 10 |
| 0.75-1 | 16 | 13 | 0.813 | 12 |
| 1 and up (accepted at the own rule) | 103 | 13 | 0.126 | 13 |
| on purpose (`listening-2026-12-17b`) | - | 10 | 1 (outside the sample) | 10 |

Drawn by seed 2381 without replacement; the 52 drawn pairs are 23 of class (f), 12 (d1) and 17 (d2). `gunfinger-eval pair` (build `s133-final`, the peak store only, 13 s) aligned 58 of the 62 pairs; 4 drawn pairs gave no alignment that makes a question and are recorded as not delivered (3 of band 0.5-0.75, 1 of 0.75-1), so the delivered share of a band is below its probability there.
**The pack** (`work/s138/listening/`, main checkout): `questions/13-pack-s138.json` (58 questions, in a shuffled order; each names A, B and the alignments with their times and speed, never the engine, the strength, the search or a hit count), `pairs-s138.txt`, and `sample-s138.json` (each pair's band, class, the engine whose detection was strongest, its level, its probability, whether it was drawn or included on purpose, and whether it was delivered). The answer choices are those of the 2026-12-17 packs (same recording; another version under one title; different versions; different tracks sharing audio; chance; unsure), logged only. To listen: `gunfinger-eval audition work/s138/listening/questions/13-pack-s138.json`; not started here.
**How to read the answers.** A band's delivered answers estimate that band's shares; across the four bands (334 of the frame's 4,284 pairs) each band weighs N / 334. The four undelivered draws are missing outcomes, and the 3,950 pairs below 0.25 cannot be estimated (probability zero). The 10 pairs on purpose are reported apart; summaries describe a 58-question pack. Class (f) and (d1) pairs judged "same recording" or "another version" support counting them as related; (d2) pairs judged so would move other false names into the related column of 0802.
**Limits.** The strongest wrong name per query only; pairs below a quarter of an own rule are not sampled; the frame is drawn from seen arms; answers by one listener.
