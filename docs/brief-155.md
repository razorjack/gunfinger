# Session 155 brief: two windows at a higher threshold, read from the night's saved evidence

The session's own file, verbatim (from `work/night-2026-12-19/s155.md` in the main checkout). The rules shared by the night's sessions are in `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-19/common.md` and bind this session; they are not copied here.

---

## Session 155 (product, exploratory): two windows at a higher threshold, read from the night's saved evidence

Read `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-19/common.md` first; its rules bind this session. Then only: ADR 0028, decisions queue item 1, and experiments 0905, 0906 and 0909 (session 148), 0794 (session 137), 0921 (session 151) and 0941-0942 (session 153), with the scorers they name (`window_rules.py`, `window_vote.py`, `shifted_safety.py`, `fresh_strangers.py`, `relatives_by_placement.py`).

- NN is 155. Branch `s155-two-windows-threshold`, made from `night-2026-12-19`. Experiments 0960-0969. Add your documents to CLAUDE.md's item 10 as one clause at the end of its list. Do not edit `docs/publication/`.
- Yours: one script in `scripts/analysis/` with tests. **No search and no render**: everything is replayed from evidence the night saved (`work/s137/`, `work/s148/`, `work/s151/`, `work/s153/`; the sessions' notes say where each file is and how each scorer reads it). No Rust change. CPU: 12 threads. No NAS slot.
- Time: it is about 08:55. **WORK-DONE by 09:55.** This is a small session: one table, one figure's data, an honest paragraph. One review of the numbers by GPT Sol 6.2 high; no separate code review unless the script passes 150 lines.

## Why

Tonight's recommendation for short plays is `--window-rule shifted` (240 hits in 3 windows of either grid): it is the only one-search rule that passed the shared-material bars. It finds no play of 10 s (0 of 1,400 on session 153's panel) and about half of the 15 s plays. Two windows at 240 hits finds 3,918 of those 4,200 plays (1,134 of the 10 s plays) where `shifted` finds 2,623, names nothing beyond today's rule on 3,000 new absent recordings (0921) and makes no play newly wrong on 1,400 new recordings with an indexed relative (0941). It failed on one test: the shared panels' development halves, where it adds 35 wrong result-file pairs over today's rule on 10 s passages chosen by ear because two records share them (0905; the bar allowed 22.4).

Nobody has asked the obvious next question: two windows at a threshold above 240. A 10 s passage shared by two versions gives the wrong version a share of the hits; a true play of 10 s gives the played recording all of them. If the wrong versions on the shared passages sit just above 240 and the true short plays far above, a higher threshold for the two-window case keeps most of the gain and drops the cost. If they overlap, the user should know that too, because then 10 s plays cannot be had from window rules.

## Steps

1. For the rule "today's rule, or H hits in 2 windows" (and, beside it, "`shifted` at 240, or H hits in 2 windows"), for H from 240 to 600 in steps of 20, replay from the saved evidence:
   - the shared panels' development halves over the 10 offsets: wrong result-file pairs, passages newly wrong, against 169 (today), 179 (second search), 175 (`shifted`) and the bars of 0831 (state them);
   - session 137's fresh panel: plays found of the 4,000 of 11.0-25 s by length, and the absent arm's files beyond today's rule;
   - session 151's 3,000 new absent recordings: recordings with a file named beyond today's rule;
   - session 153's 4,200 plays on both arms: plays found by length (10, 15, 20 s), plays newly wrong, plays with a relative named beyond today's rule.
   Check first that at H = 240 your replay reproduces each session's published numbers for two windows (204 pairs; 3,643; 0; 3,918 and the rest); stop and report if it does not.
