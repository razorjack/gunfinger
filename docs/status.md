# Status

Running log, newest entry at the bottom: one short paragraph per
session with pointers (`docs/session-rules.md`). This file keeps the
entries from 2026-11-02 on; the older ones are in `docs/history/`
verbatim, under the same headings.

## Index

- 2026-10-05 to 2026-10-23: the seed, the proof of concept and its "Final report", and sessions 2-39. `docs/history/status-2026-10-05-to-10-23.md`
- 2026-10-23 to 2026-10-31: sessions 40-70 and the listening and decisions between them. `docs/history/status-2026-10-23-to-10-31.md`
- From 2026-11-02: sessions 72 on, below.

The older entries that record the user's listening answers, verdicts
and decisions, which later sessions cite:

- "2026-10-06: checks by ear". `docs/history/status-2026-10-05-to-10-23.md`
- "2026-10-09: the verdicts by ear". `docs/history/status-2026-10-05-to-10-23.md`
- "2026-10-09: the mixed-CD judgments; the NAS store pruned". `docs/history/status-2026-10-05-to-10-23.md`
- "2026-10-10: session 10, the verdicts by ear at NAS scale". `docs/history/status-2026-10-05-to-10-23.md`
- "2026-10-12: the first listening with the tool". `docs/history/status-2026-10-05-to-10-23.md`
- "2026-10-12: session 15, the verdicts by ear applied, the containment rule and the possible tier measured". `docs/history/status-2026-10-05-to-10-23.md`
- "2026-10-12: after session 15, the answer by ear on Meltdown". `docs/history/status-2026-10-05-to-10-23.md`
- "2026-10-16: after session 22, the listening; `1.mp3` left out of the NAS library". `docs/history/status-2026-10-05-to-10-23.md`
- "2026-10-17: after session 27, the listening of session 23's six questions". `docs/history/status-2026-10-05-to-10-23.md`
- "2026-10-22: after session 38, the listening of the accumulated pack". `docs/history/status-2026-10-05-to-10-23.md`
- "2026-10-25: after session 46, the listening of session 40's pack". `docs/history/status-2026-10-23-to-10-31.md`
- "2026-10-27: session 39's listening questions, and four decisions". `docs/history/status-2026-10-23-to-10-31.md`
- "2026-10-27: the T-Minus vocal mix upload ignored on the NAS". `docs/history/status-2026-10-23-to-10-31.md`
- "2026-10-30: the listening of session 58's pack". `docs/history/status-2026-10-23-to-10-31.md`
- "2026-10-30: four uploads ignored on the NAS, and a listening pack". `docs/history/status-2026-10-23-to-10-31.md`
- "2026-10-30: the listening of the 2026-10-30 pack". `docs/history/status-2026-10-23-to-10-31.md`
- "2026-10-30: session 64, the four ignored NAS uploads pruned, and the evening's answers carried". `docs/history/status-2026-10-23-to-10-31.md`
- "2026-10-31: a listening pack of what is still open". `docs/history/status-2026-10-23-to-10-31.md`
- "2026-10-31: the listening of the 2026-10-31 packs". `docs/history/status-2026-10-23-to-10-31.md`
- "2026-10-31: the last answer, and the user's decisions and views". `docs/history/status-2026-10-23-to-10-31.md`
- "2026-12-15: the listening of the invariant engine's unresolved pairs", below.

## 2026-11-02: the user's answers on a quiet track under an identified one

The user answered the six questions an ADR on proposal 4 needs
(sessions 65 and 70):

1. On by default in `identify`, subject to point 5.
2. The same acceptance rule as today's search (ADR 0006).
3. How a partner is printed: open; try an option that seems right and
   judge it in use.
4. Related versions found this way: not printed at first. Gunfinger is
   for learning a title; related versions matter less.
5. The cost: measure it first, then decide whether the step is on by
   default.
6. The reference: the best-aligned rip of the louder track.

## 2026-11-02: session 72, `identify --under`, a quiet track under an identified one, off by default

Brief `docs/brief-72.md` (its design written before code), checklist
`docs/session-72-checklist.md`; notes "Session 72"; ADR 0025
(Proposed); experiment 0272. Without the option Gunfinger's output is
unchanged, byte for byte.

- 04:25 start at `2701507`, clean. Start build `work/bin/s72-start/`
  (= `s70-final`); both regressions identical (0:51; 4:10).
- `gunfinger identify --under`: for each confident tracklist entry, the
  strongest play's file is decoded from the library at each segment's
  line (`decode::Decoder::render`), aligned on the recording and masked
  with the core's `residual` (moved from the harness; session 70's
  *Align*, `over` 2); what is left is searched under today's rule. Not
  reported: finds of the entry's files, of files sharing material with
  the file taken out by stored peaks, and of tracks confident within
  90 s (the same file, or one lining up or tagged alike). A confident
  find is a tracklist entry marked `(under N.)`; the table, CSV (`play`,
  `under_play`) and JSON (`under`) list every find; cue sheet and
  timeline leave them out. Not run on the peak store's own records.
- The user's answers of 2026-11-02 are followed: today's acceptance
  rule, the best-aligned rip as the reference, related versions held
  back, the printing to be judged in use; the default waits for the
  cost (session 73).
- First look (0272): the Stakka mix gains nothing at either scale;
  generated mix-00 gains its quiet partner, right, under entry 5. The
  step takes 1-3 s per confident entry: `identify` 5.8 s becomes 29.3 s
  at 262 tracks, 18.4 s becomes 51.4 s at NAS scale (Stakka).
- The harness's residual calls the core's code and reproduces session
  70's report exactly.
- Final checks with `work/bin/s72-final/`: `scripts/check.sh` green (723
  tests); `regress session-54-linux` and `regress session-64-linux-nas`
  identical; with `--under` off every output of `identify` and `show`
  identical to `s70-final`'s on the three development mixes at both
  scales; `docs/pair-verdicts.txt` and the NAS clusters file
  (`c4d3da2e7e37...`) unchanged.

## 2026-11-02: session 73, the cost and the effect of `identify --under`, measured

Brief `docs/brief-73.md` (its pre-registration committed before the
first run), checklist `docs/session-73-checklist.md`; notes "Session
73"; experiments 0273-0275; ADR 0025 stays Proposed, with its measured
open points. The product did not change.

- 05:44 start at `31ff279`, clean. Start build `work/bin/s73-start/`
  (= `s72-final`); both regressions identical (0:50; 4:35).
- Development mixes at 262 tracks and NAS scale, and Stakka's 14
  leave-out patterns at both scales: with `--under` no tracklist entry
  is gained or lost, no gap line changes, nothing wrong (0273).
- Generated mixes at NAS scale (drops seeds 2050 and 2053, long 2052):
  38 entries gained, all right; quiet partners printed 18 of 32 (default
  2), brief 18 of 32 (6), unrelated partners inside the louder record 29
  of 32 (20); none of 56 confident finds wrong (0274).
- Cost: at NAS scale `identify` takes 2.8-2.9 times as long (about 35 s
  more per hour of mix, 0.1-0.2 GB more memory); the mask on one thread
  is 40-70% of the step; no budget halves it at 90% of the gains (0275).
