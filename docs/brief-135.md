# Brief 135: the strongest stranger among many new absent recordings

The session's file, verbatim, follows. The rules shared by the night's
sessions are in `work/night-2026-12-17/common.md`
(`/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-17/common.md`);
they are not copied here.

---

# Session 135: the strongest stranger among many new absent recordings

Read `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-17/common.md` first; its rules bind this session.

- NN is 135. Branch `s135-stranger-tail`, made from `s129-second-grid-both` at `81204af` (the second grid for both engines; 0710-0713). Merge `s132-equal-cost` (0740-0743, `scripts/analysis/equal_cost.py`) first. Experiments 0770-0779. Design-note section 45. Seeds 2350-2359. Session 134 runs beside you (the ladder's second grid on the shared panels and real pieces) and 133 is merging the night's other branches; leave both alone.
- Ledger: the sessions of tonight have drawn their panels, so build the current ledger with `scripts/analysis/query_ledger.py` into `work/s135/ledger/` (panels under `work/s*/panels/`), check that it contains the recordings of 126, 127 and 129, and draw with it. Put your panel files under `work/s135/panels/`.
- Yours: one new scorer, `scripts/analysis/stranger_tail.py`, with tests. No change to either engine and preferably none to any crate.
- The machine is nearly free now: up to 20 jobs for the NAS-scale run while `uptime` shows a load under 30, 8 otherwise; two NAS slots if memory allows (the ladder needs about 5 GiB, the invariant engine about 11).
- Time: start about 07:20; registered by about 08:00, runs ended by about 09:20, WORK-DONE by 09:45 at the latest. Size the panel by that end, with a timed pilot of 50 queries. If the runs threaten to go past 09:20, stop at a whole block of the draw (register the draw in blocks of 250 recordings, in order, so that stopping after a block is not a choice made from results).

## Why

A confident rule must stay above the strongest file that has nothing to do with the query. What we know about that file rests on little: the ladder's 240 hits was set at about twice the strongest false candidate seen at 262 tracks (`docs/calibration.md`), and at NAS scale all absent arms together hold 860 removed recordings. Session 132 read them again: the strongest apparently unrelated recording has 155 hits in 3 windows for the ladder (Genotype - Code Reds as Just Jungle - Bassline) and 67 counted hits for R, whose rule starts at 72 (0742, post hoc, by names). One pair each. Three open questions depend on that tail: whether the ladder has room for a lower second level (queue item 20), whether a second grid (queue item 1) raises it, and how safe R's rule is.

## Steps

1. A large absent arm: as many new recordings as the time allows (aim for 1,500 or more clusters, each left out of the index with its whole cluster), one intact 30 s excerpt each at native speed (control), and for a registered random third of them also the equal-level blend or another condition from the panel that raised wrong files before, if the pilot shows time for it. One condition on many recordings is worth more here than many conditions on few.
2. Four systems on identical renders: the ladder and R, each with and without its second grid, with detections saved far below the confident rule (the ladder to about 60 hits or lower in 2 windows or more, R to about 20). P2 on the same renders if time is left.
3. Register before any scored search: for each system the count of recordings on which a file passes the rule at each level, split into groups (c) and (d); group (d) split by a rule written down beforehand and computed by program, not by reading results: (d1) the file shares the artist or the title with the query after a stated normalisation, (d2) neither. The primary reading is the (d2) tail: the strongest (d2) detection in 3 windows per system, the number of recordings with a (d2) detection at or above the ladder's 100, 120, 131, 155, 200 and 240 hits and R's 48, 60, 72 and 80, with exact upper bounds for a count of zero. State what would count as "a lower ladder level is safe enough to test on plays" and what would not.
4. Read every (d2) pair at or above the ladder's 100 hits or R's 60 by its names and measured shared passage (`nas_panel.py`'s record), and say which are plausibly the same material under another name (a remix, an alias, a mislabelled file) and which look unrelated, as a labelled reading by an agent, never a verdict. List the ten that matter most for the user's ear, with paths and times.
5. The outcome: the tail's shape for both engines and what the second grid does to it; what it says about 240, about a second level near 131 to 160, and about R's 72; what remains unknown (conditions other than control, long plays, other styles). Add the evidence to queue items 1 and 20; change no rule.

The reviewer should look for: detections cut off above the level being counted, clusters or uploads of the removed recording left in the index and counted as strangers, the (d1)/(d2) rule adjusted after results, a panel stopped because of results, and upper bounds computed on queries instead of recordings.

Your final message: the number of recordings, the tail for each system, the strongest (d2) pairs by name, and what it means for items 1 and 20.

---

## State at the start (2026-12-17, 07:10)

- Branch `s135-stranger-tail` from `s129-second-grid-both` at `81204af`;
  `s132-equal-cost` merged first (`67efc56`; the conflicts were parallel
  appends to the design note, roadmap, notes and status, each side kept).
- Load about 9-15 at the start; 50 GiB of memory free.
- The current ledger (`query_ledger.py ledger --out work/s135/ledger`,
  SHA-256 `a3c5e515...`): 5,488 exposed clusters against 4,493 in the
  night's plain ledger. It holds every cluster of sessions 126 (523,
  partners included), 127 (180 and its noise panel's 120) and 129 (300).
  Sessions 130, 131, 132 and 134 drew no new recording (their files say
  so); 133 merges. The draw finds 28,746 eligible, unexposed clusters
  whose members are all the collection's.

## Plan (times indicative)

1. 07:15 the pilot (seen, seed 2350, plain ledger): 50 recordings on
   control, 17 on the blend; both engines with both grids. Done 07:18.
2. 07:19 the draw (seed 2351, 3,000 recordings) and its renders (no
   search); the scorer and its tests; this brief; the registration 0770;
   the review; the commit. Registered by about 08:00.
3. After the commit: the searches, chunk by chunk, the ladder and R in
   two queues side by side. Runs end by 09:20 at the latest.
4. Scoring, the reading by names (step 4), experiments 0771-0773, the
   numbers review, the documents, WORK-DONE by 09:45.

## Decisions

- **D1, build.** No crate changes. The searches use build `s129-a`
  (`work/bin/s129-a/gunfinger-eval`, code `77797c4`, SHA-256
  `2cc3e165...`), the build of session 129's registered panel: it holds
  both second grids (`--ladder-second-grid`, `--break-lines
  --second-grid`). The code merged from sessions 130 and 132 adds
  commands and scripts the panel does not run.
- **D2, conditions.** Control: one intact 30 s excerpt per recording at
  native speed (`speeds_percent` `[0.0]`). The registered third: the
  equal-level blend `beatmatched-0db`, because the relatives arm's
  unresolved pairs that the lowered ladder added in 0742 were all on the
  equal-level blend. The partner of a blend is the next blend excerpt of
  the same chunk, left out with its whole cluster like every drawn
  recording.
- **D3, size and blocks, from the pilot.** The ladder searched about
  1.0 s per query with both grids at 20 jobs, R 0.4 s per query plus a
  93 s index build per panel file (load about 32; indicative). So 3,000
  recordings: 12 blocks of 250 in the draw's order, a third of each block
  blended (round(250 / 3) = 83), written as 6 chunks of 2 blocks (one
  control file of 500 and one blend file of 166 per chunk): 996 blends,
  3,996 queries. The scorer accepts only these files (their SHA-256 are
  pinned in it) and is always given the number of chunks scored. Every file
  leaves out the files of all 3,000 clusters (3,493 files), so every
  query searches the same index. **Stopping rule:** if the runs threaten
  to pass 09:20, they stop after the last chunk that both engines
  finished, control and blend; the scored panel is chunks c1 to ck, a
  whole number of blocks in the registered order. No chunk is stopped
  or kept because of what it shows; nothing is scored before the runs
  end.
- **D4, jobs.** Renders 16 jobs; the ladder 20 jobs and R 12 jobs, side
  by side in two NAS slots (5 and 11 GiB). The ladder is the slower
  engine and sets the end.
- **D5, what each engine saves.** The ladder writes every detection from
  3 hits in any number of windows for both grids (`--ladder-second-grid`
  lines; the pilot's lowest is 3 hits in 1 window). R's chains hold every
  first-grid detection the engine reports, and its second grid's
  detections are written from 40 raw hits (20 scaled), below the lowest
  R level counted (48: a level of 48 needs 48 counted or 56 raw hits). No
  counted level is cut off. Below level 40, R+2 is incomplete (a
  second-grid chain of 39 raw hits reaches 39 and is not written): R+2's
  strongest detection is complete only from level 40, and the second
  grid's gains for R are counted only where the level with it is 40 or
  more (review 1).
- **D6, levels.** The ladder's level of a detection is its hits when in
  at least 3 windows (no level below 3 windows). R's level is
  72 + k, k the largest raise at which it passes A80+k or T72+k
  (`equal_cost.r_reach`'s rule): level 72 is R's own rule, 80 is
  k +8, 60 and 48 are k -12 and -24. L is the ladder's first grid, L+2
  either grid; R and R+2 likewise. A recording's level is its strongest
  detection's.
- **D7, groups and the (d1)/(d2) rule.** Groups (a)-(d) are
  `nas_panel.group_of`'s with the frozen snapshot (`pair-verdicts.txt`
  `100bc83d...`, `same-titles.txt` `b5e49fe1...`, NAS clusters
  `4c2c8d4f...`); a detection of a left-out cluster stops the scorer.
  Group (d) is split by `stranger_tail.name_link`, fixed before any
  scored search: names are lower-cased with accents and `_` removed and
  Unicode dashes made `-`; bracketed parts are removed; a name is split
  at ` - `, leading parts of digits only (track numbers) dropped, the
  artist the first part left and the title the next, or, without ` - `,
  at `-` (dropping a leading track or side marker and, from 3 parts on,
  the trailing release group); a name whose artist and title lie inside
  brackets yields neither and links by neither; artists are split at `&`, `,`, `+`,
  feat, ft, featuring, vs, x, and, pres, meets; a title loses bracketed
  parts, a featured artist and trailing version words (VIP, remix, mix,
  edit, dub, bootleg and others listed in the script); keys are the
  letters and digits left, at least 3 characters, never a stop key
  (various, unknown, untitled, intro, outro and the like). (d1): the
  detected file shares an artist key or the title key with a file of the
  played cluster (and, on a blend, the partner's cluster); (d2): neither.
- **D8, the registered criterion** (step 3). A ladder level H of 131, 155
  or 200 is "safe enough to test on plays" when, on control, under both
  L and L+2, no recording has a (d2) detection at H or above and the
  strongest (d2) detection is at most 0.8 H. Anything else is "not safe
  enough to test": a (d2) recording at H or above, or a strongest (d2)
  detection above 0.8 H. Why 0.8 and not the register's factor of 2: a
  second, lower level would be tested with its own label and bars
  (queue item 20); this criterion asks only whether there is room to test
  it, with a margin for the variation of a stranger's hits between
  conditions (0742: 138 to 155 hits for the same pair, about 12%). The
  register's factor is reported beside it: 240 over the strongest (d2)
  detection, and for H whether the strongest is at most H/2. R's rule
  keeps its margin when no (d2) recording reaches 72 under R or R+2 and
  the strongest (d2) level is at most 0.8 x 72 = 57.6.
- **D9, the pilot is seen.** Seed 2350, 50 recordings of the plain
  ledger; development only. The scorer was run on it: the ladder's
  strongest (d2) detection 114 hits in 3 windows (Ray Keith - Visual
  Attack named as Dragon Fist - Chemical Warfare, the pair 0742 saw at
  97), R's 34. After it the criterion was changed to read the level
  table and stop keys were added to the name rule, both before the
  registration and before any scored search.
- **D10, review 1** (Codex `gpt-6.2-sol`, high, of the scorer, tests,
  scripts and 0770 before the commit). Every finding taken: the name
  parser handles a leading track number before ` - `, Unicode dashes and
  bracketed release text (two names of the panel showed the defects;
  tests added); R+2's completeness from level 40 (D5); query-file pairs
  counted as distinct render and file; the scoring script needs the
  number of chunks and the scorer pins the registered files; the blend
  and query totals corrected to 996 and 3,996; the register's factor of
  2 written by the scorer beside the criterion; for a blend pair the
  measured passage is looked up against the partner's cluster as well.
  The blend's bounds are binomial readings only: adjacent blends share a
  recording.
- **D11, jobs by load.** The searches started at 07:27 with 20 and 12
  jobs while session 133's checks held the load at 75-85, above the
  night's limit of 30 for more than 8 jobs. They were stopped within a
  minute and restarted at 07:28 with the job count chosen as each run
  starts (8 when the load is 30 or more). The killed runs had written
  nothing (their three line files were empty and were removed, since the
  harness never overwrites one). Job counts do not change detections.

## Running now (07:28)

`work/s135/searches.sh` in tmux session `s135-search`: two queues, the
ladder and R, over chunks c1-c6 (control, then blend), each run in a NAS
slot. Log of the queue: `work/s135/logs/queue.log`; each run's log
`work/s135/logs/{ladder,r}-s135-panel-seed-2351-cN-{control,blend}.log`
(ends in `exit 0`). Outputs under `work/s135/panel/` (reports, `chains/`,
`lines/`). To stop after the current chunk: `touch work/s135/STOP`.
Score with `work/s135/score.sh WORKDIR panel 2351 OUT K`, K the chunks
both engines finished.
