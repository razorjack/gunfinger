# Two more seconds of silence before the same cue

**Moving the cue reversed which side produced errors.** Under shifted,
delaying the onset from 2 to 4 s cleared 47 co-reports when the copied
passage came last. On the other cue, where it came first, the same
delay introduced 53. Both cues kept all their source credits. The net
increase of six affected queries hides 100 changes in opposite directions.

**The digital interval alone did not predict every error.** At 3.008 s
onset, shifted named nine copies whose nominal interval missed a
boundary by 8 ms. In the other direction, it named only 615 of 1,584
nominally eligible query-file pairs with A present.

[Registration](../experiments/1210-cue-placement.md),
[reader correction](../experiments/1211-original-grid-reader.md),
[result](../experiments/1212-cue-placement-results.md) and
[reproduction](../session-198-checklist.md).

## Paired observations

We reused the 24 synthetic families of [1150](../experiments/1150-shared-signals.md)
and the two [1200 catalogues](2026-12-26-shared-length.md) with 12 s
copied into both B and C. A is the source. D is unrelated. Each cue
contains 24 s of A with a cut, 3 s linear edge fades or the same fades
against an unindexed signal. The last 12 s of one cue are shared
(A at 42–54 s). The first 12 s of the other are shared (48–60 s).
These are different stimuli. Pair only the same side, family and join.
There are 72 such comparisons per side. In the scorer `before` means
the unique part comes first, so the shared part comes last.

Each row below follows 72 queries. Count a query as affected if either
unplayed file appears confidently, and count B and C separately as
wrong query-file pairs. A clean answer names A alone. Every affected
answer with A also named A. No substitutions, source losses or blanks
with A. Families count those with any change in affected status.

| Rule with A | Onset (s) | Copy | Affected before → after | Cleared | Newly affected | Pairs dropped | Pairs added | Families |
|---|---|---|---:|---:|---:|---:|---:|---:|
| Shifted | 2 → 4 | Last | 47 → 0 | 47 | 0 | 75 | 0 | 23 |
| Shifted | 2 → 4 | First | 0 → 53 | 0 | 53 | 0 | 83 | 24 |
| Default | 6.992 → 8.992 | Last | 46 → 0 | 46 | 0 | 85 | 0 | 23 |
| Default | 6.992 → 8.992 | First | 0 → 53 | 0 | 53 | 0 | 97 | 24 |

Both predictions held without contrary transitions or swaps. The first
two rows used 32 s observations and the last two used 36 s. Default
named no relatives at either primary onset. Shifted agreed with default
at both secondary onsets. With A omitted the same queries changed,
now between a relative and a blank. The primary drops and additions
became 76 and 87. The secondary counts stayed at 85 and 97.

The table below gives affected queries (wrong pairs) with A by join,
at the endpoint with errors in each row above. Each join has 24 queries.

| Rule | Copy | Cut | Fade | Blend | B | C |
|---|---|---:|---:|---:|---:|---:|
| Shifted | Last | 23 (40) | 23 (34) | 1 (1) | 30 | 45 |
| Shifted | First | 24 (38) | 24 (38) | 5 (7) | 30 | 53 |
| Default | Last | 23 (44) | 23 (41) | 0 (0) | 40 | 45 |
| Default | First | 24 (46) | 24 (42) | 5 (9) | 44 | 53 |

## Which windows can count?

At 8 kHz the hop is 128 samples or 16 ms. For a fitted query frame
`f`, the first grid assigns the hit to `floor(f / 625)`. The additional
grid uses `floor((f + 312.5) / 625)`, including a short first window
from 0 to 5 s. See [Grid](../../crates/gunfinger-core/src/search.rs),
[refinement](../../crates/gunfinger-core/src/search/refine.rs) and
[ADR 0028](../adr/0028-windows-every-5-s-on-one-search.md). A window
needs a run of at least three hits within two frames of deviation.
Confidence needs 240 hits in at least three windows on one grid in
one segment. Default uses the original grid. Shifted accepts either.

For a nominal opportunity count two boundaries strictly inside the
12 s copy on one allowed grid. At 2 s onset the last half covers
[14,26), straddling 15 and 25. At 4 s it covers [16,28), losing 15.
The first half moves from [2,14) to [4,16), gaining 15 alongside 5.
For the secondary comparison the corresponding pairs of boundaries
are 20 and 30, then 10 and 20, on the original grid.

All placements with A are below. Cells give affected queries (wrong
pairs) under shifted. The grid column names the nominal opportunity.
Default had the same counts in the original-grid rows and zeros
elsewhere. Each listed duration contributes separately to the totals.

