# 0380: the confirmation pass as a revised candidate: its rule and registration

**Question** (brief 95, step 1). Session 94's confirmation pass failed one bar (0362, R2), and its data suggested two changes read off after the fact: a share of eligible points confirmed of 0.5 or more (0364) and a rule that accepts 2 windows (0363). What exact candidate do session 94's saved reports give, and what must it do on panels no invariant-engine run has searched?
**Method.** No new run. From `docs/experiments/data/0360-confirmed-calibration.txt` (the calibration set's margin report with the pass, 84 distinct recordings) and 0363-0364. Frozen in `docs/brief-95.md` and committed in `f3a66d8` before any fresh panel was rendered; coded in `7020743` (`--invariant-accept`, `confirm::ACCEPTED_RULE`, `Check::meets_share`; reviewed). Fresh panels by brief 95 D1: sweep seeds 2031 and 2032 (seed 2030 was smoke-tested in session 94, brief 94 D5), generated mixes and `robust` of seed 2031.

| | Session 94 (R1) | The candidate (brief 95) |
|---|---|---|
| Statistic | confirmed points less the decoys' median chance, over the chain | unchanged |
| Threshold | 585 (0304's procedure: twice 291, rounded up) | 585: every false candidate of the set already has 2 windows, so the 2-window form gives the same; the weakest identifying stays 768 |
| Windows | 3 or more | **2 or more**, as the first pass counts them |
| Share of eligible points confirmed | none | **at least 0.5, over the chain** (summed confirmed over summed eligible; 0364's quantity) |
| Entry to the pass | 10 first-pass hits | unchanged |
| Possible tier | 580 (brief 94, D8) | none (starts at 585) |

- A detection that fails the share is left out of the answer under `--invariant-accept`, as one below 10 first-pass hits is; `confirmations.jsonl` keeps it (brief 95, D4).
- The threshold was not lowered to what the share would allow: restricting 0304's false candidates to shares of 0.5 or more would give a lower rule, chosen after seeing the shares.

**The registration** (brief 95, B1-B4), on F1 (sweeps 2031 and 2032 at 262 tracks), F2 (the same at NAS scale), F3 (mixes of seed 2031) and F4 (`robust` of seed 2031, if time allows), beside version 0 under 0304's rule (40 hits in 3 windows) and the ladder:

| Bar | What it tests | Expected |
|---|---|---|
| B1: no confident detection of an unrelated recording (a pair in one cluster or with a same-title judgment aside), each other one named | the share against related material (0364), and that 2 windows add no wrong answer (0363) | none |
| B2: at NAS scale, confident detections of another recording at most the ladder's on the same queries | the share where session 94 failed: related recordings at NAS scale (0362) | at most the ladder's |
| B3: on each panel, confident right answers at least version 0's, none of its lost | that the share costs no play and 585 is not too high | equal or a few more; F4 at risk on 0 dB blends and pink noise (0363) |
| B4: on F3, more mix plays confident than version 0, the new ones named | 2 windows for brief plays (0363) | about 8-12 more of about 150 |

**Conclusion.** The candidate is session 94's pass with a share condition of 0.5 over the chain, 2 windows, the same threshold of 585, the same entry bound and no possible tier. Each choice is fixed from data session 94 saved; none uses a fresh panel. Limits: the threshold still rests on one documented relation (the Stakka remix of Clockwork, 0360); the share threshold was read off 22 recordings in 9 families (0364).