2. The table and, as a data file, the curve: plays found against wrong pairs on the shared panels, one point per H, with the points of today's rule, `shifted` and the second search.
3. Read it plainly. Is there an H at which the combined rule meets 0831's bars on the shared panels? What does it find there, by length, against `shifted`? Everything on the shared panels is seen, and H would be chosen on them: say that the result is exploratory, what a registered test of the chosen H would need (the fresh panels above are spent for it once you read them here; say which material remains), and whether the hits of the wrong versions on the 10 s passages and of true 10 s plays overlap (give the two distributions' quantiles).
4. A paragraph for decisions queue item 1 and ADR 0028's "What is missing": whether a two-window clause at a higher threshold is worth a registered test, or the evidence says no. Change no default, add no option.

The reviewer should look for: a replay that does not reproduce the published counts at 240, the bars of 0831 misread, and a threshold presented as found when it was fitted on seen passages.

Your final message: the reproduction at 240, the table at the H values that matter, the two hit distributions, and your reading in three sentences.

---

## State at the start (08:51)

Branch `s155-two-windows-threshold` from `night-2026-12-19` at `05db48ec`, clean. Session 153's results (0941-0942) and session 148's recommendation (0909: `--window-rule shifted`) are merged. 12 CPU threads, no NAS slot; the replay is single-threaded Python.

## Plan

- 08:55-09:10: the scorer `scripts/analysis/two_window_threshold.py` (imports the five scorers' row builders; no new scoring logic beyond the rule) and its tests.
- 09:10-09:20: the replay into `work/s155/replay.json`; check the counts at H = 240 against 0905, 0908/0909, 0921 and 0941.
- 09:20-09:40: review (Codex `gpt-6.2-sol`, high), experiments 0960-0962.
- 09:40-09:55: decisions queue item 1, ADR 0028, notes, status, roadmap, CLAUDE.md; WORK-DONE.

## Decisions

- **D1.** One script reuses each session's own row builder and count function (`window_vote.shared_rows` and `shifted_safety.count_shared`; `window_rules.panel_rows`; `fresh_strangers.all_rows` and `rule_counts`; `relatives_by_placement.play_rows` and `arm_table`), with the new rules added to their rule tables at run time. So the units and checks are those of the published scores, and H = 240 must reproduce them.
- **D2.** The rule "today or H in 2 windows" is today's rule (240 hits in 3 first-grid windows) or H first-grid hits in 2 windows or more; "`shifted` or H in 2 windows" is 240 hits in 3 windows of either grid or H first-grid hits in 2 windows. At H = 240 the first equals `two-windows` (W2 at 240 contains today's rule).
- **D3.** Session 151's check of chunk order needs the blend chunks too; they are read and only the control rows are counted, as 0921's table.
- **D4.** The hit distributions: wrong (non-played, non-partner) files on the shared panels' 10 s cuts, at every offset and index, with 2 first-grid windows or more (a 10 s cut spans at most 2 windows, so none passes today's rule), one value per result and file; the played file on the same cuts in the indexes that hold it, one value per result (0 when it has no detection in 2 windows); the played file of session 153's 10 s plays (present arm) and of session 137's 11.0 s plays, one value per play, the strongest file of the played recording's cluster (group a), 0 included. Including the zeros makes the count at or above H equal the plays found at H; the quantiles of the positive values alone are not reported. (Review 1 asked for one reading; this is it, stated.)
- **D5.** Review 1 (Codex `gpt-6.2-sol`, high; the script passed 150 lines) found two small points, both taken: the distributions' unit (D4; session 137's distribution now takes group a only, as session 153's), and the shared replay now repeats `window_vote.py shared`'s completeness checks (first grid as session 142's on every result, no result twice, every passage at ten offsets). The replay was run again after both.
- **D6.** Numbers review of 0960-0962 against `work/s155/replay.json` by Codex `gpt-6.2-sol` (high), before the final commit. It found every count of the tables, the curve and the reference breakdowns correct, and asked for wording: the bars hold from H = 361 (its in-memory check), so "below 380" means the sampled steps; the passages at 340-360 are one cut in two indexes; the 26 strong wrong pairs are 13 observations with 12 distinct counts; the `shifted` form equals `two-windows` at 240 on these counts, not by definition; sources per column of the curve; N2 stated in full. All taken.
