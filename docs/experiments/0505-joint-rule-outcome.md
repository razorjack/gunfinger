# 0505: the joint rule of the two engines, the outcome by the registration

**Question** (brief 107, step 5; registration in `60eb519`). Did the joint rule J meet its bars, what stays in the tree, and what would a product use of it need?
**Method.** The bars of 0502, read off 0503 (fresh panels: **134 files, 131 recording clusters** in the sweeps, 99 files in the mixes' indexed plays, 50 files in `robust`); UnmixDB (0504, **117 distinct recordings**, seen, no bar) beside. Nothing was changed after a run.

| Bar | Panels | Number | Held |
|---|---|---|---|
| J1: no confident class (iii), no wrong entry | all eight | strongest class (iii) 86 pairs (L = 576); 0 wrong entries as the registration defines them (mixes, `robust`; the sweep scorer's 9 wrong answers on NAS 2090 are the VIP, class (ii), counted under J2) | yes |
| J2: class (ii) no more often than the ladder alone | all eight | 9 against the ladder's 9 (NAS 2090, The Nine's Evol Intent VIP, all through clause A); 0 elsewhere | yes |
| J3: right answers at least the better engine's | all eight | 262: 540, 540, 475, 475, 146 plays, 2,131; NAS: 540, 476 | yes |
| J4: each wide panel +10 of 480 over the invariant engine | 262 2090, 2091; NAS 2091 | +23, +21, +16 | yes |
| J5: count no slower than the invariant search per query | the six sweeps | 262: 0.037-0.061 s against 0.059-0.107 s; NAS: 0.19-0.20 s against 7.5-7.9 s | yes |

**Outcome: J met; the code stays, opt-in** (`--ladder-count`, `invariant::ladder_count`, `ea5c9ec`). The ladder's search, rule, stores and outputs, the product and the invariant engine's default profile and rule are unchanged, and so is every output with the flag off (0500, the final checks). Nothing for a product use was built.

**What it showed.** The ladder's own evidence, counted where the invariant engine aligns a recording, carries the ladder's specificity past its rungs: on fresh turntable plays past 8% (-20% to +30%) the pair answers 475 of 480 at 262 tracks and 476 at NAS scale (invariant engine 452-460, ladder 0-20), and no detection of a recording absent from the query's audio reaches 0.63 of L (the strongest is The Nine's VIP, 361 pairs; a blend's partner, which is in the audio, reaches 464). In the inside sweeps and the mixes it answers what the ladder answers; in `robust` B adds 19 under the pitch ride of 2%.

**Limits, measured.** UnmixDB's plays hold about half the pairs of a drum and bass query (median 515 against 777-1,030), so the pair finds 2,379 of 3,573 whole plays there against the invariant engine's 2,832 (0504): L is in absolute pairs. Under key lock past 8% the ladder's analysis keeps fewer pairs, and the clause answers 29 of the invariant engine's 414 on seen data (0501; not claimed). Under the pitch ride of 2%, loud noise and blends the invariant engine alone answers more than the pair (0503). The count's own limits stand (0500: a chain's windows that zigzag by more than 12 frames about its line, an offset chosen by raw coincidences).

**What a product use would need** (a list, for the user's decision; nothing built):
1. The invariant engine in the product: its store and index beside the ladder's (at NAS scale its run peaked at 6.1-6.2 GiB against the ladder's 4.5-4.6 GiB), its search on every query (7.5-7.9 s per 30-second NAS query at nice 15 under load, against the count's 0.2 s), and the ladder's store kept readable by record.
2. A place in `identify` for the second engine: on every query, or only on the stretches the ladder leaves without a confident answer (cheaper; past 8% that is most of a play). Then the rule in the product's confidence code: clause B as a second route to confident, its report of speed past 8%, and the order of the two engines' detections on one stretch (the ladder's first, B's where the ladder is not confident).
3. A decision on the possible tier: the pair has none of its own, so a play that B misses past 8% stays unreported unless the invariant engine's own tier is shown.
4. L for other material: a rule relative to a query's pairs, or a calibration on mixes such as UnmixDB, registered and tested before use; key lock past 8% left out or measured with its own count.
5. The user's listening: the plays that clause B alone would make confident in real mixes, and The Nine's VIP, whose relation the verdicts give as `different` (agents write no verdicts).
6. The product's regressions, and a test evaluation only when the user decides one (the held-out set stays untouched until then).
7. An ADR beside ADR 0026 for the product's use of both engines: the two stores of one library and their cost, the order of the searches and the rule.
