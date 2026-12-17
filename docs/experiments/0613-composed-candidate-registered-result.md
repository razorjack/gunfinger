# 0613: the composed candidate on new recordings at NAS scale: K4 fails on one pooled pair

**Question** (brief 119, step 4; registered in 0611). Does C (quota 40, A40 or T3-36, pooling across one break) hold K1-K5 against B (quota 40, the union) on 485 new recordings, beside the ladder?
**Method.** As registered: renders made before any search (6,790, build `s119-m1`, 05:36-06:14); `panel.sh` searched them once with build `s119-reg` from 06:30 (after session 121's store build restarted, as the orchestrator asked), quota 40 and version 1 alongside (49:30 and 32:54 wall, 11.5 and 6.6 GB, exit 0), and the ladder on the present arm from 07:03, after version 1, beside the end of quota 40's run (33:34 wall, 5.0 GB, exit 0); shared machine, times indicative. Scored by `score.sh`, unchanged (`work/s119/score-panel.json`, `.txt`).

| Present arm (150 each) | C | B | P | R | V | Vp | L |
|---|--:|--:|--:|--:|--:|--:|--:|
| `control` | 150 | 150 | 150 | 150 | 150 | 150 | 150 |
| `pitch-ride-2pct` | 150 | 150 | 150 | 150 | 149 | 149 | 48 |
| `key-lock+5pct` | 150 | 150 | 150 | 150 | 150 | 150 | 150 |
| `pink-noise-snr-0db` | 19 | 14 | 14 | 19 | 39 | 39 | 1 |
| `beatmatched-0db` | 61 | 52 | 52 | 61 | 71 | 71 | 50 |
| `beatmatched--6db` | 132 | 127 | 127 | 132 | 128 | 128 | 120 |
| `high-pass-1khz` | 84 | 65 | 65 | 84 | 52 | 52 | 150 |
| `bass-kill-26db` | 149 | 149 | 149 | 149 | 142 | 142 | 150 |
| `clipping-12db` | 112 | 98 | 98 | 112 | 109 | 109 | 90 |
| `broadcast` | 93 | 76 | 76 | 93 | 87 | 87 | 129 |
| `needle-skip-2s` | 146 | 0 | 146 | 0 | 0 | 139 | 55 |
| `skip+2s-at9s` | 59 | 59 | 59 | 59 | 42 | 42 | 150 |
| `cue+64b-at15s` | 142 | 2 | 142 | 2 | 1 | 132 | 46 |
| `loop8bx2-at15s` | 133 | 5 | 133 | 5 | 6 | 122 | 105 |
| All | 1,580 | 1,097 | 1,511 | 1,166 | 1,126 | 1,512 | 1,394 |

- Absent arm (4,200 queries): no system is right on any query, as expected. Queries naming a group (d) file: C 6, B 4, P 5, R 5, V 6, Vp 9 (query-file pairs 10, 7, 8, 9, 8, 11). Relatives arm (490 queries): queries naming a (c) or (d) file: C 108, B 77, P 98, R 87, V 79, Vp 100. C against B: 483 query gains across all 150 clusters, 0 losses. The gains are 146 on the midpoint needle skip, 140 on the cue jump and 128 on the loop, all 414 through pooling; the other 69 come from the rule (+19 high-pass, +17 broadcast, +14 clipping, +9 and +5 on the blends, +5 noise). C against version 1: 498 gained and 44 lost, of which 21 on noise at 0 dB, 12 on the blend at 0 dB, 6 on broadcast and 3 on clipping.

| Bar, C against B | Value | |
|---|---|---|
| K1a midpoint needle skip right on 90 of 150 or more | 146/150 | holds |
| K1b 10 points or more above the ladder there | 146 against 55: +60.7 | holds |
| K1c `cue+64b-at15s`; `loop8bx2-at15s`: +30 or more | +140; +128 | holds |
| K1d C - P on the five damaged conditions: +33 or more | +52 | holds |
| K2 nothing lost; control at least B's | 0 lost; 150 against 150 | holds |
| K3 no new absent-arm pair without a record | 0 (3 new there, all recorded) | holds |
| **K4** no new group (d) recording-file pair without a record, not inherited | **1** | **fails** |
| K5 new relatives' query-file pairs, at most 96 | 45 | holds |
| Strict count: every new (c) or (d) query-file pair | 46 | reported |

- **K4's pair**: on the relatives arm, played Concord Dawn - Morning Light, named Concord Dawn - Morning Light (ChaseR Bootleg) on `loop8bx2-at15s` (excerpt 478), by pooling. This is a new query-file detection of a recording-file pair that B already names: B, R and V name the same bootleg on the same recording's blend at -6 dB. The failure stands as registered, for C and P alike. A second reading, which the registration's wording ("recording-file pair ... that B does not") also allows, compares recording-file pairs directly, and under it K4 counts no pair. The pair is listed for listening. The pooled play has 106.5 scaled hits against a setting of 79, and its first side alone has 90. Session 86's measured pairs do not link the two clusters, and the ladder did not search the relatives arm (D3), so the pair has no record. No verdict exists. P fails K4 on the same pair. Its other bars hold, with K5 at 30 against an allowance of 50. **The other new pairs not inherited all have a record** (two recording-file pairs on three queries): Krust - Kloakin Devices named Kloakin Device (Vocal Mix) (absent arm, cue jump, pooling); Jenna G - Rising named Artificial Intelligence - Rise (relatives arm, key lock and pitch ride, rule). The rest of C's 46 are inherited: 42 query-file pairs on 18 recording-file pairs, among them Champa B (Untitled Roller and Haunted Spaces, both named as Handle Of Reality; the second is group (c)), Ice Minus - Frostbite named three copies of Decoder - Red Box, E-Z Rollers - Walk This Land (two edits), Krust - Freak Show (two other uploads) and Universal Project - Jackhammer (two uploads). **Against the ladder** (present arm, 2,100 queries): C 1,580 right, L 1,394. The three midpoint breaks carry the total (+215); without them C trails by 29, and the same 2 s skip at 15 s and at 9 s gives each engine 205 of 300. The conditions and their weights are this panel's choice, so the total says nothing about ordinary mixes. C right where L is not on 425, L where C is not on 239 (91 skips at 9 s, 66 high-pass, 40 broadcast). Predictions met on **10 of 14** conditions. The four misses all favour C: ahead rather than level on the blend at -6 dB (+12 queries) and the loop (+28), level rather than behind on the bass kill (-1), and ahead rather than behind on clipping (+22). L named a group (d) file on 6 present-arm queries, C on 13.

**Conclusion.** C fails its registration on K4 by one pair, from pooling: a bootleg of the played record with no record of shared audio, so C is not the candidate as registered (under the second reading, which collapses conditions, the pair is not new). Every other bar holds. Each change keeps its gain on new recordings: pooling answers 146, 142 and 133 of 150 skips, cue jumps and loops (B 0, 2, 5), and the rule adds 69 damaged answers with no loss. R (the rule alone) adds no pair without a record. Limits: one panel, one excerpt length; the ladder searched only the present arm, so no relatives-arm pair has a ladder record. **Note (2026-12-17, session 132, 0741).** At an equal count of related versions named on the shared panels (the ladder at 131 hits, R at its rule), R against the ladder on this panel goes from -10.9 to -17.7 points: the ride (+54.7) and noise (+6.0) stay with R, while clipping and both blends (+14.7, +8.0, +7.3 at own rules) reverse to -16.0, -5.3 and -12.7; with R raised to the ladder's count instead they are level (+1.3, +4.7, +2.0, intervals including zero).
