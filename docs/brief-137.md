# Brief 137: the window grid with the evidence fixed, against rules of fewer windows

The rules shared by the sessions of 2026-12-19 are in
`work/night-2026-12-19/common.md` (main checkout, untracked); they bind
this session and are not copied here. The session's own file follows
verbatim, then the state at the start, the plan and the decisions.

## The session's file (verbatim)

# Session 137: the window grid with the evidence fixed, against rules of fewer windows

Read `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-19/common.md` first; its rules bind this session.

- NN is 137. Branch `s137-window-rules`, made from `base-2026-12-19`. Fresh seeds 2360-2369. Experiments 0790-0799. It serves the roadmap's "A minimum span instead of 3 windows" and decisions queue item 1; add your documents to CLAUDE.md's items 10 and 18.
- Yours: `scripts/analysis/window_rules.py` with tests, and what the harness needs to save a detection's hits with their times (`crates/gunfinger-eval`). Session 139 owns `crates/gunfinger-core/src/search*` and `crates/gunfinger/`: do not edit them; if you need something there, do without and say so.
- CPU: 6 threads until 00:15, then 14. One NAS slot. Time: start about 22:45; registered by about 00:30; WORK-DONE by about 02:30.

## Why

Both engines call a play confident when it has enough hits in three windows of 10 s, and the windows start at the query's start. Sessions 129 and 134 showed that a second set of windows moved by 5 s finds 141 of 900 plays of 15 to 25 s more for the ladder, and that lowering the hit total buys 1 (0712, 0761). A literature review (`docs/research/2026-12-17-literature-review-notes.md`; in the review itself the pages on claim 2) found overlapping windows in earlier work but no test of the cause with the evidence held fixed. It also names the control we did not run: 0761 lowered the total and kept three windows. A reviewer asks first what a rule of two windows does, or a vote over windows every 5 s, at the same cost. B(15) (0761) and A(10) (0137) come near but were not matched in cost on these plays. This session runs that control and produces the data for the publication's figure of this effect.

## Steps

1. **Evidence saved once.** For the ladder's default matcher, save for each query and candidate file what a window rule needs and nothing a window decides: the aligned hits of the fitted line with their times in the query (or the smallest equivalent), far below 240 hits. Then every rule is replayed from the saved evidence without another search. Show that the replay with windows starting at 0 gives the search's own confident files, and with a start of 5 s the product's shifted windows (`--ladder-grid-shifted`, 0781); count and explain where it does not, because the candidates themselves depend on the grid, and that difference is a result (how much of the effect lies before the decision).
2. **The rules, replayed on 0712's panel (seen; rendered again from its panel file as `work/s136/render.sh` did):** today's rule at every start from 0 to 9 s in steps of 1 s; either of two grids (0 and 5 s); windows every 5 s with k of them; two windows instead of three, at 240 hits and with the total raised; a minimum span (B(15)); and one rule without a grid (hits within a sliding stretch). State each rule exactly, in a table a reader outside the project can implement. For every true play the first grid misses, record which condition fails (no candidate, too few hits, too few windows), so that the share lost to placement alone has a numerator and a denominator.
3. **Cost of each rule on development data:** related versions named on the shared panels' development halves (419 queries, the played file left out; the validation halves stay unsearched), from evidence saved the same way; and unrelated or unresolved files on absent recordings: 0712's absent arm and as many of session 135's registered chunks as the time allows, in their order (renders made again; say how many). Fix each alternative rule at the second grid's count of related versions, as 0760 did, with the spread when one family is left out.
4. **Register, then read once on new recordings:** a fresh panel drawn with the ledger (present and absent recordings; size it by a timed pilot so that the runs end by about 01:45), plays of 15, 20, 25 and 30 s and of 8, 16 and 32 bars at 174 BPM (11.0, 22.1 and 44.1 s), between passages of a recording that is not indexed, cut and with 3 s crossfades, the grid's start falling where it falls. Rules frozen from steps 2 and 3. Primary comparison, stated beforehand: the second grid against the best alternative rule of equal cost, paired by play, interval over recordings, with what would favour each and what would count as no difference. Beside it: every rule's plays found, related versions and files named on the absent arm.
5. **For the publication:** one data file under `docs/experiments/data/` with plays found by length, edge, grid start and rule (the figure's source), and in the outcome experiment a paragraph of at most 150 words stating the finding and its limits for an outside reader. Then decisions queue item 1: does the recommendation of the second grid stand against the two-window rule?

The reviewer should look for: a rule tuned on the plays that report its result, evidence that already depends on the first grid's windows, hits counted twice across overlapping windows, rules matched at different costs, and a claim about real mixes resting on generated plays.

Your final message: the replay's agreement with the search, the table of rules (plays found, related versions, strangers), the registered comparison, and what it means for item 1 and for the publication.

## State at the start (22:42)

Branch `s137-window-rules` from `base-2026-12-19` at `ce14e84`. The
NAS share's connection used the cable (local address 192.168.88.250)
at 22:47 and 22:49. The orchestrating thread forwarded four points of an
outside adviser's reading (`work/advice/astra-2026-12-19.md`, untracked)
at 22:50; D2-D5 say what this session does with each.

## Plan (times indicative)

1. 22:45-23:15: the harness's `--ladder-evidence` (both grids' searches,
   each detection's hits with their query times); checked on the shared
   panels that a replay at each search's own grid gives its detections.
2. 23:00-00:15: 0712's panel rendered again and searched with the
   evidence (seen, 6 jobs); the shared panels' development halves (262
   tracks); `window_rules.py` (replay, rules, cost, scoring) and its
   tests; review 1.
