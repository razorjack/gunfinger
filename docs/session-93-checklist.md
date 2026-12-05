# Session 93 checklist

Updated as work completes. `[x]` done and committed, `[~]` in progress,
`[ ]` not started, `[-]` not done (with the reason). See `docs/brief-93.md`
for scope and rules.

## First

- [x] Reading (CLAUDE.md's list, item 16; the harness's invariant commands)
- [x] Brief, checklist and `CLAUDE.md` committed
- [x] Start checks: `work/bin/s93-start` built; `scripts/check.sh`; both
  regressions under the lock; version 0's sweep 2026 and two scans
  identical to session 91's (D3; the reports differ only in the rule's
  text)

## Steps

- [x] 1. The protocol script, checked by reproducing session 91's numbers
  for version 0 (0341: 4,950 right, 0 wrong, 149 related)
- [x] 2. `event-survival` under damage (high-pass 1 kHz, broadcast, an
  equal-level blend), true hits per second beside postings per second
- [x] 3. The variants (a magnitude bits; b low octaves; c finer frequency;
  d partners and density), each registered and committed before its
  screening run; the combination of those that pass (R0, R1; 0340).
  Frequency read finer than a bin (c2, refined event points) was not
  attempted: it changes the event points and needs a store of its own (D2)
- [x] 4. The protocol for the passing variants and the combination, the
  rule derived again for each (0343)
- [x] 5. The recommendation, by a criterion registered before step 4's runs
  (R2; 0344: `query-dense`)
- [x] 6. The count under a condition on supported time (no change; 0342,
  measured as a minimum span: 0136's first-to-last span, since the
  reports do not save the seconds holding hits)
- [x] 7. Experiments (0340-0345, numbers checked against the reports,
  D13); roadmap, design note, `AGENTS.md`
- [x] 8. Wrap-up: notes and handoff, status, final checks (both
  regressions identical, version 0's invariant reports identical to the
  start's, `scripts/check.sh` green, `docs/pair-verdicts.txt`
  unchanged), commit
