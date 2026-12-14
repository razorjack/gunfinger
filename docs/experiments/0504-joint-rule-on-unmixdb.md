# 0504: the joint rule on UnmixDB's open half

**Question** (brief 107, step 4; seen and labelled data, no bar). Under the rule frozen in 0502, how many of UnmixDB's whole plays does the pair find, beside each engine alone?
**Method.** Build `s107-b`, version 1 with `--invariant-speeds 0.80..1.30 --ladder-count`, `external-mixes` over sets 044, 222 and 281 (1,212 mixes, 3,573 whole plays of **117 distinct recordings**), session 97's stores and library read only (`work/s107/qunmix.sh`, 06:09-06:14, brief D9; the report read after 0503 was committed). The ladder's column is 0401's report (`work/s97/runs/ladder`). Scored by `work/s107/scripts/unmix_joint.py`: a play is found by the pair when the ladder is confident on it, or an invariant detection of its file overlapping it meets clause B. The invariant engine's column equals 0434's version 1 over the same range (2,832), so the count changes none of its detections.

| Whole plays | plays | ladder alone | invariant alone (50 in 3) | pair | invariant alone finds, pair misses |
|---|--:|--:|--:|--:|--:|
| native speed | 2,020 | 1,491 | 1,722 | 1,491 | 280 |
| within 8%, not native | 1,345 | 867 | 1,053 | 867 | 212 |
| past 8%, within 0.80-1.30 | 86 | 10 | 57 | **21** | 36 |
| outside 0.80-1.30 | 122 | 0 | 0 | 0 | 0 |
| **all** | **3,573** | **2,368** | **2,832** | **2,379** | **528** |
| effect: none; bass; compressor; distortion | 909; 909; 846; 909 | 806; 682; 748; 132 | 857; 822; 770; 383 | 811; 684; 752; 132 | 58; 154; 28; 288 |

No system makes a confident wrong entry (clause B: none). Of the ladder's 800 possible plays, the pair finds none.
- **UnmixDB's plays hold too few pairs for L.** They last 38-41 s (10th to 90th percentile), with fades in and out. Of the 2,832 plays the invariant engine finds, 1,222 reach 576 ladder pairs and 1,219 of those have 3 windows of 20; the other 1,610 hold fewer than 576 (median about 310, 90th percentile 521; over all 2,832 the median is 515), 1,391 of them still in 3 windows of 20. Nearly every play that meets clause B is one the ladder already finds, so the pair adds 11 plays over the ladder, all past 8%.
- **Past 8% of speed, within 0.80-1.30, the pair finds 21 of 86 plays** (the ladder 10, the invariant engine 57), against 475-476 of 480 on the drum and bass sweeps, whose right detections hold a median of about 1,000 pairs over 30-second queries (0503's dumps: medians 972-1,030 at 262 tracks, 777-817 at NAS scale).
- **Distortion** keeps the ladder's count low: the ladder finds 132 of 909 distorted plays and holds 550 as possible, the invariant engine 383; clause B adds none.

**Conclusion.** On UnmixDB the joint rule behaves as the ladder alone, with 11 plays more and no wrong entry. L = 576 was set at twice the strongest related recording on drum and bass at NAS scale, and UnmixDB's plays hold about half the pairs that a drum and bass query does (a median of 515 over the plays the invariant engine finds, against 777-1,030); by inference, the fades, the overlapping neighbours and the sparser material of other genres keep the count down. The invariant engine's own rule finds 453 plays more. The registration set no bar on UnmixDB; this limit, that L is in absolute pairs and so depends on the material's density of pairs, goes to the outcome (0505).
