# The draft's numbers checked against their sources

Session 150, 2026-12-20. Two checks, both run on the committed draft.
Session 152 ran both again on the bundle that covers the night's
results; its run is section 4.

## 1. The evidence bundle's recomputation

    python3 scripts/analysis/evidence_bundle.py check /home/razorjack/Projects/opensource/gunfinger/work/release/2026-12-20

Output in the main checkout, `work/s150/bundle-check.txt`: **241 of 241
comparisons with the published values pass**, exit 0 (05:55, as session
143 found in 0841). The bundle covers 0712, 0742, 0760-0762 and
0802-0803, and the query counts of session 137's seen and shared runs. It
does not cover the fresh panel of 0794, the public window test (0850-0854,
which has its own recipe), 0741's answer tables or the public mixes.

## 2. Every footnoted number against its source

    python3 docs/publication/paper/check_numbers.py --bundle-check /home/razorjack/Projects/opensource/gunfinger/work/s150/bundle-check.txt

The script splits `draft.md` (up to its references) into groups of text
between source comments. Every number of a group must appear in a file
named by the group's `src:` comment (experiment files, ADRs, the
literature notes, the design note), or equal a `derived:` expression in
the group, which it recomputes. Small integers (0-12) and years are not
checked. A number of a group that cites a bundle-covered experiment is
also looked up among the published values the bundle check compared.

Result on the final draft (`work/s150/number-check.txt`): **452 numbers
checked, 0 not found; 58 of them also among the published values that the
bundle check compared.**

**What the script does not check.** That a number found in the cited
file is quoted in the same context (panel, rule, threshold, denominator).
That is what the review was asked to look for (below), and the session
read each paragraph against its files once by hand.

## 4. Session 152: the draft's numbers against recomputed values

The bundle `work/release/2026-12-20-b/` (0930) adds 0794, 0793's column
of session 135's absent recordings, 0906 and 0851 to the check (0931).
`check_numbers.py` now compares a draft number with the values the
bundle check **recomputed** on its passing lines, not with the published
values printed beside them: a number printed with d decimals is
confirmed when a recomputed value of a cited, covered experiment rounds
to it at d decimals, with its sign when the draft prints a minus, and
as 100 times a share when the draft prints a percentage.

    python3 scripts/analysis/evidence_bundle.py check /home/razorjack/Projects/opensource/gunfinger/work/release/2026-12-20-b --out work/s152/check.json
    python3 docs/publication/paper/check_numbers.py --bundle-check /home/razorjack/Projects/opensource/gunfinger/work/s152/check.txt --list

Result (`work/s152/number-check.txt`), the draft unchanged since
session 150: **452 numbers checked, 0 not found in their sources; 160
equal a value the bundle recomputed; 151 cite a covered experiment but
match no recomputed value; 141 cite no covered experiment.** So 160 of
the draft's numbers are checked against recomputation and 292 only
against text. On session 150's bundle check the same rule confirms 35.

The 151 that cite a covered experiment without a recomputed match are
mostly parameters and design counts that the check does not recompute
(240 hits, 15 and 25 s, 10,000 resamplings, 20,910 saved candidates,
the sets 044, 222 and 281), values the check does not compute
(0794's continuous start, 4,016.5 and 4,490.4, whose evidence the bundle
holds but whose computation was left out for time) or that the bundle
cannot give (0793's margins after session 135's two pairs explained by
name, -41 and -29), values of other experiments
cited in the same paragraph (0795, 0905), and 0794's published interval
ends (-22.68, -21.18), which the check compares only within 0.10 points
because their resampling order uses private keys (0931). A match is a
pool match among the cited experiments' recomputed values, so a
coincidence is not excluded; a number without a match does not change
the exit status.

## 3. The review

Codex `gpt-6.2-sol`, reasoning effort high, read the draft at commit
`19d76684` as a sceptical ISMIR referee, with the experiment files and
the literature notes. The paragraph on session 146's ablation, added on
the orchestrating thread's request while the review ran (`3d5bbc48`),
was read too. No fallback model was needed. The fixes are in the commit
after `04e59bf5`; the draft was not reviewed a second time.

Its findings, all taken: (1) the headline joined different rule settings
(the matched overlapping-window rule at 200 for the plays and absent
files, the rules at 240 and 242 for the shared passages, where the rule
at 200 was never run), and "every offset" meant ten whole-second
offsets, the four cases two cuts in two indexes: the abstract, Section
5.3, the conclusion and B2 now split them; (2) two kinds of registration
(before the search, before rescoring saved reports) are now named, and
the earlier second search's 5 s silence lead is stated (777 against the
replay's 776); (3) the classes are named for what was measured
("unresolved without a name link"; the related role from the panel's
design; the six absent recordings by their names); (4) the engine
comparison reports the achieved rates (3.51 and 2.17, 0.255 and 0.490
per hour) and the tolerances, and the second matched point (+5.1 [+1.9,
+8.2]); (5) the bundle is described as prepared, its release pending,
with what it does not cover; the public regeneration as one build, with
the searches run once; (6) detected spans no longer stand for the
absence of short plays, the collection run counts three configurations,
and a claims row covers the 40 of 40 lines. Smaller: "most" rescues,
the bootstrap's 400 recordings, timing within the spread, the tested
lengths, the ablation's ceiling (104 against 105), its two extra pairs,
61 against 59 other queries, no causal account of 0893 against 0905,
A1's 165 and 166, B2's comparators (35 and 25), the related-work
sentences limited to what the notes checked, "speed settings" for
"ladder", the title.


## 5. Session 154: the second draft

