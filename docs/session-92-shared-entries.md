# Session 92: texts for the shared files

Session 92 ran in a worktree beside sessions 91 and 93 and edited no
shared file. The orchestrator moves these texts into place after the
merge: the notes section and its index line into
`docs/session-notes.md`, the status entry into `docs/status.md`, the
roadmap lines into `docs/roadmap.md`, and the module-map lines into
`AGENTS.md`.

## For `docs/session-notes.md`

### Index line

- "Session 92" (2026-12-05): the invariant engine at the NAS collection's size. `this file`

### Section

## Session 92

### What changed

- **The invariant engine's store of the NAS collection**:
  `work/invariant/peaks-nas/` in the main checkout, 40,666 records,
  every source of the ladder NAS store
  (`~/.local/share/gunfinger/nas-dnb-peaks`), none failed, 3.76 GB;
  profile `events-v0 rate=8000 step=64 cq=72/oct from=110Hz bins=360
  q=brown/36 tile=11x12 floor=-60 blur=3x3`, FFmpeg 9.0.2, build
  `s92-b`. `invariant-store --sources-from <ladder store>` builds it:
  the files that store holds records of, read from its library root,
  each re-checked after decoding (a file that changed meanwhile loses
  its record and is reported); `--list` prints the files without
  writing (brief 92, step 1; experiment 0330).
- **`gunfinger-eval invariant-nas`** (`commands/invariant_scale.rs`,
  `invariant::scale`): version 0 at NAS scale by the padding protocol of
  ADR 0014. The index holds the corpus's records and the collection's,
  less the copies corpus files stand for (`library-map.json`), named
  `second-library/<path>`; the held-out clusters' rips are left out of
  the sweep's index; scoring uses the NAS clusters. Steps: `stats`,
  `sweep --seed N`, `scan SET`, `cost --seed N --queries K`. Options:
  `--ladder-peaks-dir`, `--collection-peaks-dir`, `--pitch free|tied`,
  `--set-aside-fullest PERCENT`. Reports go to
  `reports/engine-invariant/library-<name>/[variant-<changes>/]`; each
  sweep and scan report carries a census of the hits per asset and
  window.
- **The core** (`invariant`): the index builds in batches
  (`index::Builder`, hashing on threads), so the collection's records
  never sit in memory at once; the search runs a query's 10 s windows
  on threads (identical detections: 262-track sweep and both
  regressions); `invariant::Options` holds two opt-in changes, both off
  by default: `PitchRule::Tied` (`lines`) and `bucket_limit`
  (`Index::fullest_cut`). `search::detections_of` suppresses per asset
  (`strongest_per_moment_of_each_asset`; the same output, no longer
  quadratic in the detections). The fingerprint, version 0's defaults
  and the ladder engine are unchanged.
- Experiments 0330-0335; brief `docs/brief-92.md`, checklist
  `docs/session-92-checklist.md`. Reviews: Codex `gpt-6.2-sol` (high)
  before each code commit, of the second merge of master, and of the
  experiments' numbers before the final commit; the review of the first
  merge (15:50) ran on Claude Opus 5.5 (high) because Codex reported a
  usage limit (brief 92).

### What the session found

Every scored run of the invariant engine uses experiment 0304's rule
(confident at 40 hits on one chain in 3 windows, possible from 35); the
ladder's baseline uses its own rule. Both use the padding protocol's
NAS index (40,563 assets in the sweep, 40,688 in the scans). The sweep
has 80 draws of 79 distinct recordings (60 indexed, 20 held out).

| At NAS scale | Ladder (`session-78-linux-nas`) | Invariant, version 0 | `--pitch tied` (c) | `--set-aside-fullest 1` (d) |
|---|--:|--:|--:|--:|
| Sweep seed 2026: indexed queries answered; wrong | 540; 7 (a remix) | 540; 7 (the same remix) | 540; 7 | 538; 7 |
| Weakest right answer (weakest confident); strongest other detection, the remix aside | 704; 100 | 47; 43 | 47; 43 | 33 (48); 29 |
| Scans: tracks; wrong entries | 40 of 40; 0 | 40 of 40; 0 | 40 of 40; 0 | 39 of 40; 0 |
| Search per hour of mix, 32 jobs | about 24 s (roadmap, an earlier measurement) | 19.5-24.4 s | 10.6-14.3 s | 2.0-3.1 s |

- **Version 0 runs at NAS scale** (0330, 0331): the index holds 302.6
  million postings in 2.42 GB (8.01 bytes each), builds in 141 s and
  needs 8.4 GB with a sweep; no field is near its width. It answers every
  indexed query and every referenced track, as at 262 tracks and as the
  ladder, and each query's detection of its own file has exactly the
  hits it had at 262 tracks (on 14 queries another rip in the collection
  scores a little higher). The only wrong answers are a held-out recording found in a
  remix that uses it, which the ladder also names.
