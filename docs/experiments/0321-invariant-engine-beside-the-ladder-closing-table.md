# 0321: version 0 of the invariant engine beside the ladder, every panel of session 91

**Question** (brief 91, step 4). Per panel, both engines side by side under their own rules, and what each finds that the other misses.
**Method.** No new run: the reports of 0304-0309 and 0320 (builds `s91-a`, `s91-b`, `s91-start`; `work/s91/`). Invariant rule 40 hits in 3 windows, possible 35 (0304); the ladder's default (240 in 3 windows, possible 60, both ladders). **At least 224 distinct recordings** over the panels: the sweep draws of seeds 2026-2029, the mixes' 130 and the scans' 27 give 224 after merging duplicate clusters (`robust`'s 50 are seed 2026's), and the shared panels' NAS files add more.

| Panel | Invariant | Ladder | Only the invariant engine | Only the ladder |
|---|--:|--:|---|---|
| Sweep 2026 (calibration; 0304) | 540/540 | 540/540 | - | - |
| Sweeps 2027-2029 (0305) | 1,615/1,620 | 1,620/1,620 | - | 5: 4 with hits in 2 windows, 1 at 34 hits |
| Half-bin speeds (0306) | 356/360 | 360/360 | - | 4: 3 in 2 windows, 1 at 34 hits |
| Key lock (0306) | 537/540 | 540/540 | - (it needs no second ladder) | 3, all in 2 windows |
| `robust`, 3,250 queries (0307) | 1,742 | 1,937 | 114: pitch ride 56, blends 29, pink noise at 0 dB 12 | 309: high-pass 59, telephone and speech 38, broadcast 35, equal blends 32, needle skips 31, echo 30 |
| Mixes, 154 plays (0308) | 133 confident, 19 possible | 146, 8 | 1 (Krust - Warhead, Ram Trilogy remix, 25 s) | 14, all 20.9-37.5 s: 13 in 2 windows, 1 not detected |
| Seconds labelled right (0308) | 87.4% | 95.4% | | |
| Stakka; 2003; Nocny (0304, 0309) | 11/11; 7/7; 9/9 | the same | - | - |
| Shared 1, played file left out: queries flagged, of 250 (0320) | 105 | 109 | flags more often with Dozer 2, Fire 1 and 3-5, Sonar 2 | Pyro 2 (12 against 0), Pyro 1 (10 against 7), Sonar 1 (5 against 2) |
| Shared 2, the same, of 169 (0320) | 46 | 7 | Star Trails and its remix, We R The Ones VIP and remix (43), the Fracture edit (3) | Phantom 2018 (7) |

- **Wrong answers.** None confident on an unrelated recording in any panel under either engine, and no held-out query confident. The strongest false detection of the invariant engine in the sweeps is 28 hits in 2 windows (0305); the ladder's are versions sharing material (the Clockwork remix near 100, Aphrodite - Fanfare's Dubstyle 61), and 64 in the mixes. Versions are different: with the played file left out, the invariant engine names a remix, VIP or edit confidently on 149 of 419 shared-panel queries, the ladder on 105, because its rule (a sixth of the ladder's) sits below what strong relations keep (up to 0.47 of the ladder's hits).
- **What the invariant engine misses**, by cause: hits in 2 windows only (13 of the 14 lost mix plays, the other undetected; 10 of the 12 sweep, half-bin and key-lock misses; every needle skip), and the low octaves (high-pass 1 kHz, broadcast processing, the telephone band; Nocny's identifying hits a median 0.23 of the ladder's).
- **What the ladder misses**: speed that changes within a play (the pitch ride, 80 against 24), loud noise, and one brief play whose windows fall better for the invariant engine. Under key lock both find nearly everything (537 and 540 of 540), the ladder with its key-locked second ladder.
- **Evidence.** The invariant engine's identifying hits are 0.1-0.4 of the ladder's on real mixes and about a quarter in the sweeps, on 0.27 times the postings (0300). Its margin over its own calibration set is 2.35 times against 6.75.

**Conclusion.** At 262 tracks version 0 is as precise as the ladder against unrelated recordings and finds less: about 96% of the ladder's confident answers over the panels with exact truth (4,950 against 5,170), gaining under speed rides and noise, losing brief plays and low-octave damage. Against versions that share material it is less precise where the relation is strong (shared panel 2). The two causes of its losses order session 93's variants, and each variant's run includes the shared panels (session notes, "Session 91"). Limits: one library of 262 tracks; synthetic damage and generated mixes; one mixes seed.