| Duration (s) | Onset (s) | Copy last | Copy first | Nominal grid and side |
|---|---:|---:|---:|---|
| 36 | 0.992 | 0 | 0 | Neither |
| 32, 36 | 2 | 47 (75) | 0 | Additional, last |
| 36 | 2.992 | 9 (14) | 0 | Additional, last |
| 36 | 3.008 | 6 (9) | 0 | Additional, first |
| 32, 36 | 4 | 0 | 53 (83) | Additional, first |
| 32, 36 | 4.992 | 0 | 7 (9) | Additional, first |
| 36 | 6 | 0 | 0 | Neither |
| 32, 36 | 6.992 | 46 (85) | 0 | Original, last |
| 36 | 8.992 | 0 | 53 (97) | Original, first |
| 36 | 10.992 | 0 | 0 | Neither |

**The geometry prediction failed on both arms.** Moving one hop from
2.992 to 3.008 s cleared three affected queries and dropped five pairs
on the last-half cue. Six queries in two families retained nine pairs,
three per join. The nominal copy [15.008,27.008) contains only the 25 s
boundary on the additional grid. All nine segments had two original
windows, three on the additional grid and 265–410 hits on each grid.
Their reported starts were 32–36.25 ms before the copy. The reported
span uses original-grid evidence. It does not locate the individual
additional-grid hits. A 128 ms analysis frame or peak pair can cross
the splice. We cannot assign the extra window to a specific cause
from these reports. Conversely, [3.008,15.008) on the first-half cue
includes 5 and 15 and yielded zero of 144 nominally eligible pairs.
At 4.992 s only cuts produced errors, in seven families.

## Opportunity and measured support

Across both sides and 14 placements each arm and rule has 2,016 partial
queries and 4,032 possible wrong pairs. Among nominally eligible pairs
the columns after named partition the misses. On any allowed grid,
count a window shortfall first if a reported segment reached 240 hits.
Otherwise count a hit shortfall if any reached three windows. Both
means neither minimum was reached. Unreported means support is unknown.
Outside gives names over all nominally ineligible pairs.

| A | Rule | Named / eligible | Windows | Hits | Both | Unreported | Outside |
|---|---|---:|---:|---:|---:|---:|---:|
| Present | Default | 267/432 | 84 | 26 | 36 | 19 | 0/3,600 |
| Omitted | Default | 267/432 | 84 | 26 | 36 | 19 | 0/3,600 |
| Present | Shifted | 615/1,584 | 702 | 44 | 101 | 122 | 9/2,448 |
| Omitted | Shifted | 625/1,584 | 711 | 44 | 101 | 103 | 9/2,448 |

On shifted reports the original grid alone passed for 267 pairs per
arm. The additional grid alone passed for 357 with A and 367 without.
No pair passed both. Among 1,152 pairs nominally eligible specifically
on the additional grid, that grid passed 348 with A and 358 without.
For the remainder, inspecting that grid alone gave 546/564 window,
64/60 hit and 91/86 joint shortfalls, with 103/84 unreported
(present/omitted). No grouped plays shared evidence.

Each join had 528 shifted opportunities with A. Cuts yielded 312,
fades 273 and blends 30. The three frequency bands of 1150, in order,
also had 528 each and yielded 262, 161 and 192. These totals include
repeated placements. The same families supply all conditions.

## File changes and checks

| A | Rule | Source | Clean | Affected | Co-reports | Wrong pairs | Blanks |
|---|---|---:|---:|---:|---:|---:|---:|
| Present | Default | 2,016 | 1,871 | 145 | 145 | 267 | 0 |
| Present | Shifted | 2,016 | 1,642 | 374 | 374 | 624 | 0 |
| Omitted | Default | – | – | 145 | – | 267 | 1,871 |
| Omitted | Shifted | – | – | 374 | – | 634 | 1,642 |

Switching to shifted newly affected 229 queries per arm and cleared
none. It added 357 pairs with A and 367 without, dropping none.
Omitting A added ten B pairs under shifted, one on the last-half cue
at 2 s and four on the first-half cue at 4 s, each repeated at both
durations. These queries already named C. No other relative changed
on omission. No swaps occurred in the registered contrasts.

Adding four seconds of tail silence at the four common onsets changed
no reported segment or file outcome, including controls. Moving the cue
a full grid period from 0.992 to 10.992 s changed no confident file on
partial cues. Yet on 142 of 144 partial queries with A, the reported
hit and window counts collected by file differed under each rule.
The corresponding count without A was 131. Each comparison uses fresh
searches. Even with the same framing phase, discovery, fits, suppression
and selected hits can change. Equal counts cannot establish identical hits.

We checked all 6,048 WAVs, including unchanged cue samples across
placements. Both historical placements replayed exactly for both rules,
arms and controls. Each rule returned 2,016 clean unshared positives
with A and blanks on omission. All 2,016 unrelated queries per arm and
rule were blank. No exclusions. These digital copies in small catalogues
test a mechanism on reused synthetic development cases. They establish
neither a field rate nor a minimum shared duration. Keep D1 and D7 open.
