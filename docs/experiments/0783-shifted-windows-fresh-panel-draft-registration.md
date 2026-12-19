# 0783: the product's shifted windows on a fresh NAS panel: draft registration (written, not run)

**Status.** A draft of 0763's step 2(b), written by session 136 for a later session; **not registered and not run**. No panel was drawn and no query searched. A session that runs it commits this file again as its registration, with the panel file, seed, build and scripts named and their SHA-256, before any scored search; it may change anything below until then, and says what and why.

**What is tested.** The product's option, `identify --shifted-windows` (ADR 0027): the ladder's default matcher (240 hits in 3 windows, unchanged) on two grids of 10 s windows, the second shifted by 5 s over the same peaks, merged by `search::merged_grids`. In the harness it is `--ladder-second-grid PATH --ladder-grid-shifted`, whose `second` holds exactly what the merge adds; `short_plays.py panel` scores L+2 as the first grid's confident files and `second`'s (session 136's review 2 checked that this is the product's set of confident files).

**Panel.** Drawn from the committed ledger at a seed no earlier session used (`short_plays.py draw` or its successor, with the session's own `exposed-NN.json`): at least **150 present**, **200 absent** and **40 relatives** recordings, all **new** to every earlier panel, blend partners included. Conditions: control (intact 30 s); plays of **12, 15, 20 and 25 s** between two passages of a left-out recording, joined by **cuts** and by crossfades of **3 s** and **8 s**; each at **-6, -3, 0 and +3%**; the play's phase uniform under one window. 13 conditions x 4 speeds per excerpt. Harness work needed first: `amid<n>s` conditions for 12 s and for 8 s crossfades (now 3 s only), and a pilot on seen recordings at the same conditions to size the bars.

**Systems.** L: the ladder's default matcher. L+S: the same with the shifted windows (the product's path). No threshold changes; both use one build.

**Primary comparison.** L+S against L on the present arm's brief plays, paired by query.

**Bars** (adapted from 0711; all must hold):
- **S1, gain**: brief plays right under L+S and not L at least half of 0712's rate for the ladder (141 of 900, so 7.8% of the panel's brief plays), and, from the pilot, at least half the pilot's rate at the new conditions, whichever is lower. **No present query right under L lost** (the merge never removes a confident first-grid play, so a loss is a bug).
- **S2, strangers**: no confident group (d) recording-file pair on the absent arm that L+S names and L does not.
- **S3**: group (d) recording-file pairs over all arms, L+S against L, added minus dropped at most **2**; both directions named, query-file pairs counted.
- **S4**: group (c) recording-file pairs, added minus dropped at most **2**.

**Reported beside, no bar.** Gains by length, join and speed, each with its recordings; the null's strongest detections on each grid (absent and relatives arms); search time per query for L and L+S (indicative on a shared machine); the trial verdict files' secondary reading where a proposed line touches a result. Every result names the distinct recordings it rests on.

**Not in this step.** The shared panels' validation halves (0763 step 2(a)), 0285's perturbation panel (2(c)) and real mixes with roles (2(d)) are separate registrations; the validation halves stay unsearched until one of them is committed.
