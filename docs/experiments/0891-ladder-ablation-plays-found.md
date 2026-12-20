# 0891: what each part of the ladder buys: plays found

**Question.** With the ladder's final system fixed, how many plays does each part find that the system without it misses, on recordings none of the parts was tuned on? (Registered in 0890; brief 146.)

**Material.** Blocks 1 and 2 of the registered panels (seed 2460; block 3 not run, D11): 120 present recordings new to the query ledger, 14 conditions each (1,680 plays), searched on the saved NAS index (40,502 files indexed with the panels' 186 left out). All plays are generated: 30 s excerpts at -3% under damage, excerpts at their own speed, and plays of 15 and 30 s cut between passages of an unindexed recording. Build `s146-a`, registration commit `298cf571`, scored once by `work/s146/score.sh 1 2` (`work/s146/score.json`).

**Method.** Each arm is the default with one part removed (or, for the last two, added); `first-pass` and `hits-alone` at thresholds that name no more related versions than the default on the development material (178 and 241, 0890). A play is found when a file of its recording's cluster or a same-title file passes the arm's rule. Differences are paired by play; intervals are 95% from 10,000 resamplings of recordings.

**Plays found** (of 120 per condition; the turntable and key-lock speeds are the play's own):

| Condition | default | original | turntable | first-pass | hits-alone | second-grid | windows-5s |
|---|--:|--:|--:|--:|--:|--:|--:|
| control at speed 1.000 | 120 | 120 | 120 | 120 | 120 | 120 | 120 |
| control at -3%; turntable -8, -5, +6% (each) | 120 | 0 | 120 | 120 | 120 | 120 | 120 |
| turntable +2% | 120 | 2 | 120 | 120 | 120 | 120 | 120 |
| key lock -5% | 118 | 0 | 0 | 118 | 118 | 118 | 119 |
| key lock +2% | 120 | 17 | 17 | 119 | 120 | 120 | 120 |
| key lock +6% | 120 | 0 | 0 | 120 | 120 | 120 | 120 |
| pitch ride (+2% over 30 s) | 36 | 0 | 37 | 5 | 36 | 120 | 49 |
| pink noise, 0 dB SNR | 1 | 0 | 1 | 0 | 1 | 1 | 2 |
| beatmatched blend, -6 dB | 99 | 0 | 99 | 87 | 99 | 100 | 102 |
| 15 s play | 49 | 0 | 49 | 48 | 118 | 108 | 119 |
| 30 s play | 120 | 0 | 120 | 120 | 120 | 120 | 120 |
| all 14 (1,680) | 1,383 | 139 | 1,043 | 1,337 | 1,452 | 1,527 | 1,471 |

**Per part** (arm without the part minus arm with it; for additions, the default plus it minus the default; registered reading):

| Part | Compared | Conditions | Difference (points) | Only with / only without (recordings) | Reading |
|---|---|---|--:|---|---|
| speed search | original against turntable | all 14 | -53.8 [-54.8, -52.7] | 904 / 0 (120 / 0) | loses |
| key lock | turntable against default | key lock (3); all 14 | -94.7 [-96.7, -92.5]; -20.2 [-20.7, -19.7] | 341 / 0 (120 / 0) | loses |
| **second pass (primary)** | first-pass at 178 against default | all 14 | **-2.7 [-3.5, -2.0]** | 49 / 3 (44 / 3) | **loses** |
| 3 windows | hits-alone at 241 against default | all 14 | +4.1 [+3.5, +4.8] | 0 / 69 (0 / 69) | gains (the part costs plays) |
| second grid (added) | second-grid against default | 15 and 30 s plays | +24.6 [+20.0, +29.2] | 59 / 0 (59 / 0) | gains |
| windows every 5 s (added) | windows-5s against default | 15 and 30 s plays | +29.2 [+25.0, +33.8] | 70 / 0 (70 / 0) | gains |

**Where.** Over all 14 conditions the second grid adds 8.6 points [7.7, 9.5] and windows every 5 s 5.2 [4.5, 6.1]. Without the speed search a single rung finds the control at speed 1.000, 2 of 120 turntable plays at +2% and none at -3% or further (no speed between 0 and 2% was played); it and the turntable ladder also find 17 of 120 key-locked plays at +2% (a key-locked play 2% off keeps some pairs; not examined further). Key lock is lost wherever a play is key-locked by 5% or more. The plays found only with the second pass are under the pitch ride (36 against 5) and in the blend (99 against 87): where the speed changes within the play or a second record is mixed in. The window condition costs 69 of the 15 s plays and nothing elsewhere; each of them holds 241 hits or more in 2 windows in the default's search (a check added after the registration, D13). The second pass's 49 are 33 under the pitch ride, 13 in the blend and 3 elsewhere. Outside the short plays the second grid adds 84 plays under the pitch ride (120 against 36) and one blend. Wrong names beside each gain: 0892.

**Limits.** Generated plays, one genre, one collection; 120 recordings (blocks 1 and 2). Pink noise at 0 dB leaves 0 to 2 of 120 plays to every arm, so it measures nothing here. Wrong names and cost are in 0892.
