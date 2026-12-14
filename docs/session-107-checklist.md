# Session 107 checklist

Updated as work completes. `[x]` done and committed, `[~]` in progress,
`[ ]` not started, `[-]` not done (with the reason). See
`docs/brief-107.md` for scope and rules.

## First

- [x] Reading (CLAUDE.md's list as far as this session needs)
- [x] Brief, checklist and `CLAUDE.md` committed

## Steps

- [x] 1. The measurement: the ladder's exact pair hashes at each
  invariant detection's alignment, per window and in total, with decoys;
  opt-in; tests; review (Codex); commit
- [x] 2. The separation on seen data at 262 tracks and NAS scale
  (sweeps, wide sweeps of seed 2037, the three development scans,
  generated mixes); 0500, 0501. Cut under load (D7): NAS sweeps 2035
  and 2037 wide key lock, the 262-track sweep 2035
- [x] 3. The joint rule and its bars registered and committed before any
  fresh run (0502)
- [x] 4. Fresh runs (seeds 2090-2099) and UnmixDB's open half under the
  frozen rule (0503, 0504); seeds 2090-2093 used, no key-locked panel
  (D8); at nice 15, two runs at once (D10)
- [x] 5. The outcome by the registration (0505); the code kept opt-in or
  removed (reviewed): J met, kept opt-in, nothing to remove
- [x] 6. Experiments, each written before the next
- [x] 7. Roadmap, design note, `AGENTS.md` if needed, notes "Session
  107" with the handoff, status, this checklist
- [~] 8. WORK-DONE; the merge of master after MERGE-NOW;
  `scripts/check.sh`; both `regress --strict` under the lock with
  `s107-final`; the default's reports identical to session 98's; stores
  and `docs/pair-verdicts.txt` unchanged; numbers check (Codex, done: D11);
  `git status` clean; READY-TO-MERGE
