# Brief 99: Panako 2.1 on UnmixDB's open half, as an outside benchmark

Session 99, 2026-12-06, from about 02:52, on the Linux machine, in the
git worktree of branch `s99-panako-unmixdb` (made from master at
`0de1eff`) while session 98 works on master in the main checkout.
Checklist `docs/session-99-checklist.md`; experiments 0420-0429. A
benchmark session under ADR 0026 and `docs/session-rules.md` ("The
invariant engine"): Panako runs unmodified, no engine code is written,
nothing of Panako or of the dataset is committed.

## Read after every compaction

This brief (the registration and the decisions), the checklist, the
notes "Session 97" and "Session 90", experiments 0310-0313 and
0400-0403, `work/s97/lists/README.txt`. Scratch: `work/s99/` in the
main checkout (`run/` the jar, its configuration and launcher;
`db/` the stores; `out/` Panako's raw output; `logs/`; `scripts/`;
`scores/`).

## The prompt (verbatim)

The orchestrating thread's prompt, as received:

> Start session 99 of Gunfinger: the authors' software, Panako 2.1, unmodified, on the public dataset UnmixDB, beside the two engines session 97 measured there tonight. It is a benchmark session in the sense of ADR 0026 and `docs/session-rules.md` ("The invariant engine"): you run Panako as an outside benchmark, you may read what you need to run it and to read its output, you write no engine code, and nothing of Panako is committed. Session 90 did the same on the private collection (`docs/brief-90.md`, notes "Session 90", experiments 0310-0313): follow its way of working.
>
> What session 97 left (notes "Session 97", experiments 0400-0403, `docs/research/2026-12-06-unmixdb-reproduction.md`): UnmixDB's open half is sets 044, 222 and 281: 1,212 mixes of 3 excerpts each, 141 reference excerpts, in 12 variants (tempo native, resampled or stretched, crossed with no effect, bass boost, compression and distortion). The other half (sets 123, 230 and 275) is kept unsearched: never extract, decode or search it. On 3,573 whole plays the ladder engine found 2,368, the invariant engine's version 0 found 2,796 and `query-dense` 2,789, with no confident wrong entry by any system. Plain lists for you are in `/home/razorjack/Projects/opensource/gunfinger/work/s97/lists/`: `references.txt`, `mixes.txt`, `truth.tsv` and a README on the columns.
>
> You run unattended: the user cannot answer or listen to anything. Never stop to ask. Where a decision is needed, take the conservative option, write it down in the brief and continue. An orchestrating thread launched you and will read your final message and session notes.
>
> Where you work: a git worktree on branch `s99-panako-unmixdb`, made from master at `0de1eff`. Session 98 works on master in the main checkout at the same time (the invariant engine's reference density). Never write a tracked file of the main checkout and never commit on master. Untracked data lives in the main checkout only: use absolute paths under `/home/razorjack/Projects/opensource/gunfinger/work/`. Your scratch directory is `/home/razorjack/Projects/opensource/gunfinger/work/s99/` (Panako's databases, logs, outputs). Leave alone `work/s98/`, `work/s96/`, the invariant and ladder stores, and every tmux session whose name starts with `s98-`.
>
> The machine: Fedora Linux 45, x86-64, AMD Ryzen 9 5950X (16 cores, 32 threads), 64 GB RAM. Session 98 uses the processor and memory too (NAS-scale indexes of a few gigabytes): use at most about half the threads for Panako's runs, and treat every timing as indicative only.
>
> Time box: started about 03:00 on 2026-12-06. Aim to have the runs finished and written up by about 06:00. The deadline is soft: scale a step down (fewer settings before fewer mixes; never a subset chosen after looking at results) and record what you cut before you abandon a run or a step in progress. Start long runs early and write while they run.
>
> Environment (check each):
> - Panako: the clone and its build from session 90 are under `work/panako/` (commit `f1248f7`), Java 11 at `/usr/lib/jvm/temurin-11-jdk` (the default `java` is 25 and stays so), session 90's scripts and logs under `work/s90/` (read them; `sh work/s90/scripts/run.sh` and the notes say how it stored and queried, how it kept Panako's files out of the home directory with `-Djava.util.prefs.userRoot`, and which settings it passed). Nothing is installed and nothing is written to the home directory outside `work/`. Session 90 found that Panako's answers vary between runs by a few queries: measure that here too.
> - FFmpeg 9.0.2, Python 3, `/usr/bin/time`. zsh does not split a command held in a variable: run queues from `sh` scripts.
> - tmux: join the standing server (`gunfinger-tmux.service`, session `keepalive`) with `tmux new-session -d -s s99-...`. Never kill `keepalive`, never run `tmux kill-server`; kill only sessions you started, by name.
> - The account's usage limit can pause you, and the Codex reviewer has hit its own limit several times. Before each long wait, write into the brief what is running and where its log is.
>
> First:
> 1. Read CLAUDE.md and follow its reading list as far as this session needs: `AGENTS.md` (the wording rule, the documents' layout), `docs/session-rules.md`, ADR 0026, `docs/brief-90.md` and the notes "Session 90", experiments 0310-0313 and 0400-0403, the notes "Session 97", the reproduction note.
> 2. Write `docs/brief-99.md` (this prompt verbatim, the state at the start, the plan with times, each decision as you take it) and `docs/session-99-checklist.md`. In CLAUDE.md, do not edit the sentence that names the current session (session 98 edits it): extend the reading list's item on UnmixDB instead. Commit on your branch. Experiments number 0420-0429.
>
> Steps:
>
> 1. The registration, in the brief and committed before any mix is queried:
>    - The settings, each fixed elsewhere and none tuned here: Panako's defaults, and T', the settings session 90 tuned on sweep seed 2026 of the private collection (0310-0311). The acceptance threshold on its match count as session 90 used it, stated; if the two papers or Panako's documentation name a threshold, say which. Nothing is tuned on UnmixDB: if a setting must be chosen that session 90 did not need (how a mix of several minutes is queried: whole, or in windows, by which of Panako's own commands), choose it from Panako's documentation and from a check on mixes of the private development material session 90 already used or on a handful of UnmixDB's reference excerpts queried against themselves, never from the scored mixes, and write the reason.
>    - The counting, as close to experiment 0401's as Panako's output allows, with every difference named: the library (the 141 reference excerpts), the unit (a whole play by `truth.tsv`), when a play counts as found (the right excerpt reported for mix time inside the play), what a wrong entry is (an excerpt reported where the truth has another or none), the breakdown by variant, and the speed Panako reports against the truth's.
>    - What would count as a surprise, said in advance, from session 90's results (55-69% of sweep queries at T') and session 97's.
>
> 2. The runs: store the 141 references once per setting; query the 1,212 mixes under each setting once; repeat one setting's queries on a fixed sample chosen before the first run (for example every tenth mix of the list) to measure the variation between runs. Keep Panako's raw output under `work/s99/`.
>
> 3. Scoring by a script of yours (Python, committed under `scripts/analysis/`, with a test of its arithmetic on a small made-up input) that reads Panako's output and `truth.tsv` only. Review before the commit (below); the scored tables are produced after it.
>
> 4. Experiments, at most 40 lines each, each written before the next starts, each stating how many distinct recordings it rests on: the registration and setup; the table by setting and variant beside 0401's three columns; what Panako misses and where it differs from our invariant engine, which implements the same papers (by counts: the effects, the stretch, speeds past 8%, short plays), with no claim about causes inside Panako's code beyond what its output and documentation show.
>
> 5. Reproduction: extend `docs/research/2026-12-06-unmixdb-reproduction.md` with what a reader needs to rerun this (Panako's commit, Java version, the settings, the commands), without committing anything of Panako.
>
> 6. Documents and wrap-up: the roadmap's "Public DJ-mix datasets" item and the invariant engine's item where it names the benchmark; a "Session 99" section at the end of `docs/session-notes.md` with its index line and a handoff; a short entry in `docs/status.md`; the checklist. `scripts/check.sh` green on your branch (it changes no Rust code, so the regressions are not needed unless you touched the crates; say which holds); `git status` clean. Then write the file `/home/razorjack/Projects/opensource/gunfinger/work/s99/WORK-DONE` holding your branch's head commit, and end with your final message. Do not merge master yourself: the orchestrating thread will send you a message when master is at rest, asking you to merge master into your branch and repeat the check.
>
> Your final message: the settings, the table by setting and variant beside session 97's, the variation between runs, the surprises, and what you would do next.
>
> The review (the standing rule): when the scoring script is written and before it is committed, start one reviewing agent with `delegate_task` on the Codex provider, model `gpt-6.2-sol`, `reasoningEffort` `high` (call `orchestrator_capabilities` once first). Its brief: read-only; start no agents of its own; read the diff, `docs/brief-99.md`, the lists' README and samples of Panako's raw output under `work/s99/`; never open anything under `corpus/` or `work/panako/`; look for defects in how Panako's output becomes found plays and wrong entries (time units, which column is the query's time and which the reference's, the acceptance threshold, double counting), for any difference from experiment 0401's counting that the registration does not name, for any way the kept half could be read, and for breaches of the house style; report findings with file and line. If the Codex provider reports a usage limit, run the same review with Claude Opus 5.5 at `effort` `high` and say so in the notes. A last check of the experiment files' numbers against the script's output before the final commit follows the same rule.
>
> Rules for this session:
> - `docs/session-rules.md` binds as well; where it and this list differ, this list wins for this session.
> - No push. Commit on your branch with the configured identity. Never rewrite history. Check `git status` before every commit and never use `git add -A`. No AI attribution in any commit: no `Co-Authored-By` line and no mention of an assistant or model.
> - You write no code in `crates/` and change neither engine. Nothing of Panako (source, build, configuration files, databases) and nothing of the dataset (audio, labels) is committed. Settings may be named by their documented keys and values.
> - Panako runs unmodified: no patch, no rebuild with changes.
> - `corpus/` stays private and uncommitted.
> - Long runs: every run that may last more than about 20 minutes starts detached under tmux with its own log, `/usr/bin/time -v` and an exit line; check the log's exit line afterwards. Start tmux session names with `s99-`.
> - The held-out test set (`ed-rush-optical-essential-mix`) is out of every step: do not open its manifest, its ledger or any report of it, do not pass it to any command. Never identify, decode or index `EM_1999_02_07_-_Ed_Rush_Optical.mp3` at the NAS root. Run nothing on the candidate mixes of experiment 0065. The NAS is read, never written.
> - Agents never write verdicts or listening answers; manifests and committed panels do not change.
> - Repository text follows `AGENTS.md`'s wording rule. No em dashes (spaced en dashes in prose, ASCII in code). When you record anything the user said, paraphrase it; never quote the user's raw words.
> - Leave alone every process this session did not start (a `systemd-inhibit` the user runs among them).
> - Commit after each step that changes tracked files.

## State at the start (02:52-03:00)

- `git status` clean at `0de1eff` on `s99-panako-unmixdb`. Experiments
  up to 0403 exist; this session numbers 0420-0429.
- Panako: the clone at `f1248f7a35a06af449f02f7df33c4cfdc1aeedc1`, its
  jar `panako-2.1-all.jar` (SHA-256 `d293c382f592ed19...`) as session
  90 built it; Temurin 11.0.33.1 at `/usr/lib/jvm/temurin-11-jdk`;
  FFmpeg 9.0.2. `~/.panako` does not exist (checked again after the
  stores). `work/s99/` did not exist.
- The lists from session 97: 141 references, 1,212 mixes, 3,636 rows
  of `truth.tsv`.
- The machine: load average 0.9 at 02:54, rising to 22-31 by 02:57
  while session 98 ran (tmux `s98-start`); 47 GB of memory available.

## Plan, with times (written at 03:00)

| Step | What | Planned end |
|---|---|--:|
| 0 | reading; the run folder; stores; the self-check on 3 references; brief, checklist, registration; commit | 03:25 |
| 2 | both settings over the 1,212 mixes, 6 workers each, under tmux; then the repeats on the fixed sample | 04:00 |
| 3 | the scoring script and its test, written while the runs go; review (Codex); fixes; commit | 04:25 |
| 4 | the scored tables; experiments 0420, 0421, 0422 | 05:15 |
| 5 | the reproduction note | 05:25 |
| 6 | roadmap, notes, status, checklist; numbers check (Codex); `scripts/check.sh`; `WORK-DONE` | 06:00 |

## Decisions

- **D1, the run folder (02:54).** Panako runs from `work/s99/run/`: a
  copy of session 90's jar (byte-identical to the clone's build), the
  configuration file beside it (session 90's, which is Panako's
  documented `resources/defaults/config.properties` with
  `STRATEGY=PANAKO` and its folders moved under `work/s99/db/`; `panako
  config` confirms Panako reads it), and a launcher as session 90's D3
  (Temurin 11, the startup script's `--add-opens`, `-Xms256m
  -Xmx256m`, `-XX:+ExitOnOutOfMemoryError`, Java's preferences and
  temporary files under `work/s99/`). Every call also passes
  `STRATEGY=PANAKO` and its own `PANAKO_LMDB_FOLDER` and
  `PANAKO_CACHE_FOLDER`. Queries name an empty cache folder of their
  own (`db/cache-queries-empty`), as session 90's D6. Script
  `work/s99/scripts/run.sh` (stages `store`, `stats`, `query`,
  `monitor`).
- **D2, the stores (02:55-02:58), and what they showed.** The 141
  references were stored twice, once per setting, at the same time
  (`db/refs-defaults` with the defaults; `db/refs-tprime` with T''s
  keys on the command line, which change no extraction key), each on
  one processor, while the load average rose from 1.2 to 22-31. Both hold 141
  files, but they differ: 127,796 prints and 6,187.9 s of audio
  against 122,634 prints and 6,177.5 s, and 5 files report other
  durations (one 43 s in one store and 36 s in the other). FFprobe
  gives 6,501.5 s for the 141 files, so both stores record about 5%
  less audio than the files hold. The same files under the same
  extraction settings thus give different stores. This is a
  measurement of Panako's variation between runs at the store step;
  its cause is not traced (that would mean reading Panako's code).
  As registered below, each setting queries its own store, and the
  repeats separate the two sources of variation.
- **D3, how a mix is queried (03:00).** Session 90 queried every mix
  (the three development mixes and the generated mixes) with Panako's
  `monitor` command at its defaults, one mix per call; Panako's README
  describes `monitor` as the command that cuts long audio into parts
  and queries each, and the configuration's `MONITOR_STEP_SIZE=10` and
  `MONITOR_OVERLAP=5` make windows of 10 s every 5 s. So each UnmixDB
  mix is queried whole with `monitor`, one Java process per mix, at
  `AVAILABLE_PROCESSORS=1` (the configuration's value). Nothing was
  chosen from a scored mix. The self-check on 3 reference excerpts
  monitored against `db/refs-defaults` (`out/selfcheck-monitor/`)
  confirmed the time convention session 90's scorer uses: a window is
  named `<path>-<start>_<stop>`, its query times lie within the window
  (0.9-1.5 s to 7.5-8.1 s), and its match times are the window's start
  plus the query time at speed 1. It also showed that Panako finds no
  match for some windows of a file queried against itself (2 of 8
  windows of one excerpt and 3 of 8 of another; the third excerpt
  matched in all 8). A no-match window prints a line with `null` and
  score -1.

- **D4, one copy of the store per worker (03:02-03:04).** The first
  start of the main runs (03:02, 6 workers per setting sharing one
  LMDB folder per setting) failed: 439 of the 471 `monitor` calls it started
  ended with LMDB's `ReadersFullException` ("Environment maxreaders
  reached"), so concurrent processes on one store exhaust its table of
  readers (20 ended `exit 0`, 12 were cut short). The run was stopped
  after about 90 s (03:02:26-03:03:57) and its outputs set
  aside unscored (`work/s99/failed-readers/`). Each worker now reads
  its own copy of its setting's store (`db/refs-defaults-wK`,
  `db/refs-tprime-wK`, K = 0-5: `data.mdb` copied, SHA-256 equal to the
  original's, `panako stats` of a copy equal to the original's), and
  calls within a worker run one after another, as session 90's did.
  This changes no setting and no input. Restarted at 03:04 in tmux
  `s99-runs`, log `work/s99/logs/main.log` (the queue
  `work/s99/scripts/main.sh`: the main runs, then R1 and R2 against the
  same copies); per-mix logs `work/s99/logs/<run>/`, outputs
  `work/s99/out/<run>/`.

## The registration (written 02:58-03:02, committed at 03:02:16, before any mix is queried)

Nothing is tuned on UnmixDB. Each setting queries the 1,212 mixes
once; the scoring script is reviewed and committed before the scored
tables are made.

### The settings

- **Defaults** (D): Panako 2.1's documented configuration with
  `STRATEGY=PANAKO`, store `db/refs-defaults`. Among them
  `PANAKO_MIN_HITS_UNFILTERED=10`, `PANAKO_MIN_HITS_FILTERED=5`,
  `PANAKO_MIN_SEC_WITH_MATCH=0.2`, `PANAKO_MIN_MATCH_DURATION=3`,
  `PANAKO_HIT_PART_DIVIDER=5`, `PANAKO_QUERY_RANGE=2`, the time and
  frequency factors 0.8-1.2, `MONITOR_STEP_SIZE=10`,
  `MONITOR_OVERLAP=5`.
- **T'**: session 90's tuned settings (0311, chosen on sweep seed 2026
  of the private collection): the defaults with
  `PANAKO_HIT_PART_DIVIDER=3` and `PANAKO_MIN_SEC_WITH_MATCH=0`, the
  default extraction, store `db/refs-tprime`. T (T' plus
  `PANAKO_QUERY_RANGE=4`) is not run: session 90's registered path
  ended at T'.
- **The threshold.** Session 90 counted an answer at a score (Panako's
  "match score", the number of matching fingerprints) of at least 13
  for both the defaults and T' (S* = 13, frozen in 0150 and 0311), and
  every printed answer beside it. Here the headline counts detections
  scoring at least **13**; every printed answer (Panako's own
  acceptance, the `PANAKO_MIN_*` keys above) is reported beside. The
  papers: Six & Leman (2014, §2.3, step 5) remove identifiers whose
  count of matches is below "a certain threshold" and say three or
  four suffices; Six (2021) names no number. Panako's documentation
  names its acceptance keys (the configuration file's comments: at
  least `MIN_HITS_UNFILTERED` matching and `MIN_HITS_FILTERED` aligned
  fingerprints) and no score threshold.
- **The query** (D3): `monitor` on each whole mix, 10 s windows every
  5 s, one process per mix, each setting with its own store, the
  query cache empty.

### The counting (after 0401, with each difference named)

- **Library**: the 141 reference excerpts (`references.txt`), each its
  own cluster (0401's D2).
- **Unit**: a play by `truth.tsv`; the headline counts the 3,573 whole
  plays (`end_seconds` equal to `labelled_end_seconds`) of 117
  excerpts in 1,212 mixes; the 63 clipped plays are counted apart.
- **A detection**: a result line of a mix's `monitor` output that
  names a reference and scores at least the threshold. Its mix span is
  the window's start plus the line's query start and stop. The line's
  match start and stop are reference times.
- **Found**: a whole play is found when a detection names its
  reference and the detection's mix span overlaps the play's audible
  span (`start_seconds` to `end_seconds`; strict overlap), as 0401's
  `mixes::score`.
- **A wrong entry**: a detection that overlaps no play of its
  reference in its mix (another excerpt, or the right one outside its
  span), counted as detections, as mixes with at least one, and as
  distinct references.
- **Differences from 0401, named.** (1) Panako's detections are
  single 10 s windows (their matched span about 7 s); the engines'
  are chains of windows under a rule of hits in 3 windows, so 0401's
  window condition has no counterpart and counts of wrong detections
  are not comparable (mixes with a wrong entry are). (2) Panako has one
  level: no possible plays; in their place, the plays whose right
  reference prints only below 13 are reported. (3) The threshold is a
  score per window, not hits over a chain. (4) A detection's speed
  comes from one window's matched spans, not a fitted chain. (5)
  Panako's output and `truth.tsv` are the only inputs (0401's tables
  read the harness's reports).
- **Breakdown**: by timescale and effect (the 12 variants), by set, by
  position in the playlist, by audible length (under 30 s, 30-45 s, 45
  s or more) and by the truth's speed (native: exactly 1.0; within 8%;
  past 8%), and, beyond 0401, past 8% split at Panako's documented
  factor range (0.8-1.2).
- **Speed and position**: for each whole play found, the best matching
  detection (the highest score; the earliest on a tie). Its speed is
  the ratio of its matched spans, reference over query (0130's
  amendment A1, as session 90); reported as speed over the truth's
  speed minus 1 (signed median, 95th percentile and maximum of the
  absolute value, count over 1%), with Panako's printed time and
  frequency factors beside, by timescale. Its position error is its
  match start minus the reference position the truth gives at the
  detection's mix start (median, count over 2 s).
- **Misses**: by the strongest evidence at every printed answer: the
  right reference printed below 13 overlapping the play (weak), or not
  printed at all (nothing); by variant and speed.
- **Completeness**: every mix's log ends `exit 0` and its output holds
  a line for every window up to the mix's end; a mix that fails either
  is listed and run again before scoring, from the same command.

### The variation between runs (the sample fixed now)

The sample is every tenth mix of `mixes.txt`: lines 1, 11, 21, ...,
1211 (122 mixes). After the main runs, the defaults' queries of the
sample run again twice: **R1** against the same store
(`db/refs-defaults`: the query's variation alone) and **R2** against
the second store (`db/refs-tprime`, whose extraction settings equal the
defaults': the store's variation with it). Each is compared with the
main run on the same 122 mixes: whole plays found at 13, wrong entries,
and the number of mixes whose output lines differ.

### What would count as a surprise (said now)

From session 90 (T' recalled 55-69% of 30 s sweep queries at speeds up
to 8%, at 0% 55 of 60 lossless queries; 138 of 154 generated-mix plays,
90%) and session 97 (0401):

- P1: at 13, each setting finds between 50% and 85% of the 3,573 whole
  plays (1,787-3,037), fewer than version 0's 2,796. Outside that range,
  or more than version 0, is a surprise.
- P2: at 13, wrong entries in at most 1% of mixes (12) per setting
  (session 90's T' at 13: 1 wrong answer in 3 development mixes, none in
  16 generated mixes). More is a surprise. At every printed answer
  wrong entries are expected.
- P3: T' finds at least as many whole plays as the defaults at 13
  (session 90: 2-21 more on every panel but the development mixes);
  fewer is a surprise.
- P4: native plays are found most; within 8%, Panako finds stretched
  plays about as often as resampled ones (within 5 points), since Six &
  Leman (2014) design for time-scale modification and pitch shift alike.
  A larger gap either way is a surprise.
- P5: distortion costs the most of the four effects, as for every
  system in 0401; bass costing more than 5 points against `none` is a
  surprise.
- P6: within Panako's factor range (speeds 0.8-1.2), plays past 8% are
  found at a rate within 15 points of non-native plays within 8%; less
  is a surprise. Any play found outside 0.8-1.2 is a surprise.
- P7: the reported speed's median error is under 0.1% and the median
  position error under 0.5 s; more is a surprise.
- P8: between runs, found whole plays on the sample differ by at most
  2% of the sample's whole plays (session 90: a few queries of 540);
  more is a surprise.

## Progress

- **03:08.** Running: tmux `s99-runs` (log `work/s99/logs/main.log`):
  both settings over the 1,212 mixes, then R1 and R2. The scoring script
  `scripts/analysis/panako_unmixdb.py` and its test are written,
  uncommitted; the review (Codex `gpt-6.2-sol`, high) started at 03:08.
  No mix output has been scored.
- **D5, the review of the scoring script (03:08-03:12; Codex
  `gpt-6.2-sol`, high), before its commit and before any table.** It
  found the columns, time units, threshold and formulas as registered,
  and ten findings, all taken: (1) completeness is now checked against
  each call's log (it must end `exit 0`) and the windows `monitor`
  queries in a file of the duration its log reports (10 s every 5 s,
  each inside the file), and a run with an incomplete mix is refused,
  not scored; (2) `compare` keeps every printed row, no-match rows
  included, from one reading of each run; (3) a row printed twice and a
  matched span that is empty or outside its window are refused; (4) the
  speed bins use 0401's test (`abs(speed - 1) <= 0.08`) and Panako's
  range inclusive, without slack; (5) input paths are checked against
  the kept sets as given and resolved, before they are read; (6) a whole
  play is 0401's (labels ending at most 0.5 s after the audio), which
  gives the same 3,573; (7) the 95th percentile takes 0401's rank
  (`int(0.95 x (n - 1))`); (8) misses are crossed by timescale and speed
  as 0401's, and wrong references keep their full path; (9) a test
  comment fixed; (10) tests of a nonzero speed error, a score of
  exactly 1, the bins at their limits, a play touched but not
  overlapped, a missing last window, a failed call and a no-match row
  that differs. **A difference added to the registration's list**:
  (6) the registration already took the earliest detection on a tie of
  scores; 0401's harness takes the last of equal hits, so a tie can give
  another speed and position error.
- **03:13.** The scorer committed (`a142d88`). Waiting for tmux
  `s99-runs` (log `work/s99/logs/main.log`; about 45 mixes a minute per
  setting under a load average of 20-40, so the main runs end near
  03:32 and R1 and R2 a few minutes later).
- **04:06.** The queue ended (`exit 0`; main runs 03:04-03:59, R1 and R2
  to 04:06, under a load average of 20-70). Every call ended `exit 0`
  with all its windows; the store copies were unchanged and the query
  cache empty afterwards. Scored after `a142d88`.

## Outcome

Experiments 0420 (registration and setup), 0421 (the table by setting
and variant beside 0401's columns; the variation between runs) and
0422 (misses, and the counts beside the invariant engine's). Defaults
2,505 and T' 2,543 of 3,573 whole plays at 13, no wrong entry; ladder
2,368, v0 2,796. P1-P4, P7 and P8 hold; P5 fails narrowly and P6 fails
twice (0421). Nothing was cut from the plan.

## The numbers check (04:12-04:20; Codex `gpt-6.2-sol`, high)

- **D6.** The check recomputed the three score files from the raw
  output and found them exact. Its corrections, all taken: the stopped
  run's 471 calls and 90 s (D4, 0420); the two never-found recordings'
  plays are 20 native and 15 not (0421); the stretched plays' frequency
  factor is 1.000 in median, not in every play; the plays past 8% are
  40-42 of 208 in all and 36-38 of the 78 within 0.8-1.2, and the play
  at a truth speed of 0.793 printed time factors of 0.826-0.830; P5 and
  P6 for both settings over all timescales; R2 does not isolate the
  store; the reproduction note's commands (a quote that broke `sh`, one
  folder per setting, the scorer's commit); sizes in MiB, the JDK
  11.0.33.1, the load during the stores, the times in this brief's
  headings. One correction to the registration's text, left as
  committed: P3 cites session 90's T' as gaining "2-21 on every panel
  but the development mixes"; 0311 gives 8, 18 and 21 on the unseen
  seeds, 38 on the tuning seed, 2 on the generated mixes, and one lost
  on the development mixes. P3's test (T' at least as many as the
  defaults) is unchanged.
