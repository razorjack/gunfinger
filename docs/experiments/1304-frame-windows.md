# 1304. The lost music calls still had 303 to 718 hits

[1300](1300-frame-support.md), [commands](../session-208-checklist.md).
On [1303](1303-frame-music.md)'s 5,616 plays from 117 targets, count
each initially passing segment and grid separately. A segment passing
on both grids contributes twice. One more segment than credited event
passed under each selection and command. Parentheses count targets.

| Rule | Selection | Segments | Grids | Pass both grids | Dropped windows / hits |
|---|---|---:|---:|---:|---:|
| Shifted | Ordinary | 3063 | 4812 | 1749 | 30 / 148 (18) |
| | Pair | 3071 | 4822 | 1751 | 30 / 148 (18) |
| Default | Ordinary | 2403 | 2403 | | 15 / 86 (13) |
| | Pair | 2406 | 2406 | | 15 / 86 (13) |

Under shifted, ten weakened grids still passed. Of 20 that failed
(13 targets), 13 retained confidence through the other grid (nine
targets). The other seven each lost the earliest of three windows,
four on the original grid and three on the additional grid. That
window contributed 3–8 hits. The other two retained 323–486.

On default five weakened grids still passed. Ten lost a window,
eight the earliest and two the latest. They lost 3–7 hits and kept
303–718. Four calls failed under both commands. No loss required a
hit shortage, and no other segment rescued a file or event. The
breakdowns agree across selections.

Of 631 shifted rescues shared with the historical second search on
106 targets, two on two targets disappeared. One further shifted
loss came from the other 29 shifted rescues. At 15/20/25 s shifted
gained 3/2/3 and lost 5/2/0 with both changes. Default gained 1/0/2
and lost 3/6/1. Across cuts, 3 s, 7 s and louder 7 s fades, shifted
gained 1/5/0/2 and lost 2/2/1/2. Default gained 0/3/0/0 and lost
3/2/3/2. All gains occurred at unit speed. These are paired
descriptions of the same plays, with speed and length coupled.
