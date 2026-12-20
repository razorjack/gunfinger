# The window effect on short plays from UnmixDB: a recipe anyone can rerun

This recipe rebuilds session 141's test (experiments 0850-0854) from
public data and this repository: 702 short plays generated from
UnmixDB's openly licensed excerpts, searched by Gunfinger's ladder engine
with every window rule of experiment 0790 replayed on the saved evidence.
Nothing in it reads our private collection. Run the commands in `sh`
from the repository's root. Times depend on the machine.

## What the test asks

The ladder (Wang-style peak pairs searched at 82 speeds) calls a match
confident at 240 hits in 3 windows of 10 s, the windows starting at the
query's start. On our private collection, short plays of 15-25 s were
lost when too few windows held their hits, and a second set of windows
5 s later recovered most of them (experiment 0712: 636 to 777 of 900
plays). This test asks the same on recordings anyone can download, and
whether a play's loss depends on its phase against the 10 s grid.

## Data

1. Download from Zenodo record 1422385
   (`https://zenodo.org/records/1422385`) the open half of UnmixDB:

   | Archive | Bytes | SHA-256 |
   |---|--:|---|
   | `mixotic-set044-excerpts.zip` | 889,938,864 | `a07a5a381ae4bc705c9d04a8583440332368ef9824b5cc9ac1dcb87cd725cf0f` |
   | `mixotic-set222-excerpts.zip` | 85,106,114 | `d82183a9b5c8cc0894a662f5132f2666335086f01362bde90937b5ecff13802c` |
   | `mixotic-set281-excerpts.zip` | 1,113,151,140 | `735109f45e9eab578af569d34c0d651197507c7e5af519f32517c815e83b808b` |

   Sets 123, 230 and 275 are kept for one registered confirmation (brief
   97); the scripts refuse them. Do not extract them if you want that
   confirmation to stay meaningful.
2. Extract each archive into its own new folder, without the resource
   forks: `unzip -q mixotic-setNNN-excerpts.zip -x '__MACOSX/*' '*/.DS_Store'`.
   With `D1`, `D2`, `D3` the three extracted `mixotic-setNNN-excerpts/`
   folders (044, 222, 281), set `S="--set D1 --set D2 --set D3"`.

## The 702 queries

```sh
python3 -I scripts/analysis/unmixdb_window_plays.py generate $S --seed 2410 --out Q --jobs 6
```

`Q` must be a new or empty folder. Of the 141 excerpts, the 117 that a
mix with audio plays are targets and the 24 that none plays are
surroundings, never indexed. Per target (in sorted order) one generator
draws the play's start in the excerpt, its phase (uniform over 0-10 s,
continuous at the sample), a surroundings excerpt and a place in it.
Each target gives six queries: plays of 15, 20 and 25 s at -3% speed
(turntable: FFmpeg's `aresample=44100,asetrate=42777,aresample=44100`),
joined to the surroundings by hard cuts or by 3 s linear crossfades
inside the play's length; the play starts at 5 + ((phase + 5) mod 10) s,
so that its start modulo 10 s is the phase, and 5 s of surroundings
follow. Folds for the held-out control come from a second generator
(seed 2411). The script writes `Q/queries/*.wav` (mono 32-bit float at
44.1 kHz), `Q/plays.json` (every draw, splice and digest),
`Q/digests.txt` and the truth files for the harness.

**Check the queries bit for bit** against ours:

```sh
python3 -I scripts/analysis/unmixdb_window_plays.py compare \
  docs/experiments/data/0854-unmixdb-window-digests.txt Q/digests.txt
```

Ours: `plays.json` SHA-256
`32a59ce829a076e3c7ae03c8574cf251c06ca11a9a099b86947104d0a9eae4fb`, from
FFmpeg 9.0.3 on x86-64 Linux. The list holds the SHA-256 of each query
and of each excerpt as decoded at -3% (little-endian 32-bit floats), so
that a difference can be traced to the decoder: MP3 decoding and
resampling are deterministic for one FFmpeg build, but another build or
platform may differ in the last bits, which changes the digests and,
rarely, a count.

## The libraries, stores and searches

```sh
cargo build --release
python3 -I scripts/analysis/unmixdb_window_plays.py libraries $S --plays Q/plays.json --out L
touch L/empty.toml L/verdicts.txt L/titles.txt
for name in present fold-0 fold-1 fold-2 fold-3 fold-4; do
  target/release/gunfinger --config L/empty.toml index L/$name/library --peaks-dir L/$name/ladder
done
for name in present fold-0 fold-1 fold-2 fold-3 fold-4; do
  case $name in present) T=Q/truth-present.json ;; *) T=Q/truth-$name.json ;; esac
  mkdir -p R/$name/reports
  echo '{"criterion": "every file its own cluster", "duplicates": [], "pairs": []}' \
    > R/$name/reports/duplicate-clusters.json
  target/release/gunfinger-eval --corpus L/$name --peaks-dir L/$name/ladder \
    --verdicts L/verdicts.txt --same-titles L/titles.txt --work R/$name \
    --ladder-evidence R/$name/evidence.jsonl external-mixes --truth $T
done
```

`L/present` holds the 117 targets; `L/fold-K` the targets without fold K,
and `truth-fold-K.json` the queries of fold K with no play, so that every
confident detection there names a file that was not played. Our build
was session 141's (commit `7eea7db` or later).

## The scores

```sh
python3 -I scripts/analysis/unmixdb_window_score.py score.json --plays Q/plays.json \
  --present R/present/evidence.jsonl \
  --present-report R/present/reports/external-mixes-truth-present.json \
  --held-out R/fold-0/evidence.jsonl R/fold-1/evidence.jsonl R/fold-2/evidence.jsonl \
    R/fold-3/evidence.jsonl R/fold-4/evidence.jsonl
```

Expected (experiments 0851 and 0852), plays found of 702 (any overlap,
and the same with events at an intersection over union of 0.30):
today's rule L at 240 463 (15 s cut 53, faded 20; 20 s 103 and 67;
25 s 114 and 106); the second grid L+S at 240 559 (90, 36, 107, 103,
114, 109); V3 at 200 647; W2 at 187 650; Z20 at 114 672. The registered
readings: L+S - L +13.68 points [+11.11, +16.24]; L+S - V3 at 200
-12.54 [-14.39, -10.54]; placement's share of L's 239 misses 0.690
[0.589, 0.796]. On the held-out arm no file is named under any rule.
The scorer checks that the report's detections (file, hits and windows,
in order) and its confident plays agree with the evidence's first grid,
and that every replayed detection reproduces its search.

## Threshold transfer on UnmixDB's own mixes

Experiment 0853 rescores session 128's saved reports of the 1,212 open
mixes (`docs/research/2026-12-06-unmixdb-reproduction.md`, section
"Session 128") at the thresholds of experiment 0741:

```sh
python3 -I scripts/analysis/unmixdb_transfer.py W/truth/truth.json transfer.json \
  --ladder W/ladder128/reports/external-mixes-truth.json \
  --report W/q40/reports/engine-invariant/variant-query-dense+quota-40/external-mixes-truth.json \
  --chains W/q40/chains.jsonl --silent SILENT
```

It stops unless the engines' own rules give 0705's counts (2,368 and
2,795); at 0741's points it gives the ladder at 131 2,809 against R
2,795, and the ladder at 240 2,368 against R at k +21 2,672.
