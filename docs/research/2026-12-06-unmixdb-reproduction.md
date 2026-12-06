# UnmixDB: how to reproduce session 97's scores

Session 97 scored both engines on the open half of UnmixDB (brief 97,
experiments 0400-0403). Everything below uses public data and this
repository at commit `fdaa111` (the build of the scored runs);
nothing reads our private collection. Run the commands in `sh`. From
session 96 on, `--engine invariant` searches version 1 (`query-dense`)
by default and version 0 is `--invariant-variant v0`, each under its
own rule; at a later commit, give S3 as `--engine invariant
--invariant-variant v0` and S4 as `--engine invariant`.
Times depend on the machine.

## Data

1. Download Zenodo record 1422385 (`https://zenodo.org/records/1422385`):
   `mixotic-set044-excerpts.zip`, `mixotic-set222-excerpts.zip` and
   `mixotic-set281-excerpts.zip` (the open half; experiment 0400 gives
   their sizes and SHA-256). The kept half, sets 123, 230 and 275, is
   reserved for one registered confirmation: do not extract it if you
   want that confirmation to stay meaningful.
2. Extract each archive into its own new folder, without the resource
   forks: `unzip -q mixotic-setNNN-excerpts.zip -x '__MACOSX/*' '*/.DS_Store'`.

## The truth and the library

With `D` the folder that holds the three extracted
`mixotic-setNNN-excerpts/` folders and `W` an empty work folder:

```sh
python3 -I scripts/analysis/unmixdb_truth.py \
  --set D/mixotic-set044-excerpts --set D/mixotic-set222-excerpts \
  --set D/mixotic-set281-excerpts \
  --library W/corpus/library --out W/truth
```

It hard-links the 141 excerpts into `W/corpus/library/setNNN/` and
writes `W/truth/truth.json` (1,212 mixes, 3,636 plays), `truth-stretch.json`, the plain lists
and `W/truth/lists/truth.tsv` (columns in `lists/README.txt`). It needs
FFprobe for the mixes' lengths.

## The stores and the clusters

```sh
cargo build --release
touch W/empty.toml W/verdicts.txt W/titles.txt
G="target/release/gunfinger-eval --corpus W/corpus --peaks-dir W/ladder \
  --invariant-peaks-dir W/invariant --verdicts W/verdicts.txt \
  --same-titles W/titles.txt"
target/release/gunfinger --config W/empty.toml index W/corpus/library --peaks-dir W/ladder
$G --work W/w invariant-store
```

The scores count every file as its own cluster (brief 97, D2). Write
`{"criterion": "every file its own cluster", "duplicates": [], "pairs": []}`
to `reports/duplicate-clusters.json` in each run's work folder.

## The runs and the tables

```sh
$G --work W/ladder external-mixes --truth W/truth/truth.json
$G --work W/keylock --ladder key-lock external-mixes --truth W/truth/truth-stretch.json
$G --work W/v0 --engine invariant external-mixes --truth W/truth/truth.json
$G --work W/dense --engine invariant --invariant-variant query-dense \
  --invariant-rule 50 external-mixes --truth W/truth/truth.json
python3 -I scripts/analysis/unmixdb_tables.py W/truth/truth.json \
  ladder:200=W/ladder/reports/external-mixes-truth.json \
  key-lock:200=W/keylock/reports/ladder-key-lock/external-mixes-truth-stretch.json \
  v0:40=W/v0/reports/engine-invariant/external-mixes-truth.json \
  query-dense:50=W/dense/reports/engine-invariant/variant-query-dense/external-mixes-truth.json
```

`truth-stretch.json`, which the script writes too, holds the mixes of
the `stretch` timescale only. `$G --work W/<run> seconds REPORT`, in
each run's own work folder (the scores are named after the report),
scores a report second by second. The tables of 0402 beyond the
registered ones (peak thirds, the engines compared play by play,
silence) need further steps described there. The tables should equal experiments 0401 and
0402; search is deterministic for a given FFmpeg build.
