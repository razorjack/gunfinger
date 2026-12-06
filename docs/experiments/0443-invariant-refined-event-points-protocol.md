# 0443: refined event points under the 262-track protocol, under their own rule

**Question** (brief 101, R4's P1-P3; registered in `014ca7a`, before the screening). Under the whole 262-track protocol, with the rule its own calibration set derives by 0304's procedure, does `refined` (0442) on the base `query-dense+quota-40` give at least 5,038 confident right answers on the panels with exact truth (excerpt queries, mix plays and scan tracks), with no confident wrong answer, and name a related version (played file left out) on at most 92 of 419 queries, against the base's 5,018, 0 and 87 (0411)?
**Method.** Build `work/bin/s101-b` (`21e4a7a`; the partners code it still held runs version 0's loudest partners, byte-identical to master's: brief D9), FFmpeg 9.0.2, stores `work/invariant/peaks-262-refined` and `work/s101/invariant-other-refined` (0442). `work/s101/invariant-protocol-refined.sh refined+query-dense+quota-40 work/s101/p-refined work/bin/s101-b 16` (brief D4), 05:38-06:22 beside session 100 (44 minutes, indicative only); table `work/s101/p-refined/table.md`. The base's column is session 98's run (`work/s98/p-quota-40`). The analysis at a common rule: `work/s101/at_rule.py` (it reproduces both registered rows; its first version counted the 27 scan tracks at every rule, corrected after the numbers check). Rests on **at least 224 distinct recordings** (0321) and the shared panels' **22 recordings in 9 families**.

| | base (0411) | `refined` |
|---|--:|--:|
| Rule derived (hits in 3 windows; possible) | 100; 95 | **85; 80** |
| Calibration: weakest identifying; strongest false (margin) | 208; 48 (4.33 times) | 255; 42 (6.07 times) |
| Sweeps 2026-2029 (2,160); half-bin (360); key lock (540) | 2,160; 360; 540 | 2,160; 360; 540 |
| `robust` (2,600): all; high-pass; broadcast; blend (80 each) | 1,793; 21; 23; 22 | 1,877; 37; 35; 23 |
| `robust`: telephone; echo (80 each) | 76; 56 | 79; 67 |
| Mixes' plays (154); seconds right | 138; 91.2% | 136; 90.7% |
| Scans (27) | 27 | 27 |
| **P1 right** (at least 5,038) | 5,018 | **5,100 (holds)** |
| **P2 wrong** (0) | 0 | **0 (holds)** |
| **P3 related**, panel 1 + 2 (at most 92) | 77 + 10 = 87 | **108 + 33 = 141 (fails)** |
| Analysis, not a bar: at the base's rule of 100, right; related | 5,018; 87 | 5,044; 84 + 8 = 92 |
| Analysis: at 110; at 120, right; related | 4,966; 70 / 4,928; 65 | 5,004; 73 / 4,968; 70 |

- **Stronger right answers, weaker false ones.** The weakest identifying detection of the calibration set rises from 208 to 255 hits and the strongest false candidate (the Stakka remix of Clockwork, 2 windows) falls from 48 to 42; the fall to 42 is what lowers 0304's rule from 100 to 85 (twice the strongest false, rounded up to 5).
- **Where the right answers come from:** `robust` (+84), most under high-pass (+16), broadcast (+12) and echo (+11); two mix plays fewer (138 to 136) and 24 seconds fewer labelled right.
- **The related versions come with the lower rule.** At its own 85 it names 54 more (shared panel 2 alone 10 to 33); at the base's 100 it would name 92 and answer 5,044, and at 110 or 120 it answers 38-40 more than the base at the same rule with 3-5 more related. 0304's procedure sets the rule from the strongest false candidate of the calibration set (checked against the weakest identifying), which here fell while the related versions of the shared panels rose.

**Conclusion.** `refined` fails its registration on P3 (141 related against at most 92) and meets P1 (5,100) and P2 (0). By R4 it is not recommended, and it leaves the tree (brief D10; the code is in `21e4a7a`, the store `work/invariant/peaks-262-refined` is kept). At every common rule tried, the saved detections give `refined` 26-40 more right answers with 3-5 more related queries; that what failed is the rule's derivation, not the change, is an inference from that post-hoc analysis of the same run (the change touched both the event points and the hash); a fixed rule, or one that weighs the related versions, needs a new registration and data this run did not use. Limits: one library of 262 tracks; the rule rests on 84 recordings; the analysis rows were chosen after the data were read; the run shared the machine.
