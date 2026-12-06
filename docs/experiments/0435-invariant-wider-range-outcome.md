# 0435: the search over 0.80-1.30, the outcome by the registration

**Question** (brief 100, step 4; 0431). Does the opt-in search over 0.80-1.30 meet its registered bars, for version 1 and for quota 40, and what stays in the tree?
**Method.** The bars of 0431 (`docs/brief-100.md`, "The registration", committed in `992b819` before any scored run), read off 0432 (262 tracks), 0433 (NAS scale) and 0434 (UnmixDB, seen). Nothing was adjusted after a run. Counts rest on 195 recordings (R1 at 262), 79 and 80 for the seen NAS seeds 2031 and 2035, 80 for the fresh seed 2037 and 117 on UnmixDB.

| Bar | version 1 | holds | quota 40 | holds |
|---|---|:-:|---|:-:|
| R1a 262: right kept (3,060 indexed) | 3,050 = 3,050 | yes | 3,060 = 3,060 | yes |
| R1b 262: new confident other | 0 | yes | 0 | yes |
| R1a NAS (1,080 indexed) | 1,072 = 1,072 | yes | 1,079 = 1,079 | yes |
| R1b NAS: new confident other | 0 | yes | 1 (The Nine's Evol Intent VIP at -8%, 128 hits) | **no** |
| R2 N1: confident class (iii) | 0 | yes | 0 | yes |
| R2 N2: strongest class (iii), at most 1.10 times | 77 against 77 | yes | 105 against 105 | yes |
| R2 N3: per-query difference median at most 1, 99th percentile at most 10 | 0; 7 | yes | 0; 8 | yes |
| R3 O1 262: wrong answers | 0 | yes | 0 | yes |
| R3 O1 NAS: confident class (iii) | 0 (9 class ii, all The Nine's VIP) | yes | 0 (6, the same) | yes |
| R3 O2: at least 240 of 480 per playback, 262; NAS | 450, 414; 455, 417 | yes | 451, 430; 417, 374 | yes |
| R3 O3: at least 54 of 60 at -10% and +10%, per playback and size | 59-60 | yes | 59-60 | yes |
| R4 C1: NAS search with the option at most 1.5 times without | 2.97 against 2.06 s, 1.44 | yes | 7.97 against 4.19 s, 1.90 | **no** |
| R5 U1: no play within 8% lost | 0 lost of 2,775 | yes | 0 lost of 2,631 | yes |
| R5 U2: no confident wrong entry | 0 | yes | 0 | yes |

- **Version 1 meets its registration.** The option stays in the tree, opt-in (`--invariant-speeds 0.80..1.30`). Making it the default would need a new profile version (or a changed version 1 whose ladder-range form stays reproducible by name), the design text and report directories that follow, and the user's decision (decisions queue item 13). Inside the old range it keeps every confident answer on 5,520 seen queries (detection lists below the rule changed on 595); past it, it answers 94-95% of turntable and 86-87% of key-locked queries on the fresh seed and 57 of 208 UnmixDB plays (14 before; Panako 40-42).
- **Quota 40 fails it** on two bars at NAS scale: R1b by one detection, and C1, its search taking 1.90 times as long with the option. The detection is a related recording with a verdict of `different`, confident on the same query at every other speed with and without the option; its alignment lies 0.4% past the old range's end, so it is what a wider range does to a related recording whose speed differs a little from the played file's, not a detection without a known relation. By the standing rule a failed bar ends the variant as registered: quota 40 with the wider range is not recommended from this run.
- **What the papers left open, and what we chose.** Neither paper states a search range; the time factor each hit implies (2014, §2.6) chooses the slopes and the ladder's robust slope test fits them, so a range costs the lines it fits (1.21-1.75 times the search at 262 tracks, 1.44-1.90 at NAS scale), not a lookup per rung (the ladder: 3.81 times on 302 rungs).

**Conclusion.** With one analysis and one lookup per hash, the invariant engine reaches 0.80-1.30 for 1.21 times the search time at 262 tracks and 1.44 times at NAS scale (version 1), where the ladder would try three times its rungs. Version 1 keeps every confident answer inside the old range, does not raise the strongest detection without a known relation, and answers most of the fresh sweep's queries past it; the option stays opt-in, recommended for version 1. Limits: one fresh seed; seen data for UnmixDB; times on a shared machine.
