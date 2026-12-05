# Session 89 checklist

Updated as work completes. `[x]` done and committed, `[~]` in progress,
`[ ]` not started, `[-]` not done (with the reason). See `docs/brief-89.md`
for scope and rules.

## First

- [x] Reading (First, item 1): CLAUDE.md's list, both papers, the core's
  pipeline, the harness's `sweep`, `survival` and `hash_cost`
- [x] Digest of `docs/pair-verdicts.txt` in
  `work/s89/pair-verdicts-start.txt`
- [x] Brief, checklist and `CLAUDE.md` committed (`3ad0934`)

## Steps

- [x] 1. The design note committed before any engine code; the turn ends
  with a summary and the points for a second opinion
- [x] 2. Version 0 in `gunfinger-core` (front end, event points and their
  store, triplet hashes, index, matcher), tested; `--engine` in the
  harness (`sweep`, `scan`, `query-cost`), with `invariant-store`,
  `invariant-stats`, `event-density` and `event-survival`
- [x] 3. The review (Codex `gpt-6.2-astra`, high; no usage limit), its
  ten findings fixed (the brief lists them), `scripts/check.sh` green,
  the commit
- [x] 4a. Event points and hashes without a search (0299), registered
  first: Q 51.4 taken (43.3% of query hashes meet over the turntable
  speeds, against 36.4%); the loser removed after a short review
- [x] 4b. The invariant store of the 262-track library and its index
  (0300): 265 records, 49.5 event points and 19.9 postings per second
- [x] 4c. Sweep seed 2026 with the invariant engine beside the ladder's
  (0301), under a provisional acceptance registered first: 540 of 540,
  no wrong answer; the three development mixes (0302): every track, no
  wrong entry
- [x] 4d. Cost per query beside the ladder's (0303): about a quarter of
  the ladder's time for a 30 s query
- [x] 5. Documents: `AGENTS.md`, the roadmap, `docs/references.md`, the
  next variants in the handoff
- [x] 6. Wrap-up: notes with the handoff, status, final checks
  (`scripts/check.sh`; both regressions identical with `--strict`;
  `docs/pair-verdicts.txt` unchanged; `git status` clean), commit
