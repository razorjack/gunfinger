# Session 130 brief: how many seconds of a real mix does each engine need to name the track?

Written on 2026-12-17, so the plan survives context compaction. Work
autonomously and never stop to ask. Where a decision is needed, take the
conservative option, write it down here and continue.

## Read after every compaction

1. `docs/brief.md` (never edit it), `AGENTS.md` and
   `docs/session-rules.md` ("The invariant engine" above all).
2. The rules shared by tonight's sessions,
   `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-17/common.md`
   (not copied here), and the adviser's report
   `docs/research/2026-12-17-outside-advice.md`.
3. This file and `docs/session-130-checklist.md` (progress).
4. `/home/razorjack/Projects/opensource/gunfinger/work/s127/FIRST-RESULT.md`
   (session 127's first result) and 0705 on branch `s128-first-loss`.
5. "Running now" at the end of this file.

## The session's file (verbatim)

### Session 130: how many seconds of a real mix does each engine need?

Read `/home/razorjack/Projects/opensource/gunfinger/work/night-2026-12-17/common.md` first; its rules bind this session.

- NN is 130. Branch `s130-seconds-of-real-mix`, from master at `e278355`. Fresh seeds 2300-2309. Experiments 0720-0729. Design-note section 40. It draws no new recordings.
- Yours: new scripts in `scripts/analysis/`. Little or no Rust: `external-mixes`, `invariant-nas scan` and the panel command exist; if a harness change is needed, keep it in a file of its own. Sessions 125, 127 and 129 hold unmerged changes to `scan.rs`, `nas_panel.rs`, `robust.rs`, `ladder_lines.rs` and `commands.rs`.
- Time: start about 04:40; registered by about 05:30, runs ended by about 07:15, WORK-DONE by about 08:15. At most 8 jobs and one NAS-scale run at a time; session 126 has priority.

#### Why

Read `work/s127/FIRST-RESULT.md` first. On 120 new recordings the invariant engine's lead under rides, clipping and blends exists at 30 s and is gone at 60 s; only heavy noise keeps it. On UnmixDB, where every record is a 40 s excerpt, R finds 2,795 whole plays and the ladder 2,368 (0705 on branch `s128-first-loss`, 0487). Both fit one statement: **R needs fewer seconds of damaged audio than the ladder, and a play of a minute or more hides the difference.** All of that is synthetic damage. Nobody has measured it on real mixing: vinyl, a DJ's equaliser, real blends, real encodings. The three development mixes hold 40 annotated tracks in 2.8 hours, and whole scans find all of them with both engines, so they show nothing more at full length. Cut into short pieces they do.

#### Steps

1. Pieces: every development mix (`stakka-skynet-knowledge`, `razorjack-2003-03-29`, `nocny-trans-vertical-2002-08-23`; seen data, permitted) cut into pieces of 10, 15, 20, 30, 45, 60 and 90 s at a fixed step, the same starts for every length, random phase against the 10 s windows. Each piece is searched as a query of its own at NAS scale by R and by the ladder's default matcher, on identical files. The question is about sensitivity per second, which is why cutting is right here and was wrong for session 125's question.
2. Truth: the manifests' tracks and times, with the notes; a piece is judged against what the tracklist has playing in it, with a margin around transitions (pieces inside one track, pieces that span a transition, and pieces in a stretch that no track covers are three separate classes). Right: the reference, its cluster, or a same-title file. Other files are grouped (b), (c), (d) as usual and named. State what share of each mix cannot be judged.
3. Register before the scored runs: the primary reading is the share of one-track pieces of 30 s answered right by each engine, paired by piece, resampled by track (40 tracks, not a thousand pieces, are the sample). Say in advance what difference would count as R being the more sensitive engine on real mixes (for example 5 points with an interval over tracks above 0), and what would count as none.
4. The curve: seconds needed for half and for 90% of the pieces, per engine and mix; per track, the shortest piece that identifies it. Where one engine answers and the other does not, look at what is happening in the mix there (blend, filter, breakdown, a quiet passage), from levels and the tracklist, without listening claims.
5. Errors per hour of pieces, per engine and length: short pieces are where wrong names appear. Name every confident wrong or unresolved file.
6. Cost beside it: search CPU seconds per hour of mix for each engine at NAS scale from saved figures or an indicative measurement (session 118: 215 and 701), index memory, store size. If the two engines are equally sensitive on real pieces, the cheaper one is the interesting one; say so plainly, with version 1 (quota 20) as a third system if time allows, since it costs half of R.
7. UnmixDB's open half from 0705's saved reports: the share found by the audible length of the play without fades, both engines, to check the statement above on data others can obtain.
8. The outcome in plain words: in which use is the invariant engine the better choice (short recordings, live recognition of a few seconds, damaged audio, low cost) and in which it is not (whole mixes), with the evidence for each. No answer is preferred.

The reviewer should look for: pieces counted as independent, transitions judged against the wrong track, different audio for the two engines, the seen status of the mixes left out, and a conclusion that goes beyond three mixes of one style.

Your final message: the curve, the primary answer, the errors, the cost and the judgment.

## The state at the start (04:32)

- Master at `e278355`. Sessions 125-129 run beside this one; the load is
  about 35 on 32 threads, so every time below is indicative.
- The research base R: `--invariant-variant query-dense+quota-40
  --invariant-rule a40-or-t3-36` on `work/invariant/peaks-262` and
  `work/invariant/peaks-nas`; the ladder's default matcher on its saved
  NAS index `work/indexes/library-nas-dnb-peaks.index`, read only.
- The harness has no command that searches many short queries of real
  audio at NAS scale with both engines: `scan` and `invariant-nas scan`
  search one manifest's mix each, `external-mixes` the corpus only, and
  `invariant-nas panel` renders the collection's own files.
- The three development mixes: 40 annotated tracks with references and
  one ID (Nocny, 61:25-64:40), 10,148 s together. All three are seen.

## The plan

| Time | Step |
|---|---|
| 04:35-05:00 | `invariant-nas pieces` (`crates/gunfinger-eval/src/pieces.rs`), `scripts/analysis/mix_pieces.py` |
| 04:45-05:05 | Pilot on seen pieces of another seed (2309): both engines, the command checked, the cost measured |
| 05:00-05:25 | Review (Codex `gpt-6.2-sol`, high), fixes, commit, frozen build |
| 05:25-05:35 | Registration (0720): the plan of pieces, the bars, the scorer, committed before any scored search |
| 05:35-07:15 | Scored runs, one NAS-scale run at a time: R, the ladder, then version 1 if time allows |
| 07:15-08:15 | Scoring, levels at disagreements, UnmixDB by audible length, experiments, documents, review of the numbers, WORK-DONE |

## Decisions

- **D1. One harness command, in a file of its own.** `invariant-nas
  pieces --plan FILE [--ladder-index FILE]` decodes each mix of the plan
  once at 8 kHz (both engines' rate; it refuses to run if the rates
  differ), cuts every piece from those samples and searches each piece
  as a query of its own on the whole index: R through the invariant
  engine as `invariant-nas panel` does, the ladder through its default
  matcher on the saved index read by its own provenance with no file
  left out, as `panel --ladder-index` does. Each piece's SHA-256 of its
  samples is in the report, so the scorer checks that both engines
  searched the same audio. The only change outside `pieces.rs` is the
  subcommand's arm in `commands/invariant_scale.rs` and one `mod` line.
  No `--chain-windows`: R's confident level is the report's, under
  `--invariant-rule a40-or-t3-36`, as session 127's panel read it.
- **D2. Pieces.** One start every 30 s from a phase drawn per mix by
  seed 2300 (uniform in 0-10 s), the starts that leave 90 s before the
  mix's end (less 1 s), and at every start one piece of each length (10,
  15, 20, 30, 45, 60, 90 s). A piece starts its own windows, so the
  phase places the windows against the music. Pieces at one start share
  audio and are not independent; neither are neighbouring starts of one
  track: the sample is the 40 tracks.
