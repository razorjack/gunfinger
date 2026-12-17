# Notes on the literature review of 2026-12-17

The user asked GPT Pro for a review of prior work before a publication
about Gunfinger. Its report is kept unchanged in
`2026-12-17-literature-review.md` (52 works, 7 patents, datasets,
protocol, venues) and its source table in
`2026-12-17-literature-sources.csv`. The report saw a description of
seven claims and no results. These notes say what was checked, what it
changes for us, and what it means for our data splits. Nothing here is
a decision of the user.

## What was checked against the sources

Read in the papers themselves (copies in
`work/papers/literature-2026-12-17/`, untracked):

- [08] Sonnleitner, Arzt & Widmer 2016: the Mixotic accuracies 0.637,
  0.360 and 0.876 for Audfprint, Panako 1.4 and Qfp, Qfp without
  verification (0.889, specificity 0.647), and the enlarged index. They
  agree. The report's "correct referenced seconds" is the paper's
  accuracy. `docs/references.md` already held this paper.
- [02] Fenet et al. 2011: overlapping analysis frames, 12 successive
  frames, vote threshold 6, 447 against 381 of 459. Agrees.
- [09] Sonnleitner's thesis, p. 75: high-scoring false positives are
  mostly confused versions of a song, long electronic remixes named.
  Agrees; so do the 8,144 and 7,897 matches and the 50 s minimum.
- [23] Araz et al. 2026: exact-track hit rate 92.7% to 99.9% once the
  query is aligned to the grid. Agrees.
- P5 (Dubset): overlapping blocks for DJ mixes (6 s blocks with 3 s of
  overlap). Agrees.
- [37] Raveform: 342 fully identified mixes, drum and bass among the
  larger genres. Agrees. Its licence was not checked.

The other sources were not checked. Read a source before citing it.

## What it changes in our claims

| Claim | What we may say |
|---|---|
| 1. What each part of the ladder adds | A contribution as a controlled ablation; every ingredient has precedents |
| 2. Short plays and the window grid | Overlapping windows are old. New, as far as the report found: showing with the hits fixed that the misses come from window placement, and the comparison with a lower threshold |
| 3. Strongest false matches are relatives | Observed in 2017 for electronic remixes. Measured shares by type, checked by ear in one genre, would be new |
| 4. Comparing at an equal rate of related versions | No prior work found for this comparison; the best candidate beside claim 2 |
| 5. Leads on 30 s that vanish at 60 s | Partly known; supporting evidence, not a headline |
| 6. False matches as the collection grows | Known, on real DJ mixes; a curve within one genre is a secondary result |
| 7. Joining across a break | Known; leave it out or cite it |

The report proposes one paper on claims 2 and 4. That agrees with our
evidence: 0710-0713 and 0760-0763 for claim 2, 0740-0743 for claim 4.

## A control we have not run

Our comparison of the second grid (0761) lowered the ladder's total hits
and kept its three windows. The obvious reviewer's question is the other
threshold: keep the hits and ask for two windows, or vote over windows
every 5 s. Two rules come near it. B(15) costs about as much as the
second grid (106 related versions named against 109) and finds 599 of
0712's 900 plays against 777 (0761). A(10), close to a two-window rule,
named remixes of one record on the older shared panel (0137), and was
not run on 0712's plays. A publication needs: the two-window rule, pooled 5 s steps and
the second grid at an equal cost, with the hits fixed and the grid's
start moved in steps of 1 s.

## Data

- **The JKU Mixotic set** is the most useful test for a publication: 10
  real mixes (11 h 23 min), 723 reference tracks, annotations, published
  results of three systems. `docs/references.md` describes it. Its
  archives need a download in a browser (session 7).
- **It shares recordings with UnmixDB.** UnmixDB's six sets are made
  from the tracks of Mixotic mixes 044, 123, 222, 230, 275 and 281. Sets 123, 230
  and 275 are our kept half: searching those Mixotic mixes or their
  references would expose recordings we keep unsearched.
- **Mixes 278, 282, 285 and 286 have no UnmixDB counterpart** (55 plays,
  48 with a reference). A possible split, for the user to decide before
  anything is searched: 044, 222 and 281 for development, the other
  seven mixes for one final test together with UnmixDB's kept half. Until
  then, do not decode, fingerprint or search any Mixotic file.
- Mixotic is techno and house. Raveform lists real drum and bass mixes,
  without audio.

## Experiments, in the order proposed

1. The control above, for claim 2. Our own data suffices.
2. Claim 4's cost curves with the calibration done on development data
   and frozen, instead of one matched point.
3. The strongest wrong matches heard by ear, blind to the engine, to
   give the shares by type (0772 and the listening packs are the start).
4. The ladder's ablation on one set of material.
5. One final test, everything frozen: the Mixotic mixes and UnmixDB's
   kept half.

Real drum and bass mixes with annotations checked by ear would
strengthen 1 and 5 more than any further generated material.
