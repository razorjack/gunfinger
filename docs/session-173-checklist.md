# Session 173 checks

From `9dce5811` on `s173-paper-and-explanation`. From the assigned worktree
prefix commands with the main checkout's `work/day-2026-12-21/run173 173`.
One job at a time. Logs in its `work/s173/`. No data runs.

- [x] Verify branch, clean tree, CPUs 0,1 and Node 24.18.0. From the root
  `python3 -B docs/publication/paper/check_numbers.py --bundle-check "$M/work/s152/check.txt"`
  with M the main checkout gave 528 checked, zero missing (baseline.log).
- [x] Verify sources, extend and test the checker on the unchanged draft.
- [x] Revise and audit the articles. Check what remains open for real mixes.
- [x] Show local selection and check both sets of measured entry indices.
- [x] Run website checks and inspect desktop and phone screenshots.
- [x] Independent read-only review, corrections, final checks and local handoff.

The two tests in `python3 -B docs/publication/paper/test_check_numbers.py`
pass. Repeating the baseline command gives identical output (unchanged.log).
Primary text extracts are in `papers/` under scratch. The website's
existing true-play export includes both selections by entry index.

- Fourth draft and [audit](publication/paper/check.md) at the working
  tree. Logs under S (`work/s173/` in M): numbers.log, map.log. From
  the root run `python3 -B "$S/map.py" "$M/work/s152/check.txt"` after build.
- In `website/`, Node 24, `npm ci`, `npm run check`, `npm run build`,
  `npm run test`, `FIGURES=0 npm run screenshots -- "$S/screens"` and
  `node "$S/detail.mjs" "$S/detail"` for both grids using the site's
  offline browser. Logs ci.log, check.log, build.log, test.log, screens.log.
  First pass found a deprecated declaration, a state assertion targeting a
  button instead of the count and a clipped phone legend. Fixed all three.
- All 16 browser checks passed on the next run (test-second.log).
  Run `node "$S/sections.mjs" "$S/detail"` in website/ for both paper
  figures, the expanded counts, tables and measured grid states at
  390 and 1280 px in both modes. No browser errors (sections.log).
  The final parser still gives identical baseline output (unchanged-final.log).

## After independent review

- Rechecked the span rule, index scale, 0941 thresholds and grid verdict.
  Both Python tests and the draft check passed again. See numbers-final.log
  (665, zero missing, 200 also in the recomputation).
- In website/ repeated check, build and test. See check-final.log,
  build-final.log and test-final.log. All four unit tests and 16 browser
  checks passed. Repeated the root table check (map-final.log).
- From website/ repeated the captures with `node "$S/final-detail.mjs" "$S/detail"`
  and `node "$S/final-sections.mjs" "$S/detail"` including both verdicts
  at 5.0 s and the revised method paragraphs. See detail-final.log and
  sections-final.log. The repeated page run stopped with exit 143 after
  capturing the guide. Used the same page script filtered to the paper,
  `FIGURES=0 node "$S/capture-paper.mts" "$S/screens"` (paper-final.log).
  Verified all 40 page and 96 detail PNGs. Other pages were unchanged
  since the first full capture.
