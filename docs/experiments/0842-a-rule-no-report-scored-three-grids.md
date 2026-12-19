# 0842: a rule no saved report scored, from the bundle alone: three grids of windows every 10/3 s

**Question** (brief 143, step 5). Does the bundle carry a claim it was not built for? From the bundle alone, score a rule that no saved report scored, on the queries where timed evidence exists, and say where it cannot be scored and why. **Development reading of seen data, not registered and not a result for the publication**: the plays are 0712's, scored many times since session 129.
**Material.** Session 137's seen search of 0712's panel with `--ladder-evidence` (run `s137-seen` in the bundle of 0841): the 2,100 queries rendered again (150 present recordings; 900 brief plays of 15, 20 and 25 s between two passages of a left-out recording, cut or with 3 s crossfades, at -3%), both ladder grids searched (the first, and the product's shifted windows 5 s earlier), and for each candidate with 40 hits or more its hits with query frame and deviation (2,131 of 60,483 first-grid candidates).
**Rule.** T3: a file is named when one of its first-grid candidates, replayed on windows starting at 0, 10/3 or 20/3 s, holds 240 counted hits in 3 windows on one of them (the replay of 0790's L@g at three starts; session 137 replays the integer starts 0-9 and their union of 0 and 5, not this one). Scored by `evidence_bundle.py rule` (`work/s143/rule.json`), beside the searches' own decisions and two replays the bundle checks against them.

| Brief plays found (150 per cell) | L (search) | L@0 (replay) | L+S (both searches) | L@0 or L@5 (replay) | **T3 (replay)** |
|---|--:|--:|--:|--:|--:|
| 15 s cut / faded | 67 / 27 | 67 / 27 | 131 / 46 | 133 / 46 | **149 / 71** |
| 20 s cut / faded | 143 / 101 | 143 / 101 | 150 / 149 | 150 / 149 | **150 / 150** |
| 25 s cut / faded | 150 / 148 | 150 / 148 | 150 / 150 | 150 / 150 | **150 / 150** |
| all (900) | 636 | 636 | 776 | 778 | **820** |

- **The replay agrees with the searches.** L@0 replayed equals the first grid's search on all 900 plays (636, as 0712's L on the original renders), and L@0 or L@5 replayed differs from both searches (L+S) on 4 plays (778 against 776): the second search's own alignments, not its decision.
- **T3 against L@0 or L@5** (paired, 95% interval over the 150 recording clusters, 10,000 draws): **+4.7 points [+2.9, +6.4]**; only T3 finds 54 plays (48 recordings; 53 of them 15 s plays, 36 faded), only the two grids 12 (12 recordings, all 15 s: T3 has no grid at 5 s). Against the two searches (L+S): +4.9 [+3.1, +6.7], 55 against 11. Controls (intact 30 s): 150 of 150.
- **Wrong files** (timed candidates passing on any of the rule's grids, recording-file pairs, all arms): L@0 12 of class (f) on the relatives arm and 1 of (d1) on the present arm; L@0 or L@5 and T3 13 and 1. Nothing on the absent arm under any of the three.

**Where it cannot be scored, and why.**
- **The cost.** The rule's count of related versions named on the 419 shared queries, which 0760's matched comparison needs, cannot be read: session 137's timed evidence of the shared panels was incomplete when the bundle was written, and the saved runs of 0760 hold no timed hits. So T3 is not compared at an equal cost here; three grids may name more related versions, as the second grid named 4 more (0760).
- **Other runs.** No other run in the bundle has timed hits (the six NAS panels, the shared panels, 0712's original renders): the rule needs hits per window, which only session 137's evidence saves (0840).
- **Candidates without timed hits.** 58,352 of the 60,483 first-grid candidates have fewer than 40 hits collected within the reach, so none can reach 240 counted hits on any grid and no decision at 240 changes; none is clamped (an alignment whose hits could not be saved, whose count on another grid would be unknown). T3 is therefore a score on the retained, timed first-grid alignments. Candidates suppressed by the search itself are not in the evidence; the replay rescores the alignments each search kept (0790's D4 says the same).

**Conclusion.** The format carries a claim it was not built for: a reader with the bundle can score a three-grid rule, which finds 42 more brief plays than two grids on these seen plays, with no wrong file added on the absent arm, and can see that the cost in related versions, which a publication would need, is missing. Limits: seen plays of one panel, one speed, one partner per play; no cost; not registered.
