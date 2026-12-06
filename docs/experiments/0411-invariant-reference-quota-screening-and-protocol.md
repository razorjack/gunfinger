# 0411: a denser reference screened, and under the 262-track protocol

**Question** (brief 98, R0.1-R0.2 and R2.2, registered in `ab2eeef`). With version 1's query (no quota), how do reference quotas of 30, 40 and 60 triplets per second change the true hits per second of query under speed and damage, the index at 262 tracks, and, for 40 and 60 (R1's cut), the protocol's counts under each one's own rule by 0304's procedure?
**Method.** Build `work/bin/s98-b` (`8f63147`), FFmpeg 9.0.2, store `work/invariant/peaks-262`. `work/s98/screen.sh`: `event-survival --seed 2026 --files 24 --variants v0,query-dense,query-dense+quota-30,query-dense+quota-40,query-dense+quota-60` (0340's 24 recordings, renders, speeds and damages) and `invariant-stats --invariant-variant NAME` each; table `work/s98/screen_table.py`. `scripts/invariant-protocol.sh query-dense+quota-N work/s98/p-quota-N work/bin/s98-b 10` for 40 and 60 at once, beside the NAS runs and session 99 (tables `work/s98/p-quota-N/table.md`). Version 1's protocol is 0390's. Rests on the screening's **24 recordings**; the protocol's **at least 224 distinct recordings** (0321) and the shared panels' 22 recordings in 9 families.

| Quota (version 1's query) | 20 (version 1) | 30 | 40 | 60 |
|---|--:|--:|--:|--:|
| True hits/s: whole-bin; half-bin; key lock | 10.86; 7.89; 9.68 | +42%; +44%; +45% | +81%; +85%; +85% | +116%; +122%; +122% |
| True hits/s: high-pass; broadcast; blend 0 dB | 1.80; 2.06; 2.37 | +47%; +41%; +24% | +89%; +71%; +42% | +119%; +95%; +52% |
| Reference postings per second (index at 262 tracks) | 19.86 (19.0 MB) | 29.70 (27.4 MB) | 39.24 (35.5 MB) | 48.67 (43.6 MB) |
| Mean postings per query lookup | 44.4 | 66.6 | 88.4 | 111.6 |
| Rule derived: confident; possible (hits in 3 windows) | 50; 45 | not run | 100; 95 | 105; 100 |
| Calibration: weakest identifying; strongest false | 58; 25 (2.32 times) | | 208; 48 (4.33) | 236; 52 (4.54) |
| Sweeps 2026-2029 (2,160); half-bin (360); key lock (540) | 2,156; 358; 536 | | 2,160; 360; 540 | 2,160; 360; 540 |
| `robust` (2,600): all; high-pass; broadcast; blend (80 each) | 1,788; 20; 30; 27 | | 1,793; 21; 23; 22 | 1,825; 28; 28; 21 |
| Mixes' plays (154); seconds right | 135; 89.5% | | 138; 91.2% | 139; 91.6% |
| Scans (27) | 27 | | 27 | 27 |
| **Right**; **wrong**; **related** (panel 1 + 2, of 419) | **5,000; 0; 104 + 43 = 147** | | **5,018; 0; 77 + 10 = 87** | **5,051; 0; 80 + 11 = 91** |

- **True hits grow with the postings.** Two times the reference's postings (quota 40) give 1.8 times the true hits per second of clean query, 1.4-1.9 times under damage; 2.45 times (60) give 2.2 times. The share of reference triplets a query meets falls slowly (52.9%, 50.1%, 48.1%, 45.7%, whole-bin): the added triplets, of lower or equal energy, are met a little less often (the screening does not isolate the cause). The blend gains least.
- **The calibration's margin almost doubles.** The weakest identifying detection rises 3.6 times (58 to 208 hits, more than the postings; an inference, not traced: at quota 20 crowded seconds keep too few of the triplets a weak answer needs), the strongest false candidate (the Stakka remix of Clockwork under the original, 2 windows) 1.9 times, so 0304's procedure doubles the rule (100, 105) and the margin in hits goes from 2.32 to 4.33 and 4.54 times.
- **262 tracks.** Both answer every sweep, half-bin and key-lock query (version 1 missed 10), gain 3-4 mix plays and 5-37 `robust` queries, and name a related version with the played file left out on 87 and 91 queries against 147 (shared panel 2: 10 and 11 against 43; the ladder: 105). No confident wrong answer, no held-out query confident. Broadcast loses 7 and 2 queries against version 1: the doubled rule takes weak damaged answers.

**Conclusion.** Both candidates meet R2.2 (at least 4,990 right, none wrong, at most 152 related): quota 40 with 5,018, 0, 87; quota 60 with 5,051, 0, 91. Quota 60 exceeds R2.3's cap of 47 postings per second (48.67); quota 40 is within it. Quota 30 was screened only (R1, D5). Limits: one library of 262 tracks; the rule rests on 84 recordings; the protocols shared the machine.