**Length.** Counted by `work/s154/wc.py` (main checkout): the words of
`draft.md` from the title to the references, HTML comments left out,
table rows counted apart. First draft: **5,451 words of prose** and 484
in two tables. Second draft, after the review's corrections: **4,067 words of
prose** and 637 in three tables, with two figures. By section, first
to second: abstract 305 to 235, introduction 525 to 314, related work
343 to 257, method 398 to 257 (the triplet engine's subsection folded
into Section 5.4), protocol 608 to 440, results 2,282 to 1,748 (the
engine comparison 435 to 205; the public mixes' subsection, 195 words,
folded into the limitations), limitations 388 to 234, reproducibility
332 to 343, conclusion 138 to 124. Before the review the cut draft
counted 4,078; the review's qualifications added about 280 words,
which a further pass removed.

**Numbers.** With the bundle `work/release/2026-12-20-b/` and session
152's check output:

    python3 docs/publication/paper/check_numbers.py --bundle-check /home/razorjack/Projects/opensource/gunfinger/work/s152/check.txt --list

Result on the final draft (`work/s154/number-check.txt`, exit 0):
**430 numbers checked, 0 not found in their sources; 157 equal a value
the bundle recomputed; 154 more cite a covered experiment but match no
recomputed value; 119 cite no covered experiment.** The first run of the cut draft found one
number without a source (the figure caption's 64 to 98 plays per second
of phase, which only the drawing script prints); the caption now gives
"about 80" with its derivation (800 plays per length over ten seconds).

**Figures.** `figures/draw.py` asserts, for each rule that the bundle
check's 0794 table lists, that the plays it sums from
`0794-window-rules-figure.json` equal the bundle's recomputed count and
that its margin equals the bundle's; all pass. The three rules at 240
that the table does not list (shifted, two-window, overlapping-window)
take the strongest file under the same count at their matched
thresholds, and their margins (+43, +43, +36) equal Table 2's.

**Review.** Codex `gpt-6.2-sol`, reasoning effort high, read the second
draft, its figures and `docs/publication/findings.md` at `553b09a5` as
a sceptical referee, with the experiment files. Nine findings, all
taken (brief 154, D4); the number check above is the run after the
fixes.

## 6. Session 160, website draft

### Source audit

Checked the full texts at the links in the bibliography. For the six
sources in the literature notes the local copies are in
`work/papers/literature-2026-12-17/`. The Six papers are in
`work/papers/`. Additional copies and text extracts are in `work/s160/`.
No claim relies on an abstract or metadata alone.

- Wang §§2.2-2.3 covers peak pairs and offset agreement. Fenet et al.
  §§3-4 give the overlapping analysis frames, P = 12 and vote threshold
  6. Brenner et al., US20190272834A1 [0039], give the example of six
  seconds with three seconds of overlap. These are precedents.
- Six and Leman §§2.2-2.5 cover triplets and time ratios. Six §2
  describes the later transform and matching changes. The two
  Sonnleitner and Widmer papers cover quad construction and normalisation
  (DAFx §§4.1-4.2), neighbour search and verification (TASLP §§IV-VI).
  Used the full author manuscript for the latter and Crossref for the
  print year, volume and pages (2016, 24, 409-421, DOI year 2015).
- Sonnleitner, Arzt and Widmer, Table 2, Mixotic rows A/P/Q, accuracy
  over referenced seconds, 0.637/0.360/0.876. The thesis p. 75 describes
  version confusions at high verification scores. It cannot give our
  share of unrelated errors.
- Araz et al., arXiv:2608.19919v1 §5.1 and Table 4, Fish, track HR@1
  with 10 s segments, 92.7% to 99.9%. Misalignment of 2.5 s is an
  upper bound (half a hop). Table 3 uses a different context.
- Schwarz and Fourer §2 and Figure 1 describe the generated mixes,
  excerpts and placement files. Our new plays come from 0850. Kim et al.,
  Figure 6, count 342 fully identified mixes, distinct from the number
  of annotated tracks. No licence inference.

### Numerical audit

    python3 -B docs/publication/paper/check_numbers.py --bundle-check /home/razorjack/Projects/opensource/gunfinger/work/s152/check.txt

Before editing, 439 checked, 0 missing (158 recomputed pool matches,
159 more citing covered experiments and 122 text only). Third draft,
528 checked, 0 missing (173, 199, 156). Added panel sizes, selection,
paired counts, both matched engine points, transfer and the exploratory
threshold. Removed repeated figures and old wording. The checker is
unchanged. Pool matches do not establish that a value is in the right
row. The checker skips headings, references, small integers and years.
It does not check the companion pages.

Checked the mappings separately against the records and the rendered
tables (`work/s160/map.py`, from the checkout root). No new searches.

- 0790-0795 and 0850-0852 give the two different placement denominators.
  The miss partition sums to 1,582. The rescue intersection is 469 of
  476. The additional 10 explain the net 3 in 0908. For Figure 1,
  regrouped both JSON files by duration, rule and floored phase and
  compared all 160 counts and 40 denominators with the built values.
  Regrouped the public rows for Table 1 and counted the 165 misses
  whose continuous share is positive.
- For Figure 2 and Table 2, summed the 11-25 s rows for all 12 settings
  and subtracted the strongest hit count on the corresponding 0794
  bundle line from H, using the same rule across thresholds. Checked
  public totals against the play rows where present. Checked the
  calibration, seen and older absent columns against 0792-0795, 0761
  and 0851. The 777/109 silence lead of 0712/0761 differs from the
  later 776/108 on the same material. The primary difference is
  (2,894 - 3,772) / 40, with 879 gains and one loss for overlapping.
- Table 3 uses 0792, 0794, 0921, 0905 and 0941 in order. Checked
  threshold changes, units, the 242 fallback and 0940's floor. The
  380 clause in 0962 is a later fit. Checked the ablation direction
  (0891-0893), timing denominators (0907-0909), private development
  credit (0713), detected spans (0871-0873), engine signs and intervals
  (0740-0742, 0801-0803, 0853) and kit limits (0854, 0931-0934).
  Used the existing offline output. No recheck of private labels,
  retrieval or interval resampling.

