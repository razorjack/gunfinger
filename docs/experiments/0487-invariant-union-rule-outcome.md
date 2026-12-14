# 0487: the outcome of session 108, "A58 or T3-44", with UnmixDB's open half

**Question** (brief 108, steps 3 and 4). By the registration (0485), is the union of A58 and T3-44 a candidate statement of the invariant engine's rule, and does it carry over to UnmixDB's open half? **UnmixDB is seen data**: both profiles have searched sets 044, 222 and 281 (0401, 0434, 0452, 0483).
**Method.** The fresh runs of 0486. UnmixDB from session 105's saved reports and chain lines (equal to the saved reports of 0401 and 0434 apart from timings, 0483), no rerun: `window_rule.py table work/s108/unmixdb-seen.json T3=44` (session 105's configuration, not marked fresh; output `work/s108/unmixdb-seen.txt`; run at 06:30, brief D5). A whole play is found when a detection of its file overlapping it passes; a wrong entry is a passing detection overlapping no play of its file. Rests on the fresh sweeps' **131 recording families**, `robust`'s **39 scoring families**, the mixes' **120 families** (0486), and UnmixDB's 1,212 mixes, 3,573 whole plays of **117 distinct recordings**.

| UnmixDB open half, whole plays of 3,573 (seen) | Version 1 | Quota 40 |
|---|--:|--:|
| Own 262-track rule (50; 100) | 2,789 | 2,644 |
| A58 | 2,734 | 2,567 |
| T3-38 alone (0483) | 2,846 (10 of A58's lost) | 2,702 (40 lost) |
| T3-44 alone | 2,818 (10 lost) | 2,654 (40 lost) |
| **A58 or T3-44** (gained; lost against A58) | **2,828 (94; 0)** | **2,694 (127; 0)** |
| Wrong entries under every rule above | 0 | 0 |

| Bar (0485) | Version 1 | Quota 40 | Holds |
|---|---|---|:-:|
| U1, the null (sweeps 262 and NAS, mixes, `robust`) | 0; 0; 0; 0 | 0; 0; 0; 0 | yes |
| U2, A58's answers lost | 0 everywhere | 0 everywhere | yes |
| U3, `robust` over A58 (bar +40) | +83 | +112 | yes |
| U4, related detections newly confident | none | 2 (The Nine (Evol Intent VIP), NAS scale) | reported |

- **The union meets its registration.** Every bar holds for both profiles on fresh data (0486), so by the registration "A58 or T3-44" is the candidate statement of the rule in place of A58 alone (`docs/calibration.md`). The engine's default rule does not change.
- **UnmixDB (seen) agrees.** No wrong entry, and 94 and 127 more whole plays than A58 with none lost. The union finds 18 and 8 fewer plays than T3-38 alone (2,828 against 2,846; 2,694 against 2,702), since its setting is higher, and 39 and 50 more than each profile's own rule. Quota 40 still finds fewer whole plays than version 1 (gap 134).
- **What it gains, and what it does not.** All of its gains are damaged or blended audio (fresh `robust` +83 and +112, UnmixDB +94 and +127). The fresh sweeps and generated mixes give exactly A58's answers, brief plays included (63 and 65 of 84). On UnmixDB (seen) it makes 55 and 79 more brief plays confident (1,583 against 1,528; 1,513 against 1,434). Both clauses need 3 windows, so it keeps none of session 103's 2-window answers.
- **Its limits.** The margin rests on one observed jump of the strongest detection of no known relation (33 to 38); on the fresh sweeps that maximum was 27, so this run did not test the margin hard. One fresh seed per panel kind and two for the sweeps; one collection and one public dataset. At NAS scale quota 40 names a VIP of the played title confidently twice more than A58 (class (ii)).
- **What building it as an opt-in rule would take.** `Evidence` (`confidence.rs`) holds only `hits` and `windows`, and `Rule` a hit count, so the confidence check cannot see the windows. The core already has each chain's hits per window (`invariant::search_traced`). An opt-in rule would carry the counted windows' number and sum (floor quota / 4 hits) into the invariant search's evidence and add a rule form "scaled total over 3 windows, or counted sum" chosen by a harness flag beside `--invariant-rule`, with tests and a check that reports are unchanged under the default. That is more than a few lines, so it was not built.

**Conclusion.** "A58 or T3-44" (T3 fixed in advance at ceil(38 x 38 / 33) = 44 from the strongest detection of no known relation seen) met every bar on fresh data for both profiles and both sizes: no detection of no known relation confident, no answer of A58's lost, +83 and +112 damaged `robust` answers. It is recorded as the candidate statement of the rule in place of A58 alone; adopting it would need the windows in the engine's evidence, an ADR if the product used this engine, and the user's decision.