- By the registered criteria (J1, J2, J4 met; J3, at most twice the
  default's time, not met) the proposal is to keep the step off by
  default until the mask is faster; turning it on as it is costs about
  35 s per hour of mix. The decision is ours (ADR 0025).
- Final checks with `work/bin/s73-final/` (= `s72-final`): both
  regressions identical; `scripts/check.sh` green; the analysis tests
  green after the review's fixes; `docs/pair-verdicts.txt` and the NAS
  clusters file (`c4d3da2e7e37...`) unchanged.

## 2026-11-02: session 74, which tracks use this break? A passage query, measured

Brief `docs/brief-74.md` (its pre-registration committed before the
first scored run), checklist `docs/session-74-checklist.md`; notes
"Session 74"; experiments 0276-0277; research note
`docs/research/2026-11-02-break-search.md`. The product did not change.

- 07:40 start at `8c404d1`, clean. Start build `work/bin/s74-start/`
  (= `s73-final`); both regressions identical (0:51; 3:57).
- `gunfinger-eval break-search` (harness only, tested): a file and a
  span of 20 s, searched against the whole index on the turntable
  ladder with every posting list and with the fullest 1% set aside;
  each file once at its strongest detection of 20 hits or more, the
  query's own cluster apart, the reach of the strongest files.
- At NAS scale it finds 59 of 64 judged shared passages, Special
  Branch's partners and `parts` edges (51 in the first five, 25 first);
  random passages list a median 0 other files (0276).
- Famous breaks line up with up to 403 files (1% of the index) at
  similar strength; the files above an expected one are mostly other
  rips, versions and holders of the same break. The filter hides most
  of them (Special Branch: 124 other files with every list, 25 with
  it); every list costs a median 5.5 thread seconds per query alone
  (0277).
- By the registered bar, not yet worth a design note and an ADR
  (ranking first 39%, bar 50%; the null was dominated by rips outside
  the NAS clusters). The note proposes listening to the lists of three
  famous breaks first; the decision is ours.
- Final checks with `work/bin/s74-final/` (= `s73-final` for
  `gunfinger`): both regressions identical (0:51; 3:47); the NAS-scale
  queries give the same report again; `scripts/check.sh` green (726
  Rust tests); `docs/pair-verdicts.txt` and the NAS clusters file
  (`c4d3da2e7e37...`) unchanged.

## 2026-11-02: session 75, the records of DJ sets and a mixed CD's track fix pruned from the NAS store, new NAS-scale baseline

Brief `docs/brief-75.md`, checklist `docs/session-75-checklist.md`;
notes "Session 75"; experiment 0278. The product did not change.

- 08:35 start at `793d413`, clean. Start build `work/bin/s75-start/`
  (= `s74-final`); both regressions identical (0:51; 3:47).
- With the user's approval of 2026-10-31, `prune --yes` with the NAS
  configuration deleted the 8 peak records, 99 skip notes and 8 tag
  notes (107 files) that the three ignore entries of 2026-10-31 leave
  out (`/sety/`, the Virus on Kiss FM show of 3 May 2000, the Lowdown
  Vol 6 track fix), after `doctor` and `prune` listed exactly those. The
  NAS store: 40,666 records, revision `0bd3f0c23fabc698` (was 40,674,
  `7210fc479da58376`); 1,827 skip notes; no records of ignored files.
- `clusters --from-peaks --reuse-pairs`: nothing dropped; the NAS
  clusters file is unchanged, SHA-256 `c4d3da2e7e37...`, 284 clusters,
  2,875 pair entries.
- At NAS scale no scored result changed (0278): the sweep, the Stakka
  scan and its leave-outs, and calibrate score as before. The pruned files'
  six weak sweep candidates and their weak detection in each Stakka
  scan are gone. 25 other sweep queries changed (21 refits of confident
  right detections by at most 4e-4 percentage points, one of them 14
  hits stronger; four weak candidates) because lists crossed the
  set-aside cut (0242's mechanism): under the old index's lists all 720
  sweep queries equal the old baseline less the pruned files'
  candidates. The leave-out-3 scan's Clockwork speeds moved by less
  than 1e-5 percentage points, by inference for the same reason.
- Baselines: `session-54-linux` (262 tracks, unchanged) and
  `session-75-linux-nas` (NAS scale); compare NAS-scale runs with
  `session-75-linux-nas`, not `session-64-linux-nas`.
- The roadmap's "Library ignore file" records that DJ sets indexed as
  tracks are now left out, while uploads cut from DJ sets stay in the
  library by the user's decision.
- Final checks with `work/bin/s75-final/` (= `s74-final`):
  `scripts/check.sh` green (726 Rust tests); `regress session-54-linux`
  and `regress session-75-linux-nas` identical (0:51; 3:48);
  `docs/pair-verdicts.txt` and the NAS clusters file unchanged.

## 2026-11-05: an external review, the standing rules and a decisions queue

- Two independent read-only reviewers (one GPT model, one Claude model)
  reviewed the roadmap, the experiments and the harness. What we
  checked and adopted is in
  `docs/research/2026-11-05-external-review.md`; the reports are under
  `work/review-2026-11-05/`.
- New: `docs/session-rules.md` collects the standing rules that briefs
  2-75 and the prompts repeated, and `CLAUDE.md` no longer names the
  older briefs as live rules. `docs/decisions-queue.md` lists nine open
  decisions with evidence and a recommendation (the minimum span,
  `--under`'s default, the inverted-channel repair, break search, the
  zero-wrong bar against the seven Cool Rock detections at NAS scale,
  real mixes with roles and a new held-out set, presentation of related
  versions, kept diagnostics, smaller ones). The roadmap starts with an
  ordered active queue.
- Harness defects confirmed in the code, first on the queue: generated
  mixes score a play at the level of its strongest detection by hits
  (`mixes.rs`, `score_play`), not at its highest confidence; `regress`
  compares queries by position without checking counts or identity;
  render caches are keyed by name and size; harness FFmpeg calls run
  without the stall watchdog; `regress` covers only the Stakka mix.
- Stale counts corrected: the test set has one evaluation left
  (`docs/calibration.md`, the roadmap's "More development mixes").
  Nothing was run; no code changed.

## 2026-11-07: session 76, the documents every session reads, made small and current

Brief `docs/brief-76.md`, checklist `docs/session-76-checklist.md`;
notes "Session 76". No code changed and nothing was measured.

- The roadmap is rewritten as items with state, next step and evidence
  (33 KB, was 119 KB); its old text is in `docs/roadmap-history.md`.
- The notes keep sessions 70-76 and the status the entries from
  2026-11-02 on, each with an index; older sections are verbatim in
  `docs/history/`. The calibration register's history sections moved
  there too.
- `CLAUDE.md`, `AGENTS.md`'s module map, `docs/session-rules.md` and
  `README.md` follow the moves; two points about `AGENTS.md` went to the
  decisions queue (item 9).

## 2026-11-07: session 77, generated-mix scoring and `regress` measure what they say

Brief `docs/brief-77.md`, checklist `docs/session-77-checklist.md`;
notes "Session 77"; experiment 0279. The product did not change.

- A generated-mix play now takes the highest level among its matching
  detections (ADR 0013's rule); the strongest by hits still places it.
  `gunfinger-eval rescore` rescored the 205 saved reports offline: 6 of
  54,477 plays moved, all possible to confident and all in 0250
  (amended; its bars and conclusion stand). No other figure moved.
- `regress` checks that the sweep's queries and the scans match before
  comparing and prints "incomparable" for a mismatch; `baseline` writes
  `provenance.json`, which `regress` compares; `regress --strict` exits
  with an error on any difference. Both baselines gained a provenance
  file beside their unchanged reports.
- Final checks with `work/bin/s77-final/`: `scripts/check.sh` green;
  `regress session-54-linux` and `regress session-75-linux-nas`
  identical, also with `--strict`; `docs/pair-verdicts.txt` and the NAS
  clusters file unchanged. Left for session 78: the render cache, the
  harness's FFmpeg watchdog and `regress`'s coverage.

## 2026-11-07: session 78, render receipts, the harness's FFmpeg watchdog and `regress` over all three development mixes

Brief `docs/brief-78.md`, checklist `docs/session-78-checklist.md`;
notes "Session 78"; experiment 0280. The product's behaviour did not
change (the core's watcher gained a mode the harness uses).

- A cached render is reused only when its receipt holds the same recipe:
  the sources' path, size and modification time, the caller's steps
  (excerpt, playback, filters, partner, fault, seed, encoding) and the
  renderer with FFmpeg's version. Older receipts are refused once: the
  sweep's 720 renders were rendered again (about 18 s) and gave identical
  results (0280).
- Every harness FFmpeg run is under the core's stall timeout (120 s,
  ADR 0018). Encodes to a file report their progress, and only a report
  that advanced counts, because FFmpeg repeats its last report while its
  input stalls.
- `regress` also scans the 2003 and Nocny mixes (7/7 and 9/9 at 262
  tracks, 12/12 and 17/17 at NAS scale, 0 wrong); a baseline saved
  without them is reported as incomplete. Baselines `session-78-linux`
  and `session-78-linux-nas`.
- Final checks with `work/bin/s78-final/` (`9b0ac59`): `scripts/check.sh`
  green (on a rerun after the known "Text file busy" test race);
  `regress session-78-linux` and `regress session-78-linux-nas`
  identical, also with `--strict`; `docs/pair-verdicts.txt` and the NAS
  clusters file unchanged. A review fixed `shared --harmonic`'s
  reference, which this session's receipts had broken before any run.

## 2026-11-07: session 79, the fourth drop rule of `identify --under` and its masks on the workers

Brief `docs/brief-79.md`, checklist `docs/session-79-checklist.md`;
notes "Session 79"; experiments 0281-0282. `identify --under` changed;
it stays off by default and ADR 0025 stays Proposed. Without the option
every output is unchanged.

- The fourth drop rule drops a play found under an entry for lining up
  with a confident play only when the two are one passage (they overlap
  or lie at most 10 s apart); tags alike still count within 90 s. Both
  partners session 73 lost are kept, and on 64 generated drops mixes
  (two seeds of 0274, two fresh) the fix released 9 plays, all right
  partners, with no wrong line, lost entry or repeated entry (0282).
- Each confident entry's decode and mask run on its own worker; the
  output is byte-identical to the serial step's. At NAS scale the option
  takes 1.85-2.01 times the default's time (before 2.85-2.94), about 17 s
  more per hour of mix, and 2.0-2.8 GiB more peak memory. The registered
  bar of twice fails on Nocny by 0.3 s (0281).
- Decisions queue item 2 holds the evidence for the default; real
  annotated double drops, key lock, broadcast compression and a mistaken
  foreground are unmeasured.
- Final checks with `work/bin/s79-final/`: `scripts/check.sh` green;
  `regress session-78-linux` and `regress session-78-linux-nas`
  identical with `--strict`; `docs/pair-verdicts.txt` and the NAS
  clusters file unchanged. A review by a subagent found no bug in the
  code and corrected several figures in the documents.

## 2026-11-07: session 80, the precision of `identify --under` on harder generated cases

Brief `docs/brief-80.md`, checklist `docs/session-80-checklist.md`;
notes "Session 80"; experiments 0283-0284. A measurement session: the
product is unchanged, the option stays off by default and ADR 0025
stays Proposed.

- The harness's drops kind gained `--case` (key lock under or over, a
  ride of the louder record, a third record, a pair's record left out of
  the library as the louder or the quieter one); broadcast processing
  was applied to finished renders. 12 mixes per case at NAS scale, with
  and without the option.
- Broadcast, key lock, rides, three records and long mixes with no
  partner: 86 entries gained, all right, and no wrong confident find
  among 145 (0283).
- A mistaken foreground: the registered bar failed through 2 entries,
  in the pair drops of two mixes whose records share material and are
  both out of the library; each prints a related version (a VIP) of the
  partner that plays. A left-out quiet partner: no related version
  printed (0284).
- Decisions queue item 2 and ADR 0025's open points hold the evidence;
  real annotated double drops remain unmeasured.
- Final checks with `work/bin/s80-final/`: `scripts/check.sh` green;
  `regress session-78-linux` and `regress session-78-linux-nas`
  identical with `--strict`; `docs/pair-verdicts.txt` and the NAS
  clusters file unchanged. A review by a subagent found no change to the
  default path and corrected the documents' readings of 0284.

## 2026-11-07: session 81, short chains under library perturbations, and a bounded fit for short chains only

Brief `docs/brief-81.md`, checklist `docs/session-81-checklist.md`;
notes "Session 81"; experiments 0285-0287. A measurement session: the
product and its defaults are unchanged.

- A registered perturbation panel (files added and removed, duplicate
  copies, the set-aside cut moved by `--set-aside-share`) over the grid's
  10-40 s plays and the sweep, at 262 tracks and NAS scale: no confident
  answer changed. Short plays' detections move far more than long ones'
  (up to a rung of speed; a 20 s play lost a third of its hits, a 10 s
  play nine tenths), but at today's rule
  short plays near it fail on windows, not hits (0285, 0287).
- The bounded fit for short chains only (`--second-pass-fit
  iterated-short`) removes most of that movement but lifts calibrate's
  strongest false at 262 tracks from 100 to 107; it fails its registered
  bar and is not proposed (0286).
- For the minimum span (decisions queue item 1): under B(15) hits would
  decide 15-20 s plays; recall's brief plays near 200 hits were not
  perturbed and are the check to run before the rule is frozen.
- Final checks with `work/bin/s81-final/`: `scripts/check.sh` green
  after a test-only fix of `decode::watch`'s "Text file busy" race;
  `regress session-78-linux` and `regress session-78-linux-nas`
  identical with `--strict`; `docs/pair-verdicts.txt` and the NAS
  clusters file unchanged. A review by a subagent found no code error
  and corrected several readings in the documents.

## 2026-11-07: session 82, two records for a file with an inverted channel, a harness pilot

Brief `docs/brief-82.md`, checklist `docs/session-82-checklist.md`;
notes "Session 82"; experiments 0288-0289. A measurement session: the
product and its defaults are unchanged.

- The user's idea of 2026-10-31, piloted in the harness
  (`--second-records`): a flagged file keeps its record as ripped and
  gains the repaired one as a second asset; at the file only the
  stronger play is kept, and hits are never added.
- Both kinds of query now find the four plainly inverted recordings in
  full (48 of 48 excerpts and 4 of 4 mixes each), where today's index
  misses the correct-polarity kind and replaced records (0263) the
  as-ripped kind; nothing new is named on the plan's queries, the sweeps
  or the shared panels' development halves (0288, 0289).
- Every move checked is the set-aside cut's; the second records add
  0.011% of the NAS index's postings. The registered bar holds; the ADR
  is the user's decision (decisions queue item 3).
- We - Polynesian Inventor, heard inverted in part, is not flagged and
  stays unrecovered in its inverted windows.
- Final checks with `work/bin/s82-final/`: `scripts/check.sh` green;
  `regress session-78-linux` and `regress session-78-linux-nas`
  identical with `--strict`; `docs/pair-verdicts.txt` and the NAS
  clusters file unchanged. A review by a subagent found one code error
  in the file-level merge (no effect on this session's reports) and
  smaller points; all fixed.

## 2026-11-08: session 83, the band profile of 0034 under the default matcher

Brief `docs/brief-83.md`, checklist `docs/session-83-checklist.md`;
notes "Session 83"; experiments 0290-0291. A measurement session: the
product, its profile and its defaults are unchanged.

- Both of 0034's band profiles, run as variant builds on their own
  stores at 262 tracks under today's default matcher, keep every answer
  of the protocol, `recall`, `grid` and `robust` with no wrong confident
  answer, and raise the development mixes' true hits by 16-32% (a) and
  24-39% (b) (0290).
- Neither passes its registration: neither gains the registered 2
  points on recall's damaged sets (+0.38, +1.21); a loses `robust`'s
  equal-level blends; b strengthens shared material on the second
  shared panel (0291); B4's "unrelated" is not shown for either.
- The choice between closing the item and a revised test is the user's
  (decisions queue item 10).
- Final checks with `work/bin/s83-final/`: `scripts/check.sh` green;
  `regress session-78-linux` and `regress session-78-linux-nas`
  identical with `--strict`; `docs/pair-verdicts.txt` and the NAS
  clusters file unchanged. A review by a subagent found no figure error
  and corrected several descriptions and B4's verdict.

## 2026-11-08: session 84, a second-chance search over the gaps

Brief `docs/brief-84.md`, checklist `docs/session-84-checklist.md`;
notes "Session 84"; experiments 0292-0293. A measurement session: no
default of the product changed.

- The harness can search extra rungs or the key-locked ladder only over
  the stretches without a confident match (`--gap-rungs`,
  `--gap-key-lock`; `gap_search.rs`).
- Targeted extra rungs give the whole-query ladders' sweep recall query
  for query at ×1.000-1.003 of the default's CPU on the development
  mixes at NAS scale (one extra rung pair over the whole mix ×1.045-1.047),
  but T1 fails its registration on generated edge mixes (returning
  plays count as covered) and T2 brings back the Cool Rock bootleg
  answer (0292).
- Key lock over the turntable ladder's gaps passes its registration:
  the same answers for 0.56-0.58 times both ladders' CPU (0293;
  decisions queue item 9).
- Final checks with `work/bin/s84-final/`: `scripts/check.sh` green;
  `regress session-78-linux` and `regress session-78-linux-nas`
  identical with `--strict`; `docs/pair-verdicts.txt` and the NAS
  clusters file unchanged. A review by a subagent found no code or
  figure error and corrected several descriptions.

## 2026-11-08: session 85, hash-rarity weighting as a diagnostic score

Brief `docs/brief-85.md`, checklist `docs/session-85-checklist.md`;
notes "Session 85"; experiment 0294. A measurement session: the product
did not change (the `gunfinger` binary is byte-identical to session
84's).

- The harness can count a detection's hits again at its alignment with
  each hit weighted by its hash's list length, `1 / ln(e + L)`
  (`--rarity` on `shared` and `recall`; `rarity.rs`).
- At equal hits the mean weight per hit does not separate played from
  related detections over the shared panels: AUC 0.697 on panel 1 (not
  with the second form) and 0.453 on panel 2 at NAS scale, with overall
  AUC gains of +0.002 and -0.001 over raw hits; it ranks `recall`'s
  damaged true plays below shared material (0.395). The registration
  fails (0294); active queue item 9 is closed, and decisions queue item
  7 notes that no candidate statistic is left.
- Final checks with `work/bin/s85-final/`: `scripts/check.sh` green;
  `regress session-78-linux` and `regress session-78-linux-nas`
  identical with `--strict`; `docs/pair-verdicts.txt` and the NAS
  clusters file unchanged. A review by a subagent found no figure error
  and tightened the claims about families and validity.

## 2026-11-08: session 86, a library-wide clustering in a scratch file, and break search as retrieval

Brief `docs/brief-86.md`, checklist `docs/session-86-checklist.md`;
notes "Session 86"; experiments 0295 and 0296. A measurement session:
the product, the stores and the NAS clusters file did not change.

- `clusters --library-wide` clustered every file of the NAS-scale index
  into `work/s86/clusters/library-wide.json` in 36 minutes: 4,880
  clusters, 4,664 of them NAS rips the clusters in use leave apart;
  all 811 of their joins are kept, one through a verdict by ear (0295).
- With those clusters, break search's null holds (95th percentile 46
  hits against 729), and with the key-locked rungs 63 of 66 expected
  holders are found; precision over judged holders is undecided because
  most holders are unjudged (0296). The pack
  `work/s86/pack/07-breaks-s86.json` (32 questions) waits for the ear;
  decisions queue item 4.
- Final checks with `work/bin/s86-final/`: `scripts/check.sh` green;
  both regressions identical with `--strict`; `docs/pair-verdicts.txt`,
  the NAS clusters file and the answer log unchanged. A review by a
  subagent found a naming fault in the clusters' verdicts (fixed,
  reclustered) and figure and wording errors (corrected).

## 2026-11-08: session 87, results by recording family, and the split audit

Brief `docs/brief-87.md`, checklist `docs/session-87-checklist.md`;
notes "Session 87"; experiment 0297. A measurement session: the
product, the stores, the NAS clusters file and the panels did not
change.

- `gunfinger-eval families` builds a key of recording, title and
  relation families from stored relations and scores saved `sweep`,
  `recall` and `mixes` reports by family, with intervals from
  resampling whole families or mixes; `family_audit.py`,
  `family_counts.py` and `family_reread.py` read panels and saved data.
- No family crosses any panel's split, so `recall`'s tag key has not
  let a recording into both halves, as far as the stored relations
  reach; the development mixes do play two validation families (0297).
- The decisions rest on few families: ADR 0022 on 1 (China Cup), ADR
  0019 on 6 (the development mixes' 9 possible lines) and 0107, the
  version verifier's negatives on 4 (Fire 77-80%), the marked-play
  rules' shared plays on 1 (Clockwork); ADR 0021's rides on tens
  (0297).

## 2026-11-08: session 88, a set-aside threshold by posting count

Brief `docs/brief-88.md`, checklist `docs/session-88-checklist.md`;
notes "Session 88"; experiment 0298. A measurement session: the
product and the stores did not change; ADR 0014's rule stays the
default.

- `gunfinger-eval set-aside-threshold` and `--set-aside-from` apply a
  fixed number of postings per list (T = 9,932 from today's NAS index),
  and `--replay-index` and `--replay-leave-out` re-create a prune in
  memory.
- Over the prunes of sessions 64 and 75, T moved 13 of 1,440 sweep
  comparisons against 32 under today's rule, with no confident file
  changed under either; but T moved more in one of the two prunes and in
  the scans' fits, and a list holding pruned postings can still cross T.
- All four registered conditions hold; the decision is the user's
  (decisions queue item 11). Our recommendation is to keep today's rule.
- Final checks are in the notes, section "Session 88".

## 2026-12-05: session 89, the invariant engine, version 0

Brief `docs/brief-89.md`, checklist `docs/session-89-checklist.md`;
notes "Session 89"; ADR 0026; the design note
`docs/research/2026-12-05-invariant-engine-design.md`; experiments
0299-0303. The first session of the second engine. The ladder engine,
the product's output and the ladder's stores did not change.

- The core has `invariant/`: a constant-Q transform, event points,
  hashes of three points that a change of speed leaves alike, an index
  and a search that ends in the ladder's chains and detections. It is
  written from Six & Leman (2014) and Six (2021) only, with no new
  crate. The harness has `--engine invariant` on `sweep`, `scan` and
  `query-cost`, and five commands for the engine's own measurements.
- Q was decided by a rule registered before the run (0299): atoms with
  Brown's Q for 36 bins per octave, on a grid of 72, keep 43.3% of a
  query's hashes over the turntable speeds, against 36.4% for the longer
  atoms. Hashes meet at 66% at the unchanged speed and at 28-35% where
  the speed moves the spectrum by half a bin.
- At 262 tracks the engine names the right file on 540 of 540 sweep
  queries and every track of the three development mixes, with no wrong
  answer, as the ladder does (0301, 0302), on 0.27 times the postings
  (0300) and about a quarter of the time for a 30 s query (0303). Its
  margin is thinner: 2.9 times in hits between the weakest right answer
  and the strongest other detection, against 6.9 for the ladder.
- The acceptance rule is provisional, and nothing is measured at NAS
  scale, where the first filter will not remove chance hits. The next
  variants are ordered in the roadmap ("The invariant engine") and in
  the notes' handoff.
- Final checks are in the notes, section "Session 89".

## 2026-12-05: session 90, Panako tuned as an outside benchmark

Brief `docs/brief-90.md`, checklist `docs/session-90-checklist.md`;
notes "Session 90"; experiments 0310-0313. A measurement session in a
worktree beside session 89: the product, the stores and the baselines
did not change.

- Panako 2.1 ran on the Linux machine with its own native code;
  0150's seed 2026 count was reproduced (333-336 of 540 against 339).
- Tuned on seed 2026 and frozen, it recalls 59%, 55% and 69% of the
  unseen seeds' queries (defaults 58%, 51%, 65%; Gunfinger 100%), with
  1 wrong answer at its frozen threshold (0311). Its answers vary
  between runs by a few queries (0313).
- Lossless queries recover 13-18% of its misses at 128 kbit/s;
  recall is highest at 0% and lowest at the outer speeds in every form
  (0312).
- UnmixDB is downloaded into `work/datasets/unmixdb/`, unextracted.

## 2026-12-05: session 91, the invariant engine under the whole protocol

Brief `docs/brief-91.md`, checklist `docs/session-91-checklist.md`,
notes "Session 91"; experiments 0304-0309, 0320 and 0321. Version 0 of
the invariant engine ran under the 262-track protocol with an
acceptance rule registered from the calibration set and tested on the
other panels, each beside the ladder on the same renders. The ladder
engine, the product's output and the ladder's stores did not change.

- The harness runs `robust`, `mixes`, `seconds`, `shared`, `scan
  --leave-out` and `calibrate` under `--engine invariant`, and the sweep
  at half-bin speeds and key-locked for both engines.
- The rule, `INVARIANT_RULE`: confident at 40 hits in 3 windows,
  possible from 35, from 84 recordings (0304; `docs/calibration.md`).
  The engine's margin is 2.35 times, against the ladder's 6.75.
- Under it no panel has a confident wrong answer on an unrelated
  recording. The invariant engine finds about 96% of the ladder's
  confident answers on the panels with exact truth (4,950 against
  5,170): better under a pitch ride and loud noise, worse on brief
  plays (hits in 2 windows) and where the low octaves are removed
  (0305-0309, 0321).
- On the shared panels, with the played file left out, it names
  remixes, VIPs and edits confidently more often than the ladder (149
  against 105 of 419 queries; panel 2, 46 against 6), because strong
  relations keep up to 0.47 of the ladder's hits while its rule is a
  sixth of the ladder's (0320).
- The variants for session 93 are ordered in the roadmap ("The
  invariant engine") and the notes' handoff: the window condition at a
  play's ends first, then the low octaves.
- Final checks are in the notes, section "Session 91".

## 2026-12-05: session 92, the invariant engine at the NAS collection's size

Brief `docs/brief-92.md`, checklist `docs/session-92-checklist.md`,
notes "Session 92"; experiments 0330-0335. Version 0 of the invariant
engine ran at the NAS collection's size beside the ladder's NAS-scale
baseline, under experiment 0304's rule. The ladder engine, the
product's output, the ladder's stores and the NAS clusters did not
change.

- The invariant store of the NAS collection is built:
  `work/invariant/peaks-nas/`, 40,666 records, 3.76 GB
  (`invariant-store --sources-from`). `invariant-nas` runs the
  padding protocol's sweep, scans, index statistics and query cost.
- Version 0 runs at this size without a limit reached: 302.6 million
  postings in 2.42 GB, an index build of 141 s, 8.4 GB with a sweep, and
  a search of 19.5-24.4 s per hour of mix on 32 jobs, about the
  ladder's (0330, 0334).
- It answers every indexed query of the sweep (540) and every
  referenced track of the three development mixes (40), as the ladder,
  with no wrong answer but a remix both engines name. Its margin is
  what it loses: the weakest right answers (47 hits in the sweep, 54 in
  a mix) sit just above the strongest other detections (43 and 35),
  where the ladder keeps 7 times in the sweep (0331, 0335).
- Both registered changes fail: the pitch tied to the speed removes
  four in five chance detections but not the strongest, which are
  related recordings (0332); setting aside the fullest 1% of buckets
  makes the search five to ten times faster but loses 3 answers (0333). The
  search with its windows on threads changes no detection (0334).

## 2026-12-05: session 93, the invariant engine's first registered variants

Brief `docs/brief-93.md`, checklist `docs/session-93-checklist.md`,
notes "Session 93"; experiments 0340-0345. Variants of the invariant
engine's hash were registered, screened without a search, and run
through the whole 262-track protocol, each under a rule derived again
from the calibration set. The default (version 0) and the stores did
not change, and both ladder regressions are identical.

- `scripts/invariant-protocol.sh` runs the protocol for a named profile
  and derives its rule by 0304's procedure; on version 0 it reproduces
  session 91's numbers exactly (0341).
- Of eight variants screened under speed and three damages, five raised
  true hits per second by 16-24% (0340). Under the protocol each
  variant's own calibration raised the rule from 40 to 50 hits, and the
  gains shrank to 0-77 confident answers beyond version 0's 4,950,
  with no confident wrong answer under any profile (0343).
- Recommended as version 1 by the registered criterion: `query-dense`,
  a query that hashes every triplet it forms (5,000 right, 0 wrong, 147
  related versions; version 0 4,950, 0, 149; 0344). It needs no new
  store. `neighbours-band` also meets the criterion; both stay as
  opt-in values, and the losing variants left the tree.
- Their pair, checked outside the registration, names the fewest
  related versions (132 at 4,995 right; 0345).
- A minimum span of 15 s in place of 3 windows would make 8 of 14 lost mix plays
  confident under version 0's rule, with no new wrong answer (0342, a
  count).
- Final checks are in the notes, section "Session 93".

## 2026-12-05: session 94, a confirmation pass for the invariant engine, measured and removed

Brief `docs/brief-94.md`, checklist `docs/session-94-checklist.md`,
notes "Session 94"; experiments 0360-0365. A second pass behind the
invariant engine's search counted, for each candidate, the reference's
event points the query confirms at its alignment, against four decoy
alignments. It was registered before its runs and measured at 262
tracks and at NAS scale. The ladder engine, version 0 and the stores did
not change; session 92's texts were moved into the shared files.

- Its rule from the calibration set is 585 confirmed points in 3 windows
  (0360). Under it nothing version 0 answers on the sweeps or the
  development mixes is lost at either size, 2 answers are gained, and
  no answer is wrong (0361, 0362).
- It failed its main bar: at NAS scale the weakest right answer holds
  2.68 times the strongest other detection, against a bar of 3 (version
  0 1.09, the ladder 7.0). The strongest others are related recordings
  (a VIP, a pair by one producer, a remix), whose shared passages confirm
  as a play does (0362). The code left the tree; it is in `83645db`.
- Related versions on the shared panels: 94 of 419 queries against
  version 0's 149 (0364). The share of eligible points confirmed tells
  plays from related versions where counts overlap, and without the
  3-window condition the confirmed count recovers 12 of 14 brief mix
  plays and 71 of 80 needle skips with no wrong answer (0363); neither
  was registered. The pass costs about 5% of the search or less at either size
  (0365).

## 2026-12-05: session 95, the confirmation pass as a revised candidate, failed and removed

Brief `docs/brief-95.md`, checklist `docs/session-95-checklist.md`,
notes "Session 95"; experiments 0380-0383. Session 94's pass came back
with a registered acceptance (confirmed evidence of 585 in 2 windows,
and at least half the chain's eligible points confirmed), frozen from
session 94's data and run on panels no invariant run had searched. The
ladder engine, version 0 and the stores did not change.

- It failed three of its four bars. At NAS scale it names Bad Company -
  The Nine (Evol Intent VIP), a pair with a listening verdict
  `different`, confidently on 7 queries per seed, where the ladder
  names it on 0 and 1 (0381). The share falls below 0.5 for true plays
  at a mix's edges and under damage, so 9 mix plays and 224 `robust`
  queries of version 0's are lost (0382).
- It kept every sweep answer at both sizes, gained 11 brief mix plays
  in 2 windows and 60 of 80 needle skips, with no wrong answer at 262
  tracks (0382, 0383).
- The code left the tree again; the candidate is in `7020743`.

## 2026-12-06: session 96, the invariant engine's version 1, and what sets its bar at NAS scale

Brief `docs/brief-96.md`, checklist `docs/session-96-checklist.md`,
notes "Session 96"; experiments 0390-0393. The ladder engine did not
change; both `regress --strict` runs are identical.

- Version 1 (`query-dense`: a query hashes every triplet it forms) is the
  invariant engine's default, under its 262-track rule (50 hits in 3
  windows, possible 45); it reproduces 0343's row exactly (5,000 right, 0
  wrong, 147 related), and version 0 stays reproducible with
  `--invariant-variant v0` (0390). `invariant-nas` takes the profile.
- At NAS scale, with detections of other recordings sorted by rules fixed
  in advance, the invariant engine's strongest are related by record (The
  Nine's Evol Intent VIP, the Cool Rock remix), above its weakest right
  answers; those with no known relation reach about them, above 40 hits
  in 2 windows on the seen data (0391). The rule derived against the
  latter (67) failed its registration on fresh seeds by one query (R2)
  while no detection of a recording with no known relation was confident
  (R1); the NAS-scale rule stays open (0393).
- The invariant hash keeps 15.9 of its 25 bits per lookup at NAS scale
  (the ladder's 17.3 of 21); chance hits match the postings' spread, and
  the margin is set by the right answers' evidence (0392).

## 2026-12-06: session 97, UnmixDB's open half: the first scores a reader can reproduce

Brief `docs/brief-97.md`, checklist `docs/session-97-checklist.md`,
notes "Session 97"; experiments 0400-0403; reproduction
`docs/research/2026-12-06-unmixdb-reproduction.md`. Both engines, frozen
and untuned, on public generated DJ mixes (UnmixDB, Zenodo 1422385).
Neither engine changed; the harness gained `external-mixes`.

- The split by set (D1): 044, 222 and 281 open (1,212 mixes, 141
  excerpts), 123, 230 and 275 kept unextracted for a later confirmation
  (the user's decision). Defects in the data: 252 labels files without
  audio, and 72 broken `resample-compressor` renders (0400, D3, D6).
- On 3,573 whole plays of 117 recordings, no system made a confident
  wrong entry. The ladder found 2,368, the invariant engine 2,796
  (version 0) and 2,789 (`query-dense`); nearly every found play is
  placed within 1 s at the labelled speed (0401). The ladder stops at
  possible on 800 plays, most of them distorted;
  distortion and speeds past 8% cost every system (0402). The
  262-track collection as distractors adds no wrong entry (0403, not
  reproducible by others).

## 2026-12-06: session 98, a denser reference for the invariant engine

Brief `docs/brief-98.md`, checklist `docs/session-98-checklist.md`,
notes "Session 98"; experiments 0410-0413. The reference's quota of
triplets per second is a value of the invariant engine's design
(`--invariant-variant query-dense+quota-N`); the default (version 1,
quota 20) and the ladder are unchanged.

- Quota 40 doubles the index and nearly doubles the true hits. At NAS
  scale the weakest right answer over the strongest detection with no
  known relation goes from 1.00 to 2.10 on the seen seeds (0412) and to
  3.25-3.34 on fresh seeds under a NAS rule of 128 hits, with no
  confident detection without a known relation and no answer of version
  1 lost (0413). At 262 tracks: 5,018 right, 0 wrong, 87 related named
  (version 1: 5,000; 0; 147; 0411).
- Quota 40 is recommended as the next version, opt-in until the user
  decides (decisions queue item 12); quota 60 exceeds the cost cap.

## 2026-12-06: session 99, Panako 2.1 on UnmixDB's open half, beside the two engines

Brief `docs/brief-99.md`, checklist `docs/session-99-checklist.md`,
notes "Session 99"; experiments 0420-0422; the reproduction note's
Panako section. Panako `f1248f7`, unmodified, at its defaults and at
session 90's T', each mix whole with `monitor`; nothing tuned on
UnmixDB; no engine changed.

- On 3,573 whole plays of 117 recordings Panako finds 2,505 (defaults)
  and 2,543 (T') at a score of 13, with no wrong entry: more than the
  ladder (2,368), fewer than the invariant engine (2,796) (0421).
- It finds fewer plays than version 0 in every effect, timescale and
  speed class within 8%, more past 8% (within its range 0.8-1.2); most
  of its misses get no line naming the right excerpt (0422).
- Stores of the same files differ between runs, and processes sharing
  one LMDB store fail (0420); repeats move single plays, not counts.
- Final checks are in the notes, section "Session 99".

## 2026-12-06: session 100, the invariant engine past 8% of speed

Brief `docs/brief-100.md`, checklist `docs/session-100-checklist.md`,
notes "Session 100"; experiments 0430-0435. An opt-in search over a
wider range of speeds for the invariant engine
(`--invariant-speeds SLOWEST..FASTEST`); the defaults, versions 0 and 1
and the ladder are unchanged.

- Without a search, 0.18 or more of the native true hits survive
  from 0.80 to 1.30, on a turntable and under key lock; the band field
  `f̃1` and the partner box bound a turntable's reach, the event points
  found again and the box key lock's (0430).
- Over 0.80-1.30, version 1 met its registration (0431): no confident answer lost or added inside the old range, the strongest detection without a known relation unchanged at NAS scale, and on
  fresh seed 2037 past 8% 450 and 414 of 480 queries right (turntable,
  key lock) at 262 tracks, 455 and 417 at NAS scale, with no confident
  detection without a known relation, at 1.21 times the search
  time (0432, 0433). Quota 40 failed two bars at NAS scale: one related
  detection past the old range's edge became confident, and its search
  took 1.90 times as long (0433, 0435).
- On UnmixDB's open half (seen) version 1 finds 57 of the 208 plays past
  8% (14 before; Panako 40-42) and loses none within 8% (0434).
- The option stays, opt-in; the decision is the user's (decisions queue
  item 13). Final checks are in the notes, section "Session 100".
## 2026-12-06: session 101, the invariant engine's partners and finer event points

Brief `docs/brief-101.md`, checklist `docs/session-101-checklist.md`,
notes "Session 101"; experiments 0440-0444. Branch `s101-partners`
beside session 100.

- Four choices of an anchor's partners by place, at quota 40's fixed
  density, failed the screening against the loudest two (0441): none
  goes to the protocol; removed.
- Event points refined below a bin and a step (`refined`, a store of its
  own) gained 28% true hits at half-bin speeds (0442) and gave 5,100
  confident right answers under the protocol with no wrong answer, but
  141 of 419 queries named a related version against a bar of 92 under
  their lower derived rule (85); removed, the store kept (0443, 0444).
- The screening gained two damages, a bass boost and clipping; nothing
  else of the code changed. Master (session 100) merged; final checks
  in the notes.

## 2026-12-06: session 102, one statement of the invariant engine's rule

Brief `docs/brief-102.md`, checklist `docs/session-102-checklist.md`,
notes "Session 102"; experiments 0450-0453. Analysis of saved and fresh
reports by `scripts/analysis/rule_candidates.py`; no engine, harness or
default changed.

- Hits times 20 over the reference's quota bring version 1 and quota
  40 close (their derived rules are 50 and 50 at 262
  tracks, 67 and 64 at NAS scale); one threshold, 58, set by version 1
  at NAS scale, costs 61 and 78 seen answers at 262 tracks (0450).
- Registered and run on fresh sweep seeds 2042 and 2043 at both sizes
  and fresh mixes of seed 2044, A58 met every bar: no confident
  detection without a known relation, no sweep answer lost, 1 and 2 mix
  plays lost, no wrong entry (0451).
- On UnmixDB's open half (seen) it does not carry over: quota 40 finds
  2,567 whole plays against version 1's 2,734, with no wrong entry; a
  denser reference adds a median 1.52 times the hits there against 1.74
  on the fresh drum and bass sweeps, the cause not isolated (0452).
- A58 is recorded in `docs/calibration.md` as a candidate statement;
  the ratio to the runner-up failed on seen data; next, hits per window
  beside the reports and a rule on each of 3 windows (0453).

## 2026-12-06: session 103, the invariant engine's band field read across its edges

Brief `docs/brief-103.md`, checklist `docs/session-103-checklist.md`,
notes "Session 103"; experiments 0460-0462. On master beside session
102.

- Without a search, reading the band field `f̃1` in the neighbouring
  band as far as the speed range moves an anchor, or in every band,
  recovers every true hit the band cost within 0.80-1.30 (1.50 times
  the base's past 8%); the partner box is the next bound (0460).
- On fresh sweeps both candidates answer more turntable queries past
  8% (476 of 480 at 262 tracks against 459, 478 at NAS scale against
  463; 234 of 240 over 0.75-1.35 against 152), but lose answers the
  base gives under key lock and inside the old range (at 262 tracks;
  for `band-reach-28-24` at NAS scale too),
  and take 1.9 and 7.4 times the search: both failed their
  registration and were removed (0461, 0462). The strongest detection
  without a known relation at NAS scale held over the registered runs
  (54 hits) but rose from 37 to 42 on the turntable run. The code is
  unchanged.

## 2026-12-14: session 104, refined event points under a fixed rule, and their NAS store

Brief `docs/brief-104.md`, checklist `docs/session-104-checklist.md`,
notes "Session 104"; experiments 0470-0473. On master beside session
105.

- `refined` (event points refined below a bin and a step, session 101)
  is back in the tree, opt-in (`f994921`); `invariant-nas` reads a
  refined store of the collection and refuses a store of the other kind
  of event point.
- Registered again under the base's rules fixed before the run (0470).
  On fresh panels at 262 tracks it answers 43 more damaged queries, 2
  more mix plays and 1 more sweep query than the base, loses 15 (the
  limit), with no wrong answer (0471); the shared panels name a related
  version with the played file left out on 92 queries (the limit, 0472). The NAS-scale bars wait for
  the refined store of the collection, still being built over the NAS
  link at the session's end; session 106 runs them (0473).

## 2026-12-14: session 105, the invariant engine's rule stated window by window

Brief `docs/brief-105.md`, checklist `docs/session-105-checklist.md`,
notes "Session 105"; experiments 0480-0484. On branch
`s105-window-rule` beside session 104.

- `--chain-windows` writes each invariant detection's hits per window
  beside the reports; reruns of the seen panels with it give the saved
  detections, and reports equal apart from timings (0480).
- On seen data, T3-38 (3 windows of at least 5 scaled hits, their sum
  at least 38) kept detections of no known relation out at a lower
  total than A58's and gained 147 and 161 262-track answers (137 and
  158 damaged `robust` queries); the 2-window rules tested let such
  detections through at NAS scale, where one holds windows of 41 and
  36 hits (0481).
- On fresh data T3-38 failed its registration on two bars (at NAS
  scale version 1 made one detection of no known relation confident, at
  exactly 38; quota 40 lost 22 `robust` answers against A58, the limit
  20); on UnmixDB (seen) it finds more whole plays than A58, with no
  wrong entry (0482-0484).
  No default changed.

## 2026-12-14: session 106, refined event points at NAS scale

Brief `docs/brief-106.md`, checklist `docs/session-106-checklist.md`,
notes "Session 106"; experiments 0490-0493.

- The refined store of the NAS collection is complete (40,666 records,
  3.8 GB, of the candidate's front end, no held-out source; 0490).
- Session 104's NAS-scale bars, run with the registered criteria (N2-N4
  also on seeds 2080 and 2081): N1 fails, the smallest
  margin over detections with no known relation on the seen seeds 1.68
  against the base's 2.10 and the bar of 2.31 (seed 2031: Bullet Time
  (Maldini VIP) on The Nine, 125 hits in 3 windows; 0490); N2 and N3
  hold on fresh seeds 2067, 2068, 2080 and 2081 (2,157 right against
  2,153, no confident detection of no known relation; 0491).
- Refined places raise the strongest right detection on 1,955 of 2,700
  seen indexed queries (the weakest right answers by over a third), at
  the same index size and about 11% fewer postings read (0492); on seed
  2031 the weakest right answer fell and Bullet Time rose. `refined`
  left the tree again (`dbd3e1f`); its stores stay on disk for the
  user (0493). No default changed.

## 2026-12-14: session 107, the two engines together

Brief `docs/brief-107.md`, checklist `docs/session-107-checklist.md`,
notes "Session 107"; experiments 0500-0505.

- `--ladder-count` (opt-in, harness only, `invariant::ladder_count`)
  counts the ladder's exact pair hashes at each invariant detection's
  alignment and fitted speed, by window, against four decoys (0500).
  Right answers hold a median of 777-1,030 pairs, detections of no
  known relation a median of 0; related recordings keep as much as
  the ladder's own search gives them (The Nine's Evol Intent VIP up to
  361; 0501).
- A joint rule registered before the fresh runs (the ladder alone
  confident, or an invariant detection of 10 hits with 576 ladder
  pairs in 3 windows of 20; 0502) met J1-J5 on fresh seeds 2090-2093
  at 262 tracks and NAS scale: 475, 475 and 476 of 480 turntable
  queries past 8% (invariant engine 452-460), inside the range as the
  ladder, no confident detection of no known relation, the VIP
  confident only where the ladder alone is; the count costs 0.2 s per
  NAS query (0503, 0505). On UnmixDB's open half it adds 11 whole plays
  to the ladder's 2,368 (invariant engine 2,832; 0504). Kept opt-in;
  0505 lists what a product use would need. Runs at nice 15 from
  06:18 (D10).

## 2026-12-14: session 108, the union "A58 or T3-44" on fresh seeds

Brief `docs/brief-108.md`, checklist `docs/session-108-checklist.md`,
notes "Session 108"; experiments 0485-0487. On branch
`s108-union-rule`.

- T3's setting was fixed from seen data before any fresh render: 44
  scaled hits, the strongest detection of no known relation seen (38)
  times the last jump of that maximum (38 / 33), rounded up (0485).
- On fresh sweeps at both sizes, `robust` and mixes, the union met
  every bar for both profiles: no detection of no known relation
  confident, none of A58's answers lost, +83 and +112 `robust` answers
  (0486). On UnmixDB's open half (seen) +94 and +127 whole plays, no
  wrong entry (0487).
- It is the candidate statement of the rule in `docs/calibration.md`.
  No default changed.

## 2026-12-15: session 109, a NAS-scale panel of new recordings

Brief `docs/brief-109.md`, checklist `docs/session-109-checklist.md`,
notes "Session 109"; experiments 0510-0514. On branch `s109-nas-panel`.

- The query ledger (`scripts/analysis/query_ledger.py`) reproduced the
  adviser's exposure count: 125 of 131 clusters of the new draws and 38
  of 39 held-out ones had served before (0510).
- `invariant-nas panel` (opt-in) searched 540 recordings never used as
  queries, one per cluster: 80 present under damage, 400 whose cluster
  was removed from the index, 60 with their relatives kept (0511, 0512).
- P1-P4 held: "A58 or T3-44" answers 30 more damaged queries than A58
  in 27 clusters, 14 more than R50, none lost. A1 failed for R50, A58
  and U: three absent recordings are confident on a same-titled rip,
  bootleg or version with no qualifying verdict (the ladder, without a
  bar, on two of them; 0513). Six pairs in five entries go to the user
  for listening. No default changed.
- Secondary (0514): under quota 40 the union's gain is +70 over A58;
  0.80..1.30 changes no confident detection.

## 2026-12-15: session 110, the two engines' agreement on file and timing, disproved

Brief `docs/brief-110.md`, checklist `docs/session-110-checklist.md`,
notes "Session 110"; experiments 0520-0523. On branch
`s110-agreement`, after an outside review of the record.

- The clause G (a version 1 detection of 50 hits in 3 windows and a
  ladder detection of 60 hits on the same file, 10 s shared, positions
  within 0.100 s at both ends) was registered before any control. Its
  replay on UnmixDB's open half reproduces the review's counts exactly:
  2,838 whole plays against J's 2,379 (0520).
- On the controls "J or G" accepts related versions that J does not:
  The Nine's Evol Intent VIP on 9 queries of NAS sweep 2031 and 297
  acceptances of related files on the shared panels, against clause A
  alone there (0521). G ends (0523). None of the measured position and
  speed differences separates related from right files (0522).
- `--positions` (opt-in) writes each sweep and scan detection's place;
  `scripts/analysis/agreement.py` scores reports by J, G0, G and the
  ceiling. No default changed.

## 2026-12-15: session 111, the invariant engine's search made cheaper

Brief `docs/brief-111.md`, checklist `docs/session-111-checklist.md`,
notes "Session 111"; experiments 0530-0534. On branch
`s111-search-cost`.

- A profile by stage (opt-in, the cargo feature `search-profile`) put
  most of a NAS-scale query's search in the line fit (0530). Three cuts
  that keep every line, chain and detection (0532): a span table, no
  scoring of clusters that cannot win, each slope's hits listed once.
- Version 1 over 0.80..1.30, one thread, NAS scale: 0.99 s per 30 s
  query against the base's 3.00 s; default range 0.60 s against
  2.06 s; peak memory unchanged; reports equal to the base's on every
  seen panel and on the fresh seed 2120 (0534).
- The hash's time-order bit is set exactly when the ratio's level is at
  most 31: 24 bits, not 25
  (0531). A pitch band chosen by support would move one NAS-scale
  detection across the rule, a copy of the right recording (0533).

## 2026-12-15: session 112, the union in the harness

Brief `docs/brief-112.md`, notes "Session 112", experiments 0540-0542,
branch `s112-union-in-harness`.

- "A58 or T3-44" is an opt-in harness rule, `--invariant-rule
  a58-or-t3-44`; replaying session 108's fresh runs under it gives the
  same detections, the script's level on each, and 0486's totals; with
  it off, step 1's code wrote reports equal to the base build's apart
  from timings (0540).
- Invariant reports record how they were made; a design without a rule
  of its own needs `--invariant-rule`; the scoring scripts are in
  `scripts/analysis/` with key joins and reproduce every earlier total
  (0541).
- The outside review's count of the union's cost on related versions
  reproduces: 159 and 124 of 419 queries against A58's 120 and 65
  (0542). The union as a default is the user's decision (decisions
  queue item 14). No default changed.

## 2026-12-15: session 113, a second search limited to the ladder's unconfident stretches

Brief `docs/brief-113.md`, checklist `docs/session-113-checklist.md`,
notes "Session 113"; experiments 0550-0555. On branch
`s113-scheduled-search`, after an outside review of the record.

- `--stretches` (opt-in) limits an invariant search to the 10 s windows
  of a query's stretches; `--search-work` counts what each search reads.
  The stretches come from the ladder's report only
  (`scripts/analysis/schedule.py`): S1, its detections of 60 hits or
  more below confidence; S2, everything its confident detections leave;
  padded 10 s (0550).
- No gain of the full search lay mostly under a confident ladder play: S2 kept
  all 680 gains measured, reading 77% of the postings on UnmixDB's open
  half, 64% and 86% on fresh mixes, 3.4% on the development mixes at
  NAS scale. S1 kept 485 of 539 on UnmixDB (25% of the postings) and 49
  of 140 past 8% (0551-0554).
- The registered bars held on fresh seed 2130, F1 on a single gain
  (0552). No schedule accepted a file the full search did not. No
  default changed (0555).

## 2026-12-15: session 114, where each engine wins on new recordings, against a ladder of the same range

Brief `docs/brief-114.md`, checklist `docs/session-114-checklist.md`,
notes "Session 114"; experiments 0560-0562. On branch
`s114-engines-on-new-recordings`, after an outside review of the record.

- Predictions from the record, registered before the draw: 100
  recordings never used as queries, 22 queries each (`robust`'s
  recipes), searched at NAS scale by version 1 (default range and
  0.80..1.30), the default ladder and the ladder with 55 extra rungs
  (0.70..1.30) on the same renders (0560).
- The invariant engine wins under a 2% pitch ride (+70 points), noise
  at 0 dB (+22) and equal-level blends (+12.5, a reversed prediction);
  it is level on control, key lock inside 8% and blends at -6 dB, and
  loses every needle skip the ladder answers (-36; 0561).
- Beyond 8% the ladder with 302 rungs answers as many plays as version
  1 on 0.80..1.30 (776 against 775 of 800) at 2.6 times its search time
  per query, and on the pitch ride, noise and blends no more than the
  default ladder (0562). Version 1 makes 20 confident detections of
  unresolved files inside the range, the ladder 4 (4 shared), in 3
  clusters; they go to the user for listening. No default changed.

## 2026-12-15: the listening of the invariant engine's unresolved pairs

The user answered a pack of ten questions by ear (answer log records
122-133) and approved the lines that follow from the answers.

- **Verdicts** (`docs/pair-verdicts.txt`, ten lines). `same`: Technical
  Itch - Relic and its MSXEP005 rip (one has a cut or a skip); Kaos &
  Siren - Pathogen and the ER-1636 rip. `different`: Blej and its
  Synergy Bootleg (the same drum and synth layers, other music);
  Submarine Tune's two mixes (alike but for a few seconds after 5:30);
  Pathogen and 3zb-gangstep-dnb's upload; the Mysterons' A1 and A2;
  Sketch Offender and the minimix (which plays another version); The
  Nine and Bullet Time (Maldini VIP) [CUT]; Karma Sutra and Hazey Bass;
  Champa B's Handle Of Reality and Haunted Spaces.
- **Same titles** (`docs/same-titles.txt`, three lines): Submarine Tune,
  Pathogen's other upload, the Mysterons' pair.
- **On the pairs.** Karma Sutra and Hazey Bass share the bass sample,
  breaks and much else and feel alike, but are two tracks, so no title
  credit. Champa B's two tracks hold one identical minute (A 1:30-2:52,
  B 3:34-4:55 by the alignment) with different music before and after;
  the question was answered unsure and settled as `different` from the
  user's description. The user suspects that the [CUT] upload of Bullet
  Time was taken from a DJ mix that blends The Nine in. The alignments
  fit that (one stretch of 21 s, B 1:44-2:05, at -3.5%), but a sample is
  not ruled out.
- **What it changes.** Notes added to 0484, 0493, 0513 and 0562; no
  registration's outcome moves. Refined event points would have met N1
  (3.16 against 2.31), so their stores are kept (decisions queue item
  12). Of session 109's three absent recordings with an error, one
  stays: Blej's bootleg.
- **Clusters.** `clusters --from-peaks --reuse-pairs`: 286 clusters (284
  before), the two new ones being Relic's and Pathogen's two files; no
  other cluster changed. Before and after are in
  `work/listening-2026-12-15/`.
- **Regressions** (build `s114-final`): `regress session-78-linux` and
  `session-78-linux-nas` report no changed report and the same
  calibration figures; only the inputs differ (verdicts, same titles
  and, at NAS scale, clusters), so `--strict` against those baselines
  now fails by design. The same reports are saved as the baselines
  `listening-2026-12-15-linux` and `listening-2026-12-15-linux-nas`:
  later sessions compare against these.

## 2026-12-16: session 115, refined event points registered again on new recordings

- **Restored and checked** (0570): `refined` back on today's tree
  (`3c66ca3`), reproducing session 106's seen NAS sweep 2031 exactly,
  the base unchanged, the wrong store refused.
- **Registered** (0571, `5b27aac`): 200 present and 300 absent new
  recordings, 20 queries each, base `query-dense+quota-40` against
  `refined+query-dense+quota-40` under the union at quota 40.
- **Outcome** (0572, 0574): +97 damaged answers net (84 clusters up,
  14 down), +91 of them at the half-bin speed; no clean loss; no new related
  version; S1 117 of 419. Failed A1: 8 confident unresolved
  query-file pairs the base does not make, all on relations the base
  also reports. The code left the tree again (`fae87cb`).
- **Secondary** (0573): at quota 20 refinement gains 83 damaged
  answers against version 1, with the same pattern.
- A1 was one-sided (8 pairs added, 10 dropped), a defect of the
  registration (0574). The refined stores stay for a joint registration
  with session 121's pooled-3 (decisions queue item 12); ten
  unresolved file pairs for listening are in the notes "Session 115".

## 2026-12-16: session 116, evidence across a break in a play

Brief `docs/brief-116.md`, checklist `docs/session-116-checklist.md`,
notes "Session 116"; experiments 0580-0583. On branch
`s116-across-breaks`.

- `--break-lines` and `--second-grid` (opt-in) write the invariant
  engine's lines before chaining and a second search on windows moved
  5 s; `scripts/analysis/breaks.py` pools two segments across one break
  and scores the panel. Reports unchanged without them.
- On 423 new recordings at NAS scale pooling held every registered bar
  at quota 40: 95 of 100 midpoint needle skips (U 0, the ladder 25), 94
  long cue jumps, 77 loops, nothing lost, no file U does not name on the
  recording's control (0582, 0583). The moved grid answers skips near
  either end (99 of 100) but failed its error bar by one relative per
  configuration. Group (d) pairs listed for listening. No default
  changed.
- Added 2026-12-17: with the same pooling for the ladder and cuts
  placed at random, the ladder leads across breaks (364 of 400
  against 245; 0662-0663); the recovery counts above are from 30 s
  excerpts (design note 43).

## 2026-12-16: session 117, which triplets the reference keeps, under equalisers and filters

Brief `docs/brief-117.md`, checklist `docs/session-117-checklist.md`,
notes "Session 117"; experiments 0590-0591. On branch
`s117-reference-selection`, one of tonight's sessions on how far the
invariant engine can get.

- Where the high-pass hits go (0590): at quota 40, of about 50
  candidates per second, half lose their anchor and a quarter the
  choice of partners; the quota keeps 3.27 of the 3.78 that hash
  alike, so an index of every candidate gives only 1.16 times the true
  hits. The top octave loses a third of its anchors on clean audio too.
  Under a bass kill and a low-pass at 2 kHz the engine keeps 47% and
  69% of its clean true hits.
- An upper zone for partners (+7.6% under the high-pass) and a reserve
  of 8 upper slots in the quota (+1.1%) failed the registered +15%
  (0591) and left the tree (commit `42ee611`). The decomposition, the
  bass kill and the low-pass stay in `event-survival --before-quota`; the panel
  command gains `bass-cut-250hz`, `bass-kill-26db`, `low-pass-2khz` and
  `broadcast`. No default changed.
## 2026-12-16: session 118, the invariant engine first and the ladder on the rungs it names

Session 118 (`docs/brief-118.md`, experiments 0600-0605) ran the
invariant engine first (quota 40, union) and let the ladder search each
10 s window inside its counted runs only on the rungs near its
confident answers, every rung elsewhere and at the runs' edges, and a
proposed file's windows again on every rung where the ladder did not
confirm it, under the ladder's own rule (`--rung-schedule`, opt-in).

- At NAS scale, by a linear model, 99.7% of the ladder's search CPU
  grows with the rungs; the invariant search costs 31% of it (0600).
- The ladder kept every confident play (118 on the development mixes
  at NAS scale, 37 at 262 tracks, 651 on 64 new mixes of seed 2180),
  at least 99.77% of the confident seconds, and added nothing; with
  every rung chosen its reports were the full ladder's (0603, 0604).
- By the registered charge the cascade's search cost 75.8% of the
  ladder's (version 1, quota 20: 61%): it failed the registered 75%
  and the session's 50%; at 262 tracks the process CPU differed
  little, on shared CPUs (0603-0605). The schedule left the tree
  (`bb5ae19`); decisions queue item 15 holds an ADR sketch and advises
  against adoption.
- Reviews: Codex `gpt-6.2-sol` (high), three, no fallback.

## 2026-12-16: session 119, the night's merges and the composed candidate beside the ladder

Brief `docs/brief-119.md`, checklist `docs/session-119-checklist.md`,
notes "Session 119"; experiments 0610-0616. On branch
`s119-composed`.

- Sessions 115, 117, 118, 120 and 122 merged, each with the checks.
  Only pooling (116) and A40 or T3-36 (122) had passed their bars, so
  only those two were composed (0610).
- Pooling across a break is in the harness, opt-in (`--pool-breaks`,
  with `--invariant-rule a40-or-t3-36`). It decides as the registered
  script on 183,134 decisions (0612).
- The composition C (quota 40, A40 or T3-36, pooling) was registered
  (0611) and run once on 485 new recordings at NAS scale, all systems
  on the same renders (0613). C gained 483 answers and lost none. On
  the present arm it answered 1,580 of 2,100 queries against 1,097 for
  quota 40 under the union, 1,126 for version 1 and 1,394 for the
  ladder. The three midpoint breaks carry that total (+215 against the
  ladder; without them C trails by 29), and the panel's conditions and
  weights say nothing about ordinary mixes. C failed K4 as registered:
  pooling made one new detection, Concord Dawn - Morning Light named as
  its ChaseR Bootleg, a pair with no record of shared audio that the
  base already names on another condition of the same recording. So C
  is not admitted.
- On fresh mixes C found 284 of 307 plays with no wrong entry (the
  ladder 289), and on the development mixes all 40 lines (0614).
  Taking C's answers first and leaving the rest to the ladder is
  estimated at 1,813 of 2,100 for 31.5-56% of the ladder's search
  (0615).
- Recommendation (0616): the rule without pooling as the next research
  base, both opt-in; whether pooling joins it is the user's choice
  (decisions queue item 16). No default changed. The query ledger now
  lists 4,493 exposed clusters. On the panel's absent and relatives
  arms the ladder names a group (d) file on 9 absent and 69 relatives queries against C's 6 and 102, and makes no pair without a record (0618).
- Added 2026-12-16 after session 124: with the same pooling for both
  engines and cuts placed at random, the ladder leads (364 of 400
  breaks against 245; 0662-0663), so the +215 on the midpoint breaks
  above is the pooling's.
- Added 2026-12-17 after sessions 127 and 130: the damaged leads above
  are on 30 s excerpts; on plays of 60 s only noise at 0 dB met the
  registered lead (0691), and on pieces of real mixes the
  engines differ by one piece in 161 at 60 s (0721). Design note 43.

## 2026-12-16: session 120, the second record under a blend

Brief `docs/brief-120.md`, checklist `docs/session-120-checklist.md`,
notes "Session 120"; experiments 0620-0623. On branch
`s120-second-record`, one of the night's sessions on how far the
invariant engine can get.

- With a louder record's event points taken out at its true place, a
  blend's quieter record would gain 18-51% true hits (0620, seen).
- A second pass built on that (a confident detection's stored points
  mapped through each window's line and removed, the triplets formed
  again, the pass levelled by itself) was registered on 427 new
  recordings at NAS scale (0621). Under the base it found both records
  in 4 more of 200 equal-level blends against a bar of 8 (6 of 600
  against 10); under version 1, the secondary, it passed every bar
  (14 and 23). Neither changed a first-pass answer or added a wrong or
  related detection (0622). On the three development mixes (seen) it
  found no missed track and added 11-18 s of two records at once per
  mix, at more than the first search's time (0623).
- The variant failed its registration and left the tree (`3cb5bbe`
  holds it); a panel's partner of its own arm stays in the harness. No
  default changed.


## 2026-12-16: session 121, steadier event points in the upper octaves

Brief `docs/brief-121.md`, checklist `docs/session-121-checklist.md`,
notes "Session 121"; experiments 0630-0636. On branch
`s121-upper-octaves` from `c1ae520` (session 117's branch), one of
tonight's sessions on how far the invariant engine can get.

- Why upper points are lost (0631): the grid's phase. With the excerpt
  half a step off the reference's grid of steps, the top octave loses
  31% of its event points (on the grid 2%), nearly all beaten in their
  tile by a near-equal peak whose order the sampling decides.
- Four front ends screened at version 0's density (0632). Each step's
  energy as the largest of three analyses (`pooled-3`) won: +45.5% true
  hits under the high-pass, +26.6% under the bass kill; on 24 other
  recordings +48.8% and +24.8% (0633). Longer upper atoms failed.
- Under the 262-track protocol (0635) `pooled-3` answers 53 more
  `robust` queries under the union with nothing wrong, but names a
  related version on 103 shared-panel queries (bar 92, base 87):
  fails. In a fifth of the NAS collection (0636), at the thread's
  request, it answers 64 more damaged queries but fails on one
  unresolved relative and on strangers' hits rising faster than the
  right answers'.
- `pooled-3` and `smoothed-216` left the tree (commit `9cc08eb`). Session 123's merge keeps them in the tree, opt-in, because the NAS store of refined places on pooled-3 (`work/invariant/peaks-nas-pooled-3-refined`, 0655) is built and read with that code; pooled-3 remains a failed registration.
  `event-survival --lost-points`, `invariant-store --first` and
  `invariant-nas --collection-files` stay, opt-in. No default changed.

## 2026-12-16: session 122, the invariant engine's rule derived again after the listening

Brief `docs/brief-122.md`, checklist `docs/session-122-checklist.md`,
notes "Session 122"; experiments 0640-0644. On branch
`s122-rule-after-listening`.

- With the verdicts of 2026-12-15 (Bullet Time and The Nine now group
  (c)), the strongest strangers with no record of shared audio reach
  42 scaled hits in T3 for version 1 and 28 for quota 40 (56 hits):
  their hits grow far less than twice with the quota (0640).
- 0485's procedure again: version 1 would need 54 for both clauses
  and keeps the union; quota 40 gets A40 or T3-36 (0641).
- Registered and run once on 777 recordings at NAS scale, 772 never
  queried before (0642,
  0643): every bar held, +61 damaged answers over the union in 50
  clusters, none lost, relatives +10. Quota 40 under it passes version
  1 on the same renders (676 against 659 of 1,050). The recommendation
  and its admission question for session 119 are in 0644. No default
  changed.


## 2026-12-16: session 123, refined places with pooled steps, and one store for both readings

Brief `docs/brief-123.md`, checklist `docs/session-123-checklist.md`,
notes "Session 123"; experiments 0650-0655. On branch
`s123-pooled-and-refined`, one of tonight's sessions on how far the
invariant engine can get.

- The refinement runs unchanged on pooled-3's energies; the plain
  parabola places a burst as precisely as on one analysis (0650).
- In true hits per second the two compose almost multiplicatively on 48
  recordings: +43.6% at the half-bin speeds and +59.5% under the
  high-pass against the base, 0.96 and 0.97 of the product's gain (0651). The
  registered bar AU3 failed on the 2 kHz low-pass alone, where pooled-3
  loses 2.3% by itself; by the registration the pair does not add up.
- At 262 tracks under the union the pair answers 1,904 of 2,600 `robust`
  queries, 24 more than pooled-3 (+34, -10) and 77 more than the base,
  one more mix play, and every indexed sweep query, with no error added or
  dropped in either direction (0652). The registered Q1 failed for want
  of room: every arm answers all of sweep 2212's half-bin queries.
- A store of refined places serves a profile with whole places with
  identical results (`--invariant-refined-records`, 0650, 0653), so the
  next NAS store can hold refined pooled places and serve both
  (decisions queue item 17). The analysis costs pooled-3's; identical
  output saves 4-10% (0654). No default changed.
- At an equal count of related versions named on the shared panels
  (87: the base under rule 100, pooled-3 under rule 117), pooled-3
  answers 12 fewer `robust` queries and 18 fewer present queries in
  session 121's NAS panel, but 14 and 21 more under the high-pass; at
  the base's operating point its overall gain at a fixed rule was a
  lower threshold (0656, seen data). 0655's registration now derives
  each front end's own rule first and counts both directions.

## 2026-12-16: session 124, the same pooling across a break for the ladder

Brief `docs/brief-124.md`, checklist `docs/session-124-checklist.md`,
notes "Session 124"; experiments 0660-0663. On branch
`s124-matched-pooling`.

- The ladder's first-pass lines written opt-in (`--ladder-lines`), its
  detections unchanged; session 116's pooled rule applied to them with
  the ladder's amounts (lines of 20 hits, sides of 80, total 240). On
  seen midpoint skips it answers 145 of 150 against 55 (0660).
- Registered and run once on 224 new recordings with cuts placed at
  random (0661, 0662): +57 of 400 breaks (307 to 364), nothing lost, no
  new file; every bar held. The invariant engine with the same pooling
  answers 245: the gain across breaks is the pooling's (0663).
- Decisions queue item 18: the ladder's pooling in the product, after a
  test on real mixes. No default changed.

## 2026-12-17: three decisions, and a listening pack of the pairs sessions 115-122 left open

- The user approved a registered test of the ladder's pooling on real
  mixes (decisions queue item 18) and quota 40 under A40 or T3-36,
  without pooling, as the base of further invariant work, opt-in (items
  12, 14, 16). No default changed.
- `work/listening-2026-12-17/` holds 13 questions, aligned with `pair`
  and served by `audition`: Concord Dawn - Morning Light and its ChaseR
  Bootleg (0613), The Heather and its BS7 Mix (0643), two rips of
  Terminal 2 (0636), Funktion and its Marky & Bungle Remix (0640), and
  nine pairs of sessions 115-120. Version 1's three strongest
  strangers were left out: the research base is now quota 40, and
  `pair` finds no alignment of 40 hits or more for them.
- The test on real mixes needs mixes the rules allow: 0065's candidate
  mixes have no role until the user gives them one (queue item 6).
- The NAS store of refined pooled event points was completed on
  2026-12-16 at 13:34: 40,666 records, none failed (item 17).

## 2026-12-17: the listening of the pack of 13 pairs

The user answered all 13 questions (`work/audition/answers.jsonl`, 134 to
150; comments edited in `work/audition/listening-comments-2026-12-17.md`).
The verdict lines that follow are proposals until the user approves them
(`work/listening-2026-12-17/proposed-pair-verdicts.txt` and
`proposed-same-titles.txt`); no file under `docs/` that scoring reads has
changed.

- **Same recording:** Pinball and its 2024 remaster.
- **Another version under one title** (naming either is right): the two
  rips of Terminal 2, Archive and its VIP (after some hesitation), the
  two versions of Energy, Rising and Rise, Kloakin Devices and the vocal
  mix, Made In Two Minutes (edit and remix), The Lycan Revisited and
  Autopsy.
- **Different versions** (naming the other is wrong): Morning Light and
  its ChaseR Bootleg, The Heather and its BS7 Mix, Funktion and its Marky
  & Bungle Remix, Dead Limit (VIP and halftime edit), Mind Control and
  its VIP.
- Morning Light's bootleg shares the vocal, synth and melody but not the
  beat, so the pair that failed K4 (0613) shares audio and is a wrong
  version, not a stranger. The user adds that a match by title is still
  worth having for the product.
- The user knows of no own mix with a remembered skip. Some of the NAS's
  live sets may be searched for the ladder's pooling in the future, not
  in the night of 2026-12-17 (decisions queue items 6 and 18).

## 2026-12-17: session 125, the ladder's pooling on the real material we may search

- On the three development mixes at NAS scale every qualifying pair
  overlaps a play the ladder already names; pooling adds nothing and names
  no file there, also with every played recording left out (0671). Seen
  material only: no yield. On the shared panels it failed its error bar:
  13 occurrences of other remixes of one record at 242-272 hits, files
  the ladder names on other queries of the same scenarios (0673).
- On generated mixes one break never cost the ladder a play of 2 minutes
  or more (0 of 386); it costs plays of 20-45 s often (0672).
- The product code is not recommended; 0674 holds the expected gain per
  hour and a protocol for released sets (decisions queue item 18).
  Design note 35, notes "Session 125".

## 2026-12-17: session 126, refined pooled event points against the research base at the collection's size

- The NAS store of refined places on pooled-3 checked (40,666 records,
  ten extracted again byte for byte) and searched for the first time.
- Rules on seen data at R's count of related versions (0680): the pair
  keeps R's rule (175 of 419 against 181), pooled-3 alone one hit more.
- Registered on 200 present, 300 absent and 23 relatives clusters never
  used (0681, 5,753 queries per system): the pair met every bar, 1,854
  present answers against R's 1,704 (+75 under the high-pass, +74 other
  damage; 30 s excerpts), no new recording-file pair on the absent arm;
  pooled-3 alone met every bar with +72 (0682). Wall time and memory
  similar on a shared machine; the analysis costs about three times
  version 0's in a synthetic probe (0683). The pair is recommended as the next
  research front end (decisions queue items 12 and 17); one new
  unresolved relative pair (two files of catalogue RBDB 001) is for the
  user's ear. Notes: "Session 126" in `docs/session-notes.md`.

## 2026-12-17: session 127, does the invariant engine's lead survive a longer play?

Brief `docs/brief-127.md`, checklist `docs/session-127-checklist.md`,
notes "Session 127"; experiments 0690-0694. On branch
`s127-longer-plays`.

- Panels can play each excerpt at several lengths, every shorter play
  cut from the middle of the longest (`lengths_seconds`, `--lengths`);
  30 s panels render as before.
- Registered on 120 new recordings at 30, 60 and 90 s (0690): R's lead
  over the ladder survives at 60 s on one of four conditions, noise at
  0 dB (44 against 9 of 120); the ride, clipping and the blends are
  level or the ladder's (0691, 0693). On mixes whose plays ride, both
  engines find every indexed play (0692). R's lead under noise begins
  between +6 and +3 dB of signal over noise (0694, descriptive).
- Decisions queue item 19: the invariant engine's future. No default
  changed.

## 2026-12-17: session 128, where short plays, broadcast sound and blends are first lost

Brief `docs/brief-128.md`, checklist `docs/session-128-checklist.md`,
notes "Session 128"; experiments 0700-0705. On branch `s128-first-loss`.

- On broadcast, clipping and blends both engines lose answers as linked
  chains short of their rule's total; no loss is a failure to link
  (0701). Broadcast's cost is its fast compressor, at the anchors;
  lowering the rule to recover it would not be safe (0702).
- Short plays are lost to the 10 s windows; a second grid of windows
  (`--second-grid`, configuration only) turns R's deficit of 8 short
  plays against the ladder into a lead of 2 on seen recordings, with no
  wrong entry (0703, 0704): a candidate for a later registration.
- UnmixDB's open half (seen): R 2,795 of 3,542 audible whole plays, the
  ladder 2,368, no wrong entry; the commands are in the reproduction
  note (0705).
- `grid` runs under `--engine invariant`; broadcast's stages are opt-in
  panel conditions and `event-survival --broadcast-parts` damages. No
  default changed.

## 2026-12-17: session 129, a second grid of windows for both engines

Brief `docs/brief-129.md`, checklist `docs/session-129-checklist.md`,
notes "Session 129"; experiments 0710-0713. On branch
`s129-second-grid-both`.

- The ladder gets a second grid of windows in the harness by a 5 s
  silent lead (`--ladder-second-grid` in the NAS panel, `--scan-lead`
  for `scan`); the panel plays brief plays between two passages of a
  recording the index leaves out, cut or faded (`amid<n>s-cut`,
  `amid<n>s-fade`). No default changed; `regress
  listening-2026-12-15-linux --strict` equal.
- Registered on new recordings at NAS scale (0711, 0712): both engines'
  second grids pass every bar: +141 of 900 brief plays for the ladder,
  +136 for R, nothing lost, no confident group (d) detection on the
  absent arm, one unresolved pair each on seen recordings (measured
  shared material). Given the same grid the ladder finds 63 brief plays
  R misses and R 2; R's lead in 0704 came with the grid, and faded short
  plays remain R's weakness.
- The development mixes (seen, 0713): nothing added or lost for either
  engine; all 40 referenced lines were found already.
- Decisions queue item 1 gains the second grid as a third answer beside
  B(15) and A(20); the shared-material test of it is the next step.

## 2026-12-17: session 130, seconds of a real mix each engine needs

Brief `docs/brief-130.md`, checklist `docs/session-130-checklist.md`,
notes "Session 130"; experiments 0720-0724. On branch
`s130-seconds-of-real-mix`.

- The three development mixes (seen) cut into 2,317 pieces of 10-90 s
  and each searched at NAS scale by R, the ladder and version 1 on the
  same samples (`invariant-nas pieces`).
- Registered primary (0720, 0721): at 30 s R answers 185 of 196
  one-track pieces, the ladder 163: +11.2 points [+5.0, +18.1], R the
  more sensitive. At 60 s 161 against 160 of 161; nothing confident at
  10-20 s for either; no confident group (d) file (0722).
- On the pieces only R answers, the lead is the rule's: the ladder
  counts the right file there at 91-239 hits against 240, and at 15 and
  20 s it ranks the right file highest more often than R. R's search
  costs a third of the ladder's (0723). Excerpts of three seen mixes of
  one style. No default and no decision changed (0724).

## 2026-12-17: session 131, the pair on every test of the night

- Session 126's pair (refined places on pooled-3 under R's rule), frozen,
  run once on the material sessions 127, 128 and 130 searched with R and
  the ladder, registered before any run (0730).
