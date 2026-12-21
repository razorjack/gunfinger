# Session 169 checks

Base `f2cc8d38`, branch `s169-public-rescues`. Use the December 21
`run169-170 169` wrapper from the main checkout for all runs (affinity
0–3 verified). S is its `work/s169`. All jobs are short and foreground.

- [x] Check base, data restrictions, prior registration and public definition.
  The design and digest list match 0850 and 0854. Six evidence files have
  702 present and 144, 144, 138, 138, 138 omitted-fold rows.
  Save their hashes and the present report's in S/inputs.sha256.
- [x] Review the plan and code, run synthetic Python tests, commit and
  write S/REGISTERED before measuring the intersection.
  S/tests.log records 30 tests. After review S/tests-reviewed.log records
  32, including the direct 5 s check and a clamped candidate. Both exit 0.
- [x] Check the scores against the recipe and an independent computation.
  Inspect discordant plays and record uncertainty.
- [x] Review the aggregate result, check the diffs, commit and write S/WORK-DONE.

No Rust suite or scans under this assignment. Keep the 0850 inputs read-only.

## Commands and logs

From this checkout, set M to the main checkout and run the commands
below with `$M/work/day-2026-12-21/run169-170 169` before each
`bash`. S/job sets a local temporary directory and records resources
and exit status in S/NAME.log.

```sh
S=$M/work/s169
P=$M/work/s141
bash "$S/job" tests-reviewed python3 -m unittest scripts/analysis/test_{public_rescues,unmixdb_window,window_rules}.py
bash "$S/job" replay python3 -IB scripts/analysis/public_rescues.py "$P/plays" "$P/runs" > "$S/rescues.json"
bash "$S/job" audit python3 -IB "$S/audit.py" "$P" "$S" > "$S/audit.txt"
bash "$S/job" recipe python3 -IB "$S/recipe.py" "$P" > "$S/recipe.txt"
```

The independent count matches all 702 plays and both bootstrap limits.
The recipe check calls the unchanged scorer without a cost file.
All four commands exited 0. Both verdict diffs were empty.
