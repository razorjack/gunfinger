# Session 158 brief: the gunfinger website

The session's own file, verbatim (from `work/day-2026-12-20/website.md` in the main checkout), then the additions that reached the session while it ran, the state at its start and the decisions it took. How the site is built, checked and published is in `docs/website.md`.

---

# Session 158: the gunfinger website

You build the first complete version of the project's website. The user asked for this thread by name and will read it and talk to you in it; an orchestrating thread wrote this brief and merges your branch.

## What the user wants, and why

Gunfinger identifies the tracks of a user's own collection inside DJ mixes. It has done its job: the user found the tracks they had been looking for, some for 25 years. The work that remains is to give something back and to show what was built. On 2026-12-20 the user decided that the paper is published on this website only, with no conference or journal submission, so there is no anonymity rule and no page limit to respect. The user's two stated aims:

1. Share the findings made along the way; some researchers may find them useful.
2. Show their competence as a product engineer (they designed gunfinger) and as a developer who directs agents: the agents built something new and also produced the research record and the paper.

The user is not sure the site will be published now. They want it built so that everyone can see what exists and where it stands. So: nothing is pushed and nothing is deployed by you.

The user's requirements, in their order (paraphrased; keep every one):

1. Target URL `gunfinger.razorjack.net`. DNS and GitHub Pages are already enabled for the repository.
2. A stack like the user's other project, `/home/razorjack/Projects/opensource/leshy` (read its `website/`, `.github/workflows/website.yml` and `docs/website.md`): Astro, built by a GitHub Action. Dark and light mode, and everything on every page responds to the mode.
3. The design has room for an article, or several.
4. The articles that exist now are on the site, each marked as a draft so clearly that nobody can take it for a finished paper.
5. A section "How it works": an extremely approachable introduction to how gunfinger's algorithm works, with many illustrations, interactive where possible and at least animated otherwise.
6. That interactive explanation is, in practice, the main value of the site. The papers are for academics, and only a handful of people will ever need the tool itself. A really good explanation of a Shazam-like algorithm is something people would link to as the best place to learn how audio fingerprinting can work: build it to that standard. Consider Svelte for the interactive parts (the user uses Svelte everywhere). Every interactive graphic responds to light and dark mode.
7. Somewhere, a personal "why". The facts the user gave: they looked for the IDs of certain techstep and drum and bass tracks for 25 years; they downloaded hundreds of gigabytes of YouTube channels run by drum and bass archivists and used that material as the index; with it they finally identified everything they were looking for.
8. Proper room for the public material that is published along with the article.
9. Gunfinger is a utility, so the site is utilitarian. Typography comfortable enough to read a whole article, and a layout that also serves the section where fingerprinting is animated and demonstrated.

## What done looks like

