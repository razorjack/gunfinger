# 0308: generated mixes and their seconds under the invariant engine's rule, beside the ladder

**Question** (brief 91, step 3e). In generated mixes with exact truth (plays of 20-60 s at drawn speeds, crossfades, bass swaps, cuts, held-out tracks), how many plays does the invariant engine name confidently, with how many wrong and what position error, which plays does only one engine find, and how many seconds are labelled right?
**Method.** Build `work/bin/s91-b` (commit `fc4d25f`), `work/s91/w`: `--engine invariant mixes --seed 2026 --count 16`, and the ladder with `work/bin/s91-start` (default matcher, both ladders) on the same 16 renders (the index of seed 2026's sweep: 212 files, its held-out clusters out); then `seconds` on each report (`--engine invariant seconds` reads only invariant mixes reports). 154 plays of indexed tracks and the held-out plays; **130 distinct recordings** play, 107 of them indexed. Rule 40 hits in 3 windows, possible 35. Tables `work/s91/tables.py mixes`; data `data/0308-invariant-mixes.json` (its position errors are signed). A fresh seed was not run (time; brief).

| 16 mixes, seed 2026 | Invariant | Ladder |
|---|--:|--:|
| Plays of indexed tracks: confident; possible; not found | 133; 19; 2 | 146; 8; 0 |
| Wrong confident; wrong possible | 0; 0 | 0; 1 |
| Held-out plays confident | 0 | 0 |
| Strongest detection matching no play | 15 hits, 2 windows | 64 hits, 5 windows |
| Position error of confident plays, absolute: median; largest | 0.0035 s; 0.029 s | 0.0007 s; 0.008 s |
| Seconds of indexed plays labelled right (of 5,142) | 4,494 (87.4%) | 4,907 (95.4%) |
| possible; unlabelled; mislabelled | 197; 451; 0 | 84; 150; 1 |

- **Plays only one engine finds.** The ladder alone: 14 plays, all of 20.9-37.5 s (Aphrodite - Wikki Wikki Plate, three Stakka & Skynet tracks of the Clockwork album, SKC - Recharger and its Black Sun Empire remix, Black Sun Empire - 1800 Contact, Neurotoxin, Moth's Sugar Crashing remix, Give It 2 Em, Bad Company - The Pulse, Phoenix, Dirty Dancing, the UDFR014 Synthesis VIP). Under the invariant engine each but the last has 37-224 hits in 2 windows, so it is possible, not confident; the ladder has 286-869 hits and 3 or 4 windows. The invariant engine alone: one play of 25.1 s, Krust - Warhead (Ram Trilogy remix) in mix 2, 142 hits in 3 windows, where the ladder has 372 hits in 2 windows (its other play of the track, in mix 4, both engines find).
- **Why.** Every one of the invariant engine's 21 plays below confident has hits in 2 windows (or none); 17 have 40 hits or more. Of the ladder's 8 possible plays, 7 have 2 windows. Short plays reach a third window less often under the invariant engine because its lines need 3 hits of one asset in a window and its hits are a quarter of the ladder's, so a play's partial first and last windows drop out (0302: its detections span fewer windows than the ladder's on 23 of 27 tracks).
- **Precision.** No wrong play, no held-out play confident; the invariant engine's strongest unmatched detection (15 hits) is a quarter of the ladder's (64, Neurotoxin), and it has no possible play that matches nothing (the ladder one).

**Conclusion.** On 107 indexed recordings in mixes, the invariant engine is as precise as the ladder and loses brief plays: 133 against 146 confident, 87% against 95% of the seconds, every loss a 20-38 s play with hits in 2 windows or no detection (and one such play is the other way round). The window condition, inherited from the ladder (design note O20-O22), costs it more because its lines are sparser at a play's ends. A minimum span (decisions queue item 1) or lines of fewer hits in edge windows would be the variants to test, under a null measured at the same time. Limits: one seed of 16 mixes; generated mixes from the 262-track corpus.
