# 0361: the confirmation pass on sweep seeds 2027-2029 and the half-bin speeds

**Question** (brief 94, R3 and R5, registered in `93a43c3`). Under the rule derived in 0360 (585 confirmed points in 3 windows, possible 580), does the pass keep every answer version 0 gives under 0304's rule on the fresh sweep seeds and at the half-bin speeds, with no wrong answer, and how wide is the margin?
**Method.** Build `work/bin/s94-a` (`83645db`); `work/s94/protocol.sh` in `work/s94/p` (`sweep --seed 2027..2029`, `sweep --seed 2026 --speeds half-bin`, `--engine invariant --invariant-confirm --invariant-rule 585,580`), on the renders of session 93's version 0 protocol (`work/s93/p-v0`, the comparison); `work/s94/compare.py sweep`. Seeds 2027-2029 rest on **165 distinct recordings** (0305), the half-bin speeds on **79** (0306). Machine shared with other runs of this session: no times.

| Panel | Version 0, rule 40 | Pass, rule 585 | Ladder (0305, 0306) |
|---|--:|--:|--:|
| Seeds 2027-2029: right of 1,620; wrong; held-out confident | 1,615; 0; 0 | **1,616**; 0; 0 | 1,620; 0 |
| Half-bin speeds: right of 360; wrong; held-out confident | 356; 0; 0 | **357**; 0; 0 | 360; 0 |
| Answers lost against version 0 | | 0 | |

Margin per panel (weakest strongest-right detection of an indexed query over the strongest detection of another recording, any windows, held-out queries included):

| Panel | Version 0 | Pass | The pass's strongest other detection |
|---|--:|--:|---|
| Seed 2027 | 45 / 11 = 4.1 | 783 / 51 = 15.4 | Mo Funk - Slipstream at -5% naming Shimon & Andy C - Firewire |
| Seed 2028 | 34 / 15 = 2.3 | 685 / 45 = 15.2 | Sinthetix - Cryogenic naming Aphrodite - Ganja Man |
| Seed 2029 | 41 / 28 = 1.5 | 674 / 198 = 3.4 | Aphrodite - Fanfare naming its own Dubstyle version |
| Half-bin | 34 / 20 = 1.7 | 685 / 163 = 4.2 | held-out Cool Rock Stuff naming Aphrodite - Bomber Style |

- **R3 holds on these panels** and **R5 holds**: no answer lost, two gained (Bad Company - The Fear at -8%, 34 hits under version 0; Cause 4 Concern - Abduction at +7.49%, 34 hits), no confident detection of another recording, no held-out query confident.
- Where the strongest other detection has no known relation the margin is about 15 (seeds 2027 and 2028), against 2.3-4.1 for hits. Where it is a related version it falls to 3.4-4.2: Fanfare's Dubstyle version confirms 198 points, and Bomber Style, by the same producer (shared audio not established), 163.
- The weakest answered query's strongest confident right detection holds 674-881 points by panel (881, 823, 674 and 845), 1.15-1.51 times the rule; the weakest single confident right detection holds 589, four points above it. (The margin table's minima include detections in 2 windows.)

**Conclusion.** On 165 recordings of fresh seeds and 79 at half-bin speeds the pass loses nothing and gains two answers, with no wrong answer. Against unrelated recordings it separates by about 15 times; against related versions by 3-4, still above version 0's 1.5-4.1. Limits: the rule comes from one documented relation (0360); the ladder still answers the 4 sweep and 3 half-bin queries both invariant variants miss.
