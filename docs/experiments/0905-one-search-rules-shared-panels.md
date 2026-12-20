# 0905: three one-search rules on the shared passages at every offset of the window grid

**Question** (registered in 0904, part A, commit `2d7cd283`). Where two records share a passage, does each rule of one search (L2r: 240 hits in 3 windows on the first grid or on the grid 5 s later; W2: 240 first-grid hits in 2 windows; V3 at 242: 242 distinct hits in 3 windows of both grids, or today's rule) name more wrong versions than today's rule (L) over every offset at which a passage can start, by session 142's bars (0831)?

**Material and method.** Session 142's queries and renders (0830, linked): both shared panels' development halves (22 recordings in 9 families, **seen**; validation halves unsearched), each `alone` cut of 10, 20 and 30 s after 0-9 s of silence, 750 queries, 1,120 + 760 results over three indexes, at 262 tracks with the other library's 109 files. Build `s148-b`, `shared.sh` (`--window-rule shifted-240`; every report records the counts of all three rules), 04:52-05:01, six logs `exit 0`. **The first grid equals 142's on all 1,880 results**, and every reported level is the run rule's (checked by the scorer). Scored once per rule by `window_vote.py shared` (`work/s148/score-shared.sh`; `work/s148/scoring/shared-*.json`).

| First panel (1,120 results) | Wrong result-file pairs | Added / dropped vs L | Passage-file pairs | Passages wrong | True plays (of 660) | N1 | N2 | N3 (added within 22.4) |
|---|--:|--:|--:|--:|--:|:-:|:-:|:-:|
| L, today (142's first grid) | 169 | - | 20 | 18 | 388 | - | - | - |
| L+S, the second grid (0832) | 179 | 10 / 0 | 20 | 18 | 415 | holds | holds | holds |
| **L2r at 240** | **175** | 6 / 0 | 20 | 18 | 414 | **holds** | **holds** | **holds** |
| W2 at 240 | 204 | 35 / 0 | 24 | 22 | 573 | fails | holds | fails |
| V3 at 242, or L | 204 | 35 / 0 | 24 | 22 | 573 | fails | holds | fails |

**Second panel** (760 results): no wrong answer under any rule at any offset (L, L+S and the three rules: 0). True plays of 470: L 286, L+S 306, L2r 306, W2 and V3 at 242 389. All bars hold for every rule there.

**L2r.** Its 6 added pairs are among L+S's 10: Demolition Man - Fire (Rogue Unit VIP Remix) on fire-2's 20 s cut and Prizna feat. Demolition Man - Fire (Rogue Unit Remix) on fire-6's (699 and 794 hits, 2 first-grid windows, 3 on the later grid) and A. Pyro - Time Is Broken on pyro-2's 20 s cut (282), each at offset 0 in the two indexes that hold it; all related versions in passages L gets wrong at other offsets. L+S's 4 others (pyro-2 at offset 4 with the played recording left out, pyro-1 at offset 7) need the second search's own chain. True plays: 414 against L+S's 415 on the first panel, 306 against 306 on the second.

**W2 and V3 at 242.** The two rules give the same counts in every unit on both panels. Their 35 added pairs are related versions only (no file of role `other`, no blend partner: N2 holds), but they make 4 passages newly wrong: the 10 s cuts of fire-2 and fire-6 in the indexes with everything and with the played recording left out, where the related file holds 299-360 hits in 2 first-grid windows and 4 windows of both grids (a 10 s passage that does not start on a window border spans 2 windows of each grid). N1 fails, and N3 fails (35 against 22.4). They find 185 more true plays than L on the first panel and 103 on the second.

**Reading** (0904's rule). L2r at 240 passes all three bars on both panels, with 4 fewer wrong pairs than the second grid and one true play fewer. W2 at 240 and V3 at 242 do not pass: on shared material they name related versions on 10 s passages that neither today's rule nor the second grid names at any offset.

**Limits.** Seen panels; wrong answers on 4-6 scenarios of 2 families (Fire, Pyro); passages after digital silence, not plays in mixes; 262 tracks; counts on a fixed panel, no interval.
