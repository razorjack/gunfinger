# Session 106 checklist

Updated as work completes. `[x]` done and committed, `[~]` in progress,
`[ ]` not started, `[-]` not done (with the reason). See
`docs/brief-106.md` for scope and rules.

## First

- [x] Reading (CLAUDE.md's list as far as this session needs)
- [x] Brief, checklist and `CLAUDE.md` committed
- [x] Start regressions: the start build is not byte-identical to
  `s107-final`, so both ran (D1): both identical to their baselines

## Steps

- [x] 1. The store checked: 40,666 records, the ladder store's names
  and sources, every record of the candidate's profile, no source of
  the held-out broadcast, listing digest `41d836a087b8...`; build
  `s106-a` and its digests recorded
- [x] 2. N1-N4 as registered, each run once, with `--chain-windows`:
  seen seeds 2026, 2031-2034 (N1); fresh seeds 2067, 2068 (registered)
  and 2080, 2081 (the prompt's; D2) for the base, the candidate and the
  ladder (N2-N4); N1 fails (1.68), N2 and N3 hold (0490, 0491)
- [x] 3. Counts that decide nothing: A58 on the fresh sweeps; costs at
  NAS scale; the hits a right answer gathers (0492)
- [x] 4. The outcome over both sizes: N1 failed, so `refined` left the
  tree (`dbd3e1f`, reviewed by Codex, D6-D7); stores kept (0493)
- [x] 5. Experiments 0490-0493, each written before the next
- [x] 6. Roadmap ("The invariant engine", queue item 12), design note,
  `docs/calibration.md`, decisions queue, notes "Session 106" with its
  index line and handoff, `docs/status.md`, this checklist
- [x] Numbers check (Codex `gpt-6.2-sol`, high) before the final commit
  (ten findings, nine taken; D9)
- [x] 7. `WORK-DONE`; the merge of master after `MERGE-NOW`; `s106-final`;
  `scripts/check.sh`; both `regress --strict`; identity reports;
  digests; `git status` clean; `READY-TO-MERGE`
