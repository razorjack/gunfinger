# Repeat the short-play test on UnmixDB

Can we recover a missed track by counting the same hits in different
windows? In experiment 0712, adding a second search five seconds out
of step with the first raised the count from 636 to 777 of 900 generated
plays. Here you can test both interventions on recordings available
from UnmixDB. The recipe follows experiments 0850 to 0854.

## What the test asks

Gunfinger searches 82 speed settings. Its default rule requires 240
hits in at least three ten-second windows, starting the first window at
the beginning of the query. A short play may fit inside two windows.
We vary where it starts and save the hits for each candidate so we
can apply the rules of experiment 0790 without searching again.

Use a fresh checkout, stable Rust, Python 3, FFmpeg (including
`ffprobe`) and `unzip`. Start at the repository root and keep the
same shell throughout. The following commands build both binaries
and switch to a new working directory. Keep the extracted audio here.
The library builder makes hard links, so the audio and libraries need
to be on the same filesystem.

```sh
cargo build --release --locked --workspace
root=$PWD
tools="$root/scripts/analysis"
bin="$root/target/release"
mkdir -p work
mkdir work/window-test && cd work/window-test
```

If the last command fails, choose another empty directory before
continuing. The recipe needs no private collection or listening labels.

## Data

1. Download these three archives from [Zenodo record 1422385](https://zenodo.org/records/1422385) into the working directory. Check their SHA-256 digests with `shasum -a 256` on macOS or `sha256sum` on Linux.

   | Archive | Bytes | SHA-256 |
   |---|--:|---|
   | `mixotic-set044-excerpts.zip` | 889,938,864 | `a07a5a381ae4bc705c9d04a8583440332368ef9824b5cc9ac1dcb87cd725cf0f` |
   | `mixotic-set222-excerpts.zip` | 85,106,114 | `d82183a9b5c8cc0894a662f5132f2666335086f01362bde90937b5ecff13802c` |
   | `mixotic-set281-excerpts.zip` | 1,113,151,140 | `735109f45e9eab578af569d34c0d651197507c7e5af519f32517c815e83b808b` |

   Leave sets 123, 230 and 275 untouched. We reserved them for a single
   registered confirmation. The generator rejects them.
2. Extract each set and keep its directory name. Set the three directory
   arguments for the generator and library builder.

```sh
for setno in 044 222 281; do
  unzip -q "mixotic-set$setno-excerpts.zip" -x '__MACOSX/*' '*/.DS_Store'
done
set -- --set mixotic-set044-excerpts --set mixotic-set222-excerpts --set mixotic-set281-excerpts
```

## The 702 queries

```sh
python3 -I "$tools/unmixdb_window_plays.py" generate "$@" --seed 2410 --out Q --jobs 6
```

The generator needs a new or empty `Q`. The mixes with audio use
117 of 141 reference excerpts. Each of those 117 targets gives six
plays, at 15, 20 and 25 seconds with either hard cuts or three-second
linear crossfades inside the play. The remaining 24 excerpts supply
the surrounding music. We leave them out of every index.

FFmpeg slows the music by 3% as on a turntable
(`aresample=44100,asetrate=42777,aresample=44100`). For each target
in sorted order the generator draws a source position, a start within
a ten-second window, a surrounding excerpt and a position in it. The
window position, or phase, is uniform from 0 to 10 seconds at sample
resolution. The play starts at `5 + ((phase + 5) mod 10)` seconds.
Five seconds of other music follow. A second generator with seed 2411
assigns targets to five groups called folds.

You should now have the mono 44.1 kHz, 32-bit float files in
`Q/queries/*.wav`, the draws, splices and digests in `Q/plays.json`,
the harness truth files and a digest list. Compare the list with ours.

```sh
python3 -I "$tools/unmixdb_window_plays.py" compare \
  "$root/docs/experiments/data/0854-unmixdb-window-digests.txt" Q/digests.txt
```

Our `plays.json` has SHA-256
`32a59ce829a076e3c7ae03c8574cf251c06ca11a9a099b86947104d0a9eae4fb`.
We used FFmpeg 9.0.3 on x86-64 Linux. The list includes each query
and each excerpt decoded at −3% as little-endian 32-bit floats. If a
query differs, check its source excerpts first. Another FFmpeg build
can change the last bits of the decoded samples and occasionally a
count near a threshold.

## The libraries, stores and searches

```sh
python3 -I "$tools/unmixdb_window_plays.py" libraries "$@" --plays Q/plays.json --out L
touch L/empty.toml L/verdicts.txt L/titles.txt
for name in present fold-0 fold-1 fold-2 fold-3 fold-4; do
  "$bin/gunfinger" --config L/empty.toml index L/$name/library --peaks-dir L/$name/ladder
done
for name in present fold-0 fold-1 fold-2 fold-3 fold-4; do
  case $name in present) T=Q/truth-present.json ;; *) T=Q/truth-$name.json ;; esac
  mkdir -p R/$name/reports
  echo '{"criterion": "every file its own cluster", "duplicates": [], "pairs": []}' \
    > R/$name/reports/duplicate-clusters.json
  "$bin/gunfinger-eval" --corpus L/$name --peaks-dir L/$name/ladder \
    --verdicts L/verdicts.txt --same-titles L/titles.txt --work R/$name \
    --ladder-evidence R/$name/evidence.jsonl external-mixes --truth $T
done
```

The first index contains all 117 targets. Each remaining index omits one
fold. For that search the truth file lists just the queries from the
omitted fold, with no indexed play. Any confident name in this control
is wrong. The empty configuration, labels and singleton clusters keep
the searches independent of your library.

Keep `Q` and `R` for the separate bundle check in
`docs/publication/README.md`. The generator dates from commit
`7eea7db`. Record your own revision and FFmpeg version if the counts
differ.

## The scores

```sh
python3 -I "$tools/unmixdb_window_score.py" score.json --plays Q/plays.json \
  --present R/present/evidence.jsonl \
  --present-report R/present/reports/external-mixes-truth-present.json \
  --held-out R/fold-0/evidence.jsonl R/fold-1/evidence.jsonl R/fold-2/evidence.jsonl \
    R/fold-3/evidence.jsonl R/fold-4/evidence.jsonl
```

The scorer checks each first-grid detection against the report, including
the order, file, hits and windows. It checks the confident plays and
requires every replayed detection to reproduce the original count.

In experiments 0851 and 0852, counting any overlap and matching events
at an intersection over union of at least 0.30 gave the same totals.
Here each pair of counts gives hard cuts first, then fades.

| Rule | 15 s | 20 s | 25 s | Found of 702 |
|---|---|---|---|---:|
| L at 240 | 53 / 20 | 103 / 67 | 114 / 106 | 463 |
| L+S at 240 | 90 / 36 | 107 / 103 | 114 / 109 | 559 |
| L2r at 240 | | | | 563 |
| V3 at 200 | | | | 647 |
| W2 at 187 | | | | 650 |
| Z20 at 114 | | | | 672 |

The three registered comparisons use 95% intervals from resampling
the 117 recordings. L+S gained 13.68 percentage points over L
[+11.11, +16.24] and trailed V3 by 12.54 points [−14.39, −10.54]
when expressed as L+S minus V3. Of L’s 239 misses, 165 passed at some
other placement on fixed evidence, a share of 0.690 [0.589, 0.796].
No rule named a file in the omitted-fold control.

## Threshold transfer on UnmixDB's own mixes

This separate test needs its own inputs. The 702 queries above do
not produce them. Experiment 0853 used the saved reports for 1,212
open mixes from session 128 (`docs/research/2026-12-06-unmixdb-reproduction.md`).
Here `W` stands for that run directory and `SILENT` for its silence
input. The thresholds came from experiment 0741.

```sh
python3 -I "$tools/unmixdb_transfer.py" W/truth/truth.json transfer.json \
  --ladder W/ladder128/reports/external-mixes-truth.json \
  --report W/q40/reports/engine-invariant/variant-query-dense+quota-40/external-mixes-truth.json \
  --chains W/q40/chains.jsonl --silent SILENT
```

The script first checks experiment 0705’s counts on 3,542 audible
whole plays. At their own rules the ladder found 2,368 and R found
2,795. At the first pair of transferred thresholds the ladder at 131
found 2,809 against R’s 2,795. At the second, the ladder at 240 found
2,368 against 2,672 for R at k +21. We matched those thresholds on
another collection. The comparison cannot establish equal risk on
UnmixDB.