The bibliography has 12 entries and 13 links including the author
manuscript. The IEEE DOI resolves to document 7358094. The publisher
returned HTTP 202, so the journal text check uses the JKU manuscript.
The other links returned the paper, its landing page or the patent.

### Read-only review

Codex `gpt-6.2-sol`, high reasoning effort, confirmed the headline
counts and intervals, the source claims and both rendered figures.
We addressed six findings.

1. State the name-key split for the window study separately from
   measured passages in the engine study, with 0931's agreement here.
2. Restore the leave-one-family-out and absent-query eligibility
   requirements in 0790.
3. Give 0802's settings and 0801's tolerances. Rates count queries
   with at least one error in a class per hour of query audio.
4. Explain the initial partial window for both grids that start at
   the half-window shift, and the work shared in the timing (ADR 0027).
5. Limit listening estimates to the eligible strongest pairs in 0804,
   with separately selected cases and missing judgements accounted for.
6. At 361 hits the combined rule met the error criteria on development
   material (0962). We clarified that in the paper and questions.

## 7. Session 173, fourth website draft

We used the [primary texts](prior-work.md) and checked the supplied
review against the later audits. The [claim map](claims.md) separates
the registrations, retrospective analyses and reproduction.

From the root with M the main checkout, under the session wrapper,

    python3 -B docs/publication/paper/test_check_numbers.py
    python3 -B docs/publication/paper/check_numbers.py --bundle-check "$M/work/s152/check.txt" --list

The original draft gave 528 checked, zero missing (173, 199, 156)
both before and after extending the parser. It now recognises only
1010–1011, 1020–1021, 1030–1031 and 1040–1042 beyond the old range.
Names map to the four December 21 notes and the primary text audit.
Tests cover the paths, old IDs, punctuation, words, years, design
parameters, decimals, thousands and longer digit strings.

The fourth draft gave 665 checked, zero missing. Of these, 200 match
a recomputed value, 228 cite a covered experiment without a match
and 237 cite none covered. The new text includes replay results outside
the bundle. We used the saved aggregate output only. This is a match
within a pool, without a test of identity, units or context. The script
skips headings, code, references, some citations, small integers and
listed years. It cannot certify signs in the source text or check the
companion pages, figures or rendering.

### Checks independent of token matching

- Recounted Table 1 from the 0851 figure input. The rows sum to 239,
  94 + 2 = 96, 94 + 6 = 100. Counted the 165 positive continuous shares.
  Cross-checked the 97 and 117 target populations, endpoints, 48 strict
  successes, 33 exact selected sets, later 46 losses and four outside
  windows against 1010–1011 and 1030–1031 with the research notes.
  Compared the recipe commands and revision requirements with 1020–1021.
- From the two committed figure inputs regrouped 15 and 20 s plays by
  phase and rule. Compared the 160 numerators and 40 denominators with
  the built Figure 1 tables. Recounted Table 2 by phase and join.
  For all 12 Figure 2 points summed the fresh rows through 25 s.
  Subtracted the corresponding strongest unresolved count from H
  using the saved 0794 lines, reusing the count across thresholds.
  Compared those values with the rendered points table and Table 3.
  Checked public totals where present, and calibration, seen and older
  absent columns against 0761, 0791–0795 and 0851. The earlier silence
  lead is 777/109 and the later search 776/108 on the same material.
- Checked the sign from (2,894 − 3,772) / 40, the net gain 879 − 1,
  and 558 + 316 = 874. The registered interval uses original cluster
  order. The kit’s opaque ordering is a different calculation.
  Checked Table 4’s 32 counts and the index arithmetic against 0830–0832,
  0904–0905 and the 1040–1042 audit. Table 5 changes both units and
  thresholds across rows. The 0921 bounds concern additions per recording
  and 0941’s minimum applies per comparison. Checked the engine directions,
  transfer and sensitivity against 0741, 0801–0803 and 0853. The figure
  on the guide uses only the existing 0882 export and recorded indices.
- No new searches, listening, evidence export, calibration, resampling or
  authentication of raw inputs. The original reports and labels are
  outside this check. See the [checklist](../../session-173-checklist.md)
  for commands, logs and capture paths.

## 8. Session 178, fifth website draft and separate engine comparison

The [map](claims.md) supersedes the earlier draft’s claim order. Both
papers remain website drafts. The fourth paper matched 665 numbers and
both source tests before editing. See the [checklist](../../session-178-checklist.md)
for the commands, logs and review sequence.

### Disposition of the editorial review

1. **Opening and scope.** Lead with paired plays, duration and join,
   then count targets. No inference about additional names in a mix.
   The companion explains the mechanism without requiring the paper.
2. **Public evidence.** Keep the original gain, the six pairs of
   cells and both overlap scores. Distinguish the fixed extra decision
   from moving the grid separately for each labelled miss. The latter
   uses information unavailable to the detector.
3. **Hit identity.** Retain A/B/C. The suggested deduction about
   tolerating losses now has a direct check through event credit
   (1071). Keeping exactly the entries selected by A answers a
   different question. An anchor inside a label cannot certify that
   the whole feature came from the labelled recording.
4. **Uncertainty.** Give the target endpoint alongside the ratio.
   Omitting both targets with losses explains the upper endpoint.
   Include the leave-one-surrounding-excerpt checks. Do not treat
   renders as independent, interpret the bootstrap as a guarantee or
   publish a per-target trace. The other dependence structures would
   require a different design.
5. **Thresholds and errors.** Present the inclusion proof and both
   paired comparisons in 1072. Preserve the signed primary difference,
   calibration constraints and dependence on duration. Separate the
   shifted thresholds, historical second search and fallback setting.
   Count wrong pairs, affected queries, additions and substitutions
   separately. Drop the attribution about two cuts and the hits-only
   ablation, which did not isolate their cause. The proposed higher
   threshold remains an open question.
