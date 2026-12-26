# 1263. Reference alignment changes the starting point

[1260](1260-short-timing.md), [commands](../session-203-checklist.md),
[fit changes](1262-short-fits.md). Each row follows 144 partial
15 s cues from 24 repeated families, shifted with A. The 10 s delay
preserves the phase of a 128-sample hop. Adding 64 samples to both
placements exchanges which side lines up with A. It also moves
the cue 8 ms relative to both window grids. Aligned describes the
query starting at sample zero on the same grid as the reference.
Refinement can start elsewhere.

| Unique part | Extra samples | Aligned | A early | Late | Gained | Lost | Restored |
|---|---:|---|---:|---:|---:|---:|---:|
| First | 0 | No | 93 | 88 | 13 | 18 | 1 |
| First | 64 | Yes | 138 | 126 | 0 | 12 | 10 |
| Last | 0 | Yes | 140 | 131 | 0 | 9 | 9 |
| Last | 64 | No | 97 | 94 | 20 | 23 | 2 |

The separate prediction held. Across the two aligned rows A lost
21 and gained none. Half a hop out it lost 41 but gained 33, a net
loss of eight. Thus alignment gave more early credits and a larger
net fall despite fewer changes. Default lost 11 and gained none
aligned, lost eight and gained nine offset.

Under either rule every aligned pair had A fits at both placements.
Original hits fell on 281 and rose on none. Of 171 pairs with both
fits half a hop out, 48 lost hits and 113 gained. The other 117
lacked one or both chains. Under shifted, 19 of 21 aligned changes
met the frame control versus three of 74 offset. Counting only the
surviving fits would miss 67 offset changes.

The [24 s observation](1251-period-results.md) began favourably
aligned. Its nearly uniform hit losses are a poor guide to cues
that start half a hop away. The half-hop comparison also changes
first-pass analysis and exact window geometry. It cannot isolate
a single cause for the difference between phases. No tuning or
extrapolation to music.
