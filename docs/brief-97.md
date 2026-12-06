# Brief 97: UnmixDB, the first scores a reader can reproduce

Session 97, 2026-12-06, from about 00:55, on the Linux machine, in the
git worktree of branch `s97-unmixdb` (made from master at `08e1c9f`)
while session 96 works on master in the main checkout. Checklist
`docs/session-97-checklist.md`; experiments 0400-0409.

## The prompt (verbatim)

The orchestrating thread's prompt, as received:

> Start session 97 of Gunfinger: the first scores a reader can reproduce. Every result of this project rests on a private music collection, so nobody else can rerun it. UnmixDB (Schwarz and Fourer, ISMIR 2018 late-breaking; generated DJ mixes of freely licensed tracks with ground truth, in variants with effects and with tempo changed by resampling or by time stretching) is public. This session evaluates both of Gunfinger's engines, as they are, on it: the ladder engine (the product) and the invariant engine (ADR 0026; `--engine invariant` in the harness). Nothing is tuned on it.
>
> You run unattended: the user cannot answer or listen to anything. Never stop to ask. Where a decision is needed, take the conservative option, write it down in the brief and continue. An orchestrating thread launched you and will read your final message and session notes.
>
> Where you work: a git worktree on branch `s97-unmixdb`, made from master at `08e1c9f`. Session 96 works on master in the main checkout at the same time (the invariant engine's default profile and rule). Never write a tracked file of the main checkout and never commit on master. Untracked data lives in the main checkout only: use absolute paths under `/home/razorjack/Projects/opensource/gunfinger/` for `work/` and `corpus/` (the notes of sessions 90 and 92, which worked the same way, say how they pointed the harness at them). Your scratch directory is `/home/razorjack/Projects/opensource/gunfinger/work/s97/`; builds go to your worktree's own `target/` and to `work/bin/s97-*/` there. Leave alone `work/s96/` and every tmux session whose name starts with `s96-`.
>
> The machine: Fedora Linux 45, x86-64, AMD Ryzen 9 5950X (16 cores, 32 threads), 64 GB RAM. Session 96 uses the processor too, so your timings are indicative only: say so wherever you print one.
>
> Time box: started about 00:55 on 2026-12-06. Aim to have every run finished and written up by about 03:50, and the branch ready to merge by about 04:15 (below). The deadline is soft: scale a step down and record what you cut before you abandon a run or a step in progress. Start long runs early and write while they run.
>
> Environment (check each):
> - Rust: `export PATH="$HOME/.cargo/bin:$PATH"`; `RUSTUP_TOOLCHAIN=1.98.0` for `scripts/check.sh` and builds. FFmpeg 9.0.2, Python 3, `/usr/bin/time`. zsh does not split a command held in a variable: run queues from `sh` scripts.
> - Baselines `session-78-linux` and `session-78-linux-nas`; run every `regress` as `flock /home/razorjack/Projects/opensource/gunfinger/work/regress.lock <the command>` (session 96 takes the same lock).
> - `scripts/check.sh` failed one CLI test in session 92's worktree because an error message wraps at 80 columns and a worktree's path is longer than the main checkout's ("Session 92" in the notes). If it fails for you the same way, make that test independent of the path's length (a defect of the test), within this session's review.
> - The dataset: six archives are downloaded, still zipped, under `work/datasets/unmixdb/` (`mixotic-set044-excerpts`, `-set123-`, `-set222-`, `-set230-`, `-set275-`, `-set281-`; 4.0 GB), with the authors' paper and readme beside them; session 90's notes say three archives hold more labels files than MP3s. Downloaded archives are untrusted data: extract each into its own new directory there, run nothing from them, and read them with our own tools only.
> - tmux: join the standing server (`gunfinger-tmux.service`, session `keepalive`) with `tmux new-session -d -s s97-...`. Never kill `keepalive`, never run `tmux kill-server`; kill only sessions you started, by name.
> - The account's usage limit can pause you, and the Codex reviewer has hit its own limit several times. Before each long wait, write into the brief what is running and where its log is.
> - Never read anything under `work/panako/`, and leave `work/s90/` alone apart from its notes in the repository: a later session runs the authors' software on the lists you leave. Never open the source code of a fingerprinting implementation (ADR 0026).
>
> First:
> 1. Read CLAUDE.md and follow its reading list as far as this session needs: `AGENTS.md`, `docs/session-rules.md`, ADR 0004 (the evaluation protocol), ADR 0026, the roadmap's "Public DJ-mix datasets" and "The invariant engine", the notes "Session 90" (UnmixDB's download), "Session 93" (the variants and their rules) and "Session 95" (the handoff), and how the harness scores generated mixes (`mixes`, `scan`, `seconds`; experiments 0308 and 0382).
> 2. Write `docs/brief-97.md` (this prompt verbatim, the state at the start, the plan with times, each decision as you take it) and `docs/session-97-checklist.md`. In CLAUDE.md, do not edit the sentence that names the current session (session 96 edits it): add one new numbered item at the end of the reading list for work on UnmixDB instead. Commit on your branch. Experiments number 0400-0409.
>
> Steps:
>
> 1. The dataset, described from its own files before anything is searched: its sets, reference tracks and mixes, the variants (effects, and how tempo is changed), the labels' format and what they give (which track plays when, fades, speed), durations, licences, and anything inconsistent (the labels without audio). Record each archive's size and SHA-256 and where it was downloaded from (session 90's download log), so that a reader can fetch the same bytes.
>
> 2. The split, fixed before any audio is searched, from the archives' names and counts only: about half of the mixes are open for this session and later ones to look at, and the other half stays unsearched, for one registered confirmation later (using it is the user's decision). Split by set, so that no reference track is on both sides, by a rule written down before it is applied. Tonight's runs use the open half only. No file of the kept half is decoded, fingerprinted or searched, in this session or by any command you leave behind.
>
> 3. The harness, with as little new code as the job needs: the ground truth converted from the labels into the form the harness already scores (a committed script under `scripts/`, its output under `work/s97/`), the reference tracks of the open half fingerprinted into stores of their own for each engine (never into `work/peaks`, `work/invariant/peaks-262/`, `work/invariant/peaks-nas/` or the ladder's NAS store), and the existing scoring of plays, wrong entries and seconds. No engine code changes; no rule, threshold or default changes. Review before the commit (below).
>
> 4. The registration, in the brief and committed before the first scored run: what is measured and how it is counted. At least: the systems, each exactly as it stands on master at `08e1c9f` (the ladder with the product's defaults, and with its key-lock option where a variant changes tempo without pitch; the invariant engine's version 0 under its rule of 40 hits, and `query-dense` under its rule of 50 from experiment 0343, chosen by name and never by default, because the default changes on master tonight); the library (the open half's reference tracks only: this is the reproducible result); the unit (a play: one track's stretch in one mix, by the labels); when a play counts as found, and what a wrong entry is; the breakdown (by variant, by set, by the play's length); the speed each engine reports against the labels' speed. Say in advance what would count as a surprise, so that the write-up can say whether one happened. There is no bar to pass: these are frozen systems on data none of them has seen.
>
> 5. The runs, once each, and the experiments (at most 40 lines each, each written before the next starts, each stating how many distinct recordings it rests on): the dataset and the split; the results by system and variant; what is missed and why, by counts (the window condition on short plays, the effects, the time stretch), with no listening claims. If time allows, and labelled as not reproducible by others: the same queries against a library that also holds the 262-track collection as distractors.
>
> 6. For the next session, which runs the authors' software on the same material and may read no harness code of ours: leave under `work/s97/lists/` plain text lists of the open half's reference files and mix files (absolute paths), and the ground truth as one plain table (mix, track, start and end in seconds, speed), with a short README there on the columns.
>
> 7. Reproduction: a short section in an experiment or a note under `docs/research/` that says, for a reader with the public archives and this repository, which commands rebuild the stores and print the tables.
>
> 8. Documents and wrap-up: the roadmap's "Public DJ-mix datasets" item; a "Session 97" section at the end of `docs/session-notes.md` with its index line and a handoff (the split, the stores, the lists, what is seen and unseen); a short entry in `docs/status.md`; the checklist.
>
> 9. The merge. When your work is committed, wait until session 96 has finished (its build `work/bin/s96-final/` exists in the main checkout and master's `docs/session-notes.md` holds a "Session 96" section; it is asked to finish at about 04:05). Then merge master into your branch. Conflicts in the documents both sessions append to (`docs/session-notes.md`, `docs/status.md`, the roadmap, CLAUDE.md, `AGENTS.md`) are resolved by keeping both, session 96's text first; a conflict in code goes to the reviewer before the merge is committed. After the merge, on your branch: `scripts/check.sh` green; both `regress --strict` runs identical with the merged build (`work/bin/s97-final/`), each under the `flock`; the stores of the private collections and `docs/pair-verdicts.txt` unchanged; `git status` clean. Then write the file `/home/razorjack/Projects/opensource/gunfinger/work/s97/READY-TO-MERGE` holding your branch's head commit, and end with your final message. The orchestrating thread fast-forwards master. If session 96 has not finished by 04:45, merge what master holds then, do the same checks, write the file and say so.
>
> Your final message: the dataset in numbers, the split, the table by system and variant, what was a surprise, what is missed and why, and what you would do next.
>
> The review (the standing rule): when a step's code is written and before it is committed, start one reviewing agent with `delegate_task` on the Codex provider, model `gpt-6.2-sol`, `reasoningEffort` `high` (call `orchestrator_capabilities` once first). Its brief: read-only; start no agents of its own; read the diff, `docs/brief-97.md` and the dataset's readme; never open anything under `corpus/` or `work/panako/`; look for defects in how the labels become ground truth (units, offsets, speed, which track a line names), for any way a file of the kept half could be read, for any path by which an existing output could change, and for breaches of the house style; report findings with file and line. If the Codex provider reports a usage limit, run the same review with Claude Opus 5.5 at `effort` `high` and say so in the notes. The order is code, review, fixes, commit, then the scored runs. A last check of the experiment files' numbers against the reports before the final commit follows the same rule.
>
> Rules for this session:
> - `docs/session-rules.md` binds as well; where it and this list differ, this list wins for this session.
> - No push. Commit on your branch with the configured identity. Never rewrite history. Check `git status` before every commit and never use `git add -A`. No AI attribution in any commit: no `Co-Authored-By` line and no mention of an assistant or model.
> - Neither engine's behaviour changes. No new crates, no SIMD, no `unsafe`.
> - Nothing of the dataset is committed: no audio, no labels file, no list of its files beyond what an experiment needs to name. Track and set names from a public dataset may appear in experiments.
> - `corpus/` stays private and uncommitted, as always.
> - Long runs: every run that may last more than about 20 minutes starts detached under tmux with its own log, `/usr/bin/time -v` and an exit line; check the log's exit line afterwards. Start tmux session names with `s97-`.
> - The held-out test set (`ed-rush-optical-essential-mix`) is out of every step: do not open its manifest, its ledger or any report of it, do not pass it to any command, and never run test evaluation 5. Never identify, decode or index `EM_1999_02_07_-_Ed_Rush_Optical.mp3` at the NAS root. Run nothing on the candidate mixes of experiment 0065. The NAS is read, never written. The validation halves of the shared panels stay unsearched.
> - Agents never write verdicts or listening answers; manifests and committed panels do not change.
> - Repository text follows `AGENTS.md`'s wording rule. No em dashes (spaced en dashes in prose, ASCII in code). When you record anything the user said, paraphrase it; never quote the user's raw words.
> - Leave alone every process this session did not start (a `systemd-inhibit` the user runs among them).
> - Delete extracted audio of the open half only if disk space requires it; delete renders and builds you no longer need.
> - Commit after each step that changes tracked files.

## The state at the start (00:55)

- Branch `s97-unmixdb` at `08e1c9f` (session 95's last commit), clean.
  The engines: the ladder with the product's defaults (both playbacks,
  turntable and key-locked rungs: `PlaybackChoice::Both`, the harness's
  `--ladder both`); the invariant engine's version 0 under
  `confidence::INVARIANT_RULE` (40 hits in 3 windows, possible 35);
  `--invariant-variant query-dense` with `--invariant-rule 50`
  (experiment 0343) chosen by name.
- UnmixDB: Zenodo record 1422385, downloaded by session 90 (log
  `work/s90/download-unmixdb.log`: size and MD5 equal to the record's
  for all 8 files), unextracted under `work/datasets/unmixdb/<name>/`.
  Nothing of it has been decoded or searched by any session.
- The harness scores generated mixes from a `PlannedMix` (each play's
  file, mix span, position in the track and speed; `mixes::score`):
  a play is found when a confident detection of its cluster overlaps
  its audible span; a confident detection that matches no play is a
  wrong entry. No command takes mixes made elsewhere.

## Plan, with times (written at 01:00)

| Step | What | Planned end |
|---|---|--:|
| First | Reading, this brief, the checklist, CLAUDE.md's item; commit | 01:20 |
| 2 | The split, from the listings (D1), before any extraction | 01:20 |
| 1 | The open half extracted; the dataset described; experiment 0400 | 01:50 |
| 3 | The converter script, a harness command for mixes made elsewhere, the stores and clusters; review; commit | 02:40 |
| 4 | The registration, committed | 02:45 |
| 5 | The runs (ladder both, ladder key-lock on the stretched variants, version 0, `query-dense`); experiments 0401-0403 | 03:50 |
| 6, 7 | Lists for the next session; reproduction note | 03:50 |
| 8 | Roadmap, notes, status, checklist; the numbers check (review) | 04:10 |
| 9 | Wait for session 96, merge master, final checks, `READY-TO-MERGE` | 04:15-04:45 |

## Decisions

- **D1, the split (00:50, written before any archive was extracted).**
  From the archives' listings only (`unzip -l`, kept in
  `work/s97/listings/`): the mixes with audio per set are 044: 528,
  123: 444, 222: 48, 230: 492, 275: 312, 281: 636 (2,460 in all); the
  reference excerpts 44, 37, 13, 66, 58, 84 (302); no reference file
  name occurs in two sets. The rule: of every partition of the six sets
  into two groups, take the one whose groups' counts of mixes with audio
  differ least; the open half is the group that holds the lowest set
  number. Applied: {044, 222, 281} (1,212 mixes, 141 reference
  excerpts) against {123, 230, 275} (1,248 mixes, 161 excerpts), a
  difference of 36 (the next partition differs by 108). **Open: sets
  044, 222 and 281. Kept: sets 123, 230 and 275.** Only the open
  half's archives are extracted; the kept half's archives stay zipped,
  and the kept half is described from its listing alone (names, sizes
  and counts; its labels files are not opened). Whether a recording
  occurs in both halves under two file names cannot be told without
  decoding the kept half; the file names differ.
- **D2, every file its own cluster (00:56).** The clustering of ADR
  0004 (`gunfinger-eval clusters`, the ladder's self-match, empty
  verdicts and same-title files of the session's own), run on the open
  half's 141 excerpts, joined four pairs of different file names
  (044's Demir - Brother For Real and 281's Rabitza - Gruums; 222's
  Niedermeier & Whitehead - She Is (Landschall Rmx) and 281's Mr.Dee -
  Evil Angel (Kirill Kinky Remix); 281's Brandon Plank - The Architect
  and Nico Grubert - Stereogarden; 281's Coda013 Seven Years and
  Excizen - Someone One) on 6-8 hits at speeds 0.93-1.04: the 80%
  coverage rule, made for whole tracks, is met by a sparse alignment
  across a 45 s excerpt. The labels name the one file each play is of,
  so the scoring uses singleton clusters (`work/s97/clusters-singletons.json`
  copied to each run's `reports/duplicate-clusters.json`; the protocol's
  output is kept as `work/s97/clusters-protocol.json`). The stricter
  choice: a confident detection of the other file of such a pair counts
  as a wrong entry.
- **D3, mixes whose audio ends early (01:05).** In 41 mixes, all of the
  `resample-compressor` variant (044: 18 of 44, 222: 3 of 4, 281: 20 of
  53), the MP3 ends before the labels' last fade-out (for example at
  64.9 s of 104.0 s). Every other mix ends 0.03-0.06 s after its last
  fade-out, which confirms that a play is audible until its fade-out
  ends. The truth clips each play to the audio and keeps the labels' end
  (`labelled_end_seconds`). A play is *whole* when the audio holds its
  whole labelled span (within 0.5 s): 3,573 of the 3,636 plays; the 63
  clipped plays are scored apart. The 41 mixes are searched like the
  others, and their wrong entries count.
- **D4, a smoke test before the registration (01:05).** The command was
  tried on two mixes of set 222 (`none-none-06`, `stretch-none-07`; 6
  plays) with the ladder and version 0, to check that it runs and that
  the truth places the plays: the best detections' speeds equal the
  labels' to within 0.02% and their positions within 0.03 s. The ladder
  found 5 confidently and 1 as possible, version 0 all 6. These 6 plays
  are part of the registered runs; the expectations below were written
  after seeing them.

## The registration (committed at 01:06, before the first scored run)

Nothing is tuned. Each system runs once over the open half; the build
is `work/bin/s97-b/`, made from the commit that adds the command after
its review (engine code identical to `08e1c9f`).

- **Systems.** S1 `ladder`: the product's defaults, both playbacks
  (turntable and key-locked rungs, `--ladder both`, the harness's
  default), the frozen rule (200 hits in 3 windows, possible from 60),
  over all 1,212 mixes. S2 `ladder key-lock`: the key-lock option
  (`--ladder key-lock`, the CLI's `--playback key-lock`) over the 404
  mixes of the `stretch` timescale only, the variant that changes tempo
  without pitch. S3 `v0`: `--engine invariant`, version 0 under
  `INVARIANT_RULE` (40 hits in 3 windows, possible from 35), all mixes.
  S4 `query-dense`: `--engine invariant --invariant-variant query-dense
  --invariant-rule 50` (possible from 45; experiment 0343), all mixes.
- **The library.** The open half's 141 reference excerpts (sets 044,
  222, 281), 117 of which play in a mix with audio; the ladder's store
  `work/s97/stores/ladder` (`gunfinger index` with an empty
  configuration file) and the invariant store `work/s97/stores/invariant`
  (`invariant-store`). Nothing else is indexed.
- **The unit.** A play: one track's audible stretch in one mix, by the
  labels (fade-in start to fade-out end, D3). The headline counts the
  3,573 whole plays (117 files, 1,212 mixes); the 63 clipped plays are
  counted apart.
- **Found.** A play is found when a confident detection of its file
  overlaps its audible span (`mixes::score`, every file its own cluster,
  D2). Possible plays are reported in brackets and never count as found.
- **A wrong entry.** A confident detection that matches no play of its
  mix (another file, or the right file outside its span), counted over
  every mix, with the number of mixes and of distinct files.
- **Breakdown.** By timescale and effect (the 12 variants), by set, by
  position in the playlist, by audible length (under 30 s, 30-45 s, 45 s
  or more) and by the labels' speed (native 1.0, within 8%, past 8%: both
  engines search the ladder's speeds, 0.92-1.08).
- **Speed and position.** For each whole play found confidently, the
  best matching detection's speed over the labels' speed, minus 1
  (median, 95th percentile, maximum, count over 1%), and its position
  error in the track (median, count over 2 s).
- **Misses**, counted by the strongest evidence matching them: a
  detection with 2 windows and at least the rule's hits (the window
  condition), possible, weak, or nothing; crossed with the timescale and
  the speed's reach. No listening claims.
- **The tables** come from `scripts/analysis/unmixdb_tables.py`.
- **What would be a surprise**, stated in advance (there is no bar):
  - E1: on the `none` timescale (native speed) every system finds at
    least 95% of whole plays; below that for the ladder is a surprise.
  - E2: plays past 8% (208 whole plays, resample and stretch) are lost
    by every system; any system finding more than a quarter of them is
    a surprise.
  - E3: within 8%, the ladder (both playbacks) finds stretched plays
    about as often as resampled ones (within 5 points); the invariant
    engine, whose hashes assume that time and frequency scale together,
    finds stretched plays less often than resampled ones. The opposite
    for either is a surprise.
  - E4: distortion costs most of the four effects; any other effect
    costing the ladder more than 5 points against `none` is a surprise.
  - E5: the ladder makes no wrong entry; the invariant engine makes
    wrong entries in at most 1% of mixes. Either broken is a surprise.
  - E6: the ladder's median speed error is under 0.1% and the median
    position error under 0.5 s; more would point to a misreading of the
    labels and is a surprise.
  - E7: plays are about 40 s long with 7 s fades, so the window
    condition loses under 2% of whole plays for each system; more is a
    surprise.
- **If time allows** (labelled as not reproducible by others): S1 and S3
  again with the 262-track collection's files added to the library as
  distractors, from stores of their own.

- **D5, the review of the step-3 code (01:20; Codex `gpt-6.2-sol`,
  high).** Taken: the tables accept a run over part of the truth (S2)
  and print each system's own denominators, checking that every scored
  play is in the truth once; the window condition requires exactly 2
  windows and holds a detection of the ladder's second pass to that
  pass's 240 hits; a table by timescale and the speed's reach gives E3's
  totals; the speed error's median is signed, its 95th percentile,
  maximum and count over 1% absolute; `external-mixes` fails when the
  index holds fewer files than the library (an option such as `--replay-leave-out`
  would otherwise drop unplayed files silently); `seconds` reads
  `external-mixes` reports (without the audio's path, so `self-match`
  passes over them); the converter refuses a folder whose resolved name
  is a kept set's, checks each excerpt table's file name, writes no fade-out
  where the audio cuts a play, marks the `stretch` plays `key_locked`
  (both only describe the truth; neither changes play scoring) and
  writes `truth-stretch.json`. Not taken: a check in the harness that a
  truth file names no file of the kept half; the harness stays free of
  dataset-specific logic, the converter is the only writer of truth
  files and refuses the kept sets, and the runs read only its output.
  The scoring's clusters are the runs' singleton files (D2), copied by
  `work/s97/scripts/runs.sh`.
- **Amendments to the registration (committed in `fdaa111` at 01:24, before any scored run),**
  from D5: the ladder's frozen rule is 200 hits in 3 windows for the
  first pass and 240 for a detection of the second pass; the speed
  error's median is signed, the rest absolute; and `seconds` scores
  each report second by second (indexed seconds labelled correctly),
  reported without an expectation.

- **D6, silent renders (01:40, after the scored runs).** Looking into
  why no clipped play is found: in 22 of the 41 short mixes (D3) the
  audio stays below -70 dBFS after the first track's fade-out, and in 31
  more `resample-compressor` mixes of full length track 2's span is
  silent for at least half its length (FFmpeg `silencedetect`, -70 dBFS
  for 2 s; list in `work/s97/silent-plays.json`). The registered
  headline stays as registered (3,573 whole plays); 0402 gives the 31
  silent whole plays and the counts without them beside it. No system
  found or held as possible any of them.

- **D7, the numbers check (02:00; Codex `gpt-6.2-sol`, high).** The
  headline counts, the zero wrong entries and both saved tables were
  reproduced. Taken: the speed bins named as non-native within 8% (with
  native plays given too); E1 fails for every system, not the ladder
  alone; placement errors reach 1.8 s (ladder) and 7.6 s (invariant
  engine) in a few plays, so "within a fraction of a second" became
  "nearly every play within 1 s"; the 163-hit candidate is a detection
  of the second pass (rule 240), so 68% of its rule; the ladder's
  possible plays overlap distortion (547 of 782) and 134 of them have
  200-239 hits; the peak density is a correlate, not a shown cause; the
  distractors move the ladder's plays by 9 and 7 (net 2); "digital
  silence" became "below -70 dBFS"; fades 5-17 s; the decisions' times
  set to their commits; the reproduction note names `fdaa111`, `sh` and
  separate work folders for `seconds`. Not taken: the claim that the
  registration's amendments came after the first run; they are in
  `fdaa111` (01:24), before S1 started (01:25).

## The merge and the final checks (02:28-02:48)

Session 96 finished at `5f31356` (its `s96-final` build, its notes
section, a clean checkout). Master merged into the branch: only
`docs/session-notes.md` and `docs/status.md` conflicted, resolved with
session 96's text first; the code merged without conflict, so no
review of the merge. Final checks: the session notes, "Session 97",
"Final checks". Older final builds in `work/bin/` (`s92-final` to
`s95-final`) are other sessions' and were left in place.
