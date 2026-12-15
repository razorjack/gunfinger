# 0520: the two engines' agreement on file and timing: the registration and the replay on UnmixDB's open half

**Question** (brief 110, steps 1 and 2). An outside review (2026-12-15, untracked, `work/advice/astra-2026-12-15.md`) proposed a clause G beside the joint rule J of 0502 and counted it on UnmixDB's open half. Do its counts reproduce from the saved reports, and is a count relative to the query's own pairs worth more work there?
**The registration** (`docs/brief-110.md`, "The registration", committed in `4311970` before any control was scored or the script existed). G: a version 1 detection (searched over 0.80..1.30) with at least 50 hits in 3 windows and a ladder detection with at least 60 hits, of the same file, whose spans share at least 10 s, and whose file positions (`track_start_seconds + speed x (t - start_seconds)`) differ by at most 0.100 s at both ends of the shared span. G0: the hit conditions and the same file only (in a mix or scan, spans that overlap). No candidate is chosen: a file is accepted when any pair of its detections passes. Rules compared: J (A or B), J or G0, J or G, and the ceiling A or I (I: version 1 at 50 hits in 3 windows). Every accepted file is scored (a) the played recording, (b) a same-title credit, (c) a documented relation, (d) unresolved; session 96's class (ii) decides nothing. **The test of failure:** one accepted file of group (c) or (d) under "J or G" that J does not accept, on any control of step 3. **Timing earns no credit** if, on no control, G rejects for the positions alone a file G0 admits.
**Method.** `scripts/analysis/agreement.py unmixdb` (test `test_agreement.py`; reviewed, brief D6) on the saved reports the adviser names: `work/s97/truth/truth.json`, the ladder's `work/s97/runs/ladder/reports/external-mixes-truth.json` (0401) and version 1's `work/s107/unmix/v1-count/.../ladder-count/external-mixes-truth.json` (0504). Mixes joined by name, both plans checked play by play, ladder counts paired with detections within a mix with lengths checked. Whole plays only; a play is found when a passing detection (or G's shared span) of its file overlaps it. Seen data: 1,212 mixes, 3,573 whole plays of **117 distinct recordings**.

| Count | Adviser (replay) | This script |
|---|--:|--:|
| A; I; J | 2,368; 2,832; 2,379 | 2,368; 2,832; 2,379 |
| B alone; of it in A; in I | 1,220; 1,209; 1,219 | 1,220; 1,209; 1,219 |
| I and not J; J and not I | 528; 75 | 528; 75 |
| of the 528, ladder possible; sharing 10 s; passing G | 485; 483; 459 | 485; 483; 459 |
| J or G; G adds over J (files) | 2,838; 459 (77) | 2,838; 459 (77) |
| G alone; A or I (the ceiling) | 2,718; 2,907 | 2,718; 2,907 |
| J or G0 | not given | 2,864 |
| G's additions by effect (distortion, bass, none, compressor); by set (044, 222, 281) | 260, 135, 45, 19; 235, 10, 214 | the same |
| pair-share screen over J (files) | 95 (19) | 95 (19) |
| of the 528, a detection past the VIP's row (E 361, Q 1,652) with 3 windows of 20 | 109 | 109 |

- **Every count reproduces**, and no G pair's shared span misses every labelled play of its file. On these plays the condition costs little: G0 finds 26 plays more than G, so the 10 s overlap and the positions together turn away 26 of G0's 485 additions.
- **The two engines agree closely on right plays.** Over the 2,778 pairs that meet G0's hit conditions and share query time, all on a labelled play of their file (group a), the larger end difference has a median of 0.002 s and a 90th percentile of 0.011 s (maximum 9.5 s); the speeds differ by a median of 0.004% (90th percentile 0.02%). UnmixDB holds no related versions, so these numbers say nothing about related recordings.
- **A relative pair count is closed for these plays.** Only 109 of the 528 plays that I finds and J misses have any detection with 3 windows of at least 20 exact pairs that a rule increasing in exact pairs and in their share of the query's pairs could accept while rejecting the VIP's row of NAS seed 2090 (the adviser's bound, reproduced); the screen at 0.25 adds 95. No more work on it here.

**Conclusion.** The adviser's replay is exact. On UnmixDB, where no related version is indexed, agreement on file and timing adds 459 plays to J (2,838 of 3,573, 69 short of the ceiling), and the timing test removes little. Whether timing defends against related recordings is the question of the controls (0521).
