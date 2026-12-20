# 0852: UnmixDB window test: recall against phase, the causes of the misses, the absent control

**Question** (brief 141, step 2; reported beside 0850's registered comparisons, no bar). How does each rule's recall depend on where a short play falls against the 10 s grid, why does today's rule miss the plays it misses, and does anything get named when the played recording is not indexed?
**Material and method.** 0851's run and score (`work/s141/score.json`): 702 generated plays of 117 public recordings (UnmixDB's open half), each recording at one continuous phase (the play's start modulo 10 s, uniform). The figure's rows (each play's phase, what nine of the 26 rule settings found, its share of grid starts; every setting is in `score.json`) are `docs/experiments/data/0851-unmixdb-window-plays.json`.

**Recall by phase** (plays found, any overlap; 15 s plays lie in two windows of the first grid when the phase is under 5 s, and touch a third when it is 5 s or more):

| Plays (15 s rows: one per recording) | L 240 | L+S 240 | V3 200 |
|---|--:|--:|--:|
| 15 s cut, phase under 5 s (54) | 2 | 39 | 47 |
| 15 s cut, phase 5 s or more (63) | 51 | 51 | 59 |
| 15 s faded, phase under 5 s (54) | 2 | 18 | 44 |
| 15 s faded, phase 5 s or more (63) | 18 | 18 | 53 |
| 20 s, phase within 2 s of the grid (98 plays, 49 recordings) | 53 | 90 | 91 |
| 20 s, phase 2-8 s (136 plays, 68 recordings) | 117 | 120 | 125 |

By whole seconds of phase, L at 240 finds 0, 0, 0, 2 and 2 of the 15 s plays at phases 0-4 s (22, 22, 26, 22 and 16 plays) and 8, 20, 9, 16 and 16 at 5-9 s (28, 30, 14, 20, 34); at 20 s, 8 of 22 at phase 0 and all 28 at phase 5. L's recall depends on phase as the window condition predicts. For 15 s plays at phases under 5 s, the second grid raises cut plays from 2 to 39 of 54 and faded ones from 2 to 18 of 54; V3 at 200 finds 47 and 44.

**The share of grid starts** (0790's D5: today's rule at 240 on each play's saved hits within its span, exact over a continuous start; summed over plays): 15 s cut 43.8 of 117 plays with one grid, 87.6 with two; 15 s faded 17.2 and 34.5; 20 s cut 99.6 and 107.5; 20 s faded 70.4 and 104.3; 25 s 221.6 and 223.0 of 234. Over all 702: 452.6 with one grid, 556.8 with two (the search found 463 and 559).

**The causes of L's 239 misses** (registered (c)): placement 165, evidence 74, unknown 0. By cell, placement / evidence: 15 s cut 49 / 15, 15 s faded 68 / 29, 20 s cut 6 / 8, 20 s faded 39 / 11, 25 s cut 0 / 3, 25 s faded 3 / 8. By 0790's search conditions: too few windows (240 counted hits or more in under 3 windows) 166, too few hits 65, no saved hits 4, no candidate 4. The faded 15 s plays hold the most misses of weak evidence (29); their first and last 3 s are rendered faded, which plausibly lowers their hits, but the cause of each miss was not traced.

**The absent control** (each query against the 117 targets without its fold). Under every rule at 240 and at its matched threshold, no file is named on any of the 702 queries (0 query-file pairs). No detection on the held-out arm reaches 40 hits within reach, so no candidate there has saved hits; the strongest other file has 27 hits in 3 windows on the first grid and 32 with the second, against 240. On the present arm too, no file other than the target is named under any rule. UnmixDB documents no relatives, and none was named.

**Events and labelled seconds.** Every rule's events match its found plays one to one at an intersection over union of 0.30 or more (the counts equal the any-overlap counts), with no false event. Right labelled seconds of 14,040: L 9,349, L+S 10,872, L2r at 198 11,129, V3 at 200 12,045, W2 at 187 12,070, Z20 at 114 11,511; seconds outside the plays, all of them the target's events reaching past the play's labelled edges: 73, 78, 78, 81, 74 and 6.

**Conclusion.** With hard cuts, a 15 s play is found by today's rule almost only when it touches a third window (2 of 54 inside two windows, 51 of 63 otherwise); inside two windows the second grid recovers 39 of 54 cut plays and 18 of 54 faded ones, V3 at 200 47 and 44. On 702 held-out queries no file is named under any tested rule; UnmixDB documents no relative (0403 found one unjudged pair by one artist that may share material), so the absent arm cannot rank the rules' risk. Limits: generated plays, one seed, one speed; 14-34 plays per whole second of phase and length.
