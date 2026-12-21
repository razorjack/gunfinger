# Session 177 checks

- [x] Verify [base and scope](brief-177.md), clean start, CPUs 0,1,
  nice 19 and idle I/O. Use run177 177 throughout, 177-review for review.
- [x] Trace saved scores, design and historical credit.
- [x] Test synthetic cases, review proof and code, commit 1070 before scoring.
- [ ] Verify controls and replay each permitted branch separately.
- [ ] Review aggregates and handoff, check verdict diffs, commit locally.

M=/home/razorjack/Projects/opensource/gunfinger, D=$M/work/day-2026-12-22,
S=$M/work/s177. From the worktree root, with those paths set, run serially.

```sh
(cd scripts/analysis && "$D/run177" 177 python3 -B -m unittest test_hit_sufficiency test_fixed_hit_replay test_public_rescues test_scoring_audit)
"$D/run177" 177 python3 -IB scripts/analysis/hit_sufficiency.py public "$M/work/s176/repeat" > "$S/public.json"
"$D/run177" 177 python3 -IB scripts/analysis/hit_sufficiency.py private > "$S/private.json"
```

Use tmux gf177-public-a and gf177-private-a with the wrapper inside,
`/usr/bin/time -v`, S/{public,private}.log and final EXIT lines.
First synthetic run passed 37 tests (S/tests.log). Skip the full suite
because it reads unassigned inputs.

Independent Sol high review confirmed the proof. Compare A and B to the
survivors as well, test a changed winner, and stop if any rescue lacks
the single measured target fit verified in 1031.
