# Session 99 checklist

Updated as work completes. `[x]` done and committed, `[~]` in progress,
`[ ]` not started, `[-]` not done (with the reason). See `docs/brief-99.md`
for scope and rules.

## First

- [x] Reading (CLAUDE.md's list as far as this session needs: AGENTS.md,
  session rules, ADR 0026, brief 90 and notes "Session 90", experiments
  0310-0313 and 0400-0403, notes "Session 97", the reproduction note)
- [x] The run folder, both stores, the self-check on 3 references (D1-D3)
- [x] Brief, checklist, `CLAUDE.md`'s item 17 extended; commit

## Steps

- [x] 1. The registration, committed before any mix is queried (`74b10fe`)
- [x] 2. The runs: defaults and T' over the 1,212 mixes; R1 and R2 on
  the fixed sample (D4: one store copy per worker)
- [x] 3. The scoring script and its test; review (Codex `gpt-6.2-sol`,
  high); fixes; commit (`a142d88`, D5)
- [x] 4. Experiments 0420 (registration and setup), 0421 (the table by
  setting and variant), 0422 (misses and the differences from the
  invariant engine)
- [x] 5. Reproduction note extended
- [x] 6. Roadmap, notes "Session 99", status
- [x] 6. Numbers check (Codex `gpt-6.2-sol`, high; D6); `scripts/check.sh`
  green with `NO_GRAPHICS=1` (one test of the crates fails on this
  worktree's long path without it: notes "Final checks"); `git status`
  clean; `WORK-DONE`
