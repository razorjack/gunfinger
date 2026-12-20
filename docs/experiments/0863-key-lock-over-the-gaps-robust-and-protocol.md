# 0863: key lock over the gaps under robust's conditions and on the standard protocol (C5, C3)

**Question** (registered in 0860, `5b68532`). Does the product's option G (key lock only over the turntable ladder's stretches without a confident play, joined confident detections first) keep what both ladders (B) find on robust's 2,600 queries, its key-lock conditions included, and on the standard protocol (the sweep, the three development scans, Stakka's leave-outs), without a new wrong confident answer? **Material.** `robust --seed 2026` at 262 tracks: 30 s excerpts of the sweep's recordings under 38 conditions, five of them key lock at -5, -2, +2, +5 and +8% (40 indexed and 10 held-out queries each; 3,250 queries in all, 2,600 of them indexed); the protocol of the baselines `listening-2026-12-15-linux` and `-nas` (720 sweep queries, five scans). Excerpts, not plays in mixes; all seen recordings. **Method.** Harness arms in `work/s144/w` with build `s144-a` (`13ceabb`), 14 jobs: B (default), G (`--ladder turntable --gap-key-lock --gap-join confident-first`) and Gh (`--gap-join hits`, 0293's join) on robust (04:14-04:58, load average 24-190 from other sessions; the first Gh run was stopped when the queue was reordered and ran again in full, brief D11); G on `regress` of both baselines (not `--strict`: G is another ladder). Scored by `gap_key_lock.py robust` (queries paired by condition, speed, number and file) and `gap_key_lock.py sweep` (per query the confident (file, correct) answers; added after the registration, since `regress` prints only how many queries keep identical detections). Reports and scores: `work/s144/w/reports/`, `work/s144/out/c5-robust.json`, `out/c3-sweep-*.json`, logs `work/s144/logs/c5-*.log`, `c3-*.log`.

| C5, robust (2,600 indexed queries) | B | G | Gh |
|---|--:|--:|--:|
| confident | 1,937 | 1,937 | 1,937 |
| key-lock conditions confident (of 200) | 200 | 200 | 200 |
| wrong confident; wrong possible | 0; 37 | 0; 37 | 0; 37 |
| queries confident under B and not under the arm, or the reverse | | 0 | 0 |

| C3, G against the baselines (B) | 262 tracks | NAS scale |
|---|--:|--:|
| sweep: queries with identical detections; with different confident answers (of 720) | 623; 0 | 110; 0 |
| scans and leave-outs: tracks identified, wrong, same-title, more referenced tracks at the possible tier | unchanged in all 5 | unchanged in all 5 |
| scans' detections (all tiers), B to G, sum of the 5 reports | 416 to 358 | 21,870 to 15,613 |
| calibrate: weakest identifying; strongest false; false accepted | 690; 100; 0 (unchanged) | 704; 282; 7 (unchanged) |
| calibrate: false candidates at 30 hits or more | 18 to 18 | 95 to 87 |

- C5: every query has the same confident outcome under all three arms; B's count is one below 0293's 1,938 (today's build against session 84's), the same in every arm. The reports do not record which rungs gave each answer or how much of each excerpt G searched with key lock.
- C3: the detections G drops are below the confident tier (by inference key-locked chance detections where turntable plays are confident, which G does not search); at NAS scale the unmatched possible plays of the 2003 scan fall from 3 to 2. `regress` lists 3, 3, 3, 3 and 2 changed detections in the five reports at 262 tracks and 139, 249, 247, 86 and 55 at NAS scale, without a change in what any scan identifies: every confident scan play is kept; 1 confident detection at 262 tracks and 10 at NAS scale changed in their evidence, and detections below the confident tier were both added and removed. The 262-track C3 run (04:36) still saw K1's panel file and logged the panels-digest difference (brief D12); the sweep's 720 queries were paired directly.

**Against the registration.** K-W holds on C5 and C3: no query has more wrong confident answers than under B, no query has wrong confident answers under both, no new wrong confident answer in the sweep, and every scan keeps its confident plays. The join changes nothing here (G = Gh on robust).

**Conclusion.** On robust's conditions and on the standard protocol the option gives both ladders' confident answers query for query; it changes some evidence and detections below the confident tier. Robust's key-locked excerpts are all found; they are single excerpts, so this says nothing about key-locked plays under a confident play.
