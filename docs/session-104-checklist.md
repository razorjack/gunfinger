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

- [x] 1. `refined` back in the tree, opt-in; `invariant-nas` takes a
  refined NAS store with the guard in another form; tests; review
  (Codex, six findings, three taken; D3); commit `f994921`
- [~] 2. The NAS store `work/invariant/peaks-nas-refined/` started under
  tmux `s104-nas-store` (02:48; restarted over the wired link at 04:39,
  D7); still running at the end, as intended; how to tell it finished
  and how to resume, in the brief and the handoff
- [x] 3. The registration committed before any fresh run (0470,
  `7fe7013`)
- [x] 4. Runs at 262 tracks on fresh panels and the shared panels'
  development halves: B1-B5 and S1 hold (two at their limits); the
  fresh NAS runs of the base and the ladder cut (D5); N1-N4 left to
  session 106
- [x] 5. Experiments 0470-0473, each written before the next
- [x] 6. Roadmap, design note section 14, `AGENTS.md` (in `f9bef67`),
  notes "Session 104" with the handoff, status, this checklist
- [x] Final checks: `scripts/check.sh`; both `regress --strict` under
  the lock with `s104-final`; the default's and the base's reports
  identical to session 98's; stores and `docs/pair-verdicts.txt`
  unchanged; numbers check (Codex, D8); `git status` clean; commit
