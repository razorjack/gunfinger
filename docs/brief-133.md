# Session 133 brief: the night's merges, the full checks, and one page that says where the invariant engine stands

Written on 2026-12-17, so the plan survives context compaction. Work
autonomously and never stop to ask. Where a decision is needed, take the
conservative option, write it down here and continue.

## Read after every compaction

1. `docs/brief.md` (never edit it), `AGENTS.md` and
   `docs/session-rules.md`.
2. The rules shared by tonight's sessions,
   `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-17/common.md`
   (not copied here), and the adviser's report
   `docs/research/2026-12-17-outside-advice.md`.
3. This file and `docs/session-133-checklist.md` (progress).
4. "Running now" at the end of this file.

## The session's file (verbatim)

### Session 133: the night's merges, the full checks, and one page that says where the invariant engine stands

Read `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-17/common.md` first; its rules bind this session.

- NN is 133. Branch `s133-merge`, from master at `e278355`. Experiments: none planned (0750-0759 if you need one). Design-note section 43.
- Time: start about 06:35. `work/s133/READY-TO-MERGE` (the head commit, all checks green) by about 09:45; the orchestrating thread fast-forwards master. The soft deadline of the night is 10:30.

#### State at your start

| Session | Branch | State |
|---|---|---|
| 125 | `s125-ladder-pooling-real` `5b10985` | done |
| 126 | `s126-refined-pooled-nas` `7962f5f` | done |
| 127 | `s127-longer-plays` `5ff61d1` | done |
| 128 | `s128-first-loss` `886d5fd` | done |
| 130 | `s130-seconds-of-real-mix` `135a856` | done |
| 129 | `s129-second-grid-both`, from 128 | running, expected about 08:00 |
| 131 | `s131-pair-everywhere`, from 126 | running, expected about 08:30 |
| 132 | `s132-equal-cost`, from 130 | running, expected about 08:30 |

#### Steps

