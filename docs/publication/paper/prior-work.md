# Primary texts for the two website drafts

See the references for [window placement](draft.md#references) and
[the engines](engines.md#references). The sixth revision retains these
comparisons in the paper and [methods](methods.md). The earlier reading list below is historical.

- Schwarz and Fourer (2018), §2, p. 1, describe joining the beginning
  and end at a measure boundary. The earlier note incorrectly pointed
  to §2.1, which covers files. The label is for a generated insertion.
- Quirante Catalán (2009), §4.2, pp. 39–43, links partial matches across
  half-overlapping steps. Ellis, Satoh and Chen (2014), §3.2, PDF p. 3,
  smooth counts after alignment over five seconds. Ayari et al. (2011),
  §§II-H–J, p. 3, distinguish Hough matching, boundary estimation and
  shifted queries (2, 4, 6 and 8 ms with a 10 ms hop). The latter shifts
  change extraction. None of these comparisons supplies the paired
  recovery fraction on a retained fit.
- Cortès et al. (2022), §§4.1–4.3, Table 3, pp. 912–913, give PeakFP
  recall of 0.70 by match and 0.32 by seconds under unanimity. The
  sliding windows participate in matching. Sonnleitner, Arzt and
  Widmer (2016), §§5–6, pp. 187–189, Extended Database, compare whole
  snippets with reported bounds. Precision moves from 0.87 to 0.93
  and specificity from 0.56 to 0.80, while accuracy falls.
- Wang (2003), §§2.2–2.3, for peak pairs and offset alignment. Six and
  Leman (2014), §§2.2–2.6, pp. 261–262, and Six (2021), §2, for triplets,
  log frequency and changes to the transform and search. Implementation
  choices and thresholds are Gunfinger’s. No external code was used.
- We also checked Thomas et al. (2012), §3.3, Algorithms 1–2 (merge
  and verify), Fenet et al. (2011), §§3.5 and 4.2.3, and Araz et al.
  (2026, v1), §5.1, Table 4. The last compares aligned excerpts at
  retrieval. The 2.5 s displacement is an upper bound. These comparisons
  are further from the question than the retained examples. We did
  not revalidate the entire earlier bibliography or rely on unverified
  abstracts, implementation behaviour or a claim of priority.

## Fourth draft

The links in the [bibliography](draft.md#references) identify the texts.
The supplied review suggested comparisons. We checked method descriptions
and results in the papers before using them. No priority claim.

- Quirante Catalán (2009), §§4.1–4.2, pp. 39–43, links partial matches
  for a candidate with half-overlap. Multiple changes separate the complete
  systems. Van Balen (2011), §4.1.2, Table 4.2, varies the length of
  overlapping query chunks. Fenet et al. (2011), §3.5 and §4.2, vote
  over 12 frames (threshold 6, five seconds, half overlap). Brenner et al.
  (2019), paragraphs 0039–0041, describe a DJ block design, not an ablation.
- Wu and Satoh (2013), §III-E, author pp. 7–8, put two recurrences
  with equal lag in neighbouring bins and average across time bins.
  Cortès et al. (2022), §§4.1–4.3, count common peaks per alignment
  before consolidation. Table 3 distinguishes match and seconds recall.
  Xu and Ou (2016), §III-C, equation 5, use gaps along a diagonal,
  then width and point count. Thomas et al. (2012), §§3.2–3.3, combine
  shifted DTW results for retrieval within a collection.
- Ramona et al. (2012), pp. 130–131, Figure 3, compare counting alarms
  and grouping them by identifier and area. The publisher declined the
  direct PDF request (403). Verified the figure and surrounding text
  in the indexed publisher PDF. For Wu and Satoh and Xu and Ou we
  used the authors’ PDFs, with the DOI for the version of record.
- Rechecked [the earlier sources](check.md#source-audit). In particular,
  Sonnleitner (2017), §8.3, drops sequences under 50 s. Araz et al.
  (2026), §5.1, Table 4, use a 2.5 s upper bound, not a constant
  displacement. Schwarz and Fourer (2018), §2, describe the splice.
  Kim et al. (2026), §§4.1–4.2, estimate positions and filter alignments.
  These endpoints cannot supply independently timed short plays.
