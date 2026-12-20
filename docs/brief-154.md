# Brief 154: the paper's second draft, at length, with its figures drawn

Session 154, 2026-12-20, from 07:01; WORK-DONE by 09:15. Branch `s154-paper-second-draft`, made from `night-2026-12-19` at `40ca6ef3`. The rules shared by the night's sessions are in `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-19/common.md` (not copied here). The session file follows verbatim.

## The session file

> # Session 154 (publication): the paper's second draft, at length, with its figures drawn
>
> Read `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-19/common.md` first; its rules bind this session. Then everything in `docs/publication/paper/` (the first draft, its claims table, open questions, the number check), the brief of session 150 (`docs/brief-150.md`: what the draft must be honest about and how it is written), and the results that arrived after the first draft: 0920-0923 (session 151: the one-search rules on 3,000 new absent recordings, registered), 0930-0934 (session 152: the night's results in the evidence bundle, the offline check of 388 comparisons, what timed hits disclose, the public kit), 0860-0864 (session 144) and 0890-0893 (session 146) as far as the first draft does not already use them.
>
> - NN is 154. Branch `s154-paper-second-draft`, made from `night-2026-12-19` (every session of the night). Experiments: none; 0950-0959 if you must compute something. Add your documents to CLAUDE.md's item 18 as one sentence at its end.
> - Yours: `docs/publication/paper/` and a new `docs/publication/findings.md`. No Rust change; Python only for figures and the number check. CPU: 2 threads. Time: it is about 07:05; **WORK-DONE by 09:15**.
> - Session 153 runs beside you: the registered test of wrong versions by placement on new recordings with an indexed relative (experiments 0940 and up; it does not edit `docs/publication/paper/`). Its result will not exist before about 09:00. Write the draft so that its second point states what is registered today and marks the one sentence and the one table row that 153's result will replace or confirm, with a comment naming experiment 0940 and up; do not wait for it and do not guess it.
>
> ## Why
>
> The first draft (session 150) put the argument on paper in one pass and listed its own holes. Since then one hole was half filled (the absent-recording half of the second point is registered on new recordings, 0921) and another closed (the central results can be recomputed offline from the evidence bundle, 0931). The draft is also about 500 words over the length of the venue it names, has no drawn figure, and its related work cites sources the first session marked as not read. A second pass now is worth more than later, because the user reads it this morning and decides from it whether a paper is realistic and what to provide (real mixes, listening, the venue).
>
> The user also builds a website. Its research pages need the same findings in plain language for a reader who is not a referee: what was found, how sure it is, what anyone can rerun. No such page exists.
>
> ## Deliverables
>
> 1. **`draft.md`, second draft.** Fold in 0921's registered readings (with their size: three recordings against two decides only a direction), 0931-0934 (the reproducibility statement: what is recomputed offline, the public kit, and the limit that timed hits of private queries are specific to the recording, so their release is undecided), and check that 0893's sentence on the three-window condition stands beside 0905's. Cut to the venue's length (state the word count before and after); the engine comparison to one paragraph, as the first draft's own open questions advise. Keep every number's source comment; rerun `check_numbers.py` (with the bundle `work/release/2026-12-20-b/` in the main checkout, as `check.md` records) and record the run.
> 2. **Figures, drawn.** From the committed data files (`docs/experiments/data/0794-window-rules-figure.json`, `0851-unmixdb-window-plays.json`, `docs/publication/figures/data/`, and what the bundle check recomputes), as vector files under `docs/publication/paper/figures/` with the script that draws them (matplotlib is not installed on this machine and nothing is installed system-wide: make a virtual environment under `work/s154/venv` and install it there, or draw the SVG with the standard library; the drawing script states which, with versions. If a figure needs a number that no data file holds, say so and leave it out). At least: recall against the play's phase on the window grid, one curve per rule, private fresh panel and public data side by side; plays found against risk for each rule (related versions named on the shared panel, the margin or count on absent recordings), which is the figure that carries the second point. Colour-blind-safe, readable in grey, labelled in the paper's descriptive names (no project jargon), each with a caption of two or three sentences that says what to see and what not to conclude. Look at each rendered figure before you commit it.
> 3. **`claims.md` and `open-questions.md`** brought up to date: rows whose support changed, the counts of ready / needs work / dropped, and the ranked list of what stands between this draft and a submission, with what only the user can provide.
> 4. **`docs/publication/findings.md`:** the findings for the website, about 800 to 1,200 words, plain language, for a reader who knows what a DJ mix and an audio fingerprint are and nothing about this project. For each finding: what was found in one sentence, the evidence in one or two (with numbers), how sure it is (registered on new recordings, public and rerunnable, or exploratory), and what a reader can rerun themselves. Then a short part on what is not known yet. The user's style rules hold; no promotional language; private recordings are not named.
> 5. One reviewer (GPT Sol 6.2 high) reads the second draft and `findings.md` as a sceptical referee, with the experiment files: claims the evidence does not carry, numbers that differ from their source, related work misdescribed, figures that mislead.
>
> Your final message: the abstract as it now stands, the word count, the figures made (paths), the claims table's counts with what changed, and the three things the user most needs to decide or provide.

## State at the start (07:01)

- The night branch holds sessions 137-148, 150, 151 and 152. Session 153 (wrong versions by placement on new recordings with an indexed relative, experiments 0940 and up) runs beside this session; its result is not expected before about 09:00 and is not waited for.
- The first draft (session 150) counts 5,451 words of prose and 484 words in its two tables (comments left out, from the title to the references; the method is `wc.py` in the notes, section "Session 154").
- The bundle `work/release/2026-12-20-b/` and its check (`work/s152/check.json`, 388 of 388) are in the main checkout.

## Plan (indicative times)

- 07:01-07:15 read the paper's files, brief 150, 0920-0923, 0930-0934, 0860-0864, 0890-0893.
- 07:15-07:30 matplotlib in `work/s154/venv`; the two figures drawn and looked at.
- 07:30-08:15 the second draft, cut to length; `check_numbers.py`.
- 08:15-08:35 `findings.md`, `claims.md`, `open-questions.md`.
- 08:35-08:55 the review (Codex `gpt-6.2-sol`, high); fixes.
- 08:55-09:15 notes, status, roadmap, CLAUDE.md item 18, commit, WORK-DONE.

## Decisions

- **D1. Figures with matplotlib 3.11.2** in `work/s154/venv` (Python 3.15.3), drawn to SVG with text kept as text; the script is `docs/publication/paper/figures/draw.py`. Figure 1 pools cut and faded plays per length, since each cell of the public data holds 14-34 plays per second of phase; the public phase is the play start modulo 10 s, floored to whole seconds.
- **D2. Figure 2 shows what the data files hold and no more.** Plays found on the fresh panel (summed from `0794-window-rules-figure.json`) against the margin on its 200 absent recordings (the strongest unresolved file without a name link, recomputed by the bundle check). Left out, because no data file holds them: the related-version counts of the new rules (0792's `work/s137/cost.json` is not committed; they are 105-108 by construction and printed in Table 2), the registered counts of 0921 (in its experiment file only), session 135's margins after the two pairs explained by name (0931 says the bundle cannot give them), and the shared-passage counts of 0905. Margins of three rules at 240 that the bundle's table does not list (shifted, two-window, overlapping-window) are the threshold minus the strongest file under the same count at the rule's matched threshold, which the bundle gives; the values equal Table 2's.
- **D3. Session 144's key lock over the gaps (0860-0864) is not cited.** It is a product result on the development mixes (cost and identity of confident plays) and bears on neither of the paper's points; the length limit rules out a sentence for context.
