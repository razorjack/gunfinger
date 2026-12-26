# 1283. All 67 missing chains reach refinement

[1280](1280-compatible-speeds.md), [commands](../session-206-checklist.md).
Within each 288-pair shifted comparison with A, restrict to a change
of A with no proposal on the miss (1271). Both cohorts span 19 of the
same 24 families. Each miss had legal raw links and none after distinct
selection. Counts below follow A on the previously missing placement.

| Phase | Misses | One / two lines added | Tied best pair | Proposed | Selected | Fitted | Reported | Confident | Clean |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 0 | 28 | 28 / 0 | 7 | 28 | 28 | 28 | 28 | 27 | 22 |
| 64 | 39 | 37 / 2 | 9 | 39 | 39 | 39 | 39 | 37 | 37 |

Each fit measured hits. No suppression or reporting loss. Every local
confidence decision agreed with the final name. At zero, 22 blanks
became A alone in 16 families. Two became AB or AC and three B became
AB. One stayed blank. At +64, 37 blanks became A alone in 19 families
and two stayed blank. These are nested counts within [1281](1281-compatible-results.md).

On the opposite placement all 28 and 39 original A proposals remained
selected, measured, reported and confident, with no added A lines.
At zero one of 24 clean answers gained C, leaving 23 clean. At +64
all 39 remained clean. The added wrong files include two on missing
members at zero and one on a previously successful member there.

Descriptive trace check. A returned on all 11 early and 16 of 17 late
misses at zero, on 19 of 20 early and 18 of 19 late at +64. Five at
each phase passed on the first grid. The other 22 and 32 needed the
second. At zero the remaining fit had 274 and 256 hits in two windows
each. At +64 one had 201 and 203 in two each, the other 271 in two
and 233 in three. The latter cannot combine grids to earn confidence.
Across all partial inputs, previously proposed chains and their
reported segments agreed for each such file under both selections.
