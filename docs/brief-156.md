# Session 156 brief: the user's decision on the window rule, carried out

The session's own file, verbatim (from `work/day-2026-12-20/s156.md` in the main checkout). The rules shared by the night's sessions are in `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-19/common.md` and bind this session, apart from its paragraph on the machine and its times; they are not copied here.

---

## Session 156 (product): the user's decision on the window rule, carried out

Read `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-19/common.md` first; its rules bind this session, **except its paragraph on the machine and its times**: it is daytime on 2026-12-20, the user is at the machine, and you use at most 8 CPU threads (builds, tests and runs together, all under `nice -n 15`) and one NAS slot at a time. Then `docs/decisions-queue.md`, "Decided", the entries of 2026-12-20; ADR 0027 and ADR 0028; `docs/session-rules.md` on code that leaves the tree after a decision; experiments 0900-0909 (session 148), 0810-0812 (session 139), 0780-0783 (session 136), 0921-0922 and 0941 (the product's count checked against the replay), 0950.

- NN is 156. Branch `s156-window-rule-decided`, made from master (`bba93940` or later). Experiments 0970-0979. Add your documents to CLAUDE.md's item 10 as one clause at the end of its list.
- Yours: `crates/gunfinger/`, `crates/gunfinger-core/`, `crates/gunfinger-eval/` as far as the change reaches, the two ADRs, the README and help texts. No other session edits code today.
- Time: no deadline; aim for about two hours. When done, write `work/s156/WORK-DONE` as the common file says. The orchestrating thread audits and merges into master.

## Why

On 2026-12-20 the user decided what the product offers for short plays (decisions queue, "Decided"): `identify --window-rule shifted` stays, off by default; `--shifted-windows` (a second search with the windows 5 s later, ADR 0027) leaves the product, because `shifted` makes the same decision on the first search's hits at no added search time (0794, 0906, 0907); the value `overlapping` is removed (it names files on absent recordings that today's rule does not, 0903, 0921); `two-windows` is not offered until a threshold above 240 has passed a registered test (0905, 0960-0962).

Master holds all four today. A product that keeps options its own evidence argues against invites their use, and code kept for them has to be maintained and reasoned about in every later change to the search.

## Steps

