# Session 97 checklist

Updated as work completes. `[x]` done and committed, `[~]` in progress,
`[ ]` not started, `[-]` not done (with the reason). See `docs/brief-97.md`
for scope and rules.

## First

- [x] Reading (CLAUDE.md's list as far as this session needs; ADR 0004,
  ADR 0026; the roadmap's two items; notes of sessions 90, 92, 93, 95;
  the harness's `mixes` scoring)
- [x] Brief, checklist and `CLAUDE.md`'s new reading item committed
- [x] Start regressions with `s97-a` (not byte-identical to `s95-final`,
  so run): both identical

## Steps

- [x] 2. The split, from the listings, before any extraction (D1)
- [x] 1. The dataset described; sizes, SHA-256, source; experiment 0400
- [x] 3. The converter script, the harness command, the stores and
  clusters (D2, D3); review (Codex `gpt-6.2-sol`, high; D5); `fdaa111`
- [x] 4. The registration, committed before the first scored run
  (`011d1b2`, amended before any run in `fdaa111`)
- [~] 5. The runs (tmux `s97-runs`) and experiments 0401 and up
- [~] 5b. (If time allows) the 262-track collection as distractors
  (stores built; tmux `s97-runsd` queued after the runs)
- [x] 6. Lists and the plain truth table under `work/s97/lists/`
- [x] 7. Reproduction note `docs/research/2026-12-06-unmixdb-reproduction.md`
- [ ] 8. Roadmap, notes, status; numbers check (review)
- [ ] 9. Merge of master after session 96; final checks; `READY-TO-MERGE`
