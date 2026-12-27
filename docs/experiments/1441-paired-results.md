# 1441. Both saved runs reproduce the paired table separately

[1440](1440-paired-check.md) at `e3778f15`. Checked the 174 hashes and
each isolated copy before replay. Ran the [reader command](../publication/unmixdb-window-test.md#check-paired-starts-from-one-run)
with current sources and 63 files from v2, then with 63 from v3.
Each exited 0. Requesting the other matcher exited 1 in both directions
before reporting any counts. [Commands and logs](../session-222-checklist.md).

Each run covered 117 reused targets and 24 contexts. All 48 transition
cells matched the [paired study](../research/2026-12-27-placement-stability.md#which-pairs-changed-policy-outcome).
Both outputs agreed with [1361](1361-placement-results.md) and the
[overall CSV rows](../research/2026-12-27-placement-stability.csv).

| Method | Both | Earlier only | Later only | Neither | Changed |
|---|---:|---:|---:|---:|---:|
| Original | 856 | 394 | 296 | 1,262 | 690 |
| Search | 1,511 | 37 | 34 | 1,226 | 71 |
| Recount | 1,467 | 66 | 62 | 1,213 | 128 |

Of 2,808 blends, Recount completed 611 that Original found once
and reached 49 double misses at one start each. None gained both.
The 660 extra credits equal 3,062 minus 2,402.
The two overlap scores, file presence and sole-file credit agreed
on all 5,616 placements per method. No other files, false events or
names on matched omissions. No control plays entered this table.

This verifies the accounting on saved records. Equal tables cannot
establish identical individual decisions across matchers. That still
requires both runs as in 1360. No new searches or inference about
other delays or recordings. The 1080 result remains unresolved.
