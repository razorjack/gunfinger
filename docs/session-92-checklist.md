# Session 92 checklist

Updated as work completes. `[x]` done and committed, `[~]` in progress,
`[ ]` not started, `[-]` not done (with the reason). See `docs/brief-92.md`
for scope and rules.

## First

- [x] Reading: CLAUDE.md's list (items 6, 13, 16), the core's
  `invariant`, `indexing`, `store`, `parallel`; the harness's
  `invariant`, `padding` and the NAS-scale sweep
- [x] Start digests in `work/s92/digests-start.txt`
- [~] Brief and checklist committed

## Steps

- [~] 1. `invariant-store --sources-from` (tested, reviewed, committed);
  the NAS store built under tmux (`s92-store`), its records, failures,
  time and size recorded
- [ ] 2. The NAS-scale harness for the invariant engine and the
  measurements' code, reviewed and committed; the registration committed
  before any scored run
- [ ] 3. The runs in `work/s92/`
- [ ] 4. Experiments: 0330 store and index at scale; 0331 version 0 at
  scale; the parallel search; at most two changes; the closing table
- [ ] 5. Reviews before every code commit (Codex `gpt-6.2-sol`, high), and
  of the experiments' numbers before the final commit
- [ ] 6. `docs/session-92-shared-entries.md`; final checks with
  `work/bin/s92-final/` (`scripts/check.sh`, both `regress --strict`
  under `flock`, digests, `git status`); commit
