# 0521: the agreement clause G on controls chosen to break it (seen data)

**Question** (brief 110, step 3; registration in `4311970`). On queries where a related recording is indexed, does "J or G" accept a file of group (c) or (d) that J does not, and does the timing test reject anything that co-occurrence (G0) admits?
**Method.** Build `s110-a` (the code of `e6100ae` before one comment's removal; brief D5, D6), `work/s110/nas.sh`, `shared-wide.sh`; version 1 over 0.80..1.30 with `--ladder-count` and `--positions`, the ladder with `--positions`; scored by `scripts/analysis/agreement.py` (outputs `work/s110/control-*.txt`). Each control was written here before the next was read.

## Control 1: NAS sweep 2031 (seen), 720 queries of 80 files (79 recording clusters)

| Indexed queries (540); files accepted by group | (a) | (b) | (c) | (d) |
|---|--:|--:|--:|--:|
| J | 1,420 | 0 | 0 | 0 |
| J or G0 | 1,486 | 0 | 9 | 0 |
| J or G | 1,479 | 0 | 9 | 0 |
| A or I (ceiling) | 1,505 | 0 | 9 | 0 |

The 180 held-out queries accept nothing under any rule.
- **G fails here.** On The Nine's query (`extra/A-Bad_Company-The_Nine-dmz.mp3`) at all nine speeds, "J or G" accepts Bad Company - The Nine (Evol Intent VIP) (verdict `different`, group c), which J does not: version 1 holds 58-133 hits in 3 windows, the ladder 183-231 hits in 3 windows (possible, below its 240), the two spans share 27.6-28.7 s, and the two engines' file positions differ by 0.002-0.017 s at the ends. These are the nine class (ii) detections the outside review named.
- **Timing rejects only right answers.** G0 admits and G rejects 8 files, all of group (a), 7 of them not accepted by J: two uploads of Ed Rush, Optical & Fierce - Alien Girl on five queries, where the two engines align a repeated section 11.3 s apart, and three plays at -8% where the ladder's rung (0.920) differs from version 1's fitted speed (0.910-0.931), so the ends drift apart by 0.19-1.07 s. Timing rejects no file of group (c) or (d).
- **The disagreement does not separate the VIP.** Over pairs sharing query time, right files (1,452 pairs) differ in position by a median of 0.009 s (90th percentile 0.012 s), the VIP's 9 pairs by 0.009-0.017 s; speeds differ by a median of 0.005% for right files (90th percentile 0.016%) and 0.012-0.061% for the VIP.
