# 0363: the confirmation pass on generated mixes and `robust`: brief plays and damage

**Question** (brief 94, step 4d; R5 registered in `93a43c3`, the rest described without a bar). Under 0360's rule (585 points in 3 windows), what does the pass do to the brief mix plays and damaged queries that only the ladder finds, and how many would a rule on the confirmed evidence without the 3-window condition (585 points in 2 windows or more) make confident, with how many wrong answers?
**Method.** Build `work/bin/s94-a` (`83645db`); `work/s94/protocol.sh` in `work/s94/p`: `mixes --seed 2026 --count 16` and `robust --seed 2026` with `--engine invariant --invariant-confirm --invariant-rule 585,580`, on the renders of session 93's version 0 protocol (`work/s93/p-v0`) and session 91's ladder (`work/s91/w`). The 2-window rule is applied by `work/s94/brief_plays.py` to the reports (a play's best detection; `robust`'s `best_hits` and `best_windows`; a wrong detection counts whatever its windows). Mixes: **130 distinct recordings** (107 indexed); `robust`: **50**.

| | Version 0, rule 40 | Pass, 585 in 3 windows | Pass, 585 in 2 windows | Ladder |
|---|--:|--:|--:|--:|
| Mix plays confident, of 154 indexed | 133 | 131 | **144** | 146 |
| The 14 plays only the ladder finds (20.9-37.5 s) | 0 | 0 | **12** | 14 |
| Mixes: confident wrong; held-out plays confident | 0; 0 | 0; 0 | 0; 0 (strongest other 68 points) | 0; 0 |
| `robust`: confident of 2,600 indexed | 1,742 | 1,740 | **1,863** | 1,937 |
| The 309 `robust` queries only the ladder finds | 0 | 59 | **140** | 309 |
| `robust`: confident wrong; strongest wrong | 0 | 0; 146 | 0; 146 | 0 |

- **Brief plays.** The 13 lost mix plays that have a detection hold 389-817 points in 2 windows under the pass; the 12 that pass 585 when 2 windows suffice hold 587-817 (Bad Company - The Pulse, 389, does not). The 14th (Synthesis VIP, 23.0 s) has no detection. Two plays version 0 makes confident fall just below the rule under it (Krust - Warhead, Ram Trilogy remix, 25.1 s: 571 points in 3 windows; Bad Company - Oxygen, 23.8 s: 532): the pass loses them, so the pass under 3 windows makes 131, not 133.
- **Needle skips**: 0 of 80 under version 0 and the pass (their hits lie in 2 windows, 0307), **71** without the window condition, against the ladder's 31. Speech inserts and voice-over reach 80 of 80 without it (70 and 66 with it), the telephone band 78 (69).
- **Where the pass loses to version 0**: equal-level blends and beatmatched mixes at 0 dB (13 and 10 against 22 and 20) and pink noise at 0 dB (2 against 12). A likely cause, not measured: a loud second source takes the tiles in which the played record's event points would lie, so fewer of the reference's points exist in the query to confirm. **Where it gains**: broadcast processing (42 against 31), echo (60 against 49), clipping (48 against 45), low-pass 800 Hz (68 against 63). High-pass 1 kHz moves from 21 to 23 (ladder 80).
- No panel here has a wrong answer at 585 points with 2 windows or more: the strongest detection of another recording holds 68 points in the mixes and 146 in `robust`, a quarter of the rule.

**Conclusion.** With the 3-window condition kept, the pass changes little on these panels (2 mix plays fewer, 2 `robust` queries fewer). Without it, the confirmed evidence makes 12 of the 14 brief plays only the ladder found confident, and 140 of `robust`'s 309 (29 of them needle skips; 71 of all 80 needle skips are confident without the window condition), with no wrong answer at 585 points. Version 0's strongest wrong detections here (15 in the mixes, 14 in `robust`) lie below its own rule as well, so these panels do not show that version 0 needed the window condition against wrong answers. That rule was not registered; it is a candidate, measured here on the data it would be judged on. Limits: one seed of mixes; the rule's threshold comes from 0360.
