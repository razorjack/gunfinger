# Session 106 checklist

Updated as work completes. `[x]` done and committed, `[~]` in progress,
`[ ]` not started, `[-]` not done (with the reason). See
`docs/brief-106.md` for scope and rules.

## First

- [x] Reading (CLAUDE.md's list as far as this session needs)
- [x] Brief, checklist and `CLAUDE.md` committed
- [~] Start regressions: the start build is not byte-identical to
  `s107-final`, so both run (D1), in the ladder's queue

## Steps

- [x] 1. The store checked: 40,666 records, the ladder store's names
  and sources, every record of the candidate's profile, no source of
  the held-out broadcast, listing digest `41d836a087b8...`; build
  `s106-a` and its digests recorded
- [~] 2. N1-N4 as registered, each run once, with `--chain-windows`:
  seen seeds 2026, 2031-2034 (N1); fresh seeds 2067, 2068 (registered)
  and 2080, 2081 (the prompt's; D2) for the base, the candidate and the
  ladder (N2-N4)
- [ ] 3. Counts that decide nothing: A58 on the fresh sweeps; costs at
  NAS scale; the hits a right answer gathers
- [ ] 4. The outcome over both sizes, and what it means for `refined`
- [ ] 5. Experiments 0490-0493, each written before the next
- [ ] 6. Roadmap ("The invariant engine", queue item 12), design note,
  `docs/calibration.md`, decisions queue, notes "Session 106" with its
  index line and handoff, `docs/status.md`, this checklist
- [ ] Numbers check (Codex `gpt-6.2-sol`, high) before the final commit
- [ ] 7. `WORK-DONE`; the merge of master after `MERGE-NOW`; `s106-final`;
  `scripts/check.sh`; both `regress --strict`; identity reports;
  digests; `git status` clean; `READY-TO-MERGE`
