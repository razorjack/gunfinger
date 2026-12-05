# 0343: the screened variants under the whole protocol, each under its own rule

**Question** (brief 93, step 4; registered in `8ac97fa`, R2, before these runs). Under the 262-track protocol, each with the rule its own calibration set derives (0304's procedure, brief 93 D5), do the variants that passed the screening (0340) and their registered combination answer more queries than version 0, with no confident wrong answer, and how many shared-panel queries name a related version with the played file left out?
**Method.** Build `work/bin/s93-a` (commit `d6db928`), FFmpeg 9.0.2, the store `work/invariant/peaks-262` (no variant changes the event points). `scripts/invariant-protocol.sh NAME work/s93/p-NAME work/bin/s93-a JOBS` (0341) for each, seven at once beside session 92's work; `work/s93/protocol_summary.py` for the table and `work/s93/common_rule.py 40 ...` for the common rule (data `data/0343-invariant-protocol-summary.json`, tables `work/s93/p-*/table.md`). Rests on **at least 224 distinct recordings** (0321) and the shared panels' **22 recordings in 9 families**. "Right": confident right answers on the panels with exact truth (sweeps 2026-2029, half-bin, key lock, `robust`, mixes' plays, the three scans); "related": queries with a related version confident, played file left out, of 419.

| | version 0 | `magnitude-none` | `magnitude-only-12` | `neighbours-intervals` | `neighbours-band` | `query-dense` | combination |
|---|--:|--:|--:|--:|--:|--:|--:|
| rule derived (hits in 3 windows; possible) | 40; 35 | 50; 45 | 50; 45 | 50; 45 | 50; 45 | 50; 45 | 85; 80 |
| weakest identifying; strongest false (calibration) | 47; 20 | 60; 23 | 56; 25 | 51; 25 | 62; 25 | 58; 25 | 106; 42 |
| sweeps 2026-2029 (of 2,160) | 2,155 | 2,157 | 2,157 | 2,156 | 2,156 | 2,156 | 2,159 |
| half-bin (of 360); key lock (of 540) | 356; 537 | 358; 539 | 356; 539 | 357; 536 | 359; 536 | 358; 536 | 358; 537 |
| `robust` (of 2,600) | 1,742 | 1,810 | 1,780 | 1,742 | 1,770 | 1,788 | 1,816 |
| of it: high-pass; broadcast; blend 0 dB (of 80 each) | 21; 31; 22 | 27; 38; 23 | 24; 36; 22 | 19; 26; 19 | 23; 27; 21 | 20; 30; 27 | 21; 36; 25 |
| mixes' plays (of 154); seconds right | 133; 87.4% | 136; 89.4% | 136; 89.1% | 132; 87.3% | 133; 87.8% | 135; 89.5% | 137; 91.3% |
| scans (of 27) | 27 | 27 | 27 | 27 | 27 | 27 | 27 |
| **right** (ladder 5,170) | **4,950** | **5,027** | **4,995** | **4,950** | **4,981** | **5,000** | **5,034** |
| **wrong** | **0** | **0** | **0** | **0** | **0** | **0** | **0** |
| **related**: panel 1 + panel 2 (ladder 105) | **103 + 46 = 149** | **111 + 55 = 166** | **111 + 52 = 163** | **102 + 37 = 139** | **102 + 39 = 141** | **104 + 43 = 147** | **110 + 43 = 153** |
| right at a common 40 hits (not a rule; how much the rule took) | 4,950 | 5,107 | 5,082 | 5,023 | 5,056 | 5,077 | 5,264 |

- **The rule takes most of the gain.** Every variant raises its strongest false candidate (20 to 23-25 hits; the combination 42, a held-out Aphrodite record naming another, in 3 windows), so 0304's procedure raises the rule from 40 to 50 (85). At a common 40 the variants would answer 73-157 more queries (the combination 314); under their own rules 0-77 (84). The screening's gains in true hits (0340: +16% to +70%) come with more hits on false candidates too (for `query-dense` the strongest is the documented Clockwork remix), which the screening could not show.
- **Where they gain.** Mostly `robust` (up to +74) and the mixes' seconds; the low-octave damage the variants targeted moves little (high-pass 19-27 against 21; the ladder 80). No variant changes the scans, and none answers a needle skip.
- **Related versions.** The magnitude variants raise them by 14-17 queries (8 more on panel 1, 6-9 on panel 2); the neighbour lookups lower them by 8-10, mostly on panel 2 (7-9 fewer); `query-dense` by 2.
- **Precision.** No confident wrong answer on any panel with exact truth under any profile, and no held-out query confident.

**Conclusion.** Under R2, `neighbours-band` (4,981; 0; 141) and `query-dense` (5,000; 0; 147) meet the criterion; `magnitude-none` (166 related), `magnitude-only-12` (163) and the combination (5,034, 153 related) fail its third clause, and `neighbours-intervals` (4,950) its first. The gains are small, 0.6-1.0% of version 0's answers, because each variant's own calibration raises the rule by a quarter. Limits: one library of 262 tracks; the rule is derived from 84 recordings; the possible tier is mechanical (D5); the runs shared the machine.
