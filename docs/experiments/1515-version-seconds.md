# 1515. How much agrees within each second?

[1512](1512-version-differences.md), same 0% result from
[1510](1510-version-layers.md). After review, show each second in the
three thirds. Add the row offset to the column start for query time.
Entries give agreement as % of active cells, then counts of anchored
excess cells on the candidate and query sides. Use the same passage
offsets and floor. See the [replay](../session-229-checklist.md#replay).

| Offset (s) | From 0 s | From 10 s | From 20 s |
|---:|---:|---:|---:|
| 0 | 90.9 / 0 / 0 | 83.2 / 2 / 0 | 86.1 / 2 / 0 |
| 1 | 31.2 / 0 / 0 | 87.3 / 7 / 0 | 89.4 / 1 / 0 |
| 2 | 57.4 / 6 / 12 | 84.9 / 0 / 0 | 88.0 / 0 / 2 |
| 3 | 89.2 / 0 / 0 | 43.2 / 3 / 5 | 69.8 / 1 / 9 |
| 4 | 82.1 / 5 / 0 | 89.5 / 0 / 0 | 68.9 / 0 / 6 |
| 5 | 81.8 / 8 / 0 | 80.2 / 3 / 0 | 91.4 / 0 / 4 |
| 6 | 88.4 / 5 / 0 | 85.3 / 13 / 0 | 77.7 / 1 / 2 |
| 7 | 83.7 / 0 / 0 | 86.0 / 3 / 0 | 92.6 / 1 / 0 |
| 8 | 85.3 / 0 / 3 | 88.6 / 0 / 0 | 89.3 / 2 / 0 |
| 9 | 91.3 / 1 / 0 | 88.3 / 0 / 0 | 86.9 / 0 / 8 |

An anchor already requires an agreeing neighbour. The 17 seconds
with anchored candidate excess therefore supply no independent count
of shared material. The extent of agreement varies. At 16 s, 85.3%
agree alongside 13 candidate excesses. At 13 s, only 43.2% agree
and excess runs both ways. Adjacent cells can reflect the same event.
