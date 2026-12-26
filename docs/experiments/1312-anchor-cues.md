# 1312. Direct assignment restores none of the missing source chains

[1310](1310-anchor-windows.md), [checks](../session-209-checklist.md).
All 11,520 baseline command results matched 1260. Each row covers
576 partial placements, 288 pairs in 24 reused families. Count moved
over total on 82 rungs. Anchors emitted at least one pair. Posted
anchors and pairs hit nonempty scanned lists. Entries count postings
with multiplicity. Discovery is common to both commands.

| Extra samples | A | Anchors | Pairs | Posted anchors | Posted pairs | Entries |
|---:|---|---:|---:|---:|---:|---:|
| 0 | In | 425/13966666 | 850/27780683 | 182/5651559 | 280/7587972 | 654/15974043 |
| 0 | Out | 425/13966666 | 850/27780683 | 180/4876584 | 278/6558993 | 406/10456645 |
| 64 | In | 276/13965940 | 552/27779199 | 106/5651767 | 146/7586870 | 332/15978864 |
| 64 | Out | 276/13965940 | 552/27779199 | 104/4877296 | 144/6560547 | 217/10457222 |

At zero, 58 queries (10 families) had moves, 28 (7) with postings.
At +64, 63 (9) had moves, 38 (7) with postings, 37 (7) on omission.
Turntable and key lock moved 224 and 201 anchors at zero, 218 and
58 at +64. Both unit rungs together moved 20/340776 and 0/341032.

At zero each catalogue had changes in raw lines on 21 queries (4
families), distinct winners on 11 (3), and links, proposals and selected
chains on eight (2). Early/late counts with A were 9/12, 4/7 and 4/4.
Selected chains changed on 18 query-file pairs with A, 12 without. No
suppression or empty fit. Each catalogue gained one chain for B
with 222 hits in two windows on each grid. Segments present under
both assignments kept their hit and window counts. At +64 raw changes on 18 queries
(4 families, nine per placement) all disappeared at distinct selection.

The predictions held. On 1271's 28 and 39 one-sided shifted changes
(19 families each), zero missing A proposals, selected chains, eligible
fits or confident names returned. None disappeared at the other end.
We also checked the placement missing A. One of 28 and five of 39
had any misassignment. Just one, at zero, moved a posting for A and
changed a raw A line. The four-rung exchange in 1273 tested a
different cause. See [credit](1313-anchor-answers.md).
