# Session 92 checklist

Updated as work completes. `[x]` done and committed, `[~]` in progress,
`[ ]` not started, `[-]` not done (with the reason). See `docs/brief-92.md`
for scope and rules.

## First

- [x] Reading: CLAUDE.md's list (items 6, 13, 16), the core's
  `invariant`, `indexing`, `store`, `parallel`; the harness's
  `invariant`, `padding` and the NAS-scale sweep
- [x] Start digests in `work/s92/digests-start.txt`
- [x] Brief and checklist committed

## Steps

- [x] 1. `invariant-store --sources-from` (tested, reviewed, committed);
  the NAS store built under tmux, 40,666 records, none failed, 3.76 GB
  (two runs; the first stopped from outside at 15:07)
- [x] 2. The NAS-scale harness for the invariant engine and the
  measurements' code (`invariant-nas`), reviewed and committed; the
  registrations committed before any scored run (`56f853d`, `819d671`)
- [x] 3. The runs in `work/s92/` (version 0: stats, sweep, three scans,
  cost, the one-thread scan; (c) and (d): sweep and scans, (d)'s cost)
- [x] 4. Experiments: 0330 store and index at scale; 0331 version 0 at
  scale; 0332 (c) the pitch tied to the speed (fails); 0333 (d) the
  fullest buckets set aside (fails); 0334 the windows on threads; 0335
  the closing table. No third arm (neither change passed)
- [x] 5. Reviews before every code commit (Codex `gpt-6.2-sol`, high; the
  first merge's on Claude Opus 5.5, high, after Codex's usage limit),
  and of the experiments' numbers before the final commit (Codex)
- [x] Master merged again (`e15c043`, no conflict), reviewed, two
  fixes reviewed and committed (`18875cb`)
- [-] The duplicate (`invariant-other-store` and `--sources-from`) not
  joined: listed in the handoff (brief 92, 17:55)
- [x] 6. `docs/session-92-shared-entries.md`; final checks with
  `work/bin/s92-final/` (`scripts/check.sh`, both `regress --strict`
  under `flock`, the 262-track identity check, digests, `git status`);
  commit; tell the orchestrator
