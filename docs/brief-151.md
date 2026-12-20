# Session 151 brief: the one-search window rules on new absent recordings, registered

Written on 2026-12-20 at 06:10, so the plan survives context compaction.
Work unattended and never stop to ask. Where a decision is needed, take
the conservative option, write it down here and continue.

## Read after every compaction

1. `docs/brief.md` (never edit it), `AGENTS.md` and `docs/session-rules.md`.
2. The rules shared by tonight's sessions,
   `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-19/common.md`
   (not copied here).
3. This file and `docs/session-151-checklist.md` (progress).
4. Experiments 0920 and up; `scripts/analysis/fresh_strangers.py`'s header.
5. "Running now" at the end of this file.

## The session's file (verbatim)

### Session 151 (product and publication): the one-search window rules on new recordings, registered

Read `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-19/common.md` first; its rules bind this session. Then ADR 0028 (proposed) and ADR 0027's "What is missing", decisions queue item 1, experiments 0790-0795 (session 137), 0900-0909 (session 148), 0770-0773 (session 135's 3,000 absent recordings), 0146-0148 and 0830-0834 (shared passages by offset), and `docs/publication/paper/open-questions.md`, items 1 and 8, with the rows B2, B3 and N2 of `claims.md`.

- NN is 151. Branch `s151-window-rules-fresh`, made from `night-2026-12-19` (every session of the night except 144). Experiments 0920-0929. Add your documents to CLAUDE.md's item 10 as one clause at the end of its list.
- Yours: scripts in `scripts/analysis/` with tests; reuse `window_rules.py`, `window_vote.py`, `shifted_safety.py` and the harness's `--ladder-evidence` and `--window-rule` as they are. No change to the core or product crates (session 144 is finishing there); a harness change only if a panel cannot be made otherwise, kept small.
- CPU: 14 threads, 18 after session 144 ends (the orchestrating thread will say); NAS slots: two. Time: registered within 50 minutes of your start; **WORK-DONE by 08:50**. Size every run from a timed pilot so that it ends by 08:15; a smaller registered panel that finishes is the goal.

#### Why

Tonight's main results on rules that find short plays in one search are these. The second grid's decision applied to one search's hits (`--window-rule shifted`, 240 hits in 3 windows of either grid) finds what a second search finds (2,897 against 2,894 of 4,000 fresh short plays) at no added search time, adds fewer wrong versions on shared passages than the second search (175 against 179 result-file pairs; today's rule 169), and names nothing new on 3,000 absent recordings. Rules of two windows or of overlapping windows find a quarter more short plays and fail elsewhere: overlapping windows at 200 hits name unrelated files on absent recordings, and two windows at 240 or overlapping windows at 242 name related versions on shared passages by placement.

Two of the three legs stand on material that was seen before the rule was chosen:

1. **The absent recordings.** The 3,000 of session 135 were scored before; the threshold 242 was chosen from them; the fresh absent arm of 0794 is 200 recordings. No rule's count of unrelated files named has been registered on a large new absent panel.
2. **The shared passages.** 0905 used the development halves of the two shared panels (seen since session 27), at 262 tracks, at ten whole-second offsets. The validation halves stay unsearched (the user has not released them, and this session does not ask).

Before `--window-rule shifted` can be proposed as a default, and before the paper may state its second point as more than exploratory, both need a registered reading on recordings nobody has searched.

#### Steps

