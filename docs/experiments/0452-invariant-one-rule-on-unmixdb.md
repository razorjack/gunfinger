# 0452: the one rule (A58) on UnmixDB's open half (seen data)

**Question** (brief 102, step 4; U1 and U2 registered in `6de191d` at 07:21, during the fresh runs, the scoring reviewed and committed in `729d43c`; these reports were scored at 07:55, after the fresh runs ended). Does A58 carry over to other material: quota 40 finding at least as many whole plays as version 1 (U1), with no wrong entry (U2)? **Seen data**: both profiles have searched sets 044, 222 and 281 (0401, 0434); no rule was ever set on them, and neither stage one nor A58's derivation read them.
**Method.** No new search. `rule_candidates.py table work/s102/unmixdb.json A=58` (output `work/s102/unmixdb.txt`) on the saved reports: version 1's of 0401 (`work/s97/runs/dense`, made under 50) and quota 40's of 0434 without the wider range (`work/s100/unmix/q40-off`, under 100). A whole play (`unmixdb_tables.py`'s truth) is found when a detection of its file overlapping it passes; a wrong entry is a passing detection overlapping no play of its file. The script first checks that each profile's own rule reproduces 0401's and 0434's counts. 1,212 mixes, 3,573 whole plays of **117 distinct recordings** (0434).

| UnmixDB open half, whole plays of 3,573 | Version 1 | Quota 40 | Quota 40 minus version 1 |
|---|--:|--:|--:|
| Own 262-track rule (50; 100), reproduced | 2,789 | 2,644 | -145 |
| A58 (58; 116) | 2,734 (55 lost) | 2,567 (77 lost) | **-167 (U1 fails)** |
| Wrong entries: own rule; A58 | 0; 0 | 0; 0 | **U2 holds** |

- **U1 fails.** A58 raises both profiles' thresholds above their 262-track rules, so both lose plays (55 and 77, the plays whose best detection in 3 windows lies between the two thresholds), and quota 40 loses more: the gap grows from 145 to 167 plays.
- **U2 holds**: no detection overlapping no play of its file reaches A58 in either profile.
- **Why the quota's factor does not carry over** (an analysis after the registered result, not a bar). On the plays both profiles detect in 3 windows (2,977), quota 40's strongest detection holds a median 1.52 times version 1's hits (quartiles 1.36 and 1.71); on the fresh 262-track sweeps of 0451, 1.74 (1.60 and 1.90). A58 divides quota 40's hits by 2, more than its gain on either set of panels, and further from the gain on UnmixDB; the comparison does not isolate the cause (the material, or the 40 s excerpts' fewer event points per second, 0402). Under each profile's own rule, 176 plays are found by version 1 and missed by quota 40, 31 the other way.

**Conclusion.** A58 does not carry over to UnmixDB: no wrong entry, but quota 40 still finds fewer plays than version 1 (2,567 against 2,734), and both lose plays against their own 262-track rules. Scaling hits by the quota assumes the denser reference doubles a true answer's hits; on the panels measured it gives 1.74 times (fresh drum and bass sweeps) and 1.52 times here (medians over detections in 3 windows under both profiles), so the factor differs between material and a rule stated in quota-scaled hits penalises the denser reference. Limits: seen data; one public dataset of 117 recordings in paired variants; the ratio analysis was chosen after the result.
