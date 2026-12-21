# Session 174 checks

- [x] Clean branch and base as in [brief](brief-174.md). Read startup,
  history, methods and private proposal. Only version checks on the
  named inputs before registration. Affinity 0,1, nice 19, idle I/O.
- [x] Synthetic tests, import and default checks, independent read-only
  review. Inspect working and staged changes and both verdict diffs.
  Commit 1050, write full revision to `$S/REGISTERED`.
- [ ] Run the inventory, verify exit and totals, assess missing exposure
  and outline independent screening. Obtain a fresh aggregate review.
- [ ] Recheck, inspect both diffs and commit. Write only the full head
  to `$S/WORK-DONE`. No merge.

From the assigned worktree, M is the main checkout, S is `$M/work/s174`,
and R is `$M/work/day-2026-12-21/run174-175` (absolute). One process
at a time under the wrapper, including reviews with `174-review`.
No full suite because it reads restricted inputs.

```sh
"$R" 174 python3 -B -m unittest discover -s scripts/analysis -p test_passage_inventory.py
"$R" 174 python3 -B scripts/analysis/passage_inventory.py --help
"$R" 174 python3 -B scripts/analysis/passage_inventory.py --inventory
```

Registration review led to the cross-tabulation of both screens, a
namespace check across all members, separate alias losses, missing-time
handling, a synthetic inventory and a revision check. All 11 synthetic
tests pass. Import and help perform no data reads.