1. Merge the finished branches in this order: 125, 126, 128, 127, 130. Both 127 and 128 add conditions and options to `nas_panel.rs`, `robust.rs` and `commands.rs`: keep both. Merge commits, never a rewrite. Documents stay in session order (status, notes with their index, roadmap, design note, decisions queue, item 16 of CLAUDE.md), each entry once. After each merge: formatting, clippy and the tests of the crates it touched.
2. A review of the conflict resolutions by one `gpt-6.2-sol` at high effort, as the common file describes (the resolutions and the combined options, not the sessions' results).
3. A build of the merged state, `work/bin/s133-final/`. Then `scripts/check.sh` and both `regress --strict` runs (`listening-2026-12-15-linux`, and `listening-2026-12-15-linux-nas` with `--other-peaks-dir`), each under `flock /home/razorjack/Projects/opensource/gunfinger/work/regress.lock`. Start them early on the five finished branches; repeat after the last merge only for what the later branches' code can touch, and say which. Document-only commits need no second run.
4. Merge 129, 131 and 132 as their `WORK-DONE` files appear. Do not wait past 09:15 for any of them: what is not done by then stays on its branch, named in the notes.
5. The query ledger: extend it for the night (126, 127 and 129 drew new recordings) as session 119 did, with the count.
6. One page, design-note section 43, "Where the invariant engine stands", written from the merged experiments and for a reader who knows none of them: what it is good at and on which evidence (length of play, noise, cost, 30 s excerpts and the rule, the new front end), what it is not, which earlier sentences of the record read too strongly now, and what remains open. Add a dated pointer where an older summary (roadmap item, design-note sections 26 to 34, status of 2026-12-16) still presents the lead on 30 s excerpts as a lead on plays. Every number with its experiment. No claim stronger than its experiment; if two sessions disagree, show both.
7. Reconcile the decisions queue: items 1, 5, 7, 12, 16, 17, 18 and any added tonight, so that each question states tonight's evidence once and has one recommendation. Nothing moves to "Decided".
8. Cleaning, only after 129, 131 and 132 have ended: the registered renders of sessions 126, 127, 129 and 130 and other render caches of the night under `work/s12[5-9]` and `work/s13[0-3]`, when no scorer needs them again; reports, chains, lines, scores, panels and logs stay, and so does everything outside those directories. The stores named as deletable (decisions queue item 17) are left for the user. Name what was deleted and its size.

The reviewer of the final text should look for: numbers that differ from the experiments, a stronger wording than the experiment's, and an entry lost in a merge.

Your final message: what was merged, the checks, the page's conclusions in five sentences, the open decisions, and what is left on branches.

## The state at the start (06:30)

- Branch `s133-merge` from master at `e278355` (the listening of
  2026-12-17 recorded, verdict lines proposed and not written).
- `WORK-DONE` present for 125 (`5b10985`), 126 (`7962f5f`), 127
  (`5ff61d1`), 128 (`886d5fd`) and 130 (`135a856`), each equal to its
  branch head. 129, 131 and 132 are running (tmux `s129-panel`,
  `s131-nasq`); `s132-equal-cost` still points at `135a856`.
- The committed query ledger (`docs/experiments/data/0510-query-ledger.json`)
  lists 4,493 exposed clusters (session 119); the night's ledger in
  `work/night-2026-12-17/ledger/` lists the same 4,493, panels of
  sessions 120-124 included.
- Load average about 17-27 (sessions 129 and 131 running): times are
  indicative.

## The plan

- 06:35-07:30: merge 125, 126, 128, 127, 130 in that order, each with
  fmt, clippy and the tests of the crates it touched.
- 07:30: review of the conflict resolutions (Codex `gpt-6.2-sol`, high).
- 07:45: build `work/bin/s133-final/`; `scripts/check.sh` and both
  `regress --strict` runs under the regress lock, detached in tmux.
- 08:00-09:15: merge 129, 131, 132 as their `WORK-DONE` appear; the page
  (design-note section 43), the decisions queue, the ledger.
- 09:15-09:45: checks again for what the late branches' code can touch,
  the numbers review of the final text, cleaning, READY-TO-MERGE.

## Decisions
- **D1 (06:35).** Conflicts in the documents are resolved by keeping
  both sides, in session order: entries of 127 are placed before those
  of 128 although 128 merged first; the roadmap's single "Next:"
  sentence takes 127's wording (it adds decisions queue item 19).
  Blank lines lost between headings in the unions were restored.
- **D2 (06:40).** `nas_panel.rs`: the import list takes 127's
  `beatmatched_partner_over` and `resampled_over` with 128's
  `BroadcastPart`; the help text of conditions lists 127's
  `pitch-ride-2pct-throughout` and 128's broadcast stages.
- **D3 (06:45).** The target directory was seeded with a reflink copy
  of session 124's (`cp --reflink`), so that dependencies need not be
  compiled again; cargo rebuilds what changed.
- **D4 (07:05).** Review 1 (Codex `gpt-6.2-sol`, high) of the merge
  resolutions: no finding in the code or scripts. Taken: trailing blank
  lines at the ends of `status.md`, `session-notes.md` and this file.
  Not taken: blank lines between the roadmap's session entries and
  before dated notes in the decisions queue (the existing entries are
  written without them, and the merges keep that form); the machine
  load in the notes of sessions 126 and 128 (their own sections, which
  explain their times).
- **D5 (07:30).** The query ledger is extended through
  `work/s133/ledger.py`, which runs `query_ledger.py` with session 135's
  panels left out (the orchestrating thread's instruction: 135 draws
  while this session runs and is merged later).
- **D6 (07:30).** Review 2 (Codex `gpt-6.2-sol`, high) of the merges of
  129, 131 and 132: no misordered or lost entry. Taken: 0682's
  appended note states P2's 102 against the ladder's 105 (not an equal
  count), as does design note 42; `--ladder-lines` and
  `--ladder-second-grid` are refused on one path; `--scan-lead`'s help
  names its refusal of `--ladder-lines`. The eight-branch check
  (`work/bin/s133-eight`) compiled its test binaries before these
  edits, so it tests the merged code as committed in `0d2701b`; the
  final check covers the fixes.
- **D7.** The orchestrating thread's messages (06:57, 07:15): merge 134
  last if its WORK-DONE is there by 09:15; keep `work/s129/` and
  `work/s130/` until 134 ends, and session 131's copied renders; do not
  wait for 135.
- **D8 (07:45).** Review 3 (Codex `gpt-6.2-sol`, high) of the final
  text: no number differed from its experiment and no merged entry was
  lost; sixteen findings on scope and wording. Taken (1-15): the
  UnmixDB exception stated wherever the page, the status, the roadmap
  and items 12 and 19 speak of whole plays; "under 30 s" narrowed to the
  tested standalone pieces of 10-20 s; both matched points of 0741
  given wherever one is; session 127's evidence attributed to R on its
  own panel in the pointers of section 24 and the roadmap; 0614's 5
  and 0 attributed to C; 0712's reversal scoped to its panel; the
  broadcast, cost, stranger and pair paragraphs scoped to their
  experiments; the opening's rule stated with "at least 3 windows";
  items 5 and 7 give the evidence before one recommendation, item 12
  records 131's endorsement as history, item 1 and item 19's noise
  projection scoped. Not taken (16): the page keeps a number per claim
  with its experiment, as the session's file asks.
- **D9 (07:50).** Session 134's branch had merged 129 and 132 itself,
  so git's merge of it gave nested conflicts in every document. Each
  document was taken from this branch and session 134's own changes
  (`349e33c..085aaee`) applied on top; its entries follow 133's.
  `shared.rs`: 125's traced search of shared queries, then 134's second
  grid's record of it. Item 1 of the decisions queue ends with one
  recommendation drawn from sessions 129 and 134; the earlier ones are
  kept as dated history. Section 43 takes 134's result into its short
  plays and open questions.