- At 60 s it leads the ladder under heavy noise only (1 of 6 conditions,
  as R), meets the registered criterion for closing R's high-pass deficit
  (118 against 120) and not
  broadcast's (108 against 119) (0731). Real pieces of 30 s: about 10
  points over the ladder, level with R (0732). Whole mixes: every real
  track by all three; generated short plays 127 against R's 122 and the
  ladder's 141 (0733). UnmixDB: 2,835 against 2,795 and 2,368 (0734). Other files
  named: one unresolved VIP pair (P2 and R) and documented relatives;
  no wrong entry in generated mixes or UnmixDB.
- Judgment (0735): the front end improves R at short damaged audio and
  does not change what the engine is good for; past a minute of play and
  over whole mixes the ladder answers as often or more. Notes: "Session
  131" in `docs/session-notes.md`.

## 2026-12-17: session 132, both engines at an equal cost in related versions named

Brief `docs/brief-132.md`, checklist `docs/session-132-checklist.md`,
notes "Session 132"; experiments 0740-0743. On branch `s132-equal-cost`.
No search: saved reports only (`scripts/analysis/equal_cost.py`).

- Matched on the shared panels (0740): the ladder at 131 hits in 3
  windows names 181 related versions, as R; R raised by 21 hits names
  105, as the ladder at 240.
