# 1285. Controls and indistinguishable cues

[1280](1280-compatible-speeds.md), [commands](../session-206-checklist.md).
Each control has 288 placements per row, 144 pairs in the same 24
families. Every unrelated query stayed blank. So did every unshared
query without A. With A, unshared queries named only A or nothing.
Default at zero kept 129, at +64 went from 119 to 122 (three families
gained). Shifted kept 259 at zero, at +64 rose from 178 to 239 (21
families gained). No source losses. Shifted unshared A disagreements
at +64 fell from 28 to seven, 22 resolved and one new.

On identical cues substitution reproduces every sample. Count compatible
file additions and changed reports separately, with families in
parentheses. There were no incompatible files and no drops.

| A | Rule | Phase | A added | B added | C added | Compatible files | Reports changed | Blanks |
|---|---|---:|---|---|---|---|---|---|
| In | Shifted | 0 | 0 | 9 (8) | 0 | 769 → 778 | 9 (8) | 24 → 23 |
| In | Shifted | 64 | 66 (23) | 6 (5) | 64 (23) | 601 → 737 | 70 (23) | 34 → 31 |
| In | Default | 0 | 0 | 1 (1) | 0 | 390 → 391 | 1 (1) | 155 → 155 |
| In | Default | 64 | 8 (7) | 2 (2) | 8 (7) | 356 → 374 | 9 (8) | 160 → 159 |
| Out | Shifted | 0 | – | 8 (7) | 0 | 507 → 515 | 8 (7) | 24 → 23 |
| Out | Shifted | 64 | – | 6 (5) | 66 (23) | 423 → 495 | 69 (23) | 35 → 31 |
| Out | Default | 0 | – | 1 (1) | 0 | 258 → 259 | 1 (1) | 155 → 155 |
| Out | Default | 64 | – | 2 (2) | 8 (7) | 241 → 251 | 9 (8) | 160 → 159 |

At +64 with A, shifted added 136 compatible files but filled only
three blanks. This does not measure discrimination between files.
