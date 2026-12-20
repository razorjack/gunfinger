# 0795: short plays and the window grid: session 137's outcome

**Question** (brief 137). With the ladder's evidence held fixed, are short plays lost to the placement of the 10 s windows, and does the second grid of windows beat rules of fewer windows that name as many related versions?

**Paragraph for publication** (claim 2; 147 words).

> With the ladder's evidence held fixed, most short plays are lost to the placement of the 10 s windows, not to too few matching hits. Of the generated plays today's rule misses, 77% (1,225 of 1,582) hold 240 matching hits in fewer than 3 windows, and 98.5% [97.4, 99.6] of the plays a second grid of windows rescues are rescued by its second decision on the first search's unchanged evidence. At an equal count of related versions named, a rule pooling both grids' windows on one search finds 22 points more plays of 11-25 s than the second grid (registered; 4,000 new plays, 400 recordings), mostly of 11 and 15 s; the second decision alone, on one search, nearly matches the second grid. On recordings absent from the index, the pooled rule names files sharing no artist or title with them that the second grid does not.

**Sources.** 0790 (registration), 0791 (seen plays: replay, misses, D4), 0792 (cost, matching, wrong files by grid start), 0793 (absent recordings on seen material, continuous start), 0794 (the registered reading). Figure data: `docs/experiments/data/0794-window-rules-figure.json`.

**Replay against the search.** Every saved candidate of both grids, replayed at its own grid, gives its search's hits, windows and span: 0 of 2,125 on the shared panels, 0 of 4,525 on 0712's panel, 0 of 20,910 on the fresh panel and session 135's chunks. The first grid's detections on 0712's panel equal 0712's report on all 2,100 queries.

| Rule at H (related named, of 419) | Seen: 0712's 900 plays | Fresh: 4,000 plays of 11.0-25 s | Fresh absent: strongest d2, margin | 135's 3,000 absent: strongest unexplained d2, margin |
|---|--:|--:|--:|--:|
| L 240 (105) | 636 | 2,418 | 197, +43 | 216, +24 |
| L+S 240 (108) | 776 | 2,894 | 197, +43 | 228, +12 |
| L2r 198 (108) | 779 | 2,904 | 197, +1 | 220, -22 |
| L2r 240 (106) | 778 | 2,897 | 197, +43 | 220, +20 |
| W2 187 (108) | 897 | 3,792 | 197, -10 | 216, -29 |
| W2 240 (106) | 891 | 3,643 | 197, +43 | 216, +24 |
| V3 200 (108) | 897 | 3,772 | 204, -4 | 241, -41 |
| V3 240 (106) | 892 | 3,647 | 204, +36 | 241, -1 |
| S15 187 (108) | 753 | 2,798 | 197, -10 | 216, -29 |
| A15 187 (108) | 599 | 2,399 | 197, -10 | 216, -29 |
| Z20 114 (108) | 899 | 3,877 | 171, -57 | 205, -91 |

The last column leaves out the two detections session 135 explained by their names (a misspelled title, 311 hits under every rule but Z20; a preview, 238). With them, every rule names the misspelled VIP at its threshold (311 hits; Z20 198).

**The registered comparison** (0794). L+S at 240 against V3 at 200 on 4,000 fresh plays of 11.0-25 s, paired by play: L+S minus V3 = -21.95 points [-22.68, -21.18] over 400 recordings: favours the alternative. V3 alone finds 879 plays, L+S alone 1; net, V3 finds 558 more plays of 11.0 s and 316 more of 15 s.

**The stranger margin and the size of the absent panel** (asked at 00:45). On the fresh panel's 200 absent recordings (3,000 queries), the margin of each rule's threshold over the strongest file sharing no artist or title with the query (d2) is +43 hits (0.18 of the threshold) for L+S at 240, -4 (-0.02) for V3 at 200 and -10 (-0.05) for W2 at 187. Session 135's margins on 3,000 absent recordings were 24 hits for L and 10 for L+S (216 and 230 hits). The seen margins of 0712's 120 absent recordings, 85 and 72 hits (0793), did not hold on either: 200 new absent recordings cannot bear a claim about a margin of that size, and the larger absent panel had to be searched again with the evidence saved. This session did that for session 135's 3,000 (seen, exposed): there V3 at 200 is 41 hits under an unrelated file and W2 at 187 29 under, against 12 above for L+S at 240.

**What the product would have to change** (asked at 00:45).

- **W2 at 187.** Only the confidence rule: 187 counted hits in 2 windows instead of 240 in 3. The search, the counted hits (each 10 s window's densest run of deviations within 2 frames, a window counting at 3 hits) and the output's "windows" (the first grid's counted windows) stay as they are; there is one search. With the rule off nothing changes, so the first grid's detections stay byte-identical. Every level derived from "3 windows" (the set-aside rule, plays in mixes) would need its own decision.
- **V3 at 200.** The second pass would count the same hits under both window assignments (windows starting at 0 and at 5 s on the fitted line's query times), keep each window's densest run, require 3 counted windows of both grids, and count a hit once when two counted windows hold it. There is no second STFT and no second search (same peaks, candidates and fitted lines). "Windows" would mean counted windows among overlapping 10 s windows every 5 s (up to 5 in 30 s), so the output needs a new field or a new meaning for the old one. Off, the second pass's count is unchanged and the first grid's detections stay byte-identical. Session 148 builds V3 as an `identify` option; its results are that session's.
- **L2r.** The second decision alone: the second pass applies today's rule a second time with the windows assigned from 5 s, on the same hits. It gives a recall close to L+S's with one search instead of two: +0.25 points [0.03, 0.50] at 198 (15 plays only L2r finds, 5 only L+S); at 240, 778 seen and 2,897 fresh short plays at a cost of 106, with margins on absent recordings of +43 and +20 (L+S +43, +12; at 198 +1 and -22).

**What it means for item 1.** The second grid's gain is almost all a decision about window placement: L2r gives nearly the same recall from one search's evidence, so the product's second search (`identify --shifted-windows`, about twice the search time, session 136) buys 7 plays in 5,600 that the first search's evidence cannot give (0794, D4). Rules that relax the window condition find more short plays at an equal count of related versions, but at their matched thresholds they name files sharing no artist or title with absent recordings that L+S at 240 does not, and session 147 measured one shared passage where V3 at 200 names the wrong version at 10 of 20 phases and W2 at 187 at 13, L and L+S at 240 never (0882, that session's result). Beside, not registered: W2 at 240 names 106 related versions, finds 891 seen and 3,643 fresh short plays (L+S: 776 and 2,894), and keeps or widens L+S's margins on both absent panels (+43, +24 against +43, +12); on session 147's one shared passage it named the other file at 0 of 20 phases (0882, that session's result), but the placement-aware shared-passage test has not been run on it. Session 141 ran the registered rules on 702 public UnmixDB plays (0850-0852, branch `night-2026-12-19`): L 463, L+S 559, V3 at 200 647, W2 at 187 650, Z20 at 114 672, nothing named with the target held out; those are that session's results. For the decision: L2r at 240 as the product's form of the second grid (one search, recall within a few plays), and W2 at 240 as the next candidate, to be registered on the placement-aware shared-passage test and on a larger absent panel with the evidence saved before any default changes.

**Limits.** Generated plays at -3% between passages of other recordings; seen material for the cost (9 families), the choice and session 135's chunks; one fresh panel; names read, not heard; d2 is a name rule. The W2 at 240 reading is a row of the beside table, not a registered comparison.
