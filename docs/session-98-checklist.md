# Session 98 checklist

Updated as work completes. `[x]` done and committed, `[~]` in progress,
`[ ]` not started, `[-]` not done (with the reason). See `docs/brief-98.md`
for scope and rules.

## First

- [x] Reading (CLAUDE.md's list as far as this session needs)
- [x] Brief, checklist and `CLAUDE.md` committed
- [x] Start regressions: the start build was not byte-identical to
  `s97-final` (another worktree's path), so both ran; identical (D1, D4)

## Steps

- [x] 1. The reference's quota a value of the design (`quota-N`),
  recorded in the index and checked by the search; `invariant-nas`
  builds under the chosen profile; tests; review (Codex, D3); `8f63147`
- [x] 2. The registration (R0-R4) committed before any run with another
  quota (`ab2eeef`); experiment 0410
- [x] 3. Runs: the screening (30, 40, 60); the 262-track protocol (40,
  60); NAS scale on the seen seeds (40 on five, 60 on four; scans and
  `stats` cut, D5); the choice: quota 40 (D7)
- [x] 4. The confirmation on fresh seeds 2035 and 2036: holds (D8; 0413)
- [x] 5. The outcome: quota 40 opt-in and recommended (decisions queue
  item 12); the option stays; the default unchanged
- [-] Quota 30's protocol and NAS runs: not run (R1.2, D5: the time box)
- [x] 6. Experiments 0410-0413, each written before the next; numbers
  check (Codex)
- [x] 7. Roadmap (item and queue item 12), design note §9,
  `AGENTS.md`, `docs/calibration.md`, decisions queue, notes "Session
  98", status; final checks (`check.sh`, both `regress --strict`
  identical with `s98-final`, the default's reports equal to session
  96's, digests unchanged); commit
