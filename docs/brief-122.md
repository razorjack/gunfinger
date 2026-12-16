# Session 122 brief: the invariant engine's acceptance rule derived again after the listening

Written on 2026-12-16, so the plan survives context compaction. Work
autonomously and never stop to ask. Where a decision is needed, take the
conservative option, write it down here and continue.

## Read after every compaction

1. `docs/brief.md` (never edit it), `AGENTS.md` and
   `docs/session-rules.md` ("The invariant engine" above all).
2. The rules shared by tonight's sessions:
   `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-16/common.md`
   (not copied here; they bind this session).
3. This file, and `docs/session-122-checklist.md` (progress).
4. Experiments 0451-0453, 0481, 0482, 0485, 0542; the notes "Session
   109" and "Session 114"; `docs/status.md`'s last entry (the listening
   of 2026-12-15).
5. "Running now" at the end of this file: what runs and where its log is.

## The prompt (verbatim)

The orchestrating thread started this session with the two files above;
this session's own file
(`/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-16/s122.md`)
follows verbatim.

> # Session 122: the acceptance rule after the listening
>
> Read `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-16/common.md` first; its rules bind this session.
>
> - NN is 122. Branch `s122-rule-after-listening`, from master. Fresh seeds 2220-2229. Experiments 0640-0649. Design-note section 32. New recordings: `exposed-122.json`.
> - Yours: rule derivation and scoring in `scripts/analysis/` (`window_rule.py` is also session 116's: add, do not rewrite). Change no engine code; the rule stays a scoring of saved chains until session 119 builds it.
> - Time: start about 04:20 on 2026-12-16. Write the derivation and its recommendation by about 06:00 and the registered result by about 07:15 (WORK-DONE), because session 119 composes after you.
>
> ## Why
>
> The rule of the invariant engine, "A58 or T3-44", asks for 58 scaled hits in 3 windows, or 44 over three windows of at least 5, with hits scaled by 20 / quota. Three things have changed since it was derived (0451-0453, 0481, 0485):
>
> 1. The user listened on 2026-12-15. Pairs that had set the top of "no known relation" proved to share audio: Bullet Time and The Nine (105 hits in 2 windows at quota 40, and the detection that set the NAS margin), Karma Sutra and Hazey Bass (the detection that failed T3-38 in 0482 and was the ground for raising it to 44), and others (`docs/status.md`, last entry). With the labels corrected, the strongest real strangers may be much weaker than the rule assumes.
>    In numbers: 0485 set T3's threshold of 44 from a strongest stranger of 38, and that was Bullet Time on The Nine; the next below it, at 33, was Terminal Outkasts - Deadlock. 0481 rejected the two-window rules because of a detection with windows of 41 and 36, again Bullet Time. Both limits came from one pair that shares audio.
> 2. Scaling by the quota assumes that strangers' hits grow in proportion to it. 0411 saw true hits grow 3.6 times at the weak end and false ones 1.9 times. Session 120 (branch `s120-second-record`, experiment 0622) found version 1 ahead of quota 40 on equal-level blends under this rule (the louder record in 39 and 36 of 100 against 28 and 28), although quota 40 gathers 1.4 times the true hits there: the doubled threshold throws its advantage away. Damaged plays sit exactly where the rule cuts.
> 3. New data exists: absent recordings with their whole cluster left out, thousands of queries, under version 1 and quota 40 (sessions 109, 114, 120 on their branches and scratch directories; 115 and 116 when their runs end), with hits per window saved.
>
> ## Steps
>
> 1. Pool the saved chains at NAS scale and at 262 tracks, for version 1 and quota 40, label them again with the present verdicts, same titles and clusters, and give the distribution of the strongest detection per query of group (d), of group (c) and of right answers, by number of counted windows. Name the strangers at the top; check each for a measured shared passage (session 86's pairs, `work/reports/library-nas-dnb-peaks/`, the ladder's hits on the same file) before calling it chance. Say what chance alone reaches, per query and per 10,000 queries, and for each quota apart. All of this is seen data.
> 2. Derive the rule again for each quota: the same two-clause form with free settings, plus at most one other form if the data asks for it (for example a threshold that rises more slowly than the quota; the number of counted windows; a share of the window's query hashes, so that a damaged query is judged by what it had). Fix how much room to leave above the strongest stranger and why; 0485 took one jump of the maximum as the room. Two-window rules let strangers through at NAS scale before: check whether that conclusion too rested on pairs now known to be related.
> 3. Count the cost honestly: related versions named with the played file left out, on the shared panels' development halves (union 159 and 124 of 419, own rules 147 and 87, ladder 105) and in the relatives arms. A lower threshold names more relatives, and to a listener a wrong version is a wrong title. Give the trade as a curve, gains on damaged queries against relatives named, and choose one point per quota with a reason. If no point is worth its relatives, say so and stop.
> 4. Register the chosen rule or rules and run once on new recordings at NAS scale: version 1 and quota 40 on the same renders, with `--chain-windows`; a present arm (about 150 clusters: control, high-pass, clipping, broadcast, blends at 0 and -6 dB, noise, one speed below and one above 1) and a large absent arm (at least 600 clusters, since the claim is about strangers), and a relatives arm if the share of new recordings holds enough. Broadcast in the panel command is on session 117's and 115's branches; take it from there with a small cherry-pick if you need it. Bars: no confident detection of group (d) that the present rule does not make, no right answer of the present rule lost, the gain you predict from step 3 at least by half, relatives within the predicted range.
> 5. Recommend for session 119: the rule per quota with exact settings and arithmetic, and which quota, 20 or 40, is the better base once each has a fair rule, with the cost of each (quota 40 doubles the index, the postings read and the search).
>
> The reviewer should look for: a stranger explained away as a relative without a record, thresholds chosen after the registered run, clusters and titles joined wrongly, queries of one recording counted as independent, and panels with left-out files mixed with panels without.
>
> Your final message: the strongest real strangers per quota by name with their hits and windows, the curve, the rules chosen, the registered result bar by bar, gains and losses by condition, the relatives, and the recommendation.

One correction to the prompt, by the record: T3-38's failure in 0482
was The Nine's query finding Bullet Time at 38 (0482), not Karma Sutra
and Hazey Bass.

## The state at the start (04:14)

- Branch `s122-rule-after-listening` from master at `afc29e8` (the
  listening of 2026-12-15 committed). `git status` clean.
- The invariant engine's present rule is the union "A58 or T3-44"
  (`--invariant-rule a58-or-t3-44`, session 112): A58, at least 3
  windows with scaled hits h x 20 / quota summing to at least 58; or
  T3-44, at least 3 windows with at least 5 scaled hits each, their sum
  at least 44. Version 1 is quota 20, the intended base of tonight is
  `query-dense+quota-40` (quota 40).
- Saved NAS-scale panel runs with hits per window: session 109's panel
  (seed 2100; present 80, absent 400, relatives 60 clusters; version 1
  and quota 40, chains), session 114's (seed 2140; present only,
  version 1, chains), session 120's (seed 2200, tonight; version 1 and
  quota 40 without the second pass; the reports' counted windows only,
  no chain file). Sessions 115 and 116 are still running.
