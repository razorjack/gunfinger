# Session 175 checks

From `476f9a6d` on `s175-ddj-annotation`. Use the main checkout M and
S at its `work/s175/`. Prefix commands with M's
`work/day-2026-12-21/run174-175 175`. One short job at a time.
Only synthetic audio and fictional annotations in S. The full suite
reads restricted inputs.

- [x] Verify clean branch and base, affinity 2,3 and nice 19. Read the
  assignment, supplied notes, stereo fallback, listening guide and page,
  0822, 0874, ADRs 0016, 0017 and 0028 and the fourth draft's open questions.
- [x] Write the recording, listening and handoff instructions.
- [x] Build the local page, preserve unaided work and test resuming.
- [x] Check the actual offline page at laptop and narrow widths, including
  playback, corrections, overlapping layers, returns, errors and privacy.
- [x] Independent read-only review, corrections and repeat checks.
- [x] Inspect changes, including both verdict diffs, and hand off locally.

## Reproduction and limits

From the worktree root, with the wrapper above, set `TMPDIR=$S` and run
`node --check` separately on `evaluation/stereo/take.js`, `app.js` and
`test.cjs` in that directory. Run
`NODE_PATH="$M/website/node_modules" node evaluation/stereo/test.cjs`.
Node 24.18.0, existing Playwright 1.63.0, isolated headless Chromium on
Linux. No build, installation, server or shared tabs.

- Initial run and repeats passed. After read-only review added checks
  for same-layer returns on entry, retiming and import, overlapping
  uncertainty ranges, unsupported WAV, optional shortcuts and a busy
  take. The final run exited 0. See S's `test.log` and `stereo-J8zG1c/`
  for fixtures, downloads and captures. No outstanding jobs.
- Checked a generated 15-minute stereo WAV, 24-bit input, playback and
  replay, keyboard and pointer, edits and undo, verification, reload
  through both passes and mismatched inputs including one changed byte.
  No external page requests or browser errors. Inspected 1280, 390 and
  320 px layouts, including 40 intervals at 1280 and 390. Visible controls
  have labels. See the [format](../evaluation/stereo/format.md).
- No macOS, assistive technology, real capture, listening or timing
  accuracy check. No detector, scoring, data or full project runs.
