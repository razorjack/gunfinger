# 0472: refined event points on the shared panels' development halves, under the base's fixed rule

**Question** (brief 104, step 3; bar S1 registered in 0470, `7fe7013`). On seen data, does the base's rule fixed at 100 hits in 3 windows do for `refined+query-dense+quota-40` what session 101's reading after the fact said (0443: 92 queries naming a related version with the played file left out), within 0440's bar of 92?
**Method.** Build `work/bin/s104-b/` (`f994921`), stores `work/invariant/peaks-262-refined` and `work/s101/invariant-other-refined` (their peak records equal byte for byte what build `s104-a`, of the same refinement code, writes: brief D2), with the ladder's store of the other library `work/s85/stores/other`. In `work/s104/w262` (`q262.sh`, 03:10-04:26, beside the NAS store and session 105: times indicative only): `--engine invariant --invariant-variant refined+query-dense+quota-40 --invariant-rule 100,95 shared docs/panels/shared-material-seed-2026-development.json`, then the same for `shared-material-2-seed-2026-development.json`; logs end `exit 0`. Counts by `work/s104/score_shared.py` (output `work/s104/score_shared.txt`). The validation halves were not searched. Rests on the shared panels' **22 recordings in 9 families**.

| Development halves, rule 100 | Panel 1 | Panel 2 | Both |
|---|--:|--:|--:|
| Everything indexed: played file confident | 181 of 250 | 123 of 169 | 304 of 419 |
| **Played file left out: queries naming a related version** | **84** of 250 | **8** of 169 | **92 (S1: at most 92, holds)** |
| Source left out: related confident; played confident | 38; 75 of 105 | 3; 77 of 102 | 41; 152 of 207 |
| A58 (116 hits), a count: played left out, related | 70 | 0 | 70 |
| Session 101 under its own rule of 85 (0443): played left out, related | 108 | 33 | 141 |
| The base under the same rule of 100 (0411) | 77 | 10 | 87 |

- **The same detections as session 101's run.** Every query's detections (asset, hits and windows) equal those of `work/s101/p-refined` (rule 85) on both panels; only their levels change with the rule. So the fixed rule's effect is exactly the reading after the fact (0443's analysis: 84 + 8 = 92), now produced by the harness.
- **Against the base** at the same rule, the candidate names a related version on 5 more queries (panel 1 +7, panel 2 -2); with the played file indexed it finds the played file on as many queries as at rule 85 (181 and 123).
- The two runs took 50 and 25 minutes (panels 1 and 2; indicative only), by inference mostly decoding the other library's files from the NAS beside the store.

**Conclusion.** S1 holds at its limit: 92 of 419 queries name a related version with the played file left out under the fixed rule of 100, the number session 101's analysis gave; under the fixed rule the bar that failed in 0443 holds. The check uses seen data and rests on 9 families; it confirms the bookkeeping, not a generalisation.