- A site under `website/` (or where leshy's layout suggests) that builds with one command, passes its checks, and serves correctly from the root of `gunfinger.razorjack.net` (custom domain, so a `CNAME` and base `/`).
- A workflow that builds and deploys to GitHub Pages **on manual dispatch only**, as leshy's does, so that a later push of master does not publish the site by accident. You do not push and do not run it. Say in your final message what the user does to publish.
- Pages for: the start page (what gunfinger is, for whom, and the way to the three things below), "How it works", the research section (an index made for several articles, the paper's draft, the findings page), the public material, the personal why, and what a user of the tool needs (install and use, from the README). You decide the information architecture; these are contents, not a required menu.
- Both colour modes verified on every page and on every state of every interactive element, by screenshots you looked at (leshy uses Playwright for screenshots). Also a narrow phone width, keyboard operation of the interactive parts, and `prefers-reduced-motion`.
- No request to a third party at run time: fonts and scripts are served by the site itself.

## How it works: the bar

The reader is a curious programmer or a music person with no signal-processing background. After the page they should be able to explain to someone else: why sound is turned into a picture of time and frequency; why only the peaks are kept and why they survive noise; how pairs of peaks become hashes that can be looked up; why a match shows as many hashes agreeing on one time offset; what a DJ does that breaks this (speed changes with the pitch on a turntable and without it under key lock, two records at once, plays of 20 seconds); and how gunfinger answers each (the ladder of speed settings, windows of 10 s, the confidence rule), ending at the project's own finding about where the windows fall.

- Explain **gunfinger's algorithm as it is**, read from this repository: the ADRs in `docs/adr/`, `crates/gunfinger-core/`, the README, `docs/brief.md`. Real parameters, not textbook ones. Where an illustration simplifies, say so on the page.
- Prefer real data over drawings of data. `gunfinger-eval figure-data speed|grid` and `docs/publication/figures/` (its README first) already export data for two figures, with a 20 s audio excerpt under CC BY 4.0 (`audio/fig1-excerpt.opus`, "World of Fantasy (Beat Doctor remix)" by Psychadelik Pedestrian; attribution is required wherever it is used). The window-placement finding has its data in `docs/experiments/data/0794-window-rules-figure.json` and the risk curves in `0803-risk-curves.json`. If an illustration needs data that no command exports, you may add an export to `gunfinger-eval figure-data` (the harness only, no default changed, no new crate in the engine crates). Session 156 is changing option handling in `crates/` today; keep such a change to `figure-data`'s own files and rebase on master when the orchestrating thread tells you 156 is merged.
- Whether the browser runs a simplified model in script or the real engine compiled to WebAssembly is yours to weigh; a reader who can drop in or play a sound and watch the real stages is worth a lot, and a broken or slow demo is worth less than a good precomputed one.
- Clean room, which binds this page in particular: never open the source code of any other fingerprinting implementation, and never read `work/panako/`. That includes the scripts of other websites that explain or demonstrate fingerprinting. Published papers are fine (Wang 2003 is the origin of the method; the project's literature notes are `docs/research/2026-12-17-literature-review-notes.md`).
- The second, research engine ("invariant", ADR 0026) is not the product. Mention it only as far as the research pages need.

## The research section and the material

- The paper: `docs/publication/paper/draft.md` (second draft), its figures in `docs/publication/paper/figures/` (`draw.py` draws them; on the site they should follow the colour mode, so drawing them from the data is better than embedding the SVGs as they are), `claims.md` and `open-questions.md` for what is still weak. The findings page written for the website: `docs/publication/findings.md`. Build from these files as the source, so that a later draft reaches the site without copying. Do not rewrite the paper's content; say in your final message what you would change.
- Every number on the site comes from an experiment or from the code. The paper's numbers are checked by `docs/publication/paper/check_numbers.py`; do not introduce numbers of your own.
- The draft mark: on the article's page, in every list that links to it, and in its metadata.
- Public material. The user released the evidence bundle's public part on 2026-12-20 and left the place to you: `work/release/2026-12-20-b-public/` in the main checkout (untracked, 9.4 MB: `manifest.json`, `material.jsonl`, `opportunity.jsonl.gz`, `evidence.jsonl.gz`; read `docs/publication/README.md`, `evidence-schema.md` and `unmixdb-window-test.md`). The figure data and the audio excerpt are released too (decisions queue, items 21 and 22). **One conflict is open.** These three data files are computed from UnmixDB, which is listed as CC BY-NC-ND, and the user holds that such evidence counts as a derivative work; a no-derivatives licence does not allow sharing one. Until the user settles that with the orchestrating thread: design and build the material page fully, with the recipe that lets anyone regenerate the files from UnmixDB (`unmixdb-window-test.md`; the regeneration is bit for bit, experiment 0854), the manifest and the table digests, and keep the three derived files out of the built site behind one clearly named switch. Decide and say where the files would live if they are published (in the site, as a release asset, elsewhere) and what that costs in repository size.
- The private collection is never named: no file name, path, channel or upload from it appears on the site. The paper and the findings page already keep to this; check anything else you take from `docs/experiments/`.

## The why page

Write it from the facts in requirement 7, in the first person, short and plain, and mark it in your final message as a draft for the user to rewrite in their own voice. Invent no biographical detail. The user's two aims above may inform an "about" paragraph; do not print them as a sales pitch.

## Rules

- Read `AGENTS.md` (the wording rule binds the site's prose too) and `CLAUDE.md`; of CLAUDE.md's reading list take what this task needs: `docs/brief.md`, `docs/session-rules.md`, item 18's documents, and `docs/research/2026-12-05-invariant-engine-design.md` section 43 for where the research stands. Do not read everything.
- You work in your worktree on branch `s158-website`, made from master. Commit there with the configured identity. No push, nothing published or posted anywhere, no AI attribution in commits (no `Co-Authored-By`, no mention of a model as author). Check `git status` before each commit, never `git add -A`, never rewrite history. No em dashes anywhere: spaced en dashes in prose, ASCII in code.
- Untracked data is only in the main checkout: `/home/razorjack/Projects/opensource/gunfinger/work/` and `corpus/` (private, never committed, never copied into the site). Your scratch directory is `work/s158/` there.
- The held-out sets stay untouched: nothing of `ed-rush-optical-essential-mix`, of UnmixDB's sets 123, 230 and 275, of the kept Mixotic mixes, or of the kept public mixes ("Break the Mixter" volumes 2 and 3, "Toucan Music presents 2017") is decoded, fingerprinted or searched, for an illustration or otherwise. The NAS (`/mnt/atlas`) is read only, and you should not need it.
- The machine is the user's desktop in daytime: at most 8 CPU threads for builds and runs, under `nice -n 15`. `export PATH="$HOME/.cargo/bin:$PATH"` for Rust. Node 24 is installed. Leave alone every process you did not start (a listening server runs on port 35243 in tmux session `listening`).
- The record: `docs/brief-158.md` (this file verbatim, the state at the start, your decisions as you take them), a "Session 158" section in `docs/session-notes.md` with its index line, an entry in `docs/status.md`, a new item at the end of CLAUDE.md's list for work on the website, and `docs/website.md` on how the site is built, checked and published.
- Review: when the site's first complete version stands and before the final commit, start one reviewing agent with `delegate_task` on the Codex provider, model `gpt-6.2-sol`, `reasoningEffort` `high` (call `orchestrator_capabilities` once first; if the provider reports a usage limit, use Claude Opus 5.5 at effort high and say so). Its brief: read-only, no agents of its own, at most 2 CPU threads, never open `corpus/` or `work/panako/` or another fingerprinting implementation's source; check every statement of "How it works" against the repository's code and ADRs, every number against its source, the draft marks, the workflow (that nothing deploys without a manual dispatch), and that no private name is in the built output (`grep` the `dist/`).
- Work on your own to a complete first version. Where a decision is the user's (wording of the why page, the licence conflict, what to publish), take the conservative option, build so that the other option is a small change, and list the decision in your final message. When done, write `/home/razorjack/Projects/opensource/gunfinger/work/s158/WORK-DONE` with your branch's head commit.

Your final message: how to run the site locally, what each page holds, what is real data and what is illustration, what you left out and why, and the decisions that wait for the user.

---

## Additions during the session

- **The Stakka & Skynet mix may be shown** (2026-12-20, from the orchestrating thread, relaying the user). The site may demonstrate gunfinger on the first development mix as the README does: its title, its tracklist and gunfinger's output on it may appear, and data computed from it may be exported for figures. The orchestrating thread's reading of the limit: names, output and derived numbers, and no audio of the mix or of its tracks. The other development mixes and every other private recording stay unnamed.
- **Session 156 is merged** (master `ec59a9b6`): `--shifted-windows` and the values `two-windows` and `overlapping` left the product, `--window-rule shifted` stays, `--playback gaps` is accepted. The site describes the product as that master has it. The branch was fast-forwarded to it before its first commit.

## State at the start

Branch `s158-website` from master `bba93940`. No `website/` directory. `docs/publication/` held the paper's second draft, the findings, the recipe of the public test and the figure data of session 147 (figures 1 to 3, one audio excerpt). The bundle's public part was released by decision, with the licence question on its three data files open.

## Decisions

- **D1, the stack.** Astro 7 with Svelte 5 for the interactive figures, TypeScript at its strictest setting, Prettier, Playwright for the browser checks, IBM Plex Sans and Mono installed from npm. As the model site: one workflow, started by hand.
- **D2, no copies.** Pages and endpoints read `docs/` when the site is built. Nothing of the paper, the findings, the recipe or the figure data is copied into `website/`.
- **D3, the front end in the browser is a TypeScript copy, not WebAssembly.** The STFT, the peak picker and the pair hashes are about 300 lines and can be read beside the explanation. A unit test compares the copy with the Rust core's output for the excerpt (all 775 peaks, all 1,534 hashes). The search is not copied: the figures of the search draw data that the engine wrote.
- **D4, the samples the browser analyses** are the engine's own 8 kHz decode of the excerpt (`fig1-excerpt-8k.s16le`), not a decode of the lossy file, so that the browser's peaks are the engine's. Stored at half scale because the decode passes full scale.
- **D5, a real mix in the figures** (after the first addition): `gunfinger-eval figure-data mix` exports one mix's detections, the lines of every window and the hits of two windows (experiment 0981). Harness only. The recorded command names the mix as the README does: the export ran through a link of that name, because the file's own name holds an upload's name.
- **D6, figure 1's renders exported again** (experiment 0980). The speed-only renders had been written without the limiter and clipped, which showed on the site as an undamaged render with fewer hits than a damaged one. Every render is now limited; the six damaged renders are unchanged byte for byte.
- **D7, the use page is written by hand** from the README and links to it. The README cannot be rendered as it is: its examples name a second private mix and two folders of the collection, which the site must not name.
- **D8, the why page** states the user's facts in the first person and adds no biographical detail: what "ID" means, and what follows from the story for the tool's design, in words the README already uses. It is a draft for the user to rewrite. The site names no author: no document of the repository does.
- **D9, drafts.** One registry of articles (`website/src/data/articles.ts`); a draft gets a banner, "Draft:" in the title, `noindex` and a `publication-status` entry in its metadata, and a mark after every link to it on any page. The site test fails when a mark is missing.
- **D10, the three files derived from UnmixDB** stay out of the site behind `PUBLISH_UNMIXDB_EVIDENCE` (`website/src/data/material.ts`). Proposed place when the licence question is settled: assets of a GitHub release (9.7 MB, no growth of the repository). The manifest alone is committed, in `docs/publication/release/2026-12-20-b-public/`.
- **D11, colours.** Three colours carry meaning in every figure: the mix or query (orange), the track or reference (blue), hits that agree (green). Each was checked for colour-blind separation in both modes; orange and green on the light background rely on their labels, which every figure has.
- **D12, one helper.** The research and material pages were built by one helper agent from a written brief while the session built "How it works"; the session reviewed its pages and its privacy search.
- **D13, numbers that differ between documents.** The README says the library has 262 tracks; the peak store that the export read has 265 files, and the site says 265 where it shows that export. The README says the bundle's public part is 9.7 MB, the decisions entry 9.4 MB; the four files sum to 9,748,009 bytes and the site says 9.7 MB.
- **D14, after the review** (Codex `gpt-6.2-sol`, high, 11 findings). Figure 4's export uses the search's own analysis and fails unless its counts are the search's (commit `fc38bb18`, experiment 0981); the page compares second-pass numbers with the rule and names the remix as the one detection between the thresholds; the offsets figure draws the hits the search counted. The notes' "Review" has the list.
