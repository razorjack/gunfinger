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
- [~] Start checks: `work/bin/s94-start` built; `scripts/check.sh`; both
  regressions under the lock; version 0's sweep 2026 and two scans
  against session 93's start reports

## Steps

- [x] 1. The design, in the brief, committed before any code
- [ ] 2. The code: the core's pass, `--invariant-confirm`, tests; review;
  commit
- [ ] 3. The registration, committed before any scored run
- [ ] 4a. Calibration set, rule derived; seeds 2027-2029; half-bin
- [ ] 4b. NAS scale: sweep 2026 and the three development mixes
- [ ] 4c. Shared panels' development halves (indexed, left out)
- [ ] 4d. Generated mixes of seed 2026 and `robust`
- [ ] 4e. Cost, alone on the machine
- [ ] 5. Experiments 0360 and up
- [ ] 6. Documents: roadmap, design note, `AGENTS.md`, calibration
- [ ] 7. Wrap-up: notes, status, final checks, commit
