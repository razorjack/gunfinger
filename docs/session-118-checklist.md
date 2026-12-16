# Session 118 checklist

Updated as work completes. `[x]` done and committed, `[~]` in progress,
`[ ]` not started, `[-]` not done (with the reason). See
`docs/brief-118.md` for scope and rules.

## First

- [x] Reading (CLAUDE.md's list as far as this session needs, tonight's
  common rules, the adviser's sections)
- [x] Brief, checklist and `CLAUDE.md` committed

## Steps

- [x] 1. Baselines timed alone on CPUs 12-15 and 28-31: the invariant
  pass and the full ladder, NAS scale and 262 tracks; the ladder's cost
  split into the part that grows with the rungs and the rest; the second
  index's memory and building (0600); the stop rule's estimate (73%)
  fails the 50% budget (D9)
- [x] 2. Seen data: the recall ceiling by k per window and per play;
  the spread fixed (D4, 0601)
- [x] 3. The harness: `--rung-schedule`, `--rung-work`,
  `search::search_scheduled`; identity where every rung is chosen;
  review 1 (Codex); commit `aea206c`
- [x] 4. Registration (0602) with its scorers, review 2, commit
  `bb5ae19`; the runs: A (0603), B and C (0604); UnmixDB not run (D13);
  new recordings at NAS scale not run (D10)
- [x] 5. The union as a by-product (0605)
- [x] 6. What a product would need; the ADR sketch in the decisions
  queue (item 15)
- [x] Experiments 0600-0605, each written before the next
- [x] The variant left the tree (D12)
- [x] Design note section 28, roadmap, notes "Session 118", status
- [x] Numbers review (Codex), corrections taken (D14)
- [x] fmt, clippy and the tests of the changed crates (on the code
  under test); the ladder's regression not needed (the final code
  equals master's)
- [x] `work/s118/WORK-DONE`
