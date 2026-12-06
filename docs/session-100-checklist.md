# Session 100 checklist

Updated as work completes. `[x]` done and committed, `[~]` in progress,
`[ ]` not started, `[-]` not done (with the reason). See
`docs/brief-100.md` for scope and rules.

## First

- [x] Reading (CLAUDE.md's list as far as this session needs)
- [x] Brief, checklist and `CLAUDE.md` committed
- [x] Start regressions skipped: the start build is byte-identical to
  `s98-final`, the store digests unchanged (D1)

## Steps

- [x] 1. The reach of the hashes without a search (version 1 and quota
  40, turntable and key lock, 0.70-1.40); experiment 0430
- [x] 2. The search over a wider range (opt-in, off by default); the
  path-length test fixed; tests; review (Codex, D6); commit
- [x] 3. The registration committed before any scored run; experiment
  0431
- [x] 4. Runs: 262 tracks and NAS scale inside and outside the old
  range, the null, the cost; UnmixDB's open half (seen); the outcome
  (version 1 meets its registration, quota 40 fails R1(b) and C1 at NAS
  scale; brief D10, D12)
- [x] 5. Experiments 0432-0435, each written before the next; numbers
  check (Codex, D11), corrections applied; the NAS cost repeats cut
  (D7, D8)
- [x] 6. Roadmap (item and queue item 12), decisions queue item 13,
  design note section 10, `AGENTS.md`, notes "Session 100", status;
  final checks (`check.sh`, both `regress --strict` identical with
  `s100-final`, the default's reports equal to session 96's and 98's,
  digests unchanged); commit
