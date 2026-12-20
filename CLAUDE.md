# CLAUDE.md

Follow `AGENTS.md`.

At session start, and after any context compaction, read these before doing
anything else:

1. `docs/brief.md` (the brief; never edit it)
2. `docs/session-rules.md` (the standing rules), `docs/decisions-queue.md`
   (decisions waiting for the user) and the roadmap's "The active queue";
   then the current session's brief and checklist (the newest
   `docs/brief-NN.md` and `docs/session-NN-checklist.md`; each session
   names them here, with what else it needs read). The older briefs are
   history, not live rules: the standing rules are collected in
   `docs/session-rules.md` (2026-11-05). Read an older brief only when a
   document points to it for a procedure, for example `docs/brief-64.md`
   for a prune. The current session is 104: `docs/brief-104.md` and
   `docs/session-104-checklist.md`, with item 16 below.
3. `docs/session-notes.md`: its index and the newest session's section
   (the handoff: baselines, store revision, builds, open questions);
   older sessions are in `docs/history/`, named in the index
4. `docs/status.md`: the newest entries (the running log; older entries
   are in `docs/history/`, named in its index). The roadmap's item
   lines hold each item's state and next step; its history is in
   `docs/roadmap-history.md`, under the same item names
5. the newest file in `docs/experiments/`; the third development set's
   manifest, `corpus/sets/nocny-trans-vertical-2002-08-23/tracklist.toml`
   (never edit it)
6. for work on the NAS collection: `docs/brief-nas.md`,
   `docs/nas-checklist.md` and `docs/nas-plan.md` (the code is merged;
   sessions read the NAS and never write it, and do not rebuild the NAS
   clusters session 33 built on the Linux machine, apart from prunes the
   user approves by name: `docs/session-rules.md`)
7. for the listening tool (`gunfinger-eval audition`):
   `docs/adr/0016-listening-tool.md`, `docs/audition-questions.md` and
   every file in `crates/gunfinger-eval/src/audition/web/`
8. for matching or search-speed work: the proposals in
   `docs/research/2026-10-14-matching-proposals.md` (session 19
   measured proposals 1 and 2, session 20 proposals 3 and 5; session 21
   tested proposal 5's candidates in rendered mixes; session 22 ran part
   1 of proposal 2's retrieval study); on a machine with low memory
   bandwidth (the Linux machine), `docs/research/2026-10-21-low-bandwidth-search.md`
   and experiments 0167-0174
9. for shared-material work: the panels in `docs/panels/` and the
   newest experiments on them (sessions 20, 21, 23, 24 and 25); for the
   version verifier, `docs/research/2026-10-16-version-verification.md`
   and its version 2 (session 26, `docs/brief-26.md`)
10. for the confidence rule's window condition and per-second scoring:
   the roadmap's "A minimum span instead of 3 windows", session 27's
   experiments (0136-0142) and session 29's fair test (0146-0148; the
   variant worktree `s29-span`, never merged); session 142's
   (`docs/brief-142.md`, `docs/session-142-checklist.md`, experiments
   0830 and up: 0148's offsets rebuilt as `shared --silence-offsets`,
   with `identify --shifted-windows`, and 0285's grid under library
   changes; `scripts/analysis/shifted_safety.py`); for the cost of
   `identify --shifted-windows`, session 139's (`docs/brief-139.md`,
   `docs/session-139-checklist.md`, experiments 0810-0812: one first
   pass for both grids); session 137's window
   rules replayed on fixed evidence (`docs/brief-137.md`,
   `docs/session-137-checklist.md`, experiments 0790 and up;
   `--ladder-evidence`, `scripts/analysis/window_rules.py`); session
   148's (`docs/brief-148.md`, `docs/session-148-checklist.md`,
   experiments 0900-0909: rules of one search for short plays,
   `identify --window-rule`, ADR 0028 proposed;
   `scripts/analysis/window_vote.py`); for key lock searched only
   where the turntable ladder finds nothing confident, session 144's (`docs/brief-144.md`,
   `docs/session-144-checklist.md`, experiments 0860-0864:
   `identify --playback gaps`, ADR 0029 proposed, the harness's
   `--gap-join`; `scripts/analysis/gap_key_lock.py`), with experiments
   0292-0293; session 151's
   (`docs/brief-151.md`, `docs/session-151-checklist.md`, experiments
   0920 and up: the one-search rules on 3,000 new absent recordings,
   registered; `scripts/analysis/fresh_strangers.py`); session 153's
   (`docs/brief-153.md`, `docs/session-153-checklist.md`, experiments
   0940 and up: wrong versions by window placement on passages drawn at
   random from new recordings with an indexed relative by name, both
   arms, registered; `scripts/analysis/relatives_by_placement.py`); session
   155's (`docs/brief-155.md`, `docs/session-155-checklist.md`, experiments
   0960-0962: two windows at a higher threshold, replayed from the
   night's saved evidence, exploratory; `scripts/analysis/two_window_threshold.py`);
   session 156's (`docs/brief-156.md`, `docs/session-156-checklist.md`,
   experiments 0970-0971: the decision of 2026-12-20 carried out,
   `--shifted-windows` and the product's other window rules removed and
   held in `bba93940`, the harness's window options kept)