- **The margin is what version 0 cannot keep at this size.** A lookup
  reads about 6,000 postings, and 93% of the (asset, 10 s window) pairs
  in which a query has any hit hold 3 hits or more, so the first filter no
  longer filters. The alignment and the chains still keep chance below
  the confident tier, but the strongest other detection reaches 43 hits
  in the sweep and 35 in a mix (Nocny), against weakest right answers
  of 47 and 54. The ladder keeps 7 times between the two in the sweep
  and 2-22 times in the scans. Under 0304's rule none of them is
  confident; Nocny's 35 hits in 4 windows reach its possible threshold,
  and the sweep's 43 has 2 windows. Several of the strongest are related
  recordings by name or by the ladder's pairing (a remix, a VIP, the
  same artist's track of the same year).
- **(c) the pitch tied to the speed** (0332) fails its criterion: it
  removes 79% of the sweep's other detections and lowers the strongest
  other one in 3 windows, the remix aside, from 28 to 13, with every
  right answer keeping 98% of its hits or more, but the strongest other
  detections are related recordings and stay (84 against 85; 43
  against 43).
- **(d) the fullest 1% of buckets set aside** (0333) fails one
  criterion: 2 indexed queries and 1 track fall below the rule. The
  search takes 80% less time on one thread (63% by a rough allowance
  for the lighter load). Chance hits fall by 69-74%, the median right
  answer's by 25%, but some right answers lose 63-79%, and the sweep's
  margin moves only from 1.09 to 1.14 (1.66 among confident answers).
- **The windows on threads** (0334) give version 0's detections
  exactly (262 tracks on six builds; one mix at NAS scale on 1 and 32
  jobs) and search a mix 6.3 times faster on 32 jobs than on one thread
  (155 s per hour of mix on one thread, 24 s on 32). A 30 s query has
  only 3-4 windows, so it gains about 2.1 times (1.47 s to 0.71 s).
- **Both engines at NAS scale** (0335): version 0 matches the ladder in
  what it answers and in search time per hour of mix, from a smaller
  index (2.42 GB against the ladder's 4.58 GB saved index), and falls
  short of it in margin.

### Open questions

- The margin at NAS scale. Version 0's weakest right answers (47-54
  hits) are close to its strongest other detections (35-43), and the
  ladder's are not. Neither registered change widens it. What might:
  evidence beyond the count of hits in a line (the ladder's verifier, a
  tolerant pair count), or a fingerprint that makes fewer chance hits
  per lookup (session 93's variants). A rule tuned to these runs would
  rest on one seed and three mixes.
- Shared material: 0332's strongest other detections are related
  recordings. Whether Karma Sutra and Hazey Bass share material is an
  inference from the ladder pairing them at 8 of 9 speeds; nobody has
  listened.
- The duplicate: master's `invariant-other-store` (session 91, a few
  files of the other library for `shared`) and this session's
  `invariant-store --sources-from` (every file a ladder store holds
  records of, re-checked after decoding) do the same job by two
  routes, with different checks: `--sources-from` refuses a
  destination inside the ladder's store or the library before creating
  it, `invariant-other-store` only a destination equal to the ladder's
  store. Joining them was left for lack of time.
- Three findings of the review of session 92's merge of master
  concern session 93's code (brief 92, "The review of the second
  merge"): `seconds` names its output directory from the current flags
  rather than from the saved report's variant and rule; `event-survival`'s
  `kept_and_met` can credit another triplet of `partners-3` that shares
  the anchor and the span; plain `event-survival` prints pooled damage
  sections for conditions it did not run. They were found at
  `e15c043`; session 93 has since removed its losing variants, so some
  may no longer apply.
- `Options::bucket_limit` applies only to hash designs that read one
  bucket per lookup; the search refuses it with session 93's
  neighbouring lookups. A per-bucket limit would belong in
  `Index::near`.
- `scripts/check.sh` fails one CLI test in this worktree:
  `catalog::fallback_tests::a_partial_library_scan_never_falls_back_to_all_records`
  asserts a phrase that the error renders across a line break when the
  checkout's path is long (brief 92, "Early final checks"). It passes in
  the main checkout.

### Data and how to run it again

- The store: `work/invariant/peaks-nas/` (ignored; outlives the
  worktree). To bring it up to date after the ladder NAS store changes:
  `gunfinger-eval --invariant-peaks-dir work/invariant/peaks-nas
  invariant-store --sources-from ~/.local/share/gunfinger/nas-dnb-peaks`
  (about 80 minutes of a full build per 20,000 records on 32 jobs;
  `--list` first shows what it would read).
- The runs: `work/s92/nas.sh BUILD WORKDIR "OPTIONS" STEP...` (steps
  `stats`, `sweep`, `scans`, `cost`), which calls `gunfinger-eval ...
  invariant-nas --ladder-peaks-dir ~/.local/share/gunfinger/nas-dnb-peaks
  --collection-peaks-dir work/invariant/peaks-nas OPTIONS STEP` with the
  main checkout's corpus, panels and verdicts. A sweep takes 5-7
  minutes and 8.4 GB, a scan about 4 minutes and 7.9-8.8 GB, on 32 jobs under
  load. Reports of the session: `work/s92/w/reports/engine-invariant/library-nas-dnb-peaks/`
  (version 0 and `variant-*/`), `work/s92/w1/` (the one-thread scan);
  logs in `work/s92/logs/`; the comparison scripts `work/s92/table_sweep.py`,
  `table_scans.py` and `eval_change.py`.
