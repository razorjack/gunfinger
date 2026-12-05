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

- "Session 90" (2026-12-05): Panako tuned on one seed as an outside benchmark, on the Linux machine. `docs/session-notes.md`

### Section

## Session 90

### What changed

Nothing in Gunfinger changed: no Rust code, no store, no baseline.
`scripts/analysis/panako_compare.py` gained the Linux machine's report
paths, renders in other forms (`.wav`), `summary` (a sweep in short at
its own S*) and `misses` (session 90's exploratory classification).
Experiments 0310-0313; brief `docs/brief-90.md`, checklist
`docs/session-90-checklist.md`. UnmixDB is downloaded, unextracted, in
`work/datasets/unmixdb/` (brief, "Step 1"); nothing was evaluated on it.

### What Panako is and how it ran here

Panako 2.1 (Joren Six; AGPL-3.0) is the authors' Java software for the
speed-invariant design of Six & Leman (2014) and Six (2021), the design
ADR 0026's `invariant` engine starts from. Commit `f1248f7`, the same as
0150's, built with its own wrapper (Gradle 7.2) under Temurin 11.0.33 in
12 s. On the Linux machine the jar carries its own native code (LMDB
through lmdbjava, JGaborator), so no LMDB build was needed. It ran from
`work/panako/run/` (the jar, the documented `config.properties` with
`STRATEGY=PANAKO`, a launcher that redirects Java's preferences and
temporary folder into `work/panako/`); nothing was written to the home
directory. Its unit tests were not run (they download audio); a smoke
test was the self-check. Nothing of Panako is in the repository.

### The numbers (sweep queries of 540 indexed, 59-60 recordings per seed)

| | 0150, the Mac, defaults | Defaults here | T, tuned on 2026 | Gunfinger |
|---|---|---|---|---|
| Seed 2026 (tuning) | 339, 1 wrong | 333 | 378 | 540 |
| Seeds 2027, 2028 | 309, 291 | 311, 278 | 338, 317 (1 wrong each) | 540, 540 |
| Seed 2029 (added) | 341 | 349 | 388 (5 wrong) | 540 |
| Development mixes, 27 tracks | 26 | 26 | 25 (1 wrong) | 27 |
| Generated mixes, seed 2026 | 105 of 115 (12 mixes) | 138 of 154 (16) | 142 of 154 | 146 of 154 |

Wrong answers are counted at the threshold each column uses (S* = 13
for the defaults, as 0150; S*_T = 12 for T). T is Panako's defaults with
`PANAKO_HIT_PART_DIVIDER=3`, `PANAKO_MIN_SEC_WITH_MATCH=0` and
`PANAKO_QUERY_RANGE=4`; no extraction setting tried beat it.

### What the session found

- **Reproduced** (0310): seed 2026 at the defaults gives 333-336 of 540
  against 0150's 339, S* = 13 again. Panako's answer to a query moves
  with the index's other files and with the other queries in the same
  run, by about 3 of 540, deterministically for a given index and batch
  (0313).
- **Settings explain little** (0311): T gains 27, 39 and 39 queries on
  the unseen seeds (12-20% of the gap to Gunfinger) and 4 plays in the
  generated mixes; the development mixes gain nothing. Its threshold,
  chosen on one seed, lets 1, 1 and 5 wrong answers through on the
  others. Denser event points (`PANAKO_TIME_MAX_FILTER_SIZE`,
  `PANAKO_FREQ_MAX_FILTER_SIZE`) or a finer time resolution raise wrong
  answers' scores faster than right ones'; a time filter of 10 makes
  Panako store no print at all, silently.
- **The format explains a fifth at most** (0312): lossless queries
  recover 37 of 204 misses at the defaults and 19 of 163 at T; MP3 at
  192 kbit/s lies between. Lossless at T finds 55 of 60 queries at 0%
  and 36-37 at +-8%. A 4 ms delay costs 16 queries at the defaults and 2
  at T. 0150's lost matches at 128 kbit/s and at 4 ms are consistent with
  single queries near the acceptance's edge.
- **What the rest is** (0313, exploratory): of T's 162 misses on seed
  2026, 124 get no answer naming the right file even with the acceptance
  opened as far as its settings go; 37 get a weak one (median score
  10.5). The gap is in how much evidence for the right recording
  survives a change of speed, not in the acceptance.
- **Cost** (0310, 0311): fingerprinting at 90 times real time on one
  processor here (0150: 58 on the Mac); the library's LMDB 194.1 MB and
  cache 110.6 MB (3.48 M prints, 34 per second of audio); a sweep of 720
  renders 275 s wall on one processor at the defaults, 483 s at T
  (rough), 45 s on 8 processors. Gunfinger: 540 of 540 on every seed.

### Data and how to run it again

- `work/panako/`: the clone (`src-clone/Panako`), Gradle's home, the run
  folder, the databases (`db/all-265`, `db/seed-NNNN-265`,
  `db/cache-default`), Panako's logs. `work/s90/`: the scripts
  (`scripts/run.sh`, `qC.sh` and the others, verbatim in the brief's
  appendix), the outputs (`out/`), the scores (`scores/`), Gunfinger's
  scratch runs (`gf/`: seeds 2027-2029 and seed 2029's renders) and
  `gunfinger-columns.json`.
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
measured here, perhaps 10 hours on 8 processors (group B's stores ran
seed 2026's 212 files in 3-9 minutes; rough, while session 89 built);
about 29 GB of LMDB and 16 GB of cache at this library's bytes per
second of audio. Given 0311-0313, a larger run would mainly add wrong answers to
weigh against a recall that stays well below Gunfinger's at 262 tracks;
it stays demoted.

### Open questions

- Why Panako's answers move with unrelated index files and queries was
  measured, not traced (tracing it means reading its code, which ADR
  0026 keeps out of the engine work's documents).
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
- Tuned on seed 2026 and frozen, it recalls 63%, 59% and 72% of the
  unseen seeds' queries (defaults 58%, 51%, 65%; Gunfinger 100%), with
  1, 1 and 5 wrong answers at its frozen threshold (0311).
- Lossless queries recover a fifth of its misses; most of the rest are
  off-speed queries for which it names the right file not at all
  (0312, 0313).
- UnmixDB is downloaded into `work/datasets/unmixdb/`, unextracted.

## For `docs/roadmap.md` (replaces the bullet under "Done and closed")

- **Panako as an outside benchmark.** Run in session 24b at 262 tracks
  (0130, 0131, 0150) and tuned in session 90 on the Linux machine
  (0310-0313): tuned on one seed it recalls 59-72% of the other seeds'
  queries (Gunfinger 100%), with wrong answers at its frozen threshold;
  the format explains a fifth of its misses, speed most of the rest. A
  large Panako run stays demoted.
