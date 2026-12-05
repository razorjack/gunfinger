# 0345: `neighbours-band` with `query-dense`, a labelled check outside the registration

**Question** (brief 93, D11; not registered, not recommendable). The two variants that met R2 in 0344 set different values of the design. Under the 262-track protocol, with the rule its own calibration set derives, does their pair answer more queries than either alone, and does it name fewer related versions?
**Method.** Chosen after 0343's data were read, and no fresh panel exists (the validation halves stay unsearched), so it informs the next step only. Build `work/bin/s93-a` (commit `d6db928`), FFmpeg 9.0.2, the store `work/invariant/peaks-262`. `scripts/invariant-protocol.sh neighbours-band+query-dense work/s93/p-check-band-dense work/bin/s93-a 12` (0341), table `work/s93/p-check-band-dense/table.md`; `work/s93/common_rule.py 40 ...` for the common rule. Rests on **at least 224 distinct recordings** (0321) and the shared panels' **22 recordings in 9 families**.

| | version 0 | `neighbours-band` | `query-dense` | pair |
|---|--:|--:|--:|--:|
| rule derived (hits in 3 windows; possible) | 40; 35 | 50; 45 | 50; 45 | 65; 60 |
| weakest identifying; strongest false (calibration) | 47; 20 | 62; 25 | 58; 25 | 81; 31 |
| sweeps 2026-2029 (of 2,160); half-bin (360); key lock (540) | 2,155; 356; 537 | 2,156; 359; 536 | 2,156; 358; 536 | 2,159; 359; 535 |
| `robust` (of 2,600); high-pass; broadcast; blend 0 dB (of 80 each) | 1,742; 21; 31; 22 | 1,770; 23; 27; 21 | 1,788; 20; 30; 27 | 1,781; 20; 26; 26 |
| mixes' plays (of 154); seconds right | 133; 87.4% | 133; 87.8% | 135; 89.5% | 134; 89.8% |
| **right** (ladder 5,170); **wrong** | **4,950; 0** | **4,981; 0** | **5,000; 0** | **4,995; 0** |
| **related**: panel 1 + panel 2 (ladder 105) | **103 + 46 = 149** | **102 + 39 = 141** | **104 + 43 = 147** | **99 + 33 = 132** |
| right at a common 40 hits (not a rule) | 4,950 | 5,056 | 5,077 | 5,153 |

- **The rule takes the pair's gain again.** Its strongest false candidate is the Clockwork remix in the Stakka scan (31 hits in 2 windows, at 1,223 s), so the rule is 65, and its 4,995 right answers fall between the two variants alone. At a common 40 it would answer 203 more than version 0, more than either alone (106, 127).
- **Related versions.** It names a related version on 132 of 419 queries with the played file left out, the fewest of any profile of this session (panel 2: 33 against 46; the ladder 6). Part of the drop is probably the higher rule (65 against 50); the related versions at a common rule were not counted.
- **Precision.** No confident wrong answer on any panel with exact truth, and no held-out query confident.

**Conclusion.** The pair meets R2's three clauses against version 0 (4,995; 0; 132), but it was chosen after the data were read, so it is a candidate for a later registration with a fresh panel, not a result. Against `query-dense` it trades 5 right answers for 15 fewer related versions. Limits: one library; the calibration set of 84 recordings sets its rule from one documented relation; the possible tier is mechanical (D5).
