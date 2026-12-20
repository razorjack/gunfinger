# 0971: the harness after the window-rule cut reproduces 0906's and 0922's product checks; both regressions

**Question** (brief 156, step 2). After session 156's cut (brief 156, D1-D6; 0970), does the harness's `--window-rule shifted-240`, which records the counts of every one-search rule, still reproduce the product checks of experiments 0906 (session 148) and 0922 (session 151): the same detections and counts as the reports those sessions saved, and the same decisions as the replay of the saved evidence by their committed scorers? And are both strict regressions unchanged?

**Material.** Seen and registered query sets of the two checks, rendered again by the harness from the panel files the sessions saved under `work/` (deterministic renders): 0922's 217 queries (`work/s151/check/panels/s151-check-seed-2512-{control,blend}.json`; 156 control excerpts of new absent recordings, 61 blends) and 0906's 316 (`work/s148/panels/s148-strangers-seed-2481-{control,blend}.json`; 242 control excerpts of session 135's absent recordings, 74 blends). NAS scale, the ladder's saved index.

**Method.** Build `s156-b` (`7f69ed23`). `work/s156/harness-checks.sh`: each set searched with `gunfinger-eval --window-rule shifted-240 invariant-nas panel --ladder-index ...` as the sessions searched it (8 jobs, one NAS slot, 12:05-12:11, indicative times on a machine shared with other sessions); every report compared query by query with the saved one (`work/s151/check/`, `work/s148/strangers-b/`), apart from search times and the work directory in render paths; the blends count in this comparison, while 0906's replay covers the 242 control queries only (`work/s156/compare_reports.py`); then the committed scorers run again: `fresh_strangers.py product-check` (0922) and `window_vote.py product-check --run-rule shifted-240` (0906) against the same evidence of sessions 151 and 137.

**Result.**

| Check | Queries | Queries differing from the saved report | Scorer output |
|---|--:|--:|---|
| 0922 | 217 (156 + 61) | 0 | `check.json` byte-identical to `work/s151/check.json` (SHA-256 `ef53bd55...`): first grid identical on 217, no file's L, L2r, W2 or V3 differs from 40 hits up, confident files 7 / 7 / 7 / 12 / 8 in both; bar holds |
| 0906 | 316 (242 + 74) | 0 | `product-check.json` byte-identical to `work/s148/scoring/product-check.json`: 242 control queries, 0 files differing from 40 hits up (13,642 query-file pairs below the floor, as 0906), confident files 4 / 4 / 4 / 11 / 4 in both; bar met |

Each report header (configuration `shifted-240`, rule text, indexed assets, audit) equals the saved one.

**`--ladder-evidence`, which searches the second grid** (`work/s156/evidence-check.sh`, 12:23-12:29): 0922's 156 control queries searched with `s156-base` (`bba93940`) and `s156-b`, both writing every detection of both grids with their hits. The reports are equal apart from timing and render directories, and the 156 evidence records are equal query by query, matched by their labels (render directories aside; the files' line order differs, as the jobs finish in any order), so the second grid's search with one shift gives what the generic form gave.

**Regressions** (`work/s156/regress.sh`, `s156-b`, 8 jobs, under `work/regress.lock`): `regress listening-2026-12-15-linux --strict` (12:11-12:13) and `listening-2026-12-15-linux-nas --strict` (`--other-peaks-dir` the NAS peak store, 12:13-12:23) each end "every report equal to its baseline's apart from timing", `exit 0`.

**Conclusion.** The harness's one-search counts, which the night's registered experiments read, are unchanged by the cut on both product-check samples, and so are the decisions their scorers draw. Limits: 533 queries of two seen or spent panels, and 156 for the evidence; `--ladder-second-grid` and `--ladder-grid-shifted` (brief 156, D5) were not run: their code is unchanged apart from comments, they reach no removed code (review 1), and their searches (`Grid::First` on audio after a lead of silence, `Grid::Second` on the same audio) go through the same first pass as the runs above.
