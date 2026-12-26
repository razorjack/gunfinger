# 1271. A link disappears when the search keeps distinct lines

[1270](1270-chain-discovery.md) at `fde78293`, [commands](../session-204-checklist.md).
The 1260 score matched byte for byte. All 1,152 release reports,
traces, posting reconstructions for A and link checks passed. Each
phase pairs 288 partial cues across 24 reused calibration families.
Count discovery once. The two commands agreed through selection.
Every A proposal survived first-pass suppression and reached refinement.
Gain means late only.

| Phase | A chains | Pairs | Families | Shifted A gains / losses | Default A gains / losses |
|---|---|---:|---:|---:|---:|
| 0 | Both | 231 | 24 | 2 / 10 | 2 / 6 |
| 0 | Neither | 19 | 11 | 0 / 0 | 0 / 0 |
| 0 | Gain | 17 | 11 | 11 / 0 | 2 / 0 |
| 0 | Loss | 21 | 13 | 0 / 17 | 0 / 3 |
| 64 | Both | 228 | 24 | 0 / 16 | 0 / 9 |
| 64 | Neither | 15 | 9 | 0 / 0 | 0 / 0 |
| 64 | Gain | 24 | 13 | 20 / 0 | 5 / 0 |
| 64 | Loss | 21 | 11 | 0 / 19 | 0 / 1 |

All 144 aligned pairs per phase had both chains. On the offset side
(unique part first at zero, last at +64) A lacked a chain at 76 and
75 individual placements, in 23 and 22 families. Every placement
had linkable lines at unit speed before merging. At every absence
multiple windows still held lines after merging but none could link.
No chain was lost to competition in traceback or suppression.
Of the retained legal links, 698/843 and 717/862 entered A chains.
One tie in end scores at phase zero, no ties for best predecessor.
Across paired fits the selected chain changed beyond translation
tolerance in 95 and 91 pairs.

Thus distinct selection removed every usable link in all 28 primary
and 39 control changes (19 families each), and also in the ten and
six one-sided pairs that never earned shifted credit. Both majority
tests for this stage passed. See [why](1272-chain-winners.md),
[exchange](1273-chain-exchange.md) and [controls](1274-chain-controls.md).
