# Session 96 checklist

Updated as work completes. `[x]` done and committed, `[~]` in progress,
`[ ]` not started, `[-]` not done (with the reason). See `docs/brief-96.md`
for scope and rules.

## First

- [x] Reading (CLAUDE.md's list as far as this session needs)
- [x] Brief, checklist and `CLAUDE.md` committed
- [x] Start regressions skipped: the start build is byte-identical to
  `s95-final` (D1)

## Steps

- [x] 1. Housekeeping: (a) `seconds` scores an invariant report only
  under the profile and rule it records (D2, D7); (b) plain
  `event-survival`'s pooled sections; (c) one route for the other
  library's invariant records (`invariant-store --sources-from`)
- [x] 2. Version 1 the default; version 0 by name; reproduction checks
  (0343's `query-dense` row exactly; version 0's reports; D8); review
  (Codex, D7); commit; experiment 0390
- [x] 3a. The classes, defined in the brief before any run of step 3
- [x] 3b. The data already seen, three engines; version 1's NAS rule (67; 0391)
- [x] 3c. The registration committed (R1-R3); seeds 2033 and 2034 at NAS scale
- [x] 3d. The outcome: R1 holds, R2 fails by one query; the NAS rule stays open (D10; 0393)
- [x] 4. The hash's specificity at NAS scale, both engines (0392)
- [x] 5. Experiments 0390-0393; numbers check (Codex)
- [x] 6. Roadmap, `AGENTS.md`, notes, status; final checks (`check.sh`
  green, both `regress --strict` identical, digests unchanged); commit
