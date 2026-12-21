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
- [ ] Check the scores against the recipe and an independent computation.
  Inspect discordant plays and record uncertainty.
- [ ] Review the aggregate result, check the diffs, commit and write S/WORK-DONE.

No Rust suite or scans under this assignment. Keep the 0850 inputs read-only.
