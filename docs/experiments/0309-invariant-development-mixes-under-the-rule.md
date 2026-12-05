# 0309: the three development mixes and Stakka's leave-outs under the invariant engine's rule

**Question** (brief 91, step 3f). Under the rule of 0304 (40 hits in 3 windows; possible 35) instead of 0302's provisional 12, do the scans of the development mixes keep every track with no wrong entry, and does a leave-out slot stay empty?
**Method.** Build `work/bin/s91-b` (commit `fc4d25f`) for `--engine invariant scan razorjack-2003-03-29` and `nocny-trans-vertical-2002-08-23` in `work/s91/w`; Stakka and its leave-outs are 0304's runs (`work/s91/cal`, build `s91-a`, the same engine; their levels are read under the registered rule, which was set from them, so they are not a test). All 265 files indexed. The ladder's results are the regress directory's reports (`work/reports/`, the ladder unchanged since `session-78-linux`). The scans' report keeps every false candidate (0304's method). **27 referenced tracks** (27 recordings) in three mixes. Data `data/0309-invariant-scans.json`.

| Mix | Invariant: identified | wrong | weakest identifying (windows) | strongest matching no track | possible plays matching no track | Ladder: identified | wrong | strongest matching no track |
|---|--:|--:|--:|--:|--:|--:|--:|--:|
| Stakka & Skynet, Knowledge (calibration) | 11/11 | 0 | 619 (16) | 20 (2), the Clockwork remix | 0 | 11/11 | 0 | 94 (3), the same remix |
| leave-out 3 (calibration) | 8/11 | 0 | 619 | 20 (2) | 0 | 8/11 | 0 | |
| leave-out 11 (calibration) | 0/11 | 0 | - | 20 (2) | 0 | 0/11 | 0 | |
| 2003-03-29 | 7/7 | 0 | 359 (15), Spirit - Out Of Control | 10 (2) | 0 | 7/7 | 0 | 9 (2) |
| Nocny Trans, Vertical, 2002-08-23 | 9/9 | 0 | 54 (10), Bulletproof - Anthrax | 11 (2) | 0 | 9/9 | 0 | 12 (2) |

- **Answers.** The registered rule changes no entry of 0302: every referenced track is identified, nothing is wrong, and in the leave-outs the left-out slots hold no confident or possible detection (the strongest detection in any slot that matches no track is the Clockwork remix's 20 hits in 2 windows, in all three Stakka runs).
- **Distance to the rule.** One track is near it: Nocny's Bulletproof - Anthrax, 54 hits in 10 windows, 1.35 times the rule (the ladder: 361 in 24). Every other identifying detection has 156 hits or more. The invariant engine's identifying hits are a median 0.41, 0.29 and 0.23 of the ladder's on the three mixes (least 0.28, 0.14, 0.10): the broadcast (Nocny) costs it most, as damage did in 0307.
- **The possible tier** adds nothing here: no detection that matches no track reaches 35 hits (the strongest is 20), so the tier shows no shared material where the ladder shows the Clockwork remix as possible (94 hits).

**Conclusion.** The development mixes and the leave-outs pass under the registered rule as under the provisional one, with no wrong entry; at 262 tracks the null on real mixes stays at 20 hits or less in 2 windows. The margin is thin on the hardest audio: a broadcast track holds 54 hits against a rule of 40. Limits: three mixes, 27 tracks; Stakka and its leave-outs are part of the calibration set and test nothing; at 262 tracks only.
