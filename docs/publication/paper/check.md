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
