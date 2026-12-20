# Brief 141: the window effect on data anyone can regenerate (UnmixDB's open half)

The rules shared by the sessions of 2026-12-19 are in
`work/night-2026-12-19/common.md` (main checkout, untracked); they bind
this session and are not copied here. The session's own file follows
verbatim, then the state at the start, the plan and the decisions.

## The session's file (verbatim)

# Session 141 (publication): the window effect on data anyone can regenerate (UnmixDB's open half)

Read `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-19/common.md` first; its rules bind this session. Then CLAUDE.md's items 17 and 18, `docs/brief-97.md` (UnmixDB's split), `work/s97/lists/README.txt`, experiments 0400-0403, 0703-0705 and 0710-0713, and `work/advice/astra-2026-12-19.md` (the paragraph "Use UnmixDB 044, 222 and 281" and the one after it).

- NN is 141. Branch `s141-public-window-test`, made from `night-2026-12-19`. Experiments 0850-0859. Add your documents to CLAUDE.md's item 18 as one sentence at its end.
- Yours: a generator and a scorer in `scripts/analysis/` with tests. The harness's evidence saving (`--ladder-evidence`) and the replay of window rules (`scripts/analysis/window_rules.py`) are session 137's, in the worktree and branch `s137-window-rules`; its registration commit is in `work/s137/REGISTERED`. Merge that commit (or the branch's head if it has finished: `work/s137/WORK-DONE`) into your branch at the start and use its build and its rules unchanged. Do not edit its files; if you need a change there, write it in your notes as a request.
- CPU: 6 threads until 02:00, then 10. The index is small (UnmixDB's open half), so no NAS slot is needed for the public index. Step 5's private surroundings, if you run it, need one slot. Time: registered within 75 minutes of your start; WORK-DONE within 3.5 hours and by 08:15 at the latest.
- **The kept sets 123, 230 and 275 are never extracted, decoded, fingerprinted or searched.** Only sets 044, 222 and 281.

## Why

The publication's main finding is that the ladder loses short plays to where its 10 s windows fall, not to weak evidence, and that a second set of windows shifted by 5 s recovers most of them (0704, 0712: 636 to 777 of 900 plays of 15 to 25 s). Every number behind it comes from the private collection. A reader cannot rerun any of it. UnmixDB's tracks are openly licensed and anyone can download them, so the same test built from UnmixDB's excerpts is one a reader can regenerate from a recipe and check to the last count.

UnmixDB's own mixes do not test the mechanism: their plays span about 40 s with fades (0402 attributed nine in-range ladder misses to enough hits in two windows). So the plays are generated, as 0703-0712 generated them, from UnmixDB's source excerpts.

## Steps

1. **Design and registration** (before any generated play is searched). From the open half's 141 excerpts: the 117 that UnmixDB's mixes play are targets; the 24 that no mix plays are surroundings and are never indexed. For each target draw one start position and one continuous phase (the offset of the play against the 10 s grid, uniform over 0 to 10 s); embed plays of 15, 20 and 25 s at -3% speed (turntable) between surroundings, once with hard cuts and once with 3 s fades: 117 x 3 x 2 = 702 plays. Record the splice positions. Fix seeds. Each query is searched twice: with all 117 targets indexed, and with the query's target held out in fixed folds of recordings (the absent control: nothing may be named confidently except a documented relative). Register the rules compared exactly as session 137 froze them in its registration 0790 (commit `fa91108f`; read it in full): L at 240 (today's rule), L+S at 240 (the product's shifted windows, two searches), V3 at 200 (windows every 5 s on one search's evidence, the one-search alternative 137's seen panel chose, matched to L+S in related versions named), and beside them W2, A15, S15 and Z20 at the matched thresholds 0790 lists. Take no threshold from these public plays. Register two comparisons with paired intervals (bootstrap over source recordings): (a) L+S at 240 against L at 240 (does the loss of short plays to window placement, and its recovery by a second placement, repeat on public data: the claim holds if the difference is above zero with its interval), and (b) 0790's own primary comparison, L+S at 240 against V3 at 200, with 0790's reading rule. 137's seen panel found V3 at 200 ahead of the second grid (897 of 900 plays against about 777); its fresh panel is being searched tonight and you must not wait for it or read its result before you register. Say beforehand what result would count against the mechanism (for example: no dependence of L's recall on phase).
2. **Run** with `--ladder-evidence` so every rule is replayed on one saved evidence; search the first grid and the shifted grid as 137's harness does. Score per play with the old any-overlap score and, beside it, events matched one to one at a temporal overlap (intersection over union) of at least 0.30, with false events and labelled track-seconds. Report by length, by cut or fade, and by phase (the continuous phase is the figure a website can draw: recall against phase, one curve per rule).
3. **0705 again, as transfer.** Rescore 0705's saved detections of UnmixDB's 1,212 open mixes (R found 2,795 of 3,542 plays against the ladder's 2,368) by effect (none, bass, compressor, distortion) for the ladder and R at the operating points of 0741. Call this threshold transfer, not a comparison at equal risk: UnmixDB's catalogue has almost no related versions, so its rate of related versions named cannot be measured. Say so in the result.
4. **The recipe.** `docs/publication/unmixdb-window-test.md` (create `docs/publication/` if session 143 has not; it writes other files there): which public files, their digests, the generator's command and seeds, the search commands, the expected counts. A reader with UnmixDB's download must get the same 702 queries bit for bit; test that by regenerating into an empty directory and comparing digests.
5. **If time allows:** the same 702 queries against the public targets plus the private NAS index as distractors (the public targets indexed into a scratch index beside a copy of nothing private: use the harness's means of adding a small index to a search, and write no private store). This shows whether the effect survives a collection of realistic size. One NAS slot. Skip it rather than run short on steps 1 to 4.

The reviewer should look for: a kept set touched, phases drawn on a grid instead of continuously, the held-out control scored on queries whose target was still indexed, a rule's threshold chosen after seeing these plays, and counts that a clean regeneration does not reproduce.

Your final message: the registered claim and its outcome with intervals, the table by length and rule, recall by phase in a few numbers, the absent control, 0705 by effect, and whether the recipe regenerates bit for bit.

## State at the start (00:19, 2026-12-20)

Branch `s141-public-window-test` from `night-2026-12-19` at `e530156`.
Session 137's registration commit `fa91108f` merged first (`db752cf`):
its harness option `--ladder-evidence`, `window_rules.py` and
registration 0790. Session 137 had not finished (no `work/s137/WORK-DONE`).
UnmixDB's open half is extracted under `work/datasets/unmixdb/` (session
97); the kept sets 123, 230 and 275 stay zipped and are not touched.
FFmpeg is 9.0.3 on this machine (common.md says 9.0.2).

## Plan (times indicative)

1. 00:20-01:00: the generator (`unmixdb_window_plays.py`), the scorer
   (`unmixdb_window_score.py`), their tests; the harness's
   `external-mixes` given `--ladder-evidence` (D1); the libraries and
   stores; a smoke test on three of UnmixDB's own mixes.
2. 01:00-01:30: review 1 (generator, scorer, registration draft); fixes;
   registration 0850 committed before any generated query is searched.
3. 01:30-02:00: the search (6 jobs; 12 runs' worth of searches of about
   35 s queries against 94-117 files), scoring, experiments 0851-0852.
4. 02:00-02:40: 0705 rescored by effect at 0741's points (0853); the
   recipe and its clean regeneration (0854).
5. 02:40-03:40: step 5 if time allows; numbers review; documents;
   checks; WORK-DONE.

## Decisions

- **D1** (00:22). `--ladder-evidence` served `invariant-nas panel`,
  `scan` and `shared`; none of them searches query files against a small
  library of our choice. The smallest change: `external-mixes` (session
  97's command for mixes made elsewhere) searches through
  `ladder_lines::search_audio`, which is `matching.search_audio` when no
  sink is open, and the option check accepts `external-mixes` for the
  ladder. Two lines in `mixes.rs` and `commands.rs`; no file of session
  137's is edited. Build `s141-a` (`work/bin/s141-a/`): session 137's
  engine code with this change.
- **D2** (00:25). The query's geometry follows the harness's
  `nas_panel::amid` (0712, 0790): the surroundings, the play, the
  surroundings again 20 s later in their source; crossfades linear and
  inside the play's length. The play starts at 5 + ((phase + 5) mod 10) s,
  so that its start modulo the 10 s grid is the drawn phase and the lead
  lasts 5-15 s. One start, one phase and one surroundings excerpt per
  target, shared by its six queries, so that length and join are the
  only differences within a target. Seed 2410 for the draws, 2411 for
  the folds; 5 folds.
- **D3** (00:27). The surroundings: 24 excerpts, among them 8 remixes of
  one title ("Mr.Dee - Evil Angel"); no target is a version of any of
  them (titles checked), and none is indexed.
- **D4** (00:30). The held-out arm searches each query against its
  fold's library (117 targets without the fold's 23-24); the harness's
  truth for those runs holds no play (`external-mixes` refuses a play of
  a file the library lacks), so every confident detection there is a
  wrong entry. The scorer stops if a held-out record names its own
  target.
- **D5** (00:31). The scorer hard-codes 0790's matched thresholds (L
  187, L2r 198, W2 187, V3 and V4 200, A15 187, S15 187, Z20 114) so that
  a reader needs no private file, and checks them against
  `work/s137/cost.json` (SHA-256 `521fd594...`) when given.
- **D6** (00:33). Smoke test only on UnmixDB's own mixes (seen since
  session 97): three mixes, one with its plays removed; the evidence's
  replay check found 0 of 18 measured detections differing. No generated
  query was searched before the registration.
- **D7** (00:38, review 1). Review 1 (Codex `gpt-6.2-sol`, high) of
  the harness change, the generator, the scorer and the draft
  registration. Fixed before the registration: the cause split of (c)
  now replays only the target's saved hits within the play's labelled
  span (a candidate's hits outside the play could have been credited),
  and separates detections saved without hits (below the floor: weak
  evidence; clamped: unknown, counted against placement); the libraries
  are made only in a new folder and `search.sh` first checks that each
  holds exactly its members; the held-out listing keeps each query and
  span, the continuous replay each play's values; the registration
  names the plays file's SHA-256 and says that L+S's events are the union
  of both grids' detections before the product's merge; decoded excerpts
  are hashed as little-endian bytes on any machine. The reviewer found
  the phases continuous and equal to the rendered starts, the splices
  and labelled spans consistent with the truth rows, and every held-out
  target absent from its library.
- **D8** (00:33). Step 3 needs no search and no choice: 0741's operating
  points are fixed and 0705's saved reports are seen data, so it was run
  before the registration (`unmixdb_transfer.py`, which stops unless the
  engines' own rules give 0705's 2,368 and 2,795; they do).
- **D9** (00:36). The regeneration test: `generate.sh` into an empty
  folder at 3 jobs gave the 843 digests (702 queries, 141 decoded
  excerpts) and `plays.json` byte for byte as the 6-job run. It is run
  again with the committed code at the end (step 4).
- **Registered** (00:40, commit `7eea7db`); digests in
  `work/s141/registered.txt`. The plan's times ran ahead: the
  registration came 21 minutes after the start.
- **Running** (00:40): `work/s141/search.sh` in tmux `s141-search`
  (log `work/s141/logs/search.log`; each run's `run.log` and
  `evidence.jsonl` under `work/s141/runs/<present|fold-K>/`).
- **D10** (00:46). Step 5 is skipped. The harness adds the NAS store to
  a search only through `--other-peaks-dir`, which `external-mixes` does
  not take (`OTHER_LIBRARY_COMMANDS`; with it, the library map, the
  clusters and the index check of `external.rs` would need changes), and
  `scan`, which takes it, scans one set per run, so the NAS index would
  be built once for each of 702 queries. Either is more harness work
  than the session file allows before steps 1-4 are written up; session
  145 measures the collection around public tracks on two real mixes.
- **Search done** (00:52): six runs, exit 0 (present 6:06, folds
  0:55-1:11 at 6 jobs; indicative). Scored once by `work/s141/score.sh`
  (10 min); 0851, 0852 written from it.
- **D11** (01:00, the orchestrating thread). After the scored run the
  night branch (`3dea1336`, with session 143's evidence schema) was
  merged: conflicts in `mixes.rs` (session 142's `--ladder-second-grid`
  recording kept after D1's search), `harness.rs` and CLAUDE.md, both
  sides kept; the merged tree builds. The export of the 702 plays in
  `gunfinger-evidence/1` was asked if it costs under about 30 minutes;
  it needs an exporter and a table check inside session 143's
  `evidence_bundle.py` (new panel and run values, both arms and grids,
  V3, W2 and Z20 in its replay), more than that with a review, so the
  notes ("Session 141") say what it needs instead.
- **D12** (01:05). The numbers review (Codex `gpt-6.2-sol`, high)
  checks 0851-0854 against the outputs; clippy and the tests of
  `gunfinger-eval` run at 4 threads beside it.
- **D13** (01:29). The numbers review's corrections taken: the recipe's
  scoring command (the output now comes before `--held-out`), the
  placement replay worded as a replay of saved hits beside the 96 plays
  the second grid's search recovers, bin sizes 14-34, the unjudged pair
  of 0403 named, the transfer points tied to the private panels' costs,
  the job counts of the regeneration stated. The merged branch
  (`s141-b`): fmt and clippy clean, 617 tests pass, `regress
  listening-2026-12-15-linux --strict` equal to the baseline apart
  from timing.