6. **Precedents.** [Primary texts](prior-work.md) identify overlapping
   matches, smoothing after alignment, shifted queries and scoring
   units. The splice belongs to §2. Omit distant comparisons, timings
   and any suggestion that window overlap itself is novel.
7. **Reproduction.** The offline runner supersedes the old opening
   instructions. Give revisions, the Python minimum, the later
   frozen-entry command and the separate kit limits. The tested route
   assumes a compatible checkout. No claim about public availability,
   a complete public build or independent access to private results.
8. **Focus.** Split the engine study. Keep the two error units and the
   direction of subtraction explicit. Move implementation detail to
   [methods](methods.md). Separate phase symbols and replace nearly
   coincident risk points with one signed bar per rule.
9. **Further evidence.** Leave independent timings, longer fades,
   unseen shared passages and product outcomes in the questions.
   We did not add experiments or inspect reserved material.
10. **Publication.** Adopt the question title. The author still
    controls release. Keep all draft and indexing restrictions.

### Scientific review

The first independent review confirmed the main counts, signed effects
and figures. Corrected four descriptions. The shifted decision did not
compete for selection, unresolved files may include copies, each of the
four comparisons has a minimum on its own index condition, and links
can skip intervening windows regardless of occupancy. The review also
found that swapping headings or borrowing another row’s interval passed
the old checks. Added exact headers, private and public engine rows
from 0741 and 0853, and regression cases for both mutations.

### Independent checks of the revised pages

- Both drafts together matched 716 numerical tokens to cited texts or
  arithmetic. Of those, 215 also matched the recomputation pool,
  197 cited a covered record without a pool match and 304 cited only
  other sources. Pool matches alone cannot establish wording, units,
  signs or denominators. The four tests include mutations with values
  that also occur elsewhere. The bundle was not opened.
- Checked the partitions of 239 and 1,582 misses, common and unequal
  thresholds, the two signed effects, shared-passage denominators,
  additions and engine populations by arithmetic. The Wilson endpoints
  for 61/63 round to 89.1% and 99.1%. The omission probability is
  13.25%. No fresh sampling or retrieval.
- Compared every row of the nine rendered article tables with Markdown
  (61 rows including headers) and all 11 recipe blocks with source.
  Regrouped the two figure inputs by duration, rule and bin. All 160
  numerators and 40 denominators agreed with the HTML. The private
  totals in legend order were 238/467/470/783 and 629/796/795/798 for
  15 and 20 s respectively. Public totals were 73/126/128/203 and
  170/210/212/216. Checked the SVG coordinates, browser marker
  positions, signed bars, thresholds and displayed counts. Regenerating
  the points from the bundle check text left the JSON unchanged.
- Inspected both widths and both themes. Put the zero line behind
  the bar and marked its end so the one-hit margin remains visible
  on a phone. Browser tests also keep all 648 example points fixed
  as 15 enter the winning bands and four leave them. The slider
  changes the start of the play. The grid buttons change the count.

### Final review

The second independent review checked the corrected articles, references,
figures, captures and built links. It confirmed the main counts, engine
intervals, passage settings and disclosure checks. Four corrections follow.

- The planned private recount analysis covered all 5,600 plays (0794,
  D4). All 1,582 misses occurred among the 4,000 shorter plays, which
  are the population for the primary comparison with pooling.
- Both approaches use the same audio. Only the recount also fixes
  the first search’s retained fits and hit lists.
- Ticks sit at bin centres. Their labels give the lower bounds.
  Updated the website, SVG and caption together.
- Neither method recovered any of the three missed 25 s cuts. There
  is no second-search recovery in that row to retain. The companion
  now locates the 46 additional successes among the 96 rescues.

The final number and rendering checks above still pass.

## 9. Session 190, sixth website draft and methods

See the [claim map](claims.md) and [commands](../../session-190-checklist.md).
This is a check against the written results and the rendered site. We
did not rerun searches, open the private bundle or reclassify any match.

- The original checker matched 716 numerical tokens in the two papers.
  The new check includes the methods, findings and open questions.
  It matches 1,168 tokens against their cited sources or stated
  arithmetic. A token can occur in more than one place. We also checked
  the meaning and order of the rows against the original tables.
- Reading down Table 1, the counts in the last four rows sum to 239
  and 3,214 original misses. Subtracting Search only from Recount only
  gives +4 and −31 plays. The registered long-fade comparison gives
  −6 of 2,808. Both retention intervals still include 90%.
- Table 2 uses the gains from Search as denominators throughout.
  On the extension, 622 pass with in-label hits, 619 with the earlier
  winners alone, 366 retaining all those winners and 272 with exactly
  that selection. None of these replay conditions changes the fit.
- Of 936 short plays with long fades, 18 passed both ways, one only
  by Search and one only by Recount. The controls in S3 start with
  the other 916. The two gains of 224 and 346 measure changes to
  different signals. The stress test near 240 uses selected queries.
- For the private comparisons, a file newly named can affect a result
  already wrong. A rule adding no flagged file can still flag recordings.
  The name comparison used at scoring does not establish a relationship
  by ear. The later listening conclusion is qualitative throughout.

### First review

The review confirmed the paired counts, the four replay conditions,
placement counts and units for errors. Changing the sign of a recall
difference or the union of the two blend results could pass the old
check. We now derive the signed gaps and check the absolute counts
and union against 1111. Mutation tests cover both errors. We clarified
the two baselines for S3, the selected and control queries in 1091
and the distinction between equal counts and shared plays in Findings.

### Rendered checks

- The locked offline build produced 12 pages. All five website unit
  tests and 23 site checks passed. These include the draft marks,
  metadata, links and fragments, credited audio, withheld material,
  controls and reduced motion. Chromium checked 320, 390, 768 and
  1,280 px in both themes with external requests blocked.
