# 0444: the outcome of session 101's candidates, by the registration

**Question** (brief 101, step 4; the registration 0440, R4). Which of the partners candidates and `refined` meet their criteria, what stays in the tree, and what the results rule out?
**Method.** No new run: 0441 (the partners' screening), 0442 (`refined`'s screening) and 0443 (`refined`'s protocol), each against the base `query-dense+quota-40`. Rests on the screening's **24 recordings** and the protocol's **at least 224 recordings** and the shared panels' 22 in 9 families.

| Candidate | S1 damaged mean (at least +10%) | S2 worst clean (at least -5%) | S3 postings (±5%) | S4 reads (at most 1.5 times) | half-bin (S5, at least +10%) | P1 right (5,038) | P2 wrong (0) | P3 related (92) | Outcome |
|---|--:|--:|--:|--:|--:|--:|--:|--:|---|
| `partners-nearest` | -26.2% fails | -25.7% fails | +0.1% | 1.03 | -22.2% | | | | fails, removed |
| `partners-loudest-nearest` | -17.2% fails | -18.8% fails | +0.1% | 0.39 | -15.3% | | | | fails, removed |
| `partners-loudest-of-8` | -16.0% fails | -12.1% fails | +0.2% | 0.82 | -9.1% | | | | fails, removed |
| `partners-halves` | +2.1% fails | -1.6% | -0.0% | 0.86 | +0.8% | | | | fails, removed |
| `refined` | +8.5% (not required) | -1.0% | +0.0% | 0.89 | +28.4% passes | 5,100 holds | 0 holds | 141 fails | fails P3, removed |

- **What stays in the tree:** two damages of the screening, `bass-boost-12db` and `clipping-12db` in `event-survival --variants`, with `robust`'s filter and clipping on the screening's lossless renders (brief D2); the branch's code differs from master by them alone. Every candidate's code is in the history: the partners in `e2f80cb`, `refined` in `21e4a7a`.
- **Partners.** At a fixed density no choice by place beats the papers' energy rule, applied per anchor as version 0 does (the halves come close on clean audio); the registered test of "partners do not matter" fails (three candidates lose 8-26% on clean audio), and position loses to loudness as registered. Taking one partner by place cuts the postings a lookup reads by 61% and the true hits by 2-35% by group; the registration weighs the true hits.
- **Finer places.** Refined places with differences quantised after subtraction gave 28% more true hits at the half-bin speeds, 5.4% at the whole-bin ones and 5.5-11.6% under each damage group (key lock -1.0%) at the same number of postings, and the widest calibration margin of any profile so far (6.07 times). Its strongest false candidate fell to 42 hits, so 0304's procedure lowered the rule to 85, and the shared panels' related versions rose with it. At the base's rule of 100 (an analysis chosen after the data were read) its saved detections give 5,044 right with 92 related; that the rule's derivation, not the change, failed is an inference.
- **Not settled:** whether `refined` under a fixed or differently derived rule meets the bars; whether it widens the NAS-scale margin, which is what the work aims at (0392, 0412); a refined store of the NAS collection does not exist.

**Conclusion.** No candidate meets its registration; nothing is recommended, and the default (version 1) and the opt-in base (quota 40) are unchanged. Next: register `refined` again on the base with its rule fixed before the run (100, the base's, or a procedure that also weighs related versions), on data this session did not use (fresh sweep seeds at 262 tracks, then NAS scale with a refined NAS store; the store command and its time are in the handoff).
