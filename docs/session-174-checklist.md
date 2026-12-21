# Session 174 checks

- [x] Clean branch and base as in [brief](brief-174.md). Read startup,
  history, methods and private proposal. Only version checks on the
  named inputs before registration. Affinity 0,1, nice 19, idle I/O.
- [x] Synthetic tests, import and default checks, independent read-only
  review. Inspect working and staged changes and both verdict diffs.
  Commit 1050, write full revision to `$S/REGISTERED`.
- [x] Run the inventory, verify exit and totals, assess missing exposure
  and outline independent screening. Obtain a fresh aggregate review.
- [x] Recheck, inspect both diffs and commit. Write only the full head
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

The initial registration `fb05667adb36e0733910e47170d63763d9589363`
stopped on the measurement comparison (`$S/run.log`, exit 1).
[1051](experiments/1051-passage-measurements.md) records the diagnostic
and amendment before candidate counts. Preserve both registrations.
The amendment review added checks for invalid coverage and speed even
when equal, a validity transition test and a clean amendment check.
All 13 synthetic tests pass.

Amended registration `80aae4d186fc9589a56dd45c0967d5b041fc86b5`.
Both runs used `/usr/bin/time -v` inside the wrapper, with stdout,
stderr and the exit line in private logs. `$S/run-1051.log` ends in
exit 0. No detached jobs. The output files are exclusive creates.
Preserve them. A separately authorised replay requires the registered
checkout and the original output paths free after archiving.

The final read-only review verified 1052 against the aggregate and
reran all 13 synthetic tests. It did not inspect private records,
digests or exit logs. Clarified unordered cluster pairs and reciprocal
thresholds. `"$R" 174 python3 -B "$S/verify.py"` checked the table,
aggregate arithmetic, duration and exclusion checks, note lengths and
links. Working and staged checks include both verdict diffs.
