# UnmixDB: how to reproduce session 97's scores

Session 97 scored both engines on the open half of UnmixDB (brief 97,
experiments 0400-0403). Everything below uses public data and this
repository at commit `fdaa111` (the build of the scored runs);
nothing reads our private collection (the Panako section at the end
needs `a142d88` or later for its scorer). Run the commands in `sh`. From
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

## Panako 2.1 beside the engines (session 99)

Session 99 ran Panako, the authors' Java software for the design of Six
& Leman (2014) and Six (2021), unmodified on the same lists (brief 99,
experiments 0420-0422). Panako is AGPL-3.0 and lives in its own
repository; nothing of it is in this one.

### Build

- Panako 2.1 at commit `f1248f7a35a06af449f02f7df33c4cfdc1aeedc1` of
  its public repository, built with its own Gradle wrapper
  (`./gradlew shadowJar`, Gradle 7.2) under Temurin (Eclipse Adoptium)
  JDK 11.0.33.1; the jar is `build/libs/panako-2.1-all.jar`. Ours has
  SHA-256 `d293c382f592ed1946d8aa9b5ceda6733a1ab9250800e3838e33a564f4916b1b`.
  On x86-64 Linux the jar carries its native libraries (LMDB through
  lmdbjava, JGaborator). FFmpeg and FFprobe must be on the `PATH`
  (Panako decodes through them; ours was FFmpeg 9.0.2).
- Put the jar in a folder `R` with Panako's documented configuration
  file beside it (`resources/defaults/config.properties` of the clone)
  with `STRATEGY=PANAKO`; Panako reads the file beside the jar (check
  with `panako config`). Run it with Java 11 and the options of its
  startup script, keeping its preferences and temporary files in a
  folder `P` of your own:

```sh
J=/path/to/jdk-11/bin/java
panako() {
  "$J" --add-opens=java.base/java.nio=ALL-UNNAMED \
    --add-opens=java.base/sun.nio.ch=ALL-UNNAMED -server -Xms256m -Xmx256m \
    -Djava.util.prefs.userRoot=P/prefs/user \
    -Djava.util.prefs.systemRoot=P/prefs/system -Djava.io.tmpdir=P/tmp \
    -jar R/panako.jar "$@"
}
```

### Settings, store and queries

The defaults (D) are the configuration file as it stands; T' adds
`PANAKO_HIT_PART_DIVIDER=3 PANAKO_MIN_SEC_WITH_MATCH=0` to every
`store` and `monitor` call (experiment 0311). With `L` session 97's
`lists/` folder (written by `unmixdb_truth.py` above) and `W` a work
folder, `run_setting NAME [KEY=VALUE...]` stores the references into
`W/NAME/refs` and queries every mix into `W/NAME/out` and `W/NAME/logs`:

```sh
run_setting() {
  name=$1; shift
  mkdir -p "W/$name/out" "W/$name/logs" "W/$name/cache-queries-empty"
  panako store L/references.txt STRATEGY=PANAKO \
    PANAKO_LMDB_FOLDER="W/$name/refs" PANAKO_CACHE_FOLDER="W/$name/cache" "$@"
  while read -r mix; do
    stem=$(basename "$mix" .mp3)
    panako monitor "$mix" STRATEGY=PANAKO PANAKO_LMDB_FOLDER="W/$name/refs" \
      PANAKO_CACHE_FOLDER="W/$name/cache-queries-empty" "$@" \
      > "W/$name/out/$stem.out" 2> "W/$name/logs/$stem.log"
    echo "exit $? end" >> "W/$name/logs/$stem.log"
  done < L/mixes.txt
}
run_setting defaults
run_setting tprime PANAKO_HIT_PART_DIVIDER=3 PANAKO_MIN_SEC_WITH_MATCH=0
```

The scorer refuses a run unless every mix's log ends `exit 0` and
holds the duration Panako read (its `to find duration of` line), and
the output holds every window `monitor` queries in a file that long.

To run several `monitor` loops at once, give each loop its own copy
of `W/NAME/refs/data.mdb` in a folder of its own: processes sharing one
LMDB folder ran out of LMDB's readers (`ReadersFullException`; brief
99, D4). Two stores made of the same files differ slightly (0420), so a
rerun's counts can differ by a little from ours (0421 measures it).

### Tables

```sh
python3 -I scripts/analysis/panako_unmixdb.py tables L/truth.tsv \
  defaults=W/defaults/out:W/defaults/logs tprime=W/tprime/out:W/tprime/logs \
  --json W/scores.json
python3 -I scripts/analysis/panako_unmixdb.py compare L/truth.tsv SAMPLE \
  main=W/defaults/out:W/defaults/logs r1=W/r1/out:W/r1/logs \
  r2=W/r2/out:W/r2/logs
```

`SAMPLE` lists the mixes compared, one path per line (ours: every tenth
line of `mixes.txt`, from the first). R1 queries the sample at the
defaults again against `W/defaults/refs`, R2 against `W/tprime/refs`
(the same extraction settings), each into its own `out` and `logs`.

## Session 128: the invariant engine's research base R beside the ladder

R is quota 40 (`--invariant-variant query-dense+quota-40`) under "A40 or
T3-36" (experiment 0642), read from each detection's hits per window;
experiment 0705 holds the table. With the data, truth, library, stores
and clusters as above (`W`, `D`, `$G`), with a build of commit `59d7b5c`
or later and `unmixdb_r.py` of `7aa5c08` or later:

```sh
$G --work W/ladder128 external-mixes --truth W/truth/truth.json
$G --work W/q40 --engine invariant --invariant-variant query-dense+quota-40 \
  --invariant-rule a58-or-t3-44 --chain-windows W/q40/chains.jsonl \
  external-mixes --truth W/truth/truth.json
python3 -I scripts/analysis/unmixdb_r.py W/truth/truth.json W/r.json \
  --ladder W/ladder128/reports/external-mixes-truth.json \
  --report W/q40/reports/engine-invariant/variant-query-dense+quota-40/external-mixes-truth.json \
  --chains W/q40/chains.jsonl --silent SILENT
```

The run's rule (the union "A58 or T3-44") only sets the report's own
confidence; `unmixdb_r.py` applies A40 or T3-36 to the chains. `SILENT`
is the list of the 31 whole plays below -70 dBFS for at least half their
span (experiment 0402, D6), a JSON list of `[mix name, play index from
0]`; ours is `work/s97/silent-plays.json`. Its SHA-256, and those of our
truth and clusters, are in experiment 0705, so that a reader's files can
be compared before the counts are.