- Registered primary (0741): at the ladder's 131 (R at its own rule), R - L on session
  127's 30 s queries is -2.2 points [-5.8, +1.5] (own rules +10.9),
  inconclusive; real-mix pieces of 30 s -1.5. The ride and heavy noise
  stay with R at both matched points; the ladder leads at equal cost at
  60 and 90 s, on session 119's panel and on `robust`.
- Strangers (0742): on 8,540 absent queries the lowered ladder names 6
  unresolved group (d) pairs against R's 3; read post hoc by file
  names, one is an unrelated recording at 155 hits, above the lowered
  rule, while R's rule stands just above its strongest (1.07 times).
- A second, lower ladder level is written up as decisions queue item 20
  (no change recommended now). Dated notes in 0613, 0618, 0721 and
  design note 42 (0743).

## 2026-12-17: session 133, the night's merges and where the invariant engine stands

Brief `docs/brief-133.md`, checklist `docs/session-133-checklist.md`,
notes "Session 133". On branch `s133-merge`.

- Sessions 125-132 and 134 merged, each with formatting, clippy and
  its crate's tests. On the first five branches (`ad112d3`) and on the
  eight of 125-132 (`0d2701b`) `scripts/check.sh` passed and both strict
  regressions were equal to their baselines apart from timing; the final
  state's checks are in the notes "Session 133". Sessions 135 and 136
  are not merged here.
