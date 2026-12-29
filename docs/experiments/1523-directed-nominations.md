# 1523. The second nomination is often different

[1520](1520-version-opportunities.md), [capture](1522-nomination-replay.md).
Use the original solo cue. Each ordered version pair asks whether C
nominates A on A's cue and again on C's cue. First and reverse follow
plan order. Pair includes only those two family files. Crowded has all
32. All 18 directions return C at possible or better on both cues in
both indexes. Counts after confidence require both plays except in the
two columns explicitly counting a single play. Eligible requires the
exact other file to qualify for nomination on each.

| Index and order | Directions | Confident C on A | Confident C on C | Both confident | Eligible | Both choose A | Usable on both | Families reached |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Pair first | 9 | 5 | 8 | 5 | 5 | 5 | 5 | 3 |
| Pair reverse | 9 | 4 | 9 | 4 | 4 | 4 | 4 | 2 |
| Pair union | 18 | 9 | 17 | 9 | 9 | 9 | 9 | 3 |
| Crowded first | 9 | 5 | 8 | 5 | 5 | 2 | 2 | 2 |
| Crowded reverse | 9 | 3 | 9 | 3 | 3 | 0 | 0 | 0 |
| Crowded union | 18 | 8 | 17 | 8 | 8 | 2 | 2 | 2 |

Seven source and seven candidate recordings contribute to the nine.
Four pairs pass both orders, one passes one and four pass neither.
Crowded keeps two of the nine directions, one each from two pairs.
One loss occurs before nomination. In six C still nominates A on A's
cue but another file wins on C's cue at equal run length and higher
hits. Three are copies of C, one a copy of A and two other family files.
On C's own cue alone 17/18 choose A in Pair and 5/18 in Crowded.

Including controls gives 11/26 and 3/26. The extra successes are shared
links (2/4 and 1/4), never weak links (0/4 in each). The independent
join agrees by arm and ordered pair. These are exposed analogues only.
See the [study](../research/2026-12-29-version-opportunities.md).
