# Session 94 checklist

Updated as work completes. `[x]` done and committed, `[~]` in progress,
`[ ]` not started, `[-]` not done (with the reason). See `docs/brief-94.md`
for scope and rules.

## First

- [x] Reading (CLAUDE.md's list, item 16; the core's search and lines;
  the harness's invariant commands, the verifier)
- [x] Session 92's texts moved into the shared files; its file deleted
  (`c2b6113`)
- [x] Brief, checklist and `CLAUDE.md` committed
- [x] Start checks: `work/bin/s94-start` built; `scripts/check.sh`; both
  regressions under the lock; version 0's sweep 2026 and two scans
  against session 93's start reports (all pass, D2)

## Steps

- [x] 1. The design, in the brief, committed before any code
- [x] 2. The code: the core's pass, `--invariant-confirm`, tests; review
  (Codex, D6); commit `83645db`
- [x] 3. The registration, committed before any scored run (`93a43c3`)
- [x] 4a. Calibration set, rule derived (585); seeds 2027-2029; half-bin
  (0360, 0361; key lock not run, D7)
- [x] 4b. NAS scale: sweep 2026 and the three development mixes (0362;
  R2 failed)
- [x] 4c. Shared panels' development halves (indexed, left out) (0364)
- [x] 4d. Generated mixes of seed 2026 and `robust` (0363)
- [x] 4e. Cost, alone on the machine (0365)
- [x] 5. Experiments 0360-0365; the code left the tree (`7f161e5`,
  reviewed)
- [x] 6. Documents: roadmap, design note (`AGENTS.md` and
  `docs/calibration.md` unchanged: the code and its rule left the tree)
- [x] 7. Wrap-up: notes, status, final checks (all pass), the numbers'
  review (D11), commit
