# The draft's numbers checked against their sources

Session 150, 2026-12-20. Two checks, both run on the committed draft.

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

Result on the final draft (the line is in `work/s150/number-check.txt`):
see the last line of this file, written after the review's fixes.

**What the script does not check.** That a number found in the cited
file is quoted in the same context (panel, rule, threshold, denominator).
That is what the review was asked to look for (below), and the session
read each paragraph against its files once by hand.

## 3. The review

Codex `gpt-6.2-sol`, reasoning effort high, read the draft at commit
`19d76684` as a sceptical ISMIR referee, with the experiment files and
the literature notes (findings and what became of them: the notes
"Session 150"). The paragraph on session 146's ablation was added after
that commit, on the orchestrating thread's request, and was not in the
reviewed text.
