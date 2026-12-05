# Session 91 checklist

Updated as work completes. `[x]` done and committed, `[~]` in progress,
`[ ]` not started, `[-]` not done (with the reason). See `docs/brief-91.md`
for scope and rules.

## First

- [x] Reading (CLAUDE.md's list, item 16; the panels' experiments; the
  harness's commands)
- [x] Brief, checklist and `CLAUDE.md` committed
- [x] `work/bin/s91-start` built, byte-identical to `s89-final`; start
  regressions skipped (brief, D1)

## Steps

- [x] 1. The harness under `--engine invariant`: `scan --leave-out`,
  `robust`, `mixes`, `seconds`, `shared`, the sweep at chosen speeds and
  key-locked, a margin report; reviewed, committed
- [x] 2. The acceptance rule from sweep 2026, the Stakka scan and its
  leave-outs; registered and committed before step 3
- [x] 3a. Sweep seeds 2027-2029, both engines
- [x] 3b. The half-bin speeds, seed 2026
- [x] 3c. Key lock: the sweep's panel key-locked; `robust`'s key-lock
  conditions
- [x] 3d. `robust`, every condition
- [x] 3e. Generated mixes (seed 2026); `seconds` (no fresh seed: time)
- [x] 3f. The 2003 and Nocny scans under the rule
- [x] 3g. The shared panels' development halves (`shared`; `shared-mixes` not run: D10)
- [x] 4. Experiments (0304-0309, 0320-0321), the closing table (0321); numbers reviewed against the reports (D12)
- [x] 5. Documents: roadmap, `docs/calibration.md`, `AGENTS.md`
- [x] 6. Wrap-up: notes and handoff, status, final checks (both regressions identical, `scripts/check.sh` green, the product's Stakka report identical, digests unchanged), commit
