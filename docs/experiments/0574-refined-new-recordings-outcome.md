# 0574: refined event points on new recordings, the outcome

**Question** (brief 115, step 4; registration 0571). With every registered bar run, does `refined` enter session 119's candidate, at which quota, or does it leave the tree?
**Method.** No new run: 0570 (the restore), 0572 (the primary under the union at quota 40, and S1), 0573 (quota 20, counts). Rests on 200 present and 300 absent new recordings in 500 clusters; S1 on the shared panels' 22 recordings in nine families (seen).

| Bar (under U, quota 40) | Result | Holds |
|---|---|:-:|
| P1 damaged: net at least 36, sign test p <= 0.05 | +97; 84 clusters up, 14 down; p = 1e-13 (nominal) | yes |
| P2 clean: candidate at least base | 400 = 400 | yes |
| A1 new confident unresolved query-file pairs: 0 | **8** (the base: 10 the candidate does not make) | **no** |
| A2 related pairs over the base: at most 2 | 0 | yes |
| S1 shared halves, related named: at most 129 | 117 (base 124) | yes |

- **The variant ends.** One registered bar failed, so `refined` is not in session 119's candidate at either quota, and its code left the tree (`fae87cb`, the reverse of `3c66ca3`, reviewed by Codex `gpt-6.2-sol`); the crates equal master's apart from the panel's `broadcast`. No default changes.
- **What it shows.** Refined places raise answers, not only hits, on recordings never used: +97 damaged answers at quota 40 and +83 at quota 20, almost all at the half-bin speed (+91 and +74; +5 and +10 at +3%, the rest on key lock), with no clean answer lost and no related version named at either density. It is the gain 0442 predicted, at the collection's size.
- **A defect of the registration.** A1 is one-sided: it counts the unresolved pairs the candidate adds and not those it drops. Here the candidate adds 8 and drops 10 query-file pairs; it makes 8 distinct unresolved file pairs against the base's 10, and 64 such detections against 66, and none of its 8 added pairs is a relation the base lacks (an Archive VIP, a halftime edit of Dead Limit, an extended mix of Energy, all also reported by the base on other queries). Two systems with the same error rate that differ by chance on weak relatives would each fail A1 against the other. The bar came from the session's file and was applied as registered; the failure stands. A next registration should compare unresolved distinct file pairs, or queries, in both directions, and bar only pairs with no record of shared audio.
- **What would reopen it.** Session 121 confirmed another change of the same front end, pooled-3 (0631-0633, branch `s121-upper-octaves`: event points depend on where the 8 ms grid falls, most in the top octave, and pooling the largest of three analyses per step over every bin cures most of it, with 48.8% more true hits per second under the high-pass). It acts on the time grid's phase, refinement on places at half-bin speeds: different errors, so the two together are the question worth a new registration, with an A1 of the form above. A store holding refined places could serve both readings if the whole step and bin are the same; that is a question of the store's format, not measured here.

**Conclusion.** `refined` failed 0571's A1 on 500 new recordings and left the tree; the other four bars held, the damaged gain clearly (+97 under the union, +83 at quota 20). The bar is one-sided, a defect to fix in the next registration, not a reason to read this one as a pass. The refined stores are kept for a joint registration with pooled-3 (decisions queue item 12).