- The query ledger lists 5,488 exposed clusters (4,493 before; sessions
  126, 127 and 129 drew new recordings).
- Design note 43 reads the record for a reader who knows none of it: the
  invariant engine's lead over the ladder on plays of a minute or more
  is heavy noise (0691, 0693, 0694). Most of its gains on the controlled
  panels were at 30 s and mostly come from a rule that names more
  related versions (0741); UnmixDB also showed a gain on short plays
  inside generated mixes, at the engines' own rules (0705). Given the
  same second grid the ladder finds more short plays (0712). On the
  NAS-scale pieces its search costs a third of the ladder's (0723).
  Dated notes point to it from the older summaries.
- The decisions queue states the night's evidence once per item, with
  one recommendation each. No default changed.

## 2026-12-17: session 134, what the second grid costs, and a lower threshold matched to it

Brief `docs/brief-134.md`, checklist `docs/session-134-checklist.md`,
notes "Session 134"; experiments 0760-0763. On branch
`s134-second-grid-cost`. No new recording drawn.

- Harness (opt-in): `shared --only-index`, second grids for `shared`
  (both engines) and for `invariant-nas pieces` (the ladder).
- Cost (0760): on the shared panels' development halves the ladder's
  second grid names a related version on 109 of 419 queries (240 alone:
  105), R's on 197 (181). Matched: the ladder without a grid at 187
  hits names 107.
