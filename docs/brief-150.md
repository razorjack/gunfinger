# Brief 150: the first draft of the paper, every number traced to an experiment

Session 150, 2026-12-20, from 05:40; WORK-DONE by 08:30. Branch `s150-paper-draft`, made from `night-2026-12-19` at `82507c5a`. The rules shared by the night's sessions are in `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-19/common.md` (not copied here). The session file follows verbatim.

## The session file

> # Session 150 (publication): the first draft of the paper, every number traced to an experiment
> 
> Read `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-19/common.md` first; its rules bind this session. Then, in this order: `docs/research/2026-12-17-literature-review-notes.md` and the review it summarises with its source table; `docs/research/2026-12-19-outside-advice.md`; the decisions of 2026-12-19 and 2026-12-20 in `docs/decisions-queue.md`; and the night's outcomes: 0790-0795 (session 137), 0800-0805 (138), 0810-0812 (139), 0830-0834 (142), 0840-0843 (143), 0850-0854 (141), 0870-0874 (145), 0880-0883 (147), 0900-0909 (148), and, when their branches are merged or their WORK-DONE exists, 0860-0869 (144) and 0890-0899 (146). Then the experiments they build on, as you need them (0703-0713, 0740-0743, 0760-0763, 0770-0773, 0400-0403, 0705).
> 
> - NN is 150. Branch `s150-paper-draft`, made from `night-2026-12-19` (it holds every session of the night except 144 and 146, which are still running). Experiments: none; if you must compute something, use 0910-0919. Add your documents to CLAUDE.md's item 18 as one sentence at its end.
> - Yours: `docs/publication/paper/` (new). No code changes; analysis only by running existing scripts on saved data (for example `scripts/analysis/evidence_bundle.py check`). CPU: 2 threads. No NAS slot. Time: WORK-DONE by 08:30.
> - This is a writing session. One reviewer (GPT Sol 6.2 high, as the common file says) reads the draft as a sceptical referee of the venue you name: it gets the draft and the experiment files, not your summary, and looks for claims the evidence does not carry, numbers that differ from their source, and related work misdescribed.
> 
> ## Why
> 
> The user has decided to publish what the project learned: a website with interactive supplements and possibly a paper. Until tonight the findings were spread over 900 experiment files written for the project's own use. Tonight's sessions produced what a paper needs: a registered result on fresh private recordings, the same test on public data anyone can regenerate, a result on real public mixes, an evidence bundle with an offline check, and figure data. Nobody has yet written the argument down from start to end, so nobody knows which sentences the evidence carries and which it does not. A first draft is the cheapest way to find the holes while they can still be filled by an experiment.
> 
> ## What the draft must be honest about
> 
> The story changed during the night, and the draft follows the evidence, not the plan:
> 
> - The plan's headline (the adviser's) was that short plays are lost to window placement and a second grid of windows recovers them. The first half holds on three materials (0712 seen, 0794 fresh, 0851 public). The second half is superseded: the second search adds almost nothing beyond a second decision on the first search's evidence (L2r; 469 of 476 rescues, 0794), and rules of fewer windows find far more short plays at an equal count of related versions named, but pay for it elsewhere: V3 at 200 names unrelated files (0794, 0903), W2 at 240 and V3 at 242 name related versions on shared passages by placement (0905). So "equal count of related versions" on one panel did not predict the risk on another. That is itself a finding about how such rules must be compared.
> - The comparison of the two engines at an equal rate of related versions named (0740-0743, 0800-0805) is retrospective on seen arms; say what it can and cannot support.
> - Everything at the scale of 40,666 records is on a private collection. What a reader can rerun: UnmixDB's open half (0850-0854), two public mixes (0870-0874), and the evidence bundle's offline check (0841). State for every claim which of the three kinds of support it has: private and registered, public and reproducible, or seen and exploratory.
> - What is not shown: real mixes with short plays (the two public mixes have none under 30 s, 0872), anything on kept material, listening-checked truth for the related-version labels beyond the verdict files.
> 
> ## Deliverables
> 
> 1. `docs/publication/paper/claims.md`: a table of every claim the paper makes, one row each: the claim in one sentence, its kind of support, the experiment files and data files behind each number, the material (how many recordings, plays, queries), the interval, what would falsify it, and what a referee will object. Mark claims you consider ready, claims that need one more experiment (name it and its cost), and claims to drop.
> 2. `docs/publication/paper/draft.md`: the paper, in full prose, at the length of a conference paper (about 6 pages of text): title, abstract, introduction with the problem (identifying the tracks of one's own collection in a DJ mix: speed changes, short plays, blends, related versions), related work from the review (cite only what the notes say was checked against the source, and mark the rest as unchecked), method (the ladder; the invariant engine only as far as the comparison needs it, described from our code and the two papers in `work/papers/`, never from another implementation), experimental protocol (registration before the run, fresh recordings by the ledger, families and related versions, the error groups, intervals by resampling recordings), results, limitations, reproducibility statement (the bundle, the public recipe, what cannot be released and why). Tables in Markdown; figures as references to the data files in `docs/publication/figures/` and `docs/experiments/data/`. Every number carries its experiment in a comment or footnote so that a later session can check it mechanically.
> 3. `docs/publication/paper/open-questions.md`: what stands between this draft and a submission, ranked: experiments (with the material they need, including what only the user can provide: real mixes with tracklists, listening, the Mixotic download, the decision on the kept sets), text, rights (0821), and the choice of venue with your reasons (the adviser proposed a short ISMIR paper on the mechanism and a later TISMIR benchmark paper; say whether tonight's results change that).
> 4. A check, run and recorded: every number in `draft.md` that the evidence bundle covers agrees with `evidence_bundle.py check`'s recomputation, and every other number agrees with its experiment file (a script that extracts the footnoted numbers and compares is welcome if it is short).
> 
> Write for a reader in music information retrieval who knows audio fingerprinting and has never seen this project. No project jargon in the paper's text: "the ladder", "R", "L2r", "V3", session numbers and experiment numbers belong in the footnotes and in `claims.md`, not in the prose; give each system and rule a descriptive name once and keep it. The user's style rules hold (the common file): no em dashes, plain words, no promotional language. The private collection is described by its size and kind only; no artist, title or path of a private recording appears in the paper (the experiment files that name some are a known issue, decisions queue item 21).
> 
> Your final message: the abstract as drafted, the claims table's ready / needs work / drop counts with the three most important holes, the venue recommendation, and what you need from the user.

## State at the start (05:40)

- The night branch holds sessions 137-143, 145, 147 and 148. Sessions 144 (key lock in gaps) and 146 (the ladder's ablation) are still running; neither has a WORK-DONE at 05:40, so 0860-0869 and 0890-0899 are not read, and the draft says the ablation is pending.
- `evidence_bundle.py check work/release/2026-12-20/` passes 241 of 241 comparisons at 05:55 (`work/s150/bundle-check.txt`, main checkout).

## Plan (indicative times)

- 05:40-06:15 read the review notes, the outside advice, the decisions, the night's experiments and the older ones the draft cites.
- 06:15-06:45 `claims.md`.
- 06:45-07:30 `draft.md`.
- 07:30-07:45 `open-questions.md`; the number check (`check_numbers.py` in `docs/publication/paper/`, a reader of the footnotes against the experiment files).
- 07:30-08:05 the review (Codex `gpt-6.2-sol`, high), as a sceptical ISMIR referee; fixes.
- 08:05-08:30 notes, status, roadmap, CLAUDE.md item 18, commit, WORK-DONE.

## Decisions

- **D1. Venue named for the referee: ISMIR, a full paper (6 pages of text plus references).** The adviser proposed a short ISMIR mechanism paper; the session file asks for a conference paper of about 6 pages. The reasons and the alternative are in `open-questions.md`.
- **D2. The headline follows the night's evidence.** Claim A: short plays are lost to the placement of the windows with the evidence in hand (three materials). Claim B: rules compared at an equal count of related versions named on one panel are not equal in risk on another; the comparison of window rules is the worked example. Claim C, the engine comparison at equal risk, is a secondary, retrospective result. The second grid as a remedy is reported as superseded by a second decision on one search.
- **D3. Citations.** Only works the notes of 2026-12-17 list as checked against the source ([02], [08], [09], [23], P5, [37]) and the three the project has read in full and holds in `docs/references.md` (Wang 2003; Six & Leman 2014; Six 2021) are cited as checked. UnmixDB's paper is cited as the dataset's source and marked unchecked; every other work of the review is marked unchecked or left out.
- **D4. No new computation.** The check of numbers reads the experiment files and the bundle's check output; experiment numbers 0910-0919 stay unused.
- **D5. Private names.** The draft names no private recording, artist, title or path. The two public mixes and UnmixDB are named. `claims.md` cites experiment files, some of which name private recordings (decisions queue item 21); it copies no such name.
- **D6. The review's findings taken in full.** Six major and the smaller ones (`docs/publication/paper/check.md`, section 3). The claims table gained D5 (the development mixes) and narrowed A3, A4, A5, B1-B3, B5, C1, C2, D1-D4. No second review: the fixes narrow wording to the sources the reviewer cited.
- **D7. Session 146 merged at 06:05** (the orchestrating thread's message): its ablation is in Sections 3.1 and 5.3, printed beside 0905 as asked. Session 144 had no WORK-DONE when the results were written and is not cited.

