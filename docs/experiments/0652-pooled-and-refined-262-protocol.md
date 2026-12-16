# 0652: refined places with pooled steps at 262 tracks: the protocol, cut to the time

**Question** (brief 123, step 3; Q1-Q4 registered in `docs/brief-123.md`, commit `5e25e68`). At quota 40, does the pair answer more than pooled-3 alone, with no new error in either direction, under the union (primary) and under A40 or T3-36?
**Method.** Build `s123-b`, session 121's seeds and panels: sweeps 2212 and 2213 (sweep and half-bin speeds), `robust` 2214, mixes 2215, `--chain-windows`, union. Under a load near 90 the queue was cut (brief D10-D14): the pair ran `robust`, mixes and sweep 2212 at both speed sets; pooled-3's and the base's union runs are session 121's (`s121-c`), whose sweeps this build reproduces exactly (D14); refined's 262-track arm was not run. Scoring `data/0652-score262.py` (reviewed, brief D8): union replayed from the chains (equal to the harness's levels on every query), A40 or T3-36 from the same chains; session 96's classes with the ladder's sweeps as witness. `robust` rests on **2,600 indexed queries of 40 recordings**, changes on 25 of them.

| Under the union (confidently right) | base | pooled-3 | pair | pair against pooled-3 |
|---|--:|--:|--:|---|
| `robust` 2214, of 2,600 | 1,827 | 1,880 | **1,904** | +34, -10 |
| mixes 2215, indexed plays of 152 | 133 | 134 | 135 | +2, -1 |
| sweep 2212 at the half-bin speeds, of 360 | 360 | 360 | 360 | none |
| sweep 2212 at the sweep speeds, of 540 | 540 | 540 | 540 | none |
| confident wrong; class (iii); group (c) and (d) pairs | 0; 0; 0, 0 | 0; 0; 0, 0 | 0; 0; 0, 0 | none added, none dropped |

- **Bars.** Q1 fails for want of room: every arm answers all 360 half-bin queries of sweep 2212 (and the base and pooled-3 all of 2213's), so no arm can gain one; the sweeps at 262 tracks cannot show refinement's half-bin effect, which the screening carries (0651). Q2 holds (`robust` +24, mixes +1, sweep 2212 at the sweep speeds 540 and 540). Q3 holds: no confident detection of another file in any pair run. Q4 holds: no unresolved file pair added or dropped (0 and 0).
- **Where the robust gain lies.** At speed 0.95 (5.33 bins of shift, a third of a bin off the grid) the pair gains 27 and loses 5 against pooled-3; at 1.03 (3.07 bins, nearly whole) 7 and 5 (`data/0652-robust-by-condition.txt`). By condition: broadcast +6, the high-pass +7 -1, clipping +4 -2, low-pass at 800 Hz +3, echo +3 -2; no condition loses more than one answer net. Pooled-3 against the base: +64 -11, 29 of the gains under the high-pass.
- **Under A40 or T3-36** the pair answers 1,964 `robust` queries (60 more than under the union) and the same mixes and sweeps, with no confident wrong answer; pooled-3's and the base's `robust` have no chains here, so the rule is not compared on them.
- **Related versions named.** No query in the pair's runs names a recorded relative confidently (group (c) 0); the shared panels were not run (D10), so the related-version count of 0470's bar is not measured for the pair.
- **Strangers** (0641's procedure, reported only): the strongest unrecorded detection in the pair's runs reaches 6.0 scaled hits in 3 windows (A; a Spinor query on an Aquasky remix, windows 6, 3 and 3 hits) and no T3 (no three windows of 5 scaled hits). The union's 58 and 44 and A40T36's 40 and 36 are far above; nothing is derived.

**Conclusion.** At 262 tracks the pair answers 24 more `robust` queries than pooled-3 under the union (+34, -10; 77 more than the base), most at the speed whose shift falls between bins, one more mix play and the same sweeps, and makes no error in either direction. The registered Q1 failed because the half-bin sweeps leave no room. Limits: a cut protocol (no refined arm, no seed 2213 for the pair, no shared panels; this build's own pooled-3 half-bin sweep 2212 equals session 121's); 262 tracks; pooled-3's and the base's union numbers from session 121's identical build.
