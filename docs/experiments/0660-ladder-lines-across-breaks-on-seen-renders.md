# 0660: the ladder's lines across a break, and its pooled rule's total, on seen renders

**Question** (brief 124, steps 1-2). Do the ladder's lines before chaining hold both sides of a break, does the trace leave its detections unchanged, and how strong do other files' pairs get under session 116's constraints with the ladder's amounts (D4)?
**Method.** Build `s124-a` (this branch before the review's fixes, which change no search code), the ladder's default matcher with `--ladder-lines` on session 119's renders (**seen**: 485 recordings in 485 clusters, 150 present, 300 absent, 35 relatives; at -3%): `needle-skip-2s` (2 s forward at 15 s), `cue+64b-at15s` and `loop8bx2-at15s` (1,455 queries, 32 min), then the 485 controls (17 min; shared machine, load average 90-290, times indicative); logs end `exit 0`. `matched_pooling.py seen` (reviewed): lines of 20 hits or more, sides of 80 hits, 3 windows, the total left open; a file is new to its recording unless the ladder names it on that excerpt's control. `work/s124/seen/seen.json`.

| Present arm (150 each) | L right | Played file's pair passes (sides 80) | of them where L misses | weakest passing total |
|---|--:|--:|--:|--:|
| control | 150 | 0 (no pair: no break) | 0 | - |
| needle skip +2 s at 15 s | 55 | 91 | 90 | 322 hits |
| cue +64 beats at 15 s | 46 | 101 | 101 | 397 |
| loop of 8 beats twice at 15 s | 105 | 41 | 40 | 297 |

- **Identity.** On all 600 present-arm queries the traced run's detections (file, hits, windows, confidence, speed, in order) equal session 119's untraced run of the same renders (build `s119-reg`), and every record of the lines file names the report's detections.
- **The null.** No pair of a file new to its recording passes every condition but the total, on any arm (sides of 80 hits): the derived total is therefore the scale's floor, **240 hits**. The strongest weaker side of such a file's pair stopped at the side test holds 58.7 hits (relatives arm, 9 pairs; absent arm 1 pair, 57.7). Pairs that pass every other condition belong to files the ladder names on the same excerpt's control only (other uploads and edits of the played record: up to 304 hits on the present arm, 261 on the absent arm, 459 on relatives).
- **Where pooling stops the played file.** No pair of two-window segments on 57 midpoint skips, 48 cue jumps and 109 loops, of which 3, 2 and 5 are queries the ladder misses (on the loop the ladder's own chain usually answers, 105). The pairs that pass hold 297 to 840 hits, median about 600.

**Conclusion.** The ladder's first-pass lines hold both sides of a midpoint break: with pooling the ladder answers 145 of these 150 skips, as the invariant engine with pooling answers 146 of the same 150 (0613, C), and the trace changes no detection. The rule for the registration (D4): lines of 20 hits, sides of 80, **total 240** in at least 3 windows, with session 116's constraints. The null gives the total no margin above the floor to measure (no stranger reached it); its sides came within 22 hits of 80. Limits: seen recordings, one speed, breaks at 15 s only.
