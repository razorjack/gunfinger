# 0573: refined event points at quota 20 against version 1, on the same new recordings (secondary, counts)

**Question** (brief 115, step 3; registered as counts in 0571). Does refinement help at version 1's density too: `refined+query-dense` (quota 20) against version 1 (`query-dense`) on 0571's panel?
**Method.** `work/s115/panel.sh`, build `work/bin/s115-b/`, on the primary's renders: version 1 (05:03-05:52) and `refined+query-dense` (05:03-05:45) side by side, each once, `--chain-windows`, `--invariant-rule 50,45`, logs `exit 0`, index audits equal. `refined_panel.py score --quota 20 --own 50` (no bars; `work/s115/score-secondary.json`, `.txt`). Rests on the same **200 present and 300 absent recordings**; times indicative (shared machine).

| Present, damaged (3,600) | Version 1 | Refined | Gains; losses | Clusters up/down |
|---|--:|--:|---|---|
| U ("A58 or T3-44" at quota 20) | 2,300 | 2,383 | +116; -33 | 74/18 |
| A58 | 2,083 | 2,182 | +142; -43 | 80/23 |
| Rule of 50 | 2,223 | 2,305 | +124; -42 | 74/19 |
| U at -3.31% (half-bin); at +3% | 1,089; 1,214 | 1,163; 1,224 | +85, -11; +31, -21 | 70/7; 27/14 |
| U without the blends (2,800) | 1,764 | 1,826 | +90; -28 | 62/16 |

| Errors under U, both arms | Version 1 | Refined |
|---|--:|--:|
| Confident group (c) query-file pairs | 0 | 0 |
| Confident group (d) query-file pairs (detections); distinct file pairs | 63; 13 | 70; 12 |
| (d) pairs one system makes and the other does not | 10 | 17 |

- **The same picture as at quota 40** (0572): clean answers 400 and 400; the gain sits at the half-bin speed (+74 net) with little at +3% (+10); no related version named. The refined profile adds no distinct unresolved file pair version 1 lacks and drops one (FX - Acid Test on Aphrodite - Hazey Bass); its (d) detections rise on the absent arm (32 to 41), mostly B-Key & DJ E's Archive VIP and Dead Limit's versions, as at quota 40. Under 0571's A1 this profile too would fail (17 new pairs).
- **Against quota 40 on the same queries:** version 1 under U answers 2,300 damaged queries, quota 40 2,173 (0572), and both refined profiles keep that order (2,383 against 2,270). Quota 40's own NAS registration rested on margins, not on these answers (0412); this panel was not registered for that comparison.
- **Cost:** search per query 1.74 s present and 2.10 s absent for the refined profile against 2.13 s and 2.66 s for version 1; index built in 153 s and 150 s.

**Conclusion.** Refinement helps at version 1's density as at quota 40: +83 damaged answers net under U (74 clusters up, 18 down), 74 of them at the half-bin speed and 10 at +3% (key lock -1), with no clean loss and no related version, and the same kind of extra unresolved detections on relations both profiles report. A counts result on one panel, unregistered as a bar.
