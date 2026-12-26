# 1282. New wrong files also appear on omission

[1280](1280-compatible-speeds.md), [commands](../session-206-checklist.md).
Per row and catalogue count 576 partial placements, 24 reused families.
Affected means a report with B or C. Each addition affected a previously
unaffected report. No drops, swaps or clearances. The same query-file
additions occurred with A indexed and omitted. Parentheses count families.

| Rule | Phase | B added | C added | New reports | Wrong files with A | Affected | Wrong files without A | Affected |
|---|---:|---|---|---|---|---|---|---|
| Shifted | 0 | 1 (1) | 6 (3) | 7 (3) | 43 → 50 | 39 → 46 | 43 → 50 | 39 → 46 |
| Shifted | 64 | 8 (2) | 1 (1) | 9 (3) | 39 → 48 | 33 → 42 | 42 → 51 | 36 → 45 |
| Default | 0 | 0 | 1 (1) | 1 (1) | 25 → 26 | 23 → 24 | 25 → 26 | 23 → 24 |
| Default | 64 | 7 (2) | 1 (1) | 8 (3) | 26 → 34 | 20 → 28 | 29 → 37 | 23 → 31 |

With A indexed at zero, shifted changed 61 reports. Of 51 filled
blanks, 45 named A alone, one AB, four AC and one C alone. One A
became AC. Nine B became AB, keeping the wrong file. Thus reports
with copies beside A rose from 27 to 42, substitutions fell from
12 to four. At +64, 63 blanks gained A and one B alone. Eight A-only
answers gained a copy. Beside rose from 33 to 41, substitutions from
zero to one. Default added one substitution at each phase (one to two,
zero to one). Beside stayed at 22 at zero and rose from 20 to 27 at +64.
On omission all unaffected answers were blank.

Early and late additions were 4/3, 4/5, 0/1 and 4/4 in table order.
In the descriptive trace check each newly confident copy gained a chain
from one added line. At zero six shifted additions needed the second
grid. One passed the first with 280 hits. At +64 eight passed the first,
two reaching 433 hits, and one needed the second. Even the default
fails. Counting only substitutions would hide most of the harm.