- Builds: `work/bin/s92-b` (the store), `s92-h` (the merge `42ebf4c`;
  every scored run), `s92-final` (the final checks).
- The ladder's NAS clusters and stores were read and not changed
  (digests at the start and the end, `work/s92/digests-start.txt`).

### Final checks

With build `work/bin/s92-final` at commit `18875cb` (the branch after
the second merge of master, `e15c043`, and the two fixes its review
asked for), 18:05-18:30, load 35-45 (session 93 running), and again at
commit `16dd0a1` (the third merge, `29b4fdb`, of master at `b62c8c5`;
a test fix after session 93's removal of variants; the destination
check of `invariant-store --sources-from`), 18:49-19:09, load 23-60:

- The 262-track identity check: version 0's sweep of seed 2026 and
  three scans equal session 91's final build's reports (timing left
  out), and their detections equal session 89's.
- `regress session-78-linux --strict` (1:25, then 1:09) and `regress
  session-78-linux-nas --strict` (5:53, then 4:44), each under the
  lock: every report equal to its baseline's apart from timing.
- `scripts/check.sh` stops at one CLI test,
  `catalog::fallback_tests::a_partial_library_scan_never_falls_back_to_all_records`,
  which fails in this worktree because the error wraps at 80 columns
  and the worktree's path is longer than the main checkout's (brief 92,
  "Early final checks"). Its steps run again without failing fast: fmt,
  clippy and clippy for the other platform clean; tests: the CLI 102 of
  103 (that one), its end-to-end tests 18, the core 280 then 276 (after
  session 93 removed its variants' tests), its codec and stall tests 15
  and 2, the harness 515 then 518; the page's and the scripts' tests
  pass. Master's last commits (`be95844` to `4403994`, documents only)
  were merged after these checks; the code is that of `16dd0a1`.
- Digests at the end equal those at the start: `docs/pair-verdicts.txt`,
  the NAS clusters, the ladder NAS store's listing and `work/peaks`'s
  listing (`work/s92/digests-start.txt`, `digests-end.txt`).
- `git status` clean after the final commit.

## For `docs/status.md`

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

## For `docs/roadmap.md`

### Item 12, "The invariant engine" (replaces its last two lines, from "Next:")

    *Session 92 (0330-0335):* version 0 at the NAS collection's size
    (40,688 files) answers as the ladder does (540 of 540 indexed
    sweep queries, 40 of 40 tracks) and searches an hour of mix in about the
    ladder's time on 32 jobs, but its weakest right answers (47-54 hits)
    sit just above its strongest other detections (35-43), against the
    ladder's factor of 7 in the sweep; the pitch tied to the speed and
    the fullest buckets set aside both fail their registrations.
    Next: the variants (session 93), measured at NAS scale as well as at
    262 tracks, since the margin there is what version 0 lacks.

### The bullet "The invariant engine" (a sentence to add after the session 91 results)

  At NAS scale (session 92, 0330-0335) version 0 answers every indexed sweep
  query and development-mix track, as the ladder, with each query's
  own file keeping its hits from 262 tracks, but 93% of the (asset,
  window) pairs in which a query has any hit hold 3 hits or more, and the
  strongest other detections (43 hits in the sweep, 35 in Nocny) come
  within a few hits of the weakest right answers (47, 54); the ladder
  keeps 704 against 100. Tying the pitch to the speed (0332) removes
  four in five chance detections but not the related recordings at the
  top; setting aside the fullest 1% of buckets (0333) makes the search
  five to ten times faster and removes chance hits faster than right
  ones on the whole, but some right answers lose most of their hits and
  3 answers are lost.

## For `AGENTS.md` (the module map)

In the core paragraph on `invariant`, after "`lines` aligns one asset's
hits in one window by trying the ladder's speeds as slopes.", add:

  `index::Builder` builds the index in batches of records, so a
  collection never sits in memory at once; the search runs a query's
  windows on threads. `invariant::Options` holds the opt-in changes of
  session 92, both off by default: `PitchRule::Tied` and a bucket limit
  (`Index::fullest_cut`).

In the harness paragraph on `invariant`, after "`invariant-store` fills
its store,", add:

  (`--sources-from` fills it with the files a ladder store holds
  records of, such as the NAS collection's),

and after the sentence on `invariant-other-store`, add:

  `invariant-nas` (`commands/invariant_scale.rs`, `invariant::scale`)
  runs the invariant engine at the size of the other library by the
  padding protocol (ADR 0014): `stats`, `sweep`, `scan` and `cost`.