- Registered primary (0761): on 0712's 900 brief plays the grid at 240
  finds 777, the ladder at 187 finds 637: +15.6 points [+13.3, +17.8],
  favours the grid. A lower threshold buys 1 brief play (636-637 from
  60 to 280 hits).
- Strangers (0762): nothing named on the absent arm by any system; the
  grid keeps the margin (126 hits), 187 cuts it to 73 and names more
  unresolved relatives. Seen real-mix pieces: the grid answers 120 of
  209 pieces of 20 s (the first grid's 3 windows none), the lower threshold 20 more of 196 at 30 s.
- Recommendation (0763, decisions queue items 1 and 20): the second
  grid for short plays after one more registered step; no lower level.

## 2026-12-17: session 135, the strongest stranger on 3,000 new absent recordings

Brief `docs/brief-135.md`, checklist `docs/session-135-checklist.md`,
notes "Session 135"; experiments 0770-0773. On branch
`s135-stranger-tail`. Script `scripts/analysis/stranger_tail.py`; no
crate changed.

- 3,000 recordings never exposed, each left out of the index with its
  cluster; one intact 30 s excerpt each, 996 also blended; the ladder
  and R with and without their second grids (0770, registered).
- Files sharing no artist or title with the query (d2): 7 recordings at
  the ladder's 100 hits, 5 at 131-155, 1 at 240 (2 with the second
  grid); R 3 at its rule (0771). Read by name, the strongest apparently
  unrelated file is at 216-230 hits for the ladder and level 79 for R
  (0772).