3. 00:15-00:30: rules matched in cost on the shared panels, chosen on
   0712's seen plays; registration 0790 with a fresh panel drawn,
   committed before any of its queries is searched.
4. 00:30-01:45: the fresh panel (14 threads).
5. 01:45-02:30: scoring, experiments 0791-0794, numbers review,
   documents, checks, WORK-DONE.

## Decisions

- **D1** (22:49). The renders of 0712's panel started at 22:49:47, 13 s
  before the time the night's rules set for the first touch of the NAS
  share; the connection was already on the cable (checked at 22:49).
  Recorded here; nothing was changed by it. A build ran at 5 jobs beside
  the 6-job render for one minute (above the 6 threads); later builds
  wait for a free share.
- **D2** (adviser point 1, the two rules called B(15)). Both are
  replayed under distinct names: **A(15)**, H hits whose first and last
  counted hits lie 15 s or more apart (`grid_cost.py`'s and
  `short_plays.py`'s "B(15)", 0147's A(15)); **S(15)**, H hits holding
  15 or more distinct whole seconds after the first counted hit with a
  counted hit (0136's B(15), supported time). Dated notes go into 0761
  and 0763 saying their B(15) was A(15).
- **D3** (adviser point 2, wrong files by grid start). Every rule's
  wrong files are counted on the shared panels' development halves by
  grid start 0-9 s, from the same saved evidence (role `other` and the
  related role separately), beside the true plays.
- **D4** (adviser point 3, evidence that changes with the grid). The
  evidence holds both grids' searches before any merge (`Grid::First`
  and `Grid::Second`, the product's shifted windows), each candidate's
  fitted alignment and timed hits. Evidence of either grid is crossed
  with decisions at starts 0 and 5; each diagonal must reproduce its own
  search (checked). The first grid's misses that the product's second
  grid rescues are split into: rescued by the start-5 decision on the
  first grid's evidence; rescued only with the second grid's evidence;
  and rescues in the replay that the product does not make. How many
  missed plays already hold 240 hits on the first grid is reported. The
  claim that the effect lies in the decision is made only if the first
  group is the majority of the product's rescues with the lower end of
  its interval over recordings above one half.
- **D5** (adviser point 4, integer starts). Beside the 10 integer
  starts, the share of grid starts (continuous, uniform over 0-10 s)
  at which each play is found is computed exactly from the hit times:
  the decision changes only where a counted hit crosses a window edge,
  so the starts are cut at every hit time modulo 10 s and each piece is
  decided at its midpoint. The fresh panel's plays already fall at a
  continuous random phase (`brief_offset`, uniform at 1 ms).
- **D6** (23:10, review 1). Review 1 (Codex `gpt-6.2-sol`, high) of
  the harness change and the replay found, among others: the floor of
  40 hits was taken on the search's own grid, so it depended on the
  decision replayed (now: 40 hits within the reach, before any window,
  which bounds every rule); the continuous start missed the cuts of the
  second decision and took the best candidate instead of the union (both
  fixed, with the reviewer's case as a test); rounded hit values could
  move a hit across an edge (now unrounded); a clamped reference time
  cannot give the alignment (now written without hits and counted);
  `--ladder-evidence` accepted matching options it cannot reproduce (now
  refused); errors pooled the arms (now per arm); the registered score
  took any choice file (now the seen score's and the cost's SHA-256 are
  given). Roles keep `grid_cost.py`'s construction so that costs compare
  with 0760. The shared runs and the seen run made before the fix were
  discarded (`work/s137/v1/`) and run again with build `s137-c`.
- **Running** (23:11): `work/s137/seen.sh 6` in tmux `s137-seen`
  (log `work/s137/logs/seen-ladder.log`, evidence
  `work/s137/seen/evidence.jsonl`); then `work/s137/shared.sh` at 8
  jobs after 00:15.
- **D7** (23:25, review 2 and the registration). Review 2 (Codex
  `gpt-6.2-sol`, high) of the scorer and the draft registration: the
  scorer's margin (5) differed from the draft's (3): both 3 now; the
  scorer now pins the panel's SHA-256 and refuses verdict or same-title
  files other than the frozen snapshot for the primary; the miss
  breakdown no longer guesses the floor from counted hits; the D4
  interval leaves out draws without a rescue and counts them; Z20's text
  says that the band is chosen before the stretch; the fresh output's
  own best alternative is renamed so it cannot be read as the
  registered choice; per-play continuous shares and every start's rows
  are written; the registration states that D4 speaks of the alignments
  each search kept (each search's suppression and clamped alignments
  are outside the evidence). The registered panel: seed 2360, 200
  present and 120 absent new recordings, 15 conditions, 4,800 queries,
  sized from the seen run's rate (about 45 queries a minute at 6 jobs)
  so that the search at 14 jobs ends near 01:45. The margin of the
  primary reading is 3 points.
- **D8** (00:05). The orchestrating thread lifted the thread limit (16
  threads, four NAS slots for the night, WORK-DONE by 03:30 if the panel
  needs it) and asked for a larger fresh panel. The panel of D7 (200
  and 120, SHA-256 `ee3a863a...`) was never rendered or searched; it is
  kept as `work/s137/panels/unused-200-120-seed-2360.json`. The
  registered panel is drawn again at the same seed with 400 present and
  200 absent recordings (9,000 queries).
- **D9** (00:20, before the registration commit). On the seen panel,
  the first choice rule (most plays at the matched threshold) picked
  Z20 at 114 hits, which names an unresolved file on the absent arm
  (Dub-One - Gwarn Amen VIP, 114 hits, margin 0), where L+S names none.
  A rule matched only in related versions can still fall to the level
  of the strongest stranger, so the registered choice admits only rules
  that name no group (c) or (d) file on the seen absent arm, and breaks
  ties by the margin over the strongest such file. The choice is V3 at
  200 (W2 at 187 ties on plays with a smaller margin). Decided on seen
  data before any fresh query was searched.
- **Running** (00:19, after the registration commit `fa91108`): the
  fresh renders (tmux `s137-frender`, 10 jobs), then the registered
  search (`s137-queue3`: `work/s137/fresh.sh 13`, log
  `work/s137/logs/fresh-ladder.log`); beside it session 135's chunks
  (`s137-queue4`: `work/s137/chunk135.sh`, 3 jobs; stop with
  `work/s137/STOP135`).
- **D10** (00:28). The fresh search runs at about 48 queries a minute
  at 13 jobs on a machine with a load near 42 (other sessions), so it
  will take near 3 hours, not the 1.5 the seen run's rate promised. The
  registered panel is not cut: the absent arm is searched last and a
  cut would lose it. Session 135's chunks stop after chunk 1
  (`work/s137/STOP135`) to leave the fresh search the threads.
  Documents are written during the search so that only its numbers
  remain at the end.
- **D11** (00:59, after the registration, before any fresh result).
  Changes that do not touch the primary: `window_rules_continuous.py`
  computes the continuous start on several processes with the frozen
  functions (checked equal to the single-process result on 0712's
  panel: 625.92 and 773.976 plays both ways), and `score-fresh.sh` passes
  `--no-continuous` to `score` and runs it (the registered copy is kept
  as `score-fresh-registered.sh`); `panel_rows` accepts panels without
  partners (session 135's chunks); `strongest_unlinked` (session 135's
  d2 split by `stranger_tail.name_link`) is written beside, because the
  orchestrating thread asked for stranger margins comparable with
  session 135's. Session 135's chunks run on after chunk 1 at 3 jobs
  beside the fresh search (16 threads in all): on chunk 1 the
  one-search rules at their matched thresholds name an apparently
  unrelated file that L+S does not.