11. for recall beyond the corpus recordings: the roadmap's "Recall
   beyond the corpus recordings", experiments 0027, 0068 and 0074, and
   session 28's (0143-0145; 0150 is session 24b's)
12. for evidence beyond exact pair hashes: the roadmap's bullet of that
   name, the peak verifier's experiments (0054-0058) and session 30's
   tolerant pair count (0149 and up; `verifier.rs`)
13. for work on Linux or another platform: `docs/adr/0020-macos-and-linux.md`,
   AGENTS.md's "Platforms" and the notes of sessions 32 and 33
   (`docs/history/session-notes-01-39.md`; session 33: the NAS-scale
   harness on the Linux machine, experiments 0155-0158)
14. for marking time without a confident match in tracklists, and
   estimating how many tracks a gap holds: the roadmap's "Time without a
   confident match", `docs/research/2026-10-20-unidentified-gaps.md`,
   the pre-registration `docs/research/2026-10-21-gap-measures.md`,
   experiment 0154, session 34's (0159-0162) and session 35's (0163-0166)
15. for plays whose speed changes within them (pitch rides): the
   roadmap's "Speed that wanders within a play", experiments 0022, 0024,
   0030, 0032 and 0166, session 37's (0175-0178) and session 38's (0179
   and up)
16. for work on the invariant engine (the second engine, from session
   89): ADR 0026 and `docs/session-rules.md`, "The invariant engine";
   the design note `docs/research/2026-12-05-invariant-engine-design.md`
   (what the papers specify, what they leave open, version 0's choices,
   the candidate variants); the two papers in `work/papers/` (Six &
   Leman 2014, Six 2021); session 89's experiments (0299-0303), session 91's (0304-0309,
   0320, 0321), session 93's (0340-0345), session 94's (0360-0365),
   session 95's (0380-0383), session 96's (0390-0393), session
   98's (0410-0413), session 100's (0430 and up: the reach beyond
   8% of speed), session 101's (0440 and up; `docs/brief-101.md`,
   `docs/session-101-checklist.md`), session 102's
   (`docs/brief-102.md`, `docs/session-102-checklist.md`, experiments
   0450 and up: one statement of the acceptance rule), session 103's
   (0460 and up: the band field's lookup; `docs/brief-103.md`),
   session 104's (0470 and up: refined event points with the rule fixed
   before the run, and their store of the NAS collection;
   `docs/brief-104.md`) and session 105's (`docs/brief-105.md`,
   `docs/session-105-checklist.md`, experiments 0480 and up: a rule
   stated window by window; `--chain-windows`), session 106's (0490
   and up: the NAS-scale bars N1-N4 of refined event points, on their
   store of the NAS collection; `docs/brief-106.md`,
   `docs/session-106-checklist.md`), session 107's (0500
   and up: the ladder's pair hashes counted at the invariant engine's
   alignments, and a joint rule; `docs/brief-107.md`,
   `docs/session-107-checklist.md`), session 108's
   (`docs/brief-108.md`, `docs/session-108-checklist.md`, experiments
   0485 and up: the union "A58 or T3" on fresh seeds), session 109's
   (`docs/brief-109.md`, `docs/session-109-checklist.md`, experiments
   0510 and up: a NAS-scale panel of recordings never used as queries,
   damaged, absent and with relatives; the query ledger);
   session 110's (`docs/brief-110.md`, `docs/session-110-checklist.md`,
   experiments 0520 and up: the two engines' agreement on file and
   timing, tested to disprove it; `--positions`), session 111's
   (`docs/brief-111.md`, `docs/session-111-checklist.md`, experiments
   0530 and up: the search made cheaper with every line, chain and
   detection unchanged; opt-in probes by stage), session 112's
   (`docs/brief-112.md`, `docs/session-112-checklist.md`, experiments
   0540 and up: the union as `--invariant-rule a58-or-t3-44`, what
   reports record of their configuration, the scoring scripts moved
   into `scripts/analysis/`), session 113's
   (`docs/brief-113.md`, `docs/session-113-checklist.md`, experiments
   0550 and up: a second search limited to the ladder's unsure
   stretches; `--stretches`, `--search-work`), session 114's
   (`docs/brief-114.md`, `docs/session-114-checklist.md`, experiments
   0560 and up: where each engine wins on new recordings, against a
   ladder of the same range, with the costs), session 115's
   (`docs/brief-115.md`, `docs/session-115-checklist.md`, experiments
   0570 and up: refined event points registered again on new
   recordings, under the union), session 116's
   (`docs/brief-116.md`, `docs/session-116-checklist.md`, experiments
   0580 and up: evidence across a break in a play, and the phase of the
   windows; `--break-lines`, `--second-grid`), session 117's
   (`docs/brief-117.md`, `docs/session-117-checklist.md`, experiments
   0590 and up: which triplets the reference keeps under equalisers and
   filters; `event-survival --before-quota`; the variants `upper-zone` and
   `upper-reserve-N` failed and were removed, commit `42ee611`),
   session 118's
   (`docs/brief-118.md`, `docs/session-118-checklist.md`, experiments
   0600 and up: the invariant engine run first and the ladder searching
   only the rungs it names; `--rung-schedule`), session 119's
   (`docs/brief-119.md`, `docs/session-119-checklist.md`, experiments
   0610 and up: the changes that passed composed and measured beside
   the ladder; `--pool-breaks`, `--invariant-rule a40-or-t3-36`,
   `scripts/analysis/composed.py`), session 120's
   (`docs/brief-120.md`, `docs/session-120-checklist.md`, experiments
   0620 and up: the second record under a blend; the second pass's
   code left the tree and is in `3cb5bbe`),
   session 121's (`docs/brief-121.md`, `docs/session-121-checklist.md`,
   experiments 0630-0636: why upper event points are lost, front ends
   that sample the upper octaves otherwise; `event-survival
   --lost-points`, `invariant-nas --collection-files`; the front ends
   `pooled-N` and `smoothed-B` (`--invariant-front-end`) failed their
   registration and left session 121's tree, commit `9cc08eb`; session
   123's merge keeps them opt-in for the NAS store of refined pooled
   places), session 122's
   (`docs/brief-122.md`, `docs/session-122-checklist.md`, experiments
   0640 and up: the acceptance rule derived again after the listening
   of 2026-12-15; `scripts/analysis/rule_after_listening.py`), session 123's
   (`docs/brief-123.md`, `docs/session-123-checklist.md`, experiments
   0650 and up: refined places with pooled steps, and one store for both
   readings; `--invariant-refined-records`),
   session 124's (`docs/brief-124.md`, `docs/session-124-checklist.md`,
   experiments 0660 and up: the same pooling across a break for the
   ladder, breaks placed at random; `--ladder-lines`,
   `scripts/analysis/matched_pooling.py`), session 125's
   (`docs/brief-125.md`, `docs/session-125-checklist.md`, experiments
   0670 and up: the ladder's pooling on the real material we may
   search, and the loss of a cut play by its length;
   `--ladder-lines` for `scan` and `shared`,
   `scripts/analysis/cut_plays.py`), session 126's
   (`docs/brief-126.md`, `docs/session-126-checklist.md`, experiments
   0680 and up: refined pooled event points against the research base
   at the NAS collection's size, each under a rule derived at R's count
   of related versions; `scripts/analysis/pooled_refined.py`),
   session 127's (`docs/brief-127.md`, `docs/session-127-checklist.md`,
   experiments 0690 and up: the same plays at 30, 60 and 90 s for both
   engines; `lengths_seconds`, `--lengths`, `pitch-ride-2pct-throughout`,
   `scripts/analysis/longer_plays.py`),
   session 128's (`docs/brief-128.md`, `docs/session-128-checklist.md`,
   experiments 0700 and up: where short plays, broadcast sound and
   blends are first lost, and R on UnmixDB's open half;
   `scripts/analysis/first_loss.py`, `short_plays.py`, `unmixdb_r.py`,
   `grid --engine invariant`, the broadcast stages), session 129's
   (`docs/brief-129.md`, `docs/session-129-checklist.md`, experiments
   0710 and up: a second grid of windows for both engines on new
   recordings; `--ladder-second-grid`, `amid<n>s-cut` and `amid<n>s-fade`), session 130's
   (`docs/brief-130.md`, `docs/session-130-checklist.md`, experiments
   0720 and up: how many seconds of a real mix each engine needs;
   `invariant-nas pieces`, `scripts/analysis/mix_pieces.py`),
   session 131's (`docs/brief-131.md`, `docs/session-131-checklist.md`,
   experiments 0730 and up: the pair, frozen, on every test of the
   night beside R and the ladder; `scripts/analysis/pair_everywhere.py`),
   session 132's (`docs/brief-132.md`, `docs/session-132-checklist.md`,
   experiments 0740 and up: the two engines at an equal count of related
   versions named; `scripts/analysis/equal_cost.py`),
   session 133's (`docs/brief-133.md`, `docs/session-133-checklist.md`:
   the night's merges; design note 43, where the invariant engine
   stands, the page to read first), session 134's
   (`docs/brief-134.md`, `docs/session-134-checklist.md`, experiments
   0760 and up: the second grid's cost in related versions named, and a
   lower threshold at the same cost; `scripts/analysis/grid_cost.py`,
   `shared --only-index`), session 135's
   (`docs/brief-135.md`, `docs/session-135-checklist.md`, experiments
   0770 and up: the strongest unrelated file on 3,000 new absent
   recordings for both engines and their second grids;
   `scripts/analysis/stranger_tail.py`), session 136's (`docs/brief-136.md`,
   `docs/session-136-checklist.md`, experiments 0780 and up: the second
   grid in the product's code, `identify --shifted-windows`, ADR 0027
   proposed; `--ladder-grid-shifted`, `scripts/analysis/shifted_grid.py`;
   the branch stays unmerged until the user decides), session 138's
   (`docs/brief-138.md`, `docs/session-138-checklist.md`, experiments
   0800 and up: curves of plays found against wrong names for both
   engines, each rule chosen on development recordings and read on
   others; `scripts/analysis/risk_curves.py`);
   experiments 0001, 0014 and 0150. Never open the source code of a
   fingerprinting implementation, and never read `work/panako/`