- No room for a second ladder level near 131-160 (queue item 20); 240
  stands about 1.1 times above that file, not twice; the second grid
  adds one recording at the ladder's 100, 120, 131 and 240, none at 155
  or 200 (queue item 1) (0773).
- Merged by the orchestrating thread after session 133's merges; the
  query ledger now lists 8,488 exposed clusters (5,488 before).

## 2026-12-17: session 136, the second grid in the product's code, opt-in

Brief `docs/brief-136.md`, checklist `docs/session-136-checklist.md`,
notes "Session 136"; experiments 0780-0783; ADR 0027 (proposed, not
decided). On branch `s136-product-second-grid`, **not merged until the
user decides** (decisions queue item 1).

- `gunfinger identify --shifted-windows` (off by default): a second
  search with the 10 s windows shifted by 5 s over the same peaks,
  merged by the first grid's plays so that no play holds hits of both
  grids and a confident first-grid play never changes.
- Off: the nine JSON, tracklist and table outputs of the development
  mixes at 262 tracks byte-identical to the start build; the 262-track
  regression equal apart from timing (0780). On: no change on the three development mixes at either scale
  (0780, 0782; JSON adds its setting); on 0712's brief plays 776 of 900 against the harness's
  777 and the ladder's 636 (0781). Cost: about twice the search, at most
  0.04 GiB more memory (0782).
- 0783 drafts the fresh NAS panel of 0763 step 2(b); not run.

## 2026-12-17: the night's state on master

Sessions 125-135 are merged (design note 43 is the page to read first).
Session 136, `identify --shifted-windows`, stays on its branch
`s136-product-second-grid` until the user decides (decisions queue
item 1). A second listening pack of 10 pairs left open by sessions 126,
127, 132 and 135 is prepared in `work/listening-2026-12-17b/`
and unanswered. The verdict lines from the first pack still wait for
the user's approval.

## 2026-12-17: a literature review for a publication

The user had GPT Pro review the prior work on seven claims. The report
and its source table are in `docs/research/2026-12-17-literature-*`,
with notes on what was checked and what changes. The window grid with
the hits fixed, and comparing engines at an equal rate of related
versions, are the two claims worth a paper. One control is missing (a
two-window rule at equal cost), and the Mixotic mixes need a split
before any search.

## 2026-12-19: session 138, risk curves for both engines

Brief `docs/brief-138.md`, checklist `docs/session-138-checklist.md`,
notes "Session 138"; experiments 0800-0805; design note 46. Saved
reports only, nothing searched; `scripts/analysis/risk_curves.py`.

- Six NAS-scale panels where both engines searched the same renders
  (0800), split by a hash of the recording family; rules chosen on
  development for four budgets of related and other wrong names per
  hour, read on test (0801, registered before any curve was read).
- Primary (0802): at the most lenient budget the ladder leads at 30 s
  (-9.5 [-12.7, -5.8]) and the engines tie at 60 s (-0.2 [-2.8, +4.7]);
  most of the 30 s gap comes from six break conditions (post hoc); by
  condition R leads under rides, and under heavy noise at strict
  budgets (0803). Retrospective.
- A blind 58-question pack of strongest wrong names (0804),
  `work/s138/listening/`, unanswered.

## 2026-12-20: session 140, five public mixes and their source tracks downloaded

