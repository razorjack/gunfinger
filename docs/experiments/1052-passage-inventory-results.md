# 1052. Ten families to investigate, none certified independent

[1050](1050-passage-inventory.md) with [1051](1051-passage-measurements.md),
[command](../session-174-checklist.md) at `80aae4d1`, exit 0. All 23 digests
and cutoff checks passed. Of 17,120 directed rows, 16,328 are within
duplicate clusters. Of 792 across clusters, 11 meet the raw 80% join
rule and are excluded. None of the 792 lacks usable span bounds.

At ≥20 s on both clocks, subtract exposure cumulatively. Direct counts
exclude either endpoint. Whole counts exclude any exposed member via
all stored links. Pairs are unordered. Components use the full graph.

| Excluded through | Clusters excluded | Direct rows | Files | File pairs | Clusters left on pairs | Cluster pairs | Components | Whole rows | Whole cluster pairs / components |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Before 151 | 9,388 | 86 | 102 | 65 | 85 | 43 | 42 | 77 | 37 / 37 |
| Before 153 | 12,388 | 71 | 86 | 56 | 71 | 36 | 35 | 62 | 30 / 30 |
| Played in 153 | 13,788 | 29 | 37 | 21 | 32 | 16 | 16 | 25 | 14 / 14 |
| Plus surroundings | 15,188 | 29 | 37 | 21 | 32 | 16 | 16 | 25 | 14 / 14 |
| Plus relatives | 16,117 | 19 | 24 | 13 | 22 | 11 | 11 | 18 | 10 / 10 |

At the first and last steps either clock alone or a 30-hit floor gives
the same direct counts. Propagating through 0940 measured links leaves
43 and 11 unordered cluster pairs. Through 0297's coverage/hit subset
the corresponding counts are 40 and 10 unordered cluster pairs. Raising
raw coverage to 40% leaves zero. All 445 measured endpoint clusters
and all 529 in the wider provenance union are already excluded at step
one. None of the 43 pairs touches either group. Neither the 79 candidates
nor the precise 504-cluster union is independently reproduced.

No further loss to namespace or possible aliases (overlap zero).
Every duration floor from 1050 gives 18 rows, 22 files, 12 file pairs,
20 clusters and ten cluster pairs in ten components, also at ≥30 hits.
Requiring both the duration floor and ≥30 hits in each direction
on the same file pair leaves 12 rows, 12 files, six file pairs,
12 clusters and six cluster pairs in six components at each floor.

These are alignments selected by the detector. No qualifying common
region or independence has been verified. See the [audit and proposed
study](../research/2026-12-21-shared-passage-feasibility.md).
