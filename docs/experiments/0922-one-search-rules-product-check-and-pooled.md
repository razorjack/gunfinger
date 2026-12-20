# 0922: the product's count on the new absent recordings, and both absent panels together

**Question.** (1) Does the product's code path (`--window-rule`, ADR 0028) decide on 0921's new recordings as the replay does? (2) What do session 135's 3,000 seen recordings and 0921's 3,000 new ones say together?

**(1) The product check, registered in 0920** (bar as 0904 part B). `fresh_strangers.py select --seed 2512 --random 200` took the 17 queries of 0921's 3,996 on which a group (c), (d1) or (d2) file holds 150 or more under L, L2r, W2 or V3 (15 control, 2 blend) and 200 others at random (141 control, 59 blend). They were rendered again and searched with the harness's `--window-rule shifted-240` (build `s151-a`; every one-search count recorded in the report), 06:50-06:52, and compared by `fresh_strangers.py product-check` (`work/s151/check.json`, SHA-256 `ef53bd55...`).
**Result: the bar holds.** On all 217 queries the first-grid detections (file, hits, windows) are identical; no file's L, L2r, W2 or V3 differs between the product and the replay from 40 hits up, and none needed the clamped exemption; the confident files agree for every rule (today 7, shifted 7, two windows 7, overlapping 200 12, overlapping 242 8, counted over every file named on the 217 queries, groups (b) and blend partners included). Here, unlike 0906, the blends were compared too, since both arms were searched with the evidence.

**(2) Both absent panels together (secondary, no bar).** Session 135's 3,000 control excerpts were seen before the thresholds 242 and the rules were chosen (0793, 0903); 0921's are new. Read by the same scorer (session 135's from session 137's evidence; `work/s151/dev-s135-score.json`, which reproduces 0906), control only, 6,000 recordings:

| Rule | Recordings named beyond today: 135's / 0921's / both [95% bound on both] | Recordings named, both |
|---|---|--:|
| second grid | 1 / 2 / 3 [0.13%] | 12 |
| **shifted, 240** | 0 / 0 / **0 [0.050%]** | 10 |
| two windows, 240 | 0 / 0 / 0 [0.050%] | 10 |
| overlapping, 200 | 6 / 3 / 9 [0.26%] | 18 |
| overlapping, 242 or today | 0 / 1 / 1 [0.079%] | 10 |

Pooling a seen and a registered panel gives a larger count, not a registered test, and is descriptive only: overlapping at 242's threshold was chosen on session 135's panel; the bound on both is the exact one-sided 95% Clopper-Pearson bound over 6,000 recordings.

**Limits.** The sample of (1) holds every query with a group file at 150 or more and 200 random others, not all 3,996; times are from a shared machine (the product run: 4.0 s of search per query at 18 jobs against 9.3 s in 0921's runs at 9 jobs, weighted by queries; indicative only). 30 s excerpts, not plays.