1. **Design, pilot, registration** (one commit before any registered query is searched):
   - **Absent arm:** as many absent recordings new to the ledger as the time allows (aim for 2,000 or more; session 135 searched 3,000 in about the time you have with fewer threads), conditions as 0770 used, searched at NAS scale with `--ladder-evidence` so that every rule is read from one evidence. Registered counts: per rule (today's, the second grid, `shifted` at 240, two windows at 240, overlapping at 200 and at 242) the recordings on which a file of group (c), (d1) or (d2) is named, and the strongest such file with its margin. Registered readings: `shifted` names no such file beyond today's rule (bar: at most the second grid's count); overlapping at 200 names more than the second grid (the claim of 0794 and 0903, now on new recordings). State the interval a zero carries at your panel's size.
   - **Shared material without the validation halves:** build a new panel of related pairs from the collection's families that the ledger shows unused: two recordings of one family, both indexed, where the engine's own alignment shows a common passage (say how you find and bound it without listening, and that such a passage is an inference, not a verdict). Play each passage of 10, 15 and 20 s from recording A at a continuous start against the grid, with A indexed and with A left out, between absent surroundings. A wrong version is B named confidently where A is indexed and not named, or (A left out) B named: say which of the two the shared panels' "wrong" corresponds to (0146-0148) and keep them apart. Registered reading: `shifted` adds no more wrong versions over today's rule than the second grid does; two windows at 240 and overlapping at 242 add more than the second grid (0905's finding). If the pilot shows such a panel cannot be built soundly in the time, say so in the registration, drop it, and put the whole time into the absent arm; do not run a weak version of it.
   - Extend the ledger with every recording used.
2. **Run and score once**, by the registered script. Show that the product's code path (`--window-rule`) gives the replay's decisions on a sample, as 0906 did.
3. **Read the outcome against the bars** and write, for decisions queue item 1 and ADR 0028's "What is missing", what now stands on registered new material and what still does not (the validation halves, real mixes with short plays, NAS-scale shared passages if you ran at 262 tracks). Update `docs/publication/paper/claims.md` rows B2, B3 and N2 with the new support and its kind; do not edit `draft.md` beyond the numbers and the sentence on what is exploratory (a later session rewrites the text).

The reviewer should look for: recordings the ledger shows were used, a shared passage whose "truth" is the engine's own answer used to score the engine, thresholds touched after the run, and a zero reported without its interval.

Your final message: the panel as registered and as run, the table per rule (unrelated files named, wrong versions on shared passages, short plays found if you ran a present arm), each registered reading with its outcome, and what it changes for item 1 and for the paper's second point.

## State at the start (05:58)

- Branch `s151-window-rules-fresh` from `night-2026-12-19` at `dcc95fff`.
  Session 144 ended at 06:05 and was merged into the night branch
  (`18ab7cb3`); this branch does not need its code (no core or product
  change here). CPU: 14 threads, 18 from 06:05 (the orchestrating
  thread's message); NAS slots: two.
- The NAS share is mounted over the cable (local address
  192.168.88.250 at 06:02).
- Build `work/bin/s151-a/` from this branch's head (`dcc95fff`), used
  for every search.

## Plan with times

- 06:00-06:30: ledger, draw, pilot (seen), scorer and tests, registration
  0920; review by Codex `gpt-6.2-sol` (high); commit; `REGISTERED` marker.
- 06:35-07:45: the panel's six chunks in two queues of 9 jobs, one NAS
  slot each (pilot: about 1 query per second at 14 jobs).
- 07:45-08:00: the score (once), the product check (about 250 queries).
- 08:00-08:45: experiments 0921 and up, ADR 0028, ADR 0027, decisions
  queue item 1, claims B2, B3 and N2, draft numbers, notes, status,
  roadmap; numbers review; WORK-DONE by 08:50.

## Decisions

- **D1. The shared-material arm is dropped (06:10; corrected after review
  1).** A new panel of related pairs needs, before any query: the
  families the ledger leaves unused with both recordings indexed, a common
  passage for each pair, a cut of 10, 15 and 20 s at a continuous start,
  renders between absent surroundings, and an index with A left out for
  each pair. Session 86's library-wide pairs do save the engine's
  alignment bounds, and review 1 found by a screen of those files alone 79
  candidate pairs with 20 s or more of aligned span and both clusters new
  to the ledger; but those spans are the engine's own answer, so the
  passage would be bounded by the system the panel tests, and no script
  cuts passages from them, renders them at a continuous start or scores
  "B named where A is indexed and not named" against both indexes. That
  design, a timed feasibility pilot (not run) and its review do not fit in
  the 50 minutes before registration, and a weak version is not to be run
  (the session's file). The whole time goes to the absent arm. The 79
  candidate pairs are a starting point for the session that builds this
  panel.
- **D2. The absent arm is session 135's design at its full size (06:10).**
  `fresh_strangers.py draw --seed 2511 --recordings 3000` on the ledger
  `work/s151/ledger/ledger.json`, rebuilt at 06:00 by `query_ledger.py
  ledger` from every panel up to session 148 (9,388 clusters; it adds
  sessions 137, 146 and 148's panels to 0510's copy). 3,000 clusters, none
  in the ledger (checked), each left out with its cluster (3,531 files);
  one intact 30 s excerpt each at native speed, and a third of each block
  of 250 as the equal-level blend (996), 3,996 queries in six chunks. Seed
  2511 is new; the product check's seed is 2512.
- **D3. One run, every rule from its evidence (06:10).** Each query is
  searched once by the ladder's default matcher with `--ladder-evidence`,
  which runs the first grid's search and the second grid's search and
  saves both. Today's rule and the second grid (L+S) are read from those
  searches' own counts; L2r, W2 and V3 are replayed from the first
  search's hits by `window_rules.file_strengths` (0794's replay: 0 of
  20,910 candidates differ from their search), and raised to what the
  first grid's own counts settle (`settle`, after review 1: a clamped
  candidate has no hits to replay).
- **D4. Stopping (06:10).** Chunks run in two queues (odd, even). The
  scored panel is c1..cK, K the largest chunk such that every chunk up to
  it has both files searched by 08:15. Fixed before any search; after
  review 1, `fresh_strangers.py cutoff` derives K once from the run log's
  `end` lines and writes `work/s151/K`, which the score and the product
  check both read.
- **D6. Review 1 (Codex `gpt-6.2-sol`, high, about 06:08-06:11, before the
  registration commit at 06:12), all findings
  taken:** the product check's report path (`variant-shifted-240/`);
  clamped candidates settled from the first grid's counts and every
  unsettled one listed; K derived from the log, not given by hand, and the
  scores refuse to run twice; the run scripts committed
  (`docs/experiments/data/0920-run-scripts/`); D1's reason corrected;
  bounds for every group's share and the recordings each rule alone adds
  in S and O; the wording of what is replayed and what the product check
  compares (first-grid file, hits and windows). It verified the 12 panel
  digests and found none of the 3,000 clusters or their blend partners in
  the rebuilt ledger or 0510's copy.
- **D5. The (d) split, strongest file and margins are mechanical.** The
  strongest file beyond today's rule is the file of the group, on any
  query, nearest to the rule's threshold among files today's rule does not
  name on that query; no name reading removes plausible copies (0908's
  margins removed two by name, so its +20 for L2r on session 135's
  panel is +2 here: Eternal Bass - Way Of The Future at 238).

- **D7. After the run (06:50-07:10).** Both queues ended at 06:49 with
  every search at exit 0; K = 6. Scored once at 06:50, product check
  06:50-06:52 (holds). The pooled reading of both absent panels (0922)
  is secondary and labelled as mixing seen and registered material.
  The time saved (the panel finished 85 minutes before the cutoff) was
  not spent on an unregistered arm. Numbers review (review 2) by
  Codex `gpt-6.2-sol` (high) before the final commit, all findings taken:
  S and O stated as observed counts on this panel (bounds limit each
  rate, not the difference); the -9 margin named as that of the strongest
  (d2) file today's rule does not name; open question 1 limited to the
  six settings scored; files, recordings and queries kept apart (217
  queries, 156 control and 61 blend); bounds beside every zero; the
  blends' beatmatching (74 fallbacks) and the listening names corrected;
  9.3 s weighted by queries; the load's source.

## Running now

Nothing: the searches and the product check ended at 06:52; renders deleted.
