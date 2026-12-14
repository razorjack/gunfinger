# 0481: rules on the windows against A58, on seen data (stage one)

**Question** (brief 105, step 3). With hits per window known, does a rule on the windows, with one setting for version 1 and quota 40 at 262 tracks and at NAS scale, keep detections with no known relation out at a lower total than A58's, and make brief plays and answers on 2 strong windows confident without a wrong answer?
**Method.** `scripts/analysis/window_rule.py table work/s105/stage1.json` (output `work/s105/stage1.txt`) on the reruns of 0480; settings derived pooled by the brief's procedure over session 102's calibration sets; evaluation on the 262-track protocol (sweeps 2026-2029, half-bin, key lock, `robust`, generated mixes of seed 2026, three scans, the shared panels' development halves with the played file left out) and on the NAS sweeps 2026 and 2031-2036 with version 1's scans. Classes: session 96's. A play is brief under 40 s. Rests on the protocol's **at least 224 distinct recordings** (shared panels 22 in 9 families; the mixes' 107 indexed recordings) and at NAS scale the seven overlapping sweep panels (167, 129, 80 and 76 distinct recordings) and the scans' 40 tracks.

| Setting (scaled hits) | Strongest class (iii), statistic | Weakest identifying |
|---|---|--:|
| W3 = 8 (collision) | 9: Fresh & Vegas - Meekon, windows 14, 9, 9 (v1 NAS) | 8 |
| T3 = 38 (collision) | 33: Terminal Outkasts - Deadlock, windows 11, 8, 14, 4 (v1 NAS) | 43 |
| W2 = 17 (collision) | 36: Bad Company - Bullet Time (Maldini VIP) [CUT], windows 41, 36 over 19.1 s (v1 NAS) | 8 |

| Rule | v1 262: right (lost; gained) against 50 / against A58; wrong | q40 262: the same against 100 / A58 | Shared queries naming a related version (v1; q40) | Mix plays, brief of 65 / 68 (v1; q40) | v1 NAS: right (lost; gained) against 67 / A58; class iii; ii | q40 NAS: against 128 / A58; iii; ii |
|---|---|---|--:|--:|---|---|
| own rule | 5,000; 0 | 5,018; 0 | 147; 87 | 135, 65; 138, 68 | 3,803; 0; 59 | 3,778; 0; 61 |
| A58 | 4,939 (61; 0) / -; 0 | 4,940 (78; 0) / -; 0 | 120; 65 | 135, 65; 138, 68 | 3,808 (0; 5) / -; 0; 69 | 3,778 (0; 0) / -; 0; 65 |
| W3, 8 | 5,028 (67; 95) / (55; 144); 0 | 5,056 (62; 100) / (53; 169); 0 | 166; 149 | 129, 59; 129, 59 | 3,810 (0; 7) / (0; 2); **2**; 78 | 3,778; 0; 71 |
| **T3, 38** | **5,070 (20; 90) / (16; 147); 0** | **5,083 (20; 85) / (18; 161); 0** | 170; 167 | 133, 63; 131, 61 | **3,810 (0; 7) / (0; 2); 0**; 82 | **3,778; 0**; 76 |
| W2, 17 | 5,036 (42; 78) / (16; 113); 0 | 5,011 (39; 32) / (14; 85); 0 | 144; 55 | 141, 71; 143, 73 | 3,817 (0; 14) / (1; 10); **12**; 82 | 3,780 (0; 2) / (0; 2); **3**; 70 |
| U (T3 or W2) | 5,144 (4; 148) / (1; 206); 0 | 5,127 (1; 110) / (1; 188); 0 | 191; 177 | 142, 72; 143, 73 | 3,820; **12**; 91 | 3,780; **3**; 76 |

- **T3 beats A58 on seen data and is the only candidate that does.** At a total of 38 scaled hits over 3 windows of at least 5 each, no wrong answer, no confident class (iii) detection and no confident wrong `robust` detection in any configuration; against A58 it gains 147 and 161 answers at 262 tracks, almost all damaged `robust` queries (137 and 158; echo, pink noise at 0 dB, clipping, blends, broadcast) and 9 and 2 sweep queries, and 2 at NAS scale; it loses 16 and 18 (`robust` 13 and 11: speech inserts, voice-over; mix plays 3 and 7). Against each configuration's own rule it loses 20 and 20 at 262 tracks and nothing at NAS scale.
- **Every derivation collided**, each on version 1 at NAS scale; T3's margin over its strongest class (iii) is 1.15 times (38 against 33).
- **The rules on 2 windows tested here are not safe at NAS scale.** The detection of no known relation at the top (77 hits) has two strong windows, 41 and 36, over 19.1 s: as strong as brief right answers, so W2 and U make 12 (version 1) and 3 (quota 40) class (iii) detections confident. On the 262-track panels W2 alone would gain brief plays (71 and 73 of 65 and 68 under A58) and needle skips (7 and 9 of 0) with no wrong answer.
- **T3's costs**: more related versions named (shared panels 170 and 167 queries against A58's 120 and 65; class ii at NAS 82 and 76 against 69 and 65), mix plays whose third window is thin, and no gain on brief plays or needle skips, which stay in 2 windows.

**Conclusion.** One rule on the windows lowers the total without letting detections of no known relation through on seen data: T3, 38 scaled hits over at least 3 windows that each hold 5, gains 1.5-1.7% of the 262-track protocol's answers over A58 (damaged queries) at the price of a few mix plays and more related versions named. Brief plays and answers on 2 strong windows cannot be made confident this way at NAS scale: a detection of no known relation holds two windows as strong as theirs. T3 goes to stage two alone (brief, "The registration"). Limits: seen data; one collision sets every setting; scan tracks compared through their credited detection only.
