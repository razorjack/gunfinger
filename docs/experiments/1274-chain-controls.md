# 1274. The copies also gain and lose chains

[1270](1270-chain-discovery.md), [checks](../session-204-checklist.md).
Each catalogue and phase pairs 288 partial queries in the same 24
synthetic families. Report the two copies separately. The last two
columns count changes of confident file with only one chain.

| A | Phase | File | Both | Neither | Gained chain | Lost chain | Default +/− | Shifted +/− |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| In | 0 | B | 236 | 17 | 18 | 17 | 0/0 | 0/0 |
| In | 0 | C | 194 | 41 | 25 | 28 | 1/0 | 2/2 |
| Out | 0 | B | 238 | 15 | 18 | 17 | 0/0 | 0/0 |
| Out | 0 | C | 193 | 42 | 27 | 26 | 1/0 | 2/2 |
| In | 64 | B | 210 | 22 | 35 | 21 | 0/1 | 1/1 |
| In | 64 | C | 202 | 27 | 29 | 30 | 0/0 | 0/0 |
| Out | 64 | B | 215 | 20 | 33 | 20 | 0/1 | 1/1 |
| Out | 64 | C | 199 | 23 | 33 | 33 | 0/0 | 0/0 |

At zero both catalogues had 88 one-sided copy chains in 84 queries.
At +64 the counts were 115 in 106 with A and 119 in 109 without it.
Each comparison spans all 24 families. See [1261](1261-short-results.md)
for changes including those with two fits. Only the indexed A partial
comparison tests the mechanism before merging.

Each control gives 144 pairs per phase and catalogue. Unrelated cues,
D and unshared cues without A never had a chain. On unshared cues
with A, only A did. It had both chains on all pairs at zero. At +64,
88 had both, 23 neither, 19 gained and 14 lost a chain. Of those
gains and losses 15 and seven changed shifted credit, two and one
default. On fully shared cues all indexed A, B and C are compatible.
With A, B/C had 14 and 43 one-sided chains in 14 and 41 pairs.
Without A, 13 and 40 in 13 and 39. No new searches on controls.