- The paper, methods, engine comparison and recipe reproduce 96 table
  rows including headers, and the recipe keeps all 12 command blocks.
  Figure 1 matches all 160 counts, 40 denominators and line positions.
  Regenerating its SVG gave identical bytes. Figure 2 matches all 12
  saved points, including the direction and length of each bar.
- Compared 61 figure files and four audio or credit files byte for byte
  with the tracked inputs. Checked all 29 repository destinations
  locally. The ten external source links in these documents are unchanged
  and present in the build. We did not contact external hosts.
- Inspected the main tables, supplement, figures, guide and instructions
  at phone and desktop widths in both themes. The paper’s tables fit
  at 320 px. The wider methods tables keep their row labels while
  scrolling. A browser check caught a covered final column at 320 px.
  We reduced the minimum width of the smaller tables on phones and
  verified the last column again.
- We also opened the count tables in the figures. At 320 px the
  expanded Figure 2 made the page 669 px wide. The card now allows
  the table to scroll within its available width. The site test opens
  the counts before measuring the page. Both figures passed at all
  four widths in both themes.

### Second review of the sixth draft

A fresh review confirmed the paired results, four hit comparisons,
error units and both unresolved retention tests. It checked the
distinction between name overlap and subsequent judgements by ear,
the built links, tables and phone and desktop figures. It found three
changes to make before integration.

- A sign change on the upper endpoint of the overall recall interval
  could pass the text check and make the interval include zero. The
  checker now compares both signed intervals with 1081. The tests
  reverse each of the four signs in turn.
- The extension pools the first and last seven seconds of the surrounding
  track within the play. It matches their combined root mean square
  level to that of the whole target passage before applying the ramps.
  We checked the description against `mix_block` in
  [the generator](../../../scripts/analysis/mixing_conditions.py).
- The open question now asks how the later judgements would change
  the frozen scores. No scoring labels or counts changed.

## 10. Session 196, tracklist errors

The [new note](shared-passages.md) uses the [aggregate studies](claims.md)
through 1181. We checked the articles, methods, note, findings and questions
against the written results. No searches, private evidence or score changes.
See the [checklist](../../session-196-checklist.md) for commands.

- In 1181, 212 + 204 and 218 + 303 reproduce the 416 and 521
  source credits in 1151. The five substitutions bring 303 up to
  308 affected queries. Count the two relatives separately to get
  202 + 194 and 306 + 292 wrong pairs per index. The partial cues
  give 218 − 116 = +102 and 0 − 96 = −96 clean answers by duration.
- In 1162 the same source can recur in several omission tests. Count
  one of 200 sources across 15 queries separately from one of 3,000
  controls and four of 1,400 sources across 12 queries. At the engine
  comparison’s primary settings 25 and 48 queries over 97.90 hours
  give 0.255 and 0.490 per hour. Substituting the 28 and 82 query-file
  pairs would change both rates.
- In 1141 ten extra credits out of 936 give +1.07 points. In 1173
  the two maxima equal 9/28. The strict comparison admits neither.
  In 1181 a single play accounts for both rules’ gains on the same
  240 blends and their additions in both full-copy catalogues.

### First review and corrections

The first review found that the shorter engine account had lost the
sampling procedure. Restored the maximum relative strength per pair,
the quarter-threshold floor, unequal selection probabilities and missing
outcomes.
The note now states the primary gain result and counts three new
assertions on indistinguishable cues, including the correct source.

The earlier checker accepted 521 in place of the 576 queries in the
paper and a swap of the note’s two source totals. We now check the
headlines in both accounts and the ordered counts in the note against
the source rows. The new mutation tests also change signs, durations,
error units and the contrast tie. Numbered tables and their scroll
regions use the visible caption as their accessible name. Text labels
in the first column are row headers. The browser checks the associations
and that both pairs of narrow tables fit at 320 px.

### Final review of the shared-passage note

The independent review of `630eadd2` confirmed the sample definition,
the comparison by duration and the tie on the complete copy. It found
two places to improve the record.

- The intact-excerpt score counts seven recording-file pairs across
  six recordings. It does not report seven distinct library files.
- The text scan accepted 218 in place of 212 for the default and
  missed a swap of the two full-copy counts. The checker now compares
  the default’s 212 clean answers and zero changes with 1181. It checks
  the two new wrong query-file pairs and three new assertions per rule
  separately. Tests mutate each of these counts.

The six research documents passed 1,251 numerical checks against source
text and arithmetic. The rendered pages match the headings and all
93 table rows including headers. We checked caption associations on
14 tables, the recipe’s 12 command blocks and the local links. We
inspected both themes, including the two new tables at 320 px.
The site checks cover draft status, privacy and the files in the build.
This verifies the presentation of existing results. We did not repeat
the experiments or test a distribution.

## 11. Session 200, moving silence before a cue

The [note](shared-passages.md) uses the source-present comparison in
[1212](../../experiments/1212-cue-placement-results.md). Run
`python3 -B docs/publication/paper/check_numbers.py --list` from the root.
The [checklist](../../session-200-checklist.md) gives the offline checks.
We used only written aggregate results. No searches or private evidence.

- With 12 s copied in [1201](../../experiments/1201-shared-length-results.md),
  the two rows with unique sound first give 47 + 46 of 144. The reverse
  order gives 0 + 0 of 144. That makes 93 of 288 at those placements.
- The [placement table](../../research/2026-12-26-cue-placement.md)
  gives each plotted cell by duration, onset and side. The checker
  compares them to the [figure data](figures/cue-placement.json)
  and checks the paired rows against 1212. At 2 and 4 s each side
  has 24 families × 3 joins. Moving later clears 47 queries and adds
  53 on the other side. That gives 47 + 53 = 100 changes and 53 − 47 = +6
  affected queries. Count each file and the changes are −75 and +83.
  The paper’s six additional clean answers compare different rules
  on 576 queries in 1151.
