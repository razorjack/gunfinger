# 0682: the pair against R at the NAS collection's size, registered result: every bar holds

**Question.** 0681, run once and scored once: the pair (P2, R's rule A80 or T72 in hits) and pooled-3 (P3, A81 or T73) against R on new recordings.
**Method.** Panel `s126-panel-seed-2260` (SHA-256 `1a4a150d...`): 200 present, 300 absent and 23 relatives clusters never used, 5,753 queries per system, the same renders (`work/s126/panel/`), every system's index of the whole collection less 375 files (40,048 collection and 265 corpus files; equal audits and record sets). Build `s126-a`; the searches ran 04:01-05:16. `pooled_refined.py score --registered` (`work/s126/score.sh`; output `work/s126/score/registered.txt`, `.json`), primary reading on the frozen snapshot. The secondary reading with the trial verdicts and same titles of 2026-12-17 (`secondary.txt`) gives the same counts everywhere: no proposed line touches a result.

| Condition (present, 200 each) | R | P2 (+ -) | P3 (+ -) | P2 against P3 (+ -) |
|---|---|---|---|---|
| clean -3.31%, clean +3% | 200, 200 | 200, 200 | 200, 200 | 0 |
| high-pass 1 kHz | 82 | **157 (+75 -0)** | 130 (+50 -2) | +27 -0 |
| bass kill 26 dB | 199 | 200 (+1) | 200 (+1) | 0 |
| broadcast | 105 | 122 (+19 -2) | 106 (+7 -6) | +17 -1 |
| clipping 12 dB | 125 | 145 (+22 -2) | 133 (+12 -4) | +15 -3 |
| blend 0 dB | 70 | 83 (+15 -2) | 76 (+7 -1) | +10 -3 |
| blend -6 dB | 165 | 181 (+17 -1) | 169 (+5 -1) | +12 -0 |
| pink noise 6 dB | 159 | 166 (+10 -3) | 162 (+3 -0) | +7 -3 |
| key lock -5%, +5% | 199, 200 | 200, 200 | 200, 200 | 0 |
| **present, 2,200** | **1,704** | **1,854 (+160 -10)** | 1,776 (+86 -14) | +88 -10 |

- **P2's bars:** B1 other damage net +74, interval [55, 92] (67 clusters up, 7 down): holds. B2 high-pass +75 of 200 (needed 10), [62, 88]: holds. B3 clean and key lock +1: holds. B4 group (d) recording-file pairs on the absent and relatives arms 14 to 14, +1 -1: holds. B5 group (c) 0 and 0: holds. B6 no stranger added: holds. Overall +150 present queries [124, 175], 110 clusters up and 6 down.
- **P3's bars:** B1 +23 [8, 37] (32 up, 11 down), B2 +48 [36, 61], B3 +1, B4 +1 -1, B5 0, B6 none: all hold; +72 overall [51, 93].
- **Errors in both directions** (distinct recording-file pairs; query-file pairs in brackets). Absent arm: R, P2 and P3 each name the same 2 group (d) pairs, both unclustered copies or versions of one title (Smith Inc. - Jungle, .m4a against .opus; Q Project - Champion Sound, DLR 2016 Remix against Jungle Refix) (11 query-file pairs each; the query-file pairs change by +2 -2 for P2 and +1 -1 for P3). Relatives arm: 12 pairs each; P2 and P3 add one pair: the query played **Brian McKnight - Stay Or Let It Go (Danny Byrd Drum & Bass Mix)** (its cluster is named after r_and_b_vs_d_and_b - volume 1, catalogue RBDB 001) and the candidates name **Danny Byrd - Should I Stay Or Should I Go (RBDB 001)**, on broadcast and clipping at 73-82 hits; the only new confident group (d) pair, for the user's ear; both drop Adam F - Circles (7" Edit) against Circles Revisited (R: key lock, 133 hits). Query-file pairs: R 56, P2 54 (+3 -5), P3 57 (+5 -4). Present arm, another recording: R names Odd Man Out - Musical Dis against Sumone - Edge Of The Solar System on key lock +5% (74 hits, no record or common name) and both candidates drop it; the Sumone file against its unclustered twin stays in all three, by query-file pairs R 3, P2 4, P3 5 on that arm. Group (c): none on any arm. The relatives arm's stranger by name, DJ Die - Reincarnated (The Remix) against Wishing On A Star (Urban Shakedown Full Vocal Mix), is the blend partner's measured relative and is named by all three.
- **Recordings:** 200 present clusters carry the answers; B4 and B5 rest on 323 negative clusters, of which 23 are relatives (under 30: that arm is inconclusive by the registration); B6 on the 300 absent clusters.
- **Blends:** the renderer found no beat match for 26 excerpts in each blend condition (22 queries on the present arm and 30 on the absent arm in all; `panel-render.log`, `partner not beatmatched`) and mixed them as rendered; the registered conditions are kept as they are.

**Conclusion.** The pair met every registered bar against the research base on new recordings at the collection's size: +150 present answers (6.8 points), all but one under damage (one under key lock), half under the high-pass, with no new recording-file pair on the absent arm and one new unresolved relative pair balanced by one dropped. Pooled-3 alone also met every bar, with half the pair's gain; P2 answered 78 more queries than P3 under their frozen rules (A80/T72 against A81/T73; no refinement-only arm was run, so the interaction is not measured). Limits: 30 s excerpts at one damaged speed; one seed; 23 relatives.

**Note (2026-12-17, session 132, 0741 and 0743; appended at the merge by session 133).** This comparison of two front ends at R's rule stands (0680 matched them). Against the ladder, P2 raised to near the ladder's count of related versions on the shared panels (k +25: 102 named, the ladder 105 at 240) answers 1,875 `robust` queries at 262 tracks against the ladder's 1,937 (-2.4 points [-4.5, -0.3]); at its own rule +0.7.
