# Session 90: texts for the shared files

Session 90 ran in a worktree beside session 89 and edited no shared
file. The orchestrator moves these texts into place after the merge:
the notes section and its index line into `docs/session-notes.md`, the
status entry into `docs/status.md`, and the roadmap line into
`docs/roadmap.md` (it replaces the "Panako as an outside benchmark"
bullet under "Done and closed"). The texts describe Panako by its
documented settings and measured behaviour only (ADR 0026).

## For `docs/session-notes.md`

### Index line

- "Session 90" (2026-12-05): Panako tuned on one seed as an outside benchmark, on the Linux machine. `this file`

### Section

## Session 90

### What changed

Nothing in Gunfinger changed: no Rust code, no store, no baseline.
`scripts/analysis/panako_compare.py` gained the Linux machine's report
paths, renders in other forms (`.wav`), `summary` (a sweep in short at
its own S*) and `misses` (an exploratory classification). Experiments
0310-0313; brief `docs/brief-90.md`, checklist
`docs/session-90-checklist.md`. UnmixDB is downloaded, unextracted, in
`work/datasets/unmixdb/` (brief, "Step 1"); nothing was evaluated on it.
Reviews: Codex `gpt-6.2-sol` (high) reviewed the scorer before its
first commit, and the code, experiments and these entries once before
the last commits. The second final review ran on Claude Opus 5.5
(high), because Codex reported a usage limit (brief, "The second final
review").

### What Panako is and how it ran here

Panako 2.1 (Joren Six; AGPL-3.0) is the authors' Java software for the
speed-invariant design of Six & Leman (2014) and Six (2021), the design
ADR 0026's `invariant` engine starts from. Commit `f1248f7`, the same as
0150's, built with its own wrapper (Gradle 7.2) under Temurin 11.0.33 in
12 s. On the Linux machine the jar carries its own native code (LMDB
through lmdbjava, JGaborator), so no LMDB build was needed. It ran from
`work/panako/run/` (the jar, the documented `config.properties` with
`STRATEGY=PANAKO`, a launcher that keeps Java's preferences and
temporary files under `work/panako/`); nothing was written to the home
directory. Its unit tests were not run (they download audio); a smoke
test was the self-check. Nothing of Panako is in the repository.

### The numbers (sweep queries of 540 indexed, 57-60 recordings per seed)

| | 0150, the Mac, defaults at 13 | Defaults here at 13 | T', tuned on 2026, at 13 | Gunfinger |
|---|---|---|---|---|
| Seed 2026 (tuning) | 339 | 333 | 371 | 540 |
| Seeds 2027, 2028 | 309, 291 | 311, 278 | 319, 296 | 540, 540 |
| Seed 2029 (added) | 341 | 349 | 370 (1 wrong) | 540 |
| Development mixes, 27 tracks | 26 | 26 | 25 (1 wrong) | 27 |
| Generated mixes, seed 2026 | 104 of 115 (12 mixes) | 136 of 154 (16) | 138 of 154 | 146 of 154 |

No wrong answer unless named. T' is Panako's defaults with
`PANAKO_HIT_PART_DIVIDER=3` and `PANAKO_MIN_SEC_WITH_MATCH=0`; no
extraction setting tried beat it. A scoring error (a run scored before
it ended) first led to T, T' plus `PANAKO_QUERY_RANGE=4` at 12, which
was confirmed too: 338, 317 and 388 with 1, 1 and 5 wrong answers
(0311, brief D11).

### What the session found

- **Reproduced** (0310): seed 2026 at the defaults gives 333-336 of 540
  against 0150's 339, S* = 13 again.
- **Panako's answers vary between runs** (0313): eight default runs of
  seed 2026 printed one of two answer sets, 3 recalls apart net (254 of
  540 queries print other lines). Repeats with identical inputs gave
  their set again; the index and the batch of queries change the set
  reproducibly; one repeat on re-rendered files changed sets, cause
  unknown. Differences of a few queries between single runs are not
  readable. 0150's lost matches at 128 kbit/s and after a 4 ms delay
  were both draw 000 at 0%, the query that scores 507 in one set and
  gets no match in the other (0312).
- **Settings explain little** (0311): T' gains 8, 18 and 21 queries on
  the unseen seeds (3-11% of the gap to Gunfinger) and 2 generated-mix
  plays at the same threshold; the development mixes gain nothing. Its
  threshold, chosen on one seed, lets through 1 wrong answer on seed
  2029 and one on the development mixes (nocny's Anthrax, its own
  recording 11 s past its track's window). The extraction settings
  `PANAKO_TIME_MAX_FILTER_SIZE` 15, `PANAKO_FREQ_MAX_FILTER_SIZE` 51 and
  `PANAKO_TRANSF_TIME_RESOLUTION` 64 stored 2-12 times the prints,
  raised the strongest wrong score from 12 to 38-130, and lowered recall
  at each run's S* to 211-350 (371); `PANAKO_TIME_MAX_FILTER_SIZE=10`
  stores no print at all, silently.
- **The format** (0312): lossless queries add 37 recalls at the
  defaults and 21 at T'; MP3 at 192 kbit/s lies between; most misses
  remain with no encoding (167 and 145). Every form recalls most at 0%
  and least at -8, -5 or +8%; lossless at T' recalls 55 of 60 at 0% and
  38 and 36 at -8% and +8%.
  A 4 ms delay costs 16 at the defaults and 2 at T'.
- **What is missed** (0313, exploratory): of T''s 169 misses on seed
  2026, 124 get no printed answer naming the right file even with the
  acceptance settings opened; 45 get a right answer, mostly weak.
- **Cost** (0310, brief): fingerprinting at 90 times real time on one
  processor here (0150: 58 on the Mac); the library's LMDB 194.1 MB and
  cache 110.6 MB (3.48 M prints, 34 per second of audio); a sweep of 720
  renders 275 s wall on one processor at the defaults, 45 s on 8.
  Gunfinger: 540 of 540 on every seed, 0 wrong.

### Data and how to run it again

- `work/panako/`: the clone (`src-clone/Panako`), Gradle's home, the run
  folder, the databases (`db/all-265`, `db/seed-NNNN-265`,
  `db/cache-default`), Panako's logs. `work/s90/`: the scripts
  (`scripts/run.sh`, the queues; verbatim in the brief's appendix), the
  outputs (`out/`), the scores (`scores/`), copies of Panako's logs
  (`panako-logs/`), Gunfinger's scratch runs (`gf/`: seeds 2027-2029,
  seed 2029's renders) and `gunfinger-columns.json`.
- To run again: build as in the brief, `sh work/s90/scripts/run.sh
  install`, `smoke`, `store all-265 work/panako/lists/265/index-all.txt
  cache-default`, then `store seed-NNNN-265 ...` from that cache, `sweep
  NAME DB SEED [KEY=VALUE...]`, `monitor NAME DB SET`, `mixes NAME DB`;
  score with `panako_compare.py summary`, `scan`, `mixes`. Use a 2 GB
  heap (`PANAKO_HEAP=2g`) when `AVAILABLE_PROCESSORS` is above 1.
- The library is 265 files here (the store's records), 262 on the Mac;
  Panako stores 256 (byte-identical copies once).

### What a NAS-scale run would need

About 4,200 hours of audio decoded again (Panako cannot read
Gunfinger's peaks): about 47 hours on one processor at the rate
measured here, perhaps 10 hours on 8 processors (group B's stores of
seed 2026's 212 files took 3-9 minutes on 8; rough, under load); about
29 GB of LMDB and 16 GB of cache at this library's bytes per second of
audio. Given 0311-0313, a larger run would mainly add wrong answers to
weigh against a recall that stays well below Gunfinger's at 262 tracks;
it stays demoted.

### Open questions

- Why Panako's answers vary between runs was measured, not traced
  (tracing it means reading its code, which ADR 0026 keeps out of the
  engine work's documents).
- UnmixDB: three archives hold more labels files than MP3s (brief,
  "Step 1"); look at it before scoring the dataset.

## For `docs/status.md`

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

## For `docs/roadmap.md` (replaces the bullet under "Done and closed")

- **Panako as an outside benchmark.** Run in session 24b at 262 tracks
  (0130, 0131, 0150) and tuned in session 90 on the Linux machine
  (0310-0313): tuned on one seed it recalls 55-69% of the other seeds'
  queries (defaults 51-65%; Gunfinger 100%); lossless queries add a
  little, and recall falls away from 0% speed. A large Panako run stays
  demoted.
