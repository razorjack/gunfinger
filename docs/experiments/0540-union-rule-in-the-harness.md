# 0540: the union "A58 or T3-44" as `--invariant-rule a58-or-t3-44`

**Question** (brief 112, steps 1 and 2; the acceptance test B1-B5 written in `edd9563` before any code). Built into the harness as an opt-in rule, does the union leave every report unchanged with the setting off, level each detection as `window_rule.py`'s `AT` at 44 does, and reproduce session 108's fresh totals (0486) exactly?
**Method.** Code in `f566d29` (core `confidence.rs`: `Counted`, `Union`, `InvariantRule`; the counted windows from the lines the search returns, at the profile's quota; reviewed by Codex `gpt-6.2-sol` at high effort, six findings taken, brief D4); build `work/bin/s112-a/` for B1-B2 and `s112-b` (with steps 3-4) for B4-B5. B1: version 1 without the setting, sweep 2074 and `robust` 2076 on session 108's panels, against the base build `work/bin/s106-final/` (`work/s112/identity-off.sh`). B2: session 108's fresh runs again under the union with `--chain-windows`, version 1 and `query-dense+quota-40`: sweeps 2074 and 2075 at 262 tracks and at NAS scale (`invariant-nas`), `robust` 2076, mixes 2077 (`work/s112/replay-262.sh`, `replay-nas.sh`, 03:47-06:03, every log ending `exit 0`), checked by `work/s112/b2.py`. B4-B5: `work/s112/b45.sh` on copies of the replay's mixes reports. Seen data only, no fresh seed. Rests on 0486's data: the sweeps' 140 files in **131 recording families**, `robust`'s 50 files (39 scoring families), the mixes' 128 files in **120 families**.

| Bar | Result | Holds |
|---|---|:-:|
| B1, setting off: sweep 2074, `robust` 2076 | equal to the base build's apart from timing fields | yes |
| B2a, detections | every chain file (12) equal to session 108's as a set of lines (the labels' work directory set aside; the order differs as jobs finish) | yes |
| B2b, levels | equal to `AT` at 44 on the chains: each of the sweeps' 71,158 detections (confident flag and `counted`); each mix play's level (the best of its detections) and each mix's count of confident wrong entries; each of `robust`'s 3,250 queries per profile (own confident, possible, wrong confident), whose reports list no detections | yes |
| B2c, sweeps right (v1; q40), 262 tracks | 540 + 532 = 1,072; 540 + 537 = 1,077 (0486: 1,072; 1,077) | yes |
| B2c, sweeps right, NAS scale | 540 + 537 = 1,077; 540 + 540 = 1,080 (0486: 1,077; 1,080) | yes |
| B2c, `robust` 2076 right; confident wrong | 1,797, 0; 1,815, 0 (0486: the same) | yes |
| B2c, mixes 2077: indexed plays; brief; wrong | 143, 63, 0; 145, 65, 0 (0486: the same) | yes |
| B2c, class (iii); class (ii) at NAS scale | 0; 16 and 18, from the equal chains (0486's `window_rule.py` table reproduces byte for byte, 0541) | yes |
| B3, unit tests | 57/58, 43/44, two counted windows, a gap, the floor 4h = q, quota 40, quota 33, the possible tier, no counted windows | yes |
| B4, `rescore` and `seconds` of the mixes reports under the union | `rescore`: no play's level changed (143 and 145 confident); `seconds` runs and names its rule `a58-or-t3-44` (its output is per second, not compared detection by detection) | yes, with `seconds` as stated |
| B5, refusals | a detection without `counted`, a report made under another rule or profile, `seconds` under another rule, `--min-span` and `calibrate --engine invariant` under the union: each refused with an error naming the cause | yes |

- **The union is reproduced exactly in the harness.** Its levels are the script's wherever the reports record them (per sweep detection, per mix play and wrong count, per `robust` query), and every 0486 total is met; no number moves.
- **With it off.** Step 1's code wrote sweep 2074 and `robust` 2076 equal to the base build's apart from timings, and no report under another rule writes `counted`; since step 3 invariant reports also record `invariant` (0541). The ladder's two regressions are run in step 9.
- **What reports record.** Under the union every invariant detection records `counted: {windows, hits}`; the report's `rule` names the union and its quota.

**Conclusion.** `--invariant-rule a58-or-t3-44` levels the invariant engine's detections as session 108's candidate statement and reproduces its fresh results exactly, with no change to reports made without it. It is opt-in; whether it becomes a default is the user's decision (decisions queue item 14), with its cost on related versions (0542). Limits: a replay of seen data, not a new test of the rule.