17. for work on UnmixDB (the public dataset of generated DJ mixes,
   from session 97): `docs/brief-97.md` (its split: sets 044, 222 and
   281 open, sets 123, 230 and 275 kept unsearched for one registered
   confirmation, which is the user's decision), the notes "Session 97",
   experiments 0400 and up, and `work/s97/lists/README.txt`. Never
   extract, decode, fingerprint or search a file of the kept sets.
   For Panako on UnmixDB (session 99): `docs/brief-99.md`, the notes
   "Session 99" and experiments 0420-0429
18. for a publication or the website's research pages: the notes
   `docs/research/2026-12-17-literature-review-notes.md` first, then the
   review they summarise (`2026-12-17-literature-review.md`, with
   `2026-12-17-literature-sources.csv`), and the decisions of 2026-12-19
   in `docs/decisions-queue.md` ("Decided"); for claim 2 (short plays
   and the window grid), session 137's experiments 0790 and up and the
   figure's data `docs/experiments/data/0794-window-rules-figure.json`.
   Of the JKU Mixotic set,
   mixes 044, 222 and 281 are development material; never decode,
   fingerprint or search mixes 123, 230, 275, 278, 282, 285 and 286 or
   reference tracks played only in them. Of the public mixes of
   `docs/research/2026-12-19-public-mixes-review-notes.md`, "Break the
   Mixter" volume 1 and "Toucan Music presents 2010" are development
   material; never decode, fingerprint, index or search volumes 2 and 3
   or "Toucan Music presents 2017" or their source tracks. For claim 4 (engines compared
   at equal risk): session 138's risk curves (`docs/brief-138.md`,
   experiments 0800 and up, `docs/experiments/data/0803-risk-curves.json`). Session 140
   downloaded the five (`docs/brief-140.md`, `docs/session-140-checklist.md`,
   experiments 0820-0822; the manifest
   `docs/experiments/data/0820-public-mixes-manifest.tsv`; the files in
   `work/datasets/public-mixes/`, its README first).
   For the evidence bundle and the offline check of published tables:
   `docs/publication/` (README, `evidence-schema.md`), session 143's
   `docs/brief-143.md` and experiments 0840 and up
   (`scripts/analysis/evidence_bundle.py`).
   Session 147 exported the website's figure data
   (`docs/brief-147.md`, `docs/session-147-checklist.md`, experiments
   0880-0883; `docs/publication/figures/`, its README first;
   `figure-data speed|grid`, `scripts/analysis/figure_grid.py`,
   `figure_risk.py`, `figure_preview.py`). Session 141 read
   the window effect on plays generated from UnmixDB's open half, which
   anyone can regenerate (`docs/brief-141.md`,
   `docs/session-141-checklist.md`, experiments 0850 and up;
   `scripts/analysis/unmixdb_window_plays.py`, `unmixdb_window_score.py`
   and `unmixdb_transfer.py`; the recipe
   `docs/publication/unmixdb-window-test.md`). Session 145 searched
   the two development mixes with both engines, at a public index and with
   the collection around it (`docs/brief-145.md`,
   `docs/session-145-checklist.md`, experiments 0870-0874, the proposed
   times `docs/experiments/data/0870-*-proposed-times.tsv`,
   `scripts/analysis/public_mixes.py`; scratch data in `work/s145/`). Session 146 measured what each part of the
   ladder buys by taking it away, on new recordings at an equal count of
   related versions (`docs/brief-146.md`,
   `docs/session-146-checklist.md`, experiments 0890-0893;
   `--ladder original`, `--first-pass-only`,
   `scripts/analysis/ladder_ablation.py`; data in `work/s146/`).
   Session 150 wrote the paper's first draft, every number traced to
   its experiment (`docs/brief-150.md`, `docs/session-150-checklist.md`;
   `docs/publication/paper/`: `claims.md` first, then `draft.md`,
   `open-questions.md`, `check.md` and `check_numbers.py`).
   Session 152 put the night's registered results (0794, 0793, 0906,
   0851) into the evidence bundle and its offline check, with the
   public half as a kit (`docs/brief-152.md`,
   `docs/session-152-checklist.md`, experiments 0930-0934;
   `evidence_bundle.py export-public`, `public`, `check --public`,
   `disclosure`; the README's "The public half as a kit").
   Session 154 wrote the paper's second draft, cut to length, with its
   figures drawn and the findings for the website (`docs/brief-154.md`,
   `docs/session-154-checklist.md`; `docs/publication/paper/draft.md`,
   `figures/draw.py`, `docs/publication/findings.md`)
   Session 160 revised the paper, findings and open questions for the
   website (`docs/brief-160.md`, `docs/session-160-checklist.md`).
   Read the third-draft qualifications in `claims.md` and the source
   and number audits in `check.md`, section 6.
19. for work on the website (from session 158): `docs/website.md` first
   (how the site is built, checked and published, and the rules it
   keeps), then `docs/brief-158.md` (the brief and the decisions D1-D13)
   and `docs/brief-159.md` (the approved design and changes), and the
   notes "Session 158" and "Session 159"; `website/` (Astro with Svelte figures;
   `src/data/articles.ts` for the articles and their draft marks,
   `src/data/material.ts` for the switch that keeps three data files out
   of the site, `tests/states.ts` for the figures' states); the figure
   data in `docs/publication/figures/` (its README; experiments 0980 and
   0981; `figure-data mix`, `scripts/analysis/figure_excerpt_pcm.py`).
   The site is published only by starting
   `.github/workflows/website.yml` by hand, which is the user's step.
   Of the private recordings the site names one, the Stakka & Skynet
   Knowledge Magazine mix, by its title, tracklist and output; no audio
   of it, and no other private recording by any name
