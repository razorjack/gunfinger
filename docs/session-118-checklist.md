# Session 118 checklist

Updated as work completes. `[x]` done and committed, `[~]` in progress,
`[ ]` not started, `[-]` not done (with the reason). See
`docs/brief-118.md` for scope and rules.

## First

- [x] Reading (CLAUDE.md's list as far as this session needs, tonight's
  common rules, the adviser's sections)
- [~] Brief, checklist and `CLAUDE.md` committed

## Steps

- [~] 1. Baselines timed alone on CPUs 12-15 and 28-31: the invariant
  pass and the full ladder, NAS scale and 262 tracks; the ladder's cost
  split into the part that grows with the rungs and the rest; the second
  index's memory and building
- [~] 2. Seen data: the recall ceiling by k per window and per play;
  the spread fixed (D4)
- [~] 3. The harness: `--rung-schedule`, `--rung-work`,
  `search::search_scheduled`; identity where every rung is chosen;
  review (Codex); commit
- [ ] 4. Registration committed; the runs: development mixes at NAS
  scale (A B B A, timed), at 262 tracks, fresh generated mixes (seed
  2180), new recordings at NAS scale if time allows
- [ ] 5. The union as a by-product
- [ ] 6. What a product would need; the ADR sketch in the decisions
  queue
- [ ] Experiments 0600 and up, each written before the next
- [ ] Design note section 28, roadmap, notes "Session 118", status
- [ ] Numbers review; fmt, clippy and the tests of the changed crates;
  the ladder's regression `listening-2026-12-15-linux --strict`
- [ ] `work/s118/WORK-DONE`
