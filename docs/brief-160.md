# Session 160. The paper and open questions for the website

The user has chosen the website as the paper's only venue. Revise the paper, its open questions and the surrounding research pages into a coherent third draft for a reader outside the project. A reader should understand what the measurements establish, how to check them, where the comparison fails and which questions could change the conclusion. Preserve technical depth. The six-page limit, anonymous review and submission planning no longer apply. This is a draft. No publication or deployment.

Work in your T3 worktree on s160-paper-website from master at 530d4e25. Scratch and logs only in /home/razorjack/Projects/opensource/gunfinger/work/s160/ in the main checkout. Read the working rules of /home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-19/common.md with this brief overriding the old branch, timing, reviewer fallback and data rules. Daytime, maximum 6 CPU threads across commands, nice -n 15. No Claude threads or fallback. No other session edits this work. No new experiments. Use existing research and documentation, not private recordings. Do not touch the NAS, corpus, listening answers, verdicts, panels, kept material, evidence key, work/panako/ or any fingerprinting implementation source. No changes to private data, product, research code, detection, or held-out status. Do not push, publish, post or contact authors.

## Reading and scope

- AGENTS.md, CLAUDE.md (especially items 18 and 19 and relevant reading), docs/brief.md, docs/session-rules.md, docs/decisions-queue.md (Decided since 2026-12-17), docs/website.md. Read docs/research/2026-12-17-literature-review-notes.md before the review, and 2026-12-19-outside-advice.md. Read docs/publication/paper/claims.md before draft.md, open-questions.md, check.md, check_numbers.py, then findings.md and the public recipe and evidence README. Check session 150, 154, 153 and 159 notes, the experiments that support what you write and ADRs 0027-0029. Keep the two searches and the shifted decision distinct. Only shifted is offered for short plays, opt-in. The 380-hit two-window reading was exploratory. The paper concerns generated short plays.
- Own docs/publication/paper/, docs/publication/findings.md and the research pages' copy and metadata in website/ as needed. Keep the existing design, URLs and article sources. The site reads the Markdown at build time. Keep paper, questions, findings, links, figures, legends and summaries consistent. Do not rewrite the personal page. No new dependency or broader website redesign.

## Deliverables

1. Verify the remaining references against the original publications, especially Schwarz and Fourer on UnmixDB and both Sonnleitner and Widmer quad papers. Recheck the claims using the six sources in the literature notes and verify bibliographic details for all cited works. Use work/papers/ in the main checkout and academic web sources, keep downloads in work/s160/. Read papers only, no implementation source. Prefer stable links and precise section, table or page references. Never infer a paper's contents from a citation. For inaccessible sources distinguish verified metadata, abstract and full text, restrict public claims to what you can substantiate and report gaps. Keep a concise source audit with the project record. Do not claim priority without evidence.
2. Revise the paper for the website. Start from the claims table, update it as needed. Retain the comparison at matched related-version counts, controls, denominators, uncertainty, limitations, and the negative results. Restore detail that helps readers understand or reproduce the work where the previous length cut hurt. Keep the contribution about placement with hits fixed, not priority for overlapping windows. Distinguish the results of registered comparisons from later analysis, and risk from a single matched count. Avoid session jargon, committee or project housekeeping, inflated claims and invented author details. Remove conference-era language from the public pages. Keep technical terms consistent. Follow global prose rules.
3. Make the open questions a useful standalone companion for readers. Explain why each material scientific uncertainty matters, the existing evidence and what would resolve it. Preserve any actionable internal notes in the project record, not on the page. No guessed listening outcome. Use the existing frozen labels, explain what remains unresolved by ear without claiming that no questions have been answered. Do not name private recordings, paths or identities. On the site the public recipe, manifest and digests are available, the three UnmixDB evidence files are withheld, private bundle release undecided. No new licence interpretation or changes to release switches.
4. Sources for numbers stay with the text. Run python3 -B docs/publication/paper/check_numbers.py --bundle-check /home/razorjack/Projects/opensource/gunfinger/work/s152/check.txt before and after (baseline 439, 0 missing). Do not weaken the checker. Independently check the mapping of numbers to claims, tables, comparisons and both figures. A pool match alone is insufficient. Report the scope of the check and explain changes in coverage. Record it in check.md.
5. In website/ run npm run check, npm run build and npm run test (use npm ci if needed). Inspect the built paper, questions, findings and their listings at desktop and phone widths in both themes with the existing offline Playwright tools. Verify citations, links and anchors, draft notices, navigation, math, tables, figure rendering, privacy and no conference text left in the rendered pages. Keep captures and logs in work/s160/.
6. Before committing, call orchestrator_capabilities once then delegate_task to one read-only Codex gpt-6.2-sol reviewer at high reasoning effort, shared worktree, max two CPU threads, no agents. Give the brief and full diff incl. new files. Review substantive claims against sources, numbers and experiment files, check the references, public wording, draft marks, rendering and privacy. No corpus, held-out data or third-party code. Fix findings, repeat affected checks. No new experiments expected. If reviewer unavailable, report to master, do not switch models.
7. Record brief, decisions, checklist, checks, review model and handoff as in 159, with status, session-notes index and CLAUDE.md item 18. No new ADR, change to a user's decision or other unrelated edits. git status before committing explicit paths, configured user identity, no AI attribution. Commit locally on your branch, write the full head to work/s160/WORK-DONE, then report changes, source audit and limitations, number counts, rendering, tests, and decisions still open. Master audits and merges.

## Working record

The common rules are in `work/night-2026-12-19/common.md` in the main
checkout. Started at 19:22 CET on a clean branch at `530d4e25`.
First check the sources and the second draft's numbers, then edit the
three articles, build and inspect the site, review and repeat the checks.

1. Keep the primary contrast signed as registered. Show the paired
   counts and the selection on seen plays. Separate the silence lead,
   shifted search and fixed-hit decision, including the replay-only gains.
2. Keep the frozen classes. Distinguish the role on the matching panel,
   the name-based split and the broader definition in the engine study.
   No inference from the status of listening to a label.
3. Preserve the actionable parts of the old questions below. For B2 and
   N2, 0921 covered six settings but omitted two windows at 187. Before
   a test of shared passages, settle the rules including whether to test
   the 380 clause. The validation halves wait for that decision. An
   alternative needs independent alignment checks on new pairs (79
   candidates in brief 151 D1), continuous phase and matched thresholds.
   Use new recordings for the gain. For N1 see 0874 for listening time
   and 0821 Q5-Q6 for mix credits and reference choices. Keep the
   agreed joint split for Mixotic and UnmixDB. For C2 use 0800 with new
   draws and the 0804 sample design. Apply approved listening changes
   together with the cluster and baseline refresh. Release questions
   remain in decisions queue item 21, including private names in linked
   records. No release decision here.
4. The primary papers were available. Cite the journal's author
   manuscript with the DOI for the version of record. Give the Fish
   misalignment as an upper bound and keep its table separate from
   the comparison with a longer database segment.
5. The research listing promises only the public rerun. Keep the
   existing scrolling figure and show a hint when its container is
   narrower than the 580 px plot. At 390 px the visible width is 332 px
   and the final scroll position is 248 px in both themes.
6. The read-only review by Codex `gpt-6.2-sol` at high reasoning effort
   checked the complete patch, sources, built pages and figures. The
   six findings and responses are recorded in the paper's `check.md`.

## Completion

At 19:42 CET the reviewed site and numerical checks passed. The notes
for session 160 record the handoff. The main checkout's `work/s160/`
holds the logs, captures, original publication copies, review patch and
the local commit identifier in `WORK-DONE`.