1. **Decide the cut, in writing, before editing.** In the product (`crates/gunfinger`): `--shifted-windows` goes; `--window-rule` keeps the value `shifted` only (decide whether a one-valued option should stay as `--window-rule shifted` or become a plain flag; the user approved the option under its present name, so keep the name unless the session rules or the CLI's conventions say otherwise, and say why). In the core and the harness: the registered experiments of the night were run with the harness's `--ladder-second-grid`, `--ladder-evidence` (which searches the second grid to save both grids' hits) and `--window-rule overlapping-200|overlapping-242|two-windows-240|shifted-240`. Follow `docs/session-rules.md` on what stays in the tree for reproduction and what leaves with its commit recorded (as `42ee611` and `9cc08eb` were); where the rules leave it open, keep what a committed experiment's command needs to run again and remove what only the product's dropped options used, and list each thing kept with the experiment that needs it. Session 139's shared first pass for two grids is a case to decide explicitly: say who still calls it.
2. **Make the change.** With no option given, `identify` and the harness are byte-identical to master on both strict regressions and on the three development mixes' `identify` outputs (JSON, tracklist, table) at 262 tracks and at NAS scale. With `--window-rule shifted`, `identify` gives byte-identical output to master's `--window-rule shifted` on the same mixes, and the harness's `--window-rule shifted-240` reproduces 0906's and 0922's product checks (the same decisions as the replay on their samples; the evidence is in `work/s148/`, `work/s151/`). A removed flag fails with clap's ordinary unknown-argument error; no hidden alias.
3. **The record.** ADR 0027: superseded by ADR 0028, with what was measured kept and a pointer to the commit that holds the removed code. ADR 0028: accepted as an option off by default, with the user's decision of 2026-12-20, "What is missing" before a default could change (the shared passages on unseen material, real mixes with short plays), and the two-window clause as future work with 0960-0962. Decisions queue item 1: shortened to what is still open (the default; the two-window clause; the validation halves), the rest moved to its history or the roadmap as the documents' own conventions say. README and `--help`: `shifted` described for a user in two or three sentences (what it finds: plays of about 15 to 25 s that fall badly on the 10 s windows; what it costs: nothing measurable; what it does not find: plays of 10 s).
4. `scripts/check.sh`, both strict regressions on the final build, and the review as the common file says. In your final message: what left the product, what stayed in the harness and why, the byte-identity results, and anything the decision's wording left you to interpret.

The reviewer should look for: a default path that changed, a removed option still reachable, a harness command of a committed experiment that no longer runs without the record saying so, and ADR text that claims more than the experiments do.

---

## State at the start (2026-12-20, daytime)

Branch `s156-window-rule-decided` made from master at `bba93940` (the decisions of 2026-12-20 recorded). Master holds `identify --shifted-windows` (ADR 0027), `identify --window-rule shifted|two-windows|overlapping` (ADR 0028), the harness's `--ladder-second-grid`, `--ladder-grid-shifted`, `--ladder-evidence` and `--window-rule overlapping-200|overlapping-242|shifted-240|two-windows-240`, and session 139's shared first pass for two grids (`38a7a7f7`). CPU: 8 threads, one NAS slot. The base build `s156-base` is made from `bba93940` for the identity checks.

## Plan

1. The cut in writing (below, D1-D6), then the code change and its tests.
2. Builds `s156-base` (master) and `s156-a` (the change); identity checks on the three development mixes at 262 tracks and at NAS scale, off and with `--window-rule shifted`; the harness's product checks of 0906 and 0922 searched again with `s156-a`.
3. Review (Codex `gpt-6.2-sol`, high), fixes, commit; ADRs, README, help text, decisions queue, experiments 0970 and up.
4. `scripts/check.sh`, both strict regressions on the final build, the numbers review, notes, status, roadmap, WORK-DONE.

## Decisions

**D1, the product's options.** `identify --shifted-windows` leaves the product: its argument, `identify::Request::shifted_windows`, the two-grid branch of `identify` and of `gap_search::search_key_lock_over_gaps_with_progress` (`--playback gaps --shifted-windows`), and `SearchSettings::with_second_grid`. After the change clap rejects `--shifted-windows` as an unknown argument; there is no hidden alias. `--window-rule` keeps the value `shifted` only, under its present name. Reasons for keeping an option with one value instead of a plain flag: the user approved it under this name; ADR 0028, the experiments and the decisions queue name it; a report records the rule by name in `search.confidence`; and the decisions queue leaves a later value open (a two-window clause after a registered threshold above 240, 0960-0962), which would then need no rename. The CLI's other options with a closed set of values (`--playback`, `--format`) are value enums as well; nothing in `AGENTS.md` or the session rules asks for a flag.

**D2, reports saved before the change.** `SearchSettings::second_grid` stays as a field that the product reads and never writes. A report saved by an earlier build with `--shifted-windows` then differs from every setting the product can search with, so `--save-dir` searches that recording again instead of passing it over as if it had been searched without the option. The field's message names the removed option. A report saved with `--window-rule two-windows` or `overlapping` already differs by its `search.confidence` text, so it is searched again without any kept code.

**D3, what leaves the core with the product option.** Only the product's two-grid search used `search::search_both_grids_with_progress`, `search::search_each_grid_with_progress` and `search::both_grids_design` (and, through them, `gap_search`'s two-grid branch with its `in_stretches` and `Moved for [Vec<Detection>; 2]`). No harness command calls them: the harness's shifted grid (`--ladder-grid-shifted`) searches `Grid::Second` as a search of its own (`Matching::search_on_second_grid`), and `--ladder-evidence` traces `Grid::Second` alone (`ladder_lines.rs`). They leave the tree; master at `bba93940` holds them.

**D4, session 139's shared first pass.** `Search::first_passes` and `lines::on_ladder` with an array of grid shifts (commit `38a7a7f7`) share one first pass between two grids. After D3 its only caller with two grids is gone: every remaining search, the product's default and `--window-rule shifted` and every harness search, passes one grid. The generic form stays in the default search's inner loop, where each later change to the search has to reason about it, so it leaves: `38a7a7f7`'s changes to `search.rs` and `lines.rs` are reverted to the form with one shift, which 0811 checked gives the same lines as the generic form with one grid. Experiments 0810-0812 measured `identify --shifted-windows` with it and can be run again from `bba93940`. The default path's identity is checked by the byte-identity runs and both strict regressions (step 2).

**D5, what stays in the core and the harness for the committed experiments.**
- `search::Grid` with `Grid::Second` and `lines`' shift of the window index: `--ladder-grid-shifted` (0781, 0831-0833), `--ladder-evidence` (0790-0794, 0842, 0850-0851, 0890, 0900, 0908, 0920-0921, 0930, 0940-0941) and `figure-data` (0880-0883).
- `search::merged_grids`: `--ladder-grid-shifted` (`ladder_grid.rs`; 0781, 0831-0833).
- `--ladder-second-grid` with its lead of silence: 0710-0711, 0760, 0770, 0783 (draft), 0831-0833.
- `confidence::WindowRule` with all three kinds, `confidence::Overlapping` and `refine::overlapping`: the product's `shifted`, and the harness's `--window-rule overlapping-200|overlapping-242|two-windows-240|shifted-240` (0901-0909, 0920-0923, 0940-0941; 0950-0962 replay their saved output). The product reaches only `WindowRule::Shifted`.
- The harness's `--window-rule` values unchanged, with the help text saying that the product offers `shifted` only.

**D6, what no longer runs from this tree.** Product commands with `--shifted-windows`: experiments 0780-0782, 0810-0812, 0831-0834 (their product runs), 0860-0861 and 0864 (their `--shifted-windows` arms), 0870 (L+shift) and 0907's second-search arm; they run from `bba93940`. 0907's V3 timing arm used the product's `--overlapping-windows` of build `s148-a` (`e92bb4de`), a spelling that session 148 renamed to `--window-rule overlapping` before its merge, so it runs from `e92bb4de` only, as before this session. Experiments 0900-0903 name the harness's `--overlapping-windows`, renamed the same way; that is not changed here. 0950 runs `--playback gaps --window-rule shifted`, which stays; its mention of `--shifted-windows` is session 144's comparison. No committed experiment reports a product run with `--window-rule two-windows|overlapping` (session 148's `identity.sh` ran them for its own check, not reported in 0901); they run from `bba93940`.
