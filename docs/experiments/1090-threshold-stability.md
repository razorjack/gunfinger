# 1090. Do decisions near 240 survive library and query changes?

[0285](0285-short-chains-under-library-perturbations.md) and 0833 lacked borderline
decisions. Register before searching. Use the [protocol and commands](../research/2026-12-25-threshold-stability.md)
and [checks](../session-185-checklist.md) in this commit. No tuning or adoption test.

- From the verified 176 design, take all 117 development targets. Grade
  20 and 17 s plays at −3% with 17 noise levels including clean. For each
  target and duration independently screen the baseline once. Select the
  nearest eligible count to 240 in 210–270 inclusive, default for 20 s,
  shifted for 17 s. Require three windows on the deciding grid. Keep
  a random grade per target and duration regardless of selection.
- Primary comparison per selected stratum and rule at 240 is the paired
  change in confident recording sets when adding 12 distractors to 129
  originals. Report gains, losses and the difference in flip percentages
  (shifted minus default) with paired target intervals. Also remove 12,
  pad copies, freeze the excluded hashes, change the share in each direction,
  delay 5 ms, round-trip MP3 and redraw noise. Compare each to base and each recomputed
  filter to its fixed counterpart. Repeat with each target's fold omitted. Count every wrong file.
- A stratum needs 30 distinct selected targets with at least eight below
  240 and eight at or above. Report weaker strata as underfilled.
  A nonzero change demonstrates sensitivity on these inputs. Zero changes
  do not establish equivalence or bound rare errors. Report ties where
  the cut moves no postings. Stop on integrity or replay disagreement.
  Finish the fixed matrix once, even if underfilled. No extension.
- Generated excerpts of previously used recordings, without competing
  music. Selection on the baseline favours borderline evidence and can
  exaggerate flips. No independent validation, NAS or default claim.
