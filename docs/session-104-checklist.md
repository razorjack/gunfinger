# Session 104 checklist

Updated as work completes. `[x]` done and committed, `[~]` in progress,
`[ ]` not started, `[-]` not done (with the reason). See
`docs/brief-104.md` for scope and rules.

## First

- [x] Reading (CLAUDE.md's list as far as this session needs)
- [x] Brief, checklist and `CLAUDE.md` committed
- [x] Start regressions skipped: the start build is byte-identical to
  `s103-final` and the stores equal session 103's end digests (D1)

## Steps

- [ ] 1. `refined` back in the tree, opt-in; `invariant-nas` takes a
  refined NAS store with the guard in another form; tests; review
  (Codex); commit
- [ ] 2. The NAS store `work/invariant/peaks-nas-refined/` started under
  tmux `s104-nas-store`; how to tell it finished and how to resume, in
  the brief and the handoff
- [ ] 3. The registration committed before any fresh run (0470)
- [ ] 4. Runs at 262 tracks on fresh panels (sweeps 2063 and 2064 with
  half-bin speeds, mixes 2065, `robust` 2066); the shared panels'
  development halves; the outcome of that part
- [ ] 5. Experiments 0470-0473, each written before the next
- [ ] 6. Roadmap, design note, `AGENTS.md` if needed, notes "Session
  104" with the handoff, status, this checklist
- [ ] Final checks: `scripts/check.sh`; both `regress --strict` under
  the lock with `s104-final`; the default's and the base's reports
  identical to session 98's; stores and `docs/pair-verdicts.txt`
  unchanged; numbers check (Codex); `git status` clean; commit
