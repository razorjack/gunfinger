# 0451: one rule (A58) registered and run on fresh sweeps and mixes

**Question** (brief 102, step 3; A58 and bars F1-F4 frozen in `ca751fe`, committed at 07:20:02, before the first fresh render at 07:20:05; the scoring of fresh data reviewed and committed in `729d43c` at 07:25, before any fresh report was scored). Does one threshold of quota-scaled hits, 58 (version 1: 58 hits; quota 40: 116), in 3 windows, keep each configuration's right answers within the registered distance of its own rule with no confident detection of no known relation, on data no session has seen?
**Method.** Build `work/bin/s102-a/` (the code of `4466a07`). Sweep seeds 2042 and 2043 (D2: named in no document or report before) drawn by the ladder's 262-track sweep into `work/s102/panels/`; on the same renders version 1 (rule 50) and quota 40 (rule 100) at 262 tracks, and the ladder, version 1 (50) and quota 40 (128) at NAS scale with `invariant-nas` (`work/s102/fresh-262.sh`, `fresh-nas.sh`, 07:20-07:55, every log ending `exit 0`); generated mixes of seed 2044 (16 mixes) at 262 tracks for both profiles. Each run once; nothing changed after. `rule_candidates.py table work/s102/fresh.json A=58` (output `work/s102/fresh.txt`); classes with the fresh ladder reports as witness. Rests on **79 and 80 recordings** per sweep seed (60 indexed and 19-20 held out each; 136 files over both) and the mixes' **109 indexed recordings** (168 plays) with 22 held out (24 plays).

| Fresh data | v1 262 | q40 262 | v1 NAS | q40 NAS |
|---|--:|--:|--:|--:|
| Each configuration's own rule (hits); A58 in hits | 50; 58 | 100; 116 | 67 (and 50); 58 | 128; 116 |
| Right of 1,080 indexed: own rule; A58 | 1,076; 1,076 | 1,079; 1,079 | 1,078; 1,078 | 1,079; 1,079 |
| **Lost against each configuration's own rule**, 2042 / 2043 (F2, F3) | 0 / 0 | 0 / 0 | 0 / 0 (against 50: 0 / 0) | 0 / 0 |
| **Confident class (iii)**, both seeds (F1) | 0 | 0 | 0 | 0 |
| Confident class (ii) under A58 | 0 | 0 | 0 | 0 |
| Weakest right (hits, 3 windows), 2042 / 2043 | 89 / 72 | 178 / 152 | 69 / 72 | 178 / 167 |
| Strongest class (iii): any windows; in 3 windows | 18/2; 0 | 24/2; 0 | 52/2; 41 | 54/2; 31 |
| Mixes 2044, plays of 168: own rule; A58; **wrong (F4)** | 156; 155; **0** | 158; 156; **0** | | |

- **Every bar holds for both profiles.** F1: no confident class (iii) detection in eight sweep runs. F2: at NAS scale A58 lies below both NAS rules, so nothing is lost against them, and version 1 loses nothing against 50 on either seed (bar: at most 2). F3: no answer lost at 262 tracks (bar: at most 5). F4: the mixes lose 1 play (version 1) and 2 (quota 40) against each profile's own rule (bar: at most 3), with no wrong entry.
- **The plays lost** are the two weakest of their kind: `a1_clean_decibel` of Aphrodite's Project 2 in mix-01 (50 hits under version 1, 115 under quota 40, both just below A58) and `[AA] - Phoenix` in mix-00 under quota 40 (110). The harness's own counts agree with the script's under each profile's own rule (156 and 158 confident).
- **The fresh sweeps had no answer in the band A58 moves.** Their weakest right answers (69-89 hits for version 1, 152-178 for quota 40) lie above A58 at both sizes, and the strongest class (iii) detection in 3 windows (41 hits; 31 under quota 40, 15.5 scaled) below it; stage one lost its answers to A58 almost only in damaged `robust` queries (0450), which step 3 did not include. The sweeps test that A58 lets no class (iii) detection through at NAS scale; they say little about its cost at 262 tracks.
- Search times on a shared machine, indicative only: at NAS scale the ladder 4:19-6:25, version 1 3:35-3:45, quota 40 6:29-7:46 per seed (12 jobs).

**Conclusion.** A58 met its registration: on fresh sweep seeds at both sizes and fresh mixes, no confident detection of no known relation, no right answer lost against any configuration's own rule in the sweeps, and 1 and 2 mix plays lost with no wrong entry. The fresh sweeps held no right answer between A58 and either profile's own rule and no damaged query, so they did not test where A58 costs most: stage one's loss at 262 tracks (61 and 78 answers, mostly damaged queries) was not re-measured on fresh damage. Limits: two seeds and one set of mixes; 136 sweep files and 109 mix recordings; the classes are bookkeeping.
