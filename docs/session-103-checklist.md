# Session 103 checklist

Updated as work completes. `[x]` done and committed, `[~]` in progress,
`[ ]` not started, `[-]` not done (with the reason). See
`docs/brief-103.md` for scope and rules.

## First

- [x] Reading (CLAUDE.md's list as far as this session needs)
- [~] Brief with the registration, checklist and `CLAUDE.md` committed
- [ ] Start regressions: skipped if the start build equals `s101-final`
  (digests in D1)

## Steps

- [ ] 1. The registration committed before any candidate is run
- [ ] 2. The candidates' code (opt-in lookups), tests, review (Codex),
  fixes, commit
- [ ] 3. Runs: the screening; the sweeps of seeds 2060 and 2061 at 262
  tracks and NAS scale; the cost at 262 tracks
- [ ] 4. UnmixDB's open half for the best candidate (cut first)
- [ ] 5. The outcome by the registration; a failed candidate leaves the
  tree, reviewed
- [ ] 6. Experiments 0460 (registration and screening), 0461 (sweeps),
  0462 (outcome), each written before the next
- [ ] 7. Roadmap, design note, `AGENTS.md` if needed, notes "Session
  103", status, this checklist
- [ ] Final checks: `scripts/check.sh`; both `regress --strict` under
  the lock with `s103-final`; the default's reports identical to session
  100's; stores and `docs/pair-verdicts.txt` unchanged; numbers check
  (Codex); `git status` clean; commit
