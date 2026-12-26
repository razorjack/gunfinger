# 1262. Most source changes lack a fit at one end

[1260](1260-short-timing.md), [results](1261-short-results.md),
[commands and tests](../session-203-checklist.md). Count changed
confident files across 288 pairs from 24 reused families per row.
A late-only chain gained credit, an early-only one lost it. On two
fits, show which requirement failed on the grid that passed at the
other end. Restored requires all translated winners and the early
local decision on equivalent fits with the frame control.

| File | Rule | Phase | Late only | Early only | Hits | Windows | Both | Restored |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| A | Default | 0 | 2 | 3 | 4 | 3 | 1 | 6 |
| A | Default | 64 | 5 | 1 | 4 | 4 | 1 | 6 |
| A | Shifted | 0 | 11 | 17 | 6 | 4 | 2 | 10 |
| A | Shifted | 64 | 20 | 19 | 7 | 7 | 2 | 12 |
| B/C with A | Default | 0 | 1 | 0 | 3 | 1 | 0 | 3 |
| B/C with A | Default | 64 | 0 | 1 | 0 | 0 | 1 | 1 |
| B/C with A | Shifted | 0 | 2 | 2 | 4 | 1 | 0 | 3 |
| B/C with A | Shifted | 64 | 1 | 1 | 0 | 5 | 2 | 7 |
| B/C without A | Default | 0 | 1 | 0 | 3 | 1 | 0 | 3 |
| B/C without A | Default | 64 | 0 | 1 | 0 | 3 | 1 | 4 |
| B/C without A | Shifted | 0 | 2 | 2 | 4 | 1 | 0 | 3 |
| B/C without A | Shifted | 64 | 1 | 1 | 0 | 8 | 2 | 10 |

The primary test failed. Only 10 of 40 A changes qualified. Among
12 crossings on two fits all changed phase, five changed chain
and two changed alignment. The ten equivalent fits recovered one
gain and nine losses. Seven kept the same chain. On different alignments
one more crossing disappeared. One new crossing appeared among
previously stable pairs. Neither counts as restoration.

Every proposed chain reached a reported segment. No suppression,
weak or empty fit, grouping or multiplicity hid a crossing. Of 288
primary pairs, A had both chains on 231, neither on 19, only early
on 21 and only late on 17. Refinement cannot account for the missing
chains. The probe never reselects or writes a changed report.
