# Session 103 checklist

Updated as work completes. `[x]` done and committed, `[~]` in progress,
`[ ]` not started, `[-]` not done (with the reason). See
`docs/brief-103.md` for scope and rules.

## First

- [x] Reading (CLAUDE.md's list as far as this session needs)
- [x] Brief with the registration, checklist and `CLAUDE.md` committed
- [x] Start regressions run, both equal to their baselines: the start
  build is not byte-identical to `s101-final` (D1, D4)

## Steps

- [x] 1. The registration committed before any candidate is run
  (`5123664`)
- [x] 2. The candidates' code (opt-in lookups), tests, review (Codex,
  three findings taken, D3), commit `971b29e`
- [x] 3. Runs: the screening (all three pass; two go on, D5); the sweeps
  of seeds 2060 and 2061 at 262 tracks and NAS scale; the cost at 262
  tracks; the wider range at 262 tracks. `band-any`'s NAS sweeps of
  seed 2061 and under key lock cut (D8)
- [x] 4. UnmixDB's open half for `band-reach-28-24`
- [x] 5. The outcome: both candidates fail; the code left the tree,
  reviewed (Codex, no findings), `272c17a` (D7)
- [x] 6. Experiments 0460 (registration and screening), 0461 (sweeps),
  0462 (outcome), each written before the next
- [x] 7. Roadmap, design note section 13, decisions queue item 13, notes
  "Session 103", status, this checklist (`AGENTS.md` back to its
  state before the session)
- [x] Final checks: `scripts/check.sh`; both `regress --strict` under
  the lock with `s103-final`; the default's reports identical to session
  100's; stores and `docs/pair-verdicts.txt` unchanged; numbers check
  (Codex); `git status` clean; commit