- The 10 s grids divide the 32 s recording at 10, 20, 30 and at 5,
  15, 25 respectively. The two copies move from [14,26) to [16,28)
  and from [2,14) to [4,16). The drawing counts windows touched by
  those intervals. It takes the outcomes directly from the measurements.
- At 3.008 + 12 = 15.008 s the splice misses 15 s by 8 ms.
  [1221](../../experiments/1221-boundary-results.md) and the
  [window breakdown](../../research/2026-12-26-boundary-hits.md)
  give 2 × 2 = 4 winning hits in [5,15) on each of nine fits per
  index. Excluding crossing frames left 261–406 hits in two windows.
  No refit or attribution of peaks to samples.

### First review of the cue figure

The independent review confirmed the order, units and counts and
identified two ambiguities. The strips now say how many windows the
copy touches, and the caption names the shifted rule. The browser
test reads those visible labels. The note describes the boundary case
as a replay of another placement in the same study. The 128 ms frame
belongs to the continuous query and crosses the time to which the
splice in the unplayed reference maps.

### Final review of the cue figure

A fresh review of `e9038a72` found no further issues. The reviewer
checked the paired counts, the explanation of the third window,
the two states at three widths in both themes and the script-free
and Markdown versions. The rendered note retained its draft marks,
captions and row headers. The 1,288 number references passed the
source and arithmetic checks. All 25 site checks passed offline.
The [handoff](../../session-notes.md#session-200) points to the
retained build. These checks cover the presentation of prior studies.
They do not test the planned distribution.

## 12. Session 205, search timing

The [draft](search-timing.md) follows the [claim map](claims.md).
Run `python3 -B docs/publication/paper/check_numbers.py --list` and
`python3 -B docs/publication/paper/test_check_numbers.py` from the root.
See the [checklist](../../session-205-checklist.md) for the offline site
checks. We used the written aggregate results only. The public recipe
does not reproduce these synthetic tests.

- [1260](../../experiments/1260-short-timing.md) repeats the short cues
  from [1150](../../experiments/1150-shared-signals.md). With the source
  indexed, 24 families × 2 ends × 3 joins × 2 starts = 288 pairs per
  phase. Adding 10 s of tail alone changed no segment in 2,880 short
  comparisons across controls, rules and catalogues. Delay within 33 s
  preserves both grids relative to the cue (ADR 0028).
- [1261](../../experiments/1261-short-results.md), original shifted row.
  35 source-only changes + 5 changing both + 4 copy-only = 44.
  Source presence changed 13 + 27 = 40 times. The [paired counts](../../research/2026-12-26-short-timing.md)
  give 218 + 15 = 233 early and 207 + 12 = 219 late, also 233 + 13 − 27.
  Default gives 116 + 12 = 128 and 113 + 10 = 123, also 128 + 4 − 9.
  Its 17 changed sets include changes in copies.
- [1251](../../experiments/1251-period-results.md) recorded 140 hit
  losses on 144 longer pairs, with full recovery on fixed alignments.
  In [1262](../../experiments/1262-short-fits.md), 11 late-only and
  17 early-only chains leave 12 of 40 with both fits. Ten recoveries
  (one gain and nine losses) fall short of a majority of 40. Two fits
  differed across placements. No chain was lost to suppression.
- [1272](../../experiments/1272-chain-winners.md) illustrates
  `lines::distinct` and `chains::links` under `Matcher::Fitted`. At
  centres 300 and 900 frames the two normal lines predict the centre.
  So do 0.996 × 300 + 1.2 and 1.004 × 900 − 3.6. Each 11 beats 10
  within the four-frame tolerance. Adjacent windows need no gap check.
  At 900 the first winner predicts 897.6, off by 2.4, within
  4 + 0.004 × 600 = 6.4. The 0.008 speed difference exceeds
  1.5 × 0.004 = 0.006. The normal pair alone could link, with
  20 first-pass hits in two windows, enough for refinement only.
- [1271](../../experiments/1271-chain-results.md) counts only 28 of
  38 one-sided chains for the primary test. The other ten never
  earned shifted credit. [1272](../../experiments/1272-chain-winners.md)
  compares window maxima after scoring. [1273](../../experiments/1273-chain-exchange.md)
  exchanges lines before selection. Round 128 divided by each speed.
  At 8 kHz, 80,000 samples give 625 normal steps and leave 20 and
  117 samples at steps 129 and 127. The joint exchange reversed chain
  presence both ways in 9 + 16 = 25 pairs. The 26 cases with both
  neighbouring speeds winning need not be the same cases.
- At +64 samples (8 ms), 20 + 35 = 55 shifted source changes include
  20 + 19 = 39 with only one chain. All 28 and 39 were offset from
  the reference by half a hop. [1263](../../experiments/1263-short-phase.md)
  compares the two sides separately. Neither comparison isolates
  alignment across phases.

### First review of the timing note

The independent review confirmed the paired results and illustration.
We clarified three points. The tail control extends 15 + 8 = 23 s
to 33 s at the same onset. The exchange moves four sets of source lines
before per-window selection and leaves the other lines in place.
Alignment in the half-hop comparison refers to the first pass at normal
speed. Refinement can start at a different sample. The number tests
also check these distinctions.

### Final review of the timing note

A fresh review of `b06a4fb1` found no further issues in the text or
rendered output. The reviewer checked the distinction between the
26 descriptive cases and the 25 two-way reversals, the limits of
the replay, table headers, links, draft metadata and the narrow,
desktop and script-free captures. All 1,337 numerical references and
seven checker tests passed again. The retained build matched the
145-file inventory after cleanup. The 26 browser and static site
checks cover the local draft. Distribution still needs a separate audit.

## 13. Session 217, two comparisons

Run from the root with the committed sources.

```sh
python3 -B docs/publication/paper/check_numbers.py --list
python3 -B docs/publication/paper/test_check_numbers.py
```

The [claim map](claims.md) separates historical v2, corrected v3
and the studies on previously scored material. This check compares
written sources, arithmetic, published rows and selected aggregate
cells. It does not open the evidence bundle, generate queries, rerun
the detector or verify a distribution.

- The [repeat](../../research/2026-12-27-window-repeat.md) gives
  the two strict counts and equality checks beside A and B. Compare
  the version table in the [recipe](../unmixdb-window-test.md).
  The control loss is the third qualifying window, despite 68 + 419
  exceeding 60 + 346 + 3. The old paired margins failed before the
  strict check failed in a separate diagnostic.
- Compare Table 3 to the three overall v3 rows of the
  [placement table](../../research/2026-12-27-placement-stability.csv).
  Read transitions from the [paired study](../../research/2026-12-27-placement-stability.md).
  The 343 + 268 completions and 15 + 34 first credits are disjoint.
  No double miss became a double success. The 690, 71 and 128 count
  only one-sided answers. Count two successes twice to recover Table 1.
- The [link figure](figures/search-links.json) uses the shifted rows
  at zero in 1281–82. Keep 0.996 and 1.004. Restoring 1.000 at the
  later centre reduces the speed discrepancy to 0.004 with the first
  winner. The position discrepancy stays at 2.4 frames (see §12).
  In the actual comparison 425 + 45 − 1 = 469. The seven additions
  change 39 affected reports to 46 and 43 wrong assertions to 50.
- Compare errors with the source in the [first-window rows](../../research/2026-12-27-first-windows.csv)
  by command, phase and selection. Use the [broader counts](../../research/2026-12-27-window-diversity.csv)
  separately for survival and weakest music windows. Under shifted,
  30 − 10 = 20 failed grids and 20 − 13 = 7 lost files (1304).
  At +64 the frame check removes six of nine added wrong assertions
  on either catalogue. There were no equal-hit first-window controls.
- Sum the [B4 joint condition counts](../../research/2026-12-27-engine-counts.csv)
  before dividing. Compare the [figure totals](figures/engine-weights.json)
  and the two [weight scenarios](../../research/2026-12-27-engine-weights.csv).
  Endpoints are 28/1664 and −238/536. At 536/2200 the difference
  is −210/2200. Round directly to −9.5 points in Table 3. With the
  138-query condition removed, the first endpoint becomes −26/1526.
  At unchanged weight the gap is −12.11 points. At 536/2062 it is
  −12.80. No combination of these two negative endpoints can tie.

The number check compares both SVGs with the [renderer](figures/comparisons.py).
Use the [website procedure](../../website.md#research-comparisons)
to check the browser calculations, keyboard controls and static alternatives.
See the [session checklist](../../session-217-checklist.md) for the run record.

## 14. Session 222, one version at a time

Follow the [reader recipe](../unmixdb-window-test.md#check-paired-starts-from-one-run)
with one completed extension. [1440](../../experiments/1440-paired-check.md)
registered the checks. [1441](../../experiments/1441-paired-results.md)
reports both isolated replays. The [command](../../../scripts/analysis/check_paired_starts.py)
checks the designs, versioned scores and fitted detection counts.
It reuses the saved-record validation, native grid replay and file and
interval scoring from 1350 and the schedule and pairing from 1360.
The transition matrices linked in §13 give the expected counts. Only the replayed
events contribute to the output.

Read Original to Recount by starting state. Of 394 early-only and
296 late-only blends, 343 and 268 became two successes. Of 1,262
double misses, 15 became early only, 34 late only and none became
two successes. Each of the latter would have added two credits.
No credit was lost. For Search, agreement adds 1,511 two-success
pairs and 1,226 double misses. Check their sum separately from recall.

Run the two source checks in §13. They check the printed table against
the aggregate CSV, the arithmetic and the recipe commands. They do
not read saved runs. Equal tables across versions do not check
individual agreement. Keep the two-run audit and its archive checks.
The [session checklist](../../session-222-checklist.md) records
the remaining site and distribution checks.

## 15. Session 223, local research packages

Follow the [package procedure](../unmixdb-window-test.md#run-from-a-local-source-package).
The [exporter](../../../scripts/analysis/window_package.py) pins each
manifest including the original source revision and three fixture
substitutions. The runner records a different commit made locally from
the reduced files. Check both identities. A matching manifest does not
establish who supplied the tool or whether we may share the sources.

The [registration](../../experiments/1450-window-packages.md) separates
the [fresh current study](../../experiments/1451-package-current.md)
and [historical checks](../../experiments/1452-package-history.md).
Check the two combined result hashes and both statistics hashes.
The original runner writes the statistics file without checking its
digest. Reuse the saved run with the current checker for Table 3.
Check all four transitions from each state, including empty cells.

Run the two source checks in §13, then
`python3 -B -m unittest discover -s scripts/analysis -p test_window_package.py`
from the repository root. They check the package table, command order
and digest order as well as the invented fixtures. The [checklist](../../session-223-checklist.md)
records the separate rendered link and draft checks. Rehearsing these
commands locally does not verify a public checkout.

## 16. Session 224, from plays to claims

Use the [recipe](../unmixdb-window-test.md#check-the-paper-against-the-results)
on the output of the extended command. The source checks in §13 still
apply. They locate numbers in cited texts and check selected rows,
expressions, signs, figures and instructions. The optional bundle
comparison looks for matching values within cited experiments. The
new [paper check](check_results.py) instead takes its inputs from
the [replay](window_results.py). It checks named passages and complete
table rows in Markdown. The [tests](test_check_results.py) include
mutations that keep the same numbers under different labels.

**Pins and joins.** Use the §14 input checks on each run. These pin
the four designs, control score, control check, combined result and
statistics. The matcher comes from the control metadata, implicitly
v2 when absent. Check the revision separately as in §15. Reconstruct
the expected labels in design order. Join evidence by query, check
first-search reports and replay native counts and spans on both grids.
There is no second independent report for the shifted search. Check
both arms’ fit totals. The control score’s `figure[].found` also
pins individual decisions. For the extension we check against aggregate
results. A successful replay alone cannot authenticate its input files.

**From decisions to rows.** Use `mixing_score.paired` at 240 hits in
three qualifying windows. Require agreement between positive overlap
and best IoU at least 0.30. Check for other files, false events and
names on omission. Match `result.json` under `control` and at the top
level, both `any` and `event`, for `all` and the extension’s `both_long`.
Check the corresponding counts in `statistics.json` under `control`,
`extension` and `both_long`.

| Printed value | Replayed quantity |
|---|---|
| Table 1 totals | `plays.n`, `L`, `L+S`, `L2r` in order. Both unions preserve L. |
| Original misses | `miss = n − L`. The four rows are `both`, `second`, `recount`, `neither`. The Search gain count is `rescued = both + second`. |
| Headline and methods | Partition the control by duration and join and the extension by join. For the short example restrict `both_long` to 15 s. The union of Search and Recount found `n − neither`. |
| Table 2 | On Search gains use `window_statistics.witness` on the same fit for both scores. Read `A`, `B`, `frozen`, `C`, `identical`. The `frozen` count allows losses. It equals the sum of `lost` (observed losses) and C here. Check `rescued − measured` before interpreting failures. |
| First study | Recalculate registered Search minus Original with `unmixdb_window_score.paired` and compare with `score.json` → `registered.a`. Use `public_rescues.uncertainty` on targets with misses for retrospective retention and `fixed_hit_replay.limits` on all targets for B and C. |
| Extension | Use `mixing_score.bootstrap` and `robustness` with the registered whole-target draws. For each population, retention is `both / rescued`. The difference in percentage points is `100 × (L2r − (L+S)) / n`, equivalently `100 × (recount − second) / n`. Compare unrounded limits before checking printed precision. |

**Two versions.** Pair by design and query. Compare credit directly,
compute the changed example’s shifted band sizes and count surviving
entries within each fit. Compare the complete first lists by digest
of sorted-key JSON in memory. Those digests compare supplied lists,
without establishing the authenticity of either list. Keep the §14
check for Table 3. See [1460](../../experiments/1460-article-check.md)
and the [checklist](../../session-224-checklist.md) for reproduction.

The test plans and historical failures remain documentary evidence.
The commands here do not repeat decoding, searching, continuous-phase
or context sensitivity calculations, the altered-signal controls,
the withheld bundle or private analyses. None estimates performance
on unseen recordings or verifies a public distribution.

See the [replay results](../../experiments/1463-article-results.md) for
the two matcher versions and the separate comparison by query.

## 17. Checking the engine comparison

From the repository root with Python 3.11 or later, offline, run

```sh
python3 -B docs/publication/paper/check_engines.py
python3 -B docs/publication/paper/test_check_engines.py --article
python3 -B scripts/analysis/check_engine_weights.py docs/research/2026-12-27-engine-counts.csv docs/research/2026-12-27-engine-weights.csv
python3 -B docs/publication/paper/check_numbers.py
```

The first command checks the [article](engines.md) and Figure 1 data.
The second changes samples, signs, units and other claims in memory
and requires rejection. The third checks all weighting scenarios.
The last compares written sources, including table transcription,
and redraws the Markdown figure in memory. A number appearing in a
source can still describe a different sample or rule. The new check
binds selected sentences and captions to their roles. Read the rest
as prose. See [1482](../../experiments/1482-engine-results.md) for counts.

- **Table 1.** At H = 131 and k = 0 the difference is
  (739 − 763) / 1,080, also (163 − 187) / 1,080. The reported interval
  crosses zero and extends below −5 points. Matching 181 positives
  out of 419 says nothing about the rate of other errors. The two
  sets of counts, the calibration plateau and the leave-one-family
  ranges come from 0740–43. The 0803 pool cannot reproduce them.
- **Table 2.** Sum the four effect rows of 0853. Distortion and bass
  account for (272 − 132) + (789 − 682) of the last row’s 304 extra
  plays. This checks threshold transfer arithmetic. It cannot verify
  the play exclusions, detections, absence of wrong entries or intervals.
- **Table 3.** Use the [aggregate](../../experiments/data/0803-risk-curves.json)
  pinned in [1480](../../experiments/1480-engine-check.md). Each rate
  allows half a unit in the fourth decimal place, each side’s hours
  half a unit in the second. Require a unique integer event count in
  the product of those ranges. Intersect the hours consistent with
  every count. Test each ceiling and gap across the remaining range.
  Even 0.52 can pass a test tolerance at a development ceiling of 0.5.
  Related events per eligible query and wrong query-file pairs have
  different denominators or counting units.
- **Thresholds.** The printed ranges alternate joint and other-only
  within each budget, pair H then triplet level 72 + k. They bound
  the lowest feasible integer using sampled failures and the reported
  feasible rule. Intermediate levels may be missing. The usual pair
  and research triplet settings on the same test split give 1,587 and
  1,381 answers at 30 s. Those are different queries from Table 1.
- **Uncertainty.** Recover integer recall counts from percentages and
  calculate differences from discordant counts before rounding. For
  instance, −210 / 2,200 gives −9.5 points at one decimal and −9.55
  at two. Rounding the latter again would change Table 3. A saved
  interval endpoint such as −16.05 can support either neighbouring
  tenth. The written source specifies which was printed. The aggregate
  supports checking the decision against the reported interval. It
  cannot establish the draws, family membership, recording overlap,
  exact exposure, listening outcomes or completeness of the searches.
- **Figure 1.** Use the original B4 joint rules. Reweighting changes
  recall only. Removing interruptions leaves a gain of 28. Removing
  the speed-change condition too subtracts 54 from that gain. Keeping
  the continuous change of speed matters. Neither operation repeats
  calibration or supplies an interval for the changed comparison.
