# 1440. Can a reader check the paired table from one run?

Retrospective verification of [1361](1361-placement-results.md) on the
same 117 targets, 24 contexts and 2,808 blends. No new efficacy test.
Verify the 213 manifest SHA-256
`135395667a900914f44ca5e8cacea471fc8e2beada89aeb3f9617a4956b1a9d5`
and every listed hash. Copy only one version's required files to a
clean directory R. Repeat separately for historical v2 and corrected
v3. No pair archive, recordings, other run or session markers in R.

```sh
python3 -IB scripts/analysis/check_paired_starts.py --matcher v2 R
```

Use `--matcher v3` for the corrected copy. Require the matching
version and score pins, four designs, three summary pins and fit totals.
For retained copies also require the precomputed aggregate digest of
the 18 evidence files per run (S/retained.py). Replay all 5,616
placements and their matched omissions. Check the reports and saved
vectors as in 1350. Use the fixed schedule, pair by target, length,
slot and join, and order by start sample as in 1360. Keep exact-file
positive overlap at 240 hits in three windows. Require best IoU at
least 0.30, file presence and sole-file credit to give identical
decisions. Require blank misses, no false events and blank omissions.

Check every cell of the three [transition matrices](../research/2026-12-27-placement-stability.md#which-pairs-changed-policy-outcome)
including zeros. Expect the three four-way rows in 1361, with 690,
71 and 128 changes. Count 611 completions and 49 first credits from
Original to Recount, no gain of both starts from a double miss.
Compare emitted rows independently with the aggregate CSV and 1361.
Reversing the requested version must fail without disclosure. Stop
on unexpected differences. The check cannot compare individual
queries across versions or establish that a search was run correctly.