- Session 108's classed sets (`work/s108/m.json`: session 102's
  calibration sweeps and scans, the NAS sweeps 2026 and 2031-2036,
  session 105's fresh sweeps) with the ladder's witness.
- The adviser's report has no section on this session; its last section
  (session 119) asks that every new wrong or unresolved pair counts and
  that a shared passage earns no exemption.

## Plan with times

| Time | Step |
|---|---|
| 04:15-05:00 | Reading; the pooling script; step 1 (strangers per quota, by windows, named, checked for a record) |
| 05:00-05:40 | Step 2 (the rule per quota) and step 3 (the curve, the relatives) on seen data |
| 05:40-06:00 | Experiment 0640-0641; registration of the rule(s), the panel draw, review of the scripts; commit |
| 06:00-07:00 | Step 4: the registered run at NAS scale (version 1 and quota 40 on the same renders) |
| 07:00-07:15 | Scoring, experiments, notes, design note section 32, roadmap, status; WORK-DONE |

## Decisions

- **D1, labels (04:20).** Every saved detection is labelled with the
  present files by `nas_panel.group_of`: the verdicts, the same titles
  and the cluster files of `query_ledger.CLUSTER_FILES` as committed at
  `afc29e8`. The played and partner clusters are taken from the present
  cluster files, not from the panel file: a panel records the cluster
  ids of its draw, and the listening joined two clusters (Relic's and
  Pathogen's), so without this a query of Pathogen found its own file as
  group (d). The check that no left-out file is detected uses the
  members recorded at the draw. Session 120's panels give each partner
  its own arm; the check follows it.
- **D2, a record of shared audio (04:24).** A group (d) detection "has a
  record" when session 86's pairs link the two clusters at any coverage
  (`work/s86/clusters/library-wide.json`; `nas_panel.relations` counts
  only coverage 0.40 and up as `measured`), or the ladder made 60 hits
  or more on the same file and query (session 96's class (ii)). Only
  detections without a record count as strangers. A title alone (a VIP,
  a remix, "Mix 1" and "Mix 3") is no record: the Marky & Bungle remix
  of Funktion stays a stranger although session 40's pairs show a 4 s
  alignment, since it covers 1.5% of the file and the detection spans
  18-21 s. This is the conservative reading: it can only raise the
  strongest stranger.
- **D3, the data (04:24).** Seen data only for steps 1-3: session 109's
  panel (version 1 and quota 40, chains, the ladder beside), session
  114's (version 1, chains, the ladder), session 120's (version 1 and
  quota 40 without the second pass: counted windows only, so floors
  other than 5 scaled hits cannot be read there), and session 108's
  classed sets (`work/s108/m.json`, both quotas, 262 tracks and NAS
  scale). Sessions 115 and 116 had not finished; their panels are not
  pooled. 262-track derivations use the classed sets; the shared
  panels' development halves come from session 105's protocol
  (`work/s105/stage1.json`), as in 0542.
- **D4, the room above the strongest stranger (04:27).** 0485's
  procedure, applied again: S = ceil(M x g), at least M + 2, where M is
  the strongest stranger on the clause's statistic over every seen set
  of that quota at NAS scale and g the relative jump the record showed
  when data were last added. Pooling tonight's panels into session
  108's sets moved version 1's T3 maximum from 33 (Deadlock) to 42
  (Risen against Sith): g = 42 / 33 = 1.273. Quota 40's maximum did not
  move (28 in both), which gives g = 1 and no room, so one g, the larger
  jump, serves both quotas. The exponential tail fit of the per-query
  maxima is reported beside, as a check, not as the rule.
- **D5, version 1 (04:27).** By D4 version 1's T3 clause would rise to
  ceil(42 x 1.273) = 54 and its A clause to ceil(42 x 1.273) = 54: the
  present union has less room than D4 asks for (42 against 44). A higher
  setting loses present answers, which the registration's second bar
  forbids, and tonight's base is quota 40. (Measured later in 0641:
  A54 alone loses 105 of the union's 2,219 seen present answers.) Version 1 keeps "A58 or
  T3-44" as the comparator; its thin margin is reported for session 119
  and the user. Not re-derived further.
- **D6, the choice on the curve (04:28).** Quota 40's derived setting is
  the lowest one D4 allows: A = ceil(31 x 1.273) = 40 (M on A: the
  Funktion remix, 31 scaled hits in 3 windows, q40 NAS sweeps) and T =
  ceil(28 x 1.273) = 36 (M on T3: the same pair, 28). A point above it is
  chosen only if the curve shows that the last step down names more
  relatives than it recovers answers on both the NAS panels and the
  shared panels; otherwise the derived point is taken, since each
  relative named on the shared panels (built to hold relatives) counts
  against a recovered damaged answer at least one for one.
  Written after the first curve (protocol-1, the union to A30) and
  before the finer one (protocol-2); both on seen data.
- **D7, the panel (04:31).** Conditions: control, high-pass at 1 kHz,
  clipping at 12 dB, beatmatched blends at 0 and -6 dB, pink noise at
  0 dB, all at -4%, and a clean play at +5% (`speed+5pct`): design
  `s122` in `nas_panel.py`, 7 queries per excerpt. Broadcast is left
  out: it lives on sessions 115's and 117's branches, and taking it
  would need a cherry-pick, a review and a build, while every other
  condition runs on master's build `s114-final`. One speed below 1 for
  the damage and one clean speed above keep the panel at 5,439 queries,
  so that both configurations finish before 07:00 on a shared machine.
  Sizes: present 150, absent 600, relatives 40 asked, 27 found.
- **D8, renders outside the slots (04:31).** The slots hold memory for
  NAS-scale searches; a render-only run held 0.38 GB (pilot) and
  0.76 GB (panel) at its peak, so it runs without a slot (`runfree` in
  `work/s122/run.sh`). Every search goes through `nas-slot.sh`. The pilot's first render failed on a NAS read
  ("Host is down", os error 112, 24 of 84 renders); the share answered
  again at once and the rerun rendered all 84.
- **D9, the pilot (04:34).** Seed 2229 from the plain ledger
  (`work/s114/ledger/ledger.json`): 6 present and 6 absent clusters of
  seen recordings, 84 queries, both configurations: it checks the
  pipeline end to end (renders, chains, `pool`, `registered`) and times
  a query. It does not size the panel for power: the panel is as large
  as the time allows, and the bars were set from 0641's seen rates.
- **D10, the first review (04:38-04:41).** Codex `gpt-6.2-sol` (high), on the
  scripts, the brief and 0640-0642 before the registration commit. Five
  findings, all taken: the registered scorer now checks the panel's
  SHA-256, the run rule, the full query list and the panel's `excluded`
  list, and refuses two configurations on different renders; B1
  compares chain by chain (one file can have two chains on a query);
  B1 is stated as the brief states it, any new group (d), with only the
  relatives arm's own draw-time relations sent to B4, and a failure of
  any bar, B4 included, leaves quota 40 on the union; the tail fit gives
  no level below its threshold, guards ties, and 0640 says it describes
  the pooled mix; 0640 names the Nocny Trans Vertical scan as Deadlock's
  source (the sweeps top at 32) and 0641 no longer says that A58 keeps
  the union's answers.
- **D11, tonight's other panels, read after the registration (05:05).**
  Sessions 116's (seed 2160, version 1 and quota 40) and 115's (seed
  2150, quota 40 with ordinary event points, the `base` chains) ended
  after 0642 was committed. They are pooled as a further seen check
  (`work/s122/pool-tonight.json`, outputs `work/s122/derive/*-tonight.txt`)
  and change nothing registered. Version 1's strangers there reach 40
  (Skari - One Love, two mixes, no record) and 37 (Vince Rollin - X
  Point found Combined Operations - Offensive). Quota 40's strongest
  stranger with no relation in its titles reaches 33 (DJ Sappo - War
  Declared found Sumone - Edge Of The Solar System, a -6 dB blend), and
  the union already makes confident three unrecorded pairs of related
  titles (Dead Limit's VIP and its halftime edit, 181.5; Mind Control's
  VIP and original). A40T36 there gains 204 present answers (131
  clusters) and adds 5 recorded group (d) pairs, 3 of them on present
  or absent arms.
- **D12, the numbers check (05:50).** Codex `gpt-6.2-sol` (high), on
  the documents against the saved outputs; the registered scorer
  reproduced all four bars and the order of registration and runs was
  confirmed. Findings taken: 5 relatives-arm recordings had been
  queried by sessions 116 and 120 tonight, so the panel holds 772 new
  recordings of 777 (B4 is +10 on the 22 new relatives clusters too);
  the damaged subtotal is 750 queries (360, 315, 376); the strongest
  unrecorded detections include pairs of one track by title (Ilk - The
  Heather's two mixes, 113 and 65.5; Dead Limit's VIP and edit, 181.5),
  so the margins are stated for pairs whose titles name no relation;
  0641 names the 2 absent group (c) queries (Blej's bootleg) and T3-43's
  10 answers without a stranger; A54 alone loses 4.7% of the union's
  answers; "chance" became "unresolved detections without a record",
  and the quota's growth is the matched pair's 1.14; D8's render memory
  and D10's time corrected; the CPU numbers left the notes. Kept: the
  prompt verbatim in this brief, which common.md asks for, with a
  correction note on 0482.

## The registration (written before any query of the panel is searched)

Experiment 0642 holds it: quota 40 under A40 or T3-36 against the union
on the same renders, bars B1-B4, panel seed 2220
(`work/s122/panels/s122-panel-seed-2220.json`, SHA-256
`9559ccee4e403fbad6417783bb879152e56d72508f70993c2cf6e704c8f1aec0`),
scored by `rule_after_listening.py registered` on the pool
`work/s122/pool-fresh.json`, run by `work/s122/panel.sh`.

## Running now

- 04:34-04:42: the pilot (`work/s122/pilot.sh`; logs
  `work/s122/logs/pilot-*.log`), done: 84 queries each, version 1
  2:54 and quota 40 4:52 (index builds included, shared machine);
  `pool` and `registered` ran through it.
- 04:37-05:01: the panel's renders, all 5,439 (`work/s122/render.sh`, tmux
  `s122-render`, log `work/s122/logs/panel-render.log`); then
  `work/s122/panel.sh` (tmux `s122-panel`, 05:01-05:39): version 1 and
  quota 40 at once through the slots, logs `panel-v1.log`,
  `panel-q40.log`, both ending `exit 0`; scored at 05:40 (0643).
  Renders deleted afterwards. Nothing runs now.
