# 0892: what each part of the ladder costs: wrong names and CPU time

**Question.** For each arm of 0890, how many wrong files does it name, and how much CPU time does its search take? (Plays found: 0891.)

**Material.** Blocks 1 and 2 of 0890's panels: the present arm (120 recordings, 1,680 queries), the absent arm (80 recordings new to the ledger, 320 queries: control, turntable -5%, key lock +2%, 15 s play) and the relatives arm (28 **seen** recordings with indexed relatives, 112 queries, the same 4 conditions). Groups by the frozen snapshot (0890). `work/s146/score.json`.

**Wrong names** (recording-file pairs, query-file pairs in brackets):

| Arm | Present arm, (c) and (d) | Absent arm, (c) and (d) | Relatives arm (c) | Relatives arm (d) | of which relatives by the draw | relatives of the surroundings |
|---|--:|--:|--:|--:|--:|--:|
| default | 0 | 0 | 0 | 14 (38) | 13 | 0 |
| original | 0 | 0 | 0 | 1 (1) | 1 | 0 |
| turntable | 0 | 0 | 0 | 13 (27) | 13 | 0 |
| first-pass at 178 | 0 | 0 | 0 | 15 (38) | 14 | 0 |
| hits-alone at 241 | 0 | 0 | 0 | 16 (44) | 13 | 2 |
| second-grid | 0 | 0 | 0 | 14 (40) | 13 | 0 |
| windows-5s at 200 | 0 | 0 | 0 | 20 (57) | 16 | 2 |

No arm names a file of group (c) or (d) on a present or absent query; with none in 80 absent recordings the share per recording is below about 3.75% (rule of three), which bounds but does not show a rule's protection. By condition group (recording-file pairs of group (d)), the second grid names 3 on the short plays against the default's 1, hits alone 7 and windows every 5 s 9. Every wrong name is on the seen relatives, and 13 of the default's 14 are relatives by the draw: files sharing a measured passage with the played recording (session 86), which the frozen verdicts do not document, so they stay in group (d). Several are probably other copies of the played recording (the same file name in two folders, the same title in two formats); they are listed for the user in the notes "Session 146". The default's 14th is a bootleg of the played title. Hits alone adds two pairs, both relatives of the recording heard around a 15 s play (its surroundings; a column added after the registration, D13). On the development panels (419 queries) the related versions named are: default 105, first-pass 104, hits-alone 105 (both matched, 0890), second grid 108 and V3 108 (0790); the original and turntable arms were not searched there.

**CPU time** (user and system seconds per minute of query audio; indicative on a shared machine):

| Run | Alternating series (block 1's left-out file, 216 queries, 108 min of audio, 10 jobs, A B C C B A, after the registered runs) | Registered runs (blocks 1 and 2, 2,112 queries, 1,088 min, 5 jobs beside the other block and other sessions) |
|---|--:|--:|
| default | 7.54, 7.53 | not run alone |
| default with both grids' evidence | not run | 25.7 |
| first-pass | 7.59, 7.49 | 12.4 |
| turntable | 4.31, 4.28 | 7.1 |
| original | not run | 0.69 |

In the alternating series, on block 1's left-out workload only, the second pass costs nothing measurable (first-pass and default within 1%), and dropping the key-locked rungs saves 43% (0018 measured 1.57 times for adding them). One rung takes about 6% of the first-pass arm's CPU in the registered runs; how much of that is the index's load and decoding the logs do not say. The two series differ in workload, job count and load, so only ratios within one series compare. The second grid's product cost is 1.80 times the default's elapsed search time and 1.76 times its CPU at NAS scale (0812, first pass shared); windows every 5 s and hits alone are decisions on the default's search, not measured as product code.

**Limits.** The protection of a rule shows only where something wrong comes near it: here nothing does on the 80 absent recordings, and the relatives arm is seen and mostly undocumented. The costs are CPU time of whole runs, including the index's set-up (4 to 11 s elapsed per run) and decoding.