- **D3. Truth with a margin of 30 s.** Each track plays from its start
  to the next track's start. A piece is `one` when it lies inside a
  referenced track's core: its span less 30 s at each transition. The
  manifests' notes give four longer blends or teases (razorjack: Phantom
  Force 10:47-11:50, Kinetic 17:23-20:04; Nocny: Blindside
  38:00-40:35, Stab 2 Def 44:40-46:53); there the transition is the
  noted stretch, widened by 30 s on each side. A piece that reaches a
  transition's margin is `transition`, judged against every track whose
  span widened by 30 s it overlaps. A piece with no referenced track
  playing (Nocny's ID) is `unannotated`. The owner gave the times as
  approximate, so 30 s is the conservative choice: it gives up pieces to
  keep the `one` class clean.
- **D4. Groups.** Right: a confident file of a reference's cluster
  (union of the three cluster files the ledger uses) or a `same-title`
  file of one. Another track of the same mix is `neighbour` when it is
  adjacent in the tracklist to a track playing (the tracklist's times
  are approximate; counted and named, not an error) and `mix` otherwise
  (an error). Group (c): a `different` verdict with a reference, or a
  manifest's `related:` or `unclear:` line. Group (d): the rest. Errors
  per hour count (d) and `mix`; (c) is given beside them.
- **D5. Version 1 as a third system** only if R and the ladder end
  before about 06:45, under its own default rule (the engine's shipped
  configuration), on the same plan.
- **D6. The review's findings (Codex `gpt-6.2-sol`, high), all fixed
  before commit `a826fc5`**: the scorer checks each report's
  configuration and rule; an off-piece track adjacent to a track
  playing is `neighbour` before any other match makes it `mix`; the
  noted stretches are checked to name adjacent tracks; the curve is
  also given on matched starts (the starts whose 90 s piece is `one`)
  with right and total at each length, and tracks with no eligible
  piece are listed; the bootstrap cuts the same count from each end and
  decides at full precision; `levels` reads the harness's sample
  indices; the UnmixDB reading checks quota 40 and the ladder's files
  against the truth; the plan's name must be one file name component.
  Not taken: the ladder's saved index is read twice (checked, then
  loaded by `Replay`), as `panel --ladder-index` does.