Download and describe only. "Break the Mixter" volumes 1-3 (Internet
Archive, tracks on ccMixter) and "Toucan Music presents 2010" and
"2017" (the label's pages): 4 of 5 mixes and 78 of 79 located tracks,
1.12 GB, with SHA-256, the publishers' checksums (all 43 match), header
facts and licences in `docs/experiments/data/0820-public-mixes-manifest.tsv`.
Toucan 2017's whole-mix link sends nothing, and ccMixter's host for one
contest remix (volume 3, position 5) no longer resolves. Every licence
agrees with the review's table; ten rights questions for a release of
times, decisions and links are in 0821. The roles decided on
2026-12-20 are recorded in 0822 with an estimate of the annotation
work. Nothing was decoded, fingerprinted or searched. Experiments
0820-0822; brief `docs/brief-140.md`; notes "Session 140".

## 2026-12-20: session 143, one evidence format and an offline check

Brief `docs/brief-143.md`, checklist `docs/session-143-checklist.md`,
notes "Session 143"; experiments 0840-0843; `docs/publication/`.
Saved reports only, nothing searched; `scripts/analysis/evidence_bundle.py`.

- Inventory of the saved evidence behind the two publishable findings,
  and what was never saved (0840).
- Schema `gunfinger-evidence/1`: material, opportunity (every saved
  candidate at or above the run's floor, per query and search) and timed evidence, with keyed opaque
  identifiers and a validator that refuses paths and titles.
- `evidence_bundle.py check` passes 241 of 241 comparisons with the
  published values of 0712, 0742, 0760-0762 and 0802-0803, from the bundle
  alone (0841); a three-grid rule scored on session 137's timed hits finds
  820 of 900 seen brief plays against 778 for two grids, at the same cost
  of 106 related versions named of 419 (0842; seen, not registered).
- The bundle (56.1 MB) is not released: experiment texts name recordings
  beside exact hit counts, which labels identifiers (0843; decisions
  queue item 21).

## 2026-12-20: session 142, the shifted windows on shared material and under library changes

Product session on the branch `s142-shifted-windows-safety` (from
`base-2026-12-19`). Session 29's shared-passage test at every grid
offset, lost with the Mac, is rebuilt as `shared --silence-offsets` and
reproduces 0148 at 262 tracks (169 wrong answers against 168; 0830).
Registered in 0831, then run with `identify --shifted-windows`: on the
first shared panel 179 wrong answers, all 10 added related versions
already named at other offsets of the same passages, no new passage,
pair or unrelated file, and 47 more true plays (0832); on 0285's grid
no confident answer flips when unrelated files are added or removed,
with or without the option (0833). By the rule fixed beforehand the
recommendation for decisions queue item 1 is to merge the option,
off by default (0834; ADR 0027 updated). Seen material only.

## 2026-12-20: session 139, the shifted windows at less than a second search

Branch `s139-shifted-windows-cost` (from `base-2026-12-19`). The two
grids of `identify --shifted-windows` now share one first pass: each
block and rung is analysed once and each pair hash looked up once, and
each grid keeps its own windows' hits, chains and second pass. Every
report checked is byte-identical to the two separate searches' and,
without the option, to the base's (0811: the three development mixes
at both scales and 625 brief-play queries of 0712's panel, on and off;
both regressions `--strict` equal to their baselines). The option now costs 1.11 times the search with 262 tracks
and 1.80 at NAS scale, from 2.0 (0812, one mix at 4 jobs, indicative;
a second series under heavier load repeated the first figure and did
not resolve the second).
At NAS scale most of a search is making each window's lines, which each
grid still does; 0810 measures where the time goes and ADR 0027's
"Cost" says what a further saving would need.

## 2026-12-20: session 147, figure data for the website

Data for three interactive figures, exported once from the engines'
own code on public development material, with documented formats,
sizes and static previews (`docs/publication/figures/`, README first):
a CC BY excerpt (20 s of T10 position 4) under 46 speed and tempo
renders and six damages, with both engines' points, hashes, hits,
lines and detections (0881); the window grid over two generated plays
at 20 phases, with session 137's rules replayed (0882); session 138's
risk curves with intervals at each threshold (0883). New:
`gunfinger-eval figure-data speed|grid`; `scripts/analysis/figure_grid.py`,
`figure_risk.py`, `figure_preview.py`. Publishing the audio and the data
is the user's decision (decisions queue item 22). Experiments 0880-0883;
brief `docs/brief-147.md`; notes "Session 147".

## 2026-12-20: session 141, the window effect on plays anyone can regenerate (UnmixDB)

Publication session on the branch `s141-public-window-test`. 702 plays
of 15-25 s generated from UnmixDB's open half (117 public recordings),
regenerated bit for bit from the public archives (0854; recipe
`docs/publication/unmixdb-window-test.md`). Registered in 0850 with
session 137's rules: the second grid finds 559 against today's rule's
463 (+13.7 points [+11.1, +16.2]); replayed on their saved hits, 69%
of today's misses pass at another start of the grid; windows every 5 s at 200 hits (V3) find 647;
with the played recording held out nothing is named (0851, 0852).
0705's mixes at 0741's thresholds, as transfer: the ladder at 131 and R
level, R at k +21 ahead by 8.6 points (0853).

## 2026-12-20: session 145, both engines on two real public mixes

The two development public mixes, "Break the Mixter" Vol. 1 and
"Toucan Music presents 2010", searched with the ladder (`identify`
default, `--shifted-windows`, `--under`) and the invariant engine (R,
P2), first at a public index of their 37 source files, then with the
NAS collection around them (the ladder then by the harness, compared
with the harness's ladder at the public index). Scoring by identity and
order, registered before any search (0870). Every system names the same 31 of 33
positions in the tracklists' order with no wrong name; two positions
are not detected, and whether the pages' files are the versions played
there is for listening (0871). The collection changes nothing and none of its files comes near
confidence (0873). What the mixes contain (0872): detected spans of 46 to 387 s,
none shorter than 30 s by the ladder; speeds changed by up to 6.6%;
a median overlap of successive detected spans of about 15 s. Proposed times, unchecked, in
`docs/experiments/data/0870-*-proposed-times.tsv` (0874).
`scripts/analysis/public_mixes.py`; brief `docs/brief-145.md`; notes
"Session 145".

## 2026-12-20: session 137, window rules on fixed evidence

Each query's aligned hits of both window grids were saved
(`--ladder-evidence`) and the rules replayed on them; the replay agrees
with the search on all 27,560 saved candidates. Short plays are lost to
window placement, and the second grid's gain is its second decision on
the first search's evidence (0.985 of its rescues). Registered on 9,000
fresh queries: at an equal count of related versions, both grids'
windows pooled on one search (V3 at 200) find 22 points more plays of
11.0-25 s than the second grid, but name files sharing no artist or title with absent
recordings that the second grid does not. Experiments 0790-0795, decisions queue item 1, the figure's
data `docs/experiments/data/0794-window-rules-figure.json`; on the
branch `s137-window-rules`.

## 2026-12-20: session 148, rules of one search for short plays

On the branch `s148-window-vote`: `identify --window-rule
shifted|two-windows|overlapping`, off by default and byte-identical
when off, counts each candidate's hits on the grid 5 s later within one
search (ADR 0028, proposed). V3 at 200, session 137's matched rule,
names files beyond today's rule on 6 of 3,000 absent recordings (0903).
`shifted`, the second grid's decision on one search's hits, passes the
shared-material bars (175 wrong pairs against the second grid's 179),
finds the second grid's plays and adds no measurable search time;
`two-windows` and `overlapping` (242) find a quarter more of the fresh
short plays
but fail the shared-material bars (0905-0908). Recommended: `shifted`
in place of `--shifted-windows` (0909; decisions queue item 1). Brief
`docs/brief-148.md`; notes "Session 148".

## 2026-12-20: session 146, what each part of the ladder buys

The ladder's parts taken away one at a time from the final system, on
120 recordings new to the query ledger under 14 generated conditions,
with the rules that change scale matched at the default's count of
related versions on the development panels (registered in 0890). One
rung at speed 1.000 loses every play 2% or more off it; the turntable
ladder alone loses 341 of 358 key-locked plays; without the second pass
2.7 points [2.0, 3.5] are lost, under the pitch ride and in blends, at
no measurable CPU (0891, 0892). Hits alone at 241 finds 69 more plays of
15 s and names nothing more on the absent arm; windows every 5 s and the
second grid recover the same plays (0891). Against the adopting
experiments (0893): agreement for the speed search, key lock and the
second grid; the window condition is a cost here and shows no protection on this panel (80 absent recordings, an upper bound near 3.75% per recording).
`scripts/analysis/ladder_ablation.py`; brief `docs/brief-146.md`; notes
"Session 146".

## 2026-12-20: session 150, the paper's first draft

`docs/publication/paper/`: a claims table (16 ready, 5 needing one more
experiment, 4 dropped), the draft for an ISMIR full paper with every
number's source in a comment, open questions ranked, and a check of
every footnoted number against its experiment file and the evidence
bundle (241 of 241). The headline follows the night: short plays are
lost to window placement with the hits in hand (0794, 0851), and rules
matched in related versions on one panel were not matched in risk on
absent recordings or short shared passages (0793, 0905). Holes: the
second point rests on seen panels; no real mix with short plays; the
fresh panel is not in the bundle. Brief `docs/brief-150.md`; notes
"Session 150".

## 2026-12-20: session 144, key lock over the gaps in `identify`

`identify --playback gaps` (ADR 0029, proposed; off by default): the
turntable ladder over the whole mix, key lock only over the stretches
without a confident play, joined with confident detections first. Off,
`identify`'s outputs are byte-identical and both regressions equal
their baselines apart from timing (0861). Every bar of 0293 holds with the
product's code: on generated key-locked mixes 110 and 109 of 117
key-locked plays on a fresh seed against both ladders' 113, and 98 and
95 of 109 on 0293's seed against 99, every turntable play kept, no wrong
confident answer added (0862); robust and the protocol unchanged at the confident
tier (0863); the development mixes at NAS scale keep every confident
play at 0.57-0.59 times both ladders' CPU (0864). It misses key-locked
plays under a confident play's time. Decisions queue item 9 updated;
recommendation: keep `both` as the default. Merged with session 148:
the option off is still byte-identical on the merged build, both
regressions hold, and `--window-rule` decides "confident" for the
stretches too (0861, ADR 0029). Brief `docs/brief-144.md`; notes
"Session 144".

## 2026-12-20: session 152, the night's results in the evidence bundle

The evidence of session 137's fresh panel, its search of session 135's
absent recordings and session 141's 702 public plays is in a new bundle
(`work/release/2026-12-20-b/`, 237.2 MB, not released), and its offline
check recomputes 0794, 0793's column, 0906 and 0851 from the rows: 388
comparisons pass, 0851's intervals exactly, 0794's within 0.10 points
(their resampling order uses private keys). One altered hit or class
fails the check (0932). The public half runs as a kit from an empty
directory (40 of 40), and 160 of the draft's 452 numbers now equal a
recomputed value. Timed hits of private queries repeat between renders
to 16 ms, so they are a recording-specific pattern (0933): a new question
for the release (queue item 21). Brief `docs/brief-152.md`; notes
"Session 152".

## 2026-12-20: session 151, the one-search window rules on new absent recordings, registered

On 3,000 absent recordings no session had searched (0920-0923),
`--window-rule shifted` names a file of another recording beyond
today's rule on none (95% bound 0.10% of recordings), the second search
on 2; overlapping windows at 200 on 3 and at 242 on 1. The product's
count equals the replay on 217 queries. This registers `shifted`'s
absent-recording leg on new material; the paper's shared-passage claim
stays exploratory (the arm was dropped before registration). Brief
`docs/brief-151.md`; notes "Session 151".

## 2026-12-20: session 154, the paper's second draft with its figures

The draft is cut from 5,451 to 4,067 words of prose, with the engine
comparison in one paragraph; it now states 0921's registered absent
panel as a direction (3 recordings against 2), the bundle's 388
comparisons and the timed hits' disclosure, and marks the sentence and
row that session 153's shared-passage result (0940 and up) will fill.
Figures 1 (recall against phase) and 2 (plays found against the margin
on absent recordings) are drawn; `docs/publication/findings.md` gives
the findings for the website. Claims: 17 ready, 5 need work, 4
dropped. Brief `docs/brief-154.md`; notes "Session 154".

## 2026-12-20: session 153, wrong versions by window placement on new recordings with a relative, registered

On 1,400 recordings no session had played, each with a related version
in the index by name, random 10-20 s passages at a continuous phase
(0940-0942): `--window-rule shifted` finds 2,623 of 4,200 plays, the
second search 2,624, two windows 3,918, today's rule 1,927. No rule
makes a play newly wrong with the recording indexed; with it left out
`shifted` adds one play naming a VIP, the second search none. A relative
is named on only 6 recordings, so the registered shared-passage
readings were not tested: this draw did not reach 0905's question.
Brief `docs/brief-153.md`; notes "Session 153".

## 2026-12-20: the night's state on branch `night-2026-12-19`

Sessions 137-155 (there is no 149) are merged into the branch
`night-2026-12-19`, which is the base of 2026-12-19 (master with session
136's `identify --shifted-windows`) plus their work. Master has none of
it: every new option is off by default, but the branch holds product
code the user has not accepted (decisions queue items 1 and 9), so the
merge waits for that. On `18ab7cb3` (sessions 137-150) `scripts/check.sh`
passed and both strict regressions gave every report equal to its
baseline apart from timing (`work/night-2026-12-19/final-b/`); sessions
151-155 changed no Rust, and the Python tests pass on the head.

What the night found, in the order to read it:

- **Short plays are lost to window placement** (0794 registered on 600
  new recordings, 0851 on public data, 0791 seen): of 1,582 plays today's
  rule misses, 1,225 hold 240 hits in fewer than 3 windows.
- **A second search is not needed.** The second grid's decision on the
  first search's hits finds what the second search finds (469 of its
  476 rescues, 0794). As `identify --window-rule shifted` (ADR 0028,
  proposed; 0900-0909) it costs 1.01 times the search where
  `--shifted-windows` costs 1.66-1.79 after session 139's shared first
  pass, adds 6 wrong pairs on the shared panels where the second search
  adds 10, and names nothing beyond today's rule on 3,000 new absent
  recordings (0921, registered) or on 4,200 plays of 1,400 new
  recordings with a relative (0941, registered).
- **Rules of fewer windows find more and cost elsewhere.** Two windows
  at 240 and overlapping windows find about a quarter more short plays;
  overlapping at 200 names unrelated files on absent recordings (0794,
  0903, 0921), and both add 35 wrong pairs on the shared panels' 10 s
  passages (0905, seen material). On random passages of new recordings
  that cost did not show (0941: the readings stayed under their floor).
- **Two windows at a higher threshold** (0960-0962, exploratory, from
  saved evidence): "`shifted`, or 380 hits in 2 windows" meets the
  shared panels' bars and finds 3,004 of session 153's 4,200 plays where
  `shifted` finds 2,623 (252 of the 1,400 plays of 10 s against none);
  the threshold is fitted on seen passages and needs a registered test.
- **Key lock over the gaps** as `identify --playback gaps` (ADR 0029,
  proposed; 0860-0864): every confident play of both ladders kept on the
  development mixes at NAS scale for 0.57-0.59 times the CPU; with
  `--window-rule shifted` beside it, the same confident plays as both
  ladders at the turntable search's cost (0950).
- **For the publication:** the ablation (0890-0893), risk curves
  (0800-0805), UnmixDB's open half (0850-0854), two public mixes
  (0870-0874), the evidence bundle with its offline check of 388
  comparisons and a public kit (0840-0843, 0930-0934), figure data
  (0880-0883), and the paper's second draft with a claims table and a
  findings page for the website (`docs/publication/`).

For the user: decisions queue items 1 (which form of the window rule
enters the product), 9 (key lock over the gaps), 21 (the bundle: its
timed hits are specific to a recording, 0933) and 22 (figure data and
the audio excerpt); the listening packs of 58 and 10 questions and the
verdict lines of 2026-12-17, still unanswered; real mixes with short
plays marked by ear, which the paper's first hole needs; whether the
shared panels' validation halves may be spent on one registered test of
the rules as they stand. The newest query ledger is session 153's
(`work/s153/ledger/ledger.json`, 12,388 clusters, before its own 1,400
recordings, their surroundings and relatives:
`work/s153/panels/s153-ledger-extension.json`).

## 2026-12-20: session 155, two windows at a higher threshold, exploratory

Replayed from saved evidence (0960-0962): "`shifted` or H hits in 2
windows" meets the shared-panel bars from H = 380 and finds 252 of
1,400 plays of 10 s there (two windows at 240: 1,134; `shifted`: 0),
3,004 of 4,200 plays against 2,623. 380 is fitted on the seen passages,
and the wrong versions' hits on 10 s shared passages (299-360) overlap
true 10 s plays' (median 306). Not worth a registered test of its own;
register it beside `shifted` if the validation halves are released.

## 2026-12-20: the user's decisions after the night

Recorded in `docs/decisions-queue.md`, "Decided": `identify --playback
gaps` is accepted as an option (ADR 0029; the default stays `both`);
the validation halves of the shared panels wait until the rule to test
is final; the paper is published on the project's website only, with no
submission planned; session 158 builds the website (not published until
the user says so); the bundle's public part and the figure data may be
published, with one open question on the licence of evidence computed
from UnmixDB; the verdict lines of the listening of 2026-12-17 are
approved and are written into the verdict files together with the
answers of today's listening (packs 13 and 14, 87 questions, served
from `work/listening-2026-12-20/`). Session 156 carries out the
decision on the window rule; session 157 built pack 14 and changed no
tracked file.

## 2026-12-20: session 156, the window rule as decided

The user's decision of 2026-12-20 carried out (brief 156): `identify
--shifted-windows` and the values `two-windows` and `overlapping` left
the product; `--window-rule shifted` stays, off by default (ADR 0028
accepted, ADR 0027 superseded). The product's two-grid search and
session 139's shared first pass left the tree and are held in
`bba93940`; the harness keeps its window options for the committed
experiments. `identify`'s standard output (JSON, tracklist and table)
on the three development mixes is byte-identical to master's at 262 tracks and at NAS scale, off and with
`shifted` (0970), and the harness reproduces 0906's and 0922's product
checks (0971). Decisions queue item 1 now holds only what is open: the
default, the validation halves and a two-window clause.

## 2026-12-20: session 158, the website, first complete version

`website/` holds the project's site for `gunfinger.razorjack.net`
(brief 158, `docs/website.md`): start, "How it works", the research
articles (the paper's second draft and the findings, each marked as a
draft on its page, in its metadata and in every list), the public
material, install and use, and why. "How it works" explains the
algorithm on real data with twelve figures; the browser computes the
excerpt's peaks and hashes with a copy of the front end that a unit
test holds to the Rust core's output. `gunfinger-eval figure-data mix`
exports one real mix for the figures (0981: in each of the mix's 337
windows a played file holds the strongest line, median 97 hits against
4 for any other file). Figure 1's speed-only renders had been clipped
and were exported again limited (0980: 1,489 of 1,534 hashes at native
speed, not 931). The three data files computed from UnmixDB stay out of
the site behind one switch. The site builds, its checks pass, and
nothing is published: the workflow runs only when started by hand. One review (Codex, high) was
taken: figure 4's export now counts as the search counts and checks
itself against the trace, and the page's comparison with the rule uses
second-pass numbers (315 for the weakest play, 94 for a remix that is
not in the mix, 35 for the strongest other candidate).

## 2026-12-20: session 159, the approved website design

The home page shows the command and its full tracklist before the mix
timeline. Headings are smaller throughout. "How it works" opens on a
measured match in the set. The spectrogram can be read with the
keyboard. We checked every page and figure state at desktop and phone
widths in both colour modes. The site build and checks pass after
review. No change to the measurements, article sources or publication
status. See `docs/brief-159.md` and `docs/website.md`.

## 2026-12-20: session 160, the website paper

The third draft, findings and open questions use the same frozen results.
The source audit and numerical checks are in `docs/publication/paper/check.md`,
section 6. The website remains a local draft. No release decision changed.

## 2026-12-20: session 161, documentation and website copy

The [README](../README.md) leads to a first run and the [CLI guide](cli.md).
[AGENTS.md](../AGENTS.md) now leads to a single set of instructions,
a [reading guide](reading.md) and the [evaluation protocol](evaluation.md).
The site follows one record through the search. No change to detection,
scoring, release decisions or access. See [the handoff](session-notes.md#session-161).