- **D7. Secondary readings `possible` and `top`.** Both confident rules
  count 3 windows of 10 s, so below 30 s the confident reading measures
  the rule. Registered beside the primary, without bars.

## Running now

- 04:41-05:03: the pilot (`work/s130/pilot.sh`; seen pieces of seed
  2309, 63 pieces from the first 1.5 minutes of each mix). Both engines
  ran; the scorer passed its checks (digests, configurations). R: 3.0
  min elapsed, 991 s user, 10.8 GB peak, mean search 3.2 s per piece;
  the ladder: 1.5 min, 471 s, 5.1 GB, 7.1 s per piece (indicative, a
  shared machine). Both answered every `one` piece of 30 s or more and
  none shorter at the confident level, and both named the right file
  at the possible level from 15 s.
- From 05:03, in tmux `s130-runs`: `work/s130/runs.sh` (registered in 0720,
  commit `a269081`): R, the ladder, version 1 if before 06:45; logs
  `work/s130/logs/pieces-*.log`, reports in `work/s130/{r,ladder,v1}`.
  If the pilot shows a defect, kill `s130-runs` before it starts.
- **D8 (05:30, from the orchestrating thread).** Keep the plan, the
  reports and the builds (`work/s130/`, `work/bin/s130-a`): session 131
  searches the same pieces with session 126's front end. This session
  does not run it. The pieces themselves are not files: `invariant-nas
  pieces` cuts them from the decoded mixes at every run, so the plan and
  the mixes are all a later run needs.
- 05:03-06:07: the registered runs ended (R 15 min, the ladder 38
  min, version 1 11 min; all exit 0). Scored at 06:00 and 06:08;
  experiments 0721-0724 written in order.
- 06:10-06:25: the numbers review (Codex `gpt-6.2-sol`, high)
  reproduced every count, the digests and the UnmixDB table; its
  wording findings were taken (exact counts at 60 and 90 s, ranking in
  place of "finds first", elapsed seconds named as such, GiB, the
  fades' range, the scope to excerpts of three seen mixes).
